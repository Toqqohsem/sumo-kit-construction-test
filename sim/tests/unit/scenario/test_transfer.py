"""M5b task 8: libraries to runs, the hooks, the run context and the run record (R2.6, R2.7, R5.6, R6.2; design §4,
§10). Host-only, on M2's golden store and the invented golden libraries.
"""

import json
from pathlib import Path

import pytest
from conftest import golden_variant, make_golden_store

from simkit import assemble, bundles, config
from simkit.errors import InvalidInput, MissingInput
from simkit.models import RunInput, RunRecord
from simkit.scenario import transfer
from simkit.store import LocalStore

ROOT = Path(__file__).resolve().parents[4]
FIX = ROOT / "sim" / "tests" / "fixtures" / "scenario"
SCEN = ROOT / "scenarios"
DELIVERY = {"fleet": "golden-mixer-v0", "count": 3, "origin": "golden-yard", "gate": "east",
            "first_departure": "22:01", "headway_min": 2}
GOLDEN_FILES = {"personas/golden-mix-v0": "personas/golden-mix-v0.yaml",
                "fleets/golden-mixer-v0": "fleets/golden-mixer-v0.yaml",
                "conditions/golden-storm-v0": "conditions/golden-storm-v0.yaml",
                "origins/golden": "origins/golden.yaml"}


def store_with(tmp_path: Path, variant: dict, keys=tuple(GOLDEN_FILES), manifest=True) -> tuple[Path, RunInput]:
    root = make_golden_store(tmp_path / "store", [variant])
    lib = root / "studies" / variant["study_id"] / "libraries"
    files = {k: (FIX / GOLDEN_FILES[k]).read_bytes() for k in keys}
    for k, data in files.items():
        (lib / f"{k}.yaml").parent.mkdir(parents=True, exist_ok=True)
        (lib / f"{k}.yaml").write_bytes(data)
    if manifest:
        (lib / transfer.MANIFEST).write_bytes(transfer.manifest_bytes(files))
    return root, RunInput.model_validate(variant)


def test_manifest_bytes():
    m = json.loads(transfer.manifest_bytes({"b/x": b"2", "a/y": b"1"}))
    assert list(m) == ["a/y", "b/x"] and m["a/y"] == transfer.sha256(b"1")


def test_needs():
    run = RunInput.model_validate(golden_variant(personas="golden-mix-v0", deliveries=[DELIVERY]))
    assert transfer.needs(run) == [("personas", "golden-mix-v0"), ("fleets", "golden-mixer-v0"),
                                   ("origins", "golden")]
    assert transfer.needs(RunInput.model_validate(golden_variant())) == []


def test_fetch_loads_and_checks(tmp_path):
    root, run = store_with(tmp_path, golden_variant(personas="golden-mix-v0", deliveries=[DELIVERY]))
    libs = transfer.fetch(LocalStore(root), run, tmp_path / "w")
    assert libs.personas.id == "golden-mix-v0" and list(libs.fleets) == ["golden-mixer-v0"]
    assert libs.origins.id == "golden" and libs.condition is None and libs.closures is None
    assert set(libs.shas) == {"personas/golden-mix-v0", "fleets/golden-mixer-v0", "origins/golden"}
    assert (tmp_path / "w" / "inputs" / "libraries" / "personas" / "golden-mix-v0.yaml").is_file()
    assert transfer.fetch(LocalStore(root), RunInput.model_validate(golden_variant()), tmp_path / "w2") is None


def test_fetch_refusals(tmp_path):
    variant = golden_variant(personas="golden-mix-v0")
    root, run = store_with(tmp_path / "a", variant)
    (root / "studies" / "golden" / "libraries" / "personas" / "golden-mix-v0.yaml").write_bytes(b"id: tampered\n")
    with pytest.raises(InvalidInput, match="the manifest pins") as exc:
        transfer.fetch(LocalStore(root), run, tmp_path / "w")
    assert exc.value.exit_code == 2
    root, run = store_with(tmp_path / "b", variant, keys=("fleets/golden-mixer-v0",))
    with pytest.raises(MissingInput, match="lists no personas/golden-mix-v0") as exc:
        transfer.fetch(LocalStore(root), run, tmp_path / "w")
    assert exc.value.exit_code == 3
    root, run = store_with(tmp_path / "c", variant, manifest=False)
    with pytest.raises(MissingInput, match="manifest.json not found"):
        transfer.fetch(LocalStore(root), run, tmp_path / "w")


def test_a_closure_only_baseline_loads_the_study_wide_fleet_classes(tmp_path):
    variant = golden_variant(closures=[{"id": "kerb", "enabled": True}])
    root, run = store_with(tmp_path, variant, keys=("fleets/golden-mixer-v0",))
    libs = transfer.fetch(LocalStore(root), run, tmp_path / "w")
    assert libs.fleet_classes == ("truck",) and libs.closures is None  # no closure file: the hook exits 2
    root, run = store_with(tmp_path / "none", variant, manifest=False)
    assert transfer.fetch(LocalStore(root), run, tmp_path / "w2") == transfer.Libraries()


def test_golden_gate_lane_stays_undefined():
    # M4's redrive and Spot checks enable it and rely on exit 2 (M4 design §13 step 6; R5.6)
    for folder in (SCEN / "closures", FIX / "closures"):
        for path in folder.glob("*.yaml") if folder.is_dir() else []:
            assert "golden-gate-lane" not in path.read_text(encoding="utf-8"), path


# ---------------------------------------------------------------- the hooks through assemble, before SUMO


def assembled(tmp_path, **changes):
    root, run = store_with(tmp_path, golden_variant(**changes))
    s = LocalStore(root)
    inputs = bundles.fetch(s, bundles.load_variant(s, "golden", run.variant_id), tmp_path / "w")
    return assemble.assemble_session(inputs, config.load(), tmp_path / "w")


def test_personas_and_deliveries_in_a_session(tmp_path):
    a = assembled(tmp_path, personas="golden-mix-v0", deliveries=[DELIVERY])
    cfg = (tmp_path / "w" / "run.sumocfg").read_text(encoding="utf-8")
    assert "deliveries.rou.xml" in cfg and "personas.add.xml" in cfg
    info = a.scenario
    assert set(info.libraries) == {"personas/golden-mix-v0", "fleets/golden-mixer-v0", "origins/golden"}
    assert set(info.generated) == {"personas.add.xml", "deliveries.rou.xml"}
    assert (info.deliveries_planned, info.deliveries_due) == (3, 3) and info.calibrated is False
    assert info.sublane_params_active is False and info.fleet_mass_unknown == [] and info.condition_window_s is None


def test_no_library_no_scenario(tmp_path):
    assert assembled(tmp_path).scenario is None


def test_the_record_carries_the_scenario():
    assert "scenario" in RunRecord.model_fields and RunRecord.model_fields["scenario"].default is None
