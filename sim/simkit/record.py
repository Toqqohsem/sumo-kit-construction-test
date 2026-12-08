"""Build, validate and write the run record, last (design §8; R5.7, R8.1, R8.6).

Everything outside the timing block is a pure function of the run's inputs, so two runs of the same
variant in the same image produce records that differ only in timing (P1).
"""

from datetime import datetime

from simkit import __version__
from simkit.assemble import E2_DEFAULT_THRESHOLDS, Assembled
from simkit.bundles import Inputs
from simkit.config import LoadedConfig
from simkit.integrity import IntegrityReport
from simkit.models import (
    BuildInfo,
    Counts,
    CutInfo,
    E2Thresholds,
    GateResult,
    NetworkInputs,
    RecordInputs,
    RunRecord,
    SumoInfo,
    TableInfo,
    Timing,
    WorldInputs,
)
from simkit.provenance import ImageDigest
from simkit.store import Store


def record_key(study_id: str, variant_id: str) -> str:
    return f"runs/study_id={study_id}/{variant_id}.json"


def build(
    inputs: Inputs,
    loaded: LoadedConfig,
    assembled: Assembled,
    sumo_version: str,
    digest: ImageDigest,
    stats: dict,
    integrity: IntegrityReport,
    tables: dict[str, TableInfo],
    gate: GateResult,
    cut: dict[str, str],
    started: datetime,
    finished: datetime,
    sumo_wall_s: float,
    total_wall_s: float,
    real_time_factor: float | None,
    peak_rss_mb: float | None,
) -> RunRecord:
    run, cfg = inputs.run, loaded.config
    return RunRecord(
        study_id=run.study_id,
        variant_id=run.variant_id,
        seed=run.seed,
        variant=run,
        inputs=RecordInputs(
            network=NetworkInputs(region=inputs.network.region, version=inputs.network.version, site=run.scenario.site,
                                  geo_referenced=inputs.network.geo_referenced, sha256=inputs.network.sha256),
            world=WorldInputs(world_id=inputs.world.world_id, population_version=inputs.world.population_version,
                              condition=inputs.world.condition, depart_range_s=inputs.world.depart_range_s,
                              sha256=inputs.world.sha256,
                              departures_before_begin=inputs.departures_before_begin),
            cut=CutInfo(**cut),
        ),
        build=BuildInfo(sumo_version=sumo_version, image_digest=digest.digest, image_digest_source=digest.source,
                        simkit_version=__version__),
        sumo=SumoInfo(
            model="micro",
            sumocfg_sha256=assembled.sumocfg_sha256,
            run_config_sha256=loaded.sha256,
            run_config_source=loaded.source,
            options=assembled.options,
            lateral_resolution_m=cfg.lateral_resolution_m,
            warmup_s=0,  # OQ-1
            begin_s=inputs.begin_s,
            end_s=inputs.end_s,
            output_path=assembled.output_path,
            e2_thresholds=E2Thresholds(**E2_DEFAULT_THRESHOLDS),
            ssm=cfg.ssm,
            ssm_results="off" if cfg.ssm.device_probability is None else "uncalibrated",
        ),
        counts=Counts(
            loaded=stats["vehicles_loaded"], inserted=stats["vehicles_inserted"], running=stats["vehicles_running"],
            waiting=stats["vehicles_waiting"], teleports=stats["teleports_total"], collisions=stats["collisions"],
            sumo_warnings=integrity.sumo_warnings, teleport_warnings=integrity.teleport_warnings,
        ),
        tables=tables,
        quality_gate=gate,
        integrity_warnings=integrity.warnings,
        timing=Timing(
            started_at_utc=started.isoformat(timespec="seconds").replace("+00:00", "Z"),
            finished_at_utc=finished.isoformat(timespec="seconds").replace("+00:00", "Z"),
            sumo_wall_s=round(sumo_wall_s, 3),
            total_wall_s=round(total_wall_s, 3),
            real_time_factor=real_time_factor,
            peak_rss_mb=peak_rss_mb,
        ),
        scenario=assembled.scenario,
    )


def to_json(record: RunRecord) -> bytes:
    """One compact JSON object on one line, then a newline.

    Athena reads `runs/` through the OpenX JSON SerDe (M1's `runs` table), which takes one record per
    line; an indented record fails the query. JSON escapes newlines inside strings, so the only newline
    in the output is the last byte.
    """
    return (record.model_dump_json() + "\n").encode("utf-8")


def write(store: Store, record: RunRecord) -> str:
    key = record_key(record.study_id, record.variant_id)
    store.put_bytes(key, to_json(RunRecord.model_validate_json(to_json(record))))  # validated round trip
    return key
