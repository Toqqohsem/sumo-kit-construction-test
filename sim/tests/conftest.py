"""Shared pytest helpers. Every test module must import without SUMO (R12.2).

`make_golden_store` lays the committed golden bundles out as a store (the same layout
sim/tools/golden_store.sh builds for the image) and writes studies/<study>/variants.jsonl.
"""

import hashlib
import json
import shutil
from pathlib import Path

import pytest

from simkit.ids import variant_id_from_dict

GOLDEN = Path(__file__).resolve().parent / "golden"
STUDY = "golden"
WORLDS = ("w1", "w1-overload", "w2-dry", "w2-storm")  # w2: M5b design §11


def golden_variant(world: str = "w1", seed: int = 1, **overrides) -> dict:
    data = {
        "study_id": STUDY,
        "seed": seed,
        "scenario": {
            "region": "golden",
            "network_version": "v1",
            "population": "golden-synthetic",
            "site": "golden",
            "window": {"start": "22:00", "end": "22:15"},
            "world_id": f"golden-{world}",
        },
    }
    scenario_keys = {"region", "network_version", "population", "site", "window", "world_id", "condition"}
    for k, v in overrides.items():
        if k in scenario_keys:
            data["scenario"][k] = v
        else:
            data[k] = v
    data["variant_id"] = variant_id_from_dict(data)
    return data


def make_golden_store(root: Path, variants: list[dict] | None = None) -> Path:
    shutil.copytree(GOLDEN / "net", root / "inputs" / "net" / "golden" / "v1")
    for world in WORLDS:
        shutil.copytree(GOLDEN / "worlds" / world, root / "worlds" / f"golden-{world}")
    study = root / "studies" / STUDY
    study.mkdir(parents=True)
    lines = [json.dumps(v, ensure_ascii=False) for v in (variants or [golden_variant()])]
    (study / "variants.jsonl").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return root


# ---------------------------------------------------------------- M5b golden runs (M5b design §11)

SCENARIO_FIXTURES = Path(__file__).resolve().parent / "fixtures" / "scenario"
M5B_PERSONAS = "golden-mix-v0"
M5B_WORLDS = {"dry": "w2-dry", "golden-storm-v0": "w2-storm"}  # condition -> golden world
M5B_DELIVERY = {"fleet": "golden-mixer-v0", "count": 3, "origin": "golden-yard", "gate": "east",
                "first_departure": "22:01", "headway_min": 2.0}
M5B_LIBRARIES = ("personas/golden-mix-v0", "fleets/golden-mixer-v0", "conditions/golden-storm-v0", "origins/golden")


def m5b_variants(seed: int = 1) -> list[dict]:
    """Per condition, one delivery run (3 x golden-mixer-v0 from 22:01, 2-minute headway, gate east) and its
    baseline. scenarios/studies/golden-m5b.yaml expands to the same variant ids (test_golden_studies.py)."""
    out = []
    for condition, world in M5B_WORLDS.items():
        for baseline in (False, True):
            out.append(golden_variant(world=world, seed=seed, condition=condition, personas=M5B_PERSONAS,
                                      baseline=baseline, deliveries=[] if baseline else [dict(M5B_DELIVERY)]))
    return out


def place_libraries(root: Path, study: str = STUDY, keys: tuple[str, ...] = M5B_LIBRARIES) -> dict[str, bytes]:
    """Put library fixtures in a store as `sim study start` does: each file under studies/<id>/libraries/, then
    the manifest of their SHA-256s."""
    from simkit.scenario import transfer

    files = {k: (SCENARIO_FIXTURES / f"{k}.yaml").read_bytes() for k in keys}
    base = root / transfer.prefix(study)
    for k, data in files.items():
        (base / f"{k}.yaml").parent.mkdir(parents=True, exist_ok=True)
        (base / f"{k}.yaml").write_bytes(data)
    (base / transfer.MANIFEST).write_bytes(transfer.manifest_bytes(files))
    return files


def rehash(bundle: Path) -> None:
    """Recompute every sha256 in a bundle's manifest after a test edited its files."""
    manifest = json.loads((bundle / "manifest.json").read_text(encoding="utf-8"))
    for rel in manifest["sha256"]:
        manifest["sha256"][rel] = hashlib.sha256((bundle / rel).read_bytes()).hexdigest()
    (bundle / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")


@pytest.fixture
def golden_store(tmp_path):
    return make_golden_store(tmp_path / "store")


# ---------------------------------------------------------------- fake sumo (design §13)

FIXTURES = Path(__file__).resolve().parent / "fixtures" / "sumo-1.28.0"

FAKE_SUMO = r'''#!/usr/bin/env python3
"""Fake `sumo` for host tests: replays recorded SUMO 1.28.0 outputs (design §13)."""
import os, shutil, sys, time
import xml.etree.ElementTree as ET
from pathlib import Path

args = sys.argv[1:]
if "--version" in args:
    print("Eclipse SUMO sumo 1.28.0")
    print(" Build features: fake replay of recorded outputs")
    sys.exit(0)
if os.environ.get("FAKE_SUMO_IGNORE_TERM"):
    import signal
    signal.signal(signal.SIGTERM, signal.SIG_IGN)  # M4 task 5: a SUMO that only SIGKILL stops
if os.environ.get("FAKE_SUMO_SLEEP"):
    time.sleep(float(os.environ["FAKE_SUMO_SLEEP"]))
cfg = Path(args[args.index("-c") + 1]).resolve()
work = cfg.parent
opts = {el.tag: el.get("value") for section in ET.parse(cfg).getroot() for el in section}
keys = ("tripinfo-output", "statistic-output", "vehroute-output", "device.ssm.file")
outputs = [opts[k] for k in keys if opts.get(k)]
for add in filter(None, (opts.get("additional-files") or "").split(",")):
    p = work / add
    if p.is_file():
        outputs += [el.get("file") for el in ET.parse(p).getroot() if el.get("file")]
case = Path(os.environ["FAKE_SUMO_CASE"])
drop, trunc = os.environ.get("FAKE_SUMO_DROP"), os.environ.get("FAKE_SUMO_TRUNCATE")
print(f"Loading configuration ... done.")
for name in dict.fromkeys(outputs):
    if name == drop:
        continue
    if (case / name).is_file():
        shutil.copyfile(case / name, work / name)
    if name == trunc and (work / name).is_file():
        data = (work / name).read_bytes()
        (work / name).write_bytes(data[: len(data) // 2])
for i in range(int(os.environ.get("FAKE_SUMO_LINES", "0"))):
    print(f"console line {i}")
if os.environ.get("FAKE_SUMO_WARN"):
    print(os.environ["FAKE_SUMO_WARN"])
code = int(os.environ.get("FAKE_SUMO_EXIT", "0"))
if code:
    print("Error: fake SUMO failure")
sys.exit(code)
'''


@pytest.fixture
def fake_sumo(tmp_path, monkeypatch):
    """Put a fake `sumo` first on PATH. Call the fixture with a fixture case and FAKE_SUMO_* settings."""
    import os

    bindir = tmp_path / "fakebin"
    bindir.mkdir()
    script = bindir / "sumo"
    script.write_text(FAKE_SUMO, encoding="utf-8")
    script.chmod(0o755)
    monkeypatch.setenv("PATH", f"{bindir}{os.pathsep}{os.environ.get('PATH', '')}")
    for k in [k for k in os.environ if k.startswith("FAKE_SUMO_")]:
        monkeypatch.delenv(k)

    def use(case: str = "w1-xml", **settings):
        monkeypatch.setenv("FAKE_SUMO_CASE", str(FIXTURES / case))
        for k, v in settings.items():
            monkeypatch.setenv(f"FAKE_SUMO_{k.upper()}", str(v))
        return script

    use()
    return use
