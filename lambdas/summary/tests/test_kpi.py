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


# ---------------------------------------------------------------- the delivery KPIs with values (ticket #38)
#
# Design §5.2 (median, spread, "cannot tell apart", two decimals) and §7.2 (the delivery columns), on rows that
# carry delivery KPI values. Every number in these cases is an invented test value, not a traffic figure.
# Each KPI row is one that workflows/sql/kpi.sql can return for its run:
# - a delivery run with values carries all three delivery KPIs and delivery_trips 3 (kpi_row's default: every
#   delivery due is in tripinfo);
# - a delivery run without values has no delivery row in tripinfo: delivery_trips and the three KPIs are NULL, and
#   its 3 lorries due are still waiting (as test_a_null_delivery_trips_reads_as_zero_for_a_delivery_run sets it);
# - a baseline run never carries a delivery value.
# Each row keeps waiting <= median duration <= p90 duration < 900 s, the length of the 22:00 to 22:15 window.
# Every expected number is written out, with its arithmetic beside it.

# One run each for seeds 1, 2 and 3: (delivery_median_duration_s, delivery_p90_duration_s, delivery_waiting_s).
H4_DRY = [(431, 492, 41), (389, 517, 85), (402, 448, 66)]
H6_DRY = [(455, 601, 97), (478, 533, 120), (419, 560, 61)]


def _delivery_rows(records, values):
    """KPI rows for `records`. `values[(headway_min, condition)]` lists, for seeds 1, 2 and 3, a delivery run's
    (median duration, p90 duration, waiting), or None for a run with no delivery in tripinfo."""
    rows = []
    for rec, _ in records.values():
        run = rec.variant
        if run.baseline:
            rows.append(kpi_row(rec))
            continue
        got = values[(run.deliveries[0].headway_min, run.scenario.condition)][run.seed - 1]
        if got is None:
            rows.append(kpi_row(rec, delivery_trips=None, vehicles_waiting=3))
        else:
            rows.append(kpi_row(rec, delivery_median_duration_s=got[0], delivery_p90_duration_s=got[1],
                                delivery_waiting_s=got[2]))
    return rows


def _median_min_max(result, name):
    stat = result.kpi[name]
    return stat.median, stat.min, stat.max


def test_delivery_kpis_give_median_min_and_max_per_plan_and_the_baseline_keeps_its_null_reason():
    s, planned, records, _ = setup()
    out = summarize(s, planned, records, _delivery_rows(records, {(4, "dry"): H4_DRY, (6, "dry"): H6_DRY}))
    h4 = plan_of(out, False, headway_min=4.0).by_condition["dry"]
    h6 = plan_of(out, False, headway_min=6.0).by_condition["dry"]
    # Expected (median, min, max). No column is in seed order, so no median is seed 2's value, and none is the
    # mean. Within a plan no two KPIs share a median, a minimum or a maximum.
    # headway 4, median duration 431, 389, 402: in order 389, 402, 431 (mean 1222 / 3 = 407.33)
    assert _median_min_max(h4, "delivery_median_duration_s") == (402, 389, 431)
    # headway 4, p90 duration 492, 517, 448: in order 448, 492, 517 (mean 1457 / 3 = 485.67)
    assert _median_min_max(h4, "delivery_p90_duration_s") == (492, 448, 517)
    # headway 4, waiting 41, 85, 66: in order 41, 66, 85 (mean 192 / 3 = 64)
    assert _median_min_max(h4, "delivery_waiting_s") == (66, 41, 85)
    # headway 6, median duration 455, 478, 419: in order 419, 455, 478 (mean 1352 / 3 = 450.67)
    assert _median_min_max(h6, "delivery_median_duration_s") == (455, 419, 478)
    # headway 6, p90 duration 601, 533, 560: in order 533, 560, 601 (mean 1694 / 3 = 564.67)
    assert _median_min_max(h6, "delivery_p90_duration_s") == (560, 533, 601)
    # headway 6, waiting 97, 120, 61: in order 61, 97, 120 (mean 278 / 3 = 92.67)
    assert _median_min_max(h6, "delivery_waiting_s") == (97, 61, 120)
    assert h4.seeds == 3 and h6.seeds == 3
    # the baseline plan has no delivery: each delivery KPI stays null, with its reason
    base = next(p for p in out.plans if p.baseline).by_condition["dry"]
    for name in ("delivery_median_duration_s", "delivery_p90_duration_s", "delivery_waiting_s"):
        assert _median_min_max(base, name) == (None, None, None)
        assert base.kpi[name].null_reason == "not computed until M5b"


def test_delivery_kpi_statistics_are_rounded_to_two_decimals():
    s, planned, records, _ = setup()
    h4_values = [(412.344, 498.736, 58.283), (398.126, 471.452, 61.917), (427.871, 520.619, 47.538)]
    out = summarize(s, planned, records, _delivery_rows(records, {(4, "dry"): h4_values, (6, "dry"): H6_DRY}))
    h4 = plan_of(out, False, headway_min=4.0).by_condition["dry"]
    # No third decimal is a 5: no value lies on a half of the second decimal, where design §5.2 names no direction.
    # median duration, in order 398.126, 412.344, 427.871: the median goes down, the min up, the max down
    assert _median_min_max(h4, "delivery_median_duration_s") == (412.34, 398.13, 427.87)
    # p90 duration, in order 471.452, 498.736, 520.619: the median goes up, the min down, the max up
    assert _median_min_max(h4, "delivery_p90_duration_s") == (498.74, 471.45, 520.62)
    # waiting, in order 47.538, 58.283, 61.917: the median goes down, the min up, the max up
    assert _median_min_max(h4, "delivery_waiting_s") == (58.28, 47.54, 61.92)


def test_delivery_kpi_worst_case_names_the_condition_with_the_higher_median():
    s, planned, records, _ = _two_conditions()
    values = {
        (4, "dry"): H4_DRY,
        (4, "storm"): [(474, 566, 52), (468, 603, 38), (513, 571, 91)],
        (6, "dry"): H6_DRY,
        (6, "storm"): [(497, 552, 131), (506, 529, 104), (489, 547, 126)],
    }
    out = summarize(s, planned, records, _delivery_rows(records, values))
    h4, h6 = plan_of(out, False, headway_min=4.0), plan_of(out, False, headway_min=6.0)
    # headway 4 under dry, as in the first case: medians 402, 492 and 66
    assert _median_min_max(h4.by_condition["dry"], "delivery_median_duration_s") == (402, 389, 431)
    assert _median_min_max(h4.by_condition["dry"], "delivery_p90_duration_s") == (492, 448, 517)
    assert _median_min_max(h4.by_condition["dry"], "delivery_waiting_s") == (66, 41, 85)
    # headway 4 under storm: median duration 474, 468, 513, in order 468, 474, 513
    assert _median_min_max(h4.by_condition["storm"], "delivery_median_duration_s") == (474, 468, 513)
    # p90 duration 566, 603, 571, in order 566, 571, 603
    assert _median_min_max(h4.by_condition["storm"], "delivery_p90_duration_s") == (571, 566, 603)
    # waiting 52, 38, 91, in order 38, 52, 91
    assert _median_min_max(h4.by_condition["storm"], "delivery_waiting_s") == (52, 38, 91)
    # headway 4, medians dry | storm: duration 402 | 474, p90 492 | 571, waiting 66 | 52. Waiting's highest single
    # value is storm's 91, and its higher median is dry's 66: the worst case goes by the median.
    assert h4.worst_case["delivery_median_duration_s"].model_dump() == {"value": 474, "condition": "storm"}
    assert h4.worst_case["delivery_p90_duration_s"].model_dump() == {"value": 571, "condition": "storm"}
    assert h4.worst_case["delivery_waiting_s"].model_dump() == {"value": 66, "condition": "dry"}
    # headway 6 under dry, as in the first case: medians 455, 560 and 97
    assert _median_min_max(h6.by_condition["dry"], "delivery_median_duration_s") == (455, 419, 478)
    assert _median_min_max(h6.by_condition["dry"], "delivery_p90_duration_s") == (560, 533, 601)
    assert _median_min_max(h6.by_condition["dry"], "delivery_waiting_s") == (97, 61, 120)
    # headway 6 under storm: median duration 497, 506, 489, in order 489, 497, 506
    assert _median_min_max(h6.by_condition["storm"], "delivery_median_duration_s") == (497, 489, 506)
    # p90 duration 552, 529, 547, in order 529, 547, 552
    assert _median_min_max(h6.by_condition["storm"], "delivery_p90_duration_s") == (547, 529, 552)
    # waiting 131, 104, 126, in order 104, 126, 131
    assert _median_min_max(h6.by_condition["storm"], "delivery_waiting_s") == (126, 104, 131)
    # headway 6, medians dry | storm: duration 455 | 497, p90 560 | 547, waiting 97 | 126
    assert h6.worst_case["delivery_median_duration_s"].model_dump() == {"value": 497, "condition": "storm"}
    assert h6.worst_case["delivery_p90_duration_s"].model_dump() == {"value": 560, "condition": "dry"}
    assert h6.worst_case["delivery_waiting_s"].model_dump() == {"value": 126, "condition": "storm"}
    # the baseline plan has no delivery value under either condition, so no worst case
    base = next(p for p in out.plans if p.baseline)
    for name in ("delivery_median_duration_s", "delivery_p90_duration_s", "delivery_waiting_s"):
        assert base.worst_case[name].model_dump() == {"value": None, "condition": None}


# Headway 4 in the first three cases of the bound test. Median duration 404, 400, 402: in order 400, 402, 404, so
# median 402 and spread 404 - 400 = 4.
H4_SPREAD_4 = [(404, 498, 44), (400, 492, 40), (402, 495, 41)]


@pytest.mark.parametrize("h4_values, h4_duration, h6_values, h6_duration, listed", [
    # headway 6, median duration 417, 407, 410: median 410, spread 417 - 407 = 10. Gap 410 - 402 = 8: above the
    # narrower spread (4) and below the wider one (10), so it is the wider spread that lists the pair.
    pytest.param(H4_SPREAD_4, (402, 400, 404),
                 [(417, 560, 75), (407, 548, 70), (410, 553, 72)], (410, 407, 417), True, id="below"),
    # 419, 409, 412: median 412, spread 419 - 409 = 10. Gap 412 - 402 = 10, equal to the wider spread.
    pytest.param(H4_SPREAD_4, (402, 400, 404),
                 [(419, 560, 75), (409, 548, 70), (412, 553, 72)], (412, 409, 419), True, id="equal"),
    # 420, 410, 413: median 413, spread 420 - 410 = 10. Gap 413 - 402 = 11, above the wider spread.
    pytest.param(H4_SPREAD_4, (402, 400, 404),
                 [(420, 560, 75), (410, 548, 70), (413, 553, 72)], (413, 410, 420), False, id="above"),
    # "below" mirrored: here headway 4 has the wider spread. Headway 4, median duration 409, 399, 402: in order
    # 399, 402, 409, so median 402 and spread 409 - 399 = 10. Headway 6, 412, 408, 410: in order 408, 410, 412, so
    # median 410 and spread 412 - 408 = 4. Gap 410 - 402 = 8: above the narrower spread (4) and below the wider
    # one (10), so the pair is listed. With "below", this shows that the wider spread counts whichever plan has it.
    pytest.param([(409, 498, 44), (399, 492, 40), (402, 495, 41)], (402, 399, 409),
                 [(412, 560, 75), (408, 548, 70), (410, 553, 72)], (410, 408, 412), True, id="mirrored"),
])
def test_delivery_plans_cannot_be_told_apart_while_the_gap_is_within_the_wider_spread(
        h4_values, h4_duration, h6_values, h6_duration, listed):
    """Design §5.2: "cannot tell apart" "when the gap between medians is not larger than the wider spread"."""
    s, planned, records, _ = setup()
    out = summarize(s, planned, records, _delivery_rows(records, {(4, "dry"): h4_values, (6, "dry"): h6_values}))
    h4, h6 = plan_of(out, False, headway_min=4.0), plan_of(out, False, headway_min=6.0)
    # on the median duration the pair is listed once, under dry, as the two delivery plans; above the bound it is not
    pairs = [c for c in out.cannot_tell_apart if c.kpi == "delivery_median_duration_s"]
    assert [(c.condition, set(c.plans), len(c.plans)) for c in pairs] == (
        [("dry", {h4.plan_id, h6.plan_id}, 2)] if listed else [])
    # the same two plans are told apart on the other two delivery KPIs, in every case
    assert [c for c in out.cannot_tell_apart if c.kpi in ("delivery_p90_duration_s", "delivery_waiting_s")] == []
    # The statistics those verdicts rest on.
    # median duration: both plans as the case says
    assert _median_min_max(h4.by_condition["dry"], "delivery_median_duration_s") == h4_duration
    assert _median_min_max(h6.by_condition["dry"], "delivery_median_duration_s") == h6_duration
    # The other two columns are the same in every case.
    # p90 duration, headway 4: 498, 492, 495, so median 495 and spread 498 - 492 = 6;
    # headway 6: 560, 548, 553, so median 553 and spread 560 - 548 = 12. Gap 553 - 495 = 58, above 12.
    assert _median_min_max(h4.by_condition["dry"], "delivery_p90_duration_s") == (495, 492, 498)
    assert _median_min_max(h6.by_condition["dry"], "delivery_p90_duration_s") == (553, 548, 560)
    # waiting, headway 4: 44, 40, 41, so median 41 and spread 44 - 40 = 4;
    # headway 6: 75, 70, 72, so median 72 and spread 75 - 70 = 5. Gap 72 - 41 = 31, above 5.
    assert _median_min_max(h4.by_condition["dry"], "delivery_waiting_s") == (41, 40, 44)
    assert _median_min_max(h6.by_condition["dry"], "delivery_waiting_s") == (72, 70, 75)


def test_a_valid_seed_with_no_delivery_value_is_left_out_of_the_delivery_statistics_and_still_counts_as_a_seed():
    """Design §5.2: a delivery KPI's statistic runs over the valid runs that have a value, while `seeds` and
    `counts.valid` count every valid run. The run left out here marks the statistic (task 15; its tests are below)."""
    s, planned, records, _ = setup()
    h4_values = [(431, 492, 41), (389, 517, 85), None]  # seed 3 is valid and has no delivery in tripinfo
    out = summarize(s, planned, records, _delivery_rows(records, {(4, "dry"): h4_values, (6, "dry"): H6_DRY}))
    h4 = plan_of(out, False, headway_min=4.0).by_condition["dry"]
    # the statistics run over seeds 1 and 2, the two that have a value
    # median duration: (431 + 389) / 2 = 410.0
    assert _median_min_max(h4, "delivery_median_duration_s") == (410.0, 389, 431)
    # p90 duration: (492 + 517) / 2 = 504.5
    assert _median_min_max(h4, "delivery_p90_duration_s") == (504.5, 492, 517)
    # waiting: (41 + 85) / 2 = 63.0
    assert _median_min_max(h4, "delivery_waiting_s") == (63.0, 41, 85)
    assert h4.seeds == 3 and h4.counts.valid == 3


def test_an_invalid_seed_with_delivery_values_does_not_move_the_delivery_statistics():
    s, planned, records, _ = setup()
    bad = next(r for r in planned if not r.baseline and r.deliveries[0].headway_min == 4 and r.seed == 2)
    records[bad.variant_id] = (record(bad, valid=False), EARLY)
    h4_values = [(431, 492, 41), (880, 895, 790), (402, 448, 66)]  # seed 2 is invalid, and far from the others
    rows = _delivery_rows(records, {(4, "dry"): h4_values, (6, "dry"): H6_DRY})
    # the record and the row both say the run is invalid, and the row carries its values
    bad_row = next(r for r in rows if r["variant_id"] == bad.variant_id)
    assert (bad_row["valid"], bad_row["delivery_median_duration_s"]) == ("false", "880")
    out = summarize(s, planned, records, rows)
    h4 = plan_of(out, False, headway_min=4.0).by_condition["dry"]
    # over seeds 1 and 3 only. Median duration: (431 + 402) / 2 = 416.5
    assert _median_min_max(h4, "delivery_median_duration_s") == (416.5, 402, 431)
    # p90 duration: (492 + 448) / 2 = 470.0
    assert _median_min_max(h4, "delivery_p90_duration_s") == (470.0, 448, 492)
    # waiting: (41 + 66) / 2 = 53.5
    assert _median_min_max(h4, "delivery_waiting_s") == (53.5, 41, 66)
    assert h4.seeds == 2
    assert h4.counts.model_dump() == {"planned": 3, "valid": 2, "invalid": 1, "failed": 0, "late": 0,
                                      "no_baseline": 0}


def test_a_delivery_kpi_of_zero_is_a_value_in_the_statistics_the_worst_case_and_the_comparison():
    """The query can return 0 for a delivery KPI: lorries that never stop have a median `waiting_time` of 0
    (workflows/sql/kpi.sql). A 0 is a value, not a missing one."""
    s, planned, records, _ = setup()
    h4_values = [(431, 492, 0), (389, 517, 7), (402, 448, 0)]  # seeds 1 and 3 waited 0 s
    h6_values = [(455, 601, 3), (478, 533, 5), (419, 560, 4)]
    out = summarize(s, planned, records, _delivery_rows(records, {(4, "dry"): h4_values, (6, "dry"): h6_values}))
    h4, h6 = plan_of(out, False, headway_min=4.0), plan_of(out, False, headway_min=6.0)
    # headway 4, waiting 0, 7, 0: in order 0, 0, 7. The two 0s are kept: the median and the minimum are 0, not null.
    assert _median_min_max(h4.by_condition["dry"], "delivery_waiting_s") == (0, 0, 7)
    # headway 6, waiting 3, 5, 4: in order 3, 4, 5
    assert _median_min_max(h6.by_condition["dry"], "delivery_waiting_s") == (4, 3, 5)
    # one condition, so headway 4's worst case is its median under dry, which is 0: a value, with its condition
    assert h4.worst_case["delivery_waiting_s"].model_dump() == {"value": 0, "condition": "dry"}
    # A plan whose median is 0 is still compared. Gap 4 - 0 = 4; spreads 7 - 0 = 7 and 5 - 3 = 2. The gap is below
    # the wider spread (7), so the pair is listed.
    pairs = [c for c in out.cannot_tell_apart if c.kpi == "delivery_waiting_s"]
    assert [(c.condition, set(c.plans), len(c.plans)) for c in pairs] == [("dry", {h4.plan_id, h6.plan_id}, 2)]


# ---------------------------------------------------------------- on the bound, as printed (ticket #86)
#
# Design §5.2 lists two plans as "cannot tell apart" on a KPI "when the gap between medians is not larger than the
# wider spread". A pair is on the bound when the gap between its two medians equals the wider spread, as the
# statistics are printed (two decimals). The verdict goes by the statistics as printed, so it is the same at every
# size of value, for either order of the two plans and on either side of zero: listed on the bound and below it,
# not listed above it. In binary floating point 0.3 - 0.1 is 0.19999999999999998 and 0.4 - 0.2 is 0.2, so a
# comparison made in floats lists a pair on the bound at one size of value and not at another.
#
# Every value in these cases is an invented test value, not a traffic figure.
# Each KPI row is one that workflows/sql/kpi.sql can return for its run. A baseline row is kpi_row's own: background
# delay 100.0 and no delivery value. A delivery run's row carries all three delivery KPIs and delivery_trips 3
# (kpi_row's default), with waiting <= median duration <= p90 duration < 900 s:
# - a case on the waiting: median duration 400, p90 duration 500, and the case's waiting;
# - a case on the median duration: the case's median duration, p90 duration 500, and waiting 50;
# - a case on the extra delay: median duration 400, p90 duration 500, waiting 50, and the case's background delay.
# The extra delay is not a column. It is a delivery run's background delay minus that of its baseline, the run with
# the same seed and no delivery (100.0 in every seed here), and its median, minimum and maximum are rounded to two
# decimals as every statistic is. So a case on the extra delay gives the background delay: "100.1" for an extra
# delay of 0.1, "99.7" for -0.3. A background delay is a sum of delays and is never below zero; none here is.
# Each row value is written out as text, as the query returns it: none is computed in the test. No value lies on a
# half of the second decimal. Every expected number is written out, with its arithmetic beside it: the median of
# the three seeds, the spread as max - min, and the gap between the two medians.
# Each case looks at its own KPI only. On every other KPI the two plans have equal statistics (gap 0, spread 0), so
# the pair is listed there too, and the cases assert nothing about it.
# The cases that expect "not listed" keep the lower median on the plan that the summary names first (headway 4):
# they must not pin the direction of the gap, that is, which plan's median is taken from which. That is another
# ticket's to settle, not this one's.

# The column of a delivery run's row that carries the case's value.
_BOUND_COLUMN = {
    "delivery_waiting_s": "delivery_waiting_s",
    "delivery_median_duration_s": "delivery_median_duration_s",
    "extra_delay_s": "background_delay_s",
}


def _bound_rows(records, name, texts):
    """KPI rows for a case on the KPI `name`. `texts[headway_min]` lists, for seeds 1, 2 and 3, the text of a
    delivery run's value in the column that carries the case: its waiting, its median duration or, for the extra
    delay, its background delay."""
    rows = []
    for rec, _ in records.values():
        run = rec.variant
        if run.baseline:
            rows.append(kpi_row(rec))
            continue
        values = {"delivery_median_duration_s": "400", "delivery_p90_duration_s": "500", "delivery_waiting_s": "50"}
        values[_BOUND_COLUMN[name]] = texts[run.deliveries[0].headway_min][run.seed - 1]
        rows.append(kpi_row(rec, **values))
    return rows


@pytest.mark.parametrize("name, h4_texts, h6_texts, h4_stat, h6_stat, listed, first_higher", [
    # On the bound, values near 0.
    # Waiting. Headway 4: 0.1, 0.2, 0.3: median 0.2, spread 0.3 - 0.1 = 0.2. Headway 6: 0.4 in every seed: median
    # 0.4, spread 0.4 - 0.4 = 0. Gap 0.4 - 0.2 = 0.2, equal to the wider spread (0.2). The plan with the higher
    # median (0.4) is headway 6, the second of the pair.
    pytest.param("delivery_waiting_s", ["0.1", "0.2", "0.3"], ["0.4", "0.4", "0.4"],
                 (0.2, 0.1, 0.3), (0.4, 0.4, 0.4), True, False,
                 id="waiting 0.1, 0.2, 0.3 against 0.4: listed"),
    # Extra delay. Headway 4: background delays 100.1, 100.2, 100.3 less the baseline's 100.0 give 0.1, 0.2, 0.3:
    # median 0.2, spread 0.3 - 0.1 = 0.2. Headway 6: 100.4 less 100.0 gives 0.4 in every seed: median 0.4, spread
    # 0.4 - 0.4 = 0. Gap 0.4 - 0.2 = 0.2, equal to the wider spread (0.2). The higher median (0.4) is the second
    # plan's.
    pytest.param("extra_delay_s", ["100.1", "100.2", "100.3"], ["100.4", "100.4", "100.4"],
                 (0.2, 0.1, 0.3), (0.4, 0.4, 0.4), True, False,
                 id="extra delay 0.1, 0.2, 0.3 against 0.4: listed"),
    # The same two, with the plans swapped: the pair is listed whichever plan has the wider spread and the lower
    # median.
    # Waiting. Headway 4: 0.4 in every seed: median 0.4, spread 0.4 - 0.4 = 0. Headway 6: 0.1, 0.2, 0.3: median 0.2,
    # spread 0.3 - 0.1 = 0.2. Gap 0.4 - 0.2 = 0.2, equal to the wider spread (0.2). The plan with the higher median
    # (0.4) is headway 4, the first of the pair.
    pytest.param("delivery_waiting_s", ["0.4", "0.4", "0.4"], ["0.1", "0.2", "0.3"],
                 (0.4, 0.4, 0.4), (0.2, 0.1, 0.3), True, True,
                 id="waiting 0.4 against 0.1, 0.2, 0.3 (plans swapped): listed"),
    # Extra delay. Headway 4: 100.4 less 100.0 gives 0.4 in every seed: median 0.4, spread 0.4 - 0.4 = 0. Headway 6:
    # 100.1, 100.2, 100.3 less 100.0 give 0.1, 0.2, 0.3: median 0.2, spread 0.3 - 0.1 = 0.2. Gap 0.4 - 0.2 = 0.2,
    # equal to the wider spread (0.2). The higher median (0.4) is the first plan's.
    pytest.param("extra_delay_s", ["100.4", "100.4", "100.4"], ["100.1", "100.2", "100.3"],
                 (0.4, 0.4, 0.4), (0.2, 0.1, 0.3), True, True,
                 id="extra delay 0.4 against 0.1, 0.2, 0.3 (plans swapped): listed"),
    # On the bound, the same gap and spreads at values near 300.
    # Median duration. Headway 4: 300.1, 300.2, 300.3: median 300.2, spread 300.3 - 300.1 = 0.2. Headway 6: 300.4 in
    # every seed: median 300.4, spread 300.4 - 300.4 = 0. Gap 300.4 - 300.2 = 0.2, equal to the wider spread (0.2).
    # The higher median (300.4) is the second plan's.
    pytest.param("delivery_median_duration_s", ["300.1", "300.2", "300.3"], ["300.4", "300.4", "300.4"],
                 (300.2, 300.1, 300.3), (300.4, 300.4, 300.4), True, False,
                 id="median duration 300.1, 300.2, 300.3 against 300.4: listed"),
    # Extra delay. Headway 4: background delays 400.1, 400.2, 400.3 less 100.0 give 300.1, 300.2, 300.3: median
    # 300.2, spread 300.3 - 300.1 = 0.2. Headway 6: 400.4 less 100.0 gives 300.4 in every seed: median 300.4, spread
    # 300.4 - 300.4 = 0. Gap 300.4 - 300.2 = 0.2, equal to the wider spread (0.2). The higher median (300.4) is the
    # second plan's.
    pytest.param("extra_delay_s", ["400.1", "400.2", "400.3"], ["400.4", "400.4", "400.4"],
                 (300.2, 300.1, 300.3), (300.4, 300.4, 300.4), True, False,
                 id="extra delay 300.1, 300.2, 300.3 against 300.4: listed"),
    # The same two, with the plans swapped.
    # Median duration. Headway 4: 300.4 in every seed: median 300.4, spread 300.4 - 300.4 = 0. Headway 6: 300.1,
    # 300.2, 300.3: median 300.2, spread 300.3 - 300.1 = 0.2. Gap 300.4 - 300.2 = 0.2, equal to the wider spread
    # (0.2). The higher median (300.4) is the first plan's.
    pytest.param("delivery_median_duration_s", ["300.4", "300.4", "300.4"], ["300.1", "300.2", "300.3"],
                 (300.4, 300.4, 300.4), (300.2, 300.1, 300.3), True, True,
                 id="median duration 300.4 against 300.1, 300.2, 300.3 (plans swapped): listed"),
    # Extra delay. Headway 4: 400.4 less 100.0 gives 300.4 in every seed: median 300.4, spread 300.4 - 300.4 = 0.
    # Headway 6: 400.1, 400.2, 400.3 less 100.0 give 300.1, 300.2, 300.3: median 300.2, spread 300.3 - 300.1 = 0.2.
    # Gap 300.4 - 300.2 = 0.2, equal to the wider spread (0.2). The higher median (300.4) is the first plan's.
    pytest.param("extra_delay_s", ["400.4", "400.4", "400.4"], ["400.1", "400.2", "400.3"],
                 (300.4, 300.4, 300.4), (300.2, 300.1, 300.3), True, True,
                 id="extra delay 300.4 against 300.1, 300.2, 300.3 (plans swapped): listed"),
    # One hundredth above the bound, at both sizes of value: not listed. The lower median is the first plan's.
    # Waiting. Headway 4: 0.1, 0.2, 0.3: median 0.2, spread 0.3 - 0.1 = 0.2. Headway 6: 0.41 in every seed: median
    # 0.41, spread 0.41 - 0.41 = 0. Gap 0.41 - 0.2 = 0.21, above the wider spread (0.2).
    pytest.param("delivery_waiting_s", ["0.1", "0.2", "0.3"], ["0.41", "0.41", "0.41"],
                 (0.2, 0.1, 0.3), (0.41, 0.41, 0.41), False, None,
                 id="waiting 0.1, 0.2, 0.3 against 0.41: not listed"),
    # Extra delay. Headway 4: 100.1, 100.2, 100.3 less 100.0 give 0.1, 0.2, 0.3: median 0.2, spread 0.3 - 0.1 = 0.2.
    # Headway 6: 100.41 less 100.0 gives 0.41 in every seed: median 0.41, spread 0.41 - 0.41 = 0. Gap
    # 0.41 - 0.2 = 0.21, above the wider spread (0.2).
    pytest.param("extra_delay_s", ["100.1", "100.2", "100.3"], ["100.41", "100.41", "100.41"],
                 (0.2, 0.1, 0.3), (0.41, 0.41, 0.41), False, None,
                 id="extra delay 0.1, 0.2, 0.3 against 0.41: not listed"),
    # Median duration. Headway 4: 300.1, 300.2, 300.3: median 300.2, spread 300.3 - 300.1 = 0.2. Headway 6: 300.41
    # in every seed: median 300.41, spread 300.41 - 300.41 = 0. Gap 300.41 - 300.2 = 0.21, above the wider spread
    # (0.2).
    pytest.param("delivery_median_duration_s", ["300.1", "300.2", "300.3"], ["300.41", "300.41", "300.41"],
                 (300.2, 300.1, 300.3), (300.41, 300.41, 300.41), False, None,
                 id="median duration 300.1, 300.2, 300.3 against 300.41: not listed"),
    # Extra delay. Headway 4: 400.1, 400.2, 400.3 less 100.0 give 300.1, 300.2, 300.3: median 300.2, spread
    # 300.3 - 300.1 = 0.2. Headway 6: 400.41 less 100.0 gives 300.41 in every seed: median 300.41, spread
    # 300.41 - 300.41 = 0. Gap 300.41 - 300.2 = 0.21, above the wider spread (0.2).
    pytest.param("extra_delay_s", ["400.1", "400.2", "400.3"], ["400.41", "400.41", "400.41"],
                 (300.2, 300.1, 300.3), (300.41, 300.41, 300.41), False, None,
                 id="extra delay 300.1, 300.2, 300.3 against 300.41: not listed"),
    # One hundredth below the bound: listed.
    # Waiting. Headway 4: 0.1, 0.2, 0.3: median 0.2, spread 0.3 - 0.1 = 0.2. Headway 6: 0.39 in every seed: median
    # 0.39, spread 0.39 - 0.39 = 0. Gap 0.39 - 0.2 = 0.19, below the wider spread (0.2). The higher median (0.39) is
    # the second plan's.
    pytest.param("delivery_waiting_s", ["0.1", "0.2", "0.3"], ["0.39", "0.39", "0.39"],
                 (0.2, 0.1, 0.3), (0.39, 0.39, 0.39), True, False,
                 id="waiting 0.1, 0.2, 0.3 against 0.39: listed"),
    # Extra delay. Headway 4: 100.1, 100.2, 100.3 less 100.0 give 0.1, 0.2, 0.3: median 0.2, spread 0.3 - 0.1 = 0.2.
    # Headway 6: 100.39 less 100.0 gives 0.39 in every seed: median 0.39, spread 0.39 - 0.39 = 0. Gap
    # 0.39 - 0.2 = 0.19, below the wider spread (0.2). The higher median (0.39) is the second plan's.
    pytest.param("extra_delay_s", ["100.1", "100.2", "100.3"], ["100.39", "100.39", "100.39"],
                 (0.2, 0.1, 0.3), (0.39, 0.39, 0.39), True, False,
                 id="extra delay 0.1, 0.2, 0.3 against 0.39: listed"),
    # Below zero: a delivery run whose background delay is under its baseline's has an extra delay below zero.
    # On the bound. Headway 4: background delays 99.7, 99.8, 99.9 less 100.0 give -0.3, -0.2, -0.1: median -0.2,
    # spread -0.1 - (-0.3) = 0.2. Headway 6: 99.6 less 100.0 gives -0.4 in every seed: median -0.4, spread
    # -0.4 - (-0.4) = 0. Gap -0.2 - (-0.4) = 0.2, equal to the wider spread (0.2). The higher median (-0.2) is the
    # first plan's.
    pytest.param("extra_delay_s", ["99.7", "99.8", "99.9"], ["99.6", "99.6", "99.6"],
                 (-0.2, -0.3, -0.1), (-0.4, -0.4, -0.4), True, True,
                 id="extra delay -0.3, -0.2, -0.1 against -0.4: listed"),
    # One hundredth above the bound. Here the plans are swapped, so that the lower median (-0.41) is the first
    # plan's, as in every case that expects "not listed". Headway 4: 99.59 less 100.0 gives -0.41 in every seed:
    # median -0.41, spread -0.41 - (-0.41) = 0. Headway 6: 99.7, 99.8, 99.9 less 100.0 give -0.3, -0.2, -0.1: median
    # -0.2, spread -0.1 - (-0.3) = 0.2. Gap -0.2 - (-0.41) = 0.21, above the wider spread (0.2).
    pytest.param("extra_delay_s", ["99.59", "99.59", "99.59"], ["99.7", "99.8", "99.9"],
                 (-0.41, -0.41, -0.41), (-0.2, -0.3, -0.1), False, None,
                 id="extra delay -0.41 against -0.3, -0.2, -0.1 (plans swapped): not listed"),
])
def test_the_gap_and_the_wider_spread_are_compared_as_the_statistics_are_printed(
        name, h4_texts, h6_texts, h4_stat, h6_stat, listed, first_higher):
    """Design §5.2: "cannot tell apart" "when the gap between medians is not larger than the wider spread", with
    the gap and the spreads taken from the statistics as they are printed."""
    s, planned, records, _ = setup()
    out = summarize(s, planned, records, _bound_rows(records, name, {4: h4_texts, 6: h6_texts}))
    h4, h6 = plan_of(out, False, headway_min=4.0), plan_of(out, False, headway_min=6.0)
    # The statistics the verdict rests on, as printed: (median, min, max) of both plans on the case's KPI.
    assert _median_min_max(h4.by_condition["dry"], name) == h4_stat
    assert _median_min_max(h6.by_condition["dry"], name) == h6_stat
    # The verdict, on the case's KPI only.
    pairs = [c for c in out.cannot_tell_apart if c.kpi == name]
    if not listed:
        assert pairs == []
        return
    # listed once, under dry, as the two delivery plans
    assert [(c.condition, set(c.plans), len(c.plans)) for c in pairs] == [("dry", {h4.plan_id, h6.plan_id}, 2)]
    # Whether the first plan of the listed pair has the higher median, read from the pair itself in the order it
    # names its plans. An input and its swap differ in this, so the pair is shown to be listed in either order.
    first, second = (next(p for p in out.plans if p.plan_id == plan_id).by_condition["dry"].kpi[name].median
                     for plan_id in pairs[0].plans)
    assert (first > second) is first_higher


# ---------------------------------------------------------------- behaviours that no test pinned (ticket #87)
#
# Behaviours of the summary that one changed line of kpi.py could alter while every test above still passed. Each
# case below fails under such a change (docs/50-implementations/m5b-personas-deliveries.md, "Ticket #87"):
# - a delivery run whose baseline is invalid is left out of the extra delay only, and its delivery KPIs still count
#   (R6.5; design §5.2);
# - the gap between two medians is a distance: a pair well above the wider spread is told apart whichever of the two
#   plans has the higher median (design §5.2);
# - a median over two runs is rounded once, after the mean of the two values is taken (design §5.2: "Floats are
#   rounded as M2 rounds tables (two decimals)");
# - one valid run gives a statistic: its median, minimum and maximum are that run's value (what the code does today);
# - a delivery plan with no valid run gives `no valid run` as the reason on each delivery KPI (design §7.3);
# - the gap is taken in decimal, as the spreads are (the section above, ticket #86).
#
# Every value in these cases is an invented test value, not a traffic figure. Every expected number is written out,
# with its arithmetic beside it. No row value and no expected number lies on a half of the second decimal.
# Each KPI row is one that workflows/sql/kpi.sql can return for its run, by the rule of the section for ticket #38.
# A baseline row is kpi_row's own: background delay 100.0 and no delivery value. Every delivery run's row, valid or
# invalid, carries all three delivery KPIs and delivery_trips 3 (kpi_row's default), with waiting <= median duration
# <= p90 duration < 900 s. A run is invalid in its record and in its row: its record is replaced by
# record(run, valid=False) before the rows are built, and kpi_row takes the row's `valid` from the record.
# No case here has a valid run without a delivery value. Where a statistic rests on fewer runs than the plan has
# seeds, the other runs are invalid; the case on rounding has a study of two seeds.
# No case asserts `lower_bound` or `worst_case`. What a delivery statistic says when it rests on missing or
# unfinished lorries, and the worst case of a plan with a condition that has no value, are ticket #85's.
#
# One row above does not agree with its record, and this ticket leaves it as it is. The row of a delivery run
# without a delivery value says vehicles_waiting 3 (in _delivery_rows, and in the test of a null delivery_trips),
# and kpi_row gives it vehicles_inserted 113 and `valid` true. Its record is the golden run's, in which conftest's
# record() changes neither the counts nor the quality gate's checks. The fields that do not agree:
# - the row's vehicles_waiting is 3, the record's counts.waiting is 0;
# - on the row's numbers the backlog share is 3 / (113 + 3) = 0.0259, above the record's threshold 0.02, so the gate
#   would fail the run (sim/simkit/gate.py: a share above its threshold fails), while the record's check
#   backlog_share has value 0.0 and passed, and quality_gate.valid is true.
# A higher vehicles_inserted in the row would bring the share under the threshold and would then differ from the
# record's counts.inserted 113, with counts.waiting still 0. A record with 3 waiting needs a change to conftest.py
# or to an older test, and neither is this ticket's to change.


def test_a_delivery_run_with_no_valid_baseline_counts_in_each_delivery_statistic_and_not_in_the_extra_delay():
    """R6.5: "A delivery run whose baseline is invalid or missing shall be left out of the extra delay only, and
    counted; its other KPIs still count." Here the run without a baseline moves every delivery statistic."""
    s, planned, records, _ = setup()
    base2 = next(r for r in planned if r.baseline and r.seed == 2)
    records[base2.variant_id] = (record(base2, valid=False), EARLY)  # seed 2's baseline is invalid
    # For seeds 1, 2 and 3: a delivery run's (median duration, p90 duration, waiting, background delay), as text.
    # Seed 2 of headway 4 holds the lowest median duration, the highest p90 duration and the middle waiting, and its
    # background delay is far from the other two.
    values = {
        4: [("412", "536", "47", "113.4"), ("371", "588", "58", "187.9"), ("447", "509", "83", "121.8")],
        6: [("455", "601", "97", "131.2"), ("478", "533", "120", "164.5"), ("419", "560", "61", "140.6")],
    }
    rows = []
    for rec, _ in records.values():
        run = rec.variant
        if run.baseline:
            rows.append(kpi_row(rec))
            continue
        duration, p90, waiting, delay = values[run.deliveries[0].headway_min][run.seed - 1]
        rows.append(kpi_row(rec, delivery_median_duration_s=duration, delivery_p90_duration_s=p90,
                            delivery_waiting_s=waiting, background_delay_s=delay))
    # the baseline's record and its row both say that it is invalid
    assert next(r for r in rows if r["variant_id"] == base2.variant_id)["valid"] == "false"
    out = summarize(s, planned, records, rows)
    h4 = plan_of(out, False, headway_min=4.0).by_condition["dry"]
    h6 = plan_of(out, False, headway_min=6.0).by_condition["dry"]
    # All three delivery runs of a plan are valid; in each plan seed 2's run has no valid baseline.
    assert h4.counts.valid == 3 and h4.seeds == 3
    assert h4.counts.no_baseline == 1 and h6.counts.no_baseline == 1
    # Headway 4's delivery statistics run over all three seeds: (median, min, max).
    # median duration 412, 371, 447: in order 371, 412, 447. Without seed 2: median (412 + 447) / 2 = 429.5, min 412.
    assert _median_min_max(h4, "delivery_median_duration_s") == (412, 371, 447)
    # p90 duration 536, 588, 509: in order 509, 536, 588. Without seed 2: median (536 + 509) / 2 = 522.5, max 536.
    assert _median_min_max(h4, "delivery_p90_duration_s") == (536, 509, 588)
    # waiting 47, 58, 83: already in order. Without seed 2: median (47 + 83) / 2 = 65.
    assert _median_min_max(h4, "delivery_waiting_s") == (58, 47, 83)
    # The extra delay runs over seeds 1 and 3, the two with a baseline: 113.4 - 100.0 = 13.4 and
    # 121.8 - 100.0 = 21.8, so the median is (13.4 + 21.8) / 2 = 17.6. Seed 2's 187.9 - 100.0 = 87.9 is not in it.
    assert _median_min_max(h4, "extra_delay_s") == (17.6, 13.4, 21.8)


@pytest.mark.parametrize("h4_texts, h6_texts, h4_stat, h6_stat", [
    # Headway 4: waiting 64, 68, 61: in order 61, 64, 68, so median 64 and spread 68 - 61 = 7. Headway 6: 25, 21, 22:
    # in order 21, 22, 25, so median 22 and spread 25 - 21 = 4. Gap 64 - 22 = 42, six times the wider spread (7).
    pytest.param(["64", "68", "61"], ["25", "21", "22"], (64, 61, 68), (22, 21, 25),
                 id="the first plan has the higher median"),
    # The same two columns, with the plans swapped. Headway 4: median 22, spread 25 - 21 = 4. Headway 6: median 64,
    # spread 68 - 61 = 7. Gap 64 - 22 = 42, above the wider spread (7).
    pytest.param(["25", "21", "22"], ["64", "68", "61"], (22, 21, 25), (64, 61, 68),
                 id="the second plan has the higher median"),
])
def test_a_gap_well_above_the_wider_spread_tells_two_plans_apart_whichever_has_the_higher_median(
        h4_texts, h6_texts, h4_stat, h6_stat):
    """Design §5.2: "cannot tell apart" "when the gap between medians is not larger than the wider spread". The
    gap is the distance between the two medians, whichever plan the summary names first."""
    s, planned, records, _ = setup()
    out = summarize(s, planned, records, _bound_rows(records, "delivery_waiting_s", {4: h4_texts, 6: h6_texts}))
    # The order of the two delivery plans in the summary: headway 4's plan, then headway 6's.
    order = [p.parameters["deliveries"][0]["headway_min"] for p in out.plans if not p.baseline]
    assert order == [4.0, 6.0], (
        "this case needs headway 4's plan before headway 6's in the summary: a pair is compared in the summary's "
        "order, and the case says which of the two plans, the first or the second, has the higher median")
    h4, h6 = plan_of(out, False, headway_min=4.0), plan_of(out, False, headway_min=6.0)
    # The statistics the verdict rests on: (median, min, max) of the waiting, as the case says.
    assert _median_min_max(h4.by_condition["dry"], "delivery_waiting_s") == h4_stat
    assert _median_min_max(h6.by_condition["dry"], "delivery_waiting_s") == h6_stat
    # The verdict, on the waiting only: not listed. (On the other KPIs the two plans have equal statistics.)
    assert [c for c in out.cannot_tell_apart if c.kpi == "delivery_waiting_s"] == []


def test_the_median_of_two_runs_is_the_mean_rounded_once_and_not_the_mean_of_the_rounded_values():
    """Design §5.2: the statistics are rounded to two decimals. With an even number of runs the median is the mean
    of the two middle values, and it is that mean that is rounded."""
    # An even number of valued runs by a study of two seeds, not by an invalid seed.
    s, planned, records, _ = setup(spec(seeds=2))
    # Seeds 1 and 2 of headway 4: (median duration, p90 duration, waiting). No third decimal is a 5.
    h4_values = [(418.351, 507.618, 52.376), (418.264, 507.673, 52.413)]
    h6_values = [(455, 601, 97), (478, 533, 120)]
    out = summarize(s, planned, records, _delivery_rows(records, {(4, "dry"): h4_values, (6, "dry"): h6_values}))
    h4 = plan_of(out, False, headway_min=4.0).by_condition["dry"]
    assert h4.seeds == 2
    # In each column the two values, rounded first, are an odd number of hundredths apart, so their mean ends in a
    # 5 in the third decimal and is not the expected median.
    # median duration: (418.264 + 418.351) / 2 = 418.3075, rounded 418.31; the minimum and the maximum go down.
    # Rounded first: (418.26 + 418.35) / 2 = 418.305.
    assert _median_min_max(h4, "delivery_median_duration_s") == (418.31, 418.26, 418.35)
    # p90 duration: (507.618 + 507.673) / 2 = 507.6455, rounded 507.65; the minimum goes up, the maximum down.
    # Rounded first: (507.62 + 507.67) / 2 = 507.645.
    assert _median_min_max(h4, "delivery_p90_duration_s") == (507.65, 507.62, 507.67)
    # waiting: (52.376 + 52.413) / 2 = 52.3945, rounded 52.39; the minimum goes up, the maximum down.
    # Rounded first: (52.38 + 52.41) / 2 = 52.395.
    assert _median_min_max(h4, "delivery_waiting_s") == (52.39, 52.38, 52.41)


def test_one_valid_run_with_a_value_gives_that_value_as_the_median_the_minimum_and_the_maximum():
    """Pins what the code does today: a plan and condition with exactly one valid run reports that run's value as
    the median, the minimum and the maximum of each delivery KPI. What the summary says beside a statistic that
    rests on fewer runs than the plan has seeds is ticket #85's, and is not decided here."""
    s, planned, records, _ = setup()
    for seed in (1, 3):  # seeds 1 and 3 of headway 4 are invalid
        bad = next(r for r in planned if not r.baseline and r.deliveries[0].headway_min == 4 and r.seed == seed)
        records[bad.variant_id] = (record(bad, valid=False), EARLY)
    # The invalid runs carry values, far from the valid run's.
    h4_values = [(880, 895, 790), (406.37, 561.82, 58.14), (871, 889, 802)]
    rows = _delivery_rows(records, {(4, "dry"): h4_values, (6, "dry"): H6_DRY})
    assert sorted(r["valid"] for r in rows) == ["false"] * 2 + ["true"] * 7  # 9 runs, 2 of them invalid
    out = summarize(s, planned, records, rows)
    h4 = plan_of(out, False, headway_min=4.0).by_condition["dry"]
    # seed 2 is the one valid run: each statistic is its value, three times
    assert _median_min_max(h4, "delivery_median_duration_s") == (406.37, 406.37, 406.37)
    assert _median_min_max(h4, "delivery_p90_duration_s") == (561.82, 561.82, 561.82)
    assert _median_min_max(h4, "delivery_waiting_s") == (58.14, 58.14, 58.14)
    assert h4.seeds == 1
    assert h4.counts.model_dump() == {"planned": 3, "valid": 1, "invalid": 2, "failed": 0, "late": 0,
                                      "no_baseline": 0}


def test_a_delivery_plan_with_no_valid_run_gives_no_valid_run_as_the_reason_on_each_delivery_kpi():
    """Design §7.3: "A null statistic carries `null_reason`: `no valid run`, ..." and "With no valid run, `seeds`
    is 0". A delivery KPI has two reasons to be null; with no valid run it is this one."""
    s, planned, records, _ = setup()
    for bad in [r for r in planned if not r.baseline and r.deliveries[0].headway_min == 4]:
        records[bad.variant_id] = (record(bad, valid=False), EARLY)  # every run of headway 4 is invalid
    # The invalid runs carry values.
    h4_values = [(880, 895, 790), (871, 889, 802), (866, 893, 815)]
    rows = _delivery_rows(records, {(4, "dry"): h4_values, (6, "dry"): H6_DRY})
    assert sorted(r["valid"] for r in rows) == ["false"] * 3 + ["true"] * 6  # 9 runs, 3 of them invalid
    out = summarize(s, planned, records, rows)
    h4 = plan_of(out, False, headway_min=4.0).by_condition["dry"]
    assert h4.seeds == 0
    assert h4.counts.model_dump() == {"planned": 3, "valid": 0, "invalid": 3, "failed": 0, "late": 0,
                                      "no_baseline": 0}
    for name in ("delivery_median_duration_s", "delivery_p90_duration_s", "delivery_waiting_s"):
        assert _median_min_max(h4, name) == (None, None, None)
        assert h4.kpi[name].null_reason == "no valid run"
    # headway 6, with its three valid runs, keeps its statistics. Waiting 97, 120, 61: in order 61, 97, 120.
    h6 = plan_of(out, False, headway_min=6.0).by_condition["dry"]
    assert _median_min_max(h6, "delivery_waiting_s") == (97, 61, 120)


@pytest.mark.parametrize("h4_texts, h6_texts, h4_stat, h6_stat", [
    # Headway 4: waiting 0.5, 0.6, 0.7: median 0.6, spread 0.7 - 0.5 = 0.2. Headway 6: 0.8 in every seed: median 0.8,
    # spread 0.8 - 0.8 = 0. Gap 0.8 - 0.6 = 0.2, equal to the wider spread (0.2).
    pytest.param(["0.5", "0.6", "0.7"], ["0.8", "0.8", "0.8"], (0.6, 0.5, 0.7), (0.8, 0.8, 0.8),
                 id="waiting 0.5, 0.6, 0.7 against 0.8"),
    # The same, with the plans swapped. Headway 4: median 0.8, spread 0.8 - 0.8 = 0. Headway 6: median 0.6, spread
    # 0.7 - 0.5 = 0.2. Gap 0.8 - 0.6 = 0.2, equal to the wider spread (0.2).
    pytest.param(["0.8", "0.8", "0.8"], ["0.5", "0.6", "0.7"], (0.8, 0.8, 0.8), (0.6, 0.5, 0.7),
                 id="waiting 0.8 against 0.5, 0.6, 0.7 (plans swapped)"),
])
def test_a_pair_on_the_bound_is_listed_where_the_gap_taken_in_floats_comes_out_above_the_wider_spread(
        h4_texts, h6_texts, h4_stat, h6_stat):
    """Design §5.2, with the gap between the medians taken in decimal from the statistics as printed. In floats
    0.8 - 0.6 comes out as 0.20000000000000007, above a spread of 0.2: a gap taken in floats would not list this
    pair."""
    s, planned, records, _ = setup()
    out = summarize(s, planned, records, _bound_rows(records, "delivery_waiting_s", {4: h4_texts, 6: h6_texts}))
    h4, h6 = plan_of(out, False, headway_min=4.0), plan_of(out, False, headway_min=6.0)
    # The statistics the verdict rests on, as printed: (median, min, max) of the waiting, as the case says.
    assert _median_min_max(h4.by_condition["dry"], "delivery_waiting_s") == h4_stat
    assert _median_min_max(h6.by_condition["dry"], "delivery_waiting_s") == h6_stat
    # On the bound: listed once, under dry, as the two delivery plans.
    pairs = [c for c in out.cannot_tell_apart if c.kpi == "delivery_waiting_s"]
    assert [(c.condition, set(c.plans), len(c.plans)) for c in pairs] == [("dry", {h4.plan_id, h6.plan_id}, 2)]


# ---------------------------------------------------------------- pins before M4 task 15 (ticket #107)
#
# Pins for ticket #107 (M4 task 15: the delivery `lower_bound` and the null worst case), written before kpi.py is
# changed. Each case below passes on the code before the change, and none is claimed to fail there. Each holds what
# `_condition_result` does today for the two KPIs that the pins of ticket #87 (the section above) leave out:
# `max_gate_queue_m` and `extra_delay_s`. Those pins assert the three delivery KPIs only, so a change of
# `_condition_result` that treated the other two KPIs differently would pass every test above. What each case pins:
# - a delivery run whose baseline is invalid is itself valid, is counted in `counts.no_baseline`, is left out of the
#   extra delay, and its `max_gate_queue_m` is in the statistic (R6.5: "its other KPIs still count");
# - one valid run gives a statistic on `max_gate_queue_m` and on `extra_delay_s`: the median, the minimum and the
#   maximum are that run's value;
# - `max_gate_queue_m` of a delivery plan with no valid run is null with the reason `no valid run`, and so is the
#   plan's `extra_delay_s`.
#
# Every value in these cases is an invented test value, not a traffic figure. `max_gate_queue_m` is in metres and
# `background_delay_s` in seconds. Every expected number is written out, with its arithmetic beside it. No row value
# and no expected number lies on a half of the second decimal.
# Each KPI row is one that workflows/sql/kpi.sql can return for its run, by the rules of the sections for tickets
# #38 and #87. A baseline row is kpi_row's own: background delay 100.0, max_gate_queue_m 12.5 and no delivery value.
# Every delivery run's row, valid or invalid, carries all three delivery KPIs (median duration 400, p90 duration 500
# and waiting 50, so waiting <= median duration <= p90 duration < 900 s) and delivery_trips 3 (kpi_row's default),
# with the case's `max_gate_queue_m` and `background_delay_s`. Both are written out as text, as the query returns
# them: none is computed in the test. A valid run always has a `max_gate_queue_m`: without one, `summarize` fails.
# A run is invalid in its record and in its row: its record is replaced by record(run, valid=False) before the rows
# are built, and kpi_row takes the row's `valid` from the record.
# The extra delay is not a column. It is a delivery run's background delay minus that of its baseline, the run with
# the same seed and no delivery (100.0 in every seed here).
# No case here asserts `lower_bound` or `worst_case`: task 15 changes them, and its own tests cover them.

# Headway 6 in the three pins: for seeds 1, 2 and 3, a delivery run's (max_gate_queue_m, background_delay_s), as
# text. Its three runs are valid in every pin.
H6_QUEUE_AND_DELAY = [("22.9", "134.1"), ("44.1", "171.6"), ("13.7", "149.9")]


def _queue_and_delay_rows(records, texts):
    """KPI rows for a pin of ticket #107. `texts[headway_min]` lists, for seeds 1, 2 and 3, the text of a delivery
    run's (max_gate_queue_m, background_delay_s). A baseline row is kpi_row's own."""
    rows = []
    for rec, _ in records.values():
        run = rec.variant
        if run.baseline:
            rows.append(kpi_row(rec))
            continue
        queue, delay = texts[run.deliveries[0].headway_min][run.seed - 1]
        rows.append(kpi_row(rec, delivery_median_duration_s="400", delivery_p90_duration_s="500",
                            delivery_waiting_s="50", max_gate_queue_m=queue, background_delay_s=delay))
    return rows


def test_a_delivery_run_with_no_valid_baseline_counts_in_the_max_gate_queue_and_not_in_the_extra_delay():
    """Pin: it passes on the code before task 15. R6.5: "A delivery run whose baseline is invalid or missing shall
    be left out of the extra delay only, and counted; its other KPIs still count." Here the run without a baseline
    moves the statistic of `max_gate_queue_m`, which ticket #87's pin of the three delivery KPIs does not assert."""
    s, planned, records, _ = setup()
    base2 = next(r for r in planned if r.baseline and r.seed == 2)
    records[base2.variant_id] = (record(base2, valid=False), EARLY)  # seed 2's baseline is invalid
    # Seed 2 holds the lowest gate queue of headway 4 and the highest of headway 6, and in both plans its background
    # delay is far from the other two seeds'.
    h4_texts = [("18.4", "116.3"), ("7.6", "192.7"), ("31.2", "127.9")]
    rows = _queue_and_delay_rows(records, {4: h4_texts, 6: H6_QUEUE_AND_DELAY})
    # the baseline's record and its row both say that it is invalid; the other 8 runs are valid
    assert next(r for r in rows if r["variant_id"] == base2.variant_id)["valid"] == "false"
    assert sorted(r["valid"] for r in rows) == ["false"] + ["true"] * 8
    out = summarize(s, planned, records, rows)
    h4 = plan_of(out, False, headway_min=4.0).by_condition["dry"]
    h6 = plan_of(out, False, headway_min=6.0).by_condition["dry"]
    # All three delivery runs of each plan are valid; in each plan seed 2's run has no valid baseline.
    assert h4.counts.valid == 3 and h4.seeds == 3 and h4.counts.no_baseline == 1
    assert h6.counts.valid == 3 and h6.seeds == 3 and h6.counts.no_baseline == 1
    # The gate queue runs over all three seeds: (median, min, max).
    # headway 4: 18.4, 7.6, 31.2: in order 7.6, 18.4, 31.2. Without seed 2: median (18.4 + 31.2) / 2 = 24.8, min 18.4.
    assert _median_min_max(h4, "max_gate_queue_m") == (18.4, 7.6, 31.2)
    # headway 6: 22.9, 44.1, 13.7: in order 13.7, 22.9, 44.1. Without seed 2: median (22.9 + 13.7) / 2 = 18.3, max
    # 22.9.
    assert _median_min_max(h6, "max_gate_queue_m") == (22.9, 13.7, 44.1)
    # The extra delay runs over seeds 1 and 3, the two with a baseline.
    # headway 4: 116.3 - 100.0 = 16.3 and 127.9 - 100.0 = 27.9, so the median is (16.3 + 27.9) / 2 = 22.1. Seed 2's
    # 192.7 - 100.0 = 92.7 is not in it.
    assert _median_min_max(h4, "extra_delay_s") == (22.1, 16.3, 27.9)
    # headway 6: 134.1 - 100.0 = 34.1 and 149.9 - 100.0 = 49.9, so the median is (34.1 + 49.9) / 2 = 42.0. Seed 2's
    # 171.6 - 100.0 = 71.6 is not in it.
    assert _median_min_max(h6, "extra_delay_s") == (42.0, 34.1, 49.9)


def test_one_valid_run_gives_its_max_gate_queue_and_its_extra_delay_as_the_median_the_minimum_and_the_maximum():
    """Pins what the code does before task 15: a plan and condition with exactly one valid run reports that run's
    value as the median, the minimum and the maximum of `max_gate_queue_m` and of `extra_delay_s`. Ticket #87's pin
    asserts this for the three delivery KPIs only. The one valid run has a valid baseline of its own seed."""
    s, planned, records, _ = setup()
    for seed in (1, 3):  # seeds 1 and 3 of headway 4 are invalid
        bad = next(r for r in planned if not r.baseline and r.deliveries[0].headway_min == 4 and r.seed == seed)
        records[bad.variant_id] = (record(bad, valid=False), EARLY)
    # The invalid runs carry a gate queue and a background delay, far from the valid run's.
    h4_texts = [("83.6", "471.5"), ("17.43", "126.84"), ("79.2", "455.2")]
    rows = _queue_and_delay_rows(records, {4: h4_texts, 6: H6_QUEUE_AND_DELAY})
    assert sorted(r["valid"] for r in rows) == ["false"] * 2 + ["true"] * 7  # 9 runs, 2 of them invalid
    out = summarize(s, planned, records, rows)
    h4 = plan_of(out, False, headway_min=4.0).by_condition["dry"]
    # seed 2 is the one valid run: each statistic is its value, three times
    assert _median_min_max(h4, "max_gate_queue_m") == (17.43, 17.43, 17.43)
    # its extra delay, against the valid baseline of seed 2: 126.84 - 100.0 = 26.84
    assert _median_min_max(h4, "extra_delay_s") == (26.84, 26.84, 26.84)
    assert h4.seeds == 1
    assert h4.counts.model_dump() == {"planned": 3, "valid": 1, "invalid": 2, "failed": 0, "late": 0,
                                      "no_baseline": 0}


def test_a_delivery_plan_with_no_valid_run_gives_no_valid_run_as_the_reason_on_the_max_gate_queue():
    """Pin: it passes on the code before task 15. Design §7.3: "A null statistic carries `null_reason`: `no valid
    run`, ..." and "With no valid run, `seeds` is 0". Ticket #87's pin asserts the reason on the three delivery KPIs;
    this one asserts it on `max_gate_queue_m`, and on the plan's `extra_delay_s`, where the code gives the same
    reason."""
    s, planned, records, _ = setup()
    for bad in [r for r in planned if not r.baseline and r.deliveries[0].headway_min == 4]:
        records[bad.variant_id] = (record(bad, valid=False), EARLY)  # every run of headway 4 is invalid
    # The invalid runs carry a gate queue and a background delay.
    h4_texts = [("83.6", "471.5"), ("88.3", "462.9"), ("79.2", "455.2")]
    rows = _queue_and_delay_rows(records, {4: h4_texts, 6: H6_QUEUE_AND_DELAY})
    assert sorted(r["valid"] for r in rows) == ["false"] * 3 + ["true"] * 6  # 9 runs, 3 of them invalid
    out = summarize(s, planned, records, rows)
    h4 = plan_of(out, False, headway_min=4.0).by_condition["dry"]
    assert h4.seeds == 0
    assert h4.counts.model_dump() == {"planned": 3, "valid": 0, "invalid": 3, "failed": 0, "late": 0,
                                      "no_baseline": 0}
    assert _median_min_max(h4, "max_gate_queue_m") == (None, None, None)
    assert h4.kpi["max_gate_queue_m"].null_reason == "no valid run"
    assert _median_min_max(h4, "extra_delay_s") == (None, None, None)
    assert h4.kpi["extra_delay_s"].null_reason == "no valid run"
    # headway 6, with its three valid runs, keeps its statistics.
    h6 = plan_of(out, False, headway_min=6.0).by_condition["dry"]
    assert h6.seeds == 3
    # gate queue 22.9, 44.1, 13.7: in order 13.7, 22.9, 44.1
    assert _median_min_max(h6, "max_gate_queue_m") == (22.9, 13.7, 44.1)
    # extra delay 134.1 - 100.0 = 34.1, 171.6 - 100.0 = 71.6 and 149.9 - 100.0 = 49.9: in order 34.1, 49.9, 71.6
    assert _median_min_max(h6, "extra_delay_s") == (49.9, 34.1, 71.6)


# ---------------------------------------------------------------- M4 task 15 (ticket #107)
#
# Task 15 of M4's plan (.kiro/specs/m4-study-runner/tasks.md): Ahmad's answers 1(b), 2(b) and 3(a) of 29 Dec 2026 on
# ticket #85 (requirements OQ-29), as design §5.2 states them in its bullets "delivery statistics", "worst case" and
# "render picks". OQ-30, OQ-31 and OQ-32 stand at their "until answered" text.
# - 1(b): a delivery statistic that has a value is marked `lower_bound: true` when a valid run of the plan under the
#   condition, in the statistic or left out of it, has a delivery that is due and not finished in tripinfo: fewer
#   `delivery.` rows than deliveries due (`delivery_trips`, a null read as 0, below the deliveries due), or a
#   `delivery.` row not finished (`delivery_unfinished` above 0).
# - 2(b): a plan's worst case on a KPI is null, `value` and `condition`, when one of its conditions has no value for
#   that KPI.
# - 3(a): on equal medians the worst case names the first condition in sorted order. No code changed for it.
#
# A case below whose name starts with `test_pin_` passes on the code before task 15 and is not claimed to fail there:
# it holds something that the task keeps. Every other case fails on the code before task 15.
#
# Every value in these cases is an invented test value, not a traffic figure. Every expected number is written out,
# with its arithmetic beside it. No row value and no expected number lies on a half of the second decimal.
# Each KPI row is one that workflows/sql/kpi.sql can return for its run, and it agrees with its own record: every
# record and row of this section comes from `_run_row`, which gives the run's counts to both.
# - The record: `counts.inserted`, `counts.waiting` and `counts.running` are the case's, `counts.loaded` is inserted +
#   waiting, tripinfo has one row per vehicle inserted, and the quality gate's checks and `valid` are what M2's gate
#   gives for those counts (conftest's `record`, with `counts`). So a run is invalid because its counts fail a check:
#   3 vehicles waiting beside 113 inserted is a backlog share of 3 / 116 = 0.0259, above the threshold 0.02. A valid
#   run with 3 waiting has 197 inserted: 3 / 200 = 0.015. With 1 waiting beside 113 inserted the share is
#   1 / 114 = 0.0088.
# - The row: `vehicles_inserted`, `vehicles_waiting` and `rows_tripinfo` are the record's. `background_unfinished` is
#   0 in every row, so `counts.running` is the row's `delivery_unfinished`: the vehicles still driving at the end are
#   the lorries the row counts.
# - A baseline row is otherwise kpi_row's own: background delay 100.0, max_gate_queue_m 12.5, no delivery value.
# - A delivery run's row carries all three delivery KPIs, with waiting <= median duration <= p90 duration < 900 s,
#   and `delivery_trips` equal to the deliveries due (kpi_row's default), unless the case says that the run has
#   fewer rows. A run with no `delivery.` row has a NULL `delivery_trips` and no delivery value; its lorries due are
#   then all waiting to enter, so its `vehicles_waiting` is their number.
# - Where a valid run has fewer `delivery.` rows than deliveries due, its `vehicles_waiting` equals the gap: the
#   lorries are the only vehicles waiting. Above the gap the extra delay would be a lower bound too.
# The extra delay is not a column: it is a delivery run's background delay minus that of its baseline, the run with
# the same condition and seed and no delivery (100.0 wherever the baseline is valid).
# No case reads AWS: `delivery_unfinished` first runs in Athena in the first study after the deploy.

# A worst case that names no value and no condition.
_NULL = {"value": None, "condition": None}
# A valid delivery run with no `delivery.` row in tripinfo: its 3 lorries due are waiting to enter, beside 197
# vehicles inserted (backlog share 3 / 200 = 0.015).
_NO_DELIVERY_ROW = {"delivery_trips": None, "waiting": 3, "inserted": 197}
# A run that the quality gate fails: 3 vehicles waiting beside 113 inserted (backlog share 3 / 116 = 0.0259).
_INVALID = {"valid": False, "waiting": 3}


def _conditions_spec(*conditions, **changes):
    """conftest's study under the named conditions, each with a world of its own."""
    worlds = {c: f"golden-w1-{c.lower()}" for c in conditions}
    return spec(conditions=list(conditions), scenario={**spec().scenario.model_dump(), "worlds": worlds}, **changes)


def _run_row(run, *, valid=True, inserted=113, waiting=0, delivery_unfinished=0, **values):
    """A record of `run` and its KPI row, which agree on the run's counts (the section's comment). `values` are
    columns of the row, as kpi_row takes them."""
    rec = record(run, valid=valid, counts={"inserted": inserted, "waiting": waiting, "running": delivery_unfinished})
    row = kpi_row(rec, vehicles_inserted=inserted, vehicles_waiting=waiting, delivery_unfinished=delivery_unfinished,
                  **values)
    return rec, row


def _study(sp, say):
    """The planned runs of `sp`, with a record (not late) and a KPI row for each run that `say` describes.
    `say(run)` gives the keyword arguments of `_run_row` for the run, or None for a run that failed: it has no
    record and no row."""
    planned = study.expand(sp)
    records, rows = {}, []
    for run in planned:
        said = say(run)
        if said is None:
            continue
        rec, row = _run_row(run, **said)
        records[run.variant_id] = (rec, EARLY)
        rows.append(row)
    return sp, planned, records, rows


def _delivery(duration, p90, delivery_waiting, /, **more):
    """What a case says about a delivery run with delivery values: its (median duration, p90 duration, waiting),
    with whatever else the case says, as keyword arguments of `_run_row`."""
    return {"delivery_median_duration_s": duration, "delivery_p90_duration_s": p90,
            "delivery_waiting_s": delivery_waiting, **more}


def _headway(run):
    """The headway of a delivery run, in minutes (4 or 6 in conftest's study); None for a baseline run."""
    return None if run.baseline else run.deliveries[0].headway_min


def _backlog(rec):
    """The record's counts beside its backlog check: (waiting, inserted, the share, the check's status)."""
    check = next(c for c in rec.quality_gate.checks if c.name == "backlog_share")
    return rec.counts.waiting, rec.counts.inserted, check.value, check.status


def _marks(summary):
    """Every statistic of the summary that is marked `lower_bound`, as (headway_min, condition, KPI), in the order
    of the summary. The headway is None for the baseline plan."""
    return [(None if p.baseline else p.parameters["deliveries"][0]["headway_min"], condition, name)
            for p in summary.plans for condition, res in p.by_condition.items() for name, stat in res.kpi.items()
            if stat.lower_bound]


# ---- 1(b): the mark

# (median duration, p90 duration, waiting) of a delivery run, for seeds 1, 2 and 3.
T15_H4_DRY = [(431, 492, 41), (389, 517, 85), (402, 448, 66)]
T15_H4_STORM = [(474, 566, 52), (468, 603, 38), (513, 571, 91)]
T15_H6_DRY = [(455, 601, 97), (478, 533, 120), (419, 560, 61)]
T15_H6_STORM = [(497, 552, 131), (506, 529, 104), (489, 547, 126)]

# The ways in which seed 2 of headway 4 under dry has a delivery that is due and not finished in tripinfo (3 are
# due). For each: what the case says about that run; the run's (waiting, inserted, backlog share, check); and the
# (median, min, max) of headway 4's three delivery statistics under dry.
_NOT_FINISHED = {
    # 2 of the 3 lorries have a row; the third is still waiting to enter (the gap is 1, and 1 vehicle is waiting:
    # 1 / 114 = 0.008772). The run has its values, so the statistics run over all three seeds: median duration 431,
    # 389, 402, in order 389, 402, 431; p90 duration 492, 517, 448, in order 448, 492, 517; waiting 41, 85, 66, in
    # order 41, 66, 85.
    "fewer-rows-than-due": (
        _delivery(389, 517, 85, delivery_trips=2, waiting=1), (1, 113, 0.008772, "passed"),
        [(402, 389, 431), (492, 448, 517), (66, 41, 85)]),
    # All 3 lorries have a row, and one of them is still driving at the run's end. The same statistics.
    "a-row-not-finished": (
        _delivery(389, 517, 85, delivery_unfinished=1), (0, 113, 0.0, "passed"),
        [(402, 389, 431), (492, 448, 517), (66, 41, 85)]),
    # No lorry has a row: the run has no delivery value and is left out of the statistics, which run over seeds 1
    # and 3: median duration (431 + 402) / 2 = 416.5; p90 duration (492 + 448) / 2 = 470.0; waiting
    # (41 + 66) / 2 = 53.5.
    "left-out-with-no-row": (
        _NO_DELIVERY_ROW, (3, 197, 0.015, "passed"),
        [(416.5, 402, 431), (470.0, 448, 492), (53.5, 41, 66)]),
}


def _not_finished_study(seed_2_of_h4_dry):
    """Two delivery plans under dry and storm, every run valid. Every due delivery of every run is finished, except
    in seed 2 of headway 4 under dry, which is as `seed_2_of_h4_dry` says."""
    values = {(4, "dry"): T15_H4_DRY, (4, "storm"): T15_H4_STORM, (6, "dry"): T15_H6_DRY, (6, "storm"): T15_H6_STORM}

    def say(run):
        if run.baseline:
            return {}
        if (_headway(run), run.scenario.condition, run.seed) == (4, "dry", 2):
            return seed_2_of_h4_dry
        return _delivery(*values[(_headway(run), run.scenario.condition)][run.seed - 1])

    return _study(_conditions_spec("dry", "storm"), say)


@pytest.mark.parametrize("case", list(_NOT_FINISHED))
def test_a_valid_run_with_a_delivery_due_and_not_finished_in_tripinfo_marks_the_three_delivery_statistics(case):
    """Design §5.2, answer 1(b): the statistic is marked `lower_bound: true` "when a run in it, or a valid run left
    out of it, has a delivery that is due and not finished in `tripinfo`". Task 15: "a valid run in the statistic
    with fewer `delivery.` rows than deliveries due marks the three delivery statistics; so does one with
    `delivery_unfinished` above 0; so does a valid run left out of the statistic (no delivery value, fewer
    `delivery.` rows than deliveries due), on the statistic the other runs give." The mark is the plan's under that
    condition: the same plan under storm and the other plan are not marked."""
    said, backlog, expected = _NOT_FINISHED[case]
    s, planned, records, rows = _not_finished_study(said)
    the_run = next(r for r in planned if (_headway(r), r.scenario.condition, r.seed) == (4, "dry", 2))
    # The run is valid, by its record's own gate and in its row.
    rec = records[the_run.variant_id][0]
    assert rec.quality_gate.valid is True and _backlog(rec) == backlog
    assert kpi.deliveries_due(the_run, rec) == 3
    assert sorted(r["valid"] for r in rows) == ["true"] * 18  # 3 plans, 2 conditions, 3 seeds
    out = summarize(s, planned, records, rows)
    h4, h6 = plan_of(out, False, headway_min=4.0), plan_of(out, False, headway_min=6.0)
    assert h4.by_condition["dry"].seeds == 3
    for name, stat in zip(kpi.DELIVERY_KPIS, expected, strict=True):
        assert _median_min_max(h4.by_condition["dry"], name) == stat
        assert h4.by_condition["dry"].kpi[name].lower_bound is True, name
    # No other plan and no other condition has such a run: no other delivery statistic is marked, and the three
    # above are the summary's only marks.
    for result in (h4.by_condition["storm"], h6.by_condition["dry"], h6.by_condition["storm"]):
        assert [result.kpi[name].lower_bound for name in kpi.DELIVERY_KPIS] == [False, False, False]
    assert _marks(out) == [(4.0, "dry", name) for name in kpi.DELIVERY_KPIS]
    # headway 4 under storm, median duration 474, 468, 513: in order 468, 474, 513
    assert _median_min_max(h4.by_condition["storm"], "delivery_median_duration_s") == (474, 468, 513)


@pytest.mark.parametrize("case", list(_NOT_FINISHED))
def test_pin_the_max_gate_queue_and_the_extra_delay_are_not_marked_where_the_delivery_statistics_are(case):
    """Pin: it passes on the code before task 15. Task 15, "Kept: a `max_gate_queue_m` statistic is never marked";
    design §5.2: "The rule changes neither `max_gate_queue_m`, whose statistic is never marked, nor the extra
    delay's own rule". The rows are those of the test above, in which the three delivery statistics of headway 4
    under dry are marked. The run's own lorries that wait to enter are not background vehicles, and a lorry still
    driving is not in `background_unfinished`, so the extra delay is no lower bound either."""
    s, planned, records, rows = _not_finished_study(_NOT_FINISHED[case][0])
    out = summarize(s, planned, records, rows)
    h4_dry = plan_of(out, False, headway_min=4.0).by_condition["dry"]
    assert h4_dry.seeds == 3
    # gate queue: 12.5 in every row (kpi_row's own)
    assert _median_min_max(h4_dry, "max_gate_queue_m") == (12.5, 12.5, 12.5)
    assert h4_dry.kpi["max_gate_queue_m"].lower_bound is False
    # extra delay: 100.0 - 100.0 = 0.0 in every seed
    assert _median_min_max(h4_dry, "extra_delay_s") == (0.0, 0.0, 0.0)
    assert h4_dry.kpi["extra_delay_s"].lower_bound is False
    # no statistic of `max_gate_queue_m` or of `extra_delay_s` is marked anywhere in the summary
    assert [m for m in _marks(out) if m[2] in ("max_gate_queue_m", "extra_delay_s")] == []


def test_pin_no_delivery_statistic_is_marked_when_every_due_delivery_is_finished_also_with_a_planned_one_not_due():
    """Pin: it passes on the code before task 15, which marks no delivery statistic. Task 15: "With every due
    delivery of every valid run finished, no delivery statistic is marked." Design §5.2: the mark "does not show a
    planned departure that is not due (above): such a delivery is neither waiting nor in `tripinfo`, and the rule
    does not count it." Here the plan with headway 8 plans 3 deliveries, of which 2 are due."""
    sp = spec(deliveries=[{"fleet": "mixer", "count": 3, "origin": "plant", "gate": "golden",
                           "first_departure": "22:00", "headway_min": [4, 8]}])
    values = {4: T15_H4_DRY, 8: T15_H6_DRY}
    s, planned, records, rows = _study(
        sp, lambda run: {} if run.baseline else _delivery(*values[_headway(run)][run.seed - 1]))
    # Headway 8: departures at 79,200, 79,680 and 80,160 s. The run ends at 80,100 s, so its last step is 80,099 s:
    # the third departure is planned and not due. Each run of the plan has 2 delivery rows, none of them unfinished,
    # and no vehicle waiting.
    for run in [r for r in planned if _headway(r) == 8]:
        rec = records[run.variant_id][0]
        row = next(r for r in rows if r["variant_id"] == run.variant_id)
        assert sum(d.count for d in run.deliveries) == 3 and kpi.deliveries_due(run, rec) == 2
        assert (row["delivery_trips"], row["delivery_unfinished"], row["vehicles_waiting"]) == ("2", "0", "0")
    # Headway 4: departures at 79,200, 79,440 and 79,680 s, all three due, each with a finished row.
    for run in [r for r in planned if _headway(r) == 4]:
        row = next(r for r in rows if r["variant_id"] == run.variant_id)
        assert kpi.deliveries_due(run, records[run.variant_id][0]) == 3
        assert (row["delivery_trips"], row["delivery_unfinished"], row["vehicles_waiting"]) == ("3", "0", "0")
    out = summarize(s, planned, records, rows)
    h4 = plan_of(out, False, headway_min=4.0).by_condition["dry"]
    h8 = plan_of(out, False, headway_min=8.0).by_condition["dry"]
    # The statistics have values. Median duration, headway 4: 431, 389, 402, in order 389, 402, 431; headway 8: 455,
    # 478, 419, in order 419, 455, 478.
    assert _median_min_max(h4, "delivery_median_duration_s") == (402, 389, 431)
    assert _median_min_max(h8, "delivery_median_duration_s") == (455, 419, 478)
    assert _marks(out) == []


def test_pin_an_invalid_run_with_deliveries_due_and_not_finished_marks_no_delivery_statistic():
    """Pin: it passes on the code before task 15. Task 15: "An invalid run with unfinished deliveries marks
    nothing." Design §5.2: "Invalid, failed and late runs are in neither group and mark nothing." The plan's two
    valid runs give each delivery statistic its value."""
    def say(run):
        if run.baseline:
            return {}
        if (_headway(run), run.seed) == (4, 2):
            # Of its 3 lorries due, 1 has a row and is still driving at the end, and 2 wait to enter beside 1
            # background vehicle: 3 vehicles waiting. One delivery row: its median and p90 duration are one value.
            return _delivery(880, 880, 790, delivery_trips=1, delivery_unfinished=1, **_INVALID)
        return _delivery(*{4: T15_H4_DRY, 6: T15_H6_DRY}[_headway(run)][run.seed - 1])

    s, planned, records, rows = _study(spec(), say)
    bad = next(r for r in planned if (_headway(r), r.seed) == (4, 2))
    # The run is invalid by its record's own gate (3 / 116 = 0.025862, above 0.02) and in its row, and both of the
    # ways of 1(b) hold for it: fewer delivery rows than deliveries due, and a delivery row not finished.
    bad_rec = records[bad.variant_id][0]
    bad_row = next(r for r in rows if r["variant_id"] == bad.variant_id)
    assert bad_rec.quality_gate.valid is False and _backlog(bad_rec) == (3, 113, 0.025862, "failed")
    assert kpi.deliveries_due(bad, bad_rec) == 3
    assert (bad_row["valid"], bad_row["delivery_trips"], bad_row["delivery_unfinished"]) == ("false", "1", "1")
    assert sorted(r["valid"] for r in rows) == ["false"] + ["true"] * 8
    out = summarize(s, planned, records, rows)
    h4 = plan_of(out, False, headway_min=4.0).by_condition["dry"]
    assert h4.seeds == 2 and h4.counts.invalid == 1
    assert [h4.kpi[name].lower_bound for name in kpi.DELIVERY_KPIS] == [False, False, False]
    assert _marks(out) == []
    # The statistics run over seeds 1 and 3. Median duration: (431 + 402) / 2 = 416.5
    assert _median_min_max(h4, "delivery_median_duration_s") == (416.5, 402, 431)
    # p90 duration: (492 + 448) / 2 = 470.0
    assert _median_min_max(h4, "delivery_p90_duration_s") == (470.0, 448, 492)
    # waiting: (41 + 66) / 2 = 53.5
    assert _median_min_max(h4, "delivery_waiting_s") == (53.5, 41, 66)


def _all_finished_study():
    """conftest's study, every run valid and every due delivery finished, with delivery values."""
    values = {4: T15_H4_DRY, 6: T15_H6_DRY}
    return _study(spec(), lambda run: {} if run.baseline else _delivery(*values[_headway(run)][run.seed - 1]))


def test_a_kpi_row_without_the_delivery_unfinished_column_fails_naming_the_run_and_the_column():
    """Design §5.2 (OQ-32): "A KPI row that has no `delivery_unfinished` column at all fails `summarize`, naming the
    run and the column": its rows come from a kpi.sql older than the summary Lambda, and read as 0 the count would
    hide a lorry still driving. The check is for the key: the handler builds each row from the query's own column
    list, so a row of an older query has no such key."""
    s, planned, records, rows = _all_finished_study()
    assert all("delivery_unfinished" in row for row in rows)
    summarize(s, planned, records, rows)  # with the column in every row, the summary is written

    def without(row):
        return {k: v for k, v in row.items() if k != "delivery_unfinished"}

    # One row without the key: the failure names that run, and the column.
    one = next(r for r in planned if (_headway(r), r.seed) == (6, 2))
    with pytest.raises(kpi.SummaryCheckFailed) as info:
        summarize(s, planned, records, [without(row) if row["variant_id"] == one.variant_id else row for row in rows])
    assert f"run {one.variant_id}:" in str(info.value) and "delivery_unfinished" in str(info.value)
    # Every row without the key, as an older query returns them: it fails, naming the column and one run of the
    # study.
    with pytest.raises(kpi.SummaryCheckFailed) as info:
        summarize(s, planned, records, [without(row) for row in rows])
    assert "delivery_unfinished" in str(info.value)
    assert sum(f"run {r.variant_id}:" in str(info.value) for r in planned) == 1
    # Only the baseline runs' rows without the key: a baseline run's row is checked like any other.
    baselines = {r.variant_id for r in planned if r.baseline}
    with pytest.raises(kpi.SummaryCheckFailed) as info:
        summarize(s, planned, records, [without(row) if row["variant_id"] in baselines else row for row in rows])
    assert "delivery_unfinished" in str(info.value)
    assert sum(f"run {vid}:" in str(info.value) for vid in baselines) == 1


def test_pin_a_null_delivery_unfinished_reads_as_zero_and_does_not_fail():
    """Pin: it passes on the code before task 15, which does not read the column. Task 15: "`_per_run` reads
    `delivery_unfinished`, a NULL read as 0." The query coalesces the count, so it returns no NULL here; a row that
    has the key with a NULL cell is read as 0 all the same, and is not taken for a row without the column."""
    s, planned, records, rows = _all_finished_study()
    for row in rows:
        row["delivery_unfinished"] = None  # the key is there, the cell is NULL
    assert all("delivery_unfinished" in row and row["delivery_unfinished"] is None for row in rows)
    out = summarize(s, planned, records, rows)
    h4 = plan_of(out, False, headway_min=4.0).by_condition["dry"]
    # Every due delivery has a row, and no row counts a lorry still driving: the statistics have their values and
    # no mark. Median duration 431, 389, 402: in order 389, 402, 431.
    assert _median_min_max(h4, "delivery_median_duration_s") == (402, 389, 431)
    assert _marks(out) == []


def test_pin_a_null_delivery_statistic_keeps_lower_bound_false_also_when_its_runs_have_deliveries_due_and_no_row():
    """Pin: it passes on the code before task 15. OQ-30, until answered: "A null delivery statistic has
    `lower_bound: false`, whatever its runs' deliveries". Task 15: "a null delivery statistic keeps
    `lower_bound: false`, also when its valid runs have deliveries due and none in `tripinfo`." Here no valid run
    of headway 4 has a delivery row, so no run has a value."""
    def say(run):
        if run.baseline:
            return {}
        if _headway(run) == 4:
            return _NO_DELIVERY_ROW
        return _delivery(*T15_H6_DRY[run.seed - 1])

    s, planned, records, rows = _study(spec(), say)
    for run in [r for r in planned if _headway(r) == 4]:
        rec = records[run.variant_id][0]
        row = next(r for r in rows if r["variant_id"] == run.variant_id)
        # valid, with 3 deliveries due and none in tripinfo: 3 / 200 = 0.015
        assert rec.quality_gate.valid is True and _backlog(rec) == (3, 197, 0.015, "passed")
        assert kpi.deliveries_due(run, rec) == 3 and (row["valid"], row["delivery_trips"]) == ("true", None)
    out = summarize(s, planned, records, rows)
    h4 = plan_of(out, False, headway_min=4.0)
    assert h4.by_condition["dry"].seeds == 3
    for name in kpi.DELIVERY_KPIS:
        assert _median_min_max(h4.by_condition["dry"], name) == (None, None, None)
        assert h4.by_condition["dry"].kpi[name].null_reason == "not computed until M5b"
        assert h4.by_condition["dry"].kpi[name].lower_bound is False
        assert h4.worst_case[name].model_dump() == _NULL
    # The baseline plan has no delivery at all: its null delivery statistics are not marked either.
    base = next(p for p in out.plans if p.baseline).by_condition["dry"]
    assert [(base.kpi[name].median, base.kpi[name].lower_bound) for name in kpi.DELIVERY_KPIS] == [(None, False)] * 3
    assert _marks(out) == []


# ---- 1(b): the mark only marks

# For seeds 1, 2 and 3: a delivery run's (median duration, p90 duration, waiting, background delay as text).
_ONLY_MARKS = {
    (4, "dry"): [(404, 498, 44, "111.2"), (400, 492, 40, "113.6"), (402, 495, 41, "112.4")],
    (4, "storm"): [(414, 508, 54, "121.2"), (410, 502, 50, "123.6"), (412, 505, 51, "122.4")],
    (6, "dry"): [(417, 560, 75, "151.2"), (407, 548, 70, "153.6"), (410, 553, 72, "152.4")],
    (6, "storm"): [(427, 570, 85, "161.2"), (417, 558, 80, "163.6"), (420, 563, 82, "162.4")],
}


def _only_marks_summary(seed_2_of_h4_dry):
    """The summary of the study of `_ONLY_MARKS`, every run valid. `seed_2_of_h4_dry` holds what differs, in the
    row and the record of seed 2 of headway 4 under dry, from a run whose 3 due deliveries are all finished."""
    def say(run):
        if run.baseline:
            return {}
        duration, p90, waiting, delay = _ONLY_MARKS[(_headway(run), run.scenario.condition)][run.seed - 1]
        said = _delivery(duration, p90, waiting, background_delay_s=delay)
        if (_headway(run), run.scenario.condition, run.seed) == (4, "dry", 2):
            said.update(seed_2_of_h4_dry)
        return said

    return summarize(*_study(_conditions_spec("dry", "storm"), say))


@pytest.mark.parametrize("not_finished", [
    # 2 of the 3 lorries have a row; the third waits to enter. 1 vehicle waiting, equal to the gap.
    pytest.param({"delivery_trips": 2, "waiting": 1}, id="fewer-rows-than-due"),
    # all 3 lorries have a row; one is still driving at the end
    pytest.param({"delivery_unfinished": 1}, id="a-row-not-finished"),
])
def test_the_delivery_mark_only_marks_medians_spreads_worst_cases_cannot_tell_apart_and_render_picks_are_equal(
        not_finished):
    """Design §5.2: "It only marks. The statistic's median and spread, the plan's worst case, "cannot tell apart"
    and the render picks are computed as they are without it." Task 15: "with and without it, the delivery medians
    and spreads, the worst cases, `cannot_tell_apart` and the render picks are equal." Two summaries of the same
    values: in one, seed 2 of headway 4 under dry has a delivery due and not finished; in the other, every due
    delivery is finished."""
    marked = _only_marks_summary(not_finished)
    plain = _only_marks_summary({})
    # With: the three delivery statistics of headway 4 under dry are marked, and nothing else. Without: nothing is.
    assert _marks(marked) == [(4.0, "dry", name) for name in kpi.DELIVERY_KPIS]
    assert _marks(plain) == []
    # Apart from those three marks the two summaries are equal: every median, minimum and maximum, every worst
    # case, `cannot_tell_apart` and the render picks.
    with_marks_cleared = marked.model_dump()
    for plan in with_marks_cleared["plans"]:
        for result in plan["by_condition"].values():
            for stat in result["kpi"].values():
                stat["lower_bound"] = False
    assert with_marks_cleared == plain.model_dump()
    # What the marked summary holds, so that "equal" is not said of two empty things.
    h4, h6 = plan_of(marked, False, headway_min=4.0), plan_of(marked, False, headway_min=6.0)
    # headway 4 under dry, median duration 404, 400, 402: in order 400, 402, 404
    assert _median_min_max(h4.by_condition["dry"], "delivery_median_duration_s") == (402, 400, 404)
    # headway 4 under storm, median duration 414, 410, 412: median 412, above dry's 402
    assert h4.worst_case["delivery_median_duration_s"].model_dump() == {"value": 412, "condition": "storm"}
    # Median duration under dry. Headway 6: 417, 407, 410, so median 410 and spread 417 - 407 = 10; headway 4:
    # median 402 and spread 404 - 400 = 4. Gap 410 - 402 = 8, within the wider spread (10): listed.
    # Under storm. Headway 6: 427, 417, 420, so median 420 and spread 427 - 417 = 10; headway 4: median 412 and
    # spread 414 - 410 = 4. Gap 420 - 412 = 8, within the wider spread (10): listed.
    pairs = [c for c in marked.cannot_tell_apart if c.kpi == "delivery_median_duration_s"]
    assert [(c.condition, set(c.plans), len(c.plans)) for c in pairs] == [
        ("dry", {h4.plan_id, h6.plan_id}, 2), ("storm", {h4.plan_id, h6.plan_id}, 2)]
    # Extra delay, the higher median of each plan. Headway 4 under storm: 121.2, 123.6 and 122.4 less 100.0 give
    # 21.2, 23.6 and 22.4, median 22.4 (under dry: 12.4). Headway 6 under storm: 61.2, 63.6 and 62.4, median 62.4
    # (under dry: 52.4).
    assert h4.worst_case["extra_delay_s"].model_dump() == {"value": 22.4, "condition": "storm"}
    assert h6.worst_case["extra_delay_s"].model_dump() == {"value": 62.4, "condition": "storm"}
    # The plan with the marked delivery statistics is still the best pick: the picks read the extra delay only.
    assert marked.render.best == [h4.plan_id] and marked.render.worst == [h6.plan_id]


# ---- 2(b): the null worst case

# For seeds 1, 2 and 3: a delivery run's (median duration, p90 duration, waiting, max_gate_queue_m as text,
# background delay as text). The medians, in the order of the summary's KPIs:
# - headway 4 under dry: extra delay 127.9 - 100.0 = 27.9 (of 16.3, 92.7, 27.9), gate queue 18.4, then 402, 492, 66;
# - headway 4 under storm: extra delay 147.2 - 100.0 = 47.2 (of 40.5, 51.3, 47.2), gate queue 24.6, then 474, 571,
#   52;
# - headway 6 under dry: extra delay 149.9 - 100.0 = 49.9 (of 34.1, 71.6, 49.9), gate queue 22.9, then 455, 560, 97;
# - headway 6 under storm: extra delay 166.7 - 100.0 = 66.7 (of 58.2, 81.4, 66.7), gate queue 36.4, then 497, 547,
#   126.
_WORST = {
    (4, "dry"): [(431, 492, 41, "18.4", "116.3"), (389, 517, 85, "7.6", "192.7"), (402, 448, 66, "31.2", "127.9")],
    (4, "storm"): [(474, 566, 52, "24.6", "140.5"), (468, 603, 38, "29.9", "151.3"), (513, 571, 91, "21.5", "147.2")],
    (6, "dry"): [(455, 601, 97, "22.9", "134.1"), (478, 533, 120, "44.1", "171.6"), (419, 560, 61, "13.7", "149.9")],
    (6, "storm"): [(497, 552, 131, "27.3", "158.2"), (506, 529, 104, "51.8", "181.4"),
                   (489, 547, 126, "36.4", "166.7")],
}
# Headway 4's medians under dry and under storm, by KPI, from the lines above.
_H4_DRY_MEDIANS = {"extra_delay_s": 27.9, "max_gate_queue_m": 18.4, "delivery_median_duration_s": 402,
                   "delivery_p90_duration_s": 492, "delivery_waiting_s": 66}
_H4_STORM_MEDIANS = {"extra_delay_s": 47.2, "max_gate_queue_m": 24.6, "delivery_median_duration_s": 474,
                     "delivery_p90_duration_s": 571, "delivery_waiting_s": 52}


def _worst_said(run):
    """What `_WORST` says about a delivery run: all its due deliveries finished, with the run's values."""
    duration, p90, waiting, queue, delay = _WORST[(_headway(run), run.scenario.condition)][run.seed - 1]
    return _delivery(duration, p90, waiting, max_gate_queue_m=queue, background_delay_s=delay)


def _medians(result):
    return {name: result.kpi[name].median for name in kpi.KPIS}


@pytest.mark.parametrize("how, counted", [
    # every storm run of headway 4 is invalid: 3 vehicles waiting beside 113 inserted
    pytest.param("invalid", (0, 3, 0, 0), id="invalid"),
    # every one failed: no record and no row
    pytest.param("failed", (0, 0, 3, 0), id="failed"),
    # every one is late: its record was written after the KPI query was submitted
    pytest.param("late", (0, 0, 0, 3), id="late"),
])
def test_a_plan_with_a_condition_that_has_no_valid_run_has_a_null_worst_case_on_every_kpi(how, counted):
    """Design §5.2, answer 2(b): "The worst case is null when a condition of the plan has no value for that KPI."
    The case "any KPI: a condition with no valid run (`no valid run`). Its runs may be invalid, failed or late".
    Headway 4 has a value for every KPI under dry and no valid run under storm. `counted` is storm's (valid,
    invalid, failed, late)."""
    def say(run):
        if run.baseline:
            return {}
        if (_headway(run), run.scenario.condition) == (4, "storm"):
            return {"invalid": {**_worst_said(run), **_INVALID}, "failed": None, "late": _worst_said(run)}[how]
        return _worst_said(run)

    s, planned, records, rows = _study(_conditions_spec("dry", "storm"), say)
    if how == "late":
        for run in [r for r in planned if (_headway(r), r.scenario.condition) == (4, "storm")]:
            records[run.variant_id] = (records[run.variant_id][0], SUBMITTED)
    out = summarize(s, planned, records, rows)
    h4, h6 = plan_of(out, False, headway_min=4.0), plan_of(out, False, headway_min=6.0)
    storm = h4.by_condition["storm"]
    assert (storm.counts.valid, storm.counts.invalid, storm.counts.failed, storm.counts.late) == counted
    assert storm.seeds == 0
    # Under dry, headway 4 has a value for every KPI. Under storm it has none, and each statistic carries the
    # reason that the code gives with no valid run, on the delivery KPIs and the extra delay too.
    assert _medians(h4.by_condition["dry"]) == _H4_DRY_MEDIANS
    for name in kpi.KPIS:
        assert _median_min_max(storm, name) == (None, None, None)
        assert storm.kpi[name].null_reason == "no valid run"
        assert h4.worst_case[name].model_dump() == _NULL, name
    # Headway 6 has a value under both conditions: its worst case is the highest median, with its condition.
    # Extra delay 49.9 | 66.7, gate queue 22.9 | 36.4, median duration 455 | 497, p90 duration 560 | 547, waiting
    # 97 | 126 (dry | storm).
    assert {name: wc.model_dump() for name, wc in h6.worst_case.items()} == {
        "extra_delay_s": {"value": 66.7, "condition": "storm"},
        "max_gate_queue_m": {"value": 36.4, "condition": "storm"},
        "delivery_median_duration_s": {"value": 497, "condition": "storm"},
        "delivery_p90_duration_s": {"value": 560, "condition": "dry"},
        "delivery_waiting_s": {"value": 126, "condition": "storm"},
    }


def test_a_plan_with_a_condition_that_has_no_valid_baseline_has_a_null_worst_case_on_the_extra_delay_only():
    """Design §5.2, answer 2(b), the case "`extra_delay_s`: a condition where no valid run has a valid baseline
    (`no valid baseline`)". Task 15: "In the last two cases, the plan's worst case on a KPI that has a value under
    every condition is still the highest median." Every baseline run under storm is invalid."""
    def say(run):
        if run.baseline:
            return _INVALID if run.scenario.condition == "storm" else {}
        return _worst_said(run)

    s, planned, records, rows = _study(_conditions_spec("dry", "storm"), say)
    assert sorted(r["valid"] for r in rows) == ["false"] * 3 + ["true"] * 15
    out = summarize(s, planned, records, rows)
    h4 = plan_of(out, False, headway_min=4.0)
    storm = h4.by_condition["storm"]
    # Headway 4's storm runs are valid and have no baseline: only their extra delay has no value.
    assert (storm.seeds, storm.counts.valid, storm.counts.no_baseline) == (3, 3, 3)
    assert _median_min_max(storm, "extra_delay_s") == (None, None, None)
    assert storm.kpi["extra_delay_s"].null_reason == "no valid baseline"
    assert _medians(h4.by_condition["dry"]) == _H4_DRY_MEDIANS
    assert _medians(storm) == {**_H4_STORM_MEDIANS, "extra_delay_s": None}
    assert h4.worst_case["extra_delay_s"].model_dump() == _NULL
    # The other four KPIs have a value under both conditions: the highest median, with its condition. Gate queue
    # 18.4 | 24.6, median duration 402 | 474, p90 duration 492 | 571, waiting 66 | 52 (dry | storm).
    assert h4.worst_case["max_gate_queue_m"].model_dump() == {"value": 24.6, "condition": "storm"}
    assert h4.worst_case["delivery_median_duration_s"].model_dump() == {"value": 474, "condition": "storm"}
    assert h4.worst_case["delivery_p90_duration_s"].model_dump() == {"value": 571, "condition": "storm"}
    assert h4.worst_case["delivery_waiting_s"].model_dump() == {"value": 66, "condition": "dry"}
    # The baseline plan has no valid run under storm. Its extra delay keeps the reason `reference` there, as under
    # dry: the code gives that reason first. Its gate queue is null there with `no valid run`, so the plan's worst
    # case is null on the gate queue too, which has a value under dry (12.5).
    base = next(p for p in out.plans if p.baseline)
    assert base.by_condition["storm"].seeds == 0 and base.by_condition["dry"].seeds == 3
    assert base.by_condition["storm"].kpi["extra_delay_s"].null_reason == "reference"
    assert base.by_condition["dry"].kpi["extra_delay_s"].null_reason == "reference"
    assert base.by_condition["storm"].kpi["max_gate_queue_m"].null_reason == "no valid run"
    assert base.by_condition["dry"].kpi["max_gate_queue_m"].median == 12.5
    assert {name: wc.model_dump() for name, wc in base.worst_case.items()} == dict.fromkeys(kpi.KPIS, _NULL)


def test_a_plan_with_a_condition_that_has_no_delivery_value_has_a_null_worst_case_on_the_delivery_kpis_only():
    """Design §5.2, answer 2(b), the case "a delivery KPI: a condition where no valid run has a value (`not
    computed until M5b`)". Task 15: "In the last two cases, the plan's worst case on a KPI that has a value under
    every condition is still the highest median." No storm run of headway 4 has a delivery row."""
    def say(run):
        if run.baseline:
            return {}
        said = _worst_said(run)
        if (_headway(run), run.scenario.condition) == (4, "storm"):
            return {"max_gate_queue_m": said["max_gate_queue_m"], "background_delay_s": said["background_delay_s"],
                    **_NO_DELIVERY_ROW}
        return said

    s, planned, records, rows = _study(_conditions_spec("dry", "storm"), say)
    assert sorted(r["valid"] for r in rows) == ["true"] * 18
    out = summarize(s, planned, records, rows)
    h4 = plan_of(out, False, headway_min=4.0)
    storm = h4.by_condition["storm"]
    assert storm.seeds == 3
    assert _medians(h4.by_condition["dry"]) == _H4_DRY_MEDIANS
    for name in kpi.DELIVERY_KPIS:
        assert _median_min_max(storm, name) == (None, None, None)
        assert storm.kpi[name].null_reason == "not computed until M5b"
        assert storm.kpi[name].lower_bound is False  # OQ-30, until answered: a null statistic is not marked
        assert h4.worst_case[name].model_dump() == _NULL, name
    # The extra delay and the gate queue have a value under both conditions: the highest median, with its
    # condition. Extra delay 27.9 | 47.2, gate queue 18.4 | 24.6 (dry | storm).
    assert h4.worst_case["extra_delay_s"].model_dump() == {"value": 47.2, "condition": "storm"}
    assert h4.worst_case["max_gate_queue_m"].model_dump() == {"value": 24.6, "condition": "storm"}


def test_pin_a_baseline_plans_worst_case_is_null_on_the_extra_delay_and_the_delivery_kpis_and_not_on_the_gate_queue():
    """Pin: it passes on the code before task 15. Task 15: "A baseline plan's worst case is null on `extra_delay_s`
    and on the delivery KPIs, and the highest median on `max_gate_queue_m`." Design §5.2: every condition of a
    baseline plan is `reference` on the extra delay, and "A baseline plan has no delivery". Every run is valid."""
    # A baseline run's max_gate_queue_m, as text, for seeds 1, 2 and 3.
    queues = {"dry": ["14.2", "9.8", "11.6"], "storm": ["21.4", "26.9", "17.3"]}

    def say(run):
        if run.baseline:
            return {"max_gate_queue_m": queues[run.scenario.condition][run.seed - 1]}
        return _worst_said(run)

    out = summarize(*_study(_conditions_spec("dry", "storm"), say))
    base = next(p for p in out.plans if p.baseline)
    for condition in ("dry", "storm"):
        result = base.by_condition[condition]
        assert result.seeds == 3
        assert result.kpi["extra_delay_s"].null_reason == "reference"
        for name in kpi.DELIVERY_KPIS:
            assert result.kpi[name].null_reason == "not computed until M5b"
    # gate queue under dry 14.2, 9.8, 11.6: in order 9.8, 11.6, 14.2; under storm 21.4, 26.9, 17.3: in order 17.3,
    # 21.4, 26.9. The higher median is storm's.
    assert _median_min_max(base.by_condition["dry"], "max_gate_queue_m") == (11.6, 9.8, 14.2)
    assert _median_min_max(base.by_condition["storm"], "max_gate_queue_m") == (21.4, 17.3, 26.9)
    assert {name: wc.model_dump() for name, wc in base.worst_case.items()} == {
        "extra_delay_s": _NULL,
        "max_gate_queue_m": {"value": 21.4, "condition": "storm"},
        "delivery_median_duration_s": _NULL,
        "delivery_p90_duration_s": _NULL,
        "delivery_waiting_s": _NULL,
    }


# ---- 3(a): ties, pinned


@pytest.mark.parametrize("listed, first, second", [
    # the spec lists storm before dry: the worst case goes by the sorted order, not by the spec's
    pytest.param(["storm", "dry"], "dry", "storm", id="dry-before-storm"),
    # sorted by code point, not by an alphabet's rules: "S" (83) comes before "d" (100)
    pytest.param(["dry", "Storm"], "Storm", "dry", id="Storm-before-dry"),
])
def test_pin_equal_medians_under_two_conditions_name_the_first_condition_in_sorted_order(listed, first, second):
    """Pin: it passes on the code before task 15, and 3(a) changes no code. Design §5.2, answer 3(a): "When two or
    more conditions have the same highest median, the worst case names the first of them by condition name. The
    names are sorted as strings, character by character by code point (Python's `sorted`), not by an alphabet's
    rules: `Storm` comes before `dry`." Each run has the same values under both conditions."""
    def say(run):
        if run.baseline:
            return {}
        duration, p90, waiting, queue, delay = _WORST[(_headway(run), "dry")][run.seed - 1]
        return _delivery(duration, p90, waiting, max_gate_queue_m=queue, background_delay_s=delay)

    sp = _conditions_spec(*listed)
    assert sp.conditions == listed and sorted(listed) == [first, second]
    out = summarize(*_study(sp, say))
    h4 = plan_of(out, False, headway_min=4.0)
    # the same medians under both conditions, on every KPI
    assert _medians(h4.by_condition[first]) == _H4_DRY_MEDIANS
    assert _medians(h4.by_condition[second]) == _H4_DRY_MEDIANS
    assert {name: wc.model_dump() for name, wc in h4.worst_case.items()} == {
        name: {"value": median, "condition": first} for name, median in _H4_DRY_MEDIANS.items()}


def test_pin_medians_that_are_equal_only_after_rounding_name_the_first_condition_in_sorted_order():
    """Pin: it passes on the code before task 15, and 3(a) changes no code. Design §5.2: "The medians compared are
    the statistics' medians as `summary.json` holds them, already rounded to two decimals (below), so two medians
    that round to the same value tie". Before rounding, the higher median is the later condition's (storm)."""
    # Headway 4, for seeds 1, 2 and 3: (waiting, max_gate_queue_m), as text.
    texts = {
        # waiting, in order 65.2, 66.001, 67.3: median 66.001, printed 66.0. Gate queue, in order 17.2, 18.401, 19.5:
        # median 18.401, printed 18.4.
        "dry": [("67.3", "18.401"), ("66.001", "19.5"), ("65.2", "17.2")],
        # waiting, in order 64.9, 66.004, 68.1: median 66.004, printed 66.0. Gate queue, in order 16.8, 18.404, 20.1:
        # median 18.404, printed 18.4.
        "storm": [("66.004", "20.1"), ("64.9", "16.8"), ("68.1", "18.404")],
    }

    def say(run):
        if run.baseline:
            return {}
        if _headway(run) == 6:
            return _worst_said(run)
        waiting, queue = texts[run.scenario.condition][run.seed - 1]
        return _delivery(400, 500, waiting, max_gate_queue_m=queue)

    out = summarize(*_study(_conditions_spec("dry", "storm"), say))
    h4 = plan_of(out, False, headway_min=4.0)
    assert _median_min_max(h4.by_condition["dry"], "delivery_waiting_s") == (66.0, 65.2, 67.3)
    assert _median_min_max(h4.by_condition["storm"], "delivery_waiting_s") == (66.0, 64.9, 68.1)
    assert h4.worst_case["delivery_waiting_s"].model_dump() == {"value": 66.0, "condition": "dry"}
    assert _median_min_max(h4.by_condition["dry"], "max_gate_queue_m") == (18.4, 17.2, 19.5)
    assert _median_min_max(h4.by_condition["storm"], "max_gate_queue_m") == (18.4, 16.8, 20.1)
    assert h4.worst_case["max_gate_queue_m"].model_dump() == {"value": 18.4, "condition": "dry"}


# ---- OQ-31: the render picks, kept


@pytest.mark.parametrize("h4_delays, h4_medians", [
    # Headway 4's background delays, as text, for seeds 1, 2 and 3. Less the baseline's 100.0: under dry 18.3, 21.7
    # and 20.2, median 20.2; under storm 58.4, 63.1 and 60.6, median 60.6. The higher median is the later
    # condition's.
    pytest.param({"dry": ["118.3", "121.7", "120.2"], "storm": ["158.4", "163.1", "160.6"]},
                 {"dry": 20.2, "storm": 60.6}, id="the-higher-median-under-storm"),
    # The same, with the two conditions swapped: the higher median is the earlier condition's.
    pytest.param({"dry": ["158.4", "163.1", "160.6"], "storm": ["118.3", "121.7", "120.2"]},
                 {"dry": 60.6, "storm": 20.2}, id="the-higher-median-under-dry"),
])
def test_pin_a_plan_with_a_condition_without_an_extra_delay_is_picked_as_worst_by_its_highest_median_and_never_as_best(
        h4_delays, h4_medians):
    """Pin: it passes on the code before task 15, whose worst case skipped a condition with no value. OQ-31, until
    answered: "the plan is ranked by the highest extra-delay median among its conditions that have one; it is never
    picked as best, and it can be picked as worst". Task 15: "a delivery plan with one condition without an extra
    delay is in `render.worst`, ranked by its highest extra-delay median among the other conditions, in a study
    whose `render.worst` has room for it and where it is the worse plan; it is never in `render.best`." Three
    conditions; the study asks for 2 best and 2 worst plans, so each list has room for both delivery plans.
    Headway 4 has no valid run under flood. Its two medians, under dry and under storm, are 20.2 and 60.6, one
    below and one above headway 6's highest median, 50.3: only the higher of the two puts headway 4 first in
    `render.worst`, whichever of the two conditions has it."""
    # Headway 6's background delays, as text. Less 100.0: under dry 28.9, 32.5 and 30.4, median 30.4; under flood
    # 38.6, 42.2 and 40.8, median 40.8; under storm 48.1, 53.7 and 50.3, median 50.3.
    h6_delays = {"dry": ["128.9", "132.5", "130.4"], "flood": ["138.6", "142.2", "140.8"],
                 "storm": ["148.1", "153.7", "150.3"]}

    def say(run):
        if run.baseline:
            return {}
        condition, seed = run.scenario.condition, run.seed
        if _headway(run) == 6:
            return _delivery(400, 500, 50, background_delay_s=h6_delays[condition][seed - 1])
        if condition == "flood":
            return _delivery(400, 500, 50, **_INVALID)
        return _delivery(400, 500, 50, background_delay_s=h4_delays[condition][seed - 1])

    s, planned, records, rows = _study(_conditions_spec("dry", "flood", "storm", render={"best": 2, "worst": 2}), say)
    assert sorted(r["valid"] for r in rows) == ["false"] * 3 + ["true"] * 24  # 3 plans, 3 conditions, 3 seeds
    out = summarize(s, planned, records, rows)
    h4, h6 = plan_of(out, False, headway_min=4.0), plan_of(out, False, headway_min=6.0)
    assert sorted(h4.by_condition) == ["dry", "flood", "storm"]
    assert h4.by_condition["flood"].kpi["extra_delay_s"].null_reason == "no valid run"
    assert {c: h4.by_condition[c].kpi["extra_delay_s"].median for c in ("dry", "storm")} == h4_medians
    assert {c: r.kpi["extra_delay_s"].median for c, r in h6.by_condition.items()} == {
        "dry": 30.4, "flood": 40.8, "storm": 50.3}
    # Headway 4 is ranked by 60.6, above headway 6's 50.3: it is the first of the worst picks. With no extra delay
    # under flood it is never a best pick, though the list has room for two.
    assert out.render.worst == [h4.plan_id, h6.plan_id]
    assert out.render.best == [h6.plan_id]
