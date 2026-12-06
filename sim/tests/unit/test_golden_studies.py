"""The post-merge golden studies (M4 design §13, task 13): each expands as the checklist expects."""

import json
from pathlib import Path

import pytest

from simkit import cli

STUDIES = Path(__file__).resolve().parents[3] / "scenarios" / "studies"


def expand(name: str, tmp_path: Path) -> list[dict]:
    spec = STUDIES / f"{name}.yaml"
    if not spec.is_file():
        pytest.skip("scenarios/ is not in this checkout (inside the image)")
    out = tmp_path / f"{name}.jsonl"
    assert cli.main(["expand", "--spec", str(spec), "--out", str(out)]) == 0
    return [json.loads(line) for line in out.read_text(encoding="utf-8").splitlines()]


@pytest.mark.parametrize("name, runs", [("golden-m4", 3), ("golden-m4-twin", 3), ("golden-m4-redrive", 6),
                                        ("golden-m4-overload", 3), ("golden-m4-spot", 6)])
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
