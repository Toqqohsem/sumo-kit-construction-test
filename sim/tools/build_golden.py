"""Build the golden network bundle and world bundles from sim/tests/golden/src (M2 task 5; M5b design §11).

Run inside the simulation image (it needs netconvert, SUMO and simkit):
    docker run --rm --network none -v "$PWD/sim/tests:/s" -v "$PWD/sim/tools:/t:ro" simkit:dev \
        python /t/build_golden.py /s/golden
Writes net/ and worlds/<w>/ in the bundle contract of M2 design §4.3. Every file is written
byte-reproducibly (SUMO's dated header comment stripped; gzip with mtime 0), so a
rebuild from the same sources and SUMO gives the same SHA-256s. All data is synthetic.

- w1 and w1-overload: the source route file, gzipped (M2).
- w2-dry and w2-storm (M5b): SUMO runs w2's demand with the persona file that `personas.write` makes from the
  invented library golden-mix-v0, and the world keeps the vehroute output with exit times and speed factors, sorted by
  departure. So the world records each vehicle's drawn member type and speed factor (R2.5). The two worlds hold the
  same routes and differ only in their manifest's condition. The persona library is read from the scenario fixtures,
  `<golden>/../fixtures/scenario` unless a second argument names another folder.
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
from simkit.scenario import defaults, library, personas

REGION = "golden"
NETWORK_VERSION = "v1"
SITE = "golden"
GATE_EDGE_LANE = "CG_0"
DETECTOR_LENGTH_M = 120.0
WINDOW_S = (79200.0, 80100.0)  # 22:00-22:15 MYT
WORLDS = {"w1": "w1.rou.xml", "w1-overload": "w1-overload.rou.xml"}
# M5b: worlds SUMO runs with the golden persona library; name -> (source, manifest condition).
PERSONA_LIBRARY = "golden-mix-v0"
SIM_WORLDS = {"w2-dry": ("w2.rou.xml", "dry"), "w2-storm": ("w2.rou.xml", "golden-storm-v0")}
WORLD_SEED = 1
PERSONA_PIN = "w2.personas.sha256"  # in src/: the persona fixture the w2 worlds were drawn from
VEHICLE = re.compile(r"    <vehicle .*?</vehicle>\n", re.S)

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


def persona_file(scenarios: Path, dest: Path) -> Path:
    """The persona types and distribution of the golden library, as a session's personas hook writes them, with no
    condition factors (the world runs dry; golden-storm-v0 has no vehicle-type factors)."""
    lib = library.load("personas", PERSONA_LIBRARY, scenarios, REGION)
    return personas.write(lib, defaults.load(), {}, dest)


def sort_by_departure(xml: str) -> str:
    """SUMO writes vehroute records in arrival order; a route file must be sorted by departure. Sort the records by
    (depart, id), keeping each record's text as SUMO wrote it."""
    first = xml.index("    <vehicle ")
    end = xml.rindex("</routes>")
    blocks = VEHICLE.findall(xml, first, end)
    if VEHICLE.sub("", xml[first:end]).strip():
        raise SystemExit("vehroute output holds something besides <vehicle> records; refusing to sort it")

    def key(block: str) -> tuple[float, str]:
        return float(re.search(r' depart="([^"]+)"', block).group(1)), re.search(r' id="([^"]+)"', block).group(1)

    return xml[:first] + "".join(b + "\n" for b in sorted(blocks, key=key)) + xml[end:]


def run_world(golden: Path, src_file: str, scenarios: Path) -> bytes:
    """Run SUMO over a world's demand and return its vehroute output, header stripped and sorted by departure."""
    with tempfile.TemporaryDirectory() as tmp:
        add = persona_file(scenarios, Path(tmp, "personas.add.xml"))
        out = Path(tmp, "vehroutes.xml")
        cmd = ["sumo", "-n", str(golden / "net" / "net.net.xml.gz"), "-a", str(add),
               "-r", str(golden / "src" / src_file), "--begin", str(int(WINDOW_S[0])), "--seed", str(WORLD_SEED),
               "--no-step-log", "true",
               "--vehroute-output", str(out), "--vehroute-output.exit-times", "true",
               "--vehroute-output.speedfactor", "true"]
        res = subprocess.run(cmd, capture_output=True, text=True)
        if res.returncode != 0:
            raise SystemExit(f"SUMO failed on {src_file}: exit {res.returncode}\n{res.stderr[-2000:]}")
        xml = sort_by_departure(strip_header_comment(out.read_text(encoding="utf-8")))
    departs = [float(d) for d in re.findall(r'<vehicle [^>]*? depart="([^"]+)"', xml)]
    if not departs or departs[0] < WINDOW_S[0] or departs[-1] >= WINDOW_S[1]:
        raise SystemExit(f"{src_file}: departures {departs[:1]}..{departs[-1:]} are not inside {WINDOW_S}")
    print(f"vehroutes of {src_file}: {len(departs)} vehicles, departing {departs[0]}-{departs[-1]}")
    return xml.encode("utf-8")


def build_world(golden: Path, name: str, routes: bytes, sumo_version: str, condition: str = "dry") -> Path:
    out = golden / "worlds" / name
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    write_gz(routes, out / "routes.rou.xml.gz")
    manifest = WorldManifest(
        world_id=f"golden-{name}",
        region=REGION,
        network_version=NETWORK_VERSION,
        population_version="golden-synthetic",
        condition=condition,
        seed=WORLD_SEED,
        sumo_version=sumo_version,
        time_base=TIME_BASE,
        depart_range_s=WINDOW_S,
        routes_file="routes.rou.xml.gz",
        sha256={"routes.rou.xml.gz": sha256(out / "routes.rou.xml.gz")},
    )
    (out / "manifest.json").write_text(manifest.model_dump_json(indent=2) + "\n", encoding="utf-8", newline="\n")
    print(f"world: {out}")
    return out


def main(golden: Path, scenarios: Path) -> int:
    build_network(golden)
    sumo_version = tool_version("sumo")
    for name, src in WORLDS.items():
        build_world(golden, name, (golden / "src" / src).read_bytes(), sumo_version)
    runs: dict[str, bytes] = {}
    for name, (src, condition) in SIM_WORLDS.items():
        if src not in runs:
            runs[src] = run_world(golden, src, scenarios)
        build_world(golden, name, runs[src], sumo_version, condition)
    # Pin the persona fixture the w2 worlds were drawn from: a host test fails when it changes without a rebuild.
    lib = library.path_for(scenarios, "personas", PERSONA_LIBRARY)
    pin = f"{sha256(lib)}  personas/{PERSONA_LIBRARY}.yaml\n"
    (golden / "src" / PERSONA_PIN).write_text(pin, encoding="utf-8", newline="\n")
    return 0


if __name__ == "__main__":
    here = Path(sys.argv[1])
    sys.exit(main(here, Path(sys.argv[2]) if len(sys.argv) > 2 else here.resolve().parent / "fixtures" / "scenario"))
