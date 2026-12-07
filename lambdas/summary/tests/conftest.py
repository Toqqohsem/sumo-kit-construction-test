"""Shared builders for the summary tests (M4 design §12, task 7).

Every run record starts from the one committed record of the golden run (`fixtures/golden-w1-seed1.record.json`,
written by M2's `simkit run`), changed only in named fields and re-validated with `RunRecord`, so option keys
and every other field are the ones M2 writes.
"""

import json
from datetime import UTC, datetime, timedelta
from pathlib import Path

from simkit import study
from simkit.models import RunInput, RunRecord
from sumo_summary import kpi

FIXTURE = Path(__file__).resolve().parent / "fixtures" / "golden-w1-seed1.record.json"
GOLDEN = RunRecord.model_validate_json(FIXTURE.read_text(encoding="utf-8"))
SUBMITTED = datetime(2026, 12, 6, 14, 0, 0, 500000, tzinfo=UTC)
EARLY = SUBMITTED - timedelta(minutes=10)  # well before the query: not late


def spec(**changes) -> study.StudySpec:
    data = {
        "study_id": "s1",
        "scenario": {"region": "golden", "network_version": "v1", "population": "golden-synthetic",
                     "site": "golden", "window": {"start": "22:00", "end": "22:15"},
                     "worlds": {"dry": "golden-w1"}},
        "conditions": ["dry"],
        "deliveries": [{"fleet": "mixer", "count": 3, "origin": "plant", "gate": "golden",
                        "first_departure": "22:00", "headway_min": [4, 6]}],
        "seeds": 3,
        "render": {"best": 1, "worst": 1},
    }
    data.update(changes)
    return study.StudySpec.model_validate(data)


def record(run: RunInput, *, valid: bool = True, digest: str | None = None, options: dict | None = None,
           tables: dict | None = None, override: bool = False, begin_s: int | None = None,
           end_s: int | None = None) -> RunRecord:
    data = json.loads(GOLDEN.model_dump_json())
    data["study_id"] = run.study_id
    data["variant_id"] = run.variant_id
    data["seed"] = run.seed
    data["variant"] = json.loads(run.model_dump_json())
    data["quality_gate"]["valid"] = valid
    if digest:
        data["build"]["image_digest"] = digest
    if options is not None:
        data["sumo"]["options"].update(options)
    if override:
        data["sumo"]["run_config_source"] = "override"
    if begin_s is not None:
        data["sumo"]["begin_s"] = begin_s
    if end_s is not None:
        data["sumo"]["end_s"] = end_s
    if tables is not None:
        for name, rows in tables.items():
            if rows is None:
                data["tables"].pop(name, None)
            else:
                data["tables"][name] = {**GOLDEN.tables["tripinfo"].model_dump(), "rows": rows,
                                        "key": f"results/{name}/study_id={run.study_id}/{run.variant_id}.parquet"}
    for t in data["tables"].values():
        t["key"] = t["key"].replace("study_id=golden", f"study_id={run.study_id}").replace(
            GOLDEN.variant_id, run.variant_id)
    return RunRecord.model_validate(data)


def kpi_row(rec: RunRecord, **values) -> dict:
    """A KPI row as GetQueryResults gives it: strings, None for NULL (design §7.2)."""
    row = {
        "variant_id": rec.variant_id,
        "valid": "true" if rec.quality_gate.valid else "false",
        "background_delay_s": "100.0",
        "background_unfinished": "0",
        # A consistent run: every delivery due is in tripinfo (finished or still driving), none waiting.
        "delivery_trips": str(kpi.deliveries_due(rec.variant, rec)) if rec.variant.deliveries else None,
        "delivery_median_duration_s": None,
        "delivery_p90_duration_s": None,
        "delivery_waiting_s": None,
        "max_gate_queue_m": "12.5",
        "teleports": "0",
        "vehicles_inserted": "113",
        "vehicles_waiting": "0",
    }
    for t in ("tripinfo", "edgedata", "gate_queue", "stats", "conflicts"):
        row[f"rows_{t}"] = str(rec.tables[t].rows) if t in rec.tables else "0"
    for k, v in values.items():
        row[k] = None if v is None else str(v)
    return row
