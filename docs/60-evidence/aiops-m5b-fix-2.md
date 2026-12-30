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

Ticket #87, S1: the summary package's tests at the batch's head (`38fc5834c28b`), before any change of this ticket.

<!-- evidence E22 -->
**E22: exit 0** · 2026-12-30 15:39:50 UTC · 10 s · commit `38fc5834c28b` · code `2bb3157d6dec` · 10 lines · SHA-256 `d54feaa10f223b2b7a650bb283dd562aedc4991c2bcc9d9d2a83f0dc830d29b3`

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
<!-- /evidence E22 -->

Ticket #87, S2: the new cases can fail, in copies of the tree as it ends under `/tmp/aiops-87-r1/`. An entry whose command starts `cd /tmp/aiops-87-r1/` ran on that copy of the tree, whatever its code fingerprint says: the fingerprint is the worktree's. `c0` is unchanged, the control; `m1` to `m7` each have the one changed place of `kpi.py` that the `diff` before the run shows.

<!-- evidence E23 -->
**E23: exit 0** · 2026-12-30 15:46:57 UTC · 0 s · commit `38fc5834c28b` · code `b916d623a24e` · 4 lines · SHA-256 `bbb41ee1b3d56a82de248e075bcb919f74aa930298a57957b867153850333c3e`

```
$ sha256sum lambdas/summary/sumo_summary/kpi.py /tmp/aiops-87-r1/c0/lambdas/summary/sumo_summary/kpi.py lambdas/summary/tests/test_kpi.py /tmp/aiops-87-r1/c0/lambdas/summary/tests/test_kpi.py
dbc5d82d6f84f47ec64c3ae9f9b572b63dd965c99e435eeca7a8026bbb0e67ec  lambdas/summary/sumo_summary/kpi.py
dbc5d82d6f84f47ec64c3ae9f9b572b63dd965c99e435eeca7a8026bbb0e67ec  /tmp/aiops-87-r1/c0/lambdas/summary/sumo_summary/kpi.py
af39715848f770d14c7b53d22666d199f6755146d1ee4546fa9cfdfef272bf00  lambdas/summary/tests/test_kpi.py
af39715848f770d14c7b53d22666d199f6755146d1ee4546fa9cfdfef272bf00  /tmp/aiops-87-r1/c0/lambdas/summary/tests/test_kpi.py
```
<!-- /evidence E23 -->

<!-- evidence E24 -->
**E24: exit 0** · 2026-12-30 15:46:57 UTC · 10 s · commit `38fc5834c28b` · code `b916d623a24e` · 10 lines · SHA-256 `a602c3b48940fdb37abbde5db2323e7c420d892b7eacf72134ae6b30445210f8`

```
$ cd /tmp/aiops-87-r1/c0 && bash lambdas/checks.sh lambdas/summary

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
== lambdas/summary

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
........................................................................ [ 85%]
............                                                             [100%]
84 passed in 0.34s
```
<!-- /evidence E24 -->

<!-- evidence E25 -->
**E25: exit 1** · 2026-12-30 15:47:17 UTC · 0 s · commit `38fc5834c28b` · code `b916d623a24e` · 4 lines · SHA-256 `f0d112d9da95761dbb36cb5f2f2199b2b4b0b918f62e163f28106da9d5e4ccff`

```
$ diff lambdas/summary/sumo_summary/kpi.py /tmp/aiops-87-r1/m1/lambdas/summary/sumo_summary/kpi.py
258c258
<             values = [r.kpi[name] for r in valid if r.kpi[name] is not None]
---
>             values = [r.kpi[name] for r in valid if r.kpi[name] is not None and not r.no_baseline]
```
<!-- /evidence E25 -->

<!-- evidence E26 -->
**E26: exit 1** · 2026-12-30 15:47:17 UTC · 10 s · commit `38fc5834c28b` · code `b916d623a24e` · 54 lines · SHA-256 `c210d716d79c04fac8f636175dc3c97356f27cdb3082a60663d5e63af8673b5f`

```
$ cd /tmp/aiops-87-r1/m1 && bash lambdas/checks.sh lambdas/summary

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
== lambdas/summary

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
..................................................................F..... [ 85%]
............                                                             [100%]
=================================== FAILURES ===================================
_ test_a_delivery_run_with_no_valid_baseline_counts_in_each_delivery_statistic_and_not_in_the_extra_delay _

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
>       assert _median_min_max(h4, "delivery_median_duration_s") == (412, 371, 447)
E       assert (429.5, 412.0, 447.0) == (412, 371, 447)
E
E         At index 0 diff: 429.5 != 412
E         Use -v to get more diff

lambdas/summary/tests/test_kpi.py:887: AssertionError
=========================== short test summary info ============================
FAILED lambdas/summary/tests/test_kpi.py::test_a_delivery_run_with_no_valid_baseline_counts_in_each_delivery_statistic_and_not_in_the_extra_delay
1 failed, 83 passed in 0.36s
```
<!-- /evidence E26 -->

<!-- evidence E27 -->
**E27: exit 1** · 2026-12-30 15:47:27 UTC · 0 s · commit `38fc5834c28b` · code `b916d623a24e` · 4 lines · SHA-256 `b62e995b6b083cec5c0e02bc83ca2254d4150c071db704d0d86884f4a7d1ba0d`

```
$ diff lambdas/summary/sumo_summary/kpi.py /tmp/aiops-87-r1/m2/lambdas/summary/sumo_summary/kpi.py
299c299
<                     if abs(median_a - median_b) <= max(spread_a, spread_b):
---
>                     if median_b - median_a <= max(spread_a, spread_b):
```
<!-- /evidence E27 -->

<!-- evidence E28 -->
**E28: exit 1** · 2026-12-30 15:47:28 UTC · 10 s · commit `38fc5834c28b` · code `b916d623a24e` · 51 lines · SHA-256 `7c3e09722837b731fbe36d2b1f8b60cfbfde361802848eba95612732ff685982`

```
$ cd /tmp/aiops-87-r1/m2 && bash lambdas/checks.sh lambdas/summary

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
== lambdas/summary

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
...................................................................F.... [ 85%]
............                                                             [100%]
=================================== FAILURES ===================================
_ test_a_gap_well_above_the_wider_spread_tells_two_plans_apart_whichever_has_the_higher_median[the first plan has the higher median] _

h4_texts = ['64', '68', '61'], h6_texts = ['25', '21', '22']
h4_stat = (64, 61, 68), h6_stat = (22, 21, 25)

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
>       assert [c for c in out.cannot_tell_apart if c.kpi == "delivery_waiting_s"] == []
E       AssertionError: assert [CannotTellAp...777d968b9f'])] == []
E
E         Left contains one more item: CannotTellApart(kpi='delivery_waiting_s', condition='dry', plans=['089c958a5e81', 'ae777d968b9f'])
E         Use -v to get more diff

lambdas/summary/tests/test_kpi.py:923: AssertionError
=========================== short test summary info ============================
FAILED lambdas/summary/tests/test_kpi.py::test_a_gap_well_above_the_wider_spread_tells_two_plans_apart_whichever_has_the_higher_median[the first plan has the higher median]
1 failed, 83 passed in 0.36s
```
<!-- /evidence E28 -->

<!-- evidence E29 -->
**E29: exit 1** · 2026-12-30 15:47:48 UTC · 0 s · commit `38fc5834c28b` · code `b916d623a24e` · 4 lines · SHA-256 `ca59a509338158f27b2fec47b6d716e61bd34fac41a2f84d7d91f19292c47619`

```
$ diff lambdas/summary/sumo_summary/kpi.py /tmp/aiops-87-r1/m3/lambdas/summary/sumo_summary/kpi.py
299c299
<                     if abs(median_a - median_b) <= max(spread_a, spread_b):
---
>                     if median_a - median_b <= max(spread_a, spread_b):
```
<!-- /evidence E29 -->

<!-- evidence E30 -->
**E30: exit 1** · 2026-12-30 15:47:48 UTC · 11 s · commit `38fc5834c28b` · code `b916d623a24e` · 923 lines, the last 60 shown · SHA-256 `7bd270389e44427e4ea0d493a4465a3aae87b726cdf393c1700639d62bb0c0e0`

```
$ cd /tmp/aiops-87-r1/m3 && bash lambdas/checks.sh lambdas/summary
        pairs = [c for c in out.cannot_tell_apart if c.kpi == name]
        if not listed:
>           assert pairs == []
E           AssertionError: assert [CannotTellAp...777d968b9f'])] == []
E
E             Left contains one more item: CannotTellApart(kpi='extra_delay_s', condition='dry', plans=['089c958a5e81', 'ae777d968b9f'])
E             Use -v to get more diff

lambdas/summary/tests/test_kpi.py:805: AssertionError
_ test_a_gap_well_above_the_wider_spread_tells_two_plans_apart_whichever_has_the_higher_median[the second plan has the higher median] _

h4_texts = ['25', '21', '22'], h6_texts = ['64', '68', '61']
h4_stat = (22, 21, 25), h6_stat = (64, 61, 68)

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
>       assert [c for c in out.cannot_tell_apart if c.kpi == "delivery_waiting_s"] == []
E       AssertionError: assert [CannotTellAp...777d968b9f'])] == []
E
E         Left contains one more item: CannotTellApart(kpi='delivery_waiting_s', condition='dry', plans=['089c958a5e81', 'ae777d968b9f'])
E         Use -v to get more diff

lambdas/summary/tests/test_kpi.py:923: AssertionError
=========================== short test summary info ============================
FAILED lambdas/summary/tests/test_kpi.py::test_plans_whose_gap_exceeds_the_wider_spread_can_be_told_apart
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_plans_cannot_be_told_apart_while_the_gap_is_within_the_wider_spread[below]
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_plans_cannot_be_told_apart_while_the_gap_is_within_the_wider_spread[equal]
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_plans_cannot_be_told_apart_while_the_gap_is_within_the_wider_spread[above]
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_plans_cannot_be_told_apart_while_the_gap_is_within_the_wider_spread[mirrored]
FAILED lambdas/summary/tests/test_kpi.py::test_the_gap_and_the_wider_spread_are_compared_as_the_statistics_are_printed[waiting 0.1, 0.2, 0.3 against 0.41: not listed]
FAILED lambdas/summary/tests/test_kpi.py::test_the_gap_and_the_wider_spread_are_compared_as_the_statistics_are_printed[extra delay 0.1, 0.2, 0.3 against 0.41: not listed]
FAILED lambdas/summary/tests/test_kpi.py::test_the_gap_and_the_wider_spread_are_compared_as_the_statistics_are_printed[median duration 300.1, 300.2, 300.3 against 300.41: not listed]
FAILED lambdas/summary/tests/test_kpi.py::test_the_gap_and_the_wider_spread_are_compared_as_the_statistics_are_printed[extra delay 300.1, 300.2, 300.3 against 300.41: not listed]
FAILED lambdas/summary/tests/test_kpi.py::test_the_gap_and_the_wider_spread_are_compared_as_the_statistics_are_printed[extra delay -0.41 against -0.3, -0.2, -0.1 (plans swapped): not listed]
FAILED lambdas/summary/tests/test_kpi.py::test_a_gap_well_above_the_wider_spread_tells_two_plans_apart_whichever_has_the_higher_median[the second plan has the higher median]
11 failed, 73 passed in 0.54s
```
<!-- /evidence E30 -->

<!-- evidence E31 -->
**E31: exit 1** · 2026-12-30 15:47:59 UTC · 0 s · commit `38fc5834c28b` · code `b916d623a24e` · 4 lines · SHA-256 `3ac4d55512783ec727ba4e890424183acc45e294ccfe467d4d37e49c3544ece8`

```
$ diff lambdas/summary/sumo_summary/kpi.py /tmp/aiops-87-r1/m4/lambdas/summary/sumo_summary/kpi.py
233c233
<     return KpiStat(median=_round(statistics.median(values)), min=_round(min(values)), max=_round(max(values)),
---
>     return KpiStat(median=statistics.median([_round(v) for v in values]), min=_round(min(values)), max=_round(max(values)),
```
<!-- /evidence E31 -->

<!-- evidence E32 -->
**E32: exit 1** · 2026-12-30 15:47:59 UTC · 10 s · commit `38fc5834c28b` · code `b916d623a24e` · 37 lines · SHA-256 `d49ee3d120f0e3799ca184702a7dd7dfd635bcd40a0d6fb3a95aff5aca0a46e3`

```
$ cd /tmp/aiops-87-r1/m4 && bash lambdas/checks.sh lambdas/summary

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
== lambdas/summary

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
.....................................................................F.. [ 85%]
............                                                             [100%]
=================================== FAILURES ===================================
_ test_the_median_of_two_runs_is_the_mean_rounded_once_and_not_the_mean_of_the_rounded_values _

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
>       assert _median_min_max(h4, "delivery_median_duration_s") == (418.31, 418.26, 418.35)
E       assert (418.305, 418.26, 418.35) == (418.31, 418.26, 418.35)
E
E         At index 0 diff: 418.305 != 418.31
E         Use -v to get more diff

lambdas/summary/tests/test_kpi.py:941: AssertionError
=========================== short test summary info ============================
FAILED lambdas/summary/tests/test_kpi.py::test_the_median_of_two_runs_is_the_mean_rounded_once_and_not_the_mean_of_the_rounded_values
1 failed, 83 passed in 0.36s
```
<!-- /evidence E32 -->

<!-- evidence E33 -->
**E33: exit 1** · 2026-12-30 15:48:09 UTC · 0 s · commit `38fc5834c28b` · code `b916d623a24e` · 4 lines · SHA-256 `6ab397101d0ada4082f02a2d2bb6971e0e72334aecbb1f7e1516581cc411f03b`

```
$ diff lambdas/summary/sumo_summary/kpi.py /tmp/aiops-87-r1/m5/lambdas/summary/sumo_summary/kpi.py
259c259
<             kpi[name] = _stat(values) if values else KpiStat.null("not computed until M5b")
---
>             kpi[name] = _stat(values) if len(values) > 1 else KpiStat.null("not computed until M5b")
```
<!-- /evidence E33 -->

<!-- evidence E34 -->
**E34: exit 1** · 2026-12-30 15:48:10 UTC · 10 s · commit `38fc5834c28b` · code `b916d623a24e` · 37 lines · SHA-256 `93806b4bc71531eecdcc7a2374b582b5a2aabcf69fb199bfa66d284f3074778a`

```
$ cd /tmp/aiops-87-r1/m5 && bash lambdas/checks.sh lambdas/summary

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
== lambdas/summary

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
......................................................................F. [ 85%]
............                                                             [100%]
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
=========================== short test summary info ============================
FAILED lambdas/summary/tests/test_kpi.py::test_one_valid_run_with_a_value_gives_that_value_as_the_median_the_minimum_and_the_maximum
1 failed, 83 passed in 0.37s
```
<!-- /evidence E34 -->

<!-- evidence E35 -->
**E35: exit 1** · 2026-12-30 15:48:29 UTC · 0 s · commit `38fc5834c28b` · code `b916d623a24e` · 4 lines · SHA-256 `0eaab8a1b5f851320f8aaf5ec10704a7ecaefddfac79887b026ad1f90d21354f`

```
$ diff lambdas/summary/sumo_summary/kpi.py /tmp/aiops-87-r1/m6/lambdas/summary/sumo_summary/kpi.py
252c252
<             kpi[name] = KpiStat.null("no valid run")
---
>             kpi[name] = KpiStat.null("not computed until M5b" if name in DELIVERY_KPIS else "no valid run")
```
<!-- /evidence E35 -->

<!-- evidence E36 -->
**E36: exit 1** · 2026-12-30 15:48:29 UTC · 10 s · commit `38fc5834c28b` · code `b916d623a24e` · 39 lines · SHA-256 `5c6e7de286dc16b3e7f58d57373171fdcef37f185cc2202dc4ff8a3bb1398683`

```
$ cd /tmp/aiops-87-r1/m6 && bash lambdas/checks.sh lambdas/summary

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
== lambdas/summary

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
.......................................................................F [ 85%]
............                                                             [100%]
=================================== FAILURES ===================================
_ test_a_delivery_plan_with_no_valid_run_gives_no_valid_run_as_the_reason_on_each_delivery_kpi _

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
>           assert h4.kpi[name].null_reason == "no valid run"
E           AssertionError: assert 'not computed until M5b' == 'no valid run'
E
E             - no valid run
E             + not computed until M5b

lambdas/summary/tests/test_kpi.py:990: AssertionError
=========================== short test summary info ============================
FAILED lambdas/summary/tests/test_kpi.py::test_a_delivery_plan_with_no_valid_run_gives_no_valid_run_as_the_reason_on_each_delivery_kpi
1 failed, 83 passed in 0.37s
```
<!-- /evidence E36 -->

<!-- evidence E37 -->
**E37: exit 1** · 2026-12-30 15:48:40 UTC · 0 s · commit `38fc5834c28b` · code `b916d623a24e` · 8 lines · SHA-256 `cb59d8a1f5e95689998acc072b3c060edabbbb319c6b486dc0eaac85042c0354`

```
$ diff lambdas/summary/sumo_summary/kpi.py /tmp/aiops-87-r1/m7/lambdas/summary/sumo_summary/kpi.py
296c296
<                 stats.append((p.plan_id, _printed(s.median), _printed(s.max) - _printed(s.min)))
---
>                 stats.append((p.plan_id, s.median, _printed(s.max) - _printed(s.min)))
299c299
<                     if abs(median_a - median_b) <= max(spread_a, spread_b):
---
>                     if _printed(abs(median_a - median_b)) <= max(spread_a, spread_b):
```
<!-- /evidence E37 -->

<!-- evidence E38 -->
**E38: exit 1** · 2026-12-30 15:48:40 UTC · 10 s · commit `38fc5834c28b` · code `b916d623a24e` · 84 lines, the last 60 shown · SHA-256 `93208a9cfaf586501a8596c82f122fc17fdc2ecef6c308fa285abb91ba55ecb6`

```
$ cd /tmp/aiops-87-r1/m7 && bash lambdas/checks.sh lambdas/summary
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
>       assert [(c.condition, set(c.plans), len(c.plans)) for c in pairs] == [("dry", {h4.plan_id, h6.plan_id}, 2)]
E       AssertionError: assert [] == [('dry', {'08...d968b9f'}, 2)]
E
E         Right contains one more item: ('dry', {'089c958a5e81', 'ae777d968b9f'}, 2)
E         Use -v to get more diff

lambdas/summary/tests/test_kpi.py:1019: AssertionError
_ test_a_pair_on_the_bound_is_listed_where_the_gap_taken_in_floats_comes_out_above_the_wider_spread[waiting 0.8 against 0.5, 0.6, 0.7 (plans swapped)] _

h4_texts = ['0.8', '0.8', '0.8'], h6_texts = ['0.5', '0.6', '0.7']
h4_stat = (0.8, 0.8, 0.8), h6_stat = (0.6, 0.5, 0.7)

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
>       assert [(c.condition, set(c.plans), len(c.plans)) for c in pairs] == [("dry", {h4.plan_id, h6.plan_id}, 2)]
E       AssertionError: assert [] == [('dry', {'08...d968b9f'}, 2)]
E
E         Right contains one more item: ('dry', {'089c958a5e81', 'ae777d968b9f'}, 2)
E         Use -v to get more diff

lambdas/summary/tests/test_kpi.py:1019: AssertionError
=========================== short test summary info ============================
FAILED lambdas/summary/tests/test_kpi.py::test_a_pair_on_the_bound_is_listed_where_the_gap_taken_in_floats_comes_out_above_the_wider_spread[waiting 0.5, 0.6, 0.7 against 0.8]
FAILED lambdas/summary/tests/test_kpi.py::test_a_pair_on_the_bound_is_listed_where_the_gap_taken_in_floats_comes_out_above_the_wider_spread[waiting 0.8 against 0.5, 0.6, 0.7 (plans swapped)]
2 failed, 82 passed in 0.38s
```
<!-- /evidence E38 -->

Ticket #87, S3: the brief's seven verification commands, in its order, on the code as it ends.

<!-- evidence E39 -->
**E39: exit 0** · 2026-12-30 15:57:22 UTC · 0 s · commit `38fc5834c28b` · code `b916d623a24e` · 2 lines · SHA-256 `cb773c383a3341e4b0de165fa7e7c79b37c85caaf4cedb85b26913a9ef161377`

```
$ git rev-parse HEAD origin/main
38fc5834c28b62c292c38d40f5ce6a18f7ca2c79
2480dd815ff47ad5fb8d855386b3c9e79a08091e
```
<!-- /evidence E39 -->

<!-- evidence E40 -->
**E40: exit 0** · 2026-12-30 15:57:27 UTC · 0 s · commit `38fc5834c28b` · code `b916d623a24e` · 3 lines · SHA-256 `760767411a944318c5e87d1a0f50226100ecc428d2dd08f496012956b1bf79c9`

```
$ git status --short --untracked-files=all
 M docs/50-implementations/m5b-personas-deliveries.md
 M docs/60-evidence/aiops-m5b-fix-2.md
 M lambdas/summary/tests/test_kpi.py
```
<!-- /evidence E40 -->

<!-- evidence E41 -->
**E41: exit 0** · 2026-12-30 15:57:32 UTC · 0 s · commit `38fc5834c28b` · code `b916d623a24e` · no output · SHA-256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`

```
$ git diff --check
```
<!-- /evidence E41 -->

<!-- evidence E42 -->
**E42: exit 0** · 2026-12-30 15:57:37 UTC · 0 s · commit `38fc5834c28b` · code `b916d623a24e` · no output · SHA-256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`

```
$ git diff --stat HEAD -- lambdas/summary/sumo_summary lambdas/summary/tests/conftest.py
```
<!-- /evidence E42 -->

<!-- evidence E43 -->
**E43: exit 0** · 2026-12-30 15:57:42 UTC · 10 s · commit `38fc5834c28b` · code `b916d623a24e` · 10 lines · SHA-256 `196dbcd0169fd35917cbcd658eb8fce24e4cdc4d8a2be46f45751099542f2f28`

```
$ bash lambdas/checks.sh lambdas/summary

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
== lambdas/summary

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
........................................................................ [ 85%]
............                                                             [100%]
84 passed in 0.24s
```
<!-- /evidence E43 -->

<!-- evidence E44 -->
**E44: exit 0** · 2026-12-30 15:57:57 UTC · 16 s · commit `38fc5834c28b` · code `b916d623a24e` · 22 lines, the last 20 shown · SHA-256 `5f40dc32823acadc30733d5f6a480707bf2ad64a8b927885ff8a64b37437f0a8`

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
........................................................................ [ 85%]
............                                                             [100%]
84 passed in 0.25s
== cli

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
.............................................                            [100%]
45 passed in 0.77s
```
<!-- /evidence E44 -->

<!-- evidence E45 -->
**E45: exit 0** · 2026-12-30 15:58:18 UTC · 0 s · commit `38fc5834c28b` · code `b916d623a24e` · 3 lines · SHA-256 `2de31a2c103583f6e1d58ebb95e66ac30d0530363feb01f637c22ac0543bf302`

```
$ git diff --numstat
53	1	docs/50-implementations/m5b-personas-deliveries.md
619	0	docs/60-evidence/aiops-m5b-fix-2.md
206	0	lambdas/summary/tests/test_kpi.py
```
<!-- /evidence E45 -->

Batch aiops/m5b-fix-2, verify: CI's steps on the commit that is pushed. The entries from here on ran on the branch's head when they ran; they are committed after it.

<!-- evidence E46 -->
**E46: exit 0** · 2026-12-30 18:13:09 UTC · 0 s · commit `4661b72d40ed` · code `356e27aca661` · 1 line · SHA-256 `c49a97c5685268edcacc5ef269faf1ec1edfcfe233b2ff5296d76b8f0a2b9735`

```
$ git rev-parse HEAD
4661b72d40ed61e4bdb00694aa62f9b612c1a7e7
```
<!-- /evidence E46 -->

<!-- evidence E47 -->
**E47: exit 0** · 2026-12-30 18:13:13 UTC · 0 s · commit `4661b72d40ed` · code `356e27aca661` · 1 line · SHA-256 `522488a6bc7a9376b57bf3a6fb3f04a12c2f3718830a0d93ffdaa344b19516e9`

```
$ git status --short --untracked-files=all
 M docs/60-evidence/aiops-m5b-fix-2.md
```
<!-- /evidence E47 -->

<!-- evidence E48 -->
**E48: exit 0** · 2026-12-30 18:13:18 UTC · 0 s · commit `4661b72d40ed` · code `356e27aca661` · 4 lines · SHA-256 `46271b1333a14f50741b39dd4a53cbcb36e42ed377b15b51989fb6026d7d5675`

```
$ git diff --name-only origin/main...HEAD
docs/50-implementations/m5b-personas-deliveries.md
docs/60-evidence/aiops-m5b-fix-2.md
lambdas/summary/sumo_summary/kpi.py
lambdas/summary/tests/test_kpi.py
```
<!-- /evidence E48 -->

<!-- evidence E49 -->
**E49: exit 0** · 2026-12-30 18:13:22 UTC · 0 s · commit `4661b72d40ed` · code `356e27aca661` · no output · SHA-256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`

```
$ git diff --check origin/main...HEAD
```
<!-- /evidence E49 -->

<!-- evidence E50 -->
**E50: exit 0** · 2026-12-30 18:13:30 UTC · 0 s · commit `4661b72d40ed` · code `356e27aca661` · 4 lines · SHA-256 `434ef8dc1d1ed19a78651a4fbb9b8f69963173d015d57281234383141d4093e6`

```
$ git log --format="%H %P %s" origin/main..HEAD
4661b72d40ed61e4bdb00694aa62f9b612c1a7e7 167da48eb23f3afacf17234c60105711dcada923 b810970834fad2a3d0a249c139f1d0b5e13e0fa5 Merge remote-tracking branch 'origin/main' into aiops/m5b-fix-2
167da48eb23f3afacf17234c60105711dcada923 38fc5834c28b62c292c38d40f5ce6a18f7ca2c79 fix(m5b): tests pin five delivery KPI behaviours of the summary, and the gap taken in decimal (#87)
38fc5834c28b62c292c38d40f5ce6a18f7ca2c79 73b5d6073f8c92bf4d89f13ef6a346fb9b8d9564 2480dd815ff47ad5fb8d855386b3c9e79a08091e Merge remote-tracking branch 'origin/main' into aiops/m5b-fix-2
73b5d6073f8c92bf4d89f13ef6a346fb9b8d9564 deba315dad070cdc5824e9d1de0b4bda145789fc fix(m5b): "cannot tell apart" compares the gap and the wider spread as the statistics are printed (#86)
```
<!-- /evidence E50 -->

<!-- evidence E51 -->
**E51: exit 0** · 2026-12-30 18:13:36 UTC · 0 s · commit `4661b72d40ed` · code `356e27aca661` · 1 line · SHA-256 `c8978d443d0be120a51e533fa48eccb5c01321313ef62184a7136adbf12e2662`

```
$ git rev-parse --abbrev-ref HEAD
aiops/m5b-fix-2
```
<!-- /evidence E51 -->

<!-- evidence E52 -->
**E52: exit 0** · 2026-12-30 18:13:41 UTC · 0 s · commit `4661b72d40ed` · code `356e27aca661` · 3 lines · SHA-256 `71462765bfd56e0b5a18b5ee75bd7b03809d939e3c82ca66050739c83d198f1c`

```
$ sha256sum lambdas/summary/sumo_summary/kpi.py lambdas/summary/tests/test_kpi.py docs/50-implementations/m5b-personas-deliveries.md
dbc5d82d6f84f47ec64c3ae9f9b572b63dd965c99e435eeca7a8026bbb0e67ec  lambdas/summary/sumo_summary/kpi.py
af39715848f770d14c7b53d22666d199f6755146d1ee4546fa9cfdfef272bf00  lambdas/summary/tests/test_kpi.py
389649c15a03bf030a1643a5580301f48da8ec4d20c5c3b687c4963f6c1e7d1e  docs/50-implementations/m5b-personas-deliveries.md
```
<!-- /evidence E52 -->

<!-- evidence E53 -->
**E53: exit 0** · 2026-12-30 18:13:45 UTC · 68 s · commit `4661b72d40ed` · code `356e27aca661` · 21 lines, the last 20 shown · SHA-256 `161623008f8ab6cd3b0c0621e4dc3a7dd8e9942ac9d048cff32b1c1d785c6af5`

```
$ bash sim/tools/host_checks.sh
[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
All checks passed!
........................................................................ [  6%]
........................................................................ [ 12%]
........................................................................ [ 18%]
........................................................................ [ 25%]
........................................................................ [ 31%]
........................................................................ [ 37%]
........................................................................ [ 44%]
........................................................................ [ 50%]
........................................................................ [ 56%]
........................................................................ [ 62%]
........................................................................ [ 69%]
........................................................................ [ 75%]
........................................................................ [ 81%]
........................................................................ [ 88%]
........................................................................ [ 94%]
...............................................................          [100%]
1143 passed, 125 deselected in 59.78s
```
<!-- /evidence E53 -->

<!-- evidence E54 -->
**E54: exit 0** · 2026-12-30 18:15:04 UTC · 16 s · commit `4661b72d40ed` · code `356e27aca661` · 22 lines, the last 20 shown · SHA-256 `046ac7003e9afdf2a25661cb2f4ff39557c2409cd306ba2c213b6d17374e42fe`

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
........................................................................ [ 85%]
............                                                             [100%]
84 passed in 0.24s
== cli

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
.............................................                            [100%]
45 passed in 0.77s
```
<!-- /evidence E54 -->

<!-- evidence E55 -->
**E55: exit 0** · 2026-12-30 18:15:24 UTC · 33 s · commit `4661b72d40ed` · code `356e27aca661` · 437 lines, the last 20 shown · SHA-256 `50b5db6337c43beeddb4752d278562877f7e78957cf93e0d551b353b33256182`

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
<!-- /evidence E55 -->

<!-- evidence E56 -->
**E56: exit 0** · 2026-12-30 18:16:04 UTC · 141 s · commit `4661b72d40ed` · code `356e27aca661` · image `simkit:dev 20c2adcfb3cf` built · 153 lines, the last 20 shown · SHA-256 `c8924d6f346f3cf70710428993a41be2a03fd3deff179cb3e0fc08d15296fe72`

```
$ docker build -q -t simkit:dev sim && docker run --memory 8g --rm --network none simkit:dev pytest -m golden -v
PASSED                  [ 86%]
tests/golden/test_m5b.py::test_world_routes_are_sorted_and_hold_no_types PASSED [ 87%]
tests/golden/test_m5b.py::test_same_routes_in_both_worlds PASSED         [ 88%]
tests/golden/test_m5b_defaults.py::test_m5b_defaults_packaged_file_equals_the_image PASSED [ 88%]
tests/golden/test_m5b_defaults.py::test_m5b_defaults_regenerate_byte_identical PASSED [ 89%]
tests/golden/test_m5b_sumo.py::test_m5b_sumo_distribution_members_seed_and_shared_stream PASSED [ 90%]
tests/golden/test_m5b_sumo.py::test_m5b_sumo_types_defined_twice_or_not_at_all_exit_1 PASSED [ 91%]
tests/golden/test_m5b_sumo.py::test_m5b_sumo_fractional_departures_and_run_edges PASSED [ 92%]
tests/golden/test_m5b_sumo.py::test_m5b_sumo_variable_speed_signs PASSED [ 92%]
tests/golden/test_m5b_sumo.py::test_m5b_sumo_rerouter_needs_edges_and_soft_closing PASSED [ 93%]
tests/golden/test_m5b_sumo.py::test_m5b_sumo_lane_closings PASSED        [ 94%]
tests/golden/test_m5b_sumo.py::test_m5b_sumo_lane_closing_cuts_a_kerb_lane_turn PASSED [ 95%]
tests/golden/test_m5b_sumo.py::test_m5b_sumo_delivery_trips PASSED       [ 96%]
tests/golden/test_m5b_sumo.py::test_m5b_sumo_delivery_on_service_roads[delivery pedestrian bicycle--truck-True-1-is not allowed on any lane of via edge] PASSED [ 96%]
tests/golden/test_m5b_sumo.py::test_m5b_sumo_delivery_on_service_roads[delivery pedestrian bicycle--truck-False-1-has no valid route] PASSED [ 97%]
tests/golden/test_m5b_sumo.py::test_m5b_sumo_delivery_on_service_roads[delivery pedestrian bicycle--delivery-True-0-] PASSED [ 98%]
tests/golden/test_m5b_sumo.py::test_m5b_sumo_delivery_on_service_roads[-delivery pedestrian bicycle-truck-False-1-is not allowed to depart] PASSED [ 99%]
tests/golden/test_m5b_sumo.py::test_m5b_sumo_traci_from_sumo_tools PASSED [100%]

=============== 125 passed, 1143 deselected in 139.71s (0:02:19) ===============
```
<!-- /evidence E56 -->

<!-- evidence E57 -->
**E57: exit 0** · 2026-12-30 18:18:31 UTC · 2 s · commit `4661b72d40ed` · code `356e27aca661` · image `simkit:dev 20c2adcfb3cf` · 9 lines · SHA-256 `34b95bab3a1fce628ba99664f832177b9be2a759d96a5723f3765c4814169ba9`

```
$ docker run --memory 8g --rm --network none -v "$PWD/sim/tests:/s:ro" -v "$PWD/sim/tools:/t:ro" simkit:dev python /t/check_bundles.py /s/golden
net: 2 file hashes match
w1: 1 file hashes match
w1: begin 79200.0 end 80100.0; loaded 113 inserted 113 running 8 waiting 0; teleports 0; collisions 0; warnings 0
w1-overload: 1 file hashes match
w1-overload: begin 79200.0 end 80100.0; loaded 722 inserted 128 running 124 waiting 594; teleports 4; collisions 0; warnings 8
w2-dry: 1 file hashes match
w2-dry: begin 79200.0 end 80100.0; loaded 103 inserted 103 running 9 waiting 0; teleports 0; collisions 0; warnings 0
w2-storm: 1 file hashes match
w2-storm: begin 79200.0 end 80100.0; loaded 103 inserted 103 running 9 waiting 0; teleports 0; collisions 0; warnings 0
```
<!-- /evidence E57 -->

<!-- evidence E58 -->
**E58: exit 0** · 2026-12-30 18:18:42 UTC · 21 s · commit `4661b72d40ed` · code `356e27aca661` · 123 lines, the last 20 shown · SHA-256 `db651fc5aaebb7db4ee44b6eed9cd31759f9f56f9c8ae2397b7361ebd04f4c5d`

```
$ bash sim/tools/check_golden_m4.sh
PASS  twin bf4ed23afb8a stats: byte-identical Parquet
twin bf4ed23afb8a: record fields that differ: ['study_id', 'tables.edgedata.key', 'tables.gate_queue.key', 'tables.stats.key', 'tables.tripinfo.key', 'timing', 'variant.study_id']
PASS  twin bf4ed23afb8a: records differ only in study_id, variant.study_id, tables.<t>.key and timing
PASS  twin e80119dedb04 tripinfo: byte-identical Parquet
PASS  twin e80119dedb04 edgedata: byte-identical Parquet
PASS  twin e80119dedb04 gate_queue: byte-identical Parquet
PASS  twin e80119dedb04 stats: byte-identical Parquet
twin e80119dedb04: record fields that differ: ['study_id', 'tables.edgedata.key', 'tables.gate_queue.key', 'tables.stats.key', 'tables.tripinfo.key', 'timing', 'variant.study_id']
PASS  twin e80119dedb04: records differ only in study_id, variant.study_id, tables.<t>.key and timing
golden-m4 seed 1 tripinfo: {'rows': 113, 'unfinished': 8, 'null_vtype': 0, 'null_depart_delay': 0, 'null_time_loss': 0}
PASS  golden-m4 seed 1 tripinfo: 113 rows, 8 unfinished, no null vtype, depart_delay or time_loss
golden-m4-overload seed 1 tripinfo: {'rows': 128, 'unfinished': 124, 'null_vtype': 0, 'null_depart_delay': 0, 'null_time_loss': 0}
PASS  golden-m4-overload seed 1 tripinfo: 128 rows, 124 unfinished
timeLoss case blocker: depart 0.00 departDelay 0.00 duration 137.00 timeLoss 6.32
timeLoss case late: depart 64.00 departDelay 63.00 duration 85.00 timeLoss 7.72
timeLoss case free: depart 300.00 departDelay 0.00 duration 78.00 timeLoss 6.16
PASS  the held vehicle's timeLoss is well below its departDelay: timeLoss leaves out departDelay
PASS  the held vehicle loses about as much time on the road as the free one

ALL PASS
```
<!-- /evidence E58 -->

<!-- evidence E59 -->
**E59: exit 0** · 2026-12-30 18:19:08 UTC · 0 s · commit `4661b72d40ed` · code `356e27aca661` · 1 line · SHA-256 `522488a6bc7a9376b57bf3a6fb3f04a12c2f3718830a0d93ffdaa344b19516e9`

```
$ git status --short --untracked-files=all
 M docs/60-evidence/aiops-m5b-fix-2.md
```
<!-- /evidence E59 -->

<!-- evidence E60 -->
**E60: exit 0** · 2026-12-30 18:19:12 UTC · 0 s · commit `4661b72d40ed` · code `356e27aca661` · 1 line · SHA-256 `0bba9ed8e97b5a15c0a9030b0c498eba421c308214cdd0ba34d4b706fa12db09`

```
$ git diff --numstat
238	0	docs/60-evidence/aiops-m5b-fix-2.md
```
<!-- /evidence E60 -->
