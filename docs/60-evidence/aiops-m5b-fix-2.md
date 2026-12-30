# aiops-m5b-fix-2: evidence (stage 60)

`ops/aiops/evidence.sh` ran every command below and wrote its entry. Do not edit an entry: `jobs.sh commit` compares each one with its record.

- **Exit code:** the command's own. A pipeline's is that of the last part that failed.
- **Code:** a fingerprint of every file outside `docs/` and `kiro-runs/`, with uncommitted changes. Two entries with the same one ran on the same code.
- **Image:** the ID that a `simkit` tag in the command had after the run, since the fingerprint does not cover images. `built` means that the command built it.
- **Output:** whole up to 20 lines, else the last 20 (60 after a failure). Colour codes and blanks at line ends are left out, and a line over 400 characters is cut. The SHA-256 is of the full log, kept on the host that ran it.

Ticket #86, S1: the summary package's tests at the head (`deba315dad07`), before any change of this ticket.

<!-- evidence E1 -->
**E1: exit 0** · 2026-12-30 13:08:01 UTC · 10 s · commit `deba315dad07` · code `53ac32eaa6e3` · 9 lines · SHA-256 `7d5ae652fce12dc516c311e2270905f5564a12dcba8981a7e04e3e29f2aba8a3`

```
$ bash lambdas/checks.sh lambdas/summary

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
== lambdas/summary

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
............................................................             [100%]
60 passed in 0.19s
```
<!-- /evidence E1 -->

Ticket #86, S2: the tests as they end on the head's `kpi.py`, in the copy `/tmp/aiops-86-r1/before/` of the head's tree (the code fingerprint is the worktree's, not the copy's): the five new cases that the head gets wrong fail.

<!-- evidence E2 -->
**E2: exit 0** · 2026-12-30 13:32:16 UTC · 0 s · commit `deba315dad07` · code `285749c5bbe9` · 4 lines · SHA-256 `4c6debf4ef46c2bc8530c6abdd9507477d905d665ab19441b8f4e04a19000071`

```
$ sha256sum /tmp/aiops-86-r1/before/lambdas/summary/sumo_summary/kpi.py && git show HEAD:lambdas/summary/sumo_summary/kpi.py | sha256sum && sha256sum /tmp/aiops-86-r1/before/lambdas/summary/tests/test_kpi.py lambdas/summary/tests/test_kpi.py
8e1159816f605faabf6fd64e95a7087a34d1fd67685928945be5e9027131ca17  /tmp/aiops-86-r1/before/lambdas/summary/sumo_summary/kpi.py
8e1159816f605faabf6fd64e95a7087a34d1fd67685928945be5e9027131ca17  -
424690bd5d894679b94f3ab46a02db83ff565835ff3d3bc1a04a12ee4cf92b3d  /tmp/aiops-86-r1/before/lambdas/summary/tests/test_kpi.py
424690bd5d894679b94f3ab46a02db83ff565835ff3d3bc1a04a12ee4cf92b3d  lambdas/summary/tests/test_kpi.py
```
<!-- /evidence E2 -->

<!-- evidence E3 -->
**E3: exit 1** · 2026-12-30 13:32:22 UTC · 10 s · commit `deba315dad07` · code `285749c5bbe9` · 707 lines, the last 60 shown · SHA-256 `b02d5949895405fe20932ce0ff594301c2cae6c079baae8a8f67ba570719bce4`

```
$ cd /tmp/aiops-86-r1/before && bash lambdas/checks.sh lambdas/summary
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
>       assert [(c.condition, set(c.plans), len(c.plans)) for c in pairs] == [("dry", {h4.plan_id, h6.plan_id}, 2)]
E       AssertionError: assert [] == [('dry', {'08...d968b9f'}, 2)]
E
E         Right contains one more item: ('dry', {'089c958a5e81', 'ae777d968b9f'}, 2)
E         Use -v to get more diff

lambdas/summary/tests/test_kpi.py:808: AssertionError
=========================== short test summary info ============================
FAILED lambdas/summary/tests/test_kpi.py::test_the_gap_and_the_wider_spread_are_compared_as_the_statistics_are_printed[waiting 0.1, 0.2, 0.3 against 0.4: listed]
FAILED lambdas/summary/tests/test_kpi.py::test_the_gap_and_the_wider_spread_are_compared_as_the_statistics_are_printed[extra delay 0.1, 0.2, 0.3 against 0.4: listed]
FAILED lambdas/summary/tests/test_kpi.py::test_the_gap_and_the_wider_spread_are_compared_as_the_statistics_are_printed[waiting 0.4 against 0.1, 0.2, 0.3 (plans swapped): listed]
FAILED lambdas/summary/tests/test_kpi.py::test_the_gap_and_the_wider_spread_are_compared_as_the_statistics_are_printed[extra delay 0.4 against 0.1, 0.2, 0.3 (plans swapped): listed]
FAILED lambdas/summary/tests/test_kpi.py::test_the_gap_and_the_wider_spread_are_compared_as_the_statistics_are_printed[extra delay -0.3, -0.2, -0.1 against -0.4: listed]
5 failed, 71 passed in 0.39s
```
<!-- /evidence E3 -->

Ticket #86, S3: the new cases can fail, in copies of the tree as it ends under `/tmp/aiops-86-r1/` (the code fingerprint is the worktree's, not the copy's): `c0` unchanged, the control, then `c1` to `c4`, each with the one changed line of `kpi.py` that the `diff` before its run shows.

<!-- evidence E4 -->
**E4: exit 0** · 2026-12-30 13:33:51 UTC · 0 s · commit `deba315dad07` · code `285749c5bbe9` · 4 lines · SHA-256 `3208b0670b36ec3a127747b35cd06c40f4cf1cdfe612e8a3fa4d83bce7d09a9c`

```
$ sha256sum lambdas/summary/sumo_summary/kpi.py /tmp/aiops-86-r1/c0/lambdas/summary/sumo_summary/kpi.py lambdas/summary/tests/test_kpi.py /tmp/aiops-86-r1/c0/lambdas/summary/tests/test_kpi.py
dbc5d82d6f84f47ec64c3ae9f9b572b63dd965c99e435eeca7a8026bbb0e67ec  lambdas/summary/sumo_summary/kpi.py
dbc5d82d6f84f47ec64c3ae9f9b572b63dd965c99e435eeca7a8026bbb0e67ec  /tmp/aiops-86-r1/c0/lambdas/summary/sumo_summary/kpi.py
424690bd5d894679b94f3ab46a02db83ff565835ff3d3bc1a04a12ee4cf92b3d  lambdas/summary/tests/test_kpi.py
424690bd5d894679b94f3ab46a02db83ff565835ff3d3bc1a04a12ee4cf92b3d  /tmp/aiops-86-r1/c0/lambdas/summary/tests/test_kpi.py
```
<!-- /evidence E4 -->

<!-- evidence E5 -->
**E5: exit 0** · 2026-12-30 13:33:58 UTC · 10 s · commit `deba315dad07` · code `285749c5bbe9` · 10 lines · SHA-256 `457f598b7e540bb70db84e4845ca78c042d6ca035c4f44caef94c2390d4bbc47`

```
$ cd /tmp/aiops-86-r1/c0 && bash lambdas/checks.sh lambdas/summary

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
== lambdas/summary

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
........................................................................ [ 94%]
....                                                                     [100%]
76 passed in 0.31s
```
<!-- /evidence E5 -->

<!-- evidence E6 -->
**E6: exit 1** · 2026-12-30 13:34:14 UTC · 0 s · commit `deba315dad07` · code `285749c5bbe9` · 4 lines · SHA-256 `edf48db049867dadbf9537a472d06a418623d6c09077f82156d522ad490fc7b1`

```
$ diff lambdas/summary/sumo_summary/kpi.py /tmp/aiops-86-r1/c1/lambdas/summary/sumo_summary/kpi.py
299c299
<                     if abs(median_a - median_b) <= max(spread_a, spread_b):
---
>                     if abs(median_a - median_b) < max(spread_a, spread_b):
```
<!-- /evidence E6 -->

<!-- evidence E7 -->
**E7: exit 1** · 2026-12-30 13:34:20 UTC · 11 s · commit `deba315dad07` · code `285749c5bbe9` · 1305 lines, the last 60 shown · SHA-256 `d58050f5ade1136e84531b691439f6755ff451b65e9fc25bc6c6d3e02f7e880b`

```
$ cd /tmp/aiops-86-r1/c1 && bash lambdas/checks.sh lambdas/summary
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
>       assert [(c.condition, set(c.plans), len(c.plans)) for c in pairs] == [("dry", {h4.plan_id, h6.plan_id}, 2)]
E       AssertionError: assert [] == [('dry', {'08...d968b9f'}, 2)]
E
E         Right contains one more item: ('dry', {'089c958a5e81', 'ae777d968b9f'}, 2)
E         Use -v to get more diff

lambdas/summary/tests/test_kpi.py:808: AssertionError
=========================== short test summary info ============================
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_plans_cannot_be_told_apart_while_the_gap_is_within_the_wider_spread[equal]
FAILED lambdas/summary/tests/test_kpi.py::test_the_gap_and_the_wider_spread_are_compared_as_the_statistics_are_printed[waiting 0.1, 0.2, 0.3 against 0.4: listed]
FAILED lambdas/summary/tests/test_kpi.py::test_the_gap_and_the_wider_spread_are_compared_as_the_statistics_are_printed[extra delay 0.1, 0.2, 0.3 against 0.4: listed]
FAILED lambdas/summary/tests/test_kpi.py::test_the_gap_and_the_wider_spread_are_compared_as_the_statistics_are_printed[waiting 0.4 against 0.1, 0.2, 0.3 (plans swapped): listed]
FAILED lambdas/summary/tests/test_kpi.py::test_the_gap_and_the_wider_spread_are_compared_as_the_statistics_are_printed[extra delay 0.4 against 0.1, 0.2, 0.3 (plans swapped): listed]
FAILED lambdas/summary/tests/test_kpi.py::test_the_gap_and_the_wider_spread_are_compared_as_the_statistics_are_printed[median duration 300.1, 300.2, 300.3 against 300.4: listed]
FAILED lambdas/summary/tests/test_kpi.py::test_the_gap_and_the_wider_spread_are_compared_as_the_statistics_are_printed[extra delay 300.1, 300.2, 300.3 against 300.4: listed]
FAILED lambdas/summary/tests/test_kpi.py::test_the_gap_and_the_wider_spread_are_compared_as_the_statistics_are_printed[median duration 300.4 against 300.1, 300.2, 300.3 (plans swapped): listed]
FAILED lambdas/summary/tests/test_kpi.py::test_the_gap_and_the_wider_spread_are_compared_as_the_statistics_are_printed[extra delay 300.4 against 300.1, 300.2, 300.3 (plans swapped): listed]
FAILED lambdas/summary/tests/test_kpi.py::test_the_gap_and_the_wider_spread_are_compared_as_the_statistics_are_printed[extra delay -0.3, -0.2, -0.1 against -0.4: listed]
10 failed, 66 passed in 0.46s
```
<!-- /evidence E7 -->

<!-- evidence E8 -->
**E8: exit 1** · 2026-12-30 13:34:37 UTC · 0 s · commit `deba315dad07` · code `285749c5bbe9` · 4 lines · SHA-256 `9d9028b3e4718585b6aa3f8724951f0a70fa22f28f7dd8b0be2ef03520b8901d`

```
$ diff lambdas/summary/sumo_summary/kpi.py /tmp/aiops-86-r1/c2/lambdas/summary/sumo_summary/kpi.py
299c299
<                     if abs(median_a - median_b) <= max(spread_a, spread_b):
---
>                     if abs(median_a - median_b) <= max(spread_a, spread_b) + Decimal("0.01"):
```
<!-- /evidence E8 -->

<!-- evidence E9 -->
**E9: exit 1** · 2026-12-30 13:34:42 UTC · 11 s · commit `deba315dad07` · code `285749c5bbe9` · 692 lines, the last 60 shown · SHA-256 `aa9a5da66785d7a8135dcbbfda7d4544b41a9f1b64f59957ca359a87263103af`

```
$ cd /tmp/aiops-86-r1/c2 && bash lambdas/checks.sh lambdas/summary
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
>           assert pairs == []
E           AssertionError: assert [CannotTellAp...777d968b9f'])] == []
E
E             Left contains one more item: CannotTellApart(kpi='extra_delay_s', condition='dry', plans=['089c958a5e81', 'ae777d968b9f'])
E             Use -v to get more diff

lambdas/summary/tests/test_kpi.py:805: AssertionError
=========================== short test summary info ============================
FAILED lambdas/summary/tests/test_kpi.py::test_the_gap_and_the_wider_spread_are_compared_as_the_statistics_are_printed[waiting 0.1, 0.2, 0.3 against 0.41: not listed]
FAILED lambdas/summary/tests/test_kpi.py::test_the_gap_and_the_wider_spread_are_compared_as_the_statistics_are_printed[extra delay 0.1, 0.2, 0.3 against 0.41: not listed]
FAILED lambdas/summary/tests/test_kpi.py::test_the_gap_and_the_wider_spread_are_compared_as_the_statistics_are_printed[median duration 300.1, 300.2, 300.3 against 300.41: not listed]
FAILED lambdas/summary/tests/test_kpi.py::test_the_gap_and_the_wider_spread_are_compared_as_the_statistics_are_printed[extra delay 300.1, 300.2, 300.3 against 300.41: not listed]
FAILED lambdas/summary/tests/test_kpi.py::test_the_gap_and_the_wider_spread_are_compared_as_the_statistics_are_printed[extra delay -0.41 against -0.3, -0.2, -0.1 (plans swapped): not listed]
5 failed, 71 passed in 0.39s
```
<!-- /evidence E9 -->

<!-- evidence E10 -->
**E10: exit 1** · 2026-12-30 13:34:59 UTC · 0 s · commit `deba315dad07` · code `285749c5bbe9` · 4 lines · SHA-256 `b4e5d679d10825fd1eaa47d000a11ff2831d85570898e27302c6d7e863ae9117`

```
$ diff lambdas/summary/sumo_summary/kpi.py /tmp/aiops-86-r1/c3/lambdas/summary/sumo_summary/kpi.py
299c299
<                     if abs(median_a - median_b) <= max(spread_a, spread_b):
---
>                     if abs(median_a - median_b) <= min(spread_a, spread_b):
```
<!-- /evidence E10 -->

<!-- evidence E11 -->
**E11: exit 1** · 2026-12-30 13:35:06 UTC · 10 s · commit `deba315dad07` · code `285749c5bbe9` · 1694 lines, the last 60 shown · SHA-256 `d8ed7370b02d68308f9822b0469166f5ecec6ab22e99893ada9d4d60b62df680`

```
$ cd /tmp/aiops-86-r1/c3 && bash lambdas/checks.sh lambdas/summary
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
>       assert [(c.condition, set(c.plans), len(c.plans)) for c in pairs] == [("dry", {h4.plan_id, h6.plan_id}, 2)]
E       AssertionError: assert [] == [('dry', {'08...d968b9f'}, 2)]
E
E         Right contains one more item: ('dry', {'089c958a5e81', 'ae777d968b9f'}, 2)
E         Use -v to get more diff

lambdas/summary/tests/test_kpi.py:808: AssertionError
=========================== short test summary info ============================
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_plans_cannot_be_told_apart_while_the_gap_is_within_the_wider_spread[below]
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_plans_cannot_be_told_apart_while_the_gap_is_within_the_wider_spread[equal]
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_plans_cannot_be_told_apart_while_the_gap_is_within_the_wider_spread[mirrored]
FAILED lambdas/summary/tests/test_kpi.py::test_a_delivery_kpi_of_zero_is_a_value_in_the_statistics_the_worst_case_and_the_comparison
FAILED lambdas/summary/tests/test_kpi.py::test_the_gap_and_the_wider_spread_are_compared_as_the_statistics_are_printed[waiting 0.1, 0.2, 0.3 against 0.4: listed]
FAILED lambdas/summary/tests/test_kpi.py::test_the_gap_and_the_wider_spread_are_compared_as_the_statistics_are_printed[extra delay 0.1, 0.2, 0.3 against 0.4: listed]
FAILED lambdas/summary/tests/test_kpi.py::test_the_gap_and_the_wider_spread_are_compared_as_the_statistics_are_printed[waiting 0.4 against 0.1, 0.2, 0.3 (plans swapped): listed]
FAILED lambdas/summary/tests/test_kpi.py::test_the_gap_and_the_wider_spread_are_compared_as_the_statistics_are_printed[extra delay 0.4 against 0.1, 0.2, 0.3 (plans swapped): listed]
FAILED lambdas/summary/tests/test_kpi.py::test_the_gap_and_the_wider_spread_are_compared_as_the_statistics_are_printed[median duration 300.1, 300.2, 300.3 against 300.4: listed]
FAILED lambdas/summary/tests/test_kpi.py::test_the_gap_and_the_wider_spread_are_compared_as_the_statistics_are_printed[extra delay 300.1, 300.2, 300.3 against 300.4: listed]
FAILED lambdas/summary/tests/test_kpi.py::test_the_gap_and_the_wider_spread_are_compared_as_the_statistics_are_printed[median duration 300.4 against 300.1, 300.2, 300.3 (plans swapped): listed]
FAILED lambdas/summary/tests/test_kpi.py::test_the_gap_and_the_wider_spread_are_compared_as_the_statistics_are_printed[extra delay 300.4 against 300.1, 300.2, 300.3 (plans swapped): listed]
FAILED lambdas/summary/tests/test_kpi.py::test_the_gap_and_the_wider_spread_are_compared_as_the_statistics_are_printed[waiting 0.1, 0.2, 0.3 against 0.39: listed]
FAILED lambdas/summary/tests/test_kpi.py::test_the_gap_and_the_wider_spread_are_compared_as_the_statistics_are_printed[extra delay 0.1, 0.2, 0.3 against 0.39: listed]
FAILED lambdas/summary/tests/test_kpi.py::test_the_gap_and_the_wider_spread_are_compared_as_the_statistics_are_printed[extra delay -0.3, -0.2, -0.1 against -0.4: listed]
15 failed, 61 passed in 0.53s
```
<!-- /evidence E11 -->

<!-- evidence E12 -->
**E12: exit 1** · 2026-12-30 13:35:24 UTC · 0 s · commit `deba315dad07` · code `285749c5bbe9` · 4 lines · SHA-256 `52f306bc1ff5a7752cb2f9894eab9e2e02df1261d7e5a290f2c923adc62c4520`

```
$ diff lambdas/summary/sumo_summary/kpi.py /tmp/aiops-86-r1/c4/lambdas/summary/sumo_summary/kpi.py
300c300
<                         out.append(CannotTellApart(kpi=name, condition=condition, plans=[a, b]))
---
>                         out.append(CannotTellApart(kpi=name, condition=condition, plans=[b, a]))
```
<!-- /evidence E12 -->

<!-- evidence E13 -->
**E13: exit 1** · 2026-12-30 13:35:31 UTC · 10 s · commit `deba315dad07` · code `285749c5bbe9` · 1563 lines, the last 60 shown · SHA-256 `b3da2cdcdd1a88d45b08c9012f64ccccd5f70f21ba362d2895deec6fedea504e`

```
$ cd /tmp/aiops-86-r1/c4 && bash lambdas/checks.sh lambdas/summary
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
>       assert (first > second) is first_higher
E       assert (-0.4 > -0.2) is True

lambdas/summary/tests/test_kpi.py:813: AssertionError
=========================== short test summary info ============================
FAILED lambdas/summary/tests/test_kpi.py::test_the_gap_and_the_wider_spread_are_compared_as_the_statistics_are_printed[waiting 0.1, 0.2, 0.3 against 0.4: listed]
FAILED lambdas/summary/tests/test_kpi.py::test_the_gap_and_the_wider_spread_are_compared_as_the_statistics_are_printed[extra delay 0.1, 0.2, 0.3 against 0.4: listed]
FAILED lambdas/summary/tests/test_kpi.py::test_the_gap_and_the_wider_spread_are_compared_as_the_statistics_are_printed[waiting 0.4 against 0.1, 0.2, 0.3 (plans swapped): listed]
FAILED lambdas/summary/tests/test_kpi.py::test_the_gap_and_the_wider_spread_are_compared_as_the_statistics_are_printed[extra delay 0.4 against 0.1, 0.2, 0.3 (plans swapped): listed]
FAILED lambdas/summary/tests/test_kpi.py::test_the_gap_and_the_wider_spread_are_compared_as_the_statistics_are_printed[median duration 300.1, 300.2, 300.3 against 300.4: listed]
FAILED lambdas/summary/tests/test_kpi.py::test_the_gap_and_the_wider_spread_are_compared_as_the_statistics_are_printed[extra delay 300.1, 300.2, 300.3 against 300.4: listed]
FAILED lambdas/summary/tests/test_kpi.py::test_the_gap_and_the_wider_spread_are_compared_as_the_statistics_are_printed[median duration 300.4 against 300.1, 300.2, 300.3 (plans swapped): listed]
FAILED lambdas/summary/tests/test_kpi.py::test_the_gap_and_the_wider_spread_are_compared_as_the_statistics_are_printed[extra delay 300.4 against 300.1, 300.2, 300.3 (plans swapped): listed]
FAILED lambdas/summary/tests/test_kpi.py::test_the_gap_and_the_wider_spread_are_compared_as_the_statistics_are_printed[waiting 0.1, 0.2, 0.3 against 0.39: listed]
FAILED lambdas/summary/tests/test_kpi.py::test_the_gap_and_the_wider_spread_are_compared_as_the_statistics_are_printed[extra delay 0.1, 0.2, 0.3 against 0.39: listed]
FAILED lambdas/summary/tests/test_kpi.py::test_the_gap_and_the_wider_spread_are_compared_as_the_statistics_are_printed[extra delay -0.3, -0.2, -0.1 against -0.4: listed]
11 failed, 65 passed in 0.48s
```
<!-- /evidence E13 -->

Ticket #86, the trial of verification 7, overtaken by S4's last entry: block 38-12's script `h_measure.py`, unchanged (the entry shows its hash), on the code as it ends.

<!-- evidence E14 -->
**E14: exit 0** · 2026-12-30 13:36:18 UTC · 10 s · commit `deba315dad07` · code `285749c5bbe9` · 16 lines · SHA-256 `0272446041ff767dc0e36515121651bcf50d28e6106a7108aff2617445edb661`

```
$ docker run --memory 2g --rm --platform linux/amd64 -e PYTHONPYCACHEPREFIX=/tmp/pycache -v simkit-pip-cache:/root/.cache/pip -v /home/ubuntu/.aiops/worktrees/m5b-fix-2:/w -v /tmp/aiops-86-r1/measure:/scratch:ro -w /w python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016 sh -c "set -e; pip install -q --root-user-action=ignore -e sim[dev]; pip install -q --root-user-action=ignore -e lambdas/summary[dev]; sha256sum lambdas/summary/sumo_summary/kpi.py /scratch/h_measure.py; python /scratch/h_measure.py" | grep -e sumo_summary/kpi.py -e h_measure.py -e "^H1" -e "as written" -e "listed in"

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
dbc5d82d6f84f47ec64c3ae9f9b572b63dd965c99e435eeca7a8026bbb0e67ec  lambdas/summary/sumo_summary/kpi.py
5b69873e395b9668f7f6a739f28f6fa33e9a8a95d42f9931a2846e8246310734  /scratch/h_measure.py
H1 (a) small values: delivery_waiting_s
  as written, in decimal: gap 0.2, wider spread 0.2, gap not larger than the wider spread: True
  listed in cannot_tell_apart under delivery_waiting_s: yes (entries under that KPI: 1)
H1 (b) the same shape at a realistic size: delivery_median_duration_s
  as written, in decimal: gap 0.2, wider spread 0.2, gap not larger than the wider spread: True
  listed in cannot_tell_apart under delivery_median_duration_s: yes (entries under that KPI: 1)
  median before rounding: 10.015; as written, in decimal: 10.015
  median before rounding: 410.015; as written, in decimal: 410.015
```
<!-- /evidence E14 -->

Ticket #86, S4: the brief's seven verification commands, in its order, on the code as it ends.

<!-- evidence E15 -->
**E15: exit 0** · 2026-12-30 14:03:50 UTC · 0 s · commit `deba315dad07` · code `285749c5bbe9` · 2 lines · SHA-256 `c5dd4097fc17191637cccba3196d149b10bfc7f6f4da9c8da607903b4fa9cdd9`

```
$ git rev-parse HEAD origin/main
deba315dad070cdc5824e9d1de0b4bda145789fc
deba315dad070cdc5824e9d1de0b4bda145789fc
```
<!-- /evidence E15 -->

<!-- evidence E16 -->
**E16: exit 0** · 2026-12-30 14:03:54 UTC · 0 s · commit `deba315dad07` · code `285749c5bbe9` · 4 lines · SHA-256 `84cd6c29b5134739304e14c4afde1b613a7d4c8540d5145d5ae15e2a3ab431e7`

```
$ git status --short --untracked-files=all
 M docs/50-implementations/m5b-personas-deliveries.md
 M lambdas/summary/sumo_summary/kpi.py
 M lambdas/summary/tests/test_kpi.py
?? docs/60-evidence/aiops-m5b-fix-2.md
```
<!-- /evidence E16 -->

<!-- evidence E17 -->
**E17: exit 0** · 2026-12-30 14:03:59 UTC · 0 s · commit `deba315dad07` · code `285749c5bbe9` · no output · SHA-256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`

```
$ git diff --check
```
<!-- /evidence E17 -->

<!-- evidence E18 -->
**E18: exit 0** · 2026-12-30 14:04:10 UTC · 11 s · commit `deba315dad07` · code `285749c5bbe9` · 10 lines · SHA-256 `d54feaa10f223b2b7a650bb283dd562aedc4991c2bcc9d9d2a83f0dc830d29b3`

```
$ bash lambdas/checks.sh lambdas/summary

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
== lambdas/summary

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
........................................................................ [ 94%]
....                                                                     [100%]
76 passed in 0.23s
```
<!-- /evidence E18 -->

<!-- evidence E19 -->
**E19: exit 0** · 2026-12-30 14:04:27 UTC · 16 s · commit `deba315dad07` · code `285749c5bbe9` · 22 lines, the last 20 shown · SHA-256 `dcfa436b768aa8a97576ec79ca036ad794bdbdbaa8c26b85d0a267b55746b7a0`

```
$ bash lambdas/checks.sh lambdas/expand lambdas/summary cli
[notice] To update, run: pip install --upgrade pip
== lambdas/expand

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
..............................                                           [100%]
30 passed in 0.17s
== lambdas/summary

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
........................................................................ [ 94%]
....                                                                     [100%]
76 passed in 0.23s
== cli

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
.............................................                            [100%]
45 passed in 0.76s
```
<!-- /evidence E19 -->

<!-- evidence E20 -->
**E20: exit 0** · 2026-12-30 14:04:48 UTC · 0 s · commit `deba315dad07` · code `285749c5bbe9` · 3 lines · SHA-256 `597f05cdd20fd402941ed7b69c62f67f08438cac8285206f7b4a1b0274bd5ad6`

```
$ git diff --numstat
65	2	docs/50-implementations/m5b-personas-deliveries.md
20	10	lambdas/summary/sumo_summary/kpi.py
186	0	lambdas/summary/tests/test_kpi.py
```
<!-- /evidence E20 -->

<!-- evidence E21 -->
**E21: exit 0** · 2026-12-30 14:05:01 UTC · 9 s · commit `deba315dad07` · code `285749c5bbe9` · 16 lines · SHA-256 `0272446041ff767dc0e36515121651bcf50d28e6106a7108aff2617445edb661`

```
$ docker run --memory 2g --rm --platform linux/amd64 -e PYTHONPYCACHEPREFIX=/tmp/pycache -v simkit-pip-cache:/root/.cache/pip -v /home/ubuntu/.aiops/worktrees/m5b-fix-2:/w -v /tmp/aiops-86-r1/measure:/scratch:ro -w /w python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016 sh -c "set -e; pip install -q --root-user-action=ignore -e sim[dev]; pip install -q --root-user-action=ignore -e lambdas/summary[dev]; sha256sum lambdas/summary/sumo_summary/kpi.py /scratch/h_measure.py; python /scratch/h_measure.py" | grep -e sumo_summary/kpi.py -e h_measure.py -e "^H1" -e "as written" -e "listed in"

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
dbc5d82d6f84f47ec64c3ae9f9b572b63dd965c99e435eeca7a8026bbb0e67ec  lambdas/summary/sumo_summary/kpi.py
5b69873e395b9668f7f6a739f28f6fa33e9a8a95d42f9931a2846e8246310734  /scratch/h_measure.py
H1 (a) small values: delivery_waiting_s
  as written, in decimal: gap 0.2, wider spread 0.2, gap not larger than the wider spread: True
  listed in cannot_tell_apart under delivery_waiting_s: yes (entries under that KPI: 1)
H1 (b) the same shape at a realistic size: delivery_median_duration_s
  as written, in decimal: gap 0.2, wider spread 0.2, gap not larger than the wider spread: True
  listed in cannot_tell_apart under delivery_median_duration_s: yes (entries under that KPI: 1)
  median before rounding: 10.015; as written, in decimal: 10.015
  median before rounding: 410.015; as written, in decimal: 410.015
```
<!-- /evidence E21 -->
