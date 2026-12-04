# M2 Simulation container: completion report (stage 50)

Built by Claude Code (Opus 5.5) from `.kiro/specs/m2-sim-container/` as merged in PR #3, task by task. The verification output for every task is in `docs/60-evidence/m2-sim-container.md`.

## Summary

All 20 tasks in `tasks.md` are done. CI's host step passes (ruff and the unit tests), and so does its golden step (9 golden tests in the image), with `ci.yml` unchanged. These are local runs of the same commands; the final output is in docs/60 › "Final runs after the PR #8 review fixes".

- **Base image:** the `eclipse-sumo` 1.28.0 wheel on `python:3.12-slim`, 351,597,079 bytes compressed (final, task 20).
- **Done-when:**
  - two golden runs are hash-identical;
  - runtime and sublane overhead are measured (task 19);
  - MESO runs on the golden network, with identical vehroute rows across two runs.
- **Deviations:** 20, listed at the end. The three to read first:
  - 1: six system libraries for the wheel;
  - 7: SUMO validates XML only in files that declare their schema;
  - 13: SUMO 1.28.0 inserts vehicles at full speed by default.
- **D9 outcome:** XML stays the output path (task 13).

## Build environment

- **Host:** Windows 11 with Docker Desktop 4.55.0 (engine 29.1.3, linux/x86_64, 12 CPUs, 7.4 GiB) and Git Bash. CI runs on Ubuntu.
- **Host-side checks** (`pip install -e "sim[dev]"`, `ruff check sim`, `pytest sim/tests -m "not golden"`) ran in a `python:3.12-slim` container, at the same digest as the image base. The host's own Python is 3.13, and simkit pins `==3.12.*`.
- **Docker Desktop repair.** Docker Desktop would not start at first. Its backend crashed because a stale socket file in `%LOCALAPPDATA%\Docker\run` could not be removed. I renamed that folder to `run.stale-20261203`, and Docker created a fresh one. This is a fault on the build machine, not in the repository.

## Task 1: base image decision (irreversible)

**Chosen: B.** The base is the `eclipse-sumo==1.28.0` `manylinux_2_28_x86_64` wheel on `python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016` (3.12.16-slim-trixie, Debian 13.8).

| | A: official image | B: wheel on python:3.12-slim |
| --- | --- | --- |
| `sumo --version` | Eclipse SUMO sumo 1.28.0 | Eclipse SUMO sumo 1.28.0 |
| Python | 3.10.12 | 3.12.16 |
| Microscopic run, XML outputs | exit 0 | exit 0 |
| Microscopic run, Parquet outputs | exit 0 | exit 0 |
| `--mesosim` run with exit times | exit 0; 60/60 vehicles with one exit time per edge | exit 0; 60/60 |
| XML vs Parquet row counts (tripinfo, edgeData, E2) | 60/60, 48/48, 2/2 | 60/60, 48/48, 2/2 |
| Parquet float type (tripinfo, edgeData) | 32-bit `float` | 32-bit `float` |
| Compressed size (`docker save \| gzip \| wc -c`) | 1,606,616,859 bytes | 286,492,760 bytes |

Why B, applying design §2's decision rule:
- **Rule 2:** B qualifies, so B is chosen.
- **Python:** it meets the Python 3.12 pin with no extra install. A has Python 3.10.
- **Size:** it is 5.6× smaller compressed, and every Fargate task pulls the image.

**Parquet works in B.** The wheel bundles Apache Arrow 23 (`libarrow-…so.2300`). The direct-Parquet path gave the same row counts as XML. Floats are 32-bit, as D9 expects, so XML stays the default output path. Task 17 tests whether the normalised tables match.

**Notice on every Parquet run.** In both candidates, SUMO writes "Warning: Column based formats are still experimental. Autodetection only works for homogeneous output." once per Parquet output file, on every Parquet run. R5.8 ("any SUMO warning about the output format fails the run") would therefore fail every Parquet run. Task 14 allows this exact notice and fails on any other format warning (deviation 6).

## Task 3: image and lock

- `sim/requirements.lock` has three parts:
  - `eclipse-sumo` and `sumo-data`, pinned by hand to one wheel hash each (design §2);
  - simkit's runtime dependencies and pytest, compiled with **pip-tools 7.7.0** in `python:3.12-slim` (linux/amd64) using `pip-compile --generate-hashes --allow-unsafe --strip-extras --no-header requirements.in`;
  - `setuptools==84.2.1`, so the image installs simkit with `--no-build-isolation` and no unhashed download.
- Pinned versions: pydantic 2.14.4 (pydantic-core 2.50.5), pyarrow 26.0.1, PyYAML 6.0.4, sumolib 1.28.0, pytest 9.2.0, ruff 0.17.6 (dev only).
- The image was 351,399,394 bytes compressed at task 3, and 351,597,079 bytes in the final build (task 20; R11.4). That is about 65 MB more than the bare probe B, mostly pyarrow.

## Task 5: golden bundles

- `sim/tests/golden/src/` holds the hand-written sources. `sim/tools/build_golden.py` builds the bundles from them inside the image: it strips netconvert's dated header and gzips with mtime 0, so a rebuild is byte-identical (checked).
- Golden network:
  - lane `CG_0` is 435.60 m after netconvert;
  - gate detector `east.a1` runs from 315.60 m to 435.60 m;
  - left-hand traffic;
  - not geo-referenced.
- **`w1-overload` needed tuning** (task 17's flag). Demand alone gave 2 teleports out of 275 inserted vehicles (0.7%), which is under the 1% threshold. Each blocked arm adds about one teleport per 300 s, because the queue's waiting time restarts when it shuffles forward. The world now blocks both loaded arms (WC and SC) for the whole window. With seeds 1, 2, 3, 7 and 42 it gives 4 teleports out of 128 inserted (3.1%) and an 82.3% backlog every time. The thresholds are unchanged.

## Task 6: options and output semantics confirmed in the binary

- **Options.** Every option in design §6.1 and §6.3 exists in 1.28.0, and every default the design relies on matches. Two documentation slips are corrected:
  - `--device.ssm.probability` defaults to `-1` (off), not `0`;
  - `--device.ssm.measures` defaults to empty.
- **(a)** With `write-unfinished`, tripinfo rows = `vehicleTripStatistics.count` = `vehicles.inserted`, and never-inserted vehicles do not appear. Without it, rows = arrived vehicles.
- **(b)** `inserted + waiting` = departures due before the end. `loaded` also counts vehicles read ahead: 2 extra with `--end 79800`. This confirms D1.
- **(c)** Every edgeData interval holds the same edge set. The last interval is cut at `end` (for example 79,800–80,050), so the interval count is `ceil((end - begin) / period)`. E2 detectors follow the same rule.
- **(d)** Unfinished trips have `arrival`, `arrivalPos` and `arrivalSpeed` = -1 and an empty `arrivalLane`. Only some carry `vaporized="end"`. So `finished` is derived from `arrival != -1`, not from `vaporized`.
- **(e)** Sentinels that become null:
  - tripinfo `arrival`, `arrivalPos` and `arrivalSpeed` (unfinished trips);
  - E2 `meanSpeed` and `meanTimeLoss` (intervals with no vehicle).

  edgeData writes no -1. On edges with no traffic it **omits** `speed`, `density`, `flow`, `occupancy`, `traveltime`, `waitingTime`, `timeLoss` and the other rate attributes; these become null.
- **(f) Schema changes from the docs-based design §7:**
  - edgeData gains `overlap_traveltime`, `lane_density`, `overlap_density`, `time_loss` and `speed_relative`;
  - `gate_queue` gains `mean_interval_halting_duration`, `max_interval_halting_duration` and `interval_halting_duration_sum`;
  - `stats` gains `emergency_braking`;
  - tripinfo uses `vType`, and its 21 attributes match the design exactly;
  - `teleported` appears in edgeData only when it is non-zero, and becomes 0 otherwise.
- **(g)** Validation: deviation 7.
- **(h)** SUMO's default motorcycle vType is 0.9 m wide (length 2.2 m, minGapLat 0.6 m). The benchmark's sublane measurement points are therefore 0.9 m and 0.45 m.
- **(i)** SSM writes `conflict(begin, end, ego, foe)` with child elements `minTTC`, `maxDRAC` and `PET`, each carrying `position`, `speed`, `time`, `type` and `value`. A measure SUMO did not compute is written `NA` (PET was `NA` in every golden conflict), and becomes null. With every vehicle equipped, `w1` gives 176 conflicts.
- **(j)** With MESO, all 106 arrived vehicles have one exit time per route edge. SUMO's output header carries a generation timestamp, which is why MESO rows are hashed rather than files.

## Tasks 7–10

- `timewin.py` uses a fixed `+08:00` timezone object, so no conversion reads `TZ`. The tests repeat every case under Asia/Tokyo, America/New_York and UTC.
- `rng.for_purpose` gives the same sequence in subprocesses run with `PYTHONHASHSEED` 0, 1 and 12345. A source scan finds no module-level `random.*` call.
- `bundles.py` also refuses these before SUMO starts:
  - a world whose condition, region or population differs from the variant's;
  - a network whose `<location>` projection contradicts `geo_referenced` (read by streaming, without loading the network);
  - a site missing from the network manifest;
  - a variant line belonging to another study.
- `assemble.py` writes options in SUMO's own section order, taken from `sumo --save-configuration`. Every file declares its schema (deviation 7). The expected files under `sim/tests/unit/expected/` were generated once and reviewed by hand (task 10 evidence), and the test compares bytes.
- `simkit run --model meso` exits 2 (R4.4). `simkit assemble --model meso` writes the world configuration.

## Task 11: fixtures

- `sim/tests/golden/variants.jsonl` holds three golden variants: `fe241ffbd111` (w1, seed 1), `160aadbd65e9` (w1, seed 2) and `3b91b6f5487d` (w1-overload, seed 1).
- `sim/tests/golden/configs/` holds two run-config overrides: `parquet.yaml` (golden test 3) and `ssm.yaml` (golden test 7).
- `sim/tools/record_fixtures.sh` recorded five cases into `sim/tests/fixtures/sumo-1.28.0/`. The `w1` XML, `w1` SSM and MESO configs run with **zero** SUMO warnings. The Parquet case gives only the three "experimental" notices, and the overload case only its four teleports, each logged twice (counts per fixture in docs/60, review follow-up).

## Task 12: provenance

- The digest comes from the container metadata endpoint itself, `${ECS_CONTAINER_METADATA_URI_V4}`, not from `/task`: the container's own response carries its `ImageID`. The test serves the documented response shape on localhost.
- The `fake_sumo` fixture replays the recorded outputs. It can also exit non-zero, drop or truncate a file, print a warning or N lines, or sleep (used to test SIGTERM).

## Task 13: the D9 outcome (XML vs Parquet)

On the golden run, the two paths give equal row counts in every table and **identical** `tripinfo` and `stats` tables. **Four values differ by 0.01** after normalisation:
- one `edgedata.distance` (XML 2436.09, Parquet 2436.08);
- two `gate_queue.max_jam_length_in_meters` (49.5 vs 49.51; 50.8 vs 50.81);
- one `gate_queue.jam_length_in_meters_sum`.

SUMO writes 32-bit floats to Parquet, so a value that sits on a 2-decimal rounding boundary rounds the other way. Under D9 the direct-Parquet path is therefore **not** used, and `sumo_output_format` stays `xml`. The unit test and golden test 3 encode that rule: equal tables, or the packaged config must be XML. Neither test is loosened.

## Tasks 14–16

- **Integrity** follows the task 6 rules:
  - tripinfo rows = `vehicleTripStatistics.count` = inserted (with `write-unfinished`);
  - every interval holds the same edge set, with `ceil((end - begin) / period)` intervals and the last one cut at `end`;
  - one detector row per detector per interval;
  - the conflicts row count equals the SSM output's.

  The teleport cross-check counts `Warning: Teleporting vehicle` lines only, because SUMO logs a second "ends teleporting" line for each teleport.
- **Gate:**
  - a share whose denominator is zero is `not_evaluated`;
  - `not_evaluated` never makes a run invalid and never counts as passed;
  - `cut_boundary` is `not_evaluated` until M4b installs its check.
- **`simkit run`:**
  - writes the four (or five) tables first, then the run record (the test spies on the write order);
  - on any failure, writes no record and logs exactly one `run_failed` line;
  - the default work directory was `/tmp/simkit/<variant_id>`, cleared before use. The review follow-up replaced it (deviation 16): see there. An explicit `--workdir` is never cleared.

## Task 17: golden tests

- **Free-flow probe fix.** In SUMO 1.28.0 a vehicle with no `departSpeed` is inserted at full speed: the first recording showed `probe_free` with `departSpeed=13.89`. That would not test acceleration, and design §13.1 asks for a start from standstill. The probe now sets `departSpeed="0"` (deviation 13). The w1 bundle was rebuilt and the fixtures re-recorded. The full host suite (185 tests) and task 11's check passed again on the new fixtures.
- **Expected values were derived before the run** (`sim/tests/golden/expected.yaml`):
  - free-flow duration 38 s ± 1 (observed 38.00);
  - maximum jam 6 vehicles ± 0;
  - maximum jam length 49.5 m, first written as ± 2.5 and made one-sided (49.5–52.0 m) by deviation 19. The task 13 fixture had already shown 49.5 m and 50.8 m before this file was written, and `expected.yaml` says so;
  - all three delivery lorries finished.

  `checked_by` is empty, for Ahmad to fill in during review.
- **Results:** all 7 golden tests pass in the image with CI's exact command, in about 8 s. Golden test 3 encodes D9: the four 0.01 differences mean the packaged config must stay XML, and it does.
- **Image change:** the image sets `PYTEST_ADDOPTS="-p no:cacheprovider"`, because `/opt/simkit` is not writable by the non-root user and pytest warned that it could not write its cache.

## Task 19: measurements (R11)

**Hardware:** AMD Ryzen 5 8645HS (6 cores, 12 threads), 15.3 GB RAM, Windows 11. The Docker Desktop VM had 12 CPUs and 7.4 GiB. A laptop core is not a 1-vCPU Fargate task; the Fargate figure comes from M4's first study.

**Benchmark** (synthetic, never a study input):
- `netgenerate` 12×12 grid, 250 m edges, 2 lanes, 13.89 m/s, guessed signals;
- `randomTrips.py` with seed 42 and period 0.2 s over one hour: 18,001 trips;
- **peak 2,017 running vehicles**, inside the session range of 1,000–5,000 (FS › Workload brief). The first attempt already landed in range;
- base run: 17,993 inserted, 3 waiting, 0 teleports.

| Setting (median of 3 fresh processes) | Wall time per simulated hour | Real-time factor | Peak memory | vs sublane off |
| --- | --- | --- | --- | --- |
| Sublane off | 46.1 s | 78.0 | 105.0 MB | — |
| `--lateral-resolution 0.9` (SUMO's default motorcycle width) | 80.0 s | 45.0 | 108.0 MB | 1.74× |
| `--lateral-resolution 0.45` (half of it) | 87.9 s | 40.9 | 109.6 MB | 1.91× |
| SSM on every vehicle (TTC, DRAC, PET) | 208.1 s | 17.3 | 405.1 MB | 4.51× |

- **XML-to-Parquet conversion** of tripinfo, edgedata and stats takes 0.83 s per run (median of 3).
- **Image size:** see task 20 (final build).
- **What this means for the open questions:**
  - A 6-hour session at this load takes about 4.6 minutes on one laptop core with sublane off, or about 8 minutes at 0.9 m.
  - Memory stays near 110 MB, so the 4 GB task size has room to spare.
  - Equipping every vehicle with SSM costs 4.5× the run time and about 4× the memory, which bears on OQ-16.
  - The sublane values are measurement points, not a chosen value (OQ-6).

## Review follow-up (Kiro review of PR #6, Claude Opus 5.5)

The second Kiro review read the code more closely. These defects were fixed; each change is also a deviation below.

- **World routes could not load back into a session** (deviation 15). SUMO writes vehroute output in arrival order, so loading it as session routes skipped 24 of 106 vehicles with only "should be sorted" warnings (docs/60). The world config now sets `--vehroute-output.sorted true` (a new SUMO option, default false). Golden test 6b proves the MESO output loads as session routes with nothing skipped.
- **Unsorted route files are refused** (exit 2). SUMO skips out-of-order vehicles with only a warning.
- **Departures before the session's begin are counted.** SUMO drops them with no warning at all: 42 of 113 for a window starting at 22:05 on `w1` (docs/60). The number goes into `inputs.world.departures_before_begin` in the run record, and into a `warning` log line. This is OQ-1 (no warm-up) made visible, not solved.
- **Default work folder** (deviation 16). It is now a fresh temporary folder per run, instead of `/tmp/simkit/<variant_id>`, which was cleared at start; variant ids repeat across studies, so two runs on one host could have deleted each other's scratch files. The folder is removed after a completed run, and kept after a failure, with its path in the `run_failed` log line. Its name comes from `tempfile.mkdtemp`, which uses an unseeded random suffix. A unit test runs one variant twice with the default folder: the two folders differ, and the run records are identical apart from timing, so the name reaches no record field. It does reach the `run_failed` log line; whether that is acceptable under AGENTS §4 is question 2 under "Review of PR #8".
- **Skipped vehicles fail the run.** If SUMO logs "Route file should be sorted by departure time" for any input, including files that hooks add later (M4b's cut, M5b's deliveries), the run exits 5: SUMO skipped vehicles. Before, the warning was only counted. Golden test 6c proves it with real SUMO 1.28.0 and a hook-added file (docs/60).
- **Halting-speed threshold.** The record now holds SUMO's exact 5/3.6 m/s, not 1.39.
- **SSM results are marked uncalibrated** (deviation 17): `sumo.ssm_results` is `off` or `uncalibrated`, as sumo.md › Outputs requires until OQ-16 is answered.
- **ECS metadata** (deviation 18): up to 3 attempts, with a short backoff, before exit 3.
- **Golden jam length** (deviation 19): the tolerance is now one-sided, 49.5 to 52.0 m, as its own derivation says (the jam can only be longer than 49.5 m). It was ±2.5.

### Findings for M4b and M5b (no M2 change)

- **SUMO's vehroute output names vehicle types but defines none.** A session that loads world routes needs the type definitions from M5b's persona files, through the personas hook, or from the world bundle. Golden test 6b supplies them by hand.
- **World vehicles still running at the world's end are not written** unless `--vehroute-output.write-unfinished` is set. Whether a world needs them is M4b's call.
- **Departures before begin.** With no warm-up, a session starts on an empty network. The run record now shows how many vehicles that drops. The run stays valid, so KPIs from a late-starting session flatter the plan until OQ-1 is answered.
- **Memory of sorted output.** `--vehroute-output.sorted` makes SUMO hold each route until every earlier-departing vehicle has finished. On the golden world it wrote all 106 arrived vehicles (golden test 6b checks this). In a region world, one early vehicle that stays on the road holds back everything after it, so the world task's memory must allow for that. Sorting the file after the run is the alternative.
- **The order and pre-begin checks read the world file.** When M4b's `cut()` returns `cutRoutes.py` output, the count describes the world, not the cut. The skipped-vehicle guard still catches an unsorted cut file.
- **Flows.** `bundles` counts a flow without `begin` from 0 s. It refuses, with exit 2, flows without `end` and random periods such as `exp(...)`. It does not check whether SUMO applies the same defaults. World vehroute output contains no flows.

### Limits of the measurements (task 19)

- The benchmark has passenger cars only (`randomTrips.py` defaults), so the sublane overhead was measured with no motorcycles to filter.
- The ~110 MB peak comes from a synthetic grid with traffic ramping up from empty.
- Neither figure sizes a real Klang Valley session or a Fargate task; that is M4's first study.

## Review of PR #8 (Kiro, Claude Opus 5.5)

Fixed. None of these changes the plan, so none is a new deviation:

- **A crash (exit 1) now names its work folder** in the `run_failed` line, like every other failure. Before, the folder was kept but nothing said where.
- **The work-folder test checks the real risk.** The old test put a sentinel at the old fixed path, which the new code never uses, so it would have passed with a fixed folder name. The new test runs the same variant twice with the default folder and asserts two different folders, both removed, and identical records. With the code deliberately changed to a fixed name, it fails (docs/60).
- **The skipped-vehicle guard is tested against real SUMO** (golden test 6c). A hook returns the world's routes with `lorry_3` moved out of order. SUMO 1.28.0 skips it with the warning the guard matches, and the run exits 5 with no record. The unit test fed a hand-written line; this one uses SUMO's own (docs/60).
- **Test names in the evidence.** The final unit run in docs/60 is now verbose, so each task's tests appear by name.

Needs attention (AGENTS §6.3). These are Ahmad's calls; nothing below was changed:

1. **Deviations 15–20 were made, then recorded.** §6.3 says to stop and ask first. Each is listed with its reason in the table below; approve or reverse each.
2. **The work folder's name is random.** `tempfile.mkdtemp` picks an unseeded suffix. It keeps two runs of the same variant on one host apart, and it reaches no output or record field, but it does appear in the `run_failed` log line. Is that acceptable under AGENTS §4, or should the folder take a fixed name from study id and variant id and refuse to start when that folder already exists?
3. **Two run-record fields are optional under `schema_version: 1`** (deviation 17). A missing `sumo.ssm_results` validates, and `null` in `inputs.world.departures_before_begin` cannot say whether the count was not computed or could not be counted (a probability flow). The alternative is to make both required and bump to `schema_version: 2`.
4. **Exit 5 on a skipped vehicle stops a whole sweep** (deviation 20) if a hook writes an unsorted file for every variant: retries repeat the same failure, and the map's tolerated failure percentage is exceeded. Keep exit 5, which makes M4b and M5b sort their files, or mark such a run invalid through the gate instead?

## Follow-up after M1: run records on one line

M1 (PR #9) defines the Glue table `runs` over `runs/study_id=<id>/<variant_id>.json`, read with the OpenX JSON SerDe, as Ahmad decided for OQ-6. That SerDe reads one JSON object per line, but `record.to_json` wrote the record indented (`model_dump_json(indent=2)`), across 188 lines for the golden run. Athena queries on `runs` would therefore fail. Ahmad chose to keep OpenX and fix M2 (M1 docs/50, Needs attention 1).

- **Change.** `record.to_json` now writes the record compactly, on one line, followed by a newline (`model_dump_json()`). The content, the key order, the schema (`schema_version: 1`) and the S3 key are unchanged. JSON escapes line breaks inside string values, so a record always takes exactly one line.
- **One writer.** `record.write` (called once, from `cli.py`) is the only code that writes a run record, and it goes through `to_json`.
- **Not a deviation.** Design §8 sets the record's fields, not its formatting (its example is formatted for reading). Every reader in simkit and its tests parses the whole file with `json.loads`, so none depended on the indentation.
- **Test.** `test_record_is_one_json_object_on_one_line`:
  - a run's record file ends in its only newline, contains no carriage return, and parses back to the same record;
  - a record whose `integrity_warnings` hold strings with LF, CR and CRLF still takes one line (a Hadoop line reader splits on all three).

  With the old `indent=2` restored, the test fails (188 newlines). Output in docs/60.
- **Checks.** CI's host step (ruff and 195 unit tests) and its golden step (9 golden tests in the image, `--network none`) pass. Output in docs/60.
- **No records in the old format exist.** The bucket is created only by M1's data stack, which only `deploy-dev` deploys. Every `deploy-dev` run so far was skipped (docs/60). M1's smoke task, which Ahmad runs later, writes compact JSON as well (`json.dumps`).

### Review of PR #10 (Kiro, Claude Opus 5.5)

- **Fixed.**
  - The mutation transcript was abridged: one command was not echoed, and the restore step showed a placeholder. docs/60 now holds the script and its complete output. The mutation restores with `git checkout` and compares blob hashes with the committed file.
  - The test did not assert the absence of `\r`; it now does, with LF, CR and CRLF inside string values.
- **Not verified here, and why.** Whether Athena's OpenX SerDe parses a record into M1's generated columns cannot be checked without AWS. That covers map keys such as `--seed` and `net.net.xml.gz`, a JSON `study_id` key that is also the partition column, and nested structs. A valid record that does not match a struct type may come back as NULL fields rather than an error. M4 registers the partitions and runs the first queries, and its spec should include a query on `runs` that checks a known record's fields.

## Deviations

| # | Task | Plan | What was done | Why |
| --- | --- | --- | --- | --- |
| 1 | 1, 3 | Candidate B is the wheel on `python:3.12-slim`, with no GUI libraries (design §2) | Added six Debian runtime libraries with apt: `libx11-6` 2:1.8.12-1, `libxext6` 2:1.3.4-1+b3, `libxrender1` 1:0.9.12-1, `libgl1` 1.7.0-1+b2, `libatomic1` 14.2.0-19, `libexpat1` 2.9.0-1~deb13u1 | The wheel's `sumo`, `duarouter`, `netconvert` and `netgenerate` link these from the system (`ldd`: "not found"), so `sumo` would not start without them. They are X11 and GL client libraries, not a GUI stack. They are **not pinned to versions**: `apt-get` installs whatever Debian 13 carries on build day (versions on this build: see docs/60, task 1), so a rebuild can pick up a security update. Pinning exact Debian versions would break the CI image build whenever Debian replaces a package. Every run records the image digest it used. |
| 2 | 1 | `probe_image.sh` | Also wrote `probe_inside.sh` (steps inside the candidate) and `probe_compare.py` (row counts with pyarrow) | Neither candidate has pyarrow, so the comparison runs in a separate `python:3.12-slim` container. |
| 3 | all | Commands written for POSIX/Ubuntu | Scripts that bind-mount set `MSYS_NO_PATHCONV=1` and convert host paths with `cygpath` when it exists | The build host is Windows with Git Bash. On Ubuntu both are no-ops. |
| 4 | all | — | Added `sim/.gitattributes` (LF for everything under `sim/`; gzip and Parquet binary) and `sim/.gitignore` | This checkout uses `core.autocrlf=true`. Shell scripts run in Linux containers, and committed fixtures carry SHA-256 hashes, so both must stay byte-exact. |
| 5 | 4 | `conflicts` columns `begin`, `end` (design §7) | `conflict_begin`, `conflict_end` | `END` is an Athena reserved word; the task 4 reserved-word test caught it. |
| 6 | 14 | R5.8: any format warning on the Parquet path fails the run | The exact "Column based formats are still experimental" notice is allowed; any other format warning fails | SUMO writes that notice on every Parquet run (task 1). |
| 7 | 6, 10 | Design §6.1: with `SUMO_HOME` set, the default `--xml-validation local` validates inputs | SUMO validates **only files that declare their schema** (`xsi:noNamespaceSchemaLocation`). An undeclared file with a misspelled attribute runs with exit 0. simkit therefore declares the schema in every file it writes, and the golden route files declare it too. netconvert and SUMO outputs declare theirs already. The network itself is not validated (`--xml-validation.net` defaults to `never`); that default is left as it is, with no new option | Found by check (g), confirmed in the binary. The behaviour stays within R1.7's intent. |
| 8 | 2 | — | Ruff line length 120; `sim/tools/*` is exempt from E501 | One-line PASS/FAIL report strings in task scripts. |
| 9 | 2–14 | — | Added helper scripts: `sim/tools/host_checks.sh` (CI's host steps in `python:3.12-slim`), `build_golden.py` (reproducible golden bundles), `record_fixtures.sh` (task 11 recordings) and `make_edited_fixtures.py` (task 14 edited copies); plus `sim/tests/golden/variants.jsonl` and `sim/tests/golden/configs/` | The host's Python is 3.13; committed bundle hashes and fixtures must be reproducible; the golden tests need the override configs inside the image. |
| 10 | 5 | `w1-overload`: demand far beyond what the junction can pass | Same, plus a blocking stop at the end of each loaded arm (WC, SC) | Demand alone gave 0.7% teleports, under the 1% threshold (task 5 notes). |
| 11 | 6 | Design §7 column lists | Columns added or adjusted per the task 6 findings (edgeData +5, gate_queue +3, stats +1, nulls for omitted or NA values) | The real 1.28.0 output. |
| 12 | 15 | Design §8: each gate check is `{"name", "value", "threshold", "passed": bool}` | `{"name", "status": passed / failed / not_evaluated, "value", "threshold", "reason"}` | R7.5 needs a third state that is neither passed nor failed. |
| 13 | 17 | Golden world `w1`: free-flow probe "from standstill" | `departSpeed="0"` set explicitly on `probe_free` | SUMO 1.28.0 inserts at full speed by default (task 17 notes). |
| 14 | 3, 17 | — | The image sets `PYTEST_ADDOPTS="-p no:cacheprovider"` | Non-root user; `/opt/simkit` is read-only to it. |
| 15 | review | Design §6.3 world options | Added `--vehroute-output.sorted true` | Without it a session skips out-of-order world vehicles with only a warning. |
| 16 | review | Design §4.1: `--workdir` defaults to `/tmp/simkit/<variant_id>` | A fresh temporary folder per run; nothing is ever cleared | Variant ids repeat across studies. |
| 17 | review | Design §8 run record | Added `sumo.ssm_results` and `inputs.world.departures_before_begin`, both optional, so a `schema_version: 1` record without them stays valid | sumo.md › Outputs (uncalibrated SSM), and a silent SUMO drop made visible. |
| 18 | review | Design §8: an unreadable endpoint exits 3 | Exits 3 after 3 attempts | One slow response should not fail a run. |
| 19 | review | `expected.yaml`: 49.5 ± 2.5 m | One-sided, 49.5–52.0 m | Matches the derivation. |
| 20 | review | Design §10.1 integrity checks | "Route file should be sorted" in SUMO's log is a hard failure (exit 5) | SUMO skips those vehicles: input lost. |
