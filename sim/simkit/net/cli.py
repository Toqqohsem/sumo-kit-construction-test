"""`simkit net fetch | check-region | build | check | review-pack` (M3 design §1).

Only `fetch` needs network access (R8.2). `build` stops before writing anything if an input is wrong, runs
the checks without changing the network (R4.7), and writes a bundle only when every check passes (R4.8).
"""

import argparse
import json
import platform
import shutil
import sys
import tempfile
from datetime import UTC, datetime
from pathlib import Path

import yaml
from pydantic import ValidationError

from simkit.errors import InvalidInput, MissingInput, NetworkChecksFailed, StoreWriteFailed
from simkit.net import bundle, checks, convert, osm, polygon
from simkit.net import sites as site_mod
from simkit.net.checks import geo
from simkit.net.checks.graph import lane_links
from simkit.net.checks.graph import load as load_graph
from simkit.net.region import LoadedRegion, Region, load_region, match_districts, with_lookup


def _print(obj) -> None:
    print(json.dumps(obj, ensure_ascii=False, separators=(",", ":")))


# ---------------------------------------------------------------- fetch


def cmd_fetch(args: argparse.Namespace) -> int:
    f = osm.fetch(args.url, Path(args.out))
    ts, ts_source = osm.osm_timestamp(f.path)
    record_path = f.path.parent / f"{f.path.name}.fetch.json"
    record = json.loads(record_path.read_text(encoding="utf-8"))
    record.update(osm_timestamp=ts, osm_timestamp_source=ts_source)
    record_path.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    _print({"event": "fetched", **record})
    return 0


# ---------------------------------------------------------------- region (steps 1-2)


def _verify_extract(loaded: LoadedRegion, extract: Path, require_pin: bool) -> str:
    if not extract.is_file():
        raise MissingInput(f"extract {extract} not found, or not a file")
    digest = osm.sha256_file(extract)
    pinned = loaded.region.extract.sha256
    if pinned is None and require_pin:
        raise InvalidInput(f"{loaded.path} pins no extract: run `simkit net check-region --write` first (R2.2)")
    if pinned is not None and digest != pinned:
        raise InvalidInput(f"extract sha256 {digest} differs from the region file's {pinned} (R2.2)")
    return digest


def _region_polygon(loaded: LoadedRegion, extract: Path, work: Path):
    found, geo_file = osm.boundaries(extract, work / "boundaries")
    matches = match_districts(loaded.region, found)
    polys = osm.polygons(geo_file, {m.relation for m in matches})
    missing = [f"{m.district} (r{m.relation})" for m in matches if m.relation not in polys]
    if missing:
        raise InvalidInput(f"boundary relations that did not assemble into a polygon: {missing}")
    districts = {m.relation: polys[m.relation] for m in matches}
    return matches, polygon.union(districts.values()), districts


def region_geojson(region: str, matches, polys: dict, extract_sha256: str) -> dict:
    """The districts' polygons as a FeatureCollection, one Feature per district (R1.4)."""
    return {
        "type": "FeatureCollection",
        "region": region,
        "extract_sha256": extract_sha256,
        "features": [
            {"type": "Feature",
             "properties": {"district": m.district, "osm_relation": m.relation, "osm_name": m.osm_name,
                            "admin_level": m.admin_level},
             "geometry": polygon.to_geojson(polys[m.relation])}
            for m in matches
        ],
    }


def cmd_check_region(args: argparse.Namespace) -> int:
    loaded = load_region(Path(args.region))
    extract = Path(args.extract)
    digest = _verify_extract(loaded, extract, require_pin=False)
    ts, ts_source = osm.osm_timestamp(extract)
    with tempfile.TemporaryDirectory(prefix="simkit-net-") as tmp:
        matches, mp, _ = _region_polygon(loaded, extract, Path(tmp))
    for m in matches:
        _print({"event": "district_matched", "district": m.district, "osm_relation": m.relation,
                "osm_name": m.osm_name, "admin_level": m.admin_level, "matched_on": m.matched_on})
    _print({"event": "region_checked", "region": loaded.region.region, "districts": len(matches),
            "extract_sha256": digest, "pinned": loaded.region.extract.sha256 is not None,
            "osm_timestamp": ts, "osm_timestamp_source": ts_source, "bbox": polygon.bbox(mp)})
    if args.write:
        data = with_lookup(loaded.region, matches, args.url, digest, ts)
        try:
            Region.model_validate(data)
        except ValidationError as exc:
            raise InvalidInput(f"the filled region file would be invalid: {exc}") from exc
        out = Path(args.write)
        try:
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(yaml.safe_dump(data, sort_keys=False, allow_unicode=True), encoding="utf-8")
        except OSError as exc:
            raise StoreWriteFailed(f"cannot write {out}: {exc}") from exc
        _print({"event": "region_written", "path": str(out)})
    return 0


# ---------------------------------------------------------------- build (steps 1-7)


def _sites(site_files: list[str], region: str) -> list[site_mod.SiteSpec]:
    specs = [site_mod.load_site(Path(p)) for p in site_files]
    wrong = [s.site for s in specs if s.region != region]
    if wrong:
        raise InvalidInput(f"sites {wrong} belong to another region than {region}")
    names = [s.site for s in specs]
    if len(names) != len(set(names)):
        raise InvalidInput(f"a site is given twice: {names}")
    return specs


def resolve_sites(g, net: Path, specs: list[site_mod.SiteSpec], way_xy_lonlat: dict) -> dict:
    to_net = geo.lonlat_to_net(g)
    if to_net is None:
        raise InvalidInput("gates cannot be resolved on a network without a UTM projection")
    way_xy = {w: [(n, *to_net(lon, lat)) for n, lon, lat in pts] for w, pts in way_xy_lonlat.items()}
    edges = {e.id for e in g.edges.values() if e.osm_ways & set(way_xy)}
    links = lane_links(net, edges)
    out = {}
    for s in specs:
        out[s.site] = [site_mod.resolve_gate(g, s.site, gs, way_xy, links) for gs in s.gates]
    return out


def cmd_build(args: argparse.Namespace) -> int:
    started = datetime.now(UTC)
    loaded = load_region(Path(args.region))
    region = loaded.region
    bundle.check_version(args.version)
    if "://" in args.out:
        raise InvalidInput(f"--out must be a local folder, not {args.out}: Ahmad uploads (R8.3; M2 R2.6)")
    store = Path(args.out)
    target = bundle.bundle_dir(store, region.region, args.version)
    if target.exists():
        raise InvalidInput(f"{target} exists: versions are never overwritten (R5.4, D5)")
    extract = Path(args.extract)
    digest = _verify_extract(loaded, extract, require_pin=True)
    if not region.pinned():
        raise InvalidInput(f"{loaded.path} records no relation for some districts: run check-region --write (D2)")
    if region.extract.url is None:
        raise InvalidInput(f"{loaded.path} records no extract URL: run check-region --write with --url (R2.1)")
    specs = _sites(args.site or [], region.region)

    try:
        work = Path(args.work) if args.work else Path(tempfile.mkdtemp(prefix="simkit-net-"))
        work.mkdir(parents=True, exist_ok=True)
        (work / ".writable").touch()
        (work / ".writable").unlink()
        for stale in ("checks.json", "build.json"):  # a reused --work must not show a previous run's results
            (work / stale).unlink(missing_ok=True)
    except OSError as exc:
        raise StoreWriteFailed(f"cannot use the work folder: {exc}") from exc
    ok = False
    try:
        ts, ts_source = osm.osm_timestamp(extract)
        matches, mp, polys = _region_polygon(loaded, extract, work)  # step 2: recorded ids must still match
        clipped = work / "region.osm.pbf"
        osm.clip(extract, polys, clipped, work)  # step 3
        osm_xml = work / "region.osm.gz"
        osm.to_osm_xml_gz(clipped, osm_xml)  # netconvert reads OSM XML (task 2 (a))
        raw_net = work / "net.raw.net.xml"
        conv = convert.run_netconvert(osm_xml, raw_net, work / "logs")  # step 4
        net = work / "net.net.xml"
        convert.strip_header(raw_net, net)
        raw_net.unlink()
        convert.assert_lefthand(net)

        g = load_graph(net)  # step 5
        report, metrics = checks.run_all(
            net, region.region, args.version, region.checks, mp,
            lambda ids: osm.node_coordinates(clipped, ids, work / "geo"), work, graph=g,
        )
        (work / "checks.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
        build = {  # step 7's build.json, written to the work folder first so a failed build keeps it (R10.1)
            "region": region.region,
            "version": args.version,
            "region_file": {"path": loaded.path.name, "sha256": loaded.sha256},
            "districts": [{"district": m.district, "osm_relation": m.relation, "osm_name": m.osm_name,
                           "admin_level": m.admin_level} for m in matches],
            "extract": {"url": region.extract.url, "sha256": digest, "osm_timestamp": ts,
                        "osm_timestamp_source": ts_source},
            "source_extract": {"file": bundle.SOURCE_FILE, "sha256": osm.sha256_file(clipped)},
            "options_file": {"name": convert.OPTIONS_NAME, "sha256": convert.options_sha256(),
                             "text": convert.options_bytes().decode("utf-8")},
            "typemap": convert.typemap(),
            "netconvert_version": convert.tool_version("netconvert"),
            "osmium_version": osm.version(),
            "arch": platform.machine(),
            "cpu": _cpu_model(),
            "cpu_flags": _cpu_flags(),
            "netconvert": {"wall_time_s": conv.wall_time_s, "peak_rss_mib": conv.peak_rss_mib,
                           "warnings": conv.warning_count, "first_warnings": conv.first_warnings},
            "checks": metrics,  # each check's tools: wall time and peak memory (not in checks.json)
            "network": {"edges": len(g.edges), "junctions": len(g.junctions),
                        # junctions netconvert typed traffic_light*, and signal programs (tlLogic), which
                        # --tls.join makes fewer than signalised junctions
                        "signalised_junctions": sum(1 for j in g.junctions.values()
                                                    if j.type.startswith("traffic_light")),
                        "signal_programs": g.tls_programs,
                        "km_by_type": _km_by_type(g)},
            "built_at_utc": started.isoformat(timespec="seconds"),
        }
        (work / "build.json").write_text(json.dumps(build, indent=2) + "\n", encoding="utf-8")
        if not report["all_passed"]:
            failed = [c["name"] for c in report["checks"] if not c["passed"]]
            raise NetworkChecksFailed(f"checks failed: {failed}; see {work / 'checks.json'} and "
                                      f"{work / 'build.json'} (no bundle written)")

        gates = {}  # step 6; with no site (OQ-1), the network is not read again
        if specs:
            gate_ways = sorted({w for s in specs for gs in s.gates for w in gs.osm_ways}, key=int)
            gates = resolve_sites(g, net, specs, osm.way_geometries(clipped, gate_ways, work / "gates"))

        b = bundle.BundleInputs(
            region=region.region, version=args.version, net_plain=net,
            netconvert_version=build["netconvert_version"], geo_referenced=True, gates=gates, build=build,
            checks=report, region_geojson=region_geojson(region.region, matches, polys, digest),
            source_extract=clipped,
        )
        out = bundle.write_bundle(store, b)
        ok = True
        _print({"event": "network_built", "bundle": str(out), "sites": sorted(gates),
                "manifest_sha256": osm.sha256_file(out / "manifest.json"),
                "netconvert_wall_time_s": conv.wall_time_s, "netconvert_peak_rss_mib": conv.peak_rss_mib})
        return 0
    finally:
        if ok and not args.work:
            shutil.rmtree(work, ignore_errors=True)
        elif not ok:
            print(json.dumps({"event": "work_kept", "work": str(work)}), file=sys.stderr)


def _cpu_model() -> str | None:
    """The build host's CPU model, for comparing rebuilds across machines (D9)."""
    try:
        for line in Path("/proc/cpuinfo").read_text(encoding="utf-8").splitlines():
            if line.startswith("model name"):
                return line.split(":", 1)[1].strip()
    except OSError:
        pass
    return platform.processor() or None


def _km_by_type(g) -> dict[str, float]:
    """Kilometres of edge by netconvert edge type, both directions counted (R10.1)."""
    km: dict[str, float] = {}
    for e in g.edges.values():
        km[e.type or "(none)"] = km.get(e.type or "(none)", 0.0) + e.length / 1000
    return {k: round(v, 3) for k, v in sorted(km.items())}


# ---------------------------------------------------------------- check (step 5 only)


def _cpu_flags() -> list[str]:
    """The CPU features that change floating-point code paths (glibc picks FMA paths by CPU), for D9."""
    try:
        for line in Path("/proc/cpuinfo").read_text(encoding="utf-8").splitlines():
            if line.startswith("flags"):
                have = set(line.split(":", 1)[1].split())
                return sorted(have & {"avx", "avx2", "avx512f", "fma", "sse4_2"})
    except OSError:
        pass
    return []


def cmd_check(args: argparse.Namespace) -> int:
    if not Path(args.net).is_file():
        raise MissingInput(f"network {args.net} not found")
    loaded = load_region(Path(args.region))
    extract = Path(args.extract)
    _verify_extract(loaded, extract, require_pin=False)
    with tempfile.TemporaryDirectory(prefix="simkit-net-") as tmp:
        work = Path(tmp)
        _, mp, _ = _region_polygon(loaded, extract, work)
        report, _ = checks.run_all(Path(args.net), loaded.region.region, "unversioned", loaded.region.checks, mp,
                                lambda ids: osm.node_coordinates(extract, ids, work / "geo"), work)
    print(json.dumps(report, indent=2))
    if not report["all_passed"]:
        raise NetworkChecksFailed("checks failed: " + ", ".join(c["name"] for c in report["checks"] if not c["passed"]))
    return 0


# ---------------------------------------------------------------- parser


def add_parser(sub) -> None:
    net = sub.add_parser("net", help="the network build (M3): fetch, check-region, build, check, review-pack")
    nsub = net.add_subparsers(dest="net_command", required=True)

    p = nsub.add_parser("fetch", help="download an OSM extract (the only step that needs network access)")
    p.add_argument("--url", required=True)
    p.add_argument("--out", required=True, help="folder for the extract and its .fetch.json record")
    p.set_defaults(func=cmd_fetch)

    p = nsub.add_parser("check-region", help="verify the extract's hash and match the districts (steps 1-2)")
    p.add_argument("--region", required=True, help="region file, e.g. scenarios/regions/klang-valley.yaml")
    p.add_argument("--extract", required=True)
    p.add_argument("--url", help="the extract's URL, recorded by --write")
    p.add_argument("--write", help="write the region file with the extract pin and the districts' relations here")
    p.set_defaults(func=cmd_check_region)

    p = nsub.add_parser("build", help="build, check and bundle a network version (runs under --network none)")
    p.add_argument("--region", required=True)
    p.add_argument("--extract", required=True)
    p.add_argument("--version", required=True, help="v1, v2, ... (D5)")
    p.add_argument("--out", required=True, help="store root laid out like the bucket")
    p.add_argument("--site", action="append", help="site file; repeat for several (R6)")
    p.add_argument("--work", help="work folder, kept (default: a temporary folder, kept only on failure)")
    p.set_defaults(func=cmd_build)

    p = nsub.add_parser("check", help="run the checks on a network built elsewhere (step 5 only; debugging)")
    p.add_argument("--net", required=True)
    p.add_argument("--region", required=True)
    p.add_argument("--extract", required=True)
    p.set_defaults(func=cmd_check)

    from simkit.net import review

    review.add_parser(nsub)
