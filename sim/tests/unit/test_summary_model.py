"""The summary.json contract (M4 design §7.3; R6.5)."""

import json

import pytest
from pydantic import ValidationError

from simkit import schema_export
from simkit.summary import KPIS, KpiStat, PlanCounts, StudyCounts, Summary


def stat(v: float = 1.0, **kw) -> dict:
    return {"median": v, "min": v, "max": v, "lower_bound": False, "null_reason": None, **kw}


def example() -> dict:
    """The JSON of design §7.3, made consistent (counts add up)."""
    return {
        "schema_version": 1,
        "study_id": "klv-site01-night-v1",
        "image_digest": "sha256:" + "a" * 64,
        "counts": {"planned": 520, "completed": 518, "valid": 510, "invalid": 8, "failed": 2, "late": 0},
        "kpis": list(KPIS),
        "plans": [
            {
                "plan_id": "0123456789ab",
                "baseline": False,
                "parameters": {"deliveries": [{"gate": "north"}]},
                "by_condition": {
                    "dry": {
                        "seeds": 10,
                        "counts": {"planned": 10, "valid": 10, "invalid": 0, "failed": 0, "late": 0,
                                   "no_baseline": 0},
                        "kpi": {
                            "extra_delay_s": stat(0.0),
                            "delivery_median_duration_s": {"median": None, "min": None, "max": None,
                                                           "lower_bound": False,
                                                           "null_reason": "not computed until M5b"},
                        },
                    }
                },
                "worst_case": {"extra_delay_s": {"value": 0.0, "condition": "flash-flood-closure"}},
            }
        ],
        "cannot_tell_apart": [{"kpi": "extra_delay_s", "condition": "dry", "plans": ["0123456789ab", "ba9876543210"]}],
        "not_computed": {
            "queue_reaches_junction": "no approach length in the network bundle (OQ-7)",
            "delivery_share_in_window": "needs M5b's delivery schedule (OQ-5)",
            "near_miss_conflicts": "SSM thresholds and equipped vehicles are open (OQ-24)",
        },
        "render": {"best": ["0123456789ab"], "worst": [], "by": "worst-case extra_delay_s (OQ-9)"},
        "labels": ["uncalibrated", "worlds-shared-across-seeds"],
    }


def test_the_design_example_validates_and_round_trips():
    s = Summary.model_validate(example())
    assert Summary.model_validate_json(s.model_dump_json()) == s


def test_kpi_order():
    assert KPIS == ("extra_delay_s", "max_gate_queue_m", "delivery_median_duration_s", "delivery_p90_duration_s",
                    "delivery_waiting_s")


def test_image_digest_is_nullable_for_a_study_with_no_record():
    data = example()
    data.update(image_digest=None, plans=[], cannot_tell_apart=[],
                counts={"planned": 3, "completed": 0, "valid": 0, "invalid": 0, "failed": 3, "late": 0},
                render={"best": [], "worst": [], "by": "worst-case extra_delay_s (OQ-9)"})
    assert Summary.model_validate(data).image_digest is None


def test_a_null_statistic_needs_a_reason_and_values_need_none():
    assert KpiStat.null("no valid run").median is None
    with pytest.raises(ValidationError, match="null_reason"):
        KpiStat(median=None, min=None, max=None)
    with pytest.raises(ValidationError, match="no null_reason"):
        KpiStat(median=1.0, min=1.0, max=1.0, null_reason="reference")
    with pytest.raises(ValidationError, match="all null or all set"):
        KpiStat(median=1.0, min=None, max=1.0)


def test_lower_bound_and_null_reason_on_each_statistic():
    assert {"lower_bound", "null_reason"} <= set(KpiStat.model_fields)
    with pytest.raises(ValidationError):
        KpiStat(median=None, min=None, max=None, null_reason="because")


def test_counts_must_add_up():
    assert StudyCounts(planned=5, completed=4, valid=2, invalid=1, failed=1, late=1)
    with pytest.raises(ValidationError, match="do not add up"):
        StudyCounts(planned=5, completed=4, valid=2, invalid=1, failed=0, late=1)
    assert PlanCounts(planned=4, valid=2, invalid=0, failed=1, late=1, no_baseline=2)
    with pytest.raises(ValidationError, match="do not add up"):
        PlanCounts(planned=4, valid=2, invalid=0, failed=1, late=0, no_baseline=0)
    with pytest.raises(ValidationError, match="do not add up"):
        PlanCounts(planned=2, valid=2, invalid=0, failed=0, late=0, no_baseline=3)


def test_labels_are_an_enum():
    data = example()
    data["labels"] = ["calibrated"]
    with pytest.raises(ValidationError):
        Summary.model_validate(data)
    schema = json.loads(schema_export.render()["summary.schema.json"])
    assert set(schema["$defs"]["Summary"]["properties"]["labels"]["items"]["enum"]
               if "Summary" in schema.get("$defs", {})
               else schema["properties"]["labels"]["items"]["enum"]) == {"uncalibrated", "worlds-shared-across-seeds"}


def test_unknown_fields_are_refused():
    data = example()
    data["extra"] = 1
    with pytest.raises(ValidationError):
        Summary.model_validate(data)


def test_schema_export_includes_the_summary_and_study_spec():
    files = schema_export.render()
    assert "summary.schema.json" in files and "study-spec.schema.json" in files
