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


CLOSURES = (b"id: golden\napproval: {by: golden fixture, date: '2026-12-07'}\nsources: []\n"
            b"closures:\n  - {id: kerb, approaches: [east.a1], source: assumption}\n")


def closure_store(tmp_path: Path, variant: dict, drop: tuple[str, ...] = ()) -> tuple[Path, RunInput]:
    """The golden store with the golden libraries and an invented closure file for site golden, in the manifest."""
    root, run = store_with(tmp_path, variant)
    lib = root / "studies" / variant["study_id"] / "libraries"
    (lib / "closures").mkdir()
    (lib / "closures" / "golden.yaml").write_bytes(CLOSURES)
    files = {k: (lib / f"{k}.yaml").read_bytes() for k in (*GOLDEN_FILES, "closures/golden")}
    (lib / transfer.MANIFEST).write_bytes(transfer.manifest_bytes(files))
    for k in drop:
        (lib / f"{k}.yaml").unlink()
    return root, run


def test_a_closure_only_baseline_fetches_the_closure_file_and_the_study_fleets(tmp_path):
    """Task 8 (review): a baseline closes what its variants close, so it loads the same file and classes."""
    on = [{"id": "kerb", "enabled": True}]
    root, base = closure_store(tmp_path / "b", golden_variant(closures=on, baseline=True))
    libs = transfer.fetch(LocalStore(root), base, tmp_path / "wb")
    assert [c.id for c in libs.closures.closures] == ["kerb"] and libs.fleet_classes == ("truck",)
    assert set(libs.shas) == {"closures/golden", "fleets/golden-mixer-v0"}
    root, var = closure_store(tmp_path / "v", golden_variant(closures=on, deliveries=[DELIVERY]))
    vlibs = transfer.fetch(LocalStore(root), var, tmp_path / "wv")
    assert vlibs.closures == libs.closures and vlibs.fleet_classes == libs.fleet_classes


def test_the_closure_hook_gets_the_fetched_file(tmp_path):
    """The fetched closure reaches closures.write: on the golden network every edge has one lane, so it exits 2."""
    root, run = closure_store(tmp_path, golden_variant(closures=[{"id": "kerb", "enabled": True}]))
    s = LocalStore(root)
    inputs = bundles.fetch(s, bundles.load_variant(s, "golden", run.variant_id), tmp_path / "w")
    with pytest.raises(InvalidInput, match="edge 'CG' has one lane") as exc:
        assemble.assemble_session(inputs, config.load(), tmp_path / "w")
    assert exc.value.exit_code == 2


def test_closure_side_files_missing_exit_2_never_3(tmp_path):
    """Design §4: for an enabled closure, a missing manifest, file or id exits 2 (review B6)."""
    on = [{"id": "kerb", "enabled": True}]
    root, run = closure_store(tmp_path / "a", golden_variant(closures=on), drop=("closures/golden",))
    libs = transfer.fetch(LocalStore(root), run, tmp_path / "wa")
    assert libs.closures is None and "closures/golden.yaml" in libs.closures_missing
    s = LocalStore(root)
    inputs = bundles.fetch(s, bundles.load_variant(s, "golden", run.variant_id), tmp_path / "wa2")
    with pytest.raises(InvalidInput, match="is listed in its manifest and missing") as exc:  # the hook names the cause
        assemble.assemble_session(inputs, config.load(), tmp_path / "wa2")
    assert exc.value.exit_code == 2
    root, run = closure_store(tmp_path / "b", golden_variant(closures=on), drop=("fleets/golden-mixer-v0",))
    with pytest.raises(InvalidInput, match="needs the study's fleet classes") as exc:
        transfer.fetch(LocalStore(root), run, tmp_path / "wb")
    assert exc.value.exit_code == 2


def test_a_manifest_that_is_not_json_exits_2(tmp_path):
    root, run = store_with(tmp_path, golden_variant(personas="golden-mix-v0"))
    (root / "studies" / "golden" / "libraries" / transfer.MANIFEST).write_bytes(b"{not json")
    with pytest.raises(InvalidInput, match="is not a JSON manifest") as exc:
        transfer.fetch(LocalStore(root), run, tmp_path / "w")
    assert exc.value.exit_code == 2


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


def test_the_type_check_runs_on_every_session(tmp_path):
    """R2.6 (review B2): a persona-typed world without its persona library exits 2 naming the types, before SUMO
    (which would exit 1, reported as exit 4)."""
    match = r"vehicle types named but not defined: \['persona\.passenger\.angry'"
    with pytest.raises(InvalidInput, match=match) as exc:
        assembled(tmp_path, world="w2-dry")
    assert exc.value.exit_code == 2


def test_the_record_carries_the_scenario():
    assert "scenario" in RunRecord.model_fields and RunRecord.model_fields["scenario"].default is None
