"""Audit and summary computation (M4 design §5.2, §7.3), as pure functions over what the handler read.

Nothing here calls AWS: the handler reads the variant list, the run records (with their LastModified),
the KPI rows and the query's submission time, and passes them in. Same inputs, same Summary (R7.5).
"""

import statistics
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from decimal import Decimal

from simkit import study
from simkit.models import RunInput, RunRecord
from simkit.scenario import schedule
from simkit.summary import (
    KPIS,
    CannotTellApart,
    ConditionResult,
    KpiStat,
    Plan,
    PlanCounts,
    RenderPicks,
    StudyCounts,
    Summary,
    WorstCase,
)

ROUND = 2  # as M2 rounds its tables
LATE_MARGIN_S = 5  # a timing setting, not traffic data (design §5.2)
WRITE_UNFINISHED = "--tripinfo-output.write-unfinished"  # M2's record keys options with "--" (assemble.py)
STEP_LENGTH = "--step-length"
DELIVERY_UNFINISHED = "delivery_unfinished"  # the KPI query's count of delivery rows not finished (design §7.2)
NOT_COMPUTED = {
    "queue_reaches_junction": "no approach length in the network bundle (OQ-7)",
    "delivery_share_in_window": "needs M5b's delivery schedule (OQ-5)",
    "near_miss_conflicts": "SSM thresholds and equipped vehicles are open (OQ-24)",
}
LABELS = ["uncalibrated", "worlds-shared-across-seeds"]
RENDER_BY = "worst-case extra_delay_s (OQ-9)"
DELIVERY_KPIS = ("delivery_median_duration_s", "delivery_p90_duration_s", "delivery_waiting_s")


class SummaryCheckFailed(Exception):
    """The KPI rows and the run records disagree, or a record breaks a rule the summary relies on (R6.7).
    Fix what the message names, then publish again (`sim study publish`)."""


class StudyRefused(Exception):
    """More than one image digest, or a run with an overridden run config (R6.2)."""


# ---------------------------------------------------------------- audit (R6.1, R6.2)


def refusal(records: dict[str, RunRecord]) -> tuple[list[str], str | None]:
    digests = sorted({r.build.image_digest for r in records.values()})
    overrides = sorted(vid for vid, r in records.items() if r.sumo.run_config_source == "override")
    causes = []
    if len(digests) > 1:
        causes.append(f"more than one image digest: {digests}")
    if overrides:
        causes.append(f"run config overridden in runs {overrides}")
    return digests, ("; ".join(causes) or None)


def audit(planned: list[RunInput], records: dict[str, RunRecord]) -> dict:
    planned_ids = {r.variant_id for r in planned}
    found = {vid: rec for vid, rec in records.items() if vid in planned_ids}
    valid = sum(1 for rec in found.values() if rec.quality_gate.valid)
    digests, cause = refusal(found)
    return {
        "completed": len(found),
        "valid": valid,
        "invalid": len(found) - valid,
        "failed": len(planned_ids) - len(found),
        "digests": digests,
        "refused": cause is not None,
        "cause": cause,
    }


# ---------------------------------------------------------------- the KPI rows (design §7.2)


def _number(row: dict, column: str) -> float | None:
    raw = row.get(column)
    if raw is None or raw == "":
        return None
    try:
        return float(raw)
    except ValueError as exc:
        raise SummaryCheckFailed(f"run {row.get('variant_id')}: {column} is not a number: {raw!r}") from exc


def _boolean(row: dict, column: str) -> bool | None:
    raw = row.get(column)
    if raw is None or raw == "":
        return None
    if raw.lower() in ("true", "false"):
        return raw.lower() == "true"
    raise SummaryCheckFailed(f"run {row.get('variant_id')}: {column} is not a boolean: {raw!r}")


def is_late(last_modified: datetime, submitted_at: datetime) -> bool:
    """Late unless written at least LATE_MARGIN_S before the query's submission, rounded down (design §5.2)."""
    cutoff = submitted_at.replace(microsecond=0) - timedelta(seconds=LATE_MARGIN_S)
    return last_modified > cutoff


def check_rows(kpi_rows: list[dict], records: dict[str, RunRecord]) -> dict[str, dict]:
    """R6.7: one KPI row per record that is not late, `valid` equal, every row count equal. Returns rows by id."""
    by_id: dict[str, dict] = {}
    for row in kpi_rows:
        vid = row.get("variant_id")
        if vid in by_id:
            raise SummaryCheckFailed(f"run {vid}: more than one KPI row")
        by_id[vid] = row
    no_record = sorted(set(by_id) - set(records))
    no_row = sorted(set(records) - set(by_id))
    if no_record:
        raise SummaryCheckFailed(f"run {no_record[0]}: a KPI row with no run record ({len(no_record)} such runs)")
    if no_row:
        raise SummaryCheckFailed(f"run {no_row[0]}: a run record with no KPI row ({len(no_row)} such runs)")
    for vid, rec in sorted(records.items()):
        row = by_id[vid]
        valid = _boolean(row, "valid")
        if valid is None or valid != rec.quality_gate.valid:
            raise SummaryCheckFailed(f"run {vid}: the KPI row's valid is {row.get('valid')!r}, the record's is "
                                     f"{rec.quality_gate.valid}")
        counted = {c[len("rows_"):] for c in row if c.startswith("rows_")}
        for table in sorted(set(rec.tables) - counted):
            raise SummaryCheckFailed(f"run {vid}, table {table}: the KPI query does not count this table")
        for table in sorted(counted):
            got = _number(row, f"rows_{table}")
            want = rec.tables[table].rows if table in rec.tables else 0
            if got is None:
                raise SummaryCheckFailed(f"run {vid}, table {table}: rows_{table} is NULL (the query is wrong)")
            if got != want:
                raise SummaryCheckFailed(f"run {vid}, table {table}: the query counts {got:g} rows, "
                                         f"the record says {want}")
    return by_id


# ---------------------------------------------------------------- per-run values (design §5.2)


def deliveries_due(run: RunInput, rec: RunRecord) -> int:
    """Deliveries that depart between the run's begin and its last step, in SUMO seconds (design §5.2). The schedule
    is M5b's, so the count equals the departures the run writes (M5b D8)."""
    step = float(rec.sumo.options.get(STEP_LENGTH, schedule.STEP_S))
    w = run.scenario.window
    return sum(len(schedule.due(schedule.departures(d.first_departure, d.headway_min, d.count, w.start, w.end, step),
                                rec.sumo.begin_s, rec.sumo.end_s, step))
               for d in run.deliveries)


@dataclass
class RunResult:
    run: RunInput
    status: str  # valid | invalid | failed | late
    plan: str = ""
    background_delay_s: float = 0.0
    background_unfinished: float = 0.0
    background_waiting: float = 0.0
    teleports: float = 0.0
    kpi: dict[str, float | None] = field(default_factory=dict)
    extra_delay_s: float | None = None
    lower_bound: bool = False
    no_baseline: bool = False
    # The run has a delivery that is due and not finished in tripinfo: a lorry still waiting to enter, or one still
    # driving at the run's end (design §5.2, delivery statistics; OQ-29, answer 1(b)). `lower_bound` above is the
    # extra delay's. A late or failed run has no KPI row and keeps the default.
    delivery_due_not_finished: bool = False


def _closures(run: RunInput) -> tuple:
    return tuple((c.id, c.enabled) for c in run.closures)


def _per_run(run: RunInput, rec: RunRecord, row: dict) -> RunResult:
    vid = run.variant_id
    if rec.sumo.options.get(WRITE_UNFINISHED) != "true":
        raise SummaryCheckFailed(f"run {vid}: its record does not show {WRITE_UNFINISHED} true, so vehicles still "
                                 "driving at the end would read as 0 (design §5.2)")
    # The key, not the value: the query coalesces this count, so a NULL cell reads as 0 below, while a row without
    # the column comes from a kpi.sql older than this code (OQ-32). The query is part of the state machine's
    # definition, and an execution can be on the definition of before the deploy: one running at the deploy, one
    # redriven after it, or one started within seconds of the state machine's update. Read as 0, the missing count
    # would hide a lorry still driving at the end, with no error.
    if DELIVERY_UNFINISHED not in row:
        raise SummaryCheckFailed(f"run {vid}: its KPI row has no {DELIVERY_UNFINISHED} column, so the row comes from "
                                 "a KPI query older than this summary, and a lorry still driving at the end would "
                                 "read as 0; publish again with `sim study publish` (design §5.2)")
    waiting = _number(row, "vehicles_waiting") or 0.0
    trips = _number(row, "delivery_trips") or 0.0
    due = deliveries_due(run, rec)
    background_waiting = waiting - (due - trips)
    if background_waiting < 0:
        raise SummaryCheckFailed(f"run {vid}: background waiting is {background_waiting:g}: the delivery schedule "
                                 "and tripinfo disagree (design §5.2)")
    result = RunResult(
        run=run,
        status="valid" if rec.quality_gate.valid else "invalid",
        background_delay_s=_number(row, "background_delay_s") or 0.0,
        background_unfinished=_number(row, "background_unfinished") or 0.0,
        background_waiting=background_waiting,
        teleports=_number(row, "teleports") or 0.0,
        delivery_due_not_finished=trips < due or (_number(row, DELIVERY_UNFINISHED) or 0.0) > 0,
    )
    result.kpi["max_gate_queue_m"] = _number(row, "max_gate_queue_m")
    for k in DELIVERY_KPIS:
        result.kpi[k] = _number(row, k)
    if result.status == "valid" and result.kpi["max_gate_queue_m"] is None:
        raise SummaryCheckFailed(f"run {vid}: a valid run with no gate queue rows (max_gate_queue_m is NULL)")
    return result


def _extra_delay(results: list[RunResult]) -> None:
    """Extra delay against the baseline with the same condition, closures and seed (OQ-8)."""
    baselines = {
        (r.run.scenario.condition, _closures(r.run), r.run.seed): r
        for r in results
        if r.run.baseline and r.status == "valid"
    }
    for r in results:
        if r.run.baseline or r.status != "valid":
            continue
        base = baselines.get((r.run.scenario.condition, _closures(r.run), r.run.seed))
        if base is None:
            r.no_baseline = True
            continue
        r.extra_delay_s = r.background_delay_s - base.background_delay_s
        r.lower_bound = (
            r.background_waiting > base.background_waiting
            or r.background_unfinished > base.background_unfinished
            or r.teleports > base.teleports
        )


# ---------------------------------------------------------------- statistics


def _round(x: float) -> float:
    v = round(x, ROUND)
    return 0.0 if v == 0 else v


def _stat(values: list[float], lower_bound: bool = False) -> KpiStat:
    return KpiStat(median=_round(statistics.median(values)), min=_round(min(values)), max=_round(max(values)),
                   lower_bound=lower_bound)


def _condition_result(baseline_plan: bool, runs: list[RunResult]) -> ConditionResult:
    """One plan under one condition: its counts and each KPI's statistic over the valid runs (design §5.2, §7.3).

    A delivery statistic that has a value is marked `lower_bound` when any valid run of the plan under the
    condition, in the statistic or left out of it, has a delivery that is due and not finished in tripinfo
    (OQ-29, answer 1(b)). A null delivery statistic keeps `lower_bound` false (OQ-30, until answered), and the
    statistic of `max_gate_queue_m` is never marked. The extra delay has its own rule (`_extra_delay`)."""
    valid = [r for r in runs if r.status == "valid"]
    counts = PlanCounts(
        planned=len(runs),
        valid=len(valid),
        invalid=sum(1 for r in runs if r.status == "invalid"),
        failed=sum(1 for r in runs if r.status == "failed"),
        late=sum(1 for r in runs if r.status == "late"),
        no_baseline=sum(1 for r in valid if r.no_baseline),
    )
    kpi: dict[str, KpiStat] = {}
    for name in KPIS:
        if name == "extra_delay_s" and baseline_plan:
            kpi[name] = KpiStat.null("reference")
        elif not valid:
            kpi[name] = KpiStat.null("no valid run")
        elif name == "extra_delay_s":
            with_baseline = [r for r in valid if r.extra_delay_s is not None]
            kpi[name] = (_stat([r.extra_delay_s for r in with_baseline], any(r.lower_bound for r in with_baseline))
                         if with_baseline else KpiStat.null("no valid baseline"))
        else:
            values = [r.kpi[name] for r in valid if r.kpi[name] is not None]
            marked = name in DELIVERY_KPIS and any(r.delivery_due_not_finished for r in valid)
            kpi[name] = _stat(values, marked) if values else KpiStat.null("not computed until M5b")
    return ConditionResult(seeds=len(valid), counts=counts, kpi=kpi)


def _worst_case(by_condition: dict[str, ConditionResult]) -> dict[str, WorstCase]:
    """A plan's worst case on each KPI: the highest median among the plan's conditions, and the condition that has
    it (design §5.2).

    It is null, `value` and `condition`, when any condition of the plan has a null statistic for the KPI (OQ-29,
    answer 2(b)). On equal medians it names the first condition in sorted order (answer 3(a)): the conditions are
    walked in that order, and a later one replaces an earlier one only with a higher median. The medians are the
    statistics' own, already rounded."""
    out: dict[str, WorstCase] = {}
    for name in KPIS:
        best: tuple[float, str] | None = None
        for condition, res in sorted(by_condition.items()):
            m = res.kpi[name].median
            if m is None:
                best = None
                break
            if best is None or m > best[0]:
                best = (m, condition)
        out[name] = WorstCase(value=best[0], condition=best[1]) if best else WorstCase(value=None, condition=None)
    return out


def _printed(x: float) -> Decimal:
    """A statistic as summary.json prints it: json.dumps writes a finite float by its repr."""
    return Decimal(repr(x))


def _cannot_tell_apart(plans: list[Plan]) -> list[CannotTellApart]:
    """Two plans cannot be told apart on a KPI when the gap between medians is not larger than the wider
    spread (min to max) of the two (OQ-6).

    The gap and the spreads are taken in decimal from the statistics as summary.json prints them, so a gap that
    equals the wider spread as printed lists the pair. In floats it does at one size of value and not at
    another: 0.3 - 0.1 comes out below 0.4 - 0.2."""
    out = []
    conditions = sorted({c for p in plans for c in p.by_condition})
    for name in KPIS:
        for condition in conditions:
            stats = []  # one entry per plan with a value: its id, its median and its spread, as printed
            for p in plans:
                if condition not in p.by_condition or p.by_condition[condition].kpi[name].median is None:
                    continue
                s = p.by_condition[condition].kpi[name]
                stats.append((p.plan_id, _printed(s.median), _printed(s.max) - _printed(s.min)))
            for i, (a, median_a, spread_a) in enumerate(stats):
                for b, median_b, spread_b in stats[i + 1:]:
                    if abs(median_a - median_b) <= max(spread_a, spread_b):
                        out.append(CannotTellApart(kpi=name, condition=condition, plans=[a, b]))
    return out


def _render(plans: list[Plan], best_n: int, worst_n: int) -> RenderPicks:
    """Best and worst delivery plans by worst-case extra delay across conditions (OQ-9).

    A plan's score is the highest extra-delay median among its conditions that have one. Where every condition
    has one, that is the `value` of the plan's worst case. Where one has none, the worst case is null (OQ-29,
    answer 2(b)), so the score is computed here and the picks stay as they were before that answer (OQ-31, until
    answered). The score is only a lower bound when any condition's statistic is one (that condition's true value
    may be higher), and it is unknown when any condition has no extra delay at all. Such a plan is never picked
    as best (design §5.2); it can still be picked as worst, since it is at least that bad. A baseline plan is
    never picked, nor is a plan with no extra-delay median under any condition. Ties go by plan id.

    The picks read the extra-delay statistics only: a delivery statistic's `lower_bound` does not change them."""
    scored = []
    for p in plans:
        if p.baseline:
            continue
        stats = [res.kpi["extra_delay_s"] for res in p.by_condition.values()]
        medians = [s.median for s in stats if s.median is not None]
        if not medians:
            continue
        uncertain = any(s.lower_bound or s.median is None for s in stats)
        scored.append((max(medians), p.plan_id, uncertain))
    best = [pid for v, pid, uncertain in sorted(scored) if not uncertain][:best_n]
    worst = [pid for v, pid, lb in sorted(scored, key=lambda s: (-s[0], s[1]))][:worst_n]
    return RenderPicks(best=best, worst=worst, by=RENDER_BY)


# ---------------------------------------------------------------- the summary


def summarize(
    study_id: str,
    planned: list[RunInput],
    records: dict[str, tuple[RunRecord, datetime]],
    kpi_rows: list[dict],
    submitted_at: datetime,
    render_best: int,
    render_worst: int,
) -> Summary:
    planned_ids = {r.variant_id for r in planned}
    found = {vid: v for vid, v in records.items() if vid in planned_ids}
    digests, cause = refusal({vid: rec for vid, (rec, _) in found.items()})
    if cause:
        raise StudyRefused(cause)
    late_ids = {vid for vid, (_, lm) in found.items() if is_late(lm, submitted_at)}
    current = {vid: rec for vid, (rec, _) in found.items() if vid not in late_ids}
    rows = check_rows([r for r in kpi_rows if r.get("variant_id") not in late_ids], current)

    results: list[RunResult] = []
    for run in planned:
        vid = run.variant_id
        if vid in late_ids:
            res = RunResult(run=run, status="late")
        elif vid in current:
            res = _per_run(run, current[vid], rows[vid])
        else:
            res = RunResult(run=run, status="failed")
        res.plan = study.plan_id(run)
        results.append(res)
    _extra_delay(results)

    by_plan: dict[str, list[RunResult]] = {}
    for r in results:
        by_plan.setdefault(r.plan, []).append(r)
    plans: list[Plan] = []
    for pid in sorted(by_plan):
        runs = by_plan[pid]
        first = runs[0].run
        by_condition: dict[str, ConditionResult] = {}
        for condition in sorted({r.run.scenario.condition for r in runs}):
            by_condition[condition] = _condition_result(
                first.baseline, [r for r in runs if r.run.scenario.condition == condition])
        plans.append(Plan(plan_id=pid, baseline=first.baseline, parameters=study.plan_params(first),
                          by_condition=by_condition, worst_case=_worst_case(by_condition)))

    valid = sum(1 for r in results if r.status == "valid")
    invalid = sum(1 for r in results if r.status == "invalid")
    late = sum(1 for r in results if r.status == "late")
    completed = valid + invalid + late
    return Summary(
        study_id=study_id,
        image_digest=digests[0] if digests else None,
        counts=StudyCounts(planned=len(results), completed=completed, valid=valid, invalid=invalid,
                           failed=len(results) - completed, late=late),
        kpis=list(KPIS),
        plans=plans,
        cannot_tell_apart=_cannot_tell_apart(plans),
        not_computed=dict(NOT_COMPUTED),
        render=_render(plans, render_best, render_worst),
        labels=list(LABELS),
    )

