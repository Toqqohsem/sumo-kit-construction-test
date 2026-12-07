"""Verify the golden bundles and run SUMO over each world's window (M2 task 5; M5b design §11).

Usage (inside the simulation image): python check_bundles.py <golden dir> [<scenario fixtures dir>]
For the network bundle and every world bundle: check each file's SHA-256 against its manifest,
then run SUMO on the golden network with the world's routes over depart_range_s and print the
statistic output. Exit non-zero if a hash differs or SUMO fails.

A world whose vehicles name persona types (M5b's w2 worlds) runs with the golden persona file, which
`personas.write` makes from golden-mix-v0 in the scenario fixtures (`<golden>/../fixtures/scenario` by default),
as a session's personas hook would. M2's command mounts only the golden folder; then those worlds' hashes are still
checked, their SUMO run is skipped with a SKIP line, and the full check needs `sim/tests` mounted:
    docker run --rm --network none -v "$PWD/sim/tests:/s:ro" -v "$PWD/sim/tools:/t:ro" simkit:dev         python /t/check_bundles.py /s/golden
"""

import gzip
import hashlib
import json
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

from simkit.scenario import defaults, library, personas

PERSONA_LIBRARY = "golden-mix-v0"


def check_hashes(bundle: Path) -> dict:
    manifest = json.loads((bundle / "manifest.json").read_text(encoding="utf-8"))
    for rel, expected in manifest["sha256"].items():
        actual = hashlib.sha256((bundle / rel).read_bytes()).hexdigest()
        if actual != expected:
            raise SystemExit(f"HASH MISMATCH {bundle / rel}: manifest {expected}, file {actual}")
    print(f"{bundle.name}: {len(manifest['sha256'])} file hashes match")
    return manifest


def names_personas(routes: Path) -> bool:
    with gzip.open(routes, "rt", encoding="utf-8") as f:
        return 'type="persona.' in f.read()


def main(golden: Path, scenarios: Path) -> int:
    net_dir = golden / "net"
    net_manifest = check_hashes(net_dir)
    net = net_dir / net_manifest["net_file"]
    for world in sorted((golden / "worlds").iterdir()):
        m = check_hashes(world)
        begin, end = m["depart_range_s"]
        routes = world / m["routes_file"]
        with tempfile.TemporaryDirectory() as tmp:
            stats = Path(tmp) / "stats.xml"
            cmd = ["sumo", "-n", str(net), "-r", str(routes), "--begin", str(begin),
                   "--end", str(end), "--seed", "1", "--no-step-log", "true", "--statistic-output", str(stats)]
            if names_personas(routes):
                if not (scenarios / "personas").is_dir():
                    print(f"{world.name}: SKIP the SUMO run: its vehicles name persona types, and the scenario "
                          f"fixtures are not at {scenarios} (mount sim/tests; see the docstring)")
                    continue
                lib = library.load("personas", PERSONA_LIBRARY, scenarios, "golden")
                cmd += ["-a", str(personas.write(lib, defaults.load(), {}, Path(tmp) / "personas.add.xml"))]
            res = subprocess.run(cmd, capture_output=True, text=True)
            if res.returncode != 0:
                print(res.stderr[-2000:])
                raise SystemExit(f"SUMO failed on {world.name}: exit {res.returncode}")
            root = ET.parse(stats).getroot()
            v, t, s = root.find("vehicles").attrib, root.find("teleports").attrib, root.find("safety").attrib
            print(f"{world.name}: begin {begin} end {end}; loaded {v['loaded']} inserted {v['inserted']} "
                  f"running {v['running']} waiting {v['waiting']}; teleports {t['total']}; "
                  f"collisions {s['collisions']}; warnings {res.stderr.count('Warning')}")
    return 0


if __name__ == "__main__":
    here = Path(sys.argv[1])
    sys.exit(main(here, Path(sys.argv[2]) if len(sys.argv) > 2 else here.resolve().parent / "fixtures" / "scenario"))
