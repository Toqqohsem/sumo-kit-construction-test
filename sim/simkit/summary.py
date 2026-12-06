"""The `summary.json` contract (M4 design §7.3; R6.5). M6 reads it, so changing it is a schema change.

Exported to scenarios/schema/summary.schema.json. Imports only pydantic and simkit.models, so the
summary Lambda can use it without pyarrow or SUMO (task 3).
"""

from typing import Annotated, Any, Literal

from pydantic import Field, model_validator

from simkit.models import Strict, StudyId

KpiName = Literal[
    "extra_delay_s",
    "max_gate_queue_m",
    "delivery_median_duration_s",
    "delivery_p90_duration_s",
    "delivery_waiting_s",
]
KPIS: tuple[str, ...] = KpiName.__args__  # the order summary.json lists them in

NullReason = Literal["no valid run", "no valid baseline", "reference", "not computed until M5b"]

# Labels are an enum, so M6 reads the full set from the schema (design §7.3). Adding or removing one
# is a schema change.
Label = Literal["uncalibrated", "worlds-shared-across-seeds"]

NonNeg = Annotated[int, Field(ge=0)]


class StudyCounts(Strict):
    """Whole study. valid + invalid + late = completed (runs with a record); failed = planned - completed."""

    planned: NonNeg
    completed: NonNeg
    valid: NonNeg
    invalid: NonNeg
    failed: NonNeg
    late: NonNeg

    @model_validator(mode="after")
    def _adds_up(self) -> "StudyCounts":
        if self.valid + self.invalid + self.late != self.completed or self.planned - self.completed != self.failed:
            raise ValueError(f"study counts do not add up: {self.model_dump()}")
        return self


class PlanCounts(Strict):
    """One plan under one condition. valid + invalid + failed + late = planned."""

    planned: NonNeg
    valid: NonNeg
    invalid: NonNeg
    failed: NonNeg
    late: NonNeg
    no_baseline: NonNeg  # valid runs left out of extra_delay_s only (design §5.2)

    @model_validator(mode="after")
    def _adds_up(self) -> "PlanCounts":
        if self.valid + self.invalid + self.failed + self.late != self.planned or self.no_baseline > self.valid:
            raise ValueError(f"plan counts do not add up: {self.model_dump()}")
        return self


class KpiStat(Strict):
    """A KPI across the valid runs' seeds. Null values carry a reason."""

    median: float | None
    min: float | None
    max: float | None
    lower_bound: bool = False
    null_reason: NullReason | None = None

    @model_validator(mode="after")
    def _null_has_reason(self) -> "KpiStat":
        values = (self.median, self.min, self.max)
        if all(v is None for v in values):
            if self.null_reason is None:
                raise ValueError("a null statistic needs a null_reason")
        elif any(v is None for v in values):
            raise ValueError("median, min and max are either all null or all set")
        elif self.null_reason is not None:
            raise ValueError("a statistic with values has no null_reason")
        return self

    @classmethod
    def null(cls, reason: NullReason) -> "KpiStat":
        return cls(median=None, min=None, max=None, null_reason=reason)


class ConditionResult(Strict):
    seeds: NonNeg  # valid runs whose statistics count
    counts: PlanCounts
    kpi: dict[KpiName, KpiStat]


class WorstCase(Strict):
    value: float | None
    condition: str | None


class Plan(Strict):
    plan_id: Annotated[str, Field(pattern=r"^[0-9a-f]{12}$")]
    baseline: bool
    parameters: dict[str, Any]
    by_condition: dict[str, ConditionResult]
    worst_case: dict[KpiName, WorstCase]


class CannotTellApart(Strict):
    kpi: KpiName
    condition: str
    plans: Annotated[list[str], Field(min_length=2)]


class RenderPicks(Strict):
    best: list[str]
    worst: list[str]
    by: str


class Summary(Strict):
    schema_version: Literal[1] = 1
    study_id: StudyId
    image_digest: str | None  # null when the study has no run record
    counts: StudyCounts
    kpis: list[KpiName]
    plans: list[Plan]
    cannot_tell_apart: list[CannotTellApart]
    not_computed: dict[str, str]
    render: RenderPicks
    labels: list[Label]
