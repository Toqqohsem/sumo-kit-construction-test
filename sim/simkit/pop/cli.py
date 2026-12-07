"""`simkit pop inspect | check-sources | build` (M5a design §1).

`build` runs from local files only (R6.1). Steps 1-6 write only to the work folder; step 7 writes the bundle only when
every check that can fail passed (R5.5), and never over an existing version (R4.3).
"""

import argparse
import json
import platform
import shutil
import statistics
import tempfile
import time
from collections import Counter
from pathlib import Path

from simkit.errors import PopulationChecksFailed
from simkit.pop import AGE_BANDS, LABOUR_STATUSES, SEXES, WORKING_AGE_BANDS


def _print(obj) -> None:
    print(json.dumps(obj, ensure_ascii=False, separators=(",", ":"), sort_keys=True))


# ---------------------------------------------------------------- inspect, check-sources


def cmd_inspect(args: argparse.Namespace) -> int:
    from simkit.errors import MissingInput
    from simkit.pop import sources

    path = Path(args.file)
    if not path.is_file():
        raise MissingInput(f"{path} not found")
    _print(sources.inspect(path, args.shape))
    return 0


def cmd_check_sources(args: argparse.Namespace) -> int:
    from simkit.pop import config, sources

    settings_path = Path(args.settings)
    settings = config.load_settings(settings_path)
    sources_path = config.resolve(settings_path, settings.sources)
    srcs = config.load_sources(sources_path)
    paths = sources.verify(settings, srcs, sources_path.parent)
    known = srcs.by_id()
    for sid, path in sorted(paths.items()):
        _print({"event": "source", **sources.inspect(path, known[sid].shape), "id": sid})
    imp = sources.load(settings, srcs, sources_path.parent)
    _print({"event": "sources_ok", "districts": sorted(imp.persons), "dropped": imp.dropped,
            "substitutions": imp.substitutions})
    return 0


# ---------------------------------------------------------------- build


def _peak_rss_mb() -> float | None:
    try:
        import resource

        return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024  # KiB on Linux
    except (ImportError, AttributeError):
        return None


def _cpu_flags() -> list[str]:
    try:
        for line in Path("/proc/cpuinfo").read_text().splitlines():
            if line.startswith("flags"):
                have = set(line.split(":", 1)[1].split())
                return sorted(have & {"fma", "avx", "avx2", "avx512f", "sse4_2"})
    except OSError:
        pass
    return []


def build(settings_path: Path, version: str, out: str, trip_model: Path | None = None, work: Path | None = None,
          environ=None) -> dict:
    """Steps 1-7 of design §1. Returns the summary; raises a SimkitError on failure."""
    from simkit.pop import (
        bundle,
        checks,
        config,
        households,
        labour,
        lineage,
        persons,
        polygons,
        rowhash,
        sources,
        style,
        trips,
    )

    t0 = time.monotonic()
    # 1. inputs
    settings = config.load_settings(settings_path)
    bundle.check_version(version, settings.region_code, settings.data_year)
    final = bundle.target(out, settings.region, version)
    sources_path = config.resolve(settings_path, settings.sources)
    srcs = config.load_sources(sources_path)
    imp = sources.load(settings, srcs, sources_path.parent)
    areas, extract = polygons.load(config.resolve(settings_path, settings.polygons.file), settings.polygons.sha256,
                                   [d.name for d in settings.districts])
    poly_info = {"sha256": settings.polygons.sha256, "network": settings.polygons.network, "extract_sha256": extract}
    model, reasons = trips.approved(trip_model, environ)
    lin = lineage.build(settings, imp.substitutions, poly_info, model)

    own_work = work is None
    work = Path(tempfile.mkdtemp(prefix=f"simkit-pop-{version}-")) if own_work else work
    tables = work / "tables"
    tables.mkdir(parents=True, exist_ok=True)
    names = ["households", "persons"] + (["trips"] if model else [])
    writers = {t: bundle.TableWriter(tables / f"{t}.parquet", t, lin) for t in names}
    _print({"event": "build_started", "version": version, "work": str(work), "trips": model is not None})

    f = settings.fraction
    m = {k: {} for k in ("cells", "totals", "size", "income", "rel", "abs", "base", "labour", "vehicles")}
    fd_pop, fd_sector, fd_job = ({}, {}), ({}, {}), ({}, {})
    for s in SEXES:
        for k, v in imp.sector[s].items():
            fd_sector[0][(s, k)] = v
        for k, v in imp.occupation[s].items():
            fd_job[0][(s, k)] = v
    working = {AGE_BANDS.index(b) for b in WORKING_AGE_BANDS}
    metrics = {"districts": {}}
    national_half = float(imp.national_income[1]) / 2
    try:
        # 2-5. one district at a time, in code order (design §10)
        for d in settings.districts_by_code():
            td = time.monotonic()
            expected = persons.cell_counts(imp.persons[d.name]["cells"], f)
            people = persons.generate(d.code, expected, settings.seed)
            hh = households.generate(d.code, d.state, people, household_size=imp.household_size[d.name],
                                     income=imp.income[d.name], vehicles=imp.vehicles[d.name], area=areas[d.name],
                                     head_min_age_band=settings.methods.head_min_age_band, seed=settings.seed,
                                     bands=settings.income_bands, line=settings.poverty_line)
            lab = labour.generate(d.code, people, district=imp.labour[d.name], state_sex=imp.labour_sex[d.name],
                                  sector=imp.sector, occupation=imp.occupation, seed=settings.seed)
            styles = style.assign(d.code, len(people), settings.driving_style_shares, settings.seed)
            tr = trips.generate(d.name, people, lab, hh, model, areas, settings.seed) if model else None

            hids = [hh.household_id(j) for j in range(len(hh))]
            writers["households"].write({
                "household_id": hids, "district": [d.name] * len(hh), "size": list(hh.size),
                "income_rm_per_month": list(hh.income), "income_band": hh.income_band,
                "below_poverty_line": hh.below_poverty_line, "owns_car": [bool(x) for x in hh.owns_car],
                "owns_motorcycle": [bool(x) for x in hh.owns_motorcycle], "home_lon": hh.home_lon,
                "home_lat": hh.home_lat})
            pids = [people.person_id(i) for i in range(len(people))]
            writers["persons"].write({
                "person_id": pids, "household_id": [hids[j] for j in hh.member], "district": [d.name] * len(people),
                "sex": [SEXES[x] for x in people.sex], "age_band": [AGE_BANDS[x] for x in people.band],
                "labour_status": [labour.STATUSES[x] for x in lab.status], "sector": lab.sector, "job": lab.job,
                "driving_style": styles, "route_familiarity": style.route_familiarity(len(people))})
            if tr is not None:
                writers["trips"].write({
                    "trip_id": [f"{pids[p]}-{n}" for p, n in zip(tr.person, tr.trip_no, strict=True)],
                    "person_id": [pids[p] for p in tr.person], "trip_no": list(tr.trip_no), "purpose": tr.purpose,
                    "mode": tr.mode, "origin_lon": list(tr.origin_lon), "origin_lat": list(tr.origin_lat),
                    "origin_district": tr.origin_district, "destination_lon": list(tr.destination_lon),
                    "destination_lat": list(tr.destination_lat), "destination_district": tr.destination_district,
                    "depart_time": list(tr.depart_time), "vehicle_class": tr.vehicle_class})

            # measures for the checks (design §11)
            generated = people.counts()
            m["cells"][d.name] = (generated, expected)
            m["totals"][d.name] = (len(people), imp.persons[d.name]["total"])
            m["size"][d.name] = {"generated_mean": len(people) / len(hh),
                                 "published_mean": float(imp.household_size[d.name])}
            mean, median = (float(x) for x in imp.income[d.name])
            m["income"][d.name] = {"generated_mean": statistics.fmean(hh.income),
                                   "generated_median": statistics.median(hh.income), "published_mean": mean,
                                   "published_median": median}
            mu, sigma = households.fit_lognormal(*imp.income[d.name])
            m["rel"][d.name] = {
                "below_half_national_median": 100 * checks.share_below(hh.income, national_half),
                "below_half_district_median": 100 * checks.share_below(hh.income, median / 2),
                "fitted_below_half_national_median": 100 * checks.share_below_lognormal(national_half, median, sigma),
                "fitted_below_half_district_median": 100 * checks.share_below_lognormal(median / 2, median, sigma),
                "published": float(imp.poverty[d.name][1])}
            if settings.poverty_line is not None:
                m["abs"][d.name] = {"generated": 100 * sum(1 for x in hh.below_poverty_line if x) / len(hh),
                                    "published": float(imp.poverty[d.name][0])}
            n_working = sum(1 for b in people.band if b in working)
            published_labour = imp.labour[d.name]
            m["base"][d.name] = {"lfs_base_scaled": float(sum(published_labour.values()) * 1000 * f),
                                 "population_15_64": n_working}
            status_counts = Counter(lab.status[i] for i in range(len(people)) if people.band[i] in working)
            total_published = sum(published_labour.values())
            m["labour"][d.name] = {k: {"generated": status_counts[i] / n_working if n_working else None,
                                       "published": float(published_labour[k] / total_published)}
                                   for i, k in enumerate(LABOUR_STATUSES)}
            m["vehicles"][d.name] = {
                "car": {"generated": sum(hh.owns_car) / len(hh), "published": float(imp.vehicles[d.name][0])},
                "motorcycle": {"generated": sum(hh.owns_motorcycle) / len(hh),
                               "published": float(imp.vehicles[d.name][1])}}
            for cell, v in imp.persons[d.name]["cells"].items():
                fd_pop[0][(d.name, *cell)] = v
                fd_pop[1][(d.name, *cell)] = generated[cell]
            for i in range(len(people)):
                if lab.sector[i]:
                    s = SEXES[people.sex[i]]
                    fd_sector[1][(s, lab.sector[i])] = fd_sector[1].get((s, lab.sector[i]), 0) + 1
                    fd_job[1][(s, lab.job[i])] = fd_job[1].get((s, lab.job[i]), 0) + 1
            metrics["districts"][d.name] = {
                "persons": len(people), "households": len(hh), "trips": len(tr) if tr is not None else 0,
                "polygon_vertices": areas[d.name].vertices, "tries_per_home": hh.home_tries / len(hh),
                "seconds": round(time.monotonic() - td, 3)}
    finally:
        for w in writers.values():
            w.close()

    # 6. checks
    written_columns = {t: [c for c, _, _ in bundle.COLUMNS[t]] for t in names}
    pop_fd = checks.feasibility_diversity(*fd_pop)
    sector_fd = checks.feasibility_diversity(*fd_sector)
    job_fd = checks.feasibility_diversity(*fd_job)
    covered = sum(x["persons"] for x in (pop_fd, sector_fd, job_fd))
    fd = {"population_cells": pop_fd, "sector_by_sex": sector_fd, "occupation_by_sex": job_fd,
          "feasibility": sum(x["feasibility"] * x["persons"] for x in (pop_fd, sector_fd, job_fd)) / covered,
          "diversity": sum(x["diversity"] * x["persons"] for x in (pop_fd, sector_fd, job_fd)) / covered,
          "not_covered_by_any_table": checks.NOT_COVERED,
          "note": "the published cross-tables are the ones generation copies: 1.0 at fraction 1 by construction"}
    rep = checks.report(settings.region, version, [
        checks.match_cells(m["cells"], settings.checks.match_cell_tolerance),
        checks.match_totals(m["totals"], f),
        checks.forbidden_columns(imp.dropped, written_columns),
        checks.report_only("household_size", "by construction", m["size"]),
        checks.report_only("relative_poverty", "independent", m["rel"]),
        checks.report_only("absolute_poverty", "independent", m["abs"] if settings.poverty_line is not None
                           else "not evaluated: OQ-4"),
        checks.report_only("labour_working_age_base", "independent", m["base"]),
        checks.report_only("income", "by construction", m["income"]),
        checks.report_only("labour", "by construction", m["labour"]),
        checks.report_only("vehicles", "by construction", m["vehicles"]),
        checks.report_only("feasibility_diversity", "by construction", fd),
        checks.report_only("style_association", "independent",
                           _style_association(tables) if settings.driving_style_shares is not None
                           else "not evaluated: driving_style is null (OQ-6)"),
        checks.report_only("trip_model_gate", "independent", {"trips_written": model is not None,
                                                               "reasons": sorted(reasons)}),
    ])
    (work / "checks.json").write_bytes(bundle.dump_json(rep))
    metrics.update(peak_rss_mb=_peak_rss_mb(), machine=platform.machine(), cpu_flags=_cpu_flags(),
                   python=platform.python_version(), total_seconds=round(time.monotonic() - t0, 3))
    (work / "build-metrics.json").write_bytes(bundle.dump_json(metrics))
    bad = checks.failed(rep)
    if bad:
        raise PopulationChecksFailed(f"checks failed: {bad}; see {work / 'checks.json'}; no bundle written (R5.5)")

    # 7. bundle
    staged = bundle.stage(final)
    try:
        for t in names:
            shutil.copyfile(tables / f"{t}.parquet", staged / f"{t}.parquet")
        (staged / "checks.json").write_bytes(bundle.dump_json(rep))
        (staged / "lineage.json").write_bytes(bundle.dump_json(lin))
        used = [srcs.by_id()[sid] for sid in sorted(settings.source_ids())]
        (staged / "ATTRIBUTION.txt").write_bytes(bundle.attribution(used, settings.polygons.network).encode("utf-8"))
        (staged / "inputs").mkdir()
        shutil.copyfile(settings_path, staged / "inputs" / "settings.yaml")
        shutil.copyfile(sources_path, staged / "inputs" / "sources.yaml")
        if trip_model is not None:
            shutil.copyfile(trip_model, staged / "inputs" / "trip-model.yaml")
        row_hashes, rows = {}, {}
        for t in names:
            row_hashes[t], rows[t] = rowhash.file_row_hash(staged / f"{t}.parquet")
            if rows[t] != writers[t].rows:
                raise AssertionError(f"{t}: {rows[t]} rows read back, {writers[t].rows} written")
        man = bundle.manifest(settings=settings, version=version, polygons=poly_info, rows=rows,
                              trips={"written": model is not None, "reasons": reasons}, row_hashes=row_hashes,
                              files=bundle.file_hashes(staged))
        (staged / "manifest.json").write_bytes(bundle.dump_json(man))
        bundle.publish(staged, final)
    except BaseException:
        bundle.discard(staged)
        raise
    summary = {"event": "build_completed", "version": version, "bundle": str(final), "rows": rows,
               "trips_written": model is not None, "manifest_sha256": sources.sha256_file(final / "manifest.json"),
               "metrics": metrics}
    if own_work:
        shutil.rmtree(work, ignore_errors=True)
    return summary


def _style_association(tables: Path) -> dict:
    """Bias-corrected Cramer's V between driving style and income decile, job and age band (R5.4, OQ-13)."""
    import pyarrow.parquet as pq

    from simkit.pop import checks

    hf, pf = pq.ParquetFile(tables / "households.parquet"), pq.ParquetFile(tables / "persons.parquet")
    incomes = []
    for g in range(hf.num_row_groups):
        incomes += hf.read_row_group(g, columns=["income_rm_per_month"]).column(0).to_pylist()
    cuts = checks.deciles(incomes)
    pairs = {"income_decile": Counter(), "job": Counter(), "age_band": Counter()}
    if hf.num_row_groups != pf.num_row_groups:
        raise AssertionError("households and persons have different numbers of row groups")
    for g in range(pf.num_row_groups):
        inc = hf.read_row_group(g, columns=["income_rm_per_month"]).column(0).to_pylist()
        p = pf.read_row_group(g, columns=["household_id", "driving_style", "job", "age_band"]).to_pydict()
        for hid, st, job, band in zip(p["household_id"], p["driving_style"], p["job"], p["age_band"], strict=True):
            pairs["income_decile"][(st, checks.decile_of(inc[int(hid[4:]) - 1], cuts))] += 1
            pairs["job"][(st, job or "none")] += 1
            pairs["age_band"][(st, band)] += 1
    out = {}
    for name, counts in pairs.items():
        rows = sorted({a for a, _ in counts}, key=str)
        cols = sorted({b for _, b in counts}, key=str)
        out[name] = checks.cramers_v([[counts[(r, c)] for c in cols] for r in rows])
    return {"cramers_v": out, "method": "bias-corrected (Bergsma 2013); deciles of the region's households; a null "
                                        "job is its own category"}


def cmd_build(args: argparse.Namespace) -> int:
    summary = build(Path(args.settings), args.version, args.out,
                    Path(args.trip_model) if args.trip_model else None, Path(args.work) if args.work else None)
    _print(summary)
    return 0


# ---------------------------------------------------------------- parser


def add_parser(sub) -> None:
    from typing import get_args

    from simkit.pop.config import Shape

    pop = sub.add_parser("pop", help="the synthetic population generator (M5a)")
    psub = pop.add_subparsers(dest="pop_command", required=True)

    p = psub.add_parser("inspect", help="print a table's columns, years and names; no sources file needed")
    p.add_argument("--file", required=True)
    p.add_argument("--shape", required=True, choices=list(get_args(Shape)))
    p.set_defaults(func=cmd_inspect)

    p = psub.add_parser("check-sources", help="hash and read every source the settings use")
    p.add_argument("--settings", required=True)
    p.set_defaults(func=cmd_check_sources)

    p = psub.add_parser("build", help="build a population version into a local store")
    p.add_argument("--settings", required=True)
    p.add_argument("--version", required=True, help="<region code>-<data year>-v<N> (D13)")
    p.add_argument("--out", required=True, help="local store folder, laid out like the bucket")
    p.add_argument("--trip-model", help="trip model YAML; without it, or if it fails the gate, no trips")
    p.add_argument("--work", help="work folder (default: a temporary folder, kept on failure)")
    p.set_defaults(func=cmd_build)
