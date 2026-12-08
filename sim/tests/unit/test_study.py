"""Study spec model, run count, expansion and plan id (M4 design §3; R1, R2, R11.4)."""

import copy
import json
import time
from pathlib import Path

import pytest
import yaml
from pydantic import ValidationError

from simkit import ids, study
from simkit.errors import InvalidInput
from simkit.models import RunInput

ROOT = Path(__file__).resolve().parents[3]
EXAMPLE = ROOT / "scenarios" / "studies" / "example-site01-night.yaml"
VECTORS = ROOT / "scenarios" / "schema" / "variant-id-vectors.json"


def example() -> dict:
    if not EXAMPLE.is_file():
        pytest.skip("scenarios/ is not in this checkout (inside the image)")
    return yaml.safe_load(EXAMPLE.read_text(encoding="utf-8"))


def small(**changes) -> dict:
    spec = {
        "study_id": "s1",
        "scenario": {
            "region": "golden",
            "network_version": "v1",
            "population": "golden-synthetic",
            "site": "golden",
            "window": {"start": "22:00", "end": "22:15"},
            "worlds": {"dry": "golden-w1"},
        },
        "conditions": ["dry"],
        "seeds": 2,
    }
    spec.update(changes)
    return spec


def spec_of(data: dict) -> study.StudySpec:
    return study.StudySpec.model_validate(data)


# ---------------------------------------------------------------- the model (R1)


def test_model_accepts_the_full_spec_example_with_worlds():
    spec = spec_of(example())
    assert spec.study_id == "klv-site01-night-v1"
    assert set(spec.scenario.worlds) == {"dry", "flash-flood-closure-v0"}


def test_worlds_must_match_conditions_exactly():
    data = example()
    missing = copy.deepcopy(data)
    del missing["scenario"]["worlds"]["dry"]
    extra = copy.deepcopy(data)
    extra["scenario"]["worlds"]["storm"] = "w-storm"
    for bad in (missing, extra):
        with pytest.raises(ValidationError, match="one world per condition"):
            spec_of(bad)


@pytest.mark.parametrize("study_id", ["s1-a2", "klv-a10", "x-a0"])
def test_study_id_ending_in_execution_suffix_is_refused(study_id):
    with pytest.raises(ValidationError, match="-a<N>"):
        spec_of(small(study_id=study_id))


@pytest.mark.parametrize("study_id", ["study-a", "klv-a1b", "a2"])
def test_study_ids_that_only_look_alike_pass(study_id):
    assert spec_of(small(study_id=study_id)).study_id == study_id


@pytest.mark.parametrize(
    "change",
    [
        {"conditions": []},
        {"conditions": ["dry", "dry"]},
        {"seeds": 0},
        {"seeds": []},
        {"unknown": 1},
        {"study_id": "Upper"},
        {"deliveries": [{"fleet": "f", "count": 1, "origin": "o", "gate": [], "first_departure": "22:00",
                         "headway_min": 6}]},
        {"deliveries": [{"fleet": "f", "count": 1, "origin": "o", "gate": "g", "first_departure": "25:00",
                         "headway_min": 6}]},
        {"deliveries": [{"fleet": "f", "count": 1, "origin": "o", "gate": "g", "first_departure": "22:00",
                         "headway_min": [6, 6.0]}]},
        {"closures": [{"id": "c", "enabled": [True, True]}]},
    ],
)
def test_invalid_specs_are_refused(change):
    with pytest.raises(ValidationError):
        spec_of(small(**change))


# ---------------------------------------------------------------- count and cap (R2.3)


def test_full_spec_example_expands_to_480_delivery_runs_and_40_baselines():
    spec = spec_of(example())
    runs = study.expand(spec)
    assert study.count_runs(spec) == len(runs) == 520
    assert sum(not r.baseline for r in runs) == 480
    assert sum(r.baseline for r in runs) == 40


def test_baselines_per_condition_closure_and_seed():
    runs = study.expand(spec_of(example()))
    keys = {(r.scenario.condition, tuple((c.id, c.enabled) for c in r.closures), r.seed) for r in runs if r.baseline}
    assert len(keys) == 2 * 2 * 10 == sum(r.baseline for r in runs)
    assert all(r.deliveries == [] for r in runs if r.baseline)


def test_count_is_arithmetic_and_a_huge_seed_count_is_refused_fast():
    spec = spec_of(small(seeds=10**12))
    start = time.monotonic()
    assert study.count_runs(spec) == 10**12
    with pytest.raises(InvalidInput, match="1000000000000 runs"):
        study.expand(spec)
    assert time.monotonic() - start < 1.0


def test_cap_and_allow_large():
    over = small(seeds=5_001)
    with pytest.raises(InvalidInput, match="5001 runs, over the cap of 5000"):
        study.expand(spec_of(over))
    assert len(study.expand(spec_of({**over, "allow_large": True}))) == 5_001
    assert len(study.expand(spec_of(small(seeds=5_000)))) == 5_000


# ---------------------------------------------------------------- expansion (R2)


def test_runs_take_their_world_from_their_condition():
    runs = study.expand(spec_of(example()))
    worlds = {r.scenario.condition: r.scenario.world_id for r in runs}
    assert worlds == {"dry": "klv-v1-world-dry", "flash-flood-closure-v0": "klv-v1-world-flash-flood-closure"}


def test_every_run_has_render_false_and_its_own_id():
    runs = study.expand(spec_of(example()))
    assert all(r.render is False for r in runs)
    assert all(r.variant_id == ids.variant_id(r) for r in runs)
    assert all(r.study_id == "klv-site01-night-v1" for r in runs)


def test_seeds_n_means_one_to_n_and_a_list_is_exact():
    assert sorted({r.seed for r in study.expand(spec_of(small(seeds=3)))}) == [1, 2, 3]
    assert sorted({r.seed for r in study.expand(spec_of(small(seeds=[7, 42])))}) == [7, 42]


def test_duplicate_variant_ids_are_refused_naming_both():
    with pytest.raises(InvalidInput, match="two runs share variant_id") as info:
        study.expand(spec_of(small(seeds=[1, 1])))
    assert info.value.args[0].count('"seed":1') == 2


def test_two_expansions_are_byte_identical_and_sorted():
    spec = spec_of(example())
    a, b = study.to_jsonl(study.expand(spec)), study.to_jsonl(study.expand(spec))
    assert a == b
    lines = a.splitlines()
    assert len(lines) == 520 and a.endswith("\n")
    vids = [json.loads(line)["variant_id"] for line in lines]
    assert vids == sorted(vids)
    assert all(" " not in line.split('"window"')[0] for line in lines)  # compact JSON
    assert all(RunInput.model_validate_json(line) for line in lines)


def test_variant_id_vectors_round_trip_through_run_input():
    if not VECTORS.is_file():
        pytest.skip("scenarios/ is not in this checkout (inside the image)")
    for vector in json.loads(VECTORS.read_text(encoding="utf-8"))["vectors"]:
        run = RunInput.model_validate({"study_id": "x", "variant_id": "0" * 12, **vector["input"]})
        assert ids.variant_id(run) == vector["variant_id"], vector["case"]


def test_delivery_grid_covers_every_combination_in_spec_order():
    data = small(deliveries=[
        {"fleet": "mixer", "count": 3, "origin": "plant", "gate": ["north", "south"],
         "first_departure": "22:00", "headway_min": [6, 10]},
        {"fleet": "tipper", "count": 1, "origin": "quarry", "gate": "north",
         "first_departure": ["22:05", "22:10"], "headway_min": 5},
    ])
    runs = study.expand(spec_of(data))
    delivery_runs = [r for r in runs if not r.baseline]
    assert len(delivery_runs) == 2 * (4 * 2)
    assert all([d.fleet for d in r.deliveries] == ["mixer", "tipper"] for r in delivery_runs)
    combos = {tuple((d.gate, d.first_departure, d.headway_min) for d in r.deliveries) for r in delivery_runs}
    assert len(combos) == 8


# ---------------------------------------------------------------- plan id (R6.5)


def _one(spec_data: dict, **match) -> RunInput:
    for run in study.expand(spec_of(spec_data)):
        if all(getattr(run, k) == v for k, v in match.items()):
            return run
    raise AssertionError(match)


def test_plan_id_ignores_seed_condition_and_world_and_nothing_else():
    two_conditions = small(conditions=["dry", "storm"],
                           scenario={**small()["scenario"], "worlds": {"dry": "w-dry", "storm": "w-storm"}},
                           closures=[{"id": "kerb", "enabled": [False, True]}])
    runs = [r for r in study.expand(spec_of(two_conditions)) if r.baseline]
    by_closure: dict[bool, set[str]] = {}
    for r in runs:
        by_closure.setdefault(r.closures[0].enabled, set()).add(study.plan_id(r))
    # seeds 1-2 x conditions dry/storm collapse to one plan per closure setting
    assert {k: len(v) for k, v in by_closure.items()} == {False: 1, True: 1}
    assert by_closure[False] != by_closure[True]

    base = runs[0]
    for update in (
        {"baseline": not base.baseline},
        {"personas": "other"},
        {"scenario": base.scenario.model_copy(update={"site": "other"})},
        {"scenario": base.scenario.model_copy(update={"window": study.StudyWindow(start="21:00", end="22:00")})},
    ):
        assert study.plan_id(base.model_copy(update=update)) != study.plan_id(base), update
    for update in (
        {"seed": base.seed + 100},
        {"study_id": "another"},
        {"scenario": base.scenario.model_copy(update={"condition": "storm", "world_id": "w-x"})},
    ):
        assert study.plan_id(base.model_copy(update=update)) == study.plan_id(base), update
