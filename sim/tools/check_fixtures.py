"""Confirm the committed fixtures came from simkit-assembled configs with exactly these hashes (task 11).

Usage (inside the simulation image): python check_fixtures.py <golden store> <fixtures dir>
Re-assembles every case in fixtures.json and checks (1) the fresh config's SHA-256 equals the one
recorded and (2) the config committed beside the fixture has the same SHA-256. Exit non-zero otherwise.
"""

import hashlib
import json
import sys
import tempfile
from pathlib import Path

from simkit import assemble, bundles, config
from simkit.store import LocalStore

CONFIGS = Path("/opt/simkit/tests/golden/configs")


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main(store_root: Path, fixtures: Path) -> int:
    meta = json.loads((fixtures / "fixtures.json").read_text())
    store = LocalStore(store_root)
    bad = 0
    for case, info in sorted(meta["cases"].items()):
        cfg = config.load(None if info["run_config"] == "packaged" else CONFIGS / info["run_config"])
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp)
            if info["variant_id"] is None:  # the MESO world case
                net = store_root / "inputs/net/golden/v1/net.net.xml.gz"
                routes = store_root / "worlds/golden-w1/routes.rou.xml.gz"
                fresh = assemble.assemble_world(net, routes, 79200, 80100, 1, cfg.config, work)
            else:
                run = bundles.load_variant(store, "golden", info["variant_id"])
                fresh = assemble.assemble_session(bundles.fetch(store, run, work), cfg, work).sumocfg
            fresh_sha = sha(fresh)
        committed_sha = sha(fixtures / case / info["config_file"])
        ok = fresh_sha == info["config_sha256"] == committed_sha
        bad += not ok
        print(f"{'OK ' if ok else 'BAD'} {case}: recorded {info['config_sha256'][:16]}, "
              f"fresh {fresh_sha[:16]}, committed {committed_sha[:16]} ({info['run_config']})")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1]), Path(sys.argv[2])))
