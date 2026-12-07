"""The post-merge golden studies (M4 design §13, task 13; M5b design §11): each expands as the checklist expects."""

import hashlib
import json
from pathlib import Path

import pytest
import yaml
from conftest import GOLDEN, M5B_LIBRARIES, SCENARIO_FIXTURES, m5b_variants

from simkit import cli
from simkit.scenario import library

STUDIES = Path(__file__).resolve().parents[3] / "scenarios" / "studies"


def expand(name: str, tmp_path: Path) -> list[dict]:
    spec = STUDIES / f"{name}.yaml"
    if not spec.is_file():
        pytest.skip("scenarios/ is not in this checkout (inside the image)")
    out = tmp_path / f"{name}.jsonl"
    assert cli.main(["expand", "--spec", str(spec), "--out", str(out)]) == 0
    return [json.loads(line) for line in out.read_text(encoding="utf-8").splitlines()]


@pytest.mark.parametrize("name, runs", [("golden-m4", 3), ("golden-m4-twin", 3), ("golden-m4-redrive", 6),
                                        ("golden-m4-overload", 3), ("golden-m4-spot", 6), ("golden-m5b", 4)])
def test_run_counts(name, runs, tmp_path):
    variants = expand(name, tmp_path)
    assert len(variants) == runs
    assert all(v["study_id"] == name for v in variants)


def test_the_twin_has_the_same_variant_ids(tmp_path):
    ids = lambda name: [v["variant_id"] for v in expand(name, tmp_path)]  # noqa: E731
    assert ids("golden-m4") == ids("golden-m4-twin")


def test_spot_equals_redrive_apart_from_its_study_id(tmp_path):
    strip = lambda vs: [{k: v for k, v in x.items() if k != "study_id"} for x in vs]  # noqa: E731
    assert strip(expand("golden-m4-spot", tmp_path)) == strip(expand("golden-m4-redrive", tmp_path))


def test_redrive_has_three_runs_with_the_closure_on(tmp_path):
    variants = expand("golden-m4-redrive", tmp_path)
    assert sum(1 for v in variants if v["closures"][0]["enabled"]) == 3


def test_overload_uses_seeds_1_2_3_on_the_overload_world(tmp_path):
    variants = expand("golden-m4-overload", tmp_path)
    assert sorted(v["seed"] for v in variants) == [1, 2, 3]
    assert {v["scenario"]["world_id"] for v in variants} == {"golden-w1-overload"}


def test_golden_m4_runs_are_the_golden_worlds_baselines(tmp_path):
    variants = expand("golden-m4", tmp_path)
    assert all(v["baseline"] for v in variants)
    assert {v["scenario"]["world_id"] for v in variants} == {"golden-w1"}


def test_golden_m5b_runs_are_the_golden_tests_runs(tmp_path):
    """The post-merge study runs exactly what sim/tests/golden/test_m5b.py runs in CI (variant ids leave out the
    study id)."""
    variants = expand("golden-m5b", tmp_path)
    assert sorted(v["variant_id"] for v in variants) == sorted(v["variant_id"] for v in m5b_variants())
    assert sum(v["baseline"] for v in variants) == 2


def test_golden_m5b_names_the_golden_fixtures_and_they_pass_their_gates():
    spec = yaml.safe_load((STUDIES / "golden-m5b.yaml").read_text(encoding="utf-8")) if STUDIES.is_dir() else None
    if spec is None:
        pytest.skip("scenarios/ is not in this checkout (inside the image)")
    named = {f"personas/{spec['personas']}", f"origins/{spec['scenario']['region']}"}
    named |= {f"fleets/{d['fleet']}" for d in spec["deliveries"]}
    named |= {f"conditions/{c}" for c in spec["conditions"] if c != "dry"}
    assert named == set(M5B_LIBRARIES)
    for k in sorted(named):
        kind, name = k.split("/")
        library.load(kind, name, SCENARIO_FIXTURES, "golden", environ={})


def test_the_w2_worlds_were_drawn_from_the_current_persona_fixture():
    """The committed w2 worlds hold the members golden-mix-v0 drew (design §11). If the fixture changes, rebuild them
    with sim/tools/build_golden.py, which rewrites this pin (review C11)."""
    pin = (GOLDEN / "src" / "w2.personas.sha256").read_text(encoding="utf-8").split()
    lib = SCENARIO_FIXTURES / pin[1]
    assert hashlib.sha256(lib.read_bytes()).hexdigest() == pin[0], f"{lib} changed: rebuild the w2 worlds"
