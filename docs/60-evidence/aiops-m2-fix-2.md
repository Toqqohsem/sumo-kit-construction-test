# aiops-m2-fix-2: evidence (stage 60)

`ops/aiops/evidence.sh` ran every command below and wrote its entry. Do not edit an entry: `jobs.sh commit` compares each one with its record.

- **Exit code:** the command's own. A pipeline's is that of the last part that failed.
- **Code:** a fingerprint of every file outside `docs/` and `kiro-runs/`, with uncommitted changes. Two entries with the same one ran on the same code.
- **Image:** the ID that a `simkit` tag in the command had after the run, since the fingerprint does not cover images. `built` means that the command built it.
- **Output:** whole up to 20 lines, else the last 20 (60 after a failure). Colour codes and blanks at line ends are left out, and a line over 400 characters is cut. The SHA-256 is of the full log, kept on the host that ran it.

Ticket #89, S1: the files as they are at `HEAD`, before the first edit. The four entries show the tests of `sim/tests/unit/test_bundles.py`, the tests of the golden module `tests/golden/test_m2_flows.py` in the image, a copy of `sim/simkit/bundles.py` kept under `/tmp/aiops-89-r1/before/` for S4, and the whole host suite.

<!-- evidence E1 -->
**E1: exit 0** · 2026-12-30 19:43:37 UTC · 9 s · commit `b810970834fa` · code `3874fccabf42` · 8 lines · SHA-256 `495ae49de51fe4b3e6ac95642a5dad15089e88bdb4dc8594f926a47914a4ebd5`

```
$ bash sim/tools/host_checks.sh sim/tests/unit/test_bundles.py

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
All checks passed!
........................................................................ [ 33%]
........................................................................ [ 67%]
.....................................................................    [100%]
213 passed in 0.31s
```
<!-- /evidence E1 -->

<!-- evidence E2 -->
**E2: exit 0** · 2026-12-30 19:43:51 UTC · 86 s · commit `b810970834fa` · code `3874fccabf42` · image `simkit:dev 20c2adcfb3cf` built · 8 lines · SHA-256 `cd685bf1d5ce1b1ebfa8bd7c50f0afbb7e9878a2541b07c698d6dcd08574faf6`

```
$ docker build -q -t simkit:dev sim && docker run --memory 2g --rm --network none simkit:dev pytest tests/golden/test_m2_flows.py -q
DEPRECATED: The legacy builder is deprecated and will be removed in a future release.
            Install the buildx component to build images with BuildKit:
            https://docs.docker.com/go/buildx/

sha256:20c2adcfb3cfa374400e61fc7db52cc199962e9571359407b014b1a6b75c7a8a
........................................................................ [ 94%]
....                                                                     [100%]
76 passed in 84.69s (0:01:24)
```
<!-- /evidence E2 -->

<!-- evidence E3 -->
**E3: exit 0** · 2026-12-30 19:45:23 UTC · 0 s · commit `b810970834fa` · code `3874fccabf42` · 2 lines · SHA-256 `3fc028efb41d118ddfb36a9fca5f517b2f34b617b6503c6612ca2df69ab13f71`

```
$ cp sim/simkit/bundles.py /tmp/aiops-89-r1/before/bundles.py && sha256sum sim/simkit/bundles.py /tmp/aiops-89-r1/before/bundles.py
c9403886a6d7bd6f3fc61626bafdf08b683af5ac998074c229825c0795be75db  sim/simkit/bundles.py
c9403886a6d7bd6f3fc61626bafdf08b683af5ac998074c229825c0795be75db  /tmp/aiops-89-r1/before/bundles.py
```
<!-- /evidence E3 -->

<!-- evidence E4 -->
**E4: exit 0** · 2026-12-30 19:45:27 UTC · 69 s · commit `b810970834fa` · code `3874fccabf42` · 21 lines, the last 20 shown · SHA-256 `624a82594fd85454b2ac2ca417095555793105e13b0d5f8af24746240e07dcca`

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
1143 passed, 125 deselected in 60.17s (0:01:00)
```
<!-- /evidence E4 -->

Ticket #89, S2: the new golden case alone, after the edit of the golden module and before the unit pin is written. The entry shows what SUMO 1.28.0 made of the flow and what simkit returned; the unit pin is copied from its line that starts SUMO 1.28.0, flow.

<!-- evidence E5 -->
**E5: exit 0** · 2026-12-30 19:48:33 UTC · 8 s · commit `b810970834fa` · code `2d639be11bf0` · image `simkit:dev 0127467cb92f` built · 21 lines, the last 20 shown · SHA-256 `6a1e6ff36cede9eb8e20e7508db616a7b40fd4287b3d6aaca10b8eba4a7e02c3`

```
$ docker build -q -t simkit:dev sim && docker run --memory 2g --rm --network none simkit:dev pytest tests/golden/test_m2_flows.py -k hourly-quotient-on-half-rate-inexact -rA
            Install the buildx component to build images with BuildKit:
            https://docs.docker.com/go/buildx/

sha256:0127467cb92f3eaadaaba1cc0f2f9110a447e11199744d6fda0b6b8bdbc36964
============================= test session starts ==============================
platform linux -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0
rootdir: /opt/simkit
configfile: pyproject.toml
collected 77 items / 76 deselected / 1 selected

tests/golden/test_m2_flows.py .                                          [100%]

==================================== PASSES ====================================
_____ test_m2_flows_times_match_sumo[hourly-quotient-on-half-rate-inexact] _____
----------------------------- Captured stdout call -----------------------------
SUMO 1.28.0, flow 'begin="0" end="300" vehsPerHour="51.2"' from 0: 5 vehicles, due at [0.0, 70.313, 140.626, 210.939, 281.252], entered at [0.0, 71.0, 141.0, 211.0, 282.0]; it stopped by itself at 287.0
simkit: flow_times returned [0.0, 70.313, 140.626, 210.939, 281.252]; departure_stats(..., 0) returned Departures(first=0.0, last=300.0, count=1, before_begin=0)
=========================== short test summary info ============================
PASSED tests/golden/test_m2_flows.py::test_m2_flows_times_match_sumo[hourly-quotient-on-half-rate-inexact]
======================= 1 passed, 76 deselected in 0.99s =======================
```
<!-- /evidence E5 -->

Ticket #89, S3: after the last edit of the three files under `sim/`. The first entry of the group is a pre-check: the unit file on the host, an early run that a later one overtakes. The entries after it are the changed copies of `sim/simkit/bundles.py`, each one file `/tmp/aiops-89-r1/<copy>/bundles.py`: `c0` is unchanged (the passing control), `x1` takes the whole millisecond of an hourly period from the exact quotient of the float rate, and `k1` cuts the hourly period where the code rounds it (the failing control). Each of the six test runs had its copy mounted read-only over both places the image keeps `bundles.py`, whatever the code fingerprint of its entry says. The last line of each of those outputs is the path and the SHA-256 of the `bundles.py` that the tests imported.

<!-- evidence E6 -->
**E6: exit 0** · 2026-12-30 19:53:01 UTC · 8 s · commit `b810970834fa` · code `b4d05b3795c7` · 9 lines · SHA-256 `3fb8aaa7eae0bcd5833ab9d52f9943a9695a713ed5d765d39b0a0d5dfeeee3be`

```
$ bash sim/tools/host_checks.sh sim/tests/unit/test_bundles.py

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
All checks passed!
........................................................................ [ 32%]
........................................................................ [ 64%]
........................................................................ [ 97%]
......                                                                   [100%]
222 passed in 0.31s
```
<!-- /evidence E6 -->

<!-- evidence E7 -->
**E7: exit 0** · 2026-12-30 19:53:40 UTC · 0 s · commit `b810970834fa` · code `b4d05b3795c7` · 2 lines · SHA-256 `5286e01aa526a1697da4d27cbba6c42349ee8b3ca1cdb3f3943d418a402938bc`

```
$ sha256sum sim/simkit/bundles.py /tmp/aiops-89-r1/c0/bundles.py
7b5714e05c1cb1368cb2bd2dce630769c536b5baae396e71de6d8c0382794946  sim/simkit/bundles.py
7b5714e05c1cb1368cb2bd2dce630769c536b5baae396e71de6d8c0382794946  /tmp/aiops-89-r1/c0/bundles.py
```
<!-- /evidence E7 -->

<!-- evidence E8 -->
**E8: exit 1** · 2026-12-30 19:53:45 UTC · 0 s · commit `b810970834fa` · code `b4d05b3795c7` · 4 lines · SHA-256 `30c8e9d8b5f945d16f37c0eac9d9ee64a12178426da8f790bc6c631281d0850e`

```
$ diff sim/simkit/bundles.py /tmp/aiops-89-r1/x1/bundles.py
179c179
<         step = _ms(period) if period > 0 else None  # period, vehsPerHour: to whole milliseconds, by the rule of `_ms`
---
>         step = ((math.floor(__import__("fractions").Fraction(3600000) / __import__("fractions").Fraction(per_hour) + __import__("fractions").Fraction(1, 2)) if per_hour is not None and math.isfinite(period * 1000) else _ms(period)) if period > 0 else None)  # period, vehsPerHour: to whole milliseconds, by the rule of `_ms`
```
<!-- /evidence E8 -->

<!-- evidence E9 -->
**E9: exit 0** · 2026-12-30 19:53:51 UTC · 0 s · commit `b810970834fa` · code `b4d05b3795c7` · 1 line · SHA-256 `51efd1769ace71a2be1c95f5cc2fcc87cddc50eabcb1963a8e7422aaf0a76734`

```
$ sha256sum /tmp/aiops-89-r1/x1/bundles.py
a4cf31902d0be55cf4757e324ee0664c0146924e7ea4c3b244ad59de4b419428  /tmp/aiops-89-r1/x1/bundles.py
```
<!-- /evidence E9 -->

<!-- evidence E10 -->
**E10: exit 1** · 2026-12-30 19:53:56 UTC · 0 s · commit `b810970834fa` · code `b4d05b3795c7` · 4 lines · SHA-256 `e680ae41199232004fcdb708fbb8317420f746381d5f193bd851fa8be8150f36`

```
$ diff sim/simkit/bundles.py /tmp/aiops-89-r1/k1/bundles.py
179c179
<         step = _ms(period) if period > 0 else None  # period, vehsPerHour: to whole milliseconds, by the rule of `_ms`
---
>         step = (int(period * 1000) if per_hour is not None else _ms(period)) if period > 0 else None  # period, vehsPerHour: to whole milliseconds, by the rule of `_ms`
```
<!-- /evidence E10 -->

<!-- evidence E11 -->
**E11: exit 0** · 2026-12-30 19:54:01 UTC · 0 s · commit `b810970834fa` · code `b4d05b3795c7` · 1 line · SHA-256 `9961d568de3b42163866139aecc986d11016522402e78230f160543795b075bd`

```
$ sha256sum /tmp/aiops-89-r1/k1/bundles.py
63582df1f3838a87f93a88b4e971b420102384561141d265de83cf57b64efb62  /tmp/aiops-89-r1/k1/bundles.py
```
<!-- /evidence E11 -->

<!-- evidence E12 -->
**E12: exit 0** · 2026-12-30 19:54:09 UTC · 95 s · commit `b810970834fa` · code `b4d05b3795c7` · image `simkit:dev e9c7720bd7f4` built · 91 lines, the last 20 shown · SHA-256 `ab92e598092b9a74d08a9631a663929b22bbccd63b5603ba023dd3498be0653b`

```
$ docker build -q -t simkit:dev sim && docker run --memory 2g --rm --network none -v /tmp/aiops-89-r1/c0/bundles.py:/usr/local/lib/python3.12/site-packages/simkit/bundles.py:ro -v /tmp/aiops-89-r1/c0/bundles.py:/opt/simkit/simkit/bundles.py:ro simkit:dev python -c "import sys, hashlib, pathlib, pytest, simkit.bundles as b; rc = pytest.main(sys.argv[1:]); print(b.__file__, hashlib.sha256(pathlib.Path(b.__file__).read_bytes()).hexdigest()); sys.exit(rc)" tests/golden/test_m2_flows.py -vvv --tb=no
tests/golden/test_m2_flows.py::test_m2_flows_times_match_sumo[product-on-half-float-above-period-begin] PASSED [ 79%]
tests/golden/test_m2_flows.py::test_m2_flows_times_match_sumo[product-on-half-float-above-period-end] PASSED [ 80%]
tests/golden/test_m2_flows.py::test_m2_flows_times_match_sumo[product-on-half-float-above-period-period] PASSED [ 81%]
tests/golden/test_m2_flows.py::test_m2_flows_times_match_sumo[hourly-quotient-on-half-rate-inexact] PASSED [ 83%]
tests/golden/test_m2_flows.py::test_m2_flows_later_begin_drops_the_vehicles_due_before_it[number-whole-period-begin-45] PASSED [ 84%]
tests/golden/test_m2_flows.py::test_m2_flows_later_begin_drops_the_vehicles_due_before_it[number-cut-period-begin-310] PASSED [ 85%]
tests/golden/test_m2_flows.py::test_m2_flows_later_begin_drops_the_vehicles_due_before_it[period-whole-begin-45] PASSED [ 87%]
tests/golden/test_m2_flows.py::test_m2_flows_later_begin_drops_the_vehicles_due_before_it[period-whole-begin-40] PASSED [ 88%]
tests/golden/test_m2_flows.py::test_m2_flows_later_begin_drops_the_vehicles_due_before_it[period-not-dividing-begin-55] PASSED [ 89%]
tests/golden/test_m2_flows.py::test_m2_flows_later_begin_drops_the_vehicles_due_before_it[period-inexact-in-binary-begin-246] PASSED [ 90%]
tests/golden/test_m2_flows.py::test_m2_flows_later_begin_drops_the_vehicles_due_before_it[vehsPerHour-whole-period-begin-45] PASSED [ 92%]
tests/golden/test_m2_flows.py::test_m2_flows_later_begin_drops_the_vehicles_due_before_it[vehsPerHour-rounded-period-begin-600] PASSED [ 93%]
tests/golden/test_m2_flows.py::test_m2_flows_later_begin_drops_the_vehicles_due_before_it[halfway-vehsPerHour-count-in-one-hour-begin-1800] PASSED [ 94%]
tests/golden/test_m2_flows.py::test_m2_flows_later_begin_drops_the_vehicles_due_before_it[product-below-half-period-begin-period-29.999-begin-46] PASSED [ 96%]
tests/golden/test_m2_flows.py::test_m2_flows_later_begin_drops_the_vehicles_due_before_it[product-on-half-float-below-period-begin-period-29.997-begin-40] PASSED [ 97%]
tests/golden/test_m2_flows.py::test_m2_flows_without_begin_starts_at_the_simulation_begin_and_simkit_refuses_it[begin-50] PASSED [ 98%]
tests/golden/test_m2_flows.py::test_m2_flows_without_begin_starts_at_the_simulation_begin_and_simkit_refuses_it[begin-65] PASSED [100%]

======================== 77 passed in 85.62s (0:01:25) =========================
/opt/simkit/simkit/bundles.py 7b5714e05c1cb1368cb2bd2dce630769c536b5baae396e71de6d8c0382794946
```
<!-- /evidence E12 -->

<!-- evidence E13 -->
**E13: exit 0** · 2026-12-30 19:55:52 UTC · 2 s · commit `b810970834fa` · code `b4d05b3795c7` · image `simkit:dev e9c7720bd7f4` built · 236 lines, the last 20 shown · SHA-256 `57cada3db42be0faacc1d483fcbec05c15fb0617ccdc8a69a497ea457c05f7ca`

```
$ docker build -q -t simkit:dev sim && docker run --memory 2g --rm --network none -v /tmp/aiops-89-r1/c0/bundles.py:/usr/local/lib/python3.12/site-packages/simkit/bundles.py:ro -v /tmp/aiops-89-r1/c0/bundles.py:/opt/simkit/simkit/bundles.py:ro simkit:dev python -c "import sys, hashlib, pathlib, pytest, simkit.bundles as b; rc = pytest.main(sys.argv[1:]); print(b.__file__, hashlib.sha256(pathlib.Path(b.__file__).read_bytes()).hexdigest()); sys.exit(rc)" tests/unit/test_bundles.py -vvv --tb=no
tests/unit/test_bundles.py::test_flow_without_an_end_or_a_positive_period_refused[begin="10" end="nan" vehsPerHour="120"] PASSED [ 92%]
tests/unit/test_bundles.py::test_flow_without_an_end_or_a_positive_period_refused[begin="10" end="-inf" vehsPerHour="120"] PASSED [ 93%]
tests/unit/test_bundles.py::test_flow_without_an_end_or_a_positive_period_refused[begin="nan" end="110" vehsPerHour="120"] PASSED [ 93%]
tests/unit/test_bundles.py::test_departure_stats_refuses_a_flow_with_a_non_finite_begin_or_end[begin="10" end="inf" period="30"] PASSED [ 94%]
tests/unit/test_bundles.py::test_departure_stats_refuses_a_flow_with_a_non_finite_begin_or_end[begin="-inf" end="110" period="30"] PASSED [ 94%]
tests/unit/test_bundles.py::test_departure_stats_refuses_a_flow_with_a_non_finite_begin_or_end[begin="nan" end="110" period="30"] PASSED [ 95%]
tests/unit/test_bundles.py::test_departure_stats_refuses_a_flow_with_a_non_finite_begin_or_end[begin="-inf" end="110" vehsPerHour="120"] PASSED [ 95%]
tests/unit/test_bundles.py::test_flow_with_a_number_that_is_not_whole_refused[2.5] PASSED [ 95%]
tests/unit/test_bundles.py::test_flow_with_a_number_that_is_not_whole_refused[0.5] PASSED [ 96%]
tests/unit/test_bundles.py::test_flow_with_a_number_that_is_not_whole_refused[21.000001] PASSED [ 96%]
tests/unit/test_bundles.py::test_flow_with_a_non_numeric_time_attribute_still_refused[begin="x" end="110" number="5"] PASSED [ 97%]
tests/unit/test_bundles.py::test_flow_with_a_non_numeric_time_attribute_still_refused[begin="10" end="x" vehsPerHour="120"] PASSED [ 97%]
tests/unit/test_bundles.py::test_flow_with_a_non_numeric_time_attribute_still_refused[begin="10" end="110" number="five"] PASSED [ 98%]
tests/unit/test_bundles.py::test_flow_with_a_non_numeric_time_attribute_still_refused[begin="10" end="110" vehsPerHour="x"] PASSED [ 98%]
tests/unit/test_bundles.py::test_flow_with_a_non_numeric_time_attribute_still_refused[begin="10" end="110" period="x"] PASSED [ 99%]
tests/unit/test_bundles.py::test_flow_with_a_non_numeric_time_attribute_still_refused[begin="" end="110" period="30"] PASSED [ 99%]
tests/unit/test_bundles.py::test_flow_forms_outside_the_measured_ones_keep_what_they_did PASSED [100%]

============================= 222 passed in 0.30s ==============================
/opt/simkit/simkit/bundles.py 7b5714e05c1cb1368cb2bd2dce630769c536b5baae396e71de6d8c0382794946
```
<!-- /evidence E13 -->

<!-- evidence E14 -->
**E14: exit 1** · 2026-12-30 19:56:03 UTC · 86 s · commit `b810970834fa` · code `b4d05b3795c7` · image `simkit:dev e9c7720bd7f4` built · 117 lines, the last 60 shown · SHA-256 `cccaa60800b998df8b1908d6dae3b15a32d20c0fd574e29cadc2f1b07d510515`

```
$ docker build -q -t simkit:dev sim && docker run --memory 2g --rm --network none -v /tmp/aiops-89-r1/x1/bundles.py:/usr/local/lib/python3.12/site-packages/simkit/bundles.py:ro -v /tmp/aiops-89-r1/x1/bundles.py:/opt/simkit/simkit/bundles.py:ro simkit:dev python -c "import sys, hashlib, pathlib, pytest, simkit.bundles as b; rc = pytest.main(sys.argv[1:]); print(b.__file__, hashlib.sha256(pathlib.Path(b.__file__).read_bytes()).hexdigest()); sys.exit(rc)" tests/golden/test_m2_flows.py -vvv --tb=no
tests/golden/test_m2_flows.py::test_m2_flows_times_match_sumo[product-below-half-number-begin] PASSED [ 61%]
tests/golden/test_m2_flows.py::test_m2_flows_times_match_sumo[product-below-half-number-end] PASSED [ 62%]
tests/golden/test_m2_flows.py::test_m2_flows_times_match_sumo[product-below-half-vehsPerHour-begin] PASSED [ 63%]
tests/golden/test_m2_flows.py::test_m2_flows_times_match_sumo[product-below-half-vehsPerHour-end] PASSED [ 64%]
tests/golden/test_m2_flows.py::test_m2_flows_times_match_sumo[product-below-half-period-begin-period-29.999] PASSED [ 66%]
tests/golden/test_m2_flows.py::test_m2_flows_times_match_sumo[product-above-half-period-begin] PASSED [ 67%]
tests/golden/test_m2_flows.py::test_m2_flows_times_match_sumo[product-above-half-period-end] PASSED [ 68%]
tests/golden/test_m2_flows.py::test_m2_flows_times_match_sumo[product-above-half-period-period] PASSED [ 70%]
tests/golden/test_m2_flows.py::test_m2_flows_times_match_sumo[product-above-half-vehsPerHour-period] PASSED [ 71%]
tests/golden/test_m2_flows.py::test_m2_flows_times_match_sumo[product-on-half-float-below-period-begin-even-below] PASSED [ 72%]
tests/golden/test_m2_flows.py::test_m2_flows_times_match_sumo[product-on-half-float-below-period-begin-odd-below] PASSED [ 74%]
tests/golden/test_m2_flows.py::test_m2_flows_times_match_sumo[product-on-half-float-below-period-end] PASSED [ 75%]
tests/golden/test_m2_flows.py::test_m2_flows_times_match_sumo[product-on-half-float-below-period-period] PASSED [ 76%]
tests/golden/test_m2_flows.py::test_m2_flows_times_match_sumo[product-on-half-float-below-period-begin-period-29.997] PASSED [ 77%]
tests/golden/test_m2_flows.py::test_m2_flows_times_match_sumo[product-on-half-float-above-period-begin] PASSED [ 79%]
tests/golden/test_m2_flows.py::test_m2_flows_times_match_sumo[product-on-half-float-above-period-end] PASSED [ 80%]
tests/golden/test_m2_flows.py::test_m2_flows_times_match_sumo[product-on-half-float-above-period-period] PASSED [ 81%]
tests/golden/test_m2_flows.py::test_m2_flows_times_match_sumo[hourly-quotient-on-half-rate-inexact] FAILED [ 83%]
tests/golden/test_m2_flows.py::test_m2_flows_later_begin_drops_the_vehicles_due_before_it[number-whole-period-begin-45] PASSED [ 84%]
tests/golden/test_m2_flows.py::test_m2_flows_later_begin_drops_the_vehicles_due_before_it[number-cut-period-begin-310] PASSED [ 85%]
tests/golden/test_m2_flows.py::test_m2_flows_later_begin_drops_the_vehicles_due_before_it[period-whole-begin-45] PASSED [ 87%]
tests/golden/test_m2_flows.py::test_m2_flows_later_begin_drops_the_vehicles_due_before_it[period-whole-begin-40] PASSED [ 88%]
tests/golden/test_m2_flows.py::test_m2_flows_later_begin_drops_the_vehicles_due_before_it[period-not-dividing-begin-55] PASSED [ 89%]
tests/golden/test_m2_flows.py::test_m2_flows_later_begin_drops_the_vehicles_due_before_it[period-inexact-in-binary-begin-246] PASSED [ 90%]
tests/golden/test_m2_flows.py::test_m2_flows_later_begin_drops_the_vehicles_due_before_it[vehsPerHour-whole-period-begin-45] PASSED [ 92%]
tests/golden/test_m2_flows.py::test_m2_flows_later_begin_drops_the_vehicles_due_before_it[vehsPerHour-rounded-period-begin-600] PASSED [ 93%]
tests/golden/test_m2_flows.py::test_m2_flows_later_begin_drops_the_vehicles_due_before_it[halfway-vehsPerHour-count-in-one-hour-begin-1800] PASSED [ 94%]
tests/golden/test_m2_flows.py::test_m2_flows_later_begin_drops_the_vehicles_due_before_it[product-below-half-period-begin-period-29.999-begin-46] PASSED [ 96%]
tests/golden/test_m2_flows.py::test_m2_flows_later_begin_drops_the_vehicles_due_before_it[product-on-half-float-below-period-begin-period-29.997-begin-40] PASSED [ 97%]
tests/golden/test_m2_flows.py::test_m2_flows_without_begin_starts_at_the_simulation_begin_and_simkit_refuses_it[begin-50] PASSED [ 98%]
tests/golden/test_m2_flows.py::test_m2_flows_without_begin_starts_at_the_simulation_begin_and_simkit_refuses_it[begin-65] PASSED [100%]

=========================== short test summary info ============================
FAILED tests/golden/test_m2_flows.py::test_m2_flows_times_match_sumo[hourly-quotient-on-half-rate-inexact] - AssertionError: flow 'begin="0" end="300" vehsPerHour="51.2"' from 0: SUMO 1.28.0 made 5 vehicles at [0.0, 70.313, 140.626, 210.939, 281.252]; simkit.bundles.flow_times returned 5 times: [0.0, 70.312, 140.624, 210.936, 281.248]
assert [0.0, 70.312, 140.624, 210.936, 281.248] == [0.0, 70.313, 140.626, 210.939, 281.252]

  At index 1 diff: 70.312 != 70.313

  Full diff: (-: missing in left side, +: extra in left side)
    [
        0.0,
  -     70.313,
  ?          ^
  +     70.312,
  ?          ^
  -     140.626,
  ?           ^
  +     140.624,
  ?           ^
  -     210.939,
  ?           ^
  +     210.936,
  ?           ^
  -     281.252,
  ?          ^^
  +     281.248,
  ?          ^^
    ]
=================== 1 failed, 76 passed in 85.44s (0:01:25) ====================
/opt/simkit/simkit/bundles.py a4cf31902d0be55cf4757e324ee0664c0146924e7ea4c3b244ad59de4b419428
```
<!-- /evidence E14 -->

<!-- evidence E15 -->
**E15: exit 1** · 2026-12-30 19:57:46 UTC · 1 s · commit `b810970834fa` · code `b4d05b3795c7` · image `simkit:dev e9c7720bd7f4` built · 261 lines, the last 60 shown · SHA-256 `1ddbd9b71bdcd73477252d88945686e5d71d03cd92d2067c4ddc398c162a38ec`

```
$ docker build -q -t simkit:dev sim && docker run --memory 2g --rm --network none -v /tmp/aiops-89-r1/x1/bundles.py:/usr/local/lib/python3.12/site-packages/simkit/bundles.py:ro -v /tmp/aiops-89-r1/x1/bundles.py:/opt/simkit/simkit/bundles.py:ro simkit:dev python -c "import sys, hashlib, pathlib, pytest, simkit.bundles as b; rc = pytest.main(sys.argv[1:]); print(b.__file__, hashlib.sha256(pathlib.Path(b.__file__).read_bytes()).hexdigest()); sys.exit(rc)" tests/unit/test_bundles.py -vvv --tb=no
tests/unit/test_bundles.py::test_flow_without_an_end_or_a_positive_period_refused[begin="10" end="inf" period="30"] PASSED [ 86%]
tests/unit/test_bundles.py::test_flow_without_an_end_or_a_positive_period_refused[begin="-inf" end="110" period="30"] PASSED [ 86%]
tests/unit/test_bundles.py::test_flow_without_an_end_or_a_positive_period_refused[begin="10" end="-inf" period="30"] PASSED [ 86%]
tests/unit/test_bundles.py::test_flow_without_an_end_or_a_positive_period_refused[begin="inf" end="110" period="30"] PASSED [ 87%]
tests/unit/test_bundles.py::test_flow_without_an_end_or_a_positive_period_refused[begin="nan" end="110" period="30"] PASSED [ 87%]
tests/unit/test_bundles.py::test_flow_without_an_end_or_a_positive_period_refused[begin="10" end="nan" period="30"] PASSED [ 88%]
tests/unit/test_bundles.py::test_flow_without_an_end_or_a_positive_period_refused[begin="10" end="110" period="nan"] PASSED [ 88%]
tests/unit/test_bundles.py::test_flow_without_an_end_or_a_positive_period_refused[begin="10" end="110" period="inf"] PASSED [ 89%]
tests/unit/test_bundles.py::test_flow_without_an_end_or_a_positive_period_refused[begin="10" end="110" period="1e306"] PASSED [ 89%]
tests/unit/test_bundles.py::test_flow_without_an_end_or_a_positive_period_refused[begin="0" end="1" period="0.0004"] PASSED [ 90%]
tests/unit/test_bundles.py::test_flow_without_an_end_or_a_positive_period_refused[begin="-inf" end="110" vehsPerHour="120"] PASSED [ 90%]
tests/unit/test_bundles.py::test_flow_without_an_end_or_a_positive_period_refused[begin="10" end="inf" number="5"] PASSED [ 90%]
tests/unit/test_bundles.py::test_flow_without_an_end_or_a_positive_period_refused[begin="10" end="-inf" number="5"] PASSED [ 91%]
tests/unit/test_bundles.py::test_flow_without_an_end_or_a_positive_period_refused[begin="inf" end="110" number="5"] PASSED [ 91%]
tests/unit/test_bundles.py::test_flow_without_an_end_or_a_positive_period_refused[begin="-inf" end="110" number="5"] PASSED [ 92%]
tests/unit/test_bundles.py::test_flow_without_an_end_or_a_positive_period_refused[begin="10" end="nan" vehsPerHour="120"] PASSED [ 92%]
tests/unit/test_bundles.py::test_flow_without_an_end_or_a_positive_period_refused[begin="10" end="-inf" vehsPerHour="120"] PASSED [ 93%]
tests/unit/test_bundles.py::test_flow_without_an_end_or_a_positive_period_refused[begin="nan" end="110" vehsPerHour="120"] PASSED [ 93%]
tests/unit/test_bundles.py::test_departure_stats_refuses_a_flow_with_a_non_finite_begin_or_end[begin="10" end="inf" period="30"] PASSED [ 94%]
tests/unit/test_bundles.py::test_departure_stats_refuses_a_flow_with_a_non_finite_begin_or_end[begin="-inf" end="110" period="30"] PASSED [ 94%]
tests/unit/test_bundles.py::test_departure_stats_refuses_a_flow_with_a_non_finite_begin_or_end[begin="nan" end="110" period="30"] PASSED [ 95%]
tests/unit/test_bundles.py::test_departure_stats_refuses_a_flow_with_a_non_finite_begin_or_end[begin="-inf" end="110" vehsPerHour="120"] PASSED [ 95%]
tests/unit/test_bundles.py::test_flow_with_a_number_that_is_not_whole_refused[2.5] PASSED [ 95%]
tests/unit/test_bundles.py::test_flow_with_a_number_that_is_not_whole_refused[0.5] PASSED [ 96%]
tests/unit/test_bundles.py::test_flow_with_a_number_that_is_not_whole_refused[21.000001] PASSED [ 96%]
tests/unit/test_bundles.py::test_flow_with_a_non_numeric_time_attribute_still_refused[begin="x" end="110" number="5"] PASSED [ 97%]
tests/unit/test_bundles.py::test_flow_with_a_non_numeric_time_attribute_still_refused[begin="10" end="x" vehsPerHour="120"] PASSED [ 97%]
tests/unit/test_bundles.py::test_flow_with_a_non_numeric_time_attribute_still_refused[begin="10" end="110" number="five"] PASSED [ 98%]
tests/unit/test_bundles.py::test_flow_with_a_non_numeric_time_attribute_still_refused[begin="10" end="110" vehsPerHour="x"] PASSED [ 98%]
tests/unit/test_bundles.py::test_flow_with_a_non_numeric_time_attribute_still_refused[begin="10" end="110" period="x"] PASSED [ 99%]
tests/unit/test_bundles.py::test_flow_with_a_non_numeric_time_attribute_still_refused[begin="" end="110" period="30"] PASSED [ 99%]
tests/unit/test_bundles.py::test_flow_forms_outside_the_measured_ones_keep_what_they_did PASSED [100%]

=========================== short test summary info ============================
FAILED tests/unit/test_bundles.py::test_flow_times_are_the_times_sumo_gave[hourly-quotient-on-half-rate-inexact] - assert [0.0, 70.312, 140.624, 210.936, 281.248] == [0.0, 70.313, 140.626, 210.939, 281.252]

  At index 1 diff: 70.312 != 70.313

  Full diff: (-: missing in left side, +: extra in left side)
    [
        0.0,
  -     70.313,
  ?          ^
  +     70.312,
  ?          ^
  -     140.626,
  ?           ^
  +     140.624,
  ?           ^
  -     210.939,
  ?           ^
  +     210.936,
  ?           ^
  -     281.252,
  ?          ^^
  +     281.248,
  ?          ^^
    ]
======================== 1 failed, 221 passed in 0.30s =========================
/opt/simkit/simkit/bundles.py a4cf31902d0be55cf4757e324ee0664c0146924e7ea4c3b244ad59de4b419428
```
<!-- /evidence E15 -->

<!-- evidence E16 -->
**E16: exit 1** · 2026-12-30 19:57:55 UTC · 87 s · commit `b810970834fa` · code `b4d05b3795c7` · image `simkit:dev e9c7720bd7f4` built · 1167 lines, the last 60 shown · SHA-256 `fc1fe0fd5b01baba3769ec00530367267bdad55d769169e1ff0d79fec06ae31a`

```
$ docker build -q -t simkit:dev sim && docker run --memory 2g --rm --network none -v /tmp/aiops-89-r1/k1/bundles.py:/usr/local/lib/python3.12/site-packages/simkit/bundles.py:ro -v /tmp/aiops-89-r1/k1/bundles.py:/opt/simkit/simkit/bundles.py:ro simkit:dev python -c "import sys, hashlib, pathlib, pytest, simkit.bundles as b; rc = pytest.main(sys.argv[1:]); print(b.__file__, hashlib.sha256(pathlib.Path(b.__file__).read_bytes()).hexdigest()); sys.exit(rc)" tests/golden/test_m2_flows.py -vvv --tb=no
    [
        0.0,
  -     195.313,
  ?           ^
  +     195.312,
  ?           ^
  -     390.626,
  ?           ^
  +     390.624,
  ?           ^
  -     585.939,
  ?           ^
  +     585.936,
  ?           ^
    ]
FAILED tests/golden/test_m2_flows.py::test_m2_flows_times_match_sumo[hourly-quotient-on-half-rate-inexact] - AssertionError: flow 'begin="0" end="300" vehsPerHour="51.2"' from 0: SUMO 1.28.0 made 5 vehicles at [0.0, 70.313, 140.626, 210.939, 281.252]; simkit.bundles.flow_times returned 5 times: [0.0, 70.312, 140.624, 210.936, 281.248]
assert [0.0, 70.312, 140.624, 210.936, 281.248] == [0.0, 70.313, 140.626, 210.939, 281.252]

  At index 1 diff: 70.312 != 70.313

  Full diff: (-: missing in left side, +: extra in left side)
    [
        0.0,
  -     70.313,
  ?          ^
  +     70.312,
  ?          ^
  -     140.626,
  ?           ^
  +     140.624,
  ?           ^
  -     210.939,
  ?           ^
  +     210.936,
  ?           ^
  -     281.252,
  ?          ^^
  +     281.248,
  ?          ^^
    ]
FAILED tests/golden/test_m2_flows.py::test_m2_flows_later_begin_drops_the_vehicles_due_before_it[vehsPerHour-rounded-period-begin-600] - AssertionError: flow 'begin="10" end="1810" vehsPerHour="7"': SUMO 1.28.0 made [10.0, 524.286, 1038.572, 1552.858] from 0 and [1038.572, 1552.858] from 600; simkit.bundles.flow_times returned [10.0, 524.285, 1038.57, 1552.855], of which those after the first 2 ar [line cut]
assert ([10.0, 524.285, 1038.57, 1552.855] is not None and [1038.57, 1552.855] == [1038.572, 1552.858]

  At index 0 diff: 1038.57 != 1038.572

  Full diff: (-: missing in left side, +: extra in left side)
    [
  -     1038.572,
  ?            -
  +     1038.57,
  -     1552.858,
  ?            ^
  +     1552.855,
  ?            ^
    ])
FAILED tests/golden/test_m2_flows.py::test_m2_flows_later_begin_drops_the_vehicles_due_before_it[halfway-vehsPerHour-count-in-one-hour-begin-1800] - AssertionError: flow 'begin="0" end="3600" vehsPerHour="256"': SUMO 1.28.0 made [0.0, 14.063, 28.126, 42.189, 56.252, 70.315, 84.378, 98.441, 112.504, 126.567, 140.63, 154.693, 168.756, 182.819, 196.882, 210.945, 225.008, 239.071, 253.134, 267.197, 28 [line cut]
assert 129 == 128
 +  where 129 = Departures(first=0.0, last=3600.0, count=1, before_begin=129).before_begin
=================== 8 failed, 69 passed in 85.97s (0:01:25) ====================
/opt/simkit/simkit/bundles.py 63582df1f3838a87f93a88b4e971b420102384561141d265de83cf57b64efb62
```
<!-- /evidence E16 -->

<!-- evidence E17 -->
**E17: exit 1** · 2026-12-30 19:59:33 UTC · 1 s · commit `b810970834fa` · code `b4d05b3795c7` · image `simkit:dev e9c7720bd7f4` built · 363 lines, the last 60 shown · SHA-256 `e5a18274802c14dde06c6b5cc2556c445205ea4baa392fb39d98990db7487696`

```
$ docker build -q -t simkit:dev sim && docker run --memory 2g --rm --network none -v /tmp/aiops-89-r1/k1/bundles.py:/usr/local/lib/python3.12/site-packages/simkit/bundles.py:ro -v /tmp/aiops-89-r1/k1/bundles.py:/opt/simkit/simkit/bundles.py:ro simkit:dev python -c "import sys, hashlib, pathlib, pytest, simkit.bundles as b; rc = pytest.main(sys.argv[1:]); print(b.__file__, hashlib.sha256(pathlib.Path(b.__file__).read_bytes()).hexdigest()); sys.exit(rc)" tests/unit/test_bundles.py -vvv --tb=no
  ?          ^
  -     70.314,
  ?          ^
  +     70.311,
  ?          ^
  -     93.752,
  ?         ^^
  +     93.748,
  ?         ^^
    ]
FAILED tests/unit/test_bundles.py::test_flow_times_are_the_times_sumo_gave[product-above-half-vehsPerHour-period] - assert [0.0, 195.312, 390.624, 585.936] == [0.0, 195.313, 390.626, 585.939]

  At index 1 diff: 195.312 != 195.313

  Full diff: (-: missing in left side, +: extra in left side)
    [
        0.0,
  -     195.313,
  ?           ^
  +     195.312,
  ?           ^
  -     390.626,
  ?           ^
  +     390.624,
  ?           ^
  -     585.939,
  ?           ^
  +     585.936,
  ?           ^
    ]
FAILED tests/unit/test_bundles.py::test_flow_times_are_the_times_sumo_gave[hourly-quotient-on-half-rate-inexact] - assert [0.0, 70.312, 140.624, 210.936, 281.248] == [0.0, 70.313, 140.626, 210.939, 281.252]

  At index 1 diff: 70.312 != 70.313

  Full diff: (-: missing in left side, +: extra in left side)
    [
        0.0,
  -     70.313,
  ?          ^
  +     70.312,
  ?          ^
  -     140.626,
  ?           ^
  +     140.624,
  ?           ^
  -     210.939,
  ?           ^
  +     210.936,
  ?           ^
  -     281.252,
  ?          ^^
  +     281.248,
  ?          ^^
    ]
FAILED tests/unit/test_bundles.py::test_flow_times_counts_and_boundaries_sumo_gave - assert 14.062 == 14.063
FAILED tests/unit/test_bundles.py::test_flow_with_an_hourly_period_on_a_half_millisecond_has_the_count_sumo_made - assert 257 == 256
 +  where 257 = len([0.0, 14.062, 28.124, 42.186, 56.248, 70.31, 84.372, 98.434, 112.496, 126.558, 140.62, 154.682, 168.744, 182.806, 196.868, 210.93, 224.992, 239.054, 253.116, 267.178, 281.24, 295.302, 309.364, 323.426, 337.488, 351.55, 365.612, 379.674, 393.736, 407.798, 421.86, 435.922, 449.984, 464.046, 478.108, 492.17, 506.232, 520.294, 534.356, 548.418, 562.48, 576.542, 590.604, 604.666, 61 [line cut]
FAILED tests/unit/test_bundles.py::test_flow_without_an_end_or_a_positive_period_refused[begin="10" end="110" vehsPerHour="1e-320"] - OverflowError: cannot convert float infinity to integer
======================== 8 failed, 214 passed in 0.30s =========================
/opt/simkit/simkit/bundles.py 63582df1f3838a87f93a88b4e971b420102384561141d265de83cf57b64efb62
```
<!-- /evidence E17 -->

Ticket #89, S4: no code line of `sim/simkit/bundles.py` changed. The first entry is the whole `diff` of the file as it was at `HEAD` (the copy that S1 kept) against the file as it ends; exit 1 means that the files differ. The second compares the two syntax trees with the docstrings in and with them left out, by the script that the third entry shows.

<!-- evidence E18 -->
**E18: exit 1** · 2026-12-30 20:00:27 UTC · 0 s · commit `b810970834fa` · code `b4d05b3795c7` · 10 lines · SHA-256 `af62cbfbbc310e35b476578e52c93265ed150c32c6cedbd30e14ba1d1718444a`

```
$ diff /tmp/aiops-89-r1/before/bundles.py sim/simkit/bundles.py
196,199c196,199
<     """Departure times of a flow as SUMO 1.28.0 makes them, in whole milliseconds (`_ms_flow_times`), or None for
<     a probability flow (random, not countable). The first of period, vehsPerHour and number that the flow carries
<     decides; the others are not read. A flow without `begin` is refused: SUMO starts it at the simulation begin
<     (measured, tests/golden/test_m2_flows.py; ticket #39)."""
---
>     """Departure times of a flow as SUMO 1.28.0 made them in every flow measured (`_ms_flow_times`), or None for a
>     probability flow (random, not countable). Only the first of period, vehsPerHour and number that the flow carries is
>     read. That order is simkit's own: SUMO 1.28.0 was not run on a flow that carries two of them. A flow without `begin`
>     is refused: SUMO starts it at the simulation begin (measured, tests/golden/test_m2_flows.py; ticket #39)."""
```
<!-- /evidence E18 -->

<!-- evidence E19 -->
**E19: exit 0** · 2026-12-30 20:00:33 UTC · 0 s · commit `b810970834fa` · code `b4d05b3795c7` · 6 lines · SHA-256 `d41c4dfa6351b309b284999b92dbf23886a5779bf2a5581d5980615d58778252`

```
$ python3 /tmp/aiops-89-r1/ast_check.py /tmp/aiops-89-r1/before/bundles.py sim/simkit/bundles.py
c9403886a6d7bd6f3fc61626bafdf08b683af5ac998074c229825c0795be75db /tmp/aiops-89-r1/before/bundles.py (314 lines)
  docstrings left out (module, classes, functions): 6
7b5714e05c1cb1368cb2bd2dce630769c536b5baae396e71de6d8c0382794946 sim/simkit/bundles.py (314 lines)
  docstrings left out (module, classes, functions): 6
ast.dump with the docstrings: 51613 and 51680 characters: DIFFERENT
ast.dump without the docstrings: 47734 and 47734 characters: EQUAL
```
<!-- /evidence E19 -->

<!-- evidence E20 -->
**E20: exit 0** · 2026-12-30 20:00:39 UTC · 0 s · commit `b810970834fa` · code `b4d05b3795c7` · 19 lines · SHA-256 `85f1e891c58671578b99df35c8c9ea1dbfcc831ffccff15fcfa29319ae9667a7`

```
$ cat /tmp/aiops-89-r1/ast_check.py && sha256sum /tmp/aiops-89-r1/ast_check.py
import ast, hashlib, pathlib, sys
def trees(path):
    source = pathlib.Path(path).read_bytes()
    print(hashlib.sha256(source).hexdigest(), path, "(" + str(len(source.splitlines())) + " lines)")
    module = ast.parse(source)
    whole = ast.dump(module)
    left_out = 0
    for node in ast.walk(module):
        if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)) and ast.get_docstring(node, clean=False) is not None:
            node.body = node.body[1:]
            left_out += 1
    print("  docstrings left out (module, classes, functions):", left_out)
    return whole, ast.dump(module)
old_whole, old = trees(sys.argv[1])
new_whole, new = trees(sys.argv[2])
print("ast.dump with the docstrings:", len(old_whole), "and", len(new_whole), "characters:", "EQUAL" if old_whole == new_whole else "DIFFERENT")
print("ast.dump without the docstrings:", len(old), "and", len(new), "characters:", "EQUAL" if old == new else "DIFFERENT")
sys.exit(0 if old == new else 1)
b8b1067e33f351eeeaade6fc0276a4b64c5e1ece3ad3d687b926bd4f3ccdddb9  /tmp/aiops-89-r1/ast_check.py
```
<!-- /evidence E20 -->

Ticket #89, S5: the entries after this line are the nine verification commands of the brief, run in order after the last edit, on the code and the documents as they end.

<!-- evidence E21 -->
**E21: exit 0** · 2026-12-30 20:53:54 UTC · 0 s · commit `b810970834fa` · code `b4d05b3795c7` · 1 line · SHA-256 `a45ddd6427357b5be9f7f12238f959d29151a859c3fcb07dcfca296b9e37f961`

```
$ git rev-parse HEAD
b810970834fad2a3d0a249c139f1d0b5e13e0fa5
```
<!-- /evidence E21 -->

<!-- evidence E22 -->
**E22: exit 0** · 2026-12-30 20:53:58 UTC · 0 s · commit `b810970834fa` · code `b4d05b3795c7` · 6 lines · SHA-256 `37ab2ae2c68b1cf6a275a601c4609dfd19058bd928c36e891aacc9c61162992a`

```
$ git status --short --untracked-files=all
 M docs/50-implementations/m2-sim-container.md
 M docs/60-evidence/m2-sim-container.md
 M sim/simkit/bundles.py
 M sim/tests/golden/test_m2_flows.py
 M sim/tests/unit/test_bundles.py
?? docs/60-evidence/aiops-m2-fix-2.md
```
<!-- /evidence E22 -->

<!-- evidence E23 -->
**E23: exit 0** · 2026-12-30 20:54:06 UTC · 0 s · commit `b810970834fa` · code `b4d05b3795c7` · no output · SHA-256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`

```
$ git diff --check
```
<!-- /evidence E23 -->

<!-- evidence E24 -->
**E24: exit 0** · 2026-12-30 20:54:11 UTC · 0 s · commit `b810970834fa` · code `b4d05b3795c7` · 5 lines · SHA-256 `8f86d670651cb4bed4a7d2670355a99ad6cc8f2e1daec11c02bca6950ed3e83a`

```
$ git diff --numstat
88	6	docs/50-implementations/m2-sim-container.md
6	6	docs/60-evidence/m2-sim-container.md
4	4	sim/simkit/bundles.py
10	0	sim/tests/golden/test_m2_flows.py
21	3	sim/tests/unit/test_bundles.py
```
<!-- /evidence E24 -->

<!-- evidence E25 -->
**E25: exit 0** · 2026-12-30 20:54:16 UTC · 9 s · commit `b810970834fa` · code `b4d05b3795c7` · 9 lines · SHA-256 `13f785019b874c210e95d7c233466ef8873b625829c76029328b7bcc1358dfd9`

```
$ bash sim/tools/host_checks.sh sim/tests/unit/test_bundles.py

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
All checks passed!
........................................................................ [ 32%]
........................................................................ [ 64%]
........................................................................ [ 97%]
......                                                                   [100%]
222 passed in 0.28s
```
<!-- /evidence E25 -->

<!-- evidence E26 -->
**E26: exit 0** · 2026-12-30 20:54:30 UTC · 68 s · commit `b810970834fa` · code `b4d05b3795c7` · 21 lines, the last 20 shown · SHA-256 `fedd429da7460faa559ca06649b547e918c1e7d10057929e83b9602e4c16f426`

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
........................................................................ [ 43%]
........................................................................ [ 50%]
........................................................................ [ 56%]
........................................................................ [ 62%]
........................................................................ [ 68%]
........................................................................ [ 75%]
........................................................................ [ 81%]
........................................................................ [ 87%]
........................................................................ [ 93%]
........................................................................ [100%]
1152 passed, 126 deselected in 59.38s
```
<!-- /evidence E26 -->

<!-- evidence E27 -->
**E27: exit 0** · 2026-12-30 20:55:44 UTC · 142 s · commit `b810970834fa` · code `b4d05b3795c7` · image `simkit:dev e9c7720bd7f4` built · 154 lines, the last 20 shown · SHA-256 `eb9350b8c058e5cca6939cc215ab72f8f3f02ca66b0b09be4ac15388df15ecdb`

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

=============== 126 passed, 1152 deselected in 140.63s (0:02:20) ===============
```
<!-- /evidence E27 -->

<!-- evidence E28 -->
**E28: exit 0** · 2026-12-30 20:58:13 UTC · 2 s · commit `b810970834fa` · code `b4d05b3795c7` · image `simkit:dev e9c7720bd7f4` · 9 lines · SHA-256 `34b95bab3a1fce628ba99664f832177b9be2a759d96a5723f3765c4814169ba9`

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
<!-- /evidence E28 -->

<!-- evidence E29 -->
**E29: exit 0** · 2026-12-30 20:58:21 UTC · 0 s · commit `b810970834fa` · code `b4d05b3795c7` · 9 lines · SHA-256 `b511d9bc48c5fa624975c0ddca51d97367c53079ac586726295bf9e6ca045e71`

```
$ grep -n -i -e "next section" -e "section above" -e "section below" -e "at the end" -e "last section" -e "end of this" docs/50-implementations/m2-sim-container.md
262:| 10 | 5 | `w1-overload`: demand far beyond what the junction can pass | Same, plus a blocking stop at the end of each loaded arm (WC, SC) | Demand alone gave 0.7% teleports, under the 1% threshold (task 5 notes). |
491:- `flow_times` computes the `period` form in whole milliseconds (`_ms_flow_times`): `begin`, `end` and `period` each to a whole millisecond by `_ms` (rule 8), one time for each k while `begin` + k × `period` is below `end`, each divided by 1000 at the end.
799:| this report | 14 | "listed at the end." | "listed in "Deviations"." |
800:| this report | 203 | "at the end of this file." | "in this file." |
801:| this report | 467 | "The next section says" | "The section "A value exactly halfway between two milliseconds" says" |
802:| this report | 518 | "(the next section)." | "(the section "The golden worlds do not move")." |
803:| this report | 612 | "(the section above)." | "(the section "The golden worlds do not move")." |
824:- **E29, this report, the phrases "next section", "section above", "section below", "at the end", "last section" and "end of this":** 9 lines. Two stand above this section, and neither points to a section: line 262 ("a blocking stop at the end of each loaded arm") and line 491 ("each divided by 1000 at the end"). The other seven are lines of this section, which quote the phrases: five rows of  [line cut]
826:- **E31, docs/60, the same six phrases and "last block":** two lines, 1460 ("blank lines at the end of an output") and 3076 ("at the end of each"). Neither points to a section. The word "last" alone was not searched there (see "For Ahmad to confirm").
```
<!-- /evidence E29 -->

<!-- evidence E30 -->
**E30: exit 0** · 2026-12-30 20:58:27 UTC · 0 s · commit `b810970834fa` · code `b4d05b3795c7` · 1 line · SHA-256 `9961d158a7e0e2f990765971a9e490af826c0743b7d603020f34cc8944319fcb`

```
$ grep -c -i -w -e "last" docs/50-implementations/m2-sim-container.md
28
```
<!-- /evidence E30 -->

<!-- evidence E31 -->
**E31: exit 0** · 2026-12-30 20:58:32 UTC · 0 s · commit `b810970834fa` · code `b4d05b3795c7` · 2 lines · SHA-256 `2709127dd76a7ec1bdda32f7e2f6a40dc7f02391c158cc0131dab4f42a0c5124`

```
$ grep -n -i -e "next section" -e "section above" -e "section below" -e "at the end" -e "last section" -e "end of this" -e "last block" docs/60-evidence/m2-sim-container.md
1460:- **Nothing retyped.** A script (`/tmp/aiops-39-r3/cmd/make_docs60.py`, which is not in the repository) copied each output file and each script into this section, and took blocks 7 and 8 and everything before this section from round 2's file. It removed spaces at the ends of lines, which git's whitespace check refuses, and blank lines at the end of an output. Nothing else is changed and nothi [line cut]
3076:Added to the lists after round 2's review, at the end of each:
```
<!-- /evidence E31 -->

Batch aiops/m2-fix-2, verify: CI's steps on the commit that is pushed. The entries from here on ran on the branch's head when they ran; they are committed after it.

<!-- evidence E32 -->
**E32: exit 0** · 2026-12-30 22:06:21 UTC · 0 s · commit `56f846138329` · code `b4d05b3795c7` · 1 line · SHA-256 `88c7e8c1ee883b68d500142c84532454e4fc3bbb640f7e95b4b4c960c31a0f9f`

```
$ git rev-parse HEAD
56f846138329b6fe9d9eac5cb7309371b5ef1ba5
```
<!-- /evidence E32 -->

<!-- evidence E33 -->
**E33: exit 0** · 2026-12-30 22:06:25 UTC · 0 s · commit `56f846138329` · code `b4d05b3795c7` · 1 line · SHA-256 `a929782a7101ac3168d207d870ee0e923b297d3e87f65fb66da472eae515818e`

```
$ git status --short --untracked-files=all
 M docs/60-evidence/aiops-m2-fix-2.md
```
<!-- /evidence E33 -->

<!-- evidence E34 -->
**E34: exit 0** · 2026-12-30 22:06:30 UTC · 0 s · commit `56f846138329` · code `b4d05b3795c7` · 6 lines · SHA-256 `d128af2ba9e677522e8b18735919469f59b6500fc2fc2c359babc9637f2396ec`

```
$ git diff --name-only origin/main...HEAD
docs/50-implementations/m2-sim-container.md
docs/60-evidence/aiops-m2-fix-2.md
docs/60-evidence/m2-sim-container.md
sim/simkit/bundles.py
sim/tests/golden/test_m2_flows.py
sim/tests/unit/test_bundles.py
```
<!-- /evidence E34 -->

<!-- evidence E35 -->
**E35: exit 0** · 2026-12-30 22:06:35 UTC · 0 s · commit `56f846138329` · code `b4d05b3795c7` · no output · SHA-256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`

```
$ git diff --check origin/main...HEAD
```
<!-- /evidence E35 -->

<!-- evidence E36 -->
**E36: exit 0** · 2026-12-30 22:06:40 UTC · 0 s · commit `56f846138329` · code `b4d05b3795c7` · 1 line · SHA-256 `f6ab6d807d09ffb7ae655a4d91cb4516233dced9949e0038ff540fe7ce13f943`

```
$ git log --format="%H %P %s" origin/main..HEAD
56f846138329b6fe9d9eac5cb7309371b5ef1ba5 b810970834fad2a3d0a249c139f1d0b5e13e0fa5 fix(m2): pin the float quotient of an hourly period (vehsPerHour 51.2) in a golden case and a unit case (#89)
```
<!-- /evidence E36 -->

<!-- evidence E37 -->
**E37: exit 0** · 2026-12-30 22:06:45 UTC · 0 s · commit `56f846138329` · code `b4d05b3795c7` · 1 line · SHA-256 `e79c951953f31c9b43d7a4c555e82dd76aba0576e29ac6529096fcf3280a9210`

```
$ git rev-parse --abbrev-ref HEAD
aiops/m2-fix-2
```
<!-- /evidence E37 -->

<!-- evidence E38 -->
**E38: exit 0** · 2026-12-30 22:06:49 UTC · 0 s · commit `56f846138329` · code `b4d05b3795c7` · 5 lines · SHA-256 `bdac55256eca92c0a2fcf524251fdf4f882d7b05e4bd8582c14d0f02371ab6a8`

```
$ sha256sum sim/simkit/bundles.py sim/tests/golden/test_m2_flows.py sim/tests/unit/test_bundles.py docs/50-implementations/m2-sim-container.md docs/60-evidence/m2-sim-container.md
7b5714e05c1cb1368cb2bd2dce630769c536b5baae396e71de6d8c0382794946  sim/simkit/bundles.py
7bc2fad952310faf62c2b7a35e1a27aabf3359a6c987687cda2ac45e32550f57  sim/tests/golden/test_m2_flows.py
6046eb09953969a8571d49cbf294f37c5534b914e96f7fa962895701e5da5db8  sim/tests/unit/test_bundles.py
74a194579f96bf78b36af43589b97c3aae3b9e2ba9c7b77128c361734923f43c  docs/50-implementations/m2-sim-container.md
37e1dac1faa755c377d693dfbfe7ce416dce2d23c00f85468143efc40659e1f9  docs/60-evidence/m2-sim-container.md
```
<!-- /evidence E38 -->

<!-- evidence E39 -->
**E39: exit 0** · 2026-12-30 22:06:54 UTC · 68 s · commit `56f846138329` · code `b4d05b3795c7` · 21 lines, the last 20 shown · SHA-256 `ed9fb9a2a7d6895822da3fe7beacdbf77c7542a6a4d73fa2b1f2e60e274bee50`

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
........................................................................ [ 43%]
........................................................................ [ 50%]
........................................................................ [ 56%]
........................................................................ [ 62%]
........................................................................ [ 68%]
........................................................................ [ 75%]
........................................................................ [ 81%]
........................................................................ [ 87%]
........................................................................ [ 93%]
........................................................................ [100%]
1152 passed, 126 deselected in 59.09s
```
<!-- /evidence E39 -->

<!-- evidence E40 -->
**E40: exit 0** · 2026-12-30 22:08:11 UTC · 16 s · commit `56f846138329` · code `b4d05b3795c7` · 21 lines, the last 20 shown · SHA-256 `27c390ed38942305b514ce84098a7b8fc4661c39abc1cae533faa0ebc4633745`

```
$ bash lambdas/checks.sh lambdas/expand lambdas/summary cli
[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
== lambdas/expand

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
..............................                                           [100%]
30 passed in 0.19s
== lambdas/summary

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
............................................................             [100%]
60 passed in 0.26s
== cli

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
.............................................                            [100%]
45 passed in 0.79s
```
<!-- /evidence E40 -->

<!-- evidence E41 -->
**E41: exit 0** · 2026-12-30 22:08:32 UTC · 32 s · commit `56f846138329` · code `b4d05b3795c7` · 437 lines, the last 20 shown · SHA-256 `f179538e84eaad4b2079f3fc453f32c69dc778c422b98a89eafc322e5db0e92c`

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
<!-- /evidence E41 -->

<!-- evidence E42 -->
**E42: exit 0** · 2026-12-30 22:09:11 UTC · 141 s · commit `56f846138329` · code `b4d05b3795c7` · image `simkit:dev e9c7720bd7f4` built · 154 lines, the last 20 shown · SHA-256 `da474efaa5c62ecfb2dc0a6cf1418b33a842dc08dedc378ddc5ea290cebfc5c3`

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

=============== 126 passed, 1152 deselected in 139.48s (0:02:19) ===============
```
<!-- /evidence E42 -->

<!-- evidence E43 -->
**E43: exit 0** · 2026-12-30 22:11:37 UTC · 3 s · commit `56f846138329` · code `b4d05b3795c7` · image `simkit:dev e9c7720bd7f4` · 9 lines · SHA-256 `34b95bab3a1fce628ba99664f832177b9be2a759d96a5723f3765c4814169ba9`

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
<!-- /evidence E43 -->

<!-- evidence E44 -->
**E44: exit 0** · 2026-12-30 22:11:48 UTC · 21 s · commit `56f846138329` · code `b4d05b3795c7` · 123 lines, the last 20 shown · SHA-256 `003f44b3da4eeb77055edbfe350d8bc3ce1ae157b0be4041df5cae15db28f376`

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
<!-- /evidence E44 -->

<!-- evidence E45 -->
**E45: exit 0** · 2026-12-30 22:12:14 UTC · 0 s · commit `56f846138329` · code `b4d05b3795c7` · 1 line · SHA-256 `a929782a7101ac3168d207d870ee0e923b297d3e87f65fb66da472eae515818e`

```
$ git status --short --untracked-files=all
 M docs/60-evidence/aiops-m2-fix-2.md
```
<!-- /evidence E45 -->

<!-- evidence E46 -->
**E46: exit 0** · 2026-12-30 22:12:19 UTC · 0 s · commit `56f846138329` · code `b4d05b3795c7` · 1 line · SHA-256 `6e1fe741f3978edec6cdb7eea69d7236feccc3cabd6408ded5f21e50ae6c841e`

```
$ git diff --numstat
239	0	docs/60-evidence/aiops-m2-fix-2.md
```
<!-- /evidence E46 -->
