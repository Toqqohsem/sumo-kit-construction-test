"""Audit and summary rules (M4 design §5.2, §7.3, §12; R6.1, R6.2, R6.5, R6.7)."""

from datetime import timedelta

import pytest
from conftest import EARLY, SUBMITTED, kpi_row, record, spec

from simkit import study
from simkit.models import DeliveryRun
from simkit.summary import Summary
from sumo_summary import kpi


def setup(spec_obj=None, *, rows=None, recs=None, lm=None):
    """Planned runs, records (all valid, not late) and KPI rows for a spec; tests then change pieces."""
    s = spec_obj or spec()
    planned = study.expand(s)
    recs = recs or {r.variant_id: record(r) for r in planned}
    lm = lm or {}
    records = {vid: (rec, lm.get(vid, EARLY)) for vid, rec in recs.items()}
    rows = rows if rows is not None else [kpi_row(rec) for rec in recs.values()]
    return s, planned, records, rows


def summarize(s, planned, records, rows, submitted=SUBMITTED) -> Summary:
    return kpi.summarize(s.study_id, planned, records, rows, submitted, s.render.best, s.render.worst)


def plan_of(summary: Summary, baseline: bool, **params):
    for p in summary.plans:
        if p.baseline == baseline and all(p.parameters["deliveries"][0][k] == v for k, v in params.items()):
            return p
    raise AssertionError(params)


# ---------------------------------------------------------------- audit (R6.1, R6.2)


def test_audit_counts_and_refusals():
    s, planned, records, _ = setup()
    recs = {vid: rec for vid, (rec, _) in records.items()}
    first, second, third = sorted(recs)[:3]
    recs[first] = record(recs[first].variant, valid=False)
    del recs[second]
    out = kpi.audit(planned, recs)
    assert out["completed"] == len(planned) - 1 and out["failed"] == 1
    assert out["invalid"] == 1 and out["valid"] == len(planned) - 2
    assert out["refused"] is False and out["cause"] is None and len(out["digests"]) == 1

    recs[third] = record(recs[third].variant, digest="sha256:" + "1" * 64)
    out = kpi.audit(planned, recs)
    assert out["refused"] is True and "more than one image digest" in out["cause"]

    recs[third] = record(recs[third].variant, override=True)
    out = kpi.audit(planned, recs)
    assert out["refused"] is True and "overridden" in out["cause"] and third in out["cause"]


def test_a_second_digest_among_the_summarys_records_fails():
    s, planned, records, rows = setup()
    vid = sorted(records)[0]
    rec = record(records[vid][0].variant, digest="sha256:" + "2" * 64)
    records[vid] = (rec, EARLY)
    with pytest.raises(kpi.StudyRefused, match="more than one image digest"):
        summarize(s, planned, records, rows)


# ---------------------------------------------------------------- summary: join, statistics, picks


def test_baseline_join_extra_delay_medians_spreads_and_counts():
    s, planned, records, _ = setup()
    rows = []
    for vid, (rec, _) in records.items():
        run = rec.variant
        if run.baseline:
            delay = 100 + run.seed
        else:
            delay = (110 if run.deliveries[0].headway_min == 4 else 150) + 2 * run.seed
        rows.append(kpi_row(rec, background_delay_s=delay))
    out = summarize(s, planned, records, rows)
    h4 = plan_of(out, False, headway_min=4.0).by_condition["dry"]
    h6 = plan_of(out, False, headway_min=6.0).by_condition["dry"]
    base = next(p for p in out.plans if p.baseline).by_condition["dry"]
    # extra = (110 + 2 seed) - (100 + seed) = 10 + seed, seeds 1..3
    assert (h4.kpi["extra_delay_s"].median, h4.kpi["extra_delay_s"].min, h4.kpi["extra_delay_s"].max) == (12, 11, 13)
    assert h6.kpi["extra_delay_s"].median == 52
    assert base.kpi["extra_delay_s"].null_reason == "reference"
    assert h4.seeds == 3 and h4.counts.model_dump() == {"planned": 3, "valid": 3, "invalid": 0, "failed": 0,
                                                         "late": 0, "no_baseline": 0}
    for k in kpi.DELIVERY_KPIS:
        assert h4.kpi[k].null_reason == "not computed until M5b"
    assert h4.kpi["max_gate_queue_m"].median == 12.5
    assert out.counts.model_dump() == {"planned": 9, "completed": 9, "valid": 9, "invalid": 0, "failed": 0, "late": 0}
    # render picks come from spec.yaml (best 1, worst 1) and skip the baseline plan
    assert out.render.best == [plan_of(out, False, headway_min=4.0).plan_id]
    assert out.render.worst == [plan_of(out, False, headway_min=6.0).plan_id]
    assert out.image_digest == "sha256:" + "0" * 64
    assert out.labels == ["uncalibrated", "worlds-shared-across-seeds"]


def test_cannot_tell_apart_when_the_gap_is_within_the_wider_spread():
    s, planned, records, _ = setup()
    rows = []
    for vid, (rec, _) in records.items():
        run = rec.variant
        delay = 100 if run.baseline else 100 + (10 if run.deliveries[0].headway_min == 4 else 12) + 5 * run.seed
        rows.append(kpi_row(rec, background_delay_s=delay))
    out = summarize(s, planned, records, rows)
    pairs = [c for c in out.cannot_tell_apart if c.kpi == "extra_delay_s"]
    assert len(pairs) == 1 and pairs[0].condition == "dry"  # gap 2 <= spread 10


def test_plans_span_conditions_and_worst_case_takes_the_worst_condition():
    sp = spec(conditions=["dry", "storm"], scenario={**spec().scenario.model_dump(),
                                                     "worlds": {"dry": "golden-w1", "storm": "golden-w1-storm"}})
    s, planned, records, _ = setup(sp)
    rows = []
    for vid, (rec, _) in records.items():
        run = rec.variant
        extra = 0 if run.baseline else (30 if run.scenario.condition == "storm" else 10)
        rows.append(kpi_row(rec, background_delay_s=100 + extra))
    out = summarize(s, planned, records, rows)
    p = plan_of(out, False, headway_min=4.0)
    assert sorted(p.by_condition) == ["dry", "storm"]
    assert p.worst_case["extra_delay_s"].model_dump() == {"value": 30.0, "condition": "storm"}
    assert len(out.plans) == 3  # two delivery plans and one baseline plan, each spanning both conditions


def test_a_delivery_run_with_an_invalid_baseline_keeps_its_other_kpis():
    s, planned, records, _ = setup()
    base1 = next(r for r in planned if r.baseline and r.seed == 1)
    records[base1.variant_id] = (record(base1, valid=False), EARLY)
    rows = [kpi_row(rec) for rec, _ in records.values()]
    out = summarize(s, planned, records, rows)
    h4 = plan_of(out, False, headway_min=4.0).by_condition["dry"]
    assert h4.counts.no_baseline == 1 and h4.counts.valid == 3
    assert h4.kpi["max_gate_queue_m"].median == 12.5  # still counts all three valid runs
    assert h4.kpi["extra_delay_s"].median == 0.0  # from seeds 2 and 3


def test_no_valid_baseline_at_all_gives_a_reason():
    s, planned, records, _ = setup()
    for r in planned:
        if r.baseline:
            records[r.variant_id] = (record(r, valid=False), EARLY)
    out = summarize(s, planned, records, [kpi_row(rec) for rec, _ in records.values()])
    h4 = plan_of(out, False, headway_min=4.0).by_condition["dry"]
    assert h4.kpi["extra_delay_s"].null_reason == "no valid baseline"
    assert h4.counts.no_baseline == 3
    assert out.render.best == [] and out.render.worst == []


def test_all_runs_invalid_and_no_record_at_all_still_summarize():
    s, planned, records, _ = setup()
    invalid = {vid: (record(rec.variant, valid=False), lm) for vid, (rec, lm) in records.items()}
    out = summarize(s, planned, invalid, [kpi_row(rec) for rec, _ in invalid.values()])
    assert out.counts.valid == 0
    cond = out.plans[0].by_condition["dry"]
    assert cond.seeds == 0 and all(v.median is None for v in cond.kpi.values())

    empty = summarize(s, planned, {}, [])
    assert empty.image_digest is None and empty.counts.failed == 9 and empty.counts.completed == 0
    assert all(c.seeds == 0 for p in empty.plans for c in p.by_condition.values())
    assert empty.render.best == []


# ---------------------------------------------------------------- the row checks (R6.7)


def test_a_record_with_no_kpi_row_and_a_kpi_row_with_no_record_fail():
    s, planned, records, rows = setup()
    with pytest.raises(kpi.SummaryCheckFailed, match="a run record with no KPI row"):
        summarize(s, planned, records, rows[1:])
    vid = rows[0]["variant_id"]
    without = {k: v for k, v in records.items() if k != vid}
    with pytest.raises(kpi.SummaryCheckFailed, match=f"run {vid}: a KPI row with no run record"):
        summarize(s, planned, without, rows)


@pytest.mark.parametrize("column, value, match", [
    ("rows_tripinfo", None, "rows_tripinfo is NULL"),
    ("rows_tripinfo", "0", "table tripinfo: the query counts 0 rows, the record says 113"),
    ("rows_conflicts", "4", "table conflicts: the query counts 4 rows, the record says 0"),
    ("valid", None, "the KPI row's valid is None"),
    ("valid", "false", "the KPI row's valid is 'false'"),
])
def test_row_and_valid_mismatches_fail_naming_run_and_table(column, value, match):
    s, planned, records, rows = setup()
    rows[0][column] = value
    with pytest.raises(kpi.SummaryCheckFailed, match=match) as info:
        summarize(s, planned, records, rows)
    assert rows[0]["variant_id"] in str(info.value)


def test_a_duplicate_kpi_row_fails():
    s, planned, records, rows = setup()
    with pytest.raises(kpi.SummaryCheckFailed, match="more than one KPI row"):
        summarize(s, planned, records, rows + [rows[0]])


# ---------------------------------------------------------------- late records (R6.7, design §5.2)


def test_late_records_are_dropped_with_their_kpi_rows():
    s, planned, records, rows = setup()
    vids = sorted(records)
    four_before = SUBMITTED.replace(microsecond=0) - timedelta(seconds=4)
    after = SUBMITTED + timedelta(seconds=30)
    six_before = SUBMITTED.replace(microsecond=0) - timedelta(seconds=6)
    records[vids[0]] = (records[vids[0]][0], four_before)
    records[vids[1]] = (records[vids[1]][0], after)
    records[vids[2]] = (records[vids[2]][0], six_before)
    # Athena read vids[0] (its row is present) and missed vids[1] (no row): both are late, neither fails.
    rows = [r for r in rows if r["variant_id"] != vids[1]]
    out = summarize(s, planned, records, rows)
    assert out.counts.late == 2 and out.counts.completed == 9
    assert out.counts.valid + out.counts.invalid + out.counts.late == out.counts.completed
    assert sum(c.counts.late for p in out.plans for c in p.by_condition.values()) == 2
    # six seconds before is not late, so its row is checked
    rows = [r if r["variant_id"] != vids[2] else {**r, "rows_tripinfo": "1"} for r in rows]
    with pytest.raises(kpi.SummaryCheckFailed, match=vids[2]):
        summarize(s, planned, records, rows)


def test_a_record_after_the_audit_and_before_the_query_is_counted():
    s, planned, records, rows = setup()
    vid = sorted(records)[0]
    records[vid] = (records[vid][0], SUBMITTED - timedelta(seconds=60))
    assert summarize(s, planned, records, rows).counts.late == 0


def test_a_late_baseline_makes_its_delivery_runs_no_baseline():
    s, planned, records, rows = setup()
    base1 = next(r for r in planned if r.baseline and r.seed == 1)
    records[base1.variant_id] = (records[base1.variant_id][0], SUBMITTED)
    out = summarize(s, planned, records, rows)
    for headway in (4.0, 6.0):
        assert plan_of(out, False, headway_min=headway).by_condition["dry"].counts.no_baseline == 1


# ---------------------------------------------------------------- lower bound and the deliveries due


def test_lower_bound_ignores_the_runs_own_waiting_lorries():
    s, planned, records, _ = setup()
    rows = []
    for vid, (rec, _) in records.items():
        if rec.variant.baseline:
            rows.append(kpi_row(rec))
        else:  # 3 deliveries due in [79200, 80099]: 0 inserted, all 3 waiting at their origin
            rows.append(kpi_row(rec, delivery_trips=0, vehicles_waiting=3))
    out = summarize(s, planned, records, rows)
    assert plan_of(out, False, headway_min=4.0).by_condition["dry"].kpi["extra_delay_s"].lower_bound is False


@pytest.mark.parametrize("change", [{"vehicles_waiting": 1}, {"teleports": 2}, {"background_unfinished": 9}])
def test_lower_bound_counts_background_waiting_teleports_and_unfinished(change):
    s, planned, records, _ = setup()
    rows = [kpi_row(rec, **({} if rec.variant.baseline else change)) for rec, _ in records.values()]
    out = summarize(s, planned, records, rows)
    stat = plan_of(out, False, headway_min=4.0).by_condition["dry"].kpi["extra_delay_s"]
    assert stat.lower_bound is True


def test_a_lower_bound_plan_is_never_picked_as_best():
    s, planned, records, _ = setup()
    rows = []
    for vid, (rec, _) in records.items():
        run = rec.variant
        if run.baseline:
            rows.append(kpi_row(rec))
        elif run.deliveries[0].headway_min == 4:  # the lower delay, but a lower bound
            rows.append(kpi_row(rec, background_delay_s=101, teleports=1))
        else:
            rows.append(kpi_row(rec, background_delay_s=140))
    out = summarize(s, planned, records, rows)
    assert out.render.best == [plan_of(out, False, headway_min=6.0).plan_id]


def test_a_negative_background_waiting_count_fails_naming_the_run():
    s, planned, records, _ = setup()
    rows = [kpi_row(rec) if rec.variant.baseline else kpi_row(rec, delivery_trips=0, vehicles_waiting=1)
            for rec, _ in records.values()]
    with pytest.raises(kpi.SummaryCheckFailed, match="background waiting is -2"):
        summarize(s, planned, records, rows)


def test_write_unfinished_off_fails_naming_the_run():
    s, planned, records, rows = setup()
    vid = sorted(records)[0]
    records[vid] = (record(records[vid][0].variant, options={kpi.WRITE_UNFINISHED: "false"}), EARLY)
    with pytest.raises(kpi.SummaryCheckFailed, match=f"run {vid}: its record does not show"):
        summarize(s, planned, records, rows)


def _delivery_run(first: str, headway: float, count: int, window=("22:00", "22:15")):
    run = study.expand(spec())[0]
    return run.model_copy(update={
        "deliveries": [DeliveryRun(fleet="m", count=count, origin="o", gate="golden", first_departure=first,
                                   headway_min=headway)],
        "scenario": run.scenario.model_copy(update={"window": run.scenario.window.model_copy(
            update={"start": window[0], "end": window[1]})}),
    })


def test_deliveries_due_in_sumo_seconds():
    run = _delivery_run("22:00", 10, 3)  # 79,200, 79,800 and 80,400 s
    assert kpi.deliveries_due(run, record(run, begin_s=79200, end_s=80400)) == 2
    half = _delivery_run("22:00", 1199.5 / 120, 3)  # third departure at 80,399.5 s
    assert kpi.deliveries_due(half, record(half, begin_s=79200, end_s=80400)) == 2
    assert kpi.deliveries_due(half, record(half, begin_s=79200, end_s=80400, options={kpi.STEP_LENGTH: "0.5"})) == 3
    midnight = _delivery_run("00:30", 10, 1, window=("22:00", "02:00"))  # 88,200 s
    assert kpi.deliveries_due(midnight, record(midnight, begin_s=79200, end_s=93600)) == 1
    assert kpi.deliveries_due(midnight, record(midnight, begin_s=79200, end_s=88200)) == 0
    early = _delivery_run("21:30", 10, 1, window=("22:00", "23:00"))  # 77,400 s, before begin
    assert kpi.deliveries_due(early, record(early, begin_s=79200, end_s=82800)) == 0


def test_output_is_deterministic():
    s, planned, records, rows = setup()
    a = summarize(s, planned, records, rows).model_dump_json()
    b = summarize(s, planned, dict(reversed(list(records.items()))), list(reversed(rows))).model_dump_json()
    assert a == b


def _two_conditions():
    sp = spec(conditions=["dry", "storm"], scenario={**spec().scenario.model_dump(),
                                                     "worlds": {"dry": "golden-w1", "storm": "golden-w1-storm"}})
    return setup(sp)


def test_a_lower_bound_in_any_condition_bars_the_best_pick():
    """dry is a lower bound at 40, storm is exact at 50: the worst case 50 may be too low (design §5.2)."""
    s, planned, records, _ = _two_conditions()
    rows = []
    for rec, _ in records.values():
        run = rec.variant
        if run.baseline:
            rows.append(kpi_row(rec))
        elif run.deliveries[0].headway_min == 4:
            dry = run.scenario.condition == "dry"
            rows.append(kpi_row(rec, background_delay_s=140 if dry else 150, teleports=1 if dry else 0))
        else:
            rows.append(kpi_row(rec, background_delay_s=170))
    out = summarize(s, planned, records, rows)
    h4 = plan_of(out, False, headway_min=4.0)
    assert h4.worst_case["extra_delay_s"].model_dump() == {"value": 50.0, "condition": "storm"}
    assert out.render.best == [plan_of(out, False, headway_min=6.0).plan_id]


def test_a_plan_with_an_unknown_condition_is_not_picked_as_best():
    """Every storm run of the headway-4 plan failed: its worst case is unknown, so dry 10 cannot win."""
    s, planned, records, _ = _two_conditions()
    rows = []
    for vid, (rec, _) in list(records.items()):
        run = rec.variant
        if not run.baseline and run.deliveries[0].headway_min == 4 and run.scenario.condition == "storm":
            del records[vid]  # failed: no record, no row
            continue
        delay = 100 if run.baseline else (110 if run.deliveries[0].headway_min == 4 else 112)
        rows.append(kpi_row(rec, background_delay_s=delay))
    out = summarize(s, planned, records, rows)
    h4 = plan_of(out, False, headway_min=4.0)
    assert h4.by_condition["storm"].kpi["extra_delay_s"].null_reason == "no valid run"
    assert out.render.best == [plan_of(out, False, headway_min=6.0).plan_id]
    assert out.render.worst == [plan_of(out, False, headway_min=6.0).plan_id]


def test_a_null_delivery_trips_reads_as_zero_for_a_delivery_run():
    s, planned, records, _ = setup()
    # 3 deliveries due, none in tripinfo (delivery_trips NULL), 3 vehicles waiting: all three are the lorries.
    rows = [kpi_row(rec) if rec.variant.baseline else kpi_row(rec, delivery_trips=None, vehicles_waiting=3)
            for rec, _ in records.values()]
    out = summarize(s, planned, records, rows)
    assert plan_of(out, False, headway_min=4.0).by_condition["dry"].kpi["extra_delay_s"].lower_bound is False
    rows = [kpi_row(rec) if rec.variant.baseline else kpi_row(rec, delivery_trips=None, vehicles_waiting=2)
            for rec, _ in records.values()]
    with pytest.raises(kpi.SummaryCheckFailed, match="background waiting is -1"):
        summarize(s, planned, records, rows)


def test_plans_whose_gap_exceeds_the_wider_spread_can_be_told_apart():
    s, planned, records, _ = setup()
    rows = []
    for rec, _ in records.values():
        run = rec.variant
        delay = 100 if run.baseline else (110 if run.deliveries[0].headway_min == 4 else 150) + run.seed
        rows.append(kpi_row(rec, background_delay_s=delay))
    out = summarize(s, planned, records, rows)  # gap 40, spreads 2
    assert [c for c in out.cannot_tell_apart if c.kpi == "extra_delay_s"] == []
