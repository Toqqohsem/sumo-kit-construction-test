"""Data contracts (design §4.3, §4.4, §4.6, §8): run input, bundle manifests, run config, run record.

These pydantic models are the single source for the JSON Schemas in scenarios/schema/ (R2.5).
"""

from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from simkit import timewin

TIME_BASE = "seconds-since-0000-MYT"

StudyId = Annotated[str, Field(pattern=r"^[a-z0-9][a-z0-9-]*$", max_length=64)]  # D6
VariantId = Annotated[str, Field(pattern=r"^[0-9a-f]{12}$")]
Sha256 = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]
Name = Annotated[str, Field(min_length=1, max_length=128)]


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


# ---------------------------------------------------------------- run input (one variants.jsonl line)


class Window(Strict):
    """Study window in Malaysia local time, "HH:MM" (design §5)."""

    start: str
    end: str

    @model_validator(mode="after")
    def _valid(self) -> "Window":
        timewin.window_to_sumo(self.start, self.end)  # raises on bad form or equal ends
        return self


class Scenario(Strict):
    region: Name
    network_version: Name
    population: Name
    site: Name
    window: Window
    world_id: Name
    condition: Name = "dry"  # D10


class DeliveryRun(Strict):
    fleet: Name
    count: Annotated[int, Field(ge=1)]
    origin: Name
    gate: Name
    first_departure: str
    headway_min: Annotated[float, Field(gt=0)]

    @field_validator("first_departure")
    @classmethod
    def _hhmm(cls, v: str) -> str:
        timewin.hhmm_to_seconds(v)
        return v


class ClosureRun(Strict):
    id: Name
    enabled: bool


class RunInput(Strict):
    study_id: StudyId
    variant_id: VariantId
    seed: Annotated[int, Field(ge=0, le=2**31 - 1)]
    baseline: bool = False
    scenario: Scenario
    personas: Name | None = None
    deliveries: list[DeliveryRun] = []
    closures: list[ClosureRun] = []
    render: bool = False


# ---------------------------------------------------------------- input bundles (design §4.3)


class NetworkManifest(Strict):
    region: Name
    version: Name
    net_file: Name
    netconvert_version: Name
    geo_referenced: bool
    sites: list[Name]
    sha256: dict[str, Sha256]

    @model_validator(mode="after")
    def _files_hashed(self) -> "NetworkManifest":
        missing = [self.net_file] if self.net_file not in self.sha256 else []
        missing += [f"sites/{s}/gates.json" for s in self.sites if f"sites/{s}/gates.json" not in self.sha256]
        if missing:
            raise ValueError(f"files without a sha256 in the manifest: {missing}")
        return self


class GateApproach(Strict):
    """One entry of sites/<site>/gates.json."""

    id: Name
    gate: Name
    lanes: Annotated[list[Name], Field(min_length=1)]
    pos: Annotated[float, Field(ge=0)]
    end_pos: Annotated[float, Field(gt=0)]


class WorldManifest(Strict):
    world_id: Name
    region: Name
    network_version: Name
    population_version: Name
    condition: Name
    seed: Annotated[int, Field(ge=0, le=2**31 - 1)]
    sumo_version: Name
    time_base: Literal["seconds-since-0000-MYT"]
    depart_range_s: tuple[float, float]
    routes_file: Name
    sha256: dict[str, Sha256]

    @model_validator(mode="after")
    def _checks(self) -> "WorldManifest":
        lo, hi = self.depart_range_s
        if not 0 <= lo < hi:
            raise ValueError(f"depart_range_s must satisfy 0 <= begin < end: {self.depart_range_s}")
        if self.routes_file not in self.sha256:
            raise ValueError(f"routes_file {self.routes_file} has no sha256 in the manifest")
        return self


# ---------------------------------------------------------------- run config (design §4.6; D4)

SsmMeasure = Literal["TTC", "DRAC", "PET"]


class SsmConfig(Strict):
    device_probability: Annotated[float, Field(ge=0, le=1)] | None = None
    measures: list[SsmMeasure] = ["TTC", "DRAC", "PET"]
    thresholds: dict[SsmMeasure, float] | None = None


class QualityGateConfig(Strict):
    mode: Literal["report-only"] = "report-only"
    max_teleport_share: Annotated[float, Field(ge=0, le=1)]
    max_backlog_share: Annotated[float, Field(ge=0, le=1)]
    max_collisions: Annotated[int, Field(ge=0)]


class RunConfig(Strict):
    edgedata_period_s: Annotated[int, Field(gt=0)]
    gate_detector_period_s: Annotated[int, Field(gt=0)]
    lateral_resolution_m: Annotated[float, Field(gt=0)] | None = None
    sumo_output_format: Literal["xml", "parquet"] = "xml"
    output_round_decimals: Annotated[int, Field(ge=0, le=6)] = 2
    tripinfo_write_unfinished: bool = True
    ssm: SsmConfig = SsmConfig()
    quality_gate: QualityGateConfig
    log_tail_lines: Annotated[int, Field(ge=0, le=200)] = 20


# ---------------------------------------------------------------- run record (design §8)


class NetworkInputs(Strict):
    region: str
    version: str
    site: str
    geo_referenced: bool
    sha256: dict[str, Sha256]


class WorldInputs(Strict):
    world_id: str
    population_version: str
    condition: str
    depart_range_s: tuple[float, float]
    sha256: dict[str, Sha256]
    # World departures before the session's begin: SUMO drops them without a warning (no warm-up, OQ-1).
    # None when a probability flow makes the number uncountable.
    departures_before_begin: int | None = None


class CutInfo(Strict):
    session_network: str
    cut: str


class RecordInputs(Strict):
    network: NetworkInputs
    world: WorldInputs
    cut: CutInfo


class BuildInfo(Strict):
    sumo_version: str
    image_digest: str
    image_digest_source: Literal["ecs-metadata", "env", "unknown"]
    simkit_version: str


class E2Thresholds(Strict):
    time_s: float
    speed_mps: float
    jam_m: float


class SumoInfo(Strict):
    model: Literal["micro"]
    sumocfg_sha256: Sha256
    run_config_sha256: Sha256
    run_config_source: Literal["packaged", "override"]
    options: dict[str, str]
    lateral_resolution_m: float | None
    warmup_s: int
    begin_s: int
    end_s: int
    output_path: Literal["xml", "parquet"]
    e2_thresholds: E2Thresholds
    ssm: SsmConfig
    ssm_results: Literal["off", "uncalibrated"] | None = None  # sumo.md › Outputs: uncalibrated until OQ-16


class Counts(Strict):
    loaded: int
    inserted: int
    running: int
    waiting: int
    teleports: int
    collisions: int
    sumo_warnings: int
    teleport_warnings: int


class TableInfo(Strict):
    key: str
    rows: int
    sha256: Sha256
    row_hash: Sha256


class GateCheck(Strict):
    name: str
    status: Literal["passed", "failed", "not_evaluated"]
    value: float | None = None
    threshold: float | None = None
    reason: str | None = None


class GateResult(Strict):
    mode: Literal["report-only"]
    valid: bool
    checks: list[GateCheck]


class Timing(Strict):
    started_at_utc: str
    finished_at_utc: str
    sumo_wall_s: float
    total_wall_s: float
    real_time_factor: float | None
    peak_rss_mb: float | None


class ScenarioInfo(Strict):
    """What M5b's personas, deliveries, conditions and closures did in this run (M5b design §10; R2.7, R6.2)."""

    libraries: dict[str, Sha256]  # "<kind>/<name>" -> sha256, as in the study's manifest
    generated: dict[str, Sha256]  # personas.add.xml, deliveries.rou.xml, condition.add.xml, closures.add.xml
    calibrated: bool  # false while any loaded library says calibrated: false (R2.7)
    condition_window_s: list[int] | None  # after clipping; null when the condition changed nothing in this run
    deliveries_planned: int
    deliveries_due: int  # those written: begin <= t <= end - step (M5b R3.3)
    closed_edge_crossings: int | None  # route-file vehicles crossing a soft-closed edge (OQ-11)
    closed_lanes: list[str]
    sublane_params_active: bool  # false while lateral_resolution_m is null: minGapLat and lcPushy are inert (OQ-16)
    fleet_mass_unknown: list[str]  # fleets whose SUMO mass stayed the class default (D16)


class RunRecord(Strict):
    schema_version: Literal[1] = 1
    status: Literal["completed"] = "completed"
    study_id: StudyId
    variant_id: VariantId
    seed: int
    variant: RunInput
    inputs: RecordInputs
    build: BuildInfo
    sumo: SumoInfo
    counts: Counts
    tables: dict[str, TableInfo]
    quality_gate: GateResult
    integrity_warnings: list[str]
    timing: Timing
    scenario: ScenarioInfo | None = None  # M5b; None when the run loaded no library and enabled no closure
