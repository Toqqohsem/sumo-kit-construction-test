"""Verify the golden bundles and run SUMO over each world's window (M2 task 5).

Usage (inside the simulation image): python check_bundles.py <golden dir>
For the network bundle and every world bundle: check each file's SHA-256 against its manifest,
then run SUMO on the golden network with the world's routes over depart_range_s and print the
statistic output. Exit non-zero if a hash differs or SUMO fails.
"""

import hashlib
import json
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path


def check_hashes(bundle: Path) -> dict:
    manifest = json.loads((bundle / "manifest.json").read_text(encoding="utf-8"))
    for rel, expected in manifest["sha256"].items():
        actual = hashlib.sha256((bundle / rel).read_bytes()).hexdigest()
        if actual != expected:
            raise SystemExit(f"HASH MISMATCH {bundle / rel}: manifest {expected}, file {actual}")
    print(f"{bundle.name}: {len(manifest['sha256'])} file hashes match")
    return manifest


def main(golden: Path) -> int:
    net_dir = golden / "net"
    net_manifest = check_hashes(net_dir)
    net = net_dir / net_manifest["net_file"]
    for world in sorted((golden / "worlds").iterdir()):
        m = check_hashes(world)
        begin, end = m["depart_range_s"]
        with tempfile.TemporaryDirectory() as tmp:
            stats = Path(tmp) / "stats.xml"
            cmd = ["sumo", "-n", str(net), "-r", str(world / m["routes_file"]), "--begin", str(begin),
                   "--end", str(end), "--seed", "1", "--no-step-log", "true", "--statistic-output", str(stats)]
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
    sys.exit(main(Path(sys.argv[1])))
