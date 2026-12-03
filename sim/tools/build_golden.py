"""Build the golden network bundle and world bundles from sim/tests/golden/src (M2 task 5).

Run inside the simulation image (it needs netconvert and simkit):
    docker run --rm --network none -v "$PWD/sim/tests/golden:/g" simkit:dev python /t/build_golden.py /g
Writes net/ and worlds/<w>/ in the bundle contract of design §4.3. Every file is written
byte-reproducibly (netconvert's dated header comment stripped; gzip with mtime 0), so a
rebuild from the same sources and SUMO gives the same SHA-256s. All data is synthetic.
"""

import gzip
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import sumolib

from simkit.models import TIME_BASE, NetworkManifest, WorldManifest

REGION = "golden"
NETWORK_VERSION = "v1"
SITE = "golden"
GATE_EDGE_LANE = "CG_0"
DETECTOR_LENGTH_M = 120.0
WINDOW_S = (79200.0, 80100.0)  # 22:00-22:15 MYT
WORLDS = {"w1": "w1.rou.xml", "w1-overload": "w1-overload.rou.xml"}

NETCONVERT = [
    "netconvert",
    "--node-files", "nodes.nod.xml",
    "--edge-files", "edges.edg.xml",
    "--lefthand", "true",
    "--output-file", "net.net.xml",
]


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_gz(data: bytes, dest: Path) -> None:
    with open(dest, "wb") as raw, gzip.GzipFile(filename="", mode="wb", fileobj=raw, mtime=0) as gz:
        gz.write(data)


def strip_header_comment(xml: str) -> str:
    """Drop SUMO's leading generated-on comment so rebuilds are byte-identical."""
    return re.sub(r"\A(<\?xml[^>]*\?>\s*)<!--.*?-->\s*", r"\1", xml, count=1, flags=re.S)


def tool_version(cmd: str) -> str:
    first = subprocess.run([cmd, "--version"], capture_output=True, text=True, check=True).stdout.splitlines()[0]
    m = re.search(r"(\d+\.\d+\.\d+)", first)  # "Eclipse SUMO netconvert 1.28.0" -> "1.28.0"
    if not m:
        raise SystemExit(f"cannot read a version from: {first!r}")
    return m.group(1)


def build_network(golden: Path) -> Path:
    src = golden / "src"
    out = golden / "net"
    if out.exists():
        shutil.rmtree(out)
    (out / "sites" / SITE).mkdir(parents=True)
    with tempfile.TemporaryDirectory() as tmp:
        for f in ("nodes.nod.xml", "edges.edg.xml"):
            shutil.copy(src / f, tmp)
        subprocess.run(NETCONVERT, cwd=tmp, check=True, capture_output=True, text=True)
        xml = strip_header_comment(Path(tmp, "net.net.xml").read_text(encoding="utf-8"))
        Path(tmp, "net.net.xml").write_text(xml, encoding="utf-8")
        net = sumolib.net.readNet(str(Path(tmp, "net.net.xml")))
        geo = net.hasGeoProj()
        lane_len = round(net.getLane(GATE_EDGE_LANE).getLength(), 2)
        write_gz(xml.encode("utf-8"), out / "net.net.xml.gz")

    gates = [{
        "id": "east.a1",
        "gate": "east",
        "lanes": [GATE_EDGE_LANE],
        "pos": round(lane_len - DETECTOR_LENGTH_M, 2),
        "end_pos": lane_len,
    }]
    gates_path = out / "sites" / SITE / "gates.json"
    gates_path.write_text(json.dumps(gates, indent=2) + "\n", encoding="utf-8", newline="\n")

    manifest = NetworkManifest(
        region=REGION,
        version=NETWORK_VERSION,
        net_file="net.net.xml.gz",
        netconvert_version=tool_version("netconvert"),
        geo_referenced=geo,
        sites=[SITE],
        sha256={"net.net.xml.gz": sha256(out / "net.net.xml.gz"), f"sites/{SITE}/gates.json": sha256(gates_path)},
    )
    (out / "manifest.json").write_text(manifest.model_dump_json(indent=2) + "\n", encoding="utf-8", newline="\n")
    print(f"net: {out} lane {GATE_EDGE_LANE} length {lane_len} m, geo_referenced={geo}")
    return out


def build_world(golden: Path, name: str, src_file: str, sumo_version: str) -> Path:
    out = golden / "worlds" / name
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    write_gz((golden / "src" / src_file).read_bytes(), out / "routes.rou.xml.gz")
    manifest = WorldManifest(
        world_id=f"golden-{name}",
        region=REGION,
        network_version=NETWORK_VERSION,
        population_version="golden-synthetic",
        condition="dry",
        seed=1,
        sumo_version=sumo_version,
        time_base=TIME_BASE,
        depart_range_s=WINDOW_S,
        routes_file="routes.rou.xml.gz",
        sha256={"routes.rou.xml.gz": sha256(out / "routes.rou.xml.gz")},
    )
    (out / "manifest.json").write_text(manifest.model_dump_json(indent=2) + "\n", encoding="utf-8", newline="\n")
    print(f"world: {out}")
    return out


def main(golden: Path) -> int:
    build_network(golden)
    sumo_version = tool_version("sumo")
    for name, src in WORLDS.items():
        build_world(golden, name, src, sumo_version)
    return 0


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1])))
