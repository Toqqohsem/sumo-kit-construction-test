"""osmium wrappers and the extract download (M3 design §1, §5; R1.2, R2.1-R2.3).

osmium-tool does the heavy work in C++: the boundary relations, their polygons, the clip and the sample of
node coordinates for the geo check. Python only reads small files it writes. Every call runs without
network access except `fetch` (R8.2).
"""

import hashlib
import http.client
import json
import shutil
import subprocess
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

from simkit.errors import InvalidInput, MissingInput, ToolFailed
from simkit.net import polygon
from simkit.net.region import Boundary

OSMIUM = "osmium"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(1 << 20):
            h.update(chunk)
    return h.hexdigest()


def _osmium(*args: str, timeout_s: float = 3600) -> subprocess.CompletedProcess:
    cmd = [OSMIUM, *args]
    try:
        out = subprocess.run(cmd, capture_output=True, text=True, errors="replace", timeout=timeout_s)
    except OSError as exc:
        raise MissingInput(f"osmium is not runnable: {exc}") from exc
    except subprocess.TimeoutExpired as exc:
        raise ToolFailed(f"osmium {args[0]} timed out after {timeout_s} s") from exc
    if out.returncode != 0:
        tail = " | ".join(out.stderr.strip().splitlines()[-5:])
        raise ToolFailed(f"osmium {args[0]} exit {out.returncode}: {tail}")
    return out


# ---------------------------------------------------------------- fetch (the only networked step)


@dataclass(frozen=True)
class Fetched:
    path: Path
    url: str
    sha256: str
    size_bytes: int
    fetched_at_utc: str


def fetch(url: str, out_dir: Path, timeout_s: float = 60) -> Fetched:
    """Download `url` to `out_dir/<basename>` with its SHA-256, and write `<basename>.fetch.json` beside it."""
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme not in ("https", "file"):  # file:// only for tests
        raise InvalidInput(f"extract URL must be https: {url}")
    name = Path(parsed.path).name
    if not name.endswith(".osm.pbf"):
        raise InvalidInput(f"extract URL must name a .osm.pbf file: {url}")
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / name
    if target.exists():  # a "-latest" URL fetched again must not replace an extract a region file pins
        raise InvalidInput(f"{target} exists: fetch into another folder, or move the old extract first")
    part = target.with_suffix(target.suffix + ".part")
    h = hashlib.sha256()
    size = 0
    req = urllib.request.Request(url, headers={"User-Agent": "simkit-net-fetch"})
    done = False
    try:
        with urllib.request.urlopen(req, timeout=timeout_s) as resp, open(part, "wb") as f:
            declared = resp.headers.get("Content-Length") if parsed.scheme == "https" else None
            while chunk := resp.read(1 << 20):
                f.write(chunk)
                h.update(chunk)
                size += len(chunk)
        # read() returns b"" on an early close without raising, so a short file would pass as complete.
        if parsed.scheme == "https" and (declared is None or int(declared) != size):
            raise MissingInput(f"download of {url} is incomplete: {size} bytes, Content-Length {declared}")
        part.replace(target)
        done = True
    except (OSError, http.client.HTTPException) as exc:
        raise MissingInput(f"download of {url} failed: {exc}") from exc
    finally:
        if not done:
            part.unlink(missing_ok=True)
    fetched = Fetched(target, url, h.hexdigest(), size, datetime.now(UTC).isoformat(timespec="seconds"))
    record = {"url": url, "file": name, "sha256": fetched.sha256, "size_bytes": size,
              "fetched_at_utc": fetched.fetched_at_utc}
    (out_dir / f"{name}.fetch.json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    return fetched


# ---------------------------------------------------------------- file facts


def version() -> str:
    first = _osmium("--version").stdout.splitlines()[0]  # "osmium version 1.18.0"
    return first.split()[-1]


def osm_timestamp(path: Path) -> tuple[str | None, str]:
    """The extract's OSM data timestamp and where it came from (R2.1).

    Geofabrik writes `osmosis_replication_timestamp` in the file header. Without it, the newest object
    timestamp is used, which osmium reads from the whole file.
    """
    header = _osmium("fileinfo", "-g", "header.option.osmosis_replication_timestamp", str(path)).stdout.strip()
    if header:
        return header, "header osmosis_replication_timestamp"
    last = _osmium("fileinfo", "-e", "-g", "data.timestamp.last", str(path)).stdout.strip()
    return (last or None), "newest object timestamp"


# ---------------------------------------------------------------- boundaries (R1.2, R1.3; D2)


def _relation_id(feature: dict) -> int | None:
    """The relation an `osmium export` area came from, or None for an area made from a closed way."""
    props = feature.get("properties", {})
    if props.get("@type") == "relation" and str(props.get("@id", "")).isdigit():
        return int(props["@id"])
    fid = str(feature.get("id", ""))
    if fid.startswith("r") and fid[1:].isdigit():
        return int(fid[1:])
    if fid.startswith("a") and fid[1:].isdigit() and int(fid[1:]) % 2 == 1:  # area id = 2 * relation id + 1
        return (int(fid[1:]) - 1) // 2
    return None


def boundaries(extract: Path, work: Path) -> tuple[list[Boundary], Path]:
    """Every `boundary=administrative` relation with its tags, and the file of polygons osmium could assemble.

    Relations are read from the relations themselves, so a boundary whose polygon does not assemble is still
    found by name; the build then stops on its missing polygon instead of reporting "no match" (`osmium
    export` leaves out an area it cannot assemble without an error). `polygons` reads only the wanted ones.
    """
    work.mkdir(parents=True, exist_ok=True)
    filtered = work / "boundaries.osm.pbf"
    _osmium("tags-filter", str(extract), "r/boundary=administrative", "-o", str(filtered), "-O", "--no-progress")
    rels_xml = work / "boundary-relations.osm"
    _osmium("cat", str(filtered), "-t", "relation", "-f", "osm", "-o", str(rels_xml), "-O", "--no-progress")
    found: list[Boundary] = []
    for _, el in ET.iterparse(rels_xml, events=("end",)):
        if el.tag != "relation":
            continue
        tags = {t.get("k"): t.get("v") for t in el.findall("tag")}
        if tags.get("boundary") == "administrative" and tags.get("name"):
            found.append(Boundary(int(el.get("id")), tags["name"], tags.get("admin_level"),
                                  tags.get("name:en"), tags.get("name:ms")))
        el.clear()

    geo = work / "boundaries.geojsonseq"
    _osmium("export", str(filtered), "--geometry-types=polygon", "-f", "geojsonseq", "--attributes=type,id",
            "--add-unique-id=type_id", "-o", str(geo), "-O", "--no-progress")
    return found, geo


def polygons(geo: Path, wanted: set[int]) -> dict[int, polygon.MultiPolygon]:
    """The polygons of the wanted relations, read line by line: a country's every admin boundary would not
    fit in memory as Python tuples, and a broken ring in some unrelated boundary must not stop the build."""
    polys: dict[int, polygon.MultiPolygon] = {}
    twice: set[int] = set()
    with open(geo, encoding="utf-8") as f:
        for line in f:
            line = line.lstrip("\x1e").strip()  # geojsonseq records start with RS (RFC 8142)
            if not line:
                continue
            feature = json.loads(line)
            rid = _relation_id(feature)
            if rid is None or rid not in wanted:
                continue
            if rid in polys:
                twice.add(rid)
            polys[rid] = polygon.from_geojson(feature["geometry"], f"relation {rid}")
    for rid in twice:  # never guess between two areas for one relation
        del polys[rid]
    return polys


# ---------------------------------------------------------------- clip (R2.3; D3)


def clip(extract: Path, districts: dict[int, polygon.MultiPolygon], out: Path, work: Path) -> None:
    """Clip to the region, keeping every way that crosses the boundary whole (complete_ways).

    One extract per district, all in one osmium run (one config file), then merged: `osmium extract --polygon`
    reads only a GeoJSON file's first feature, and the result for overlapping parts of one multipolygon is
    undefined, so the districts are never folded into one polygon. `osmium merge` writes each object once.
    """
    clip_dir = work / "clip"
    clip_dir.mkdir(parents=True, exist_ok=True)
    extracts = []
    for rid, mp in sorted(districts.items()):
        poly_file = clip_dir / f"r{rid}.geojson"
        polygon.write_geojson(mp, poly_file)
        extracts.append({"output": f"r{rid}.osm.pbf", "polygon": {"file_name": str(poly_file),
                                                                     "file_type": "geojson"}})
    config = clip_dir / "extracts.json"
    config.write_text(json.dumps({"directory": str(clip_dir), "extracts": extracts}, indent=2), encoding="utf-8")
    _osmium("extract", "--config", str(config), "--strategy", "complete_ways", str(extract), "-O", "--no-progress")
    parts = [str(clip_dir / e["output"]) for e in extracts]
    _osmium("merge", *parts, "-o", str(out), "-O", "--no-progress")


def to_osm_xml_gz(pbf: Path, out: Path) -> None:
    """OSM XML for netconvert, which reads OSM XML (the SUMO OSM import page: convert PBF first)."""
    _osmium("cat", str(pbf), "-o", str(out), "-O", "--no-progress")


# ---------------------------------------------------------------- node coordinates (geo check, R4.6)


def node_coordinates(extract: Path, node_ids: list[str], work: Path) -> dict[str, tuple[float, float]]:
    """{node id: (lon, lat)} for the given OSM node ids, read with `osmium getid` (a small file)."""
    if not node_ids:
        return {}
    work.mkdir(parents=True, exist_ok=True)
    ids_file = work / "geo-sample.ids"
    ids_file.write_text("".join(f"n{i}\n" for i in node_ids), encoding="utf-8")
    out = work / "geo-sample.osm"
    _osmium("getid", str(extract), "--id-file", str(ids_file), "-f", "osm", "-o", str(out), "-O", "--no-progress")
    coords: dict[str, tuple[float, float]] = {}
    for _, el in ET.iterparse(out, events=("end",)):
        if el.tag == "node" and el.get("lat") is not None:
            coords[el.get("id")] = (float(el.get("lon")), float(el.get("lat")))
        el.clear()
    return coords


def parse_way_geometries(osm_xml: Path, way_ids: set[str]) -> dict[str, list[tuple[str, float, float]]]:
    """{way id: [(node id, lon, lat), ...] in the way's node order} from an OSM XML file with the ways and nodes."""
    nodes: dict[str, tuple[float, float]] = {}
    refs: dict[str, list[str]] = {}
    for _, el in ET.iterparse(osm_xml, events=("end",)):
        if el.tag == "node" and el.get("lat") is not None:
            nodes[el.get("id")] = (float(el.get("lon")), float(el.get("lat")))
            el.clear()
        elif el.tag == "way":
            if el.get("id") in way_ids:
                refs[el.get("id")] = [nd.get("ref") for nd in el.findall("nd")]
            el.clear()
    return {w: [(n, *nodes[n]) for n in ns if n in nodes] for w, ns in refs.items()}


def way_geometries(extract: Path, way_ids: list[str], work: Path) -> dict[str, list[tuple[str, float, float]]]:
    """The listed ways' node coordinates, read with `osmium getid --add-referenced` (a small file)."""
    if not way_ids:
        return {}
    work.mkdir(parents=True, exist_ok=True)
    ids_file = work / "gate-ways.ids"
    ids_file.write_text("".join(f"w{i}\n" for i in way_ids), encoding="utf-8")
    out = work / "gate-ways.osm"
    _osmium("getid", str(extract), "--id-file", str(ids_file), "--add-referenced", "-f", "osm", "-o", str(out), "-O",
            "--no-progress")
    return parse_way_geometries(out, set(way_ids))


def copy(src: Path, dst: Path) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src, dst)
