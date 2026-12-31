# aiops-107: evidence (stage 60)

`ops/aiops/evidence.sh` ran every command below and wrote its entry. Do not edit an entry: `jobs.sh commit` compares each one with its record.

- **Exit code:** the command's own. A pipeline's is that of the last part that failed.
- **Code:** a fingerprint of every file outside `docs/` and `kiro-runs/`, with uncommitted changes. Two entries with the same one ran on the same code.
- **Image:** the ID that a `simkit` tag in the command had after the run, since the fingerprint does not cover images. `built` means that the command built it.
- **Output:** whole up to 20 lines, else the last 20 (60 after a failure). Colour codes and blanks at line ends are left out, and a line over 400 characters is cut. The SHA-256 is of the full log, kept on the host that ran it.

Ticket #107, A (criterion 3, tests first): the three pins for `max_gate_queue_m` and `extra_delay_s` are in `lambdas/summary/tests/test_kpi.py`, and `kpi.py` and `kpi.sql` are still the head's (`19e28f5ad437`). E1: the test file is the only changed file. E2: the summary package's tests pass, the head's 84 and the 3 pins.

<!-- evidence E1 -->
**E1: exit 0** · 2026-12-31 10:26:31 UTC · 0 s · commit `19e28f5ad437` · code `76d230151362` · 1 line · SHA-256 `10bbe259b09c86c0f90d8317539b493c0003d8439d70e2c647823e901ded5a21`

```
$ git status --porcelain
 M lambdas/summary/tests/test_kpi.py
```
<!-- /evidence E1 -->

<!-- evidence E2 -->
**E2: exit 0** · 2026-12-31 10:26:42 UTC · 10 s · commit `19e28f5ad437` · code `76d230151362` · 10 lines · SHA-256 `42fa7de93d41bcf36e25fa927e2a3c3f5da581353421dc00fc6443135caac00e`

```
$ bash lambdas/checks.sh lambdas/summary

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
== lambdas/summary

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
........................................................................ [ 82%]
...............                                                          [100%]
87 passed in 0.26s
```
<!-- /evidence E2 -->

Ticket #107, B (criterion 2): the finished tests on the code before the change, in the copy `/tmp/aiops-107-r1/before/` of the tree as it ends, in which `lambdas/summary/sumo_summary/kpi.py` and `workflows/sql/kpi.sql` are the head's. An entry whose command starts `cd /tmp/aiops-107-r1/` ran on that copy of the tree, whatever its code fingerprint says: the fingerprint is the worktree's. E3: the copy's `kpi.py` and `kpi.sql` have the head's hashes, and its four test files the worktree's. E4: 12 test ids fail there, the 11 new ones that are not pins and `test_every_column_the_summary_reads_is_an_output`, whose set gains the column; the 16 pin ids pass.

<!-- evidence E3 -->
**E3: exit 0** · 2026-12-31 11:09:33 UTC · 0 s · commit `19e28f5ad437` · code `79cb2a5edd82` · 12 lines · SHA-256 `5ea906a26c1bc415d4cf248295fa80b41cfc2c08e741e132a59f5575db0fcc2f`

```
$ sha256sum /tmp/aiops-107-r1/before/lambdas/summary/sumo_summary/kpi.py && git show HEAD:lambdas/summary/sumo_summary/kpi.py | sha256sum && sha256sum /tmp/aiops-107-r1/before/workflows/sql/kpi.sql && git show HEAD:workflows/sql/kpi.sql | sha256sum && sha256sum /tmp/aiops-107-r1/before/lambdas/summary/tests/conftest.py lambdas/summary/tests/conftest.py /tmp/aiops-107-r1/before/lambdas/summary/tests/test_handler.py lambdas/summary/tests/test_handler.py /tmp/aiops-107-r1/before/lambdas/summary/tests/test_kpi.py lambdas/summary/tests/test_kpi.py /tmp/aiops-107-r1/before/lambdas/summary/tests/test_kpi_sql.py lambdas/summary/tests/test_kpi_sql.py
dbc5d82d6f84f47ec64c3ae9f9b572b63dd965c99e435eeca7a8026bbb0e67ec  /tmp/aiops-107-r1/before/lambdas/summary/sumo_summary/kpi.py
dbc5d82d6f84f47ec64c3ae9f9b572b63dd965c99e435eeca7a8026bbb0e67ec  -
bf10e4345fe0b93a816f2169de1e174b1aa5e1949f62d3f634626943fc480385  /tmp/aiops-107-r1/before/workflows/sql/kpi.sql
bf10e4345fe0b93a816f2169de1e174b1aa5e1949f62d3f634626943fc480385  -
af7b1bdc4902c2f147ed332d434026ee98646a92173372ce3a71f8157e822659  /tmp/aiops-107-r1/before/lambdas/summary/tests/conftest.py
af7b1bdc4902c2f147ed332d434026ee98646a92173372ce3a71f8157e822659  lambdas/summary/tests/conftest.py
ddf693427414062571b3b9b52b34d0f6a7a4c6825eea9d4d145d49b69c8334fb  /tmp/aiops-107-r1/before/lambdas/summary/tests/test_handler.py
ddf693427414062571b3b9b52b34d0f6a7a4c6825eea9d4d145d49b69c8334fb  lambdas/summary/tests/test_handler.py
08c4823ede58cd2cf986c604a7c909204bf70619266f792c43befe04aab23dc5  /tmp/aiops-107-r1/before/lambdas/summary/tests/test_kpi.py
08c4823ede58cd2cf986c604a7c909204bf70619266f792c43befe04aab23dc5  lambdas/summary/tests/test_kpi.py
d733daafdbe0240bc4d2ebcb77cbcff6c7ae17230b792c41906a072bebfa7a17  /tmp/aiops-107-r1/before/lambdas/summary/tests/test_kpi_sql.py
d733daafdbe0240bc4d2ebcb77cbcff6c7ae17230b792c41906a072bebfa7a17  lambdas/summary/tests/test_kpi_sql.py
```
<!-- /evidence E3 -->

<!-- evidence E4 -->
**E4: exit 1** · 2026-12-31 11:09:39 UTC · 11 s · commit `19e28f5ad437` · code `79cb2a5edd82` · 420 lines, the last 60 shown · SHA-256 `b0e1f60ef6ab60d6770442fe072cb87dd4b307c70aa06e5203631d34a1fc0655`

```
$ cd /tmp/aiops-107-r1/before && bash lambdas/checks.sh lambdas/summary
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
>           assert h4.worst_case[name].model_dump() == _NULL, name
E           AssertionError: delivery_median_duration_s
E           assert {'value': 402...ition': 'dry'} == {'value': Non...dition': None}
E
E             Differing items:
E             {'condition': 'dry'} != {'condition': None}
E             {'value': 402.0} != {'value': None}
E             Use -v to get more diff

lambdas/summary/tests/test_kpi.py:1738: AssertionError
_______________ test_every_column_the_summary_reads_is_an_output _______________

    def test_every_column_the_summary_reads_is_an_output():
        out = set(outputs())
        needed = {"variant_id", "valid", "background_delay_s", "background_unfinished", "delivery_trips",
                  "delivery_unfinished", "max_gate_queue_m", "teleports", "vehicles_waiting", *kpi.DELIVERY_KPIS}
>       assert needed <= out, needed - out
E       AssertionError: {'delivery_unfinished'}
E       assert {'background_...inished', ...} <= {'background_...iting_s', ...}
E
E         Extra items in the left set:
E         'delivery_unfinished'

lambdas/summary/tests/test_kpi_sql.py:56: AssertionError
=========================== short test summary info ============================
FAILED lambdas/summary/tests/test_kpi.py::test_a_valid_run_with_a_delivery_due_and_not_finished_in_tripinfo_marks_the_three_delivery_statistics[fewer-rows-than-due]
FAILED lambdas/summary/tests/test_kpi.py::test_a_valid_run_with_a_delivery_due_and_not_finished_in_tripinfo_marks_the_three_delivery_statistics[a-row-not-finished]
FAILED lambdas/summary/tests/test_kpi.py::test_a_valid_run_with_a_delivery_due_and_not_finished_in_tripinfo_marks_the_three_delivery_statistics[left-out-with-no-row]
FAILED lambdas/summary/tests/test_kpi.py::test_a_kpi_row_without_the_delivery_unfinished_column_fails_naming_the_run_and_the_column
FAILED lambdas/summary/tests/test_kpi.py::test_the_delivery_mark_only_marks_medians_spreads_worst_cases_cannot_tell_apart_and_render_picks_are_equal[fewer-rows-than-due]
FAILED lambdas/summary/tests/test_kpi.py::test_the_delivery_mark_only_marks_medians_spreads_worst_cases_cannot_tell_apart_and_render_picks_are_equal[a-row-not-finished]
FAILED lambdas/summary/tests/test_kpi.py::test_a_plan_with_a_condition_that_has_no_valid_run_has_a_null_worst_case_on_every_kpi[invalid]
FAILED lambdas/summary/tests/test_kpi.py::test_a_plan_with_a_condition_that_has_no_valid_run_has_a_null_worst_case_on_every_kpi[failed]
FAILED lambdas/summary/tests/test_kpi.py::test_a_plan_with_a_condition_that_has_no_valid_run_has_a_null_worst_case_on_every_kpi[late]
FAILED lambdas/summary/tests/test_kpi.py::test_a_plan_with_a_condition_that_has_no_valid_baseline_has_a_null_worst_case_on_the_extra_delay_only
FAILED lambdas/summary/tests/test_kpi.py::test_a_plan_with_a_condition_that_has_no_delivery_value_has_a_null_worst_case_on_the_delivery_kpis_only
FAILED lambdas/summary/tests/test_kpi_sql.py::test_every_column_the_summary_reads_is_an_output
12 failed, 99 passed in 0.69s
```
<!-- /evidence E4 -->

Ticket #107, C (criterion 2): the pins can fail, in copies of the tree as it ends under `/tmp/aiops-107-r1/`. `c0` is unchanged, the control (E5, E6). `m1` to `m10` each differ from the finished tree in one place of `kpi.py`, which the `diff` before each run shows (a `diff` that finds a difference exits 1). In `m1` the place is the whole function `_render` as the head has it, docstring and body, so its `diff` has four hunks, all inside that function. What each copy breaks: `m1` (E7, E8) the pin of OQ-31; `m2` (E9, E10) the pin with a planned delivery that is not due; `m3` (E11, E12) the three pins of 3(a); `m4` (E13, E14), `m5` (E15, E16) and `m6` (E17, E18) the three pins of criterion 3, one each; `m7` (E19, E20) the pins that `max_gate_queue_m` and the extra delay are not marked and that an invalid run marks nothing; `m8` (E21, E22) the pin of OQ-30; `m9` (E23, E24) the pin that a NULL `delivery_unfinished` reads as 0; `m10` (E25, E26) the pin of the baseline plan's worst case.

<!-- evidence E5 -->
**E5: exit 0** · 2026-12-31 11:09:56 UTC · 0 s · commit `19e28f5ad437` · code `79cb2a5edd82` · 6 lines · SHA-256 `591dc3db2575465f39af0cba4aa66ad23d61b8ff2091eb5b9a6f5d4e0accc6ac`

```
$ sha256sum lambdas/summary/sumo_summary/kpi.py /tmp/aiops-107-r1/c0/lambdas/summary/sumo_summary/kpi.py workflows/sql/kpi.sql /tmp/aiops-107-r1/c0/workflows/sql/kpi.sql lambdas/summary/tests/test_kpi.py /tmp/aiops-107-r1/c0/lambdas/summary/tests/test_kpi.py
283360476632ece70cf27eeddb369992b055535041abe8c6e6011715c872bfdc  lambdas/summary/sumo_summary/kpi.py
283360476632ece70cf27eeddb369992b055535041abe8c6e6011715c872bfdc  /tmp/aiops-107-r1/c0/lambdas/summary/sumo_summary/kpi.py
02139c7d200f90e9c608c45d8078f10b68d371e68e0ea0dbbcf5606134e9f466  workflows/sql/kpi.sql
02139c7d200f90e9c608c45d8078f10b68d371e68e0ea0dbbcf5606134e9f466  /tmp/aiops-107-r1/c0/workflows/sql/kpi.sql
08c4823ede58cd2cf986c604a7c909204bf70619266f792c43befe04aab23dc5  lambdas/summary/tests/test_kpi.py
08c4823ede58cd2cf986c604a7c909204bf70619266f792c43befe04aab23dc5  /tmp/aiops-107-r1/c0/lambdas/summary/tests/test_kpi.py
```
<!-- /evidence E5 -->

<!-- evidence E6 -->
**E6: exit 0** · 2026-12-31 11:10:01 UTC · 10 s · commit `19e28f5ad437` · code `79cb2a5edd82` · 10 lines · SHA-256 `e7502ed2720d7f6a3062b4c188a381250429b48d928ac4657cd94dfa144e4ad0`

```
$ cd /tmp/aiops-107-r1/c0 && bash lambdas/checks.sh lambdas/summary

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
== lambdas/summary

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
........................................................................ [ 64%]
.......................................                                  [100%]
111 passed in 0.38s
```
<!-- /evidence E6 -->

<!-- evidence E7 -->
**E7: exit 1** · 2026-12-31 11:10:16 UTC · 0 s · commit `19e28f5ad437` · code `79cb2a5edd82` · 28 lines · SHA-256 `8ceef1a496e0493c899659cacdf0cc99d3fb7adf2eef2d976d8597adfc3996d9`

```
$ diff lambdas/summary/sumo_summary/kpi.py /tmp/aiops-107-r1/m1/lambdas/summary/sumo_summary/kpi.py
340,348c340,343
<     A plan's score is the highest extra-delay median among its conditions that have one. Where every condition
<     has one, that is the `value` of the plan's worst case. Where one has none, the worst case is null (OQ-29,
<     answer 2(b)), so the score is computed here and the picks stay as they were before that answer (OQ-31, until
<     answered). The score is only a lower bound when any condition's statistic is one (that condition's true value
<     may be higher), and it is unknown when any condition has no extra delay at all. Such a plan is never picked
<     as best (design §5.2); it can still be picked as worst, since it is at least that bad. A baseline plan is
<     never picked, nor is a plan with no extra-delay median under any condition. Ties go by plan id.
<
<     The picks read the extra-delay statistics only: a delivery statistic's `lower_bound` does not change them."""
---
>     The worst case is the highest median across conditions. It is itself only a lower bound when any
>     condition's statistic is one (that condition's true value may be higher), and it is unknown when any
>     condition has no extra delay at all. Such a plan is never picked as best (design §5.2); it can still be
>     picked as worst, since it is at least that bad."""
351c346,347
<         if p.baseline:
---
>         wc = p.worst_case["extra_delay_s"]
>         if p.baseline or wc.value is None:
354,356d349
<         medians = [s.median for s in stats if s.median is not None]
<         if not medians:
<             continue
358c351
<         scored.append((max(medians), p.plan_id, uncertain))
---
>         scored.append((wc.value, p.plan_id, uncertain))
```
<!-- /evidence E7 -->

<!-- evidence E8 -->
**E8: exit 1** · 2026-12-31 11:10:22 UTC · 10 s · commit `19e28f5ad437` · code `79cb2a5edd82` · 134 lines, the last 60 shown · SHA-256 `48e42f63e58b895a9fe63d0f997a1fd3b2bae4436c402f621da6231cc1f89515`

```
$ cd /tmp/aiops-107-r1/m1 && bash lambdas/checks.sh lambdas/summary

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
>       assert out.render.worst == [h4.plan_id, h6.plan_id]
E       AssertionError: assert ['ae777d968b9f'] == ['089c958a5e8...ae777d968b9f']
E
E         At index 0 diff: 'ae777d968b9f' != '089c958a5e81'
E         Right contains one more item: 'ae777d968b9f'
E         Use -v to get more diff

lambdas/summary/tests/test_kpi.py:1891: AssertionError
=========================== short test summary info ============================
FAILED lambdas/summary/tests/test_kpi.py::test_pin_a_plan_with_a_condition_without_an_extra_delay_is_picked_as_worst_by_its_highest_median_and_never_as_best[the-higher-median-under-storm]
FAILED lambdas/summary/tests/test_kpi.py::test_pin_a_plan_with_a_condition_without_an_extra_delay_is_picked_as_worst_by_its_highest_median_and_never_as_best[the-higher-median-under-dry]
2 failed, 109 passed in 0.44s
```
<!-- /evidence E8 -->

<!-- evidence E9 -->
**E9: exit 1** · 2026-12-31 11:10:37 UTC · 0 s · commit `19e28f5ad437` · code `79cb2a5edd82` · 4 lines · SHA-256 `1afbc465f0b9fef471226ba2d969ceeb05859367ce9ddb5b7398c07b736a0322`

```
$ diff lambdas/summary/sumo_summary/kpi.py /tmp/aiops-107-r1/m2/lambdas/summary/sumo_summary/kpi.py
208c208
<         delivery_due_not_finished=trips < due or (_number(row, DELIVERY_UNFINISHED) or 0.0) > 0,
---
>         delivery_due_not_finished=trips < sum(d.count for d in run.deliveries) or (_number(row, DELIVERY_UNFINISHED) or 0.0) > 0,
```
<!-- /evidence E9 -->

<!-- evidence E10 -->
**E10: exit 1** · 2026-12-31 11:10:43 UTC · 10 s · commit `19e28f5ad437` · code `79cb2a5edd82` · 52 lines · SHA-256 `30e4c42cfb46c2097001605de3857f887a44aab71ca9220bc06b8f61d39da774`

```
$ cd /tmp/aiops-107-r1/m2 && bash lambdas/checks.sh lambdas/summary

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
== lambdas/summary

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
........................................................................ [ 64%]
...........F...........................                                  [100%]
=================================== FAILURES ===================================
_ test_pin_no_delivery_statistic_is_marked_when_every_due_delivery_is_finished_also_with_a_planned_one_not_due _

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
>       assert _marks(out) == []
E       AssertionError: assert [(8.0, 'dry',...y_waiting_s')] == []
E
E         Left contains 3 more items, first extra item: (8.0, 'dry', 'delivery_median_duration_s')
E         Use -v to get more diff

lambdas/summary/tests/test_kpi.py:1394: AssertionError
=========================== short test summary info ============================
FAILED lambdas/summary/tests/test_kpi.py::test_pin_no_delivery_statistic_is_marked_when_every_due_delivery_is_finished_also_with_a_planned_one_not_due
1 failed, 110 passed in 0.41s
```
<!-- /evidence E10 -->

<!-- evidence E11 -->
**E11: exit 1** · 2026-12-31 11:10:59 UTC · 0 s · commit `19e28f5ad437` · code `79cb2a5edd82` · 4 lines · SHA-256 `ebaf2d057463dfee4c119e8a67f22acbacf8522a283c527e4d76ad21d4215482`

```
$ diff lambdas/summary/sumo_summary/kpi.py /tmp/aiops-107-r1/m3/lambdas/summary/sumo_summary/kpi.py
302c302
<             if best is None or m > best[0]:
---
>             if best is None or m >= best[0]:
```
<!-- /evidence E11 -->

<!-- evidence E12 -->
**E12: exit 1** · 2026-12-31 11:11:05 UTC · 11 s · commit `19e28f5ad437` · code `79cb2a5edd82` · 136 lines, the last 60 shown · SHA-256 `160cd862dba361e0b23fa37938fb53516fd8a666ecf9a2e7023a303c1aa7ef8f`

```
$ cd /tmp/aiops-107-r1/m3 && bash lambdas/checks.sh lambdas/summary
        h4 = plan_of(out, False, headway_min=4.0)
        # the same medians under both conditions, on every KPI
        assert _medians(h4.by_condition[first]) == _H4_DRY_MEDIANS
        assert _medians(h4.by_condition[second]) == _H4_DRY_MEDIANS
>       assert {name: wc.model_dump() for name, wc in h4.worst_case.items()} == {
            name: {"value": median, "condition": first} for name, median in _H4_DRY_MEDIANS.items()}
E       AssertionError: assert {'extra_delay...: 'dry'}, ...} == {'extra_delay...'Storm'}, ...}
E
E         Differing items:
E         {'delivery_waiting_s': {'value': 66.0, 'condition': 'dry'}} != {'delivery_waiting_s': {'value': 66, 'condition': 'Storm'}}
E         {'delivery_p90_duration_s': {'value': 492.0, 'condition': 'dry'}} != {'delivery_p90_duration_s': {'value': 492, 'condition': 'Storm'}}
E         {'delivery_median_duration_s': {'value': 402.0, 'condition': 'dry'}} != {'delivery_median_duration_s': {'value': 402, 'condition': 'Storm'}}
E         {'extra_delay_s': {'value': 27.9, 'condition': 'dry'}} != {'extra_delay_s': {'value': 27.9, 'condition': 'Storm'}}
E         {'max_gate_queue_m': {'value': 18.4, 'condition': ...
E
E         ...Full output truncated, use '-vv' to show

lambdas/summary/tests/test_kpi.py:1805: AssertionError
_ test_pin_medians_that_are_equal_only_after_rounding_name_the_first_condition_in_sorted_order _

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
>       assert h4.worst_case["delivery_waiting_s"].model_dump() == {"value": 66.0, "condition": "dry"}
E       AssertionError: assert {'value': 66....ion': 'storm'} == {'value': 66....ition': 'dry'}
E
E         Omitting 1 identical items, use -vv to show
E         Differing items:
E         {'condition': 'storm'} != {'condition': 'dry'}
E         Use -v to get more diff

lambdas/summary/tests/test_kpi.py:1835: AssertionError
=========================== short test summary info ============================
FAILED lambdas/summary/tests/test_kpi.py::test_pin_equal_medians_under_two_conditions_name_the_first_condition_in_sorted_order[dry-before-storm]
FAILED lambdas/summary/tests/test_kpi.py::test_pin_equal_medians_under_two_conditions_name_the_first_condition_in_sorted_order[Storm-before-dry]
FAILED lambdas/summary/tests/test_kpi.py::test_pin_medians_that_are_equal_only_after_rounding_name_the_first_condition_in_sorted_order
3 failed, 108 passed in 0.47s
```
<!-- /evidence E12 -->

<!-- evidence E13 -->
**E13: exit 1** · 2026-12-31 11:11:21 UTC · 0 s · commit `19e28f5ad437` · code `79cb2a5edd82` · 4 lines · SHA-256 `3c59d6b461250641e3901b6e1c36a46fbd45d854408220fde722309acd6a6d69`

```
$ diff lambdas/summary/sumo_summary/kpi.py /tmp/aiops-107-r1/m4/lambdas/summary/sumo_summary/kpi.py
280c280
<             values = [r.kpi[name] for r in valid if r.kpi[name] is not None]
---
>             values = [r.kpi[name] for r in valid if r.kpi[name] is not None and not r.no_baseline]
```
<!-- /evidence E13 -->

<!-- evidence E14 -->
**E14: exit 1** · 2026-12-31 11:11:26 UTC · 11 s · commit `19e28f5ad437` · code `79cb2a5edd82` · 120 lines, the last 60 shown · SHA-256 `3ec3d0bf09ee311f9c1cbec80805842a764cd58dd50b96f80d66011ebaec5bd7`

```
$ cd /tmp/aiops-107-r1/m4 && bash lambdas/checks.sh lambdas/summary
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
>       assert _median_min_max(h4, "max_gate_queue_m") == (18.4, 7.6, 31.2)
E       assert (24.8, 18.4, 31.2) == (18.4, 7.6, 31.2)
E
E         At index 0 diff: 24.8 != 18.4
E         Use -v to get more diff

lambdas/summary/tests/test_kpi.py:1093: AssertionError
_ test_a_plan_with_a_condition_that_has_no_valid_baseline_has_a_null_worst_case_on_the_extra_delay_only _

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
>       assert _medians(storm) == {**_H4_STORM_MEDIANS, "extra_delay_s": None}
E       AssertionError: assert {'extra_delay...s': None, ...} == {'extra_delay..._s': 571, ...}
E
E         Omitting 1 identical items, use -vv to show
E         Differing items:
E         {'max_gate_queue_m': None} != {'max_gate_queue_m': 24.6}
E         {'delivery_waiting_s': None} != {'delivery_waiting_s': 52}
E         {'delivery_p90_duration_s': None} != {'delivery_p90_duration_s': 571}
E         {'delivery_median_duration_s': None} != {'delivery_median_duration_s': 474}
E         Use -v to get more diff

lambdas/summary/tests/test_kpi.py:1694: AssertionError
=========================== short test summary info ============================
FAILED lambdas/summary/tests/test_kpi.py::test_a_delivery_run_with_no_valid_baseline_counts_in_each_delivery_statistic_and_not_in_the_extra_delay
FAILED lambdas/summary/tests/test_kpi.py::test_a_delivery_run_with_no_valid_baseline_counts_in_the_max_gate_queue_and_not_in_the_extra_delay
FAILED lambdas/summary/tests/test_kpi.py::test_a_plan_with_a_condition_that_has_no_valid_baseline_has_a_null_worst_case_on_the_extra_delay_only
3 failed, 108 passed in 0.47s
```
<!-- /evidence E14 -->

<!-- evidence E15 -->
**E15: exit 1** · 2026-12-31 11:11:43 UTC · 0 s · commit `19e28f5ad437` · code `79cb2a5edd82` · 4 lines · SHA-256 `0251443dc1a49fb1fc78235b5f2c03db082bf9ffd454bb0dcc4c012605f01d24`

```
$ diff lambdas/summary/sumo_summary/kpi.py /tmp/aiops-107-r1/m5/lambdas/summary/sumo_summary/kpi.py
282c282
<             kpi[name] = _stat(values, marked) if values else KpiStat.null("not computed until M5b")
---
>             kpi[name] = _stat(values, marked) if len(values) > 1 else KpiStat.null("not computed until M5b")
```
<!-- /evidence E15 -->

<!-- evidence E16 -->
**E16: exit 1** · 2026-12-31 11:11:48 UTC · 11 s · commit `19e28f5ad437` · code `79cb2a5edd82` · 62 lines, the last 60 shown · SHA-256 `7ebdfaf625cfda9b6380ab72e2471f1862aa5bd82406552d40b5a995b3bba793`

```
$ cd /tmp/aiops-107-r1/m5 && bash lambdas/checks.sh lambdas/summary
[notice] To update, run: pip install --upgrade pip
== lambdas/summary

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
......................................................................F. [ 64%]
...F...................................                                  [100%]
=================================== FAILURES ===================================
_ test_one_valid_run_with_a_value_gives_that_value_as_the_median_the_minimum_and_the_maximum _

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
>       assert _median_min_max(h4, "delivery_median_duration_s") == (406.37, 406.37, 406.37)
E       assert (None, None, None) == (406.37, 406.37, 406.37)
E
E         At index 0 diff: None != 406.37
E         Use -v to get more diff

lambdas/summary/tests/test_kpi.py:965: AssertionError
_ test_one_valid_run_gives_its_max_gate_queue_and_its_extra_delay_as_the_median_the_minimum_and_the_maximum _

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
>       assert _median_min_max(h4, "max_gate_queue_m") == (17.43, 17.43, 17.43)
E       assert (None, None, None) == (17.43, 17.43, 17.43)
E
E         At index 0 diff: None != 17.43
E         Use -v to get more diff

lambdas/summary/tests/test_kpi.py:1121: AssertionError
=========================== short test summary info ============================
FAILED lambdas/summary/tests/test_kpi.py::test_one_valid_run_with_a_value_gives_that_value_as_the_median_the_minimum_and_the_maximum
FAILED lambdas/summary/tests/test_kpi.py::test_one_valid_run_gives_its_max_gate_queue_and_its_extra_delay_as_the_median_the_minimum_and_the_maximum
2 failed, 109 passed in 0.45s
```
<!-- /evidence E16 -->

<!-- evidence E17 -->
**E17: exit 1** · 2026-12-31 11:12:05 UTC · 0 s · commit `19e28f5ad437` · code `79cb2a5edd82` · 4 lines · SHA-256 `7bad4e7803bb81e223d3c95676fee26a788536391e9b2f19518a566ea622b577`

```
$ diff lambdas/summary/sumo_summary/kpi.py /tmp/aiops-107-r1/m6/lambdas/summary/sumo_summary/kpi.py
273c273
<         elif not valid:
---
>         elif not valid and name != "max_gate_queue_m":
```
<!-- /evidence E17 -->

<!-- evidence E18 -->
**E18: exit 1** · 2026-12-31 11:12:10 UTC · 11 s · commit `19e28f5ad437` · code `79cb2a5edd82` · 222 lines, the last 60 shown · SHA-256 `030fda5728e1bb303dbd2b755331eccbc70dfd6ced868018f8250af12f5b5f04`

```
$ cd /tmp/aiops-107-r1/m6 && bash lambdas/checks.sh lambdas/summary
        assert _medians(h4.by_condition["dry"]) == _H4_DRY_MEDIANS
        for name in kpi.KPIS:
            assert _median_min_max(storm, name) == (None, None, None)
>           assert storm.kpi[name].null_reason == "no valid run"
E           AssertionError: assert 'not computed until M5b' == 'no valid run'
E
E             - no valid run
E             + not computed until M5b

lambdas/summary/tests/test_kpi.py:1661: AssertionError
_ test_a_plan_with_a_condition_that_has_no_valid_baseline_has_a_null_worst_case_on_the_extra_delay_only _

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
>       assert base.by_condition["storm"].kpi["max_gate_queue_m"].null_reason == "no valid run"
E       AssertionError: assert 'not computed until M5b' == 'no valid run'
E
E         - no valid run
E         + not computed until M5b

lambdas/summary/tests/test_kpi.py:1709: AssertionError
=========================== short test summary info ============================
FAILED lambdas/summary/tests/test_kpi.py::test_a_delivery_plan_with_no_valid_run_gives_no_valid_run_as_the_reason_on_the_max_gate_queue
FAILED lambdas/summary/tests/test_kpi.py::test_a_plan_with_a_condition_that_has_no_valid_run_has_a_null_worst_case_on_every_kpi[invalid]
FAILED lambdas/summary/tests/test_kpi.py::test_a_plan_with_a_condition_that_has_no_valid_run_has_a_null_worst_case_on_every_kpi[failed]
FAILED lambdas/summary/tests/test_kpi.py::test_a_plan_with_a_condition_that_has_no_valid_run_has_a_null_worst_case_on_every_kpi[late]
FAILED lambdas/summary/tests/test_kpi.py::test_a_plan_with_a_condition_that_has_no_valid_baseline_has_a_null_worst_case_on_the_extra_delay_only
5 failed, 106 passed in 0.53s
```
<!-- /evidence E18 -->

<!-- evidence E19 -->
**E19: exit 1** · 2026-12-31 11:12:26 UTC · 0 s · commit `19e28f5ad437` · code `79cb2a5edd82` · 4 lines · SHA-256 `9e6de2ced665b6b76e735de3c2f1ff7974e1d0f33134a2ec371ff929bf943c29`

```
$ diff lambdas/summary/sumo_summary/kpi.py /tmp/aiops-107-r1/m7/lambdas/summary/sumo_summary/kpi.py
281c281
<             marked = name in DELIVERY_KPIS and any(r.delivery_due_not_finished for r in valid)
---
>             marked = any(r.delivery_due_not_finished for r in runs)
```
<!-- /evidence E19 -->

<!-- evidence E20 -->
**E20: exit 1** · 2026-12-31 11:12:31 UTC · 10 s · commit `19e28f5ad437` · code `79cb2a5edd82` · 332 lines, the last 60 shown · SHA-256 `b99fe1bbba41f916fa68a5ef1d79b595a865c81429f3fed242d5ae4f8f36eae6`

```
$ cd /tmp/aiops-107-r1/m7 && bash lambdas/checks.sh lambdas/summary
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
>       assert _marks(marked) == [(4.0, "dry", name) for name in kpi.DELIVERY_KPIS]
E       AssertionError: assert [(4.0, 'dry',...y_waiting_s')] == [(4.0, 'dry',...y_waiting_s')]
E
E         At index 0 diff: (4.0, 'dry', 'max_gate_queue_m') != (4.0, 'dry', 'delivery_median_duration_s')
E         Left contains one more item: (4.0, 'dry', 'delivery_waiting_s')
E         Use -v to get more diff

lambdas/summary/tests/test_kpi.py:1561: AssertionError
_ test_the_delivery_mark_only_marks_medians_spreads_worst_cases_cannot_tell_apart_and_render_picks_are_equal[a-row-not-finished] _

not_finished = {'delivery_unfinished': 1}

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
>       assert _marks(marked) == [(4.0, "dry", name) for name in kpi.DELIVERY_KPIS]
E       AssertionError: assert [(4.0, 'dry',...y_waiting_s')] == [(4.0, 'dry',...y_waiting_s')]
E
E         At index 0 diff: (4.0, 'dry', 'max_gate_queue_m') != (4.0, 'dry', 'delivery_median_duration_s')
E         Left contains one more item: (4.0, 'dry', 'delivery_waiting_s')
E         Use -v to get more diff

lambdas/summary/tests/test_kpi.py:1561: AssertionError
=========================== short test summary info ============================
FAILED lambdas/summary/tests/test_kpi.py::test_a_valid_run_with_a_delivery_due_and_not_finished_in_tripinfo_marks_the_three_delivery_statistics[fewer-rows-than-due]
FAILED lambdas/summary/tests/test_kpi.py::test_a_valid_run_with_a_delivery_due_and_not_finished_in_tripinfo_marks_the_three_delivery_statistics[a-row-not-finished]
FAILED lambdas/summary/tests/test_kpi.py::test_a_valid_run_with_a_delivery_due_and_not_finished_in_tripinfo_marks_the_three_delivery_statistics[left-out-with-no-row]
FAILED lambdas/summary/tests/test_kpi.py::test_pin_the_max_gate_queue_and_the_extra_delay_are_not_marked_where_the_delivery_statistics_are[fewer-rows-than-due]
FAILED lambdas/summary/tests/test_kpi.py::test_pin_the_max_gate_queue_and_the_extra_delay_are_not_marked_where_the_delivery_statistics_are[a-row-not-finished]
FAILED lambdas/summary/tests/test_kpi.py::test_pin_the_max_gate_queue_and_the_extra_delay_are_not_marked_where_the_delivery_statistics_are[left-out-with-no-row]
FAILED lambdas/summary/tests/test_kpi.py::test_pin_an_invalid_run_with_deliveries_due_and_not_finished_marks_no_delivery_statistic
FAILED lambdas/summary/tests/test_kpi.py::test_pin_a_null_delivery_statistic_keeps_lower_bound_false_also_when_its_runs_have_deliveries_due_and_no_row
FAILED lambdas/summary/tests/test_kpi.py::test_the_delivery_mark_only_marks_medians_spreads_worst_cases_cannot_tell_apart_and_render_picks_are_equal[fewer-rows-than-due]
FAILED lambdas/summary/tests/test_kpi.py::test_the_delivery_mark_only_marks_medians_spreads_worst_cases_cannot_tell_apart_and_render_picks_are_equal[a-row-not-finished]
10 failed, 101 passed in 0.67s
```
<!-- /evidence E20 -->

<!-- evidence E21 -->
**E21: exit 1** · 2026-12-31 11:12:46 UTC · 0 s · commit `19e28f5ad437` · code `79cb2a5edd82` · 4 lines · SHA-256 `0299ad7b1e894d37adfd1a82863907a823d764b37eb9f48cfb8488d8e1d73f42`

```
$ diff lambdas/summary/sumo_summary/kpi.py /tmp/aiops-107-r1/m8/lambdas/summary/sumo_summary/kpi.py
282c282
<             kpi[name] = _stat(values, marked) if values else KpiStat.null("not computed until M5b")
---
>             kpi[name] = _stat(values, marked) if values else KpiStat(median=None, min=None, max=None, lower_bound=marked, null_reason="not computed until M5b")
```
<!-- /evidence E21 -->

<!-- evidence E22 -->
**E22: exit 1** · 2026-12-31 11:12:52 UTC · 10 s · commit `19e28f5ad437` · code `79cb2a5edd82` · 77 lines, the last 60 shown · SHA-256 `170deac1c46f11e77429e8ed366ddc9edaf53de794c8dcd37edfeadd8d65faa2`

```
$ cd /tmp/aiops-107-r1/m8 && bash lambdas/checks.sh lambdas/summary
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
>           assert h4.by_condition["dry"].kpi[name].lower_bound is False
E           AssertionError: assert True is False
E            +  where True = KpiStat(median=None, min=None, max=None, lower_bound=True, null_reason='not computed until M5b').lower_bound

lambdas/summary/tests/test_kpi.py:1511: AssertionError
_ test_a_plan_with_a_condition_that_has_no_delivery_value_has_a_null_worst_case_on_the_delivery_kpis_only _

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
>           assert storm.kpi[name].lower_bound is False  # OQ-30, until answered: a null statistic is not marked
            ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
E           AssertionError: assert True is False
E            +  where True = KpiStat(median=None, min=None, max=None, lower_bound=True, null_reason='not computed until M5b').lower_bound

lambdas/summary/tests/test_kpi.py:1737: AssertionError
=========================== short test summary info ============================
FAILED lambdas/summary/tests/test_kpi.py::test_pin_a_null_delivery_statistic_keeps_lower_bound_false_also_when_its_runs_have_deliveries_due_and_no_row
FAILED lambdas/summary/tests/test_kpi.py::test_a_plan_with_a_condition_that_has_no_delivery_value_has_a_null_worst_case_on_the_delivery_kpis_only
2 failed, 109 passed in 0.45s
```
<!-- /evidence E22 -->

<!-- evidence E23 -->
**E23: exit 1** · 2026-12-31 11:13:08 UTC · 0 s · commit `19e28f5ad437` · code `79cb2a5edd82` · 4 lines · SHA-256 `f863beb39c13ea66a9242485334b92257244efc64818f26ac2bf3e59d584a8d7`

```
$ diff lambdas/summary/sumo_summary/kpi.py /tmp/aiops-107-r1/m9/lambdas/summary/sumo_summary/kpi.py
190c190
<     if DELIVERY_UNFINISHED not in row:
---
>     if _number(row, DELIVERY_UNFINISHED) is None:
```
<!-- /evidence E23 -->

<!-- evidence E24 -->
**E24: exit 1** · 2026-12-31 11:13:13 UTC · 10 s · commit `19e28f5ad437` · code `79cb2a5edd82` · 57 lines · SHA-256 `2a91c9b5922dfa8e7ffc4d297dd457859672552f8a75a5548da3f585fc85516d`

```
$ cd /tmp/aiops-107-r1/m9 && bash lambdas/checks.sh lambdas/summary

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
== lambdas/summary

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
........................................................................ [ 64%]
..............F........................                                  [100%]
=================================== FAILURES ===================================
_____ test_pin_a_null_delivery_unfinished_reads_as_zero_and_does_not_fail ______

    def test_pin_a_null_delivery_unfinished_reads_as_zero_and_does_not_fail():
        """Pin: it passes on the code before task 15, which does not read the column. Task 15: "`_per_run` reads
        `delivery_unfinished`, a NULL read as 0." The query coalesces the count, so it returns no NULL here; a row that
        has the key with a NULL cell is read as 0 all the same, and is not taken for a row without the column."""
        s, planned, records, rows = _all_finished_study()
        for row in rows:
            row["delivery_unfinished"] = None  # the key is there, the cell is NULL
        assert all("delivery_unfinished" in row and row["delivery_unfinished"] is None for row in rows)
>       out = summarize(s, planned, records, rows)
              ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

lambdas/summary/tests/test_kpi.py:1478:
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
lambdas/summary/tests/test_kpi.py:26: in summarize
    return kpi.summarize(s.study_id, planned, records, rows, submitted, s.render.best, s.render.worst)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
lambdas/summary/sumo_summary/kpi.py:391: in summarize
    res = _per_run(run, current[vid], rows[vid])
          ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

run = RunInput(study_id='s1', variant_id='0e3a42b8f158', seed=1, baseline=False, scenario=Scenario(region='golden', network_...'mixer', count=3, origin='plant', gate='golden', first_departure='22:00', headway_min=4.0)], closures=[], render=False)
rec = RunRecord(schema_version=1, status='completed', study_id='s1', variant_id='0e3a42b8f158', seed=1, variant=RunInput(stu...6-12-06T14:57:23Z', sumo_wall_s=0.514, total_wall_s=2.514, real_time_factor=10588.24, peak_rss_mb=70.6), scenario=None)
row = {'variant_id': '0e3a42b8f158', 'valid': 'true', 'background_delay_s': '100.0', 'background_unfinished': '0', ...}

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
        if _number(row, DELIVERY_UNFINISHED) is None:
>           raise SummaryCheckFailed(f"run {vid}: its KPI row has no {DELIVERY_UNFINISHED} column, so the row comes from "
                                     "a KPI query older than this summary, and a lorry still driving at the end would "
                                     "read as 0; publish again with `sim study publish` (design §5.2)")
E           sumo_summary.kpi.SummaryCheckFailed: run 0e3a42b8f158: its KPI row has no delivery_unfinished column, so the row comes from a KPI query older than this summary, and a lorry still driving at the end would read as 0; publish again with `sim study publish` (design §5.2)

lambdas/summary/sumo_summary/kpi.py:191: SummaryCheckFailed
=========================== short test summary info ============================
FAILED lambdas/summary/tests/test_kpi.py::test_pin_a_null_delivery_unfinished_reads_as_zero_and_does_not_fail
1 failed, 110 passed in 0.42s
```
<!-- /evidence E24 -->

<!-- evidence E25 -->
**E25: exit 1** · 2026-12-31 11:13:29 UTC · 0 s · commit `19e28f5ad437` · code `79cb2a5edd82` · 4 lines · SHA-256 `a42845f8d0313c88a6f22e11d46a9b84a55c97c72e7be2d1b3b53224b7c2ae4a`

```
$ diff lambdas/summary/sumo_summary/kpi.py /tmp/aiops-107-r1/m10/lambdas/summary/sumo_summary/kpi.py
299c299
<             if m is None:
---
>             if any(s.median is None for s in res.kpi.values()):
```
<!-- /evidence E25 -->

<!-- evidence E26 -->
**E26: exit 1** · 2026-12-31 11:13:34 UTC · 11 s · commit `19e28f5ad437` · code `79cb2a5edd82` · 179 lines, the last 60 shown · SHA-256 `44f80d725627384fe7b10a8d7d2ccd96da91b83ec7a81d33d3bc9b3dee410e1b`

```
$ cd /tmp/aiops-107-r1/m10 && bash lambdas/checks.sh lambdas/summary
            assert h4.worst_case[name].model_dump() == _NULL, name
        # The extra delay and the gate queue have a value under both conditions: the highest median, with its
        # condition. Extra delay 27.9 | 47.2, gate queue 18.4 | 24.6 (dry | storm).
>       assert h4.worst_case["extra_delay_s"].model_dump() == {"value": 47.2, "condition": "storm"}
E       AssertionError: assert {'value': Non...dition': None} == {'value': 47....ion': 'storm'}
E
E         Differing items:
E         {'value': None} != {'value': 47.2}
E         {'condition': None} != {'condition': 'storm'}
E         Use -v to get more diff

lambdas/summary/tests/test_kpi.py:1741: AssertionError
_ test_pin_a_baseline_plans_worst_case_is_null_on_the_extra_delay_and_the_delivery_kpis_and_not_on_the_gate_queue _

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
>       assert {name: wc.model_dump() for name, wc in base.worst_case.items()} == {
            "extra_delay_s": _NULL,
            "max_gate_queue_m": {"value": 21.4, "condition": "storm"},
            "delivery_median_duration_s": _NULL,
            "delivery_p90_duration_s": _NULL,
            "delivery_waiting_s": _NULL,
        }
E       AssertionError: assert {'extra_delay...': None}, ...} == {'extra_delay...': None}, ...}
E
E         Omitting 4 identical items, use -vv to show
E         Differing items:
E         {'max_gate_queue_m': {'value': None, 'condition': None}} != {'max_gate_queue_m': {'value': 21.4, 'condition': 'storm'}}
E         Use -v to get more diff

lambdas/summary/tests/test_kpi.py:1769: AssertionError
=========================== short test summary info ============================
FAILED lambdas/summary/tests/test_kpi.py::test_plans_span_conditions_and_worst_case_takes_the_worst_condition
FAILED lambdas/summary/tests/test_kpi.py::test_a_lower_bound_in_any_condition_bars_the_best_pick
FAILED lambdas/summary/tests/test_kpi.py::test_a_plan_with_a_condition_that_has_no_valid_baseline_has_a_null_worst_case_on_the_extra_delay_only
FAILED lambdas/summary/tests/test_kpi.py::test_a_plan_with_a_condition_that_has_no_delivery_value_has_a_null_worst_case_on_the_delivery_kpis_only
FAILED lambdas/summary/tests/test_kpi.py::test_pin_a_baseline_plans_worst_case_is_null_on_the_extra_delay_and_the_delivery_kpis_and_not_on_the_gate_queue
5 failed, 106 passed in 0.52s
```
<!-- /evidence E26 -->

Ticket #107, D: the finished tree. E27: the summary package's tests (task 15's Verify line). E28: CI's step "Lambda and CLI tests". E29: every case of `sim/tests/unit/test_summary_model.py`, after ruff on `sim`. E30: the CDK tests and synth, which read `kpi.sql`; the entry's last lines are the stack summary, and lines 413 and 414 of E30's full log are `Test Suites: 15 passed, 15 total` and `Tests:       281 passed, 281 total`.

<!-- evidence E27 -->
**E27: exit 0** · 2026-12-31 11:13:51 UTC · 10 s · commit `19e28f5ad437` · code `79cb2a5edd82` · 10 lines · SHA-256 `4a2ab5da68557dcdacaf34c2514667389d44c90cb9e30a073d61543ad44c5263`

```
$ bash lambdas/checks.sh lambdas/summary

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
== lambdas/summary

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
........................................................................ [ 64%]
.......................................                                  [100%]
111 passed in 0.37s
```
<!-- /evidence E27 -->

<!-- evidence E28 -->
**E28: exit 0** · 2026-12-31 11:14:08 UTC · 16 s · commit `19e28f5ad437` · code `79cb2a5edd82` · 22 lines, the last 20 shown · SHA-256 `5dfdfbae46a7fc19b7fa71bfbc37a2f4d0d0d6bf741ab4672cd954a1b4285834`

```
$ bash lambdas/checks.sh lambdas/expand lambdas/summary cli
[notice] To update, run: pip install --upgrade pip
== lambdas/expand

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
..............................                                           [100%]
30 passed in 0.18s
== lambdas/summary

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
........................................................................ [ 64%]
.......................................                                  [100%]
111 passed in 0.37s
== cli

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
.............................................                            [100%]
45 passed in 0.78s
```
<!-- /evidence E28 -->

<!-- evidence E29 -->
**E29: exit 0** · 2026-12-31 11:14:30 UTC · 8 s · commit `19e28f5ad437` · code `79cb2a5edd82` · 22 lines, the last 20 shown · SHA-256 `f6ad5ce521132639f7d0147152370f4ac831c8e2dc18ac406682121b6ca6b4c9`

```
$ bash sim/tools/host_checks.sh sim/tests/unit/test_summary_model.py -vv
[notice] To update, run: pip install --upgrade pip
All checks passed!
============================= test session starts ==============================
platform linux -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0 -- /usr/local/bin/python3.12
cachedir: .pytest_cache
rootdir: /w/sim
configfile: pyproject.toml
collecting ... collected 9 items

sim/tests/unit/test_summary_model.py::test_the_design_example_validates_and_round_trips PASSED [ 11%]
sim/tests/unit/test_summary_model.py::test_kpi_order PASSED              [ 22%]
sim/tests/unit/test_summary_model.py::test_image_digest_is_nullable_for_a_study_with_no_record PASSED [ 33%]
sim/tests/unit/test_summary_model.py::test_a_null_statistic_needs_a_reason_and_values_need_none PASSED [ 44%]
sim/tests/unit/test_summary_model.py::test_lower_bound_and_null_reason_on_each_statistic PASSED [ 55%]
sim/tests/unit/test_summary_model.py::test_counts_must_add_up PASSED     [ 66%]
sim/tests/unit/test_summary_model.py::test_labels_are_an_enum PASSED     [ 77%]
sim/tests/unit/test_summary_model.py::test_unknown_fields_are_refused PASSED [ 88%]
sim/tests/unit/test_summary_model.py::test_schema_export_includes_the_summary_and_study_spec PASSED [100%]

============================== 9 passed in 0.11s ===============================
```
<!-- /evidence E29 -->

<!-- evidence E30 -->
**E30: exit 0** · 2026-12-31 11:14:44 UTC · 31 s · commit `19e28f5ad437` · code `79cb2a5edd82` · 437 lines, the last 20 shown · SHA-256 `b4e421835fed851629354c2193d47a9d4a441a83fed4d01803afe145fb3220b3`

```
$ bash infra/scripts/ci-local.sh
+ npx cdk synth --quiet -c stage=dev
WARNING No cross-stack-reference strength configured, defaulting to "strong". We recommend you set feature flag "@aws-cdk/core:defaultCrossStackReferences" to "both", then deploy everywhere, then set it to "weak". Alternatively, set it to "strong" explicitly to lock in the current producer-protecting behavior. (See: https://github.com/aws/aws-cdk/blob/main/packages/aws-cdk-lib/README.md#reference- [line cut]
   Compute
   Acknowledge with 'Annotation::@aws-cdk/core:crossStackReferencesDefaultStrong'
Successfully synthesized to /w/infra/cdk.out
Supply a stack id (Network, Data, Compute, Capacity, Workflow, Cost) to display its template.
86 feature flags are not configured. Run 'cdk flags --unstable=flags' to learn more.
+ node scripts/synth-summary.js cdk.out
sumo-sim-dev-network     aws://614817374855/ap-southeast-5     17 resources
    EC2::VPC x1, EC2::Subnet x2, EC2::RouteTable x2, EC2::SubnetRouteTableAssociation x2, Custom::VpcRestrictDefaultSG x1, EC2::VPCEndpoint x4, IAM::Role x1, Lambda::Function x1, EC2::SecurityGroup x2, EC2::SecurityGroupIngress x1
sumo-sim-dev-data        aws://614817374855/ap-southeast-5     10 resources
    S3::Bucket x1, S3::BucketPolicy x1, Glue::Database x1, Athena::WorkGroup x1, Glue::Table x6
sumo-sim-dev-compute     aws://614817374855/ap-southeast-5      6 resources
    ECS::Cluster x1, Logs::LogGroup x1, IAM::Role x2, ECS::TaskDefinition x2
sumo-sim-dev-capacity    aws://614817374855/ap-southeast-5      1 resources
    ECS::ClusterCapacityProviderAssociations x1
sumo-sim-dev-workflow    aws://614817374855/ap-southeast-5     15 resources
    Logs::LogGroup x3, IAM::Role x3, Lambda::Function x2, StepFunctions::StateMachine x1, SNS::Topic x1, SNS::Subscription x1, SNS::TopicPolicy x1, Events::Rule x3
sumo-sim-dev-cost        aws://614817374855/ap-southeast-1      2 resources
    Budgets::Budget x1, CDK::Metadata x1
```
<!-- /evidence E30 -->

Ticket #107, E: what changed. E31: the changed files, those of the brief's criterion 14 and this file. E32: the lines added and removed in each; `sim/tests/unit/test_summary_model.py` and `docs/50-implementations/m4-study-runner.md` change one line each (criterion 14: "line 42 only" and "line 59 only", which E31 alone does not show).

<!-- evidence E31 -->
**E31: exit 0** · 2026-12-31 11:15:23 UTC · 0 s · commit `19e28f5ad437` · code `79cb2a5edd82` · 8 lines · SHA-256 `c50f3d5f124dfc7394de8baac9d857d1cb603feac6452773068755d92b4be1df`

```
$ git status --porcelain
 M docs/50-implementations/m4-study-runner.md
 M lambdas/summary/sumo_summary/kpi.py
 M lambdas/summary/tests/conftest.py
 M lambdas/summary/tests/test_kpi.py
 M lambdas/summary/tests/test_kpi_sql.py
 M sim/tests/unit/test_summary_model.py
 M workflows/sql/kpi.sql
?? docs/60-evidence/aiops-107.md
```
<!-- /evidence E31 -->

<!-- evidence E32 -->
**E32: exit 0** · 2026-12-31 11:15:28 UTC · 0 s · commit `19e28f5ad437` · code `79cb2a5edd82` · 7 lines · SHA-256 `82c72ab9681c62b74a4a85973189cbb1e021fb2d0b696261bbeafab04fa687d4`

```
$ git diff --numstat
1	1	docs/50-implementations/m4-study-runner.md
50	10	lambdas/summary/sumo_summary/kpi.py
42	4	lambdas/summary/tests/conftest.py
875	2	lambdas/summary/tests/test_kpi.py
1	1	lambdas/summary/tests/test_kpi_sql.py
1	1	sim/tests/unit/test_summary_model.py
5	1	workflows/sql/kpi.sql
```
<!-- /evidence E32 -->
