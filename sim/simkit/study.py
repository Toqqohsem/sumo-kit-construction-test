"""Study spec and its expansion into runs (M4 design §3; R1, R2).

A study spec names a scenario, the conditions, the swept delivery and closure parameters and the
seeds. `expand()` turns it into M2's `RunInput`s: one per condition x delivery combination x
closure combination x seed, plus a no-delivery baseline per condition x closure combination x seed.
The run count is computed by arithmetic first (`count_runs`), so an oversized spec is refused
before any run is built.

This module imports only pydantic and the standard library (through simkit.models and simkit.ids),
so the expand Lambda can use it without pyarrow or SUMO (task 3).
"""

import hashlib
import itertools
import math
import re
from typing import Annotated, Any

from pydantic import AfterValidator, Field, field_validator, model_validator

from simkit import ids, timewin
from simkit.errors import InvalidInput
from simkit.models import (
    ClosureRun,
    DeliveryRun,
    Name,
    RunInput,
    Scenario,
    Strict,
    StudyId,
    Window,
)

MAX_RUNS = 5_000  # sumo.md › Study spec: refuse studies over 5,000 runs unless allow_large (R2.3)
EXECUTION_SUFFIX = re.compile(r"-a[0-9]+$")  # names a study's later executions (R1.3, R7.3, R7.6)

def _hhmm(value: str) -> str:
    timewin.hhmm_to_seconds(value)  # raises ValueError on anything but HH:MM
    return value


def _distinct_non_empty(values: Any) -> Any:
    if isinstance(values, list):
        if not values:
            raise ValueError("a swept field needs at least one value")
        seen: list[Any] = []
        for v in values:
            if v in seen:
                raise ValueError(f"a swept field lists {v!r} twice")
            seen.append(v)
    return values


HHMM = Annotated[str, AfterValidator(_hhmm)]
PositiveInt = Annotated[int, Field(ge=1)]
PositiveFloat = Annotated[float, Field(gt=0)]
NonNegInt = Annotated[int, Field(ge=0)]
SeedInt = Annotated[int, Field(ge=0, le=2**31 - 1)]

SweptName = Annotated[Name | list[Name], AfterValidator(_distinct_non_empty)]
SweptHHMM = Annotated[HHMM | list[HHMM], AfterValidator(_distinct_non_empty)]
SweptPositiveFloat = Annotated[PositiveFloat | list[PositiveFloat], AfterValidator(_distinct_non_empty)]
SweptBool = Annotated[bool | list[bool], AfterValidator(_distinct_non_empty)]

StudyWindow = Window  # same fields and checks as M2's run window (M2 §5)


class StudyScenario(Strict):
    region: Name
    network_version: Name
    population: Name
    site: Name
    window: StudyWindow
    worlds: dict[Name, Name]  # condition -> world_id (D7, R1.5), until M4b


class DeliverySpec(Strict):
    fleet: Name
    count: PositiveInt
    origin: Name
    gate: SweptName
    first_departure: SweptHHMM
    headway_min: SweptPositiveFloat


class ClosureSpec(Strict):
    id: Name
    enabled: SweptBool


class RenderSpec(Strict):
    best: NonNegInt = 0
    worst: NonNegInt = 0


class StudySpec(Strict):
    study_id: StudyId
    scenario: StudyScenario
    personas: Name | None = None
    conditions: Annotated[list[Name], Field(min_length=1)]
    deliveries: list[DeliverySpec] = []
    closures: list[ClosureSpec] = []
    seeds: PositiveInt | Annotated[list[SeedInt], Field(min_length=1)]
    render: RenderSpec = RenderSpec()
    allow_large: bool = False

    @field_validator("study_id")
    @classmethod
    def _no_execution_suffix(cls, v: str) -> str:
        if EXECUTION_SUFFIX.search(v):
            raise ValueError(f"study id {v!r} ends in -a<N>, which names a study's later executions (R1.3)")
        return v

    @field_validator("conditions")
    @classmethod
    def _distinct_conditions(cls, v: list[str]) -> list[str]:
        dupes = sorted({c for c in v if v.count(c) > 1})
        if dupes:
            raise ValueError(f"conditions listed more than once: {dupes}")
        return v

    @model_validator(mode="after")
    def _worlds_match_conditions(self) -> "StudySpec":
        worlds, conditions = set(self.scenario.worlds), set(self.conditions)
        if worlds != conditions:
            raise ValueError(
                "scenario.worlds must name exactly one world per condition (R1.5): "
                f"missing {sorted(conditions - worlds)}, extra {sorted(worlds - conditions)}"
            )
        return self


def _values[T](swept: T | list[T]) -> list[T]:
    return swept if isinstance(swept, list) else [swept]


def _seed_count(spec: StudySpec) -> int:
    return spec.seeds if isinstance(spec.seeds, int) else len(spec.seeds)


def _delivery_combinations(spec: StudySpec) -> int:
    if not spec.deliveries:
        return 0
    return math.prod(
        len(_values(d.gate)) * len(_values(d.first_departure)) * len(_values(d.headway_min)) for d in spec.deliveries
    )


def _closure_combinations(spec: StudySpec) -> int:
    return math.prod(len(_values(c.enabled)) for c in spec.closures)  # 1 with no closures


def count_runs(spec: StudySpec) -> int:
    """The number of runs `expand` would build, by arithmetic only (R2.3)."""
    per_seed_and_condition = _closure_combinations(spec) * (_delivery_combinations(spec) + 1)
    return len(spec.conditions) * _seed_count(spec) * per_seed_and_condition


def check_size(spec: StudySpec) -> int:
    n = count_runs(spec)
    if n > MAX_RUNS and not spec.allow_large:
        raise InvalidInput(f"the study expands to {n} runs, over the cap of {MAX_RUNS}; set allow_large: true (R2.3)")
    return n


def _seeds(spec: StudySpec) -> list[int]:
    return list(range(1, spec.seeds + 1)) if isinstance(spec.seeds, int) else list(spec.seeds)


def _delivery_grid(spec: StudySpec) -> list[list[DeliveryRun]]:
    per_spec: list[list[DeliveryRun]] = []
    for d in spec.deliveries:
        per_spec.append(
            [
                DeliveryRun(
                    fleet=d.fleet,
                    count=d.count,
                    origin=d.origin,
                    gate=gate,
                    first_departure=first,
                    headway_min=headway,
                )
                for gate, first, headway in itertools.product(
                    _values(d.gate), _values(d.first_departure), _values(d.headway_min)
                )
            ]
        )
    return [list(combo) for combo in itertools.product(*per_spec)] if per_spec else []


def _closure_grid(spec: StudySpec) -> list[list[ClosureRun]]:
    per_closure = [[ClosureRun(id=c.id, enabled=e) for e in _values(c.enabled)] for c in spec.closures]
    return [list(combo) for combo in itertools.product(*per_closure)]  # [[]] with no closures


def _scenario(spec: StudySpec, condition: str) -> Scenario:
    s = spec.scenario
    return Scenario(
        region=s.region,
        network_version=s.network_version,
        population=s.population,
        site=s.site,
        window=s.window,
        world_id=s.worlds[condition],
        condition=condition,
    )


def _run(spec: StudySpec, condition: str, seed: int, deliveries, closures, baseline: bool) -> RunInput:
    draft = RunInput(
        study_id=spec.study_id,
        variant_id="0" * 12,
        seed=seed,
        baseline=baseline,
        scenario=_scenario(spec, condition),
        personas=spec.personas,
        deliveries=deliveries,
        closures=closures,
        render=False,  # R2.6: M7 sets it on its re-runs; the id ignores it
    )
    return draft.model_copy(update={"variant_id": ids.variant_id(draft)})


def _describe(run: RunInput) -> str:
    return ids.canonical_json(ids.variant_params(run)).decode("utf-8")


def expand(spec: StudySpec) -> list[RunInput]:
    """Every run of the study, sorted by variant_id (R2.1, R2.2, R2.4, R2.5)."""
    check_size(spec)
    seeds, deliveries, closures = _seeds(spec), _delivery_grid(spec), _closure_grid(spec)
    runs: list[RunInput] = []
    for condition in spec.conditions:
        for closure_combo in closures:
            for seed in seeds:
                for delivery_combo in deliveries:
                    runs.append(_run(spec, condition, seed, delivery_combo, closure_combo, baseline=False))
                runs.append(_run(spec, condition, seed, [], closure_combo, baseline=True))
    by_id: dict[str, RunInput] = {}
    for run in runs:
        other = by_id.get(run.variant_id)
        if other is not None:
            raise InvalidInput(
                f"two runs share variant_id {run.variant_id} (R2.5): {_describe(other)} and {_describe(run)}"
            )
        by_id[run.variant_id] = run
    return [by_id[k] for k in sorted(by_id)]


def to_jsonl(runs: list[RunInput]) -> str:
    """One compact JSON line per run, in the given order (R2.4)."""
    return "".join(run.model_dump_json(exclude_defaults=False) + "\n" for run in runs)


def plan_params(run: RunInput) -> dict[str, Any]:
    """A run's plan parameters: its variant parameters without seed, condition and world (design §3)."""
    params = ids.variant_params(run)
    params.pop("seed", None)
    scenario = dict(params.get("scenario", {}))
    scenario.pop("condition", None)
    scenario.pop("world_id", None)
    params["scenario"] = scenario
    return params


def plan_id(run: RunInput) -> str:
    """A run's plan: two runs share it when they differ only in seed and condition (design §3, R6.5)."""
    return hashlib.sha1(ids.canonical_json(plan_params(run))).hexdigest()[:12]
