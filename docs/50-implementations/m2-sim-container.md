# M2 Simulation container: completion report (stage 50)

Built by Claude Code (Opus 5.5) from `.kiro/specs/m2-sim-container/` as merged in PR #3, task by task. The verification output for every task is in `docs/60-evidence/m2-sim-container.md`.

## Summary

All 20 tasks in `tasks.md` are done. CI's host step passes (ruff and the unit tests), and so does its golden step (9 golden tests in the image), with `ci.yml` unchanged. These are local runs of the same commands; the final output is in docs/60 › "Final runs after the PR #8 review fixes".

- **Base image:** the `eclipse-sumo` 1.28.0 wheel on `python:3.12-slim`, 351,597,079 bytes compressed (final, task 20).
- **Done-when:**
  - two golden runs are hash-identical;
  - runtime and sublane overhead are measured (task 19);
  - MESO runs on the golden network, with identical vehroute rows across two runs.
- **Deviations:** 20, listed in "Deviations". The three to read first:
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
- **Flows.** `bundles` counts a flow without `begin` from 0 s. It refuses, with exit 2, flows without `end` and random periods such as `exp(...)`. It does not check whether SUMO applies the same defaults. World vehroute output contains no flows. Ticket #39 measured this on 12 Dec 2026 and changed what `bundles` does with a flow without `begin`, so the first and third sentences describe the code before that ticket: see "Ticket #39: how SUMO 1.28.0 expands flows" in this file.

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

## Ticket #39: how SUMO 1.28.0 expands flows (12 Dec 2026)

A fix on M2, made in the AIOps loop (batch `aiops/m2-fix`) in three rounds, and a fourth that changed text only (the sub-section "After the loop's review of round 3"). Until this ticket nothing checked that SUMO expands a `<flow>` the way `simkit.bundles.flow_times` and `departure_stats` count it ("Flows", under "Findings for M4b and M5b"). A new golden module, `sim/tests/golden/test_m2_flows.py`, now measures it in the image. SUMO and simkit disagreed on a flow without `begin`, on a `number` flow, on a `vehsPerHour` flow, and on a `period` flow whose times are not exact in binary floating point or whose `begin`, `end` or `period` is not a whole number of milliseconds. `flow_times` now refuses a flow without `begin` and computes the `period`, `vehsPerHour` and `number` forms in whole milliseconds, which is what SUMO did in every run measured. Each of a `begin`, an `end` and a period is converted once to whole milliseconds: the float product of the value with 1000 goes to the nearest whole number, and up where that product is exactly on a half (rule 8 states it in full). Round 2's first result sent a product on a half to the even whole number; kiro-reviewer measured that SUMO sends a value with such a product up, and the fix is part of this section ("A value exactly halfway between two milliseconds", below). Round 3 changed no code. The loop's review of round 2 found, by measurement, that this section and the code's comments worded the rule wider than SUMO or simkit behave: a value written as a decimal half, such as 16.0005, is not always exact in binary floating point, and it goes where its float product lies, which can be below the half. Round 3 measured such values, added them to the golden module and corrected the sentences ("A value written as a decimal half", below).

Every value in the test is an invented test value on an invented network: one edge of 50 m, one lane, 13.89 m/s. None is a real road or a real traffic figure.

Each statement about SUMO in this section says what it rests on:
- **measured:** a block of docs/60, "Ticket #39", shows it, for SUMO 1.28.0 in the image;
- **SUMO's documentation:** read on the page cited, not run. The site describes the development version, not 1.28.0: "This Documentation is continuously updated and always refers to the latest development version" (https://sumo.dlr.de/docs/index.html);
- **not known:** neither.

The lists below cover the forms measured. None of them claims to cover every form of flow.

### What was read from SUMO, and why

- **The vehicles SUMO made** are the rows of the tripinfo output (`--tripinfo-output`): one row per vehicle that entered the network and arrived. The statistics output's `loaded` alone is not that number, because it also counts vehicles read ahead of the run's end (`sim/tools/confirm_semantics.py`, `check_b`). So every run must end with `loaded` = `inserted` = the tripinfo rows and `running` = `waiting` = 0, and the test asserts it.
- **The departure time a flow gave a vehicle** is tripinfo's `depart` minus `departDelay`, read in whole milliseconds from a run with `--precision 3`.
  - `depart` is the step on which the vehicle entered. With the default step of 1 s that is a whole second after the begin.
  - `departDelay` is how long after its scheduled time that was.
  - Measured: the vehicle due at 22.5 s entered at 23.0 s.
  - SUMO's documentation: `depart` is "The real departure time (the time the vehicle was inserted into the network)" and `departDelay` is "The time the vehicle had to wait before it could start his journey" (https://sumo.dlr.de/docs/Simulation/Output/TripInfo.html).
- **The comparison is exact.** Each value `flow_times` returns must equal SUMO's milliseconds / 1000 with `==`. simkit's value is never rounded first: on `main` the second vehicle of the `vehsPerHour="7"` flow was due 0.3 ms before SUMO's, and that is a difference.
- **The run is complete.** Each flow runs twice from the same begin:
  - with no `--end`, where SUMO must stop by itself and say "All vehicles have left the simulation.";
  - with `--end 5000`, which is after every flow's `end` and which SUMO must reach.

  Both runs must hold the same rows. The second run is needed because SUMO stops the first as soon as the flow can make no more vehicles and the last one has arrived, which can be before the flow's `end` (measured: at 95 s for a flow with `end="110"`).
- **No vehicle waited for room.** Every `departDelay` is below one step, and every vehicle arrived before the next one entered.
- **The vehicles SUMO dropped** come from SUMO alone: the rows of a run that begins at or before the flow's `begin`, minus the rows of a run that begins later. The test then asks `departure_stats` for its count on the same file and the same begin.
- **No second copy of simkit's arithmetic.** The test parses the `<flow>` element out of the routes file it wrote for SUMO and gives it to the real `flow_times` and `departure_stats`. It holds no list of expected times.

### What SUMO did, case by case (measured)

"Due at" is the time the flow gave each vehicle. "simkit on `main`" is what `a0b265b`'s `bundles.py` returned for the same text; docs/60 has the failing run (block 4) and both columns side by side (block 5).

| Form | Flow | Simulation begin | SUMO 1.28.0: vehicles made, due at (s) | simkit on `main` | Agreed |
| --- | --- | --- | --- | --- | --- |
| 1. no `begin` | `end="100" period="30"` | 50 | 2: 50, 80. The same flow with `begin="50"`: 50, 80. With `begin="0"`: 60, 90 | `flow_times` [0, 30, 60, 90]; `before_begin` 2; `first` 0.0 | no |
| | the same | 65 | 2: 65, 95. With `begin="65"`: 65, 95. With `begin="0"`: 90 | [0, 30, 60, 90]; `before_begin` 3 | no |
| 2. `number`, a whole period | `begin="10" end="110" number="5"` | 0 | 5: 10, 30, 50, 70, 90 | the same list | yes |
| | the same | 45 | 3: 50, 70, 90 | `before_begin` 2 | yes |
| 2. `number`, a period that is not whole | `begin="10" end="910" number="21"` | 0 | 21: 10, 52.857, …, 309.999 (the eighth), …, 867.14 | 22 times: 10, 52.857142…, …, 310.0 (the eighth), …, 909.9999999999999 | no |
| | the same | 310 | 13: 352.856, …, 867.14, so 8 dropped | `before_begin` 7 | no |
| | `begin="10" end="110" number="7"` | 0 | 7: 10, 24.285, 38.57, 52.855, 67.14, 81.425, 95.71 | 10, 24.2857…, 38.5714…, …, 95.7142… | no |
| 3. `period`, whole | `begin="10" end="100" period="30"` | 0 | 3: 10, 40, 70 | the same list | yes |
| | the same | 45 | 1: 70 | `before_begin` 2 | yes |
| | the same | 40 | 2: 40, 70 | `before_begin` 1 | yes |
| 3. `period`, not dividing `end` − `begin` | `begin="10" end="100" period="40"` | 0 | 3: 10, 50, 90 | the same list | yes |
| | the same | 55 | 1: 90 | `before_begin` 2 | yes |
| 3. `period`, half a second | `begin="10" end="60" period="12.5"` | 0 | 4: 10, 22.5, 35, 47.5 (entered at 10, 23, 35, 48) | the same list | yes |
| 3. `period`, not exact in binary floating point (P1) | `begin="0" end="246" period="16.4"` | 0 | 15: 0, 16.4, …, 229.6. None at 246, the flow's `end` | 16 times, the last 245.99999999999997 | no |
| 3. the same period, a longer flow (P2) | `begin="0" end="300" period="16.4"` | 0 | 19: 0, 16.4, …, 246.0, …, 295.2 | 19 times, the sixteenth 245.99999999999997 | the count yes, the times no |
| | the same | 246 | 4: 246.0, 262.4, 278.8, 295.2, so 15 dropped | `before_begin` 16 | no |
| 4. `vehsPerHour`, a whole period | `begin="10" end="100" vehsPerHour="120"` | 0 | 3: 10, 40, 70 | the same list | yes |
| | the same | 45 | 1: 70 | `before_begin` 2 | yes |
| 4. `vehsPerHour`, a period that is not whole | `begin="10" end="1810" vehsPerHour="7"` | 0 | 4: 10, 524.286, 1038.572, 1552.858 | 10, 524.2857142857143, 1038.5714285714287, 1552.8571428571431 | no |
| | the same | 600 | 2: 1038.572, 1552.858 | `before_begin` 2, which agrees; the times do not | no |
| 4. `vehsPerHour`, the count | `begin="0" end="3600" vehsPerHour="13"` | 0 | 14: 0, 276.923, …, 3323.076, 3599.999 (the last entered at 3600) | 13 times | no |

**A `begin`, an `end` or a `period` that is not a whole number of milliseconds** (measured in round 2; all from a simulation begin of 0). Each pair differs in one value. One ends in …0004, where the nearest millisecond is the one below; the other ends in …0006, where it is the one above.

| Form, and the value off the grid | Flow | SUMO 1.28.0: vehicles made, due at (s) | simkit on `main` | Agreed |
| --- | --- | --- | --- | --- |
| `period`, `begin` | `begin="10.0004" end="100" period="30"` | 3: 10, 40, 70 | 10.0004, 40.0004, 70.0004 | no |
| | `begin="10.0006" end="100" period="30"` | 3: 10.001, 40.001, 70.001 (entered at 11, 41, 71) | 10.0006, 40.0006, 70.0006 | no |
| `period`, `end` | `begin="10" end="100.0004" period="30"` | 3: 10, 40, 70. None at 100 | 4 times: 10, 40, 70, 100 | no |
| | `begin="10" end="100.0006" period="30"` | 4: 10, 40, 70, 100 | the same list | yes |
| `period`, `period` | `begin="10" end="60" period="12.5004"` | 4: 10, 22.5, 35, 47.5 | 10, 22.5004, 35.0008, 47.501200000000004 | no |
| | `begin="10" end="60" period="12.5006"` | 4: 10, 22.501, 35.002, 47.503 | 10, 22.5006, 35.0012, 47.5018 | no |
| `number`, `begin` | `begin="10.0004" end="110" number="5"` | 5: 10, 30, 50, 70, 90 | 10.0004, 30.000320000000002, … | no |
| | `begin="10.0006" end="110" number="5"` | 5: 10.001, 30.0, 49.999, 69.998, 89.997 | 6 times: 10.0006, …, 109.99999999999999 | no |
| `number`, `end` | `begin="10" end="110.0004" number="11"` | 11: 10, 19.09, 28.18, …, 100.9 | 10, 19.090945454545455, … | no |
| | `begin="10" end="110.0006" number="11"` | 11: 10, 19.091, 28.182, …, 100.91 | 10, 19.09096363636364, … | no |
| `vehsPerHour`, `begin` | `begin="10.0004" end="100" vehsPerHour="120"` | 3: 10, 40, 70 | 10.0004, 40.0004, 70.0004 | no |
| | `begin="10.0006" end="100" vehsPerHour="120"` | 3: 10.001, 40.001, 70.001 | 10.0006, 40.0006, 70.0006 | no |
| `vehsPerHour`, `end` | `begin="10" end="100.0004" vehsPerHour="120"` | 3: 10, 40, 70. None at 100 | 4 times: 10, 40, 70, 100 | no |
| | `begin="10" end="100.0006" vehsPerHour="120"` | 4: 10, 40, 70, 100 | the same list | yes |

**A `begin`, an `end` or a period exactly halfway between two milliseconds** (measured in the fixes after round 2's review; docs/60, block 8). Each pair differs in one value. One ends in …0625, which is 62.5 ms past a whole second, with an even millisecond below it; the other ends in …1875, which is 187.5 ms, with an odd one below. Both are whole sixteenths of a second, which binary floating point holds exactly, and so is their product with 1000; block 8 prints each product. The hourly period of `vehsPerHour="256"` is 3600 / 256 s = 14062.5 ms, and that of `vehsPerHour="153.6"` is 23437.5 ms as floats. The first sixteen flows ran from a simulation begin of 0.

| Form, and the value on a half | Flow | SUMO 1.28.0: vehicles made, due at (s) | simkit on `main` | Agreed |
| --- | --- | --- | --- | --- |
| `period`, `begin` | `begin="10.0625" end="100" period="30"` | 3: 10.063, 40.063, 70.063 | 10.0625, 40.0625, 70.0625 | no |
| | `begin="10.1875" end="100" period="30"` | 3: 10.188, 40.188, 70.188 | 10.1875, 40.1875, 70.1875 | no |
| `period`, `end` | `begin="10.062" end="100.0625" period="30"` | 4: 10.062, 40.062, 70.062, 100.062. The fourth is due at the millisecond below the half | the same list | yes |
| | `begin="10.187" end="100.1875" period="30"` | 4: 10.187, 40.187, 70.187, 100.187 | the same list | yes |
| `period`, `period` | `begin="0" end="100" period="14.0625"` | 8: 0, 14.063, 28.126, …, 98.441 | 0, 14.0625, 28.125, …, 98.4375 | no |
| | `begin="0" end="100" period="14.1875"` | 8: 0, 14.188, 28.376, …, 99.316 | 0, 14.1875, 28.375, …, 99.3125 | no |
| `vehsPerHour`, the hourly period | `begin="0" end="100" vehsPerHour="256"` | 8: 0, 14.063, 28.126, …, 98.441 | 0, 14.0625, 28.125, …, 98.4375 | no |
| | `begin="0" end="100" vehsPerHour="153.6"` | 5: 0, 23.438, 46.876, 70.314, 93.752 | 0, 23.4375, 46.875, 70.3125, 93.75 | no |
| `vehsPerHour`, `begin` | `begin="10.0625" end="100" vehsPerHour="120"` | 3: 10.063, 40.063, 70.063 | 10.0625, 40.0625, 70.0625 | no |
| | `begin="10.1875" end="100" vehsPerHour="120"` | 3: 10.188, 40.188, 70.188 | 10.1875, 40.1875, 70.1875 | no |
| `vehsPerHour`, `end` | `begin="10.062" end="100.0625" vehsPerHour="120"` | 4: 10.062, 40.062, 70.062, 100.062 | the same list | yes |
| | `begin="10.187" end="100.1875" vehsPerHour="120"` | 4: 10.187, 40.187, 70.187, 100.187 | the same list | yes |
| `number`, `begin` | `begin="10.0625" end="110" number="5"` | 5: 10.063, 30.05, 50.037, 70.024, 90.011 | 10.0625, 30.05, 50.0375, 70.025, 90.0125 | no |
| | `begin="10.1875" end="110" number="5"` | 5: 10.188, 30.15, 50.112, 70.074, 90.036 | 10.1875, 30.15, 50.1125, 70.07499999999999, 90.0375 | no |
| `number`, `end` | `begin="10.007" end="110.0625" number="11"` | 11: 10.007, 19.103, 28.199, …, 100.967 | 10.007, 19.102954545454544, … | no |
| | `begin="10" end="110.1875" number="11"` | 11: 10, 19.108, 28.216, …, 101.08 | 10, 19.107954545454547, … | no |
| `vehsPerHour`, the count over one hour | `begin="0" end="3600" vehsPerHour="256"` | 256: 0, 14.063, 28.126, …, 3572.002, 3586.065 | 256 times: 0, 14.0625, …, 3585.9375 | the count yes, the times no |
| | the same, from a simulation begin of 1800 | 128: 1800.064, 1814.127, …, 3586.065, so 128 dropped | `before_begin` 128, which agrees; the times do not | no |

**A `begin`, an `end` or a period written as a decimal half that is not a whole sixteenth of a second** (measured in round 3; docs/60, block 12, and block 3 for the module). Binary floating point does not hold such a value exactly, so its float is not the written value. "The float product" is `float(text) * 1000` as block 12 prints it (for the hourly period, `3600 / float(rate) * 1000`), and the first column says where it lies against the half the value is written on. Each flow has one such value and ran from a simulation begin of 0; two ran again from a later begin. The one `vehsPerHour` row is of another make: its rate is not exact in binary floating point, and its hourly period as written is a half. `main` fails 20 of the 23 tests on these flows (docs/60, block 4).

| Where the float product lies | Form, and the value | Flow | The float product | SUMO 1.28.0: vehicles made, due at (s) |
| --- | --- | --- | --- | --- |
| below the half | `period`, `begin` (an even millisecond below the half) | `begin="16.0005" end="100" period="30"` | 16000.499999999998 | 3: 16, 46, 76 |
| | `period`, `begin` (an odd one below) | `begin="16.0035" end="100" period="30"` | 16003.499999999998 | 3: 16.003, 46.003, 76.003 |
| | `period`, `end` | `begin="4.001" end="64.0015" period="30"` | 64001.49999999999 | 2: 4.001, 34.001. None at 64.001, the millisecond below the written half |
| | `period`, `period` | `begin="0" end="100" period="16.0005"` | 16000.499999999998 | 7: 0, 16, 32, 48, 64, 80, 96 |
| | `number`, `begin` | `begin="16.0005" end="116" number="5"` | 16000.499999999998 | 5: 16, 36, 56, 76, 96 |
| | `number`, `end` | `begin="28" end="128.0005" number="11"` | 128000.49999999999 | 11: 28, 37.09, 46.18, …, 118.9 |
| | `vehsPerHour`, `begin` | `begin="16.0005" end="100" vehsPerHour="120"` | 16000.499999999998 | 3: 16, 46, 76 |
| | `vehsPerHour`, `end` | `begin="4.001" end="64.0015" vehsPerHour="120"` | 64001.49999999999 | 2: 4.001, 34.001. None at 64.001 |
| | `period`, `begin`, with a period of 29.999 s | `begin="16.0005" end="100" period="29.999"` | 16000.499999999998 | 3: 16, 45.999, 75.998 |
| | | the same, from a simulation begin of 46 | | 1: 75.998, so 2 dropped |
| above the half | `period`, `begin` | `begin="16.0025" end="100" period="30"` | 16002.500000000002 | 3: 16.003, 46.003, 76.003 |
| | `period`, `end` | `begin="4.036" end="64.0365" period="30"` | 64036.50000000001 | 3: 4.036, 34.036, 64.036. The third is due at the millisecond below the written half |
| | `period`, `period` | `begin="0" end="100" period="16.0025"` | 16002.500000000002 | 7: 0, 16.003, 32.006, …, 96.018 |
| | `vehsPerHour`, the hourly period | `begin="0" end="600" vehsPerHour="18.432"` | 195312.50000000003 (3600 / 18.432 s is 195312.5 ms) | 4: 0, 195.313, 390.626, 585.939 |
| exactly on the half; the float lies below the written value | `period`, `begin` (an even millisecond below the half) | `begin="10.0025" end="100" period="30"` | 10002.5 | 3: 10.003, 40.003, 70.003 |
| | `period`, `begin` (an odd one below) | `begin="10.0055" end="100" period="30"` | 10005.5 | 3: 10.006, 40.006, 70.006 |
| | `period`, `end` | `begin="10.001" end="100.0015" period="30"` | 100001.5 | 4: 10.001, 40.001, 70.001, 100.001. The fourth is due at the millisecond below the written half |
| | `period`, `period` | `begin="10" end="60" period="12.5025"` | 12502.5 | 4: 10, 22.503, 35.006, 47.509 |
| | `period`, `begin`, with a period of 29.997 s | `begin="10.0025" end="100" period="29.997"` | 10002.5 | 4: 10.003, 40.0, 69.997, 99.994 |
| | | the same, from a simulation begin of 40 | | 3: 40.0, 69.997, 99.994, so 1 dropped |
| exactly on the half; the float lies above the written value | `period`, `begin` | `begin="10.0005" end="100" period="30"` | 10000.5 | 3: 10.001, 40.001, 70.001 |
| | `period`, `end` | `begin="10" end="100.0005" period="30"` | 100000.5 | 4: 10, 40, 70, 100 |
| | `period`, `period` | `begin="10" end="60" period="12.5005"` | 12500.5 | 4: 10, 22.501, 35.002, 47.503 |

### The rules these runs show, and the readings each input tells apart

All measured, for the forms measured:

1. **A flow without `begin` starts at the simulation begin, not at 0.** Neither simulation begin (50, 65) is a multiple of the period (30). "Starts at 0 and the earlier vehicles are dropped" would give 60, 90 and then 90, which is what the flow with `begin="0"` gave. SUMO gave 50, 80 and then 65, 95, the same as the flow with its `begin` written out as the simulation begin.
2. **A `number` flow makes exactly `number` vehicles, (`end` − `begin`) / `number` apart, with that period cut to a whole millisecond.**
   - 100 s / 5 gave 20 s. Dividing by `number` − 1 would give 25 s.
   - 100 s / 7 gave 14.285 s: the k-th vehicle was due at 10 + k × 14.285. Rounded would be 14.286, exact 14.2857…
   - 900 s / 21 gave 42.857 s and 21 vehicles. `main`'s float quotient gave 22 times and put the eighth at 310.0, where SUMO put it at 309.999; so SUMO dropped 8 vehicles from a run beginning at 310 and `main` counted 7.
3. **A `period` flow makes a vehicle at `begin` + k × `period` while that is below `end`.**
   - The `end` is excluded: 100 would have been a fourth vehicle of the whole-second case, 60 a fifth of the half-second case, and 246 a sixteenth of P1.
   - The count is not (`end` − `begin`) / `period`, rounded: 90 s / 40 s is 2.25, and SUMO made three vehicles, the last at 90.
   - A period of half a second is kept as it is; the vehicle enters on the next step.
   - SUMO applies this rule on its millisecond clock, and since round 2 so does simkit. `main` applied it in floats, and the two differed on a period such as 16.4 s (the section on that form, below).
4. **A `vehsPerHour` flow has the period 3600 / `vehsPerHour`, taken to a whole millisecond, and makes a vehicle while `begin` + k × period is below `end`.** The periods measured went to the nearest millisecond; rule 8 is about a period on a half.
   - 7 an hour gave 514.286 s. Cut would be 514.285, exact 514.2857…
   - 13 an hour gave 276.923 s, and 14 vehicles in one hour, because 13 × 276.923 = 3599.999 is below 3600.
   - 256 an hour is 14062.5 ms, exactly halfway; it gave 14.063 s, and 256 vehicles in one hour (rule 8).
5. **A simulation begin after the flow's `begin`:** the vehicles due before it are not made, a vehicle due exactly at it is made (`period="30"` from 40, and P2 from 246), and the rest keep their schedule (it does not restart at the simulation begin). For a `number` flow the dropped vehicles count towards `number`: 3 were made of 5.
6. **The periods SUMO used were whole milliseconds.** The runs wrote three decimals, and the k-th time was `begin` + k × the period at those three decimals, which a finer period would not give.
7. **A `begin`, an `end` or a `period` that is not a whole number of milliseconds goes to a whole millisecond, and the values measured that are not written on a half went to the nearest one.** Measured for `begin` and `end` in all three forms and for `period` in the `period` form, on values ending in …0004 and …0006 (the second table above). "Cut" would send both values of a pair down, and "always up" would send both up; SUMO sent …0004 down and …0006 up in every pair. A value written on a half is rule 8's.
   - **`begin`:** 10.0004 gave a first vehicle due at 10.000, and 10.0006 one due at 10.001 (it entered at 11 with a `departDelay` of 0.999).
   - **`end`, in the `period` and `vehsPerHour` forms:** with 100.0004 no vehicle was made at 100, so the end was 100.000 and is excluded; with 100.0006 one was, so the end was 100.001.
   - **`end`, in the `number` form:** with 110.0004 the eleven vehicles were 9.090 s apart (100000 ms / 11, cut), with 110.0006 they were 9.091 s apart (100001 ms / 11).
   - **`period`:** 12.5004 gave vehicles 12.500 s apart, 12.5006 gave 12.501 s.
   - **Not measured:** a negative `begin` or `end`, and a period finer than a millisecond. The briefs left both out.
8. **A value written on a half goes where the float product of the value with 1000 lies: up where that product is exactly on the half or above it, down where it is below.** This is the rule that every measured flow agrees with, and it is what `_ms` computes: the float product of the value with 1000 (for an hourly period, of the float quotient 3600 / `vehsPerHour`) goes to the nearest whole number, and up where the product is exactly on a half. The rule is about the product, not about the value as written. The values of the third table are whole sixteenths of a second, which binary floating point holds exactly. The values of the fourth table are not, the `vehsPerHour="18.432"` row apart (its hourly period as written, 195.3125 s, is a whole sixteenth of a second, and it is the float quotient 3600 / `vehsPerHour` that lies above it): the float of each lies a little below or above the written value, and its product lies in one of three places (docs/60, block 12, prints each float and each product). One measured input for each place:
   - **The product exactly on the half: up.** `begin="10.0625"` is a whole sixteenth of a second, its product is 10062.5, and the first vehicle was due at 10.063. `begin="10.0005"` is not: its float lies above the written value, the product is 10000.5, and the first vehicle was due at 10.001. The float of `begin="10.0025"` lies below the written value, the product is 10002.5 all the same, and the first vehicle was due at 10.003.
   - **The product below the half: down.** `begin="16.0005"` gives 16000.499999999998, and the first vehicle was due at 16.000.
   - **The product above the half: up.** `begin="16.0025"` gives 16002.500000000002, and the first vehicle was due at 16.003.

   **The values that are whole sixteenths of a second** (the third table above; docs/60, block 8, and block 3 on the files as they end). The product of each is exactly on the half. Measured for a `begin` and an `end` in all three forms, for a `period` in the `period` form and for the hourly period of a `vehsPerHour` flow. For such a product, "to the even millisecond" would send the …0625 value of each pair down and the …1875 value up; "to the odd one" the reverse; "down" would send both down. SUMO sent both up in every pair.
   - **`begin`:** 10.0625 gave a first vehicle due at 10.063, and 10.1875 one due at 10.188, in all three forms.
   - **`end`, in the `period` and `vehsPerHour` forms:** with a `begin` of 10.062 and an `end` of 100.0625 a fourth vehicle was made, due at 100.062. So the end was 100.063: at 100.062 it would have excluded that vehicle (rule 3). The same with 10.187 and 100.1875.
   - **`end`, in the `number` form:** from 10.007 to 110.0625 the eleven vehicles were 9.096 s apart (100056 ms / 11); an end of 110.062 would give 9.095 s. From 10 to 110.1875 they were 9.108 s apart (100188 ms / 11); an end of 110.187 would give 9.107 s.
   - **`period`:** 14.0625 gave vehicles 14.063 s apart, and 14.1875 gave 14.188 s.
   - **The hourly period:** `vehsPerHour="256"` gave 14.063 s and `vehsPerHour="153.6"` gave 23.438 s.
   - **In the count:** `begin="0" end="3600" vehsPerHour="256"` made 256 vehicles, the last due at 3586.065, and 128 of them from a simulation begin of 1800. A period of 14.062 s would make 257 in the hour and put 129 before 1800.

   **The values written as a decimal half that are not whole sixteenths of a second** (the fourth table above; docs/60, block 12, and block 3 for the module).
   - **A product below the half went down.**
     - `begin`: 16.0005 gave a first vehicle due at 16.000 in all three forms, and 16.0035 one due at 16.003.
     - `end`, in the `period` and `vehsPerHour` forms: with a `begin` of 4.001 and an `end` of 64.0015 no vehicle was made at 64.001. So the end was 64.001, which is excluded (rule 3); at 64.002 it would have let that vehicle in.
     - `end`, in the `number` form: from 28 to 128.0005 the eleven vehicles were 9.090 s apart (100000 ms / 11, cut); an end of 128.001 would give 9.091 s.
     - `period`: 16.0005 gave vehicles 16.000 s apart.
   - **A product above the half went up.** A `begin` of 16.0025 gave a first vehicle due at 16.003, and a `period` of 16.0025 vehicles 16.003 s apart. With a `begin` of 4.036 and an `end` of 64.0365 a third vehicle was made, due at 64.036, so the end was 64.037. `vehsPerHour="18.432"` gave 195.313 s; that row is of another make (rule 8): its hourly period as written, 195.3125 s, is a whole sixteenth of a second, and it is the float quotient 3600 / `vehsPerHour` that lies above it.
   - **A product exactly on the half went up, on whichever side of the written value the float lies.**
     - The float below the written value: a `begin` of 10.0025 gave a first vehicle due at 10.003, and 10.0055 one due at 10.006; with a `begin` of 10.001 and an `end` of 100.0015 a fourth vehicle was made, due at 100.001; a `period` of 12.5025 gave 12.503 s.
     - The float above the written value: a `begin` of 10.0005 gave 10.001; with a `begin` of 10 and an `end` of 100.0005 a fourth vehicle was made, due at 100.000; a `period` of 12.5005 gave 12.501 s.
   - **In the number dropped.** `begin="16.0005" end="100" period="29.999"` made vehicles due at 16.000, 45.999 and 75.998, and from a simulation begin of 46 only the third: 2 dropped. With the `begin` at 16.001 the second would be due at 46.000 and made. `begin="10.0025" end="100" period="29.997"` made 10.003, 40.000, 69.997 and 99.994, and from a simulation begin of 40 the last three: 1 dropped. With the `begin` at 10.002 the second would be due at 39.999 and dropped.
   - **The readings these flows tell from the rule,** each run as a changed copy ("Each comparison can fail"):
     - "the value as written, a half going up" (m14) would send 16.0005, 16.0035, 64.0015 and 128.0005 up;
     - "the value as written, a half going to the even millisecond" (m16) would send 16.0035 up and 10.0005 down, among others;
     - "the exact value of the float times 1000, a half going up" (m15) would send 10.0025, 10.0055, 100.0015 and 12.5025 down, because the float of each lies below the written half.
   - **Not measured:** a negative value on a half, a half in more than one value of a flow, and an hourly period whose float product lies below the half ("What was not measured").

### Whether simkit agreed, and the rule applied

- **A flow without `begin`** disagreed. SUMO's rule needs the simulation begin. `departure_stats` receives it, but `flow_times` is also called by M5b's `_movers` (`sim/simkit/scenario/check.py`, line 118), which has no simulation begin and is not changed in an M2 batch. Reading the flow's start as the run's begin would also let `fetch` accept such a flow in any world, where before it passed only in a world whose `depart_range_s` began at 0; that would change what a world bundle may hold. So the ticket's third rule applied: **simkit refuses the flow**, with `InvalidInput` (exit 2) and a message that names the routes file, the flow's id and the reason. kiro-orchestrator took this decision in round 1's sub-brief, and Claude Code's round 2 brief keeps it. The alternative is under "Proposed spec or rule changes" below.
- **The `number` and `vehsPerHour` forms** disagreed wherever the period is not a whole number of milliseconds, and in the count. SUMO's rule can be computed from the flow element alone, so the ticket's second rule applied: **simkit was brought in line with the measurement** in round 1. The two forms are computed in whole milliseconds, as integers.
- **The `period` form with `begin`, `end` and `period` all given** (the golden worlds' form) agreed on every case whose values are whole or half seconds: periods of 30 s, 40 s and 12.5 s, each from a whole-second `begin`. It disagreed on the two inputs with a period of 16.4 s (P1 and P2) and on five of the six inputs with a value off the millisecond grid. **In round 2 simkit was brought in line with the measurement here too:** the form is computed in whole milliseconds by the same code as the other two.
  - **Who decided.** Claude Code, the main orchestrator, in its round 2 brief, from the ticket's third acceptance criterion: "The test fails if `flow_times` and SUMO disagree on any of the four. If they disagreed on `main`, `flow_times` is corrected or refuses the case with exit 2, a host case in `sim/tests/unit/test_bundles.py` pins it, and docs/50 says which and why." The `period` flow is one of the four.
  - **Why round 1 had stopped before this form.** Claude Code's own instruction for round 1 was to stop before changing it, for one reason: line 246 of `main`'s `test_bundles.py` (`== 42`; line 247 now, below the import line this ticket added) and the golden fixtures would be in question. Round 1 measured that they are not: the committed cases with periods of 30 s and 40 s agree with SUMO in the times and in the number dropped, and the float effect needs a product that is not exact. Round 2 then showed by a run that `flow_times` returns for each of the twelve golden flows a list equal to `main`'s (below, "The golden worlds do not move").
- **A value off the millisecond grid.** The rule the measured flows agree with can be told (rules 7 and 8), so simkit follows it in all three forms: `_ms` takes the float product of a `begin`, an `end` and a `period` with 1000 to the nearest whole number, which for the values of rule 7 is the nearest millisecond. Round 1 had already written that for the `number` and `vehsPerHour` forms as a choice of its own; the measurement confirms it there, and round 1's code agreed with SUMO on all eight inputs of those two forms (docs/60, block 7, kept from round 2: the first run, on round 1's `bundles.py`, differs from round 2's run in no line of those two forms).
- **A value exactly halfway between two milliseconds** disagreed in round 2's first result, and on `main`. The rule the measured flows agree with can be told (rule 8), so **simkit was brought in line with the measurement**: `_ms` sends a float product that is exactly on a half up. The section "A value exactly halfway between two milliseconds" says what the code did before, who found it and who ordered the fix.
- **A value written as a decimal half that binary floating point does not hold exactly** agreed, on every flow round 3 measured: docs/60, block 12, whose first run was on round 2's files. So round 3 changed no code line (docs/60, block 13). What was wrong was the wording of the rule in this section and in the code's comments, and that no committed case told the rule the code follows from the readings beside it ("A value written as a decimal half", below).

Each of `begin`, `end` and the period is converted once to whole milliseconds by `_ms`, which rounds a float product; the hourly period is first a float quotient, 3600 / `vehsPerHour`. Where that product lies decides the millisecond, and with it which vehicle is the last and which falls before a run's begin: the product of `end="64.0015"` is 64001.49999999999, so the end is 64.001 and the vehicle due there is not made. From there on the three forms share one path in integers, and each time is divided by 1000 on the last line. So no float sum of a `begin` and k periods is compared with the `end` or with a run's begin, which is what `main` did.

Line 223 of M2's `design.md` ("Departures here means vehicles, trips, and flow `begin`/`end`") is unchanged and still true: `Departures.first` and `.last` are still the flow's `begin` and `end` attributes, as written. The design does not say what a flow without `begin` is; refusing it is new behaviour, recorded here and proposed for the design below.

### The `period` form on times that are not exact in binary floating point (measured)

kiro-reviewer raised this in its review of round 1's first result, and kiro-fix-lead measured it in round 1, outside the committed module. On `main`, `flow_times` computed `begin` + k × `period` in floats for this form. SUMO's times were whole milliseconds in every run (rule 6). A period of 16.4 s is not exact in binary floating point: 15 × 16.4 is 245.99999999999997 as a float, and exactly 246.

| Input (invented test values) | Simulation begin | SUMO 1.28.0 (measured) | simkit on `main` | simkit now |
| --- | --- | --- | --- | --- |
| P1: `begin="0" end="246" period="16.4"` | 0 | 15 vehicles: 0, 16.4, …, 229.6. None at 246, the flow's `end` | `flow_times`: 16 times, the last 245.99999999999997. One departure too many | 15 times, each equal to SUMO's |
| P2: `begin="0" end="300" period="16.4"` | 0 | 19 vehicles: 0, 16.4, …, 246.0, …, 295.2 | `flow_times`: 19 times, the sixteenth 245.99999999999997 | 19 times, each equal to SUMO's |
| P2 | 246 | 4 vehicles: 246.0, 262.4, 278.8, 295.2, so 15 dropped | `departure_stats(…, 246).before_begin`: 16. One dropped vehicle too many | `before_begin` 15 |

What `main`'s floats meant:
- **The count at the flow's `end`.** Where a vehicle would be due exactly at `end` and the float product falls just below it, `flow_times` listed a departure that SUMO does not make (P1).
- **The count before the run's begin.** Where a vehicle is due exactly at the run's begin and the float product falls just below it, `departure_stats` counted as dropped a vehicle that SUMO makes (P2). That count is `inputs.world.departures_before_begin` in the run record. M5b's `closed_edges` reads the same times (`_movers`).
- **The times.** 6 of the 15 paired times of P1 and 8 of the 19 of P2 were not equal to SUMO's milliseconds / 1000 under `==`, for example 49.199999999999996 against 49.2 (docs/60, block 4, prints both lists in full).
- **Not known:** how many real inputs `main` miscounted this way.

What was done about it, in round 2:
- `flow_times` computes the `period` form in whole milliseconds (`_ms_flow_times`): `begin`, `end` and `period` each to a whole millisecond by `_ms` (rule 8), one time for each k while `begin` + k × `period` is below `end`, each divided by 1000 at the end.
- P1 and P2 are cases of the committed golden module: P1 from 0, P2 from 0 and from 246. Both pass on the code as it ends and fail on `main`'s `bundles.py` (docs/60, blocks 3 and 4).
- Unit cases pin SUMO's fifteen and nineteen times and the 15 vehicles dropped from 246.

### A value exactly halfway between two milliseconds (measured)

**What round 2's first result did.** `_ms` used Python's `round()`, which sends a value exactly halfway between two whole numbers to the even one. Its docstring and this report called the half "not measured", a choice of simkit's. Claude Code's round 2 brief had left the halfway value as not asked for.

**Who found it.** kiro-reviewer, in its review of round 2's first result, by measurement: it ran the module's own `measure()` on values whose float product with 1000 is exactly on a half (whole sixteenths of a second) and saw SUMO send each one up. A whole `vehsPerHour` reaches the half: 3600 / 256 s is exactly 14062.5 ms.

**Who ordered the fix.** kiro-orchestrator, under the ticket's third acceptance criterion (quoted above, under "Whether simkit agreed"). The round 2 brief's "not asked for" set what had to be measured. Once the review had measured the half and found a wrong count, the criterion applied: `flow_times` and SUMO disagreed, so `flow_times` is corrected.

**Measured again before `_ms` was changed.** kiro-fix-lead ran the sixteen flows of the third table and the hour-long flow on round 2's first result (`bundles.py` sha256 `8a091462…`), then changed `_ms`, then ran the same command on the changed code, whose code lines are the final ones (docs/60, block 13). docs/60, block 8, kept from round 2, has that second run in full and the `diff` of the first run against it: SUMO's lines are the same in both.

| Input (invented test values) | Simulation begin | SUMO 1.28.0 (measured) | simkit, round 2's first result | simkit now |
| --- | --- | --- | --- | --- |
| `begin="0" end="3600" vehsPerHour="256"` | 0 | 256 vehicles, 14.063 s apart, the last due at 3586.065 | `flow_times`: 257 times, 14.062 s apart, the last 3599.872. One departure too many | 256 times, each equal to SUMO's |
| the same | 1800 | 128 vehicles, the first due at 1800.064, so 128 dropped | `departure_stats(…, 1800).before_begin`: 129. One dropped vehicle too many | `before_begin` 128 |
| `begin="10.062" end="100.0625" period="30"`, and the same with `vehsPerHour="120"` | 0 | 4 vehicles, the last due at 100.062 | 3 times. One departure too few | 4 times, each equal to SUMO's |
| `begin="10.0625"` with `end="100" period="30"`, with `end="100" vehsPerHour="120"` and with `end="110" number="5"` | 0 | the first vehicle due at 10.063 | the first at 10.062 | the first at 10.063 |
| `begin="0" end="100" period="14.0625"`, and `begin="0" end="100" vehsPerHour="256"` | 0 | 8 vehicles, 14.063 s apart | 8 times, 14.062 s apart | 14.063 s apart |
| `begin="10.007" end="110.0625" number="11"` | 0 | 11 vehicles, 9.096 s apart | 11 times, 9.095 s apart | 9.096 s apart |
| The eight flows with a value ending in …1875, and `vehsPerHour="153.6"` | 0 | the third table above | equal to SUMO's: the even millisecond is the upper one there | equal to SUMO's |

What round 2's first result meant:
- **No error, a wrong count.** On the hour-long flow `flow_times` held one departure that SUMO does not make, and `departures_before_begin` was one too high for a run beginning at 1800.
- **Worse than `main` on that flow.** `main`'s float loop returns 256 times on it and counts 128 before 1800 (docs/60, block 5). Its times are not SUMO's (14.0625 s apart), so `main` fails the two new cases on that flow as well (block 4).
- **Not known:** whether any real input holds a value on a half. The golden worlds hold none (the section "The golden worlds do not move").

What was done about it:
- `_ms` takes the whole millisecond below the product (`math.floor`) and adds one when the rest is 0.5 or more. For a product that is not negative both steps are exact in floats, so a product that is exactly on a half is told exactly, and no sum such as `scaled + 0.5` is rounded on the way.
- For a product that is not exactly on a half, the result is the one `round()` gave. The fix changes the result only where the product with 1000 is exactly on a half and the millisecond below it is even.
- Seventeen flows joined the golden module, the hour-long one also from 1800 (18 tests). Unit cases pin SUMO's times for the sixteen flows of the third table, and for the hour-long flow the 256 times, seven of them by value, and the 128 dropped.
- Two changed copies show that the cases can fail: m12 sends a product on a half to the even whole number, which is what the code did before this fix, and m13 sends it down ("Each comparison can fail").
- **A negative product on a half** was not measured. `_ms` sends it up too, which is a choice ("What was not measured").

### A value written as a decimal half that binary floating point does not hold exactly (measured in round 3)

**What round 2 left.** The code agreed with SUMO; two things around it did not hold.
- This section and the comments in `bundles.py` said that a value exactly halfway between two milliseconds goes up, and that no float product decides which vehicle is the last or which falls before a run's begin. Both were worded wider than SUMO or simkit behave. `_ms` rounds a float product, and for a value such as 64.0015 that product lies below the half: neither SUMO nor simkit makes the vehicle due at 64.001 in `begin="4.001" end="64.0015" period="30"`.
- No committed case told the rule the code follows from "the value as written is rounded". Every value on a half in round 2's module is a whole sixteenth of a second, where the two readings agree.

**Who found it.** kiro-reviewer and Claude Code, in the loop's review of round 2. Claude Code found the sentences on what floats decide and asked what SUMO does with a value written as a decimal half; kiro-reviewer measured it with the module's own `measure()`. That review's run is not in the repository, and every statement here rests on round 3's own run.

**Who ordered the fix.** Claude Code, in its round 3 brief, under the ticket's third acceptance criterion (quoted above, under "Whether simkit agreed"). SUMO and `flow_times` disagreed on no flow, so the brief ordered no change of code: it ordered the measurement, cases that can fail, and true sentences.

**Measured first.** kiro-fix-lead ran one script on round 2's files before any case or sentence of round 3 was written, and again on the files as they end. docs/60, block 12, has the final run in full and the `diff` of the first run against it, which shows the two hash lines and nothing else. The script ran 28 flows from a simulation begin of 0, two of them also from a later begin; for each value it prints the exact value of the float, the float product with 1000, and where that product lies against the written half.
- SUMO and `flow_times` agreed on all 28, in the count and in every time under `==`, and on both later begins in the number dropped.
- A product exactly on the half went up, a product below the half went down, and a product above it went up (rule 8, and the fourth table under "What SUMO did, case by case").
- No hourly period with a product below the half was found: of thirteen rates tried by arithmetic, eleven have their product on the half and two above it ("What was not measured").

What was done about it, in round 3:
- **No code line of `bundles.py` changed.** Its docstrings and comments did. docs/60, block 13, has the whole `diff` against round 2's file and a comparison of the two syntax trees without their docstrings: they are equal.
- Twenty-one flows joined the golden module, two of them also from a later simulation begin (23 tests). Their names begin with `product-` and say where the float product lies: `product-below-half-…`, `product-above-half-…`, `product-on-half-float-below-…` and `product-on-half-float-above-…`.
- Unit cases pin SUMO's times for the twenty-one flows and the number dropped for the two later begins. A script compared every pinned list and count with SUMO's lines in the final run of the module: all equal (docs/60, block 3).
- Three changed copies show that the new cases can fail: m14, m15 and m16, one for each reading beside the rule ("Each comparison can fail").
- The sentences on the rule, and on what floats decide, were corrected in this section, in `bundles.py` and in the two test files. The rule is stated in full in rule 8 above and in the docstring of `_ms`.

### The golden worlds do not move (shown by a run)

The golden worlds hold only `period` flows: `begin="79200" end="80100"` with periods of 30, 40 and 45 s in `w1` and `w2`, and 5 s in `w1-overload` (`sim/tests/golden/src/w1.rou.xml` lines 22 to 25, `w2.rou.xml` lines 14 to 17, `w1-overload.rou.xml` lines 25 to 28).
- One script in the image read the twelve `<flow>` elements out of those three files and gave each to `flow_times` of `main`'s `bundles.py` and of the final one. All twelve lists are equal under `==` and have the same text (docs/60, block 9).
- No test of `main` was edited. The line `assert fetch(root, v, tmp_path).departures_before_begin == 42` of `test_departures_before_begin_are_counted` in `sim/tests/unit/test_bundles.py` (line 246 on `main`, line 247 now; 42 departures before 22:05 on `w1`) is unchanged and passes, `main`'s 49 golden tests pass, and `check_bundles.py` finds the five bundles' hashes unchanged (docs/60, block 11, verifications 2 to 5).

### Files changed

- `sim/tests/golden/test_m2_flows.py` (new): 76 golden tests, 18 from round 1, 17 from round 2's first result, 18 from the fixes after its review and 23 from round 3.
  - `test_m2_flows_times_match_sumo`, 63 cases: the count and the times of each flow, run from a simulation begin at or before its `begin`. Round 2 added P1, P2 and the fourteen flows with a value off the millisecond grid; the fixes after its review added the sixteen flows with a value on a half and the hour-long `vehsPerHour="256"` flow; round 3 added the twenty-one flows of the fourth table.
  - `test_m2_flows_later_begin_drops_the_vehicles_due_before_it`, 11 cases: forms 2, 3 and 4 from a later simulation begin. Round 2 added P2 from 246; the fixes added the hour-long flow from 1800; round 3 added two flows with a `begin` written as a decimal half, from 46 and from 40.
  - `test_m2_flows_without_begin_starts_at_the_simulation_begin_and_simkit_refuses_it`, 2 cases (begin 50 and 65).
  - Round 2 also changed one line of `measure()`: it compares the end of the second run with the flow's `end` through `Decimal` on both sides, so that an `end` off the millisecond grid can be measured. The check itself is the same. The fixes after the review did not change `measure()` or any other helper, and neither did round 3: it added entries to `FLOWS` and `LATER` and text to the module's docstring and to the comment above `FLOWS`.
- `sim/simkit/bundles.py`:
  - `flow_times` refuses a `<flow>` with no `begin` attribute, whatever its rate attribute;
  - `_ms_flow_times` (new) computes the `period`, `vehsPerHour` and `number` forms in whole milliseconds, and `_ms` (new) takes the float product of a value in seconds with 1000 to the nearest whole number, up where the product is exactly on a half (rule 8). `flow_times` no longer holds a float loop;
  - `departure_stats` no longer reads a missing `begin` as 0, which on `main` made its order check speak ("0.0 after …"). It hands such a flow to `flow_times` first, so the missing `begin` is the reason given. Its docstring says so;
  - as before: the order of precedence (`period`, then `vehsPerHour`, then `number`; an attribute after the first one found is not parsed), the `None` for a flow with none of the three, the refusal of `period="exp(0.1)"` as non-numeric, the refusal of a flow without `end`, and the messages of those refusals;
  - round 3 changed docstrings and comments only (docs/60, block 13).
- `sim/tests/unit/test_bundles.py`: 189 cases appended under a "ticket #39" header (64 in round 1, 48 in round 2's first result, 33 in the fixes after its review, 44 in round 3), and one import line. They pin the times and counts the golden test measured, and the refusals. The last test pins what `main` returned for forms SUMO was not measured on, and says so. No test that `main` holds was edited. Round 3 also added five count assertions to one of the ticket's own tests (`test_flow_times_counts_and_boundaries_sumo_gave`) and corrected one comment and one docstring of round 2; no assertion that round 2 left was changed.

### Inputs whose result changed

Both columns are real output of one script run in the image on `main`'s `bundles.py` and on the final one (docs/60, "Ticket #39", block 5). The rows on a `begin`, an `end` or a `period` that is infinite or not a number were run in a container with a memory limit.

| Input | `main` | This change |
| --- | --- | --- |
| A flow without `begin`: `end="100" period="30"` | [0, 30, 60, 90] | `InvalidInput`: "has no begin: SUMO starts it at the simulation begin, so its departures cannot be read from the routes file" |
| The same with `probability="0.1"`, or with no rate attribute | `None` | the same refusal |
| `departure_stats` on that flow, begin 50 | `first` 0.0, `before_begin` 2 | the same refusal |
| `departure_stats`, that flow after a vehicle with `depart="20"` | `InvalidInput`: "not sorted by departure time … (0.0 after 20.0)" | the same refusal, for the missing `begin` |
| `begin="10" end="910" number="21"` | 22 times, the eighth 310.0, the last 909.9999999999999 | 21 times, the eighth 309.999, the last 867.14 |
| `departure_stats` on it, begin 310 | `before_begin` 7 | `before_begin` 8 |
| `begin="10" end="110" number="7"` | 10, 24.285714285714285, … | 10, 24.285, 38.57, 52.855, 67.14, 81.425, 95.71 |
| `begin="10" end="1810" vehsPerHour="7"` | 10, 524.2857142857143, … | 10, 524.286, 1038.572, 1552.858 |
| `begin="0" end="3600" vehsPerHour="13"` | 13 times | 14 times, the last 3599.999 |
| `number="0"`, `vehsPerHour="0"` | an uncaught `ZeroDivisionError` | `InvalidInput`: "needs an end and a positive period" |
| `number="2.5"` | 3 times: 10, 50, 90 | `InvalidInput`: "needs a whole number of vehicles, not number=2.5" |
| `begin="0" end="1" number="2000"` (half a millisecond apart) | 2000 times | `InvalidInput`: "needs an end and a positive period" |
| `begin="0" end="100" vehsPerHour="7200001"` (a period below half a millisecond) | 200001 times | the same refusal |
| `begin="inf"` or `begin="nan"`, with `end="110" vehsPerHour="120"` | no times | the same refusal |
| `begin="10" end="inf" number="5"`, `begin="-inf" end="110" number="5"` | no times | the same refusal |
| P1: `begin="0" end="246" period="16.4"` | 16 times, the last 245.99999999999997 | 15 times, the last 229.6 |
| P2: `begin="0" end="300" period="16.4"` | 19 times, among them 114.79999999999998 and 278.79999999999995 | 19 times, among them 114.8 and 278.8 |
| `departure_stats` on P2, begin 246 | `before_begin` 16 | `before_begin` 15 |
| `begin="0" end="2.1" period="0.7"` (not run in SUMO) | 4 times, the last 2.0999999999999996 | 3 times: 0, 0.7, 1.4 |
| The fourteen flows with a value off the millisecond grid, except the two with `end="100.0006"` | the float times of the second table above | SUMO's times of that table |
| The sixteen flows with a value on a half, except the four whose `end` is on the half in the `period` and `vehsPerHour` forms | the float times of the third table above | SUMO's times of that table |
| `begin="0" end="3600" vehsPerHour="256"` | 256 times, 14.0625 s apart, the last 3585.9375 | 256 times, 14.063 s apart, the last 3586.065 |
| `begin="10" end="110" vehsPerHour="1e-320"` (an hourly period beyond any float) | no times | `InvalidInput`: "needs an end and a positive period" |
| `begin="10" end="-inf" vehsPerHour="120"` | no times | the same refusal |
| `begin="10" end="-inf" period="30"`, `begin="inf" end="110" period="30"`, `begin="nan" end="110" period="30"` | no times | `InvalidInput`: "needs an end and a positive period" |
| `departure_stats` on `begin="inf" end="110" period="30"`, begin 50 | `first` inf, `before_begin` 0 | the same refusal |
| `begin="10" end="110" period="inf"` | no times | the same refusal |
| `begin="10" end="110" period="1e306"` (beyond any float once multiplied by 1000) | one time: 10.0 | the same refusal |
| `begin="0" end="1" period="0.0004"` (zero whole milliseconds) | 2500 times | the same refusal |

Unchanged, in the same run: `period="30"`, `period="40"` and `period="12.5"` from `begin="10"`, the golden worlds' `begin="79200" end="80100" period="45"` (and `departure_stats` on it from 79500: `before_begin` 7), `end="100.0006"` with `period="30"` or `vehsPerHour="120"`, the four flows whose `end` is on a half in the `period` and `vehsPerHour` forms (and `departure_stats` on `begin="10.062" end="100.0625" period="30"` from 40: `before_begin` 1), `departure_stats` on `begin="0" end="3600" vehsPerHour="256"` from 1800 (`before_begin` 128), `number="5"`, `number="5.0"`, `vehsPerHour="120"`, a negative `number`, a missing `end` (with `number`, and with `period`), `period="0"`, `period="-30"`, `period="nan"`, `end="nan"` with a `period`, `period` together with `number`, `vehsPerHour` together with `number`, all three together, `period="30" vehsPerHour="x" number="0"`, `perHour`, `probability` with a `begin`, a flow with a `begin` and no rate attribute, an empty interval (`begin` equal to `end`), and `period="exp(0.1)"`.

Not in that run, because `main` does not return on them by kiro-fix-lead's reading of its loop, and no agent ran them on `main`. On the final code each is refused with "needs an end and a positive period", and that was run, in a container with `--memory 2g` (docs/60, block 10). Each has a unit case:
- a `period` flow with `end="inf"`, and one with `begin="-inf"`;
- a `vehsPerHour` flow with `end="inf"`, and one with `begin="-inf"` (`-inf + k * period` is `-inf`, which is below any `end`, so `main`'s loop does not end).

In a run record, `inputs.world.departures_before_begin` can therefore differ from `main`'s for a world that holds a `number` or `vehsPerHour` flow, a `period` flow whose times are not exact in binary floating point, or a flow with a value off the millisecond grid, and only by the vehicles at such a boundary. For the golden worlds it does not (the section "The golden worlds do not move").

### Choices in the code that SUMO was not measured on

These are simkit's own choices, not SUMO's behaviour. Each of the five below has a unit case in `test_bundles.py` (`NO_PERIOD` and the test on a `number` that is not whole), and the docstring of `_ms_flow_times` names them:
- a `number` or `vehsPerHour` of zero is refused, like a negative one;
- a period that comes to zero whole milliseconds is refused, in all three forms;
- a `number` that is not whole is refused;
- a `begin` or an `end` that is infinite or not a number is refused, in all three forms;
- a period with no whole-millisecond value is refused: `period="inf"`, a period beyond any float once multiplied by 1000, and an hourly period beyond any float (`vehsPerHour="1e-320"`).

One more choice has no unit case: a negative float product that is exactly on a half goes up, as one that is not negative does (the docstring of `_ms` names it). SUMO was not run on a negative `begin` or `end`. For a value that is not negative the rule is no longer a choice: every measured flow agrees with it (rule 8).

### Inputs that do not return

`flow_times` builds the whole list of a flow's departures, whatever their number. An input with a finite but huge count therefore never returns, and the list grows until memory runs out. Found by kiro-reviewer.

| Input | `main` | This change | Run or read |
| --- | --- | --- | --- |
| `begin="10" end="1e305" number="1e305"` | does not return | accepted, does not return | Run once by kiro-reviewer in round 1, as kiro-orchestrator reports it. Both columns also by kiro-fix-lead's reading. Not run in round 2 |
| A `period` or `vehsPerHour` flow with a huge finite `end` (such as `end="1e300"`) | does not return | accepted, does not return | Read by kiro-fix-lead, not run |
| A `period` flow with `end="inf"` or `begin="-inf"` | does not return | refused | `main`: read by kiro-reviewer and kiro-fix-lead, not run. This change: run, in a container with a memory limit (docs/60, block 10) |
| A `vehsPerHour` flow with `end="inf"` or `begin="-inf"` | does not return | refused | The same |

What the one run cost, as kiro-orchestrator reports it: kiro-reviewer's probe ran in a container without a memory limit, and a container cannot be stopped from inside this loop's shell. It grew for about ten minutes until the kernel stopped it, with the host's memory and swap nearly used up. kiro-fix-lead ran no input that the code under test does not refuse and that cannot end, and gave every `docker run` of its own a memory limit (`--memory 2g`). The ticket's verifications are the exception: they are run as the ticket writes them, 2 and 5 directly and 3 and 4 through `host_checks.sh`.

What is left: a limit on how many departures one flow may expand to. That is a number nobody has chosen, and it is Ahmad's (proposal 4 below).

### What it means for M5b's closure checks

`sim/simkit/scenario/` is not changed. `_movers` (`sim/simkit/scenario/check.py`, lines 94 to 123) calls `flow_times` for every flow of the route files it is given (line 118), and `closures` (line 184) and `closed_edges` (line 212) read `_movers`.

Which files reach `_movers` as `route_files`, read in the code:
- `sim/simkit/assemble.py` line 152 builds the list: `route_files = hooks.cut(run, ctx, net) + hooks.deliveries(run, ctx)`. Line 154 passes it to `_scenario`, whose lines 217 and 221 pass it to `check.closures` and `check.closed_edges`.
- `hooks.cut` returns the world's routes file, `[ctx.inputs.routes_path]` (`sim/simkit/hooks.py`, lines 64 to 65). That is the file `fetch` has already run `departure_stats` on (`sim/simkit/bundles.py`, line 306).
- `hooks.deliveries` returns nothing, or `deliveries.rou.xml` (`hooks.py`, lines 100 to 112), which `sim/simkit/scenario/deliveries.py` writes as `<trip>` elements (line 126). It holds no flow.

What changes for the checks:
- **A flow without `begin`:** `_movers` now raises `InvalidInput` (exit 2), where before it took the flow to start at 0. By the list above, the only file with flows that reaches `_movers` is the world's routes file, and `fetch` refuses such a flow there first.
- **`closures`** does not read the departure times. It changes only through the refusals: a zero `number` or `vehsPerHour` is exit 2 instead of a crash, and the inputs under "Choices in the code" are refused. In a session those too are refused by `fetch` first.
- **`closed_edges`** counts each flow vehicle due before the closure ends. It now counts SUMO's millisecond times for all three forms, `period` flows included, so its count can differ from `main`'s by the vehicles at a boundary such as P2's.
- No M5b test was edited, and the whole host suite and M5b's golden tests pass (docs/60, block 11, verifications 2 and 3).

### Each comparison can fail

The new module was run against sixteen copies of the final `bundles.py`, each with one rule wrong. The copies lived under `/tmp/aiops-39-r3/changed/`, never in the worktree. Each was mounted read-only over both copies of `bundles.py` in the image (`/usr/local/lib/python3.12/site-packages/simkit/`, which `pytest` imports, and `/opt/simkit/simkit/`). `simkit:dev` was never built from a changed tree. docs/60 (block 6) has each copy's diff, its hash at both paths inside the container, and the failing run. Every row below is from round 3's run of that copy against the final module; the cases round 3 added fail under older copies too.

| Changed copy | The rule made wrong | Tests that failed (of 76) |
| --- | --- | --- |
| m1 | The refusal of a flow without `begin` removed, and the default `"0"` back | 2: `without_begin…[begin-50]`, `[begin-65]` |
| m2 | The `number` period rounded, not cut | 4: `times_match_sumo[number-cut-period-short]`, `[off-grid-number-begin-above-half]`, `[off-grid-number-end-below-half]`, `[product-below-half-number-end]` |
| m3 | The `vehsPerHour` period cut, not rounded | 7: `times_match_sumo[vehsPerHour-rounded-period]`, `[halfway-vehsPerHour-period-even-below]`, `[halfway-vehsPerHour-period-odd-below]`, `[halfway-vehsPerHour-count-in-one-hour]`, `[product-above-half-vehsPerHour-period]`, `later_begin…[vehsPerHour-rounded-period-begin-600]`, `[halfway-vehsPerHour-count-in-one-hour-begin-1800]` |
| m4 | The bound of a `period` flow made to include `end` | 9: `times_match_sumo[period-whole]`, `[period-half-second]`, `[period-inexact-in-binary-end-on-a-departure]`, `[off-grid-period-begin-below-half]`, `[off-grid-period-end-below-half]`, `[off-grid-period-period-below-half]`, `[product-below-half-period-end]`, `later_begin…[period-whole-begin-45]`, `[period-whole-begin-40]` |
| m5 | The bound of a `vehsPerHour` flow made to include `end` | 5: `times_match_sumo[vehsPerHour-whole-period]`, `[off-grid-vehsPerHour-begin-below-half]`, `[off-grid-vehsPerHour-end-below-half]`, `[product-below-half-vehsPerHour-end]`, `later_begin…[vehsPerHour-whole-period-begin-45]` |
| m6 | A `number` flow made to run to `end`, not to `number` vehicles | 8: `times_match_sumo[number-cut-period]`, `[number-cut-period-short]`, `[off-grid-number-begin-above-half]`, `[off-grid-number-end-below-half]`, `[halfway-number-begin-even-below]`, `[halfway-number-begin-odd-below]`, `[product-below-half-number-end]`, `later_begin…[number-cut-period-begin-310]` |
| m7 | "Before begin" made to include a vehicle due exactly at the begin | 14: `times_match_sumo[period-inexact-in-binary-end-on-a-departure]`, `[period-inexact-in-binary]`, `[vehsPerHour-count-in-one-hour]`, `[halfway-period-period-even-below]`, `[halfway-period-period-odd-below]`, `[halfway-vehsPerHour-period-even-below]`, `[halfway-vehsPerHour-period-odd-below]`, `[halfway-vehsPerHour-count-in-one-hour]`, `[product-below-half-period-period]`, `[product-above-half-period-period]`, `[product-above-half-vehsPerHour-period]`, `later_begin…[period-whole-begin-40]`, `[period-inexact-in-binary-begin-246]`, `[product-on-half-float-below-period-begin-period-29.997-begin-40]` |
| m8 | The number of vehicles of a `period` flow made (`end` − `begin`) / `period`, rounded | 17: `times_match_sumo[period-not-dividing]`, `[period-inexact-in-binary]`, `[off-grid-period-end-above-half]`, `[halfway-period-end-even-below]`, `[halfway-period-end-odd-below]`, `[halfway-period-period-even-below]`, `[halfway-period-period-odd-below]`, `[product-below-half-period-period]`, `[product-above-half-period-end]`, `[product-above-half-period-period]`, `[product-on-half-float-below-period-end]`, `[product-on-half-float-below-period-begin-period-29.997]`, `[product-on-half-float-above-period-end]`, `later_begin…[period-not-dividing-begin-55]`, `[period-inexact-in-binary-begin-246]`, `[product-on-half-float-below-period-begin-period-29.997-begin-40]`, `without_begin…[begin-65]` |
| m9 | The `period` form back in floats, as on `main` (`b + k * p < e`); the refusals of the millisecond path kept | 27: `times_match_sumo[period-inexact-in-binary-end-on-a-departure]`, `[period-inexact-in-binary]`, `[off-grid-period-begin-below-half]`, `[off-grid-period-begin-above-half]`, `[off-grid-period-end-below-half]`, `[off-grid-period-period-below-half]`, `[off-grid-period-period-above-half]`, `[halfway-period-begin-even-below]`, `[halfway-period-begin-odd-below]`, `[halfway-period-period-even-below]`, `[halfway-period-period-odd-below]`, `[product-below-half-period-begin-even-below]`, `[product-below-half-period-begin-odd-below]`, `[product-below-half-period-end]`, `[product-below-half-period-period]`, `[product-below-half-period-begin-period-29.999]`, `[product-above-half-period-begin]`, `[product-above-half-period-period]`, `[product-on-half-float-below-period-begin-even-below]`, `[product-on-half-float-below-period-begin-odd-below]`, `[product-on-half-float-below-period-period]`, `[product-on-half-float-below-period-begin-period-29.997]`, `[product-on-half-float-above-period-begin]`, `[product-on-half-float-above-period-period]`, `later_begin…[period-inexact-in-binary-begin-246]`, `[product-below-half-period-begin-period-29.999-begin-46]`, `[product-on-half-float-below-period-begin-period-29.997-begin-40]` |
| m10 | The float product cut to a whole number, not taken to the nearest: a `begin`, an `end` or a `period` off the millisecond grid goes down. The hourly period is kept rounded | 33: `times_match_sumo[off-grid-period-begin-above-half]`, `[off-grid-period-end-above-half]`, `[off-grid-period-period-above-half]`, `[off-grid-number-begin-above-half]`, `[off-grid-number-end-above-half]`, `[off-grid-vehsPerHour-begin-above-half]`, `[off-grid-vehsPerHour-end-above-half]`, `[halfway-period-begin-even-below]`, `[halfway-period-begin-odd-below]`, `[halfway-period-end-even-below]`, `[halfway-period-end-odd-below]`, `[halfway-period-period-even-below]`, `[halfway-period-period-odd-below]`, `[halfway-vehsPerHour-begin-even-below]`, `[halfway-vehsPerHour-begin-odd-below]`, `[halfway-vehsPerHour-end-even-below]`, `[halfway-vehsPerHour-end-odd-below]`, `[halfway-number-begin-even-below]`, `[halfway-number-begin-odd-below]`, `[halfway-number-end-even-below]`, `[halfway-number-end-odd-below]`, `[product-above-half-period-begin]`, `[product-above-half-period-end]`, `[product-above-half-period-period]`, `[product-on-half-float-below-period-begin-even-below]`, `[product-on-half-float-below-period-begin-odd-below]`, `[product-on-half-float-below-period-end]`, `[product-on-half-float-below-period-period]`, `[product-on-half-float-below-period-begin-period-29.997]`, `[product-on-half-float-above-period-begin]`, `[product-on-half-float-above-period-end]`, `[product-on-half-float-above-period-period]`, `later_begin…[product-on-half-float-below-period-begin-period-29.997-begin-40]` |
| m11 | The float product taken up to a whole number, not to the nearest: the same values go up | 17: `times_match_sumo[off-grid-period-begin-below-half]`, `[off-grid-period-end-below-half]`, `[off-grid-period-period-below-half]`, `[off-grid-number-begin-below-half]`, `[off-grid-number-end-below-half]`, `[off-grid-vehsPerHour-begin-below-half]`, `[off-grid-vehsPerHour-end-below-half]`, `[product-below-half-period-begin-even-below]`, `[product-below-half-period-begin-odd-below]`, `[product-below-half-period-end]`, `[product-below-half-period-period]`, `[product-below-half-number-begin]`, `[product-below-half-number-end]`, `[product-below-half-vehsPerHour-begin]`, `[product-below-half-vehsPerHour-end]`, `[product-below-half-period-begin-period-29.999]`, `later_begin…[product-below-half-period-begin-period-29.999-begin-46]` |
| m12 | A float product exactly on a half sent to the even whole number (Python `round()`), not up. This is what the code did before the fix after round 2 | 17: `times_match_sumo[halfway-period-begin-even-below]`, `[halfway-period-end-even-below]`, `[halfway-period-period-even-below]`, `[halfway-vehsPerHour-period-even-below]`, `[halfway-vehsPerHour-begin-even-below]`, `[halfway-vehsPerHour-end-even-below]`, `[halfway-number-begin-even-below]`, `[halfway-number-end-even-below]`, `[halfway-vehsPerHour-count-in-one-hour]`, `[product-on-half-float-below-period-begin-even-below]`, `[product-on-half-float-below-period-period]`, `[product-on-half-float-below-period-begin-period-29.997]`, `[product-on-half-float-above-period-begin]`, `[product-on-half-float-above-period-end]`, `[product-on-half-float-above-period-period]`, `later_begin…[halfway-vehsPerHour-count-in-one-hour-begin-1800]`, `[product-on-half-float-below-period-begin-period-29.997-begin-40]` |
| m13 | A float product exactly on a half sent down, not up | 27: `times_match_sumo[halfway-period-begin-even-below]`, `[halfway-period-begin-odd-below]`, `[halfway-period-end-even-below]`, `[halfway-period-end-odd-below]`, `[halfway-period-period-even-below]`, `[halfway-period-period-odd-below]`, `[halfway-vehsPerHour-period-even-below]`, `[halfway-vehsPerHour-period-odd-below]`, `[halfway-vehsPerHour-begin-even-below]`, `[halfway-vehsPerHour-begin-odd-below]`, `[halfway-vehsPerHour-end-even-below]`, `[halfway-vehsPerHour-end-odd-below]`, `[halfway-number-begin-even-below]`, `[halfway-number-begin-odd-below]`, `[halfway-number-end-even-below]`, `[halfway-number-end-odd-below]`, `[halfway-vehsPerHour-count-in-one-hour]`, `[product-on-half-float-below-period-begin-even-below]`, `[product-on-half-float-below-period-begin-odd-below]`, `[product-on-half-float-below-period-end]`, `[product-on-half-float-below-period-period]`, `[product-on-half-float-below-period-begin-period-29.997]`, `[product-on-half-float-above-period-begin]`, `[product-on-half-float-above-period-end]`, `[product-on-half-float-above-period-period]`, `later_begin…[halfway-vehsPerHour-count-in-one-hour-begin-1800]`, `[product-on-half-float-below-period-begin-period-29.997-begin-40]` |
| m14 | The value as written times 1000 in place of the float product, a half going up | 10: `times_match_sumo[product-below-half-period-begin-even-below]`, `[product-below-half-period-begin-odd-below]`, `[product-below-half-period-end]`, `[product-below-half-period-period]`, `[product-below-half-number-begin]`, `[product-below-half-number-end]`, `[product-below-half-vehsPerHour-begin]`, `[product-below-half-vehsPerHour-end]`, `[product-below-half-period-begin-period-29.999]`, `later_begin…[product-below-half-period-begin-period-29.999-begin-46]` |
| m15 | The exact value of the float times 1000 in place of the float product, a half going up | 6: `times_match_sumo[product-on-half-float-below-period-begin-even-below]`, `[product-on-half-float-below-period-begin-odd-below]`, `[product-on-half-float-below-period-end]`, `[product-on-half-float-below-period-period]`, `[product-on-half-float-below-period-begin-period-29.997]`, `later_begin…[product-on-half-float-below-period-begin-period-29.997-begin-40]` |
| m16 | The value as written times 1000 in place of the float product, a half going to the even whole number | 23: `times_match_sumo[halfway-period-begin-even-below]`, `[halfway-period-end-even-below]`, `[halfway-period-period-even-below]`, `[halfway-vehsPerHour-period-even-below]`, `[halfway-vehsPerHour-begin-even-below]`, `[halfway-vehsPerHour-end-even-below]`, `[halfway-number-begin-even-below]`, `[halfway-number-end-even-below]`, `[halfway-vehsPerHour-count-in-one-hour]`, `[product-below-half-period-begin-odd-below]`, `[product-below-half-period-end]`, `[product-below-half-vehsPerHour-end]`, `[product-above-half-period-begin]`, `[product-above-half-period-end]`, `[product-above-half-period-period]`, `[product-on-half-float-below-period-begin-even-below]`, `[product-on-half-float-below-period-period]`, `[product-on-half-float-below-period-begin-period-29.997]`, `[product-on-half-float-above-period-begin]`, `[product-on-half-float-above-period-end]`, `[product-on-half-float-above-period-period]`, `later_begin…[halfway-vehsPerHour-count-in-one-hour-begin-1800]`, `[product-on-half-float-below-period-begin-period-29.997-begin-40]` |

No changed copy passed. Where they come from:
- The ticket named four rules: the default `begin` (m1), the period of a `number` flow (m2), the period of a `vehsPerHour` flow (m3) and the bound of the loop (m4).
- m5, m6 and m7 were added in round 1 because the change brought a second bound and a count, and because the "before begin" comparison is what reaches the run record. m8 was added after round 1's review, with the `period="40"` case: it is the reading that case tells apart. It also fails the no-`begin` test from 65, which compares `flow_times` with SUMO on `begin="65" end="100" period="30"` on its way.
- m9, m10 and m11 are round 2's. m9 is what the form was before round 2. m10 and m11 are the two other readings of rule 7; the round 2 brief asked for m10, and m11 was added so that the …0004 cases are shown to fail too.
- m12 and m13 came with the fix after round 2's review. m12 is the reading of a product on a half that the code held before the fix, and kiro-orchestrator's brief asked for it; m13 is the reading "down". With round 2's first result no test told m12 from the code, which was kiro-reviewer's second finding: all 35 golden tests and all 136 unit tests of `test_bundles.py` passed whatever the rule at a half.
- m14, m15 and m16 are round 3's, and Claude Code's round 3 brief asked for them. Each puts another product in the place of the float product in `_ms`, and keeps its refusals of a value that is not finite (docs/60, block 6, runs block 10's inputs on each). They are three readings beside rule 8. Round 2's module could not tell m14 or m15 from the code: among its 53 tests no case had a value written as a decimal half that is not a whole sixteenth of a second, and each of the two fails only `product-…` tests. It told m16 from the code only by the half going to the even whole number, on the ten "halfway" tests that m12 fails too, and not by the value being taken as written.
  - **m14** (the value as written, a half going up) fails the nine `product-below-half-…` cases and the later-begin test from 46, and nothing else.
  - **m15** (the exact value of the float times 1000, a half going up) fails the five `product-on-half-float-below-…` cases and the later-begin test from 40, and nothing else.
  - **m16** (the value as written, a half going to the even whole number) fails the ten "halfway" tests that m12 fails, and thirteen of round 3's: those where the millisecond below the written half is even and SUMO went up, and those where it is odd and SUMO went down. One case fits those words and passes: `product-above-half-vehsPerHour-period`, because for an hourly period m16 takes the text of the float quotient, not the period as written (docs/60, block 6).

The `period` and `vehsPerHour` forms share the lines that round the period and build the times, so four replacements test `per_hour` inside the replaced line, so that each makes one form's rule wrong and not both: m3, m4, m5 and m8. The runs show it: m4 and m8 fail only `period` cases, m3 and m5 only `vehsPerHour` cases.

m10 and m11 change `_ms`, which the hourly period also goes through, so each also replaces the shared line to keep the hourly period rounded; that rule is m3's. Two of their replacements changed with `_ms` in the fix after round 2's review:
- the text they replace in `_ms` is now its last line, `return whole + (scaled - whole >= 0.5)`. They put the same wrong rules in its place as before: `math.floor(scaled + 1e-6)` (cut) and `math.ceil(scaled - 1e-6)` (up);
- the line that keeps the hourly period rounded used Python's `round()`. That would now make a second rule wrong, the half of the hourly period, so it is `math.floor(period * 1000 + 0.5)`: the float product to the nearest whole number, a product on a half going up.

m11 fails no case whose product is exactly on a half or above it, and that is as it must be: "always up" and "to the nearest, a product on a half going up" agree there. It fails the seven …0004 cases and every `product-below-half-…` case. m13 fails every case whose product is exactly on a half: the sixteen "halfway" flows and the hour-long one, and the eight `product-on-half-…` flows. m12 fails those of them with an even millisecond below the half.

The `period="40"` case does not fail under m4: with 10, 50 and 90 below an `end` of 100, including the `end` adds nothing.

Two inputs tell less apart than their names suggest, and the table shows it: 900 s / 21 rounds and cuts to the same millisecond, so the `number="7"` case, two of the off-grid `number` cases and `product-below-half-number-end` tell a cut period from a rounded one, and the `number="21"` case does not; and 3600 / 13 likewise, so for that form the `vehsPerHour="7"` case and the flows whose hourly period is on a half or above one tell the two apart, and the `vehsPerHour="13"` case does not.

### SUMO options

No SUMO option was added, removed or changed for runs; `sim/simkit/` builds those and only `bundles.py` changed there. The new test passes these in its own probes, each confirmed against `--help` in the image (docs/60, block 2):
- `sumo`: `--net-file`, `--route-files`, `--begin`, `--end` (the second run of each measurement only), `--no-step-log true`, `--verbose true`, `--precision 3`, `--seed 1`, `--tripinfo-output`, `--statistic-output`;
- `netconvert`: `--node-files`, `--edge-files`, `--output-file`.

The three measurements made outside the module (docs/60, blocks 7, 8 and 12) call the module's own `measure()`, so they pass the same options and no other.

### What was not measured

Not known for SUMO 1.28.0, each with what simkit does:
- **The `period="0.7"` inputs.** `begin="0" end="2.1" period="0.7"` and kiro-reviewer's example, `begin="0" end="100" period="0.7"` run from 63, were not run in SUMO. They are too dense for the module's checks: a vehicle takes about 5 s to cross the edge (measured: SUMO stopped at 95 s after the last vehicle entered at 90 s), so vehicles 0.7 s apart could not each arrive before the next one enters. The same float effect was measured on a period of 16.4 s instead. For the first input simkit now returns 0, 0.7 and 1.4, by the rule measured on the 16.4 s inputs.
- **A negative `begin` or `end`, and a period finer than a millisecond.** simkit rounds the float product of a negative value as it does that of a positive one, a product on a half going up, and refuses a period that comes to zero milliseconds ("Choices in the code"). Whether SUMO accepts a negative `begin` at all is not known.
- **A half in more than one value of a flow, and other values on a half than the ones run.** Run, each with one value on a half: sixteen flows whose value is a whole sixteenth of a second (ending in …0625 or …1875, or an hourly period of 3600 / 256 s or 3600 / 153.6 s), the hour-long flow, and round 3's twenty-one flows of the fourth table (twenty whose value is written as a decimal half that binary floating point does not hold exactly, and the `vehsPerHour="18.432"` flow, whose hourly period as written is on a half and whose float product lies above it). simkit takes every value through one rule, the float product to the nearest whole number and up from a product on a half (rule 8). That SUMO agrees on values that were not run is not measured.
- **An hourly period whose float product lies below the half.** None was found. Thirteen rates whose exact hourly period is a whole number of milliseconds plus a half were tried by arithmetic (docs/60, block 12, part 4: `460.8`, `256`, `153.6`, `92.16`, `51.2`, `30.72`, `18.432`, `10.24`, `6.144`, `3.6864`, `2.048`, `1.2288`, `0.73728`): eleven have their product exactly on the half and two above it. Measured in SUMO: on the half (`256` and `153.6` in the module, `51.2` in block 12) and above it (`18.432`).
- **A `begin`, an `end` or a `period` that is infinite, not a number, or beyond what SUMO's clock holds.** simkit refuses a value that is infinite, not a number, or beyond any float once multiplied by 1000. A finite value beyond SUMO's clock, such as `end="1e300"`, is accepted ("Inputs that do not return").
- **`perHour`**. `flow_times` does not read it: a flow with `perHour` and no `period`, `vehsPerHour` or `number` returns `None`, so `departures_before_begin` becomes `None`. The flow table on SUMO's documentation page (below) does not name it.
- **`probability`** and **`period="exp(…)"`**. simkit returns `None` for the first and refuses the second. A flow with `number`, `probability` and `end` is expanded by simkit as evenly spaced; SUMO's documentation describes random emission "until the specified number is reached" (https://sumo.dlr.de/docs/Simulation/Randomness.html).
- **A flow without `end`.** simkit refuses it. SUMO's documentation: "end of departure interval (if undefined, defaults to 24 hours)".
- **A `begin` written as a human-readable time or as `triggered`.** simkit refuses it as non-numeric.
- **Two rate attributes on one flow** (`period` with `number`, and the like). simkit's order of precedence is unchanged. SUMO's documentation calls `vehsPerHour`, `period` and `probability` exclusive of each other and states no rule for `number` with `period` or `vehsPerHour`.
- **A zero or non-whole `number`, and a zero `vehsPerHour`** (see "Choices in the code").
- **A value off the millisecond grid in a run that begins after the flow's `begin`,** and an hourly period together with a `begin` or an `end` off the grid. Each off-grid input, each of the sixteen halfway inputs and each of round 3's twenty-one was run from a simulation begin of 0, with one value off the grid. The exceptions are the hour-long `vehsPerHour="256"` flow, whose hourly period is on a half and which was also run from 1800, and round 3's two flows with a `begin` written as a decimal half and a period of 29.999 s or 29.997 s, which were also run from 46 and from 40.
- **A step length other than SUMO's default of 1 s, the mesoscopic model, and the sublane model.** The test runs SUMO's default microscopic model.
- **A flow given by `from` and `to` instead of a route, a flow in an additional file, and several flows in one file.**
- **Whether any world bundle in S3 holds a flow without `begin`.** This ticket uses no AWS. The golden worlds hold none, and this report says above that world vehroute output contains no flows.

### What SUMO's documentation says (read on 12 Dec 2026, not run)

From https://sumo.dlr.de/docs/Definition_of_Vehicles%2C_Vehicle_Types%2C_and_Routes.html, "Repeated vehicles (Flows)":
- `begin`: "first vehicle departure time". The table states no default; what a flow does without `begin` is not on the pages read.
- `end`: "end of departure interval (if undefined, defaults to 24 hours)".
- `vehsPerHour`: "number of vehicles per hour, equally spaced (not together with period or probability)".
- `period`: "if float is given, insert equally spaced vehicles at that period. …" and "(not together with vehsPerHour or probability)".
- `number`: "total number of vehicles, equally spaced".

Not found on the pages read (that page's flow and depart sections, and the pages on randomness, vehicle insertion, tripinfo output, statistic output and the `sumo` options): the spacing formula of a `number` flow, whether a vehicle can leave at `end`, what happens to a vehicle or flow due before the simulation's begin, any millisecond resolution of times, and how a period or a time is rounded. The measurement above is the only source for those.

### Proposed spec or rule changes (not made)

1. **M2 `design.md` §4.3, World bundle.** Add after the sentence on line 223: "It refuses a flow without `begin`: SUMO starts such a flow at the simulation begin, so its departures cannot be read from the routes file (measured, ticket #39)."
2. **The alternative to the refusal.** Follow SUMO for a flow without `begin`: `flow_times` takes the run's begin, `_movers`, `closures` and `closed_edges` in M5b's `check.py` pass it, and the spec says whether a world bundle may hold such a flow and how `depart_range_s` is checked for it. That needs a change under `sim/simkit/scenario/` and a decision on the world bundle, so it is not made here.
3. **`perHour`.** Decide whether `flow_times` should read it, after measuring what SUMO 1.28.0 does with it.
4. **Inputs that do not return.** Decide a limit on how many departures one flow may expand to, or count the departures before a run's begin without building the list. The limit is a number to choose, and it is Ahmad's; it is not chosen here.

### After the loop's review of round 3 (round 4, 29 Dec 2026: text only)

Claude Code and kiro-reviewer reviewed round 3 on 12 Dec 2026; both reviews are on the ticket. Neither found wrong behaviour. They left one sentence of docs/60 that says more than SUMO does when read alone, one missing test case and four smaller points. Ahmad decided on the ticket on 28 Dec 2026: a fourth round on text only, and the rest in a follow-up ticket.

Round 4 ran nothing and measured nothing. It changed no code and no test: `sim/simkit/bundles.py`, `sim/tests/golden/test_m2_flows.py` and `sim/tests/unit/test_bundles.py` are as round 3 left them, and every output in docs/60 is round 3's or older. Before the round, `main` at `c19e29a` was merged into the batch; the merge changed no file that this ticket changes. The runs of docs/60, "Ticket #39", were made on `a0b265b` and were not made again.

What round 4 changed, besides this sub-section and the pointer to it in the section's first sentence:
- **docs/60, block 8, "What it shows".** Its sentence that SUMO takes a value "to the nearest millisecond, and up from exactly halfway" is about values that binary floating point holds exactly. Read alone it says more than SUMO does (rule 8: `begin="16.0005"` went down). Blocks 7 and 8 are kept from round 2, so the sentence stays, and a dated note under it says how to read it. Block 7's sentence "to the nearest millisecond" has a note of the same kind.
- **docs/60, the head of the section.** It speaks of the batch's head on 12 Dec and of round 3's scratch folder in the past tense, says that the script that assembled the section is not in the repository, names round 4's two notes where it says that blocks 7 and 8 are kept, and has a bullet on round 4.
- **The `vehsPerHour="18.432"` row under rule 8.** It stands under "The values written as a decimal half that are not whole sixteenths of a second", and its hourly period as written is a whole sixteenth of a second. The line that reports it now says so.
- **What m16 fails** ("Each comparison can fail", and docs/60, block 6). The description fitted one case that m16 passes, `product-above-half-vehsPerHour-period`. The count of thirteen was right.

What ticket #89 carries ("fix(m2): pin the float quotient of an hourly period (vehsPerHour 51.2), and close what the reviews of #39 carried"), not done here:
- **No committed case pins the float quotient of an hourly period.** kiro-reviewer put the exact quotient of the float rate in the place of the float quotient 3600 / `vehsPerHour`, in memory: all 76 golden tests and all 213 unit tests of `test_bundles.py` passed. That run is not in the repository. By arithmetic, `begin="0" end="300" vehsPerHour="51.2"` tells the two apart: the float of the rate lies above 51.2 (docs/60, block 12, "review flow 11"), so the exact quotient of the float rate lies below 70.3125 s and would give vehicles 70.312 s apart, where SUMO's are 70.313 s apart. That flow is in block 12 only; it is not a case of the module.
- **The docstring of `flow_times`** says "as SUMO 1.28.0 makes them", which is wider than "in every flow measured", and its next sentence gives simkit's order among `period`, `vehsPerHour` and `number`. SUMO was not run on a flow with two of them.
- **The comment under the "ticket #39" header of `test_bundles.py`** describes the "product" cases in words that do not fit the `vehsPerHour="18.432"` case.
- **Unit cases** for an infinite `begin` or `end` with `number`, and for an `end` of `nan` or `-inf` and a `begin` of `nan` with `vehsPerHour`. The sub-section "Choices in the code that SUMO was not measured on" says that a `begin` or an `end` that is infinite or not a number is refused in all three forms; `NO_PERIOD` has no case for these inputs.

## Ticket #89: the float quotient of an hourly period, pinned (30 Dec 2026)

The follow-up to ticket #39, made in the AIOps loop (batch `aiops/m2-fix-2`) on Claude Code's brief for the ticket ("the brief"). No behaviour of `simkit` changed: in `sim/simkit/bundles.py` only the docstring of `flow_times` did. The flow `begin="0" end="300" vehsPerHour="51.2"`, which docs/60, "Ticket #39", holds in block 12 ("review flow 11"), became a case of the golden module and a unit pin. A changed copy of `bundles.py` shows that both fail under another reading of the hourly period. The docstring of `flow_times` and one comment of `test_bundles.py` were corrected, seven unit cases were added for refusals, and twelve sentences of this report and of docs/60 were corrected in place. The runs are in `docs/60-evidence/aiops-m2-fix-2.md` ("the batch's evidence file"), as entries written by `ops/aiops/evidence.sh` and cited here as `E<n>`; E1 to E20 ran on 30 Dec 2026 (UTC). docs/60, which is `docs/60-evidence/m2-sim-container.md`, got six of the twelve corrections and no new output. Every value in the new tests is an invented test value, and the two test files say so (the golden module on lines 9 and 10, the unit file on lines 277 and 568); none is a real road or a real traffic figure.

**The new case** is `hourly-quotient-on-half-rate-inexact`: that flow, run from a simulation begin of 0. It is the 64th entry of `FLOWS` in `sim/tests/golden/test_m2_flows.py` (line 274; its comment is lines 268 to 273, and the module docstring has a bullet for it on lines 38 to 40) and the 63rd entry of `MEASURED` in `sim/tests/unit/test_bundles.py` (lines 404 and 405; its comment is lines 400 to 403). Nothing was added to `LATER`.
- **What SUMO 1.28.0 made of it, and what simkit returned (E5: the new case alone, `1 passed, 76 deselected`; by the note before E5 in the batch's evidence file, run before the unit pin was written).** E5 holds the line `SUMO 1.28.0, flow 'begin="0" end="300" vehsPerHour="51.2"' from 0: 5 vehicles, due at [0.0, 70.313, 140.626, 210.939, 281.252], entered at [0.0, 71.0, 141.0, 211.0, 282.0]; it stopped by itself at 287.0`. The list of the unit pin (line 405) was copied from that line; by reading, the two lists are equal, and the line is the same as line 10051 of docs/60. E5's next line is `simkit: flow_times returned [0.0, 70.313, 140.626, 210.939, 281.252]; departure_stats(..., 0) returned Departures(first=0.0, last=300.0, count=1, before_begin=0)`.
- **What the changed copy `x1` returned for it (E14, E15):** `[0.0, 70.312, 140.624, 210.936, 281.248]`. `x1` takes the whole millisecond of an hourly period from the exact quotient of the float rate; the table of the copies has its code. E14's `FAILED` line holds both lists: "SUMO 1.28.0 made 5 vehicles at [0.0, 70.313, 140.626, 210.939, 281.252]; simkit.bundles.flow_times returned 5 times: [0.0, 70.312, 140.624, 210.936, 281.248]".
- **By arithmetic, not a run (no entry shows any of it):** the float of `51.2` lies above 51.2; the float quotient 3600 / 51.2 is exactly 70.3125 s; the float product of that quotient with 1000 is exactly 70312.5, on the half between two milliseconds; the exact quotient of the float rate lies below 70.3125 s. What the entries show is the two spacings: 70.313 s from SUMO and from `flow_times` (E5), and 70.312 s from `x1` (E14, E15).

**The changed copies** (S3 of the brief). Each is one file, `/tmp/aiops-89-r1/<copy>/bundles.py`, outside the repository. Each test run built `simkit:dev` from the worktree and, in the same command, mounted its copy read-only over both places the image keeps the file (`/usr/local/lib/python3.12/site-packages/simkit/bundles.py` and `/opt/simkit/simkit/bundles.py`). Both changed copies differ from the worktree's file on line 179 only, and there in the code: the trailing comment of the line stays (E8, E10). The code they replace is `step = _ms(period) if period > 0 else None`.

| Copy | The code on line 179 | SHA-256 | Golden module | Unit file | Ids that failed |
| --- | --- | --- | --- | --- | --- |
| `c0`, the passing control | unchanged | `7b5714e05c1cb1368cb2bd2dce630769c536b5baae396e71de6d8c0382794946`, which is also the worktree's file's (E7) | E12: `77 passed` | E13: `222 passed` | none |
| `x1`: the hourly period from the exact quotient of the float rate, a half going up | `step = ((math.floor(__import__("fractions").Fraction(3600000) / __import__("fractions").Fraction(per_hour) + __import__("fractions").Fraction(1, 2)) if per_hour is not None and math.isfinite(period * 1000) else _ms(period)) if period > 0 else None)` (E8) | `a4cf31902d0be55cf4757e324ee0664c0146924e7ea4c3b244ad59de4b419428` (E9) | E14: `1 failed, 76 passed` | E15: `1 failed, 221 passed` | E14: `test_m2_flows_times_match_sumo[hourly-quotient-on-half-rate-inexact]`. E15: `test_flow_times_are_the_times_sumo_gave[hourly-quotient-on-half-rate-inexact]` |
| `k1`, the failing control: the hourly period cut, not rounded, which is the replacement of ticket #39's copy `m3` (docs/60, line 3592) | `step = (int(period * 1000) if per_hour is not None else _ms(period)) if period > 0 else None` (E10) | `63582df1f3838a87f93a88b4e971b420102384561141d265de83cf57b64efb62` (E11) | E16: `8 failed, 69 passed` | E17: `8 failed, 214 passed` | E16 shows 3 of the 8 and E17 shows 5 of the 8; the bullet on `k1` names them |

- **Each of the six runs counts.** Its output ends with the path and the SHA-256 of the `bundles.py` that the process which ran the tests had imported. The path is `/opt/simkit/simkit/bundles.py` each time, and the hash is that of the run's own copy: E12 and E13 print E7's, E14 and E15 print E9's, E16 and E17 print E11's.
- **`x1` fails the new case and nothing else:** one test of the golden module's 77 (E14) and one of the unit file's 222 (E15). The other new unit id, that of `test_departures_first_and_last_stay_the_flows_begin_and_end`, passed under `x1`, by E15's count. That test asserts the flow's `begin`, `end` and count, not its times (lines 486 to 491 of the test file, by reading).
- **`k1` fails 8 tests in each file, by the result lines. Its `FAILED` lines do not all fit the 60 lines an entry shows.** E16 shows 3 of the 8: `test_m2_flows_times_match_sumo[hourly-quotient-on-half-rate-inexact]`, and `test_m2_flows_later_begin_drops_the_vehicles_due_before_it` for `[vehsPerHour-rounded-period-begin-600]` and `[halfway-vehsPerHour-count-in-one-hour-begin-1800]`. E17 shows 5 of the 8: `test_flow_times_are_the_times_sumo_gave` for `[product-above-half-vehsPerHour-period]` and `[hourly-quotient-on-half-rate-inexact]`, `test_flow_times_counts_and_boundaries_sumo_gave`, `test_flow_with_an_hourly_period_on_a_half_millisecond_has_the_count_sumo_made`, and `test_flow_without_an_end_or_a_positive_period_refused[begin="10" end="110" vehsPerHour="1e-320"]`. Of the eight ids that the two entries show, six are of tests that the two files hold at `HEAD` (by reading), so the route fails a changed copy on tests older than this ticket. The ids that the entries do not show are not named here. For `vehsPerHour="1e-320"` E17 shows `OverflowError: cannot convert float infinity to integer`. That is the control's own doing: it calls `int()` on an infinite product, where the code's `_ms` returns None and line 181 refuses (by reading).

**The docstring of `flow_times`** (`sim/simkit/bundles.py`, lines 196 to 199: four lines before and four after, quoted here with the lines joined).
- **Before:** "Departure times of a flow as SUMO 1.28.0 makes them, in whole milliseconds (`_ms_flow_times`), or None for a probability flow (random, not countable). The first of period, vehsPerHour and number that the flow carries decides; the others are not read. A flow without `begin` is refused: SUMO starts it at the simulation begin (measured, tests/golden/test_m2_flows.py; ticket #39)."
- **After:** "Departure times of a flow as SUMO 1.28.0 made them in every flow measured (`_ms_flow_times`), or None for a probability flow (random, not countable). Only the first of period, vehsPerHour and number that the flow carries is read. That order is simkit's own: SUMO 1.28.0 was not run on a flow that carries two of them. A flow without `begin` is refused: SUMO starts it at the simulation begin (measured, tests/golden/test_m2_flows.py; ticket #39)."
- **What the new words rest on, by reading:** "made them in every flow measured" are the words of the docstring of `_ms_flow_times` (lines 160 and 161). The order is that of lines 207 to 212. That SUMO was not run on a flow with two of the three is what the comment of `test_flow_forms_outside_the_measured_ones_keep_what_they_did` says (lines 613 to 615 of `test_bundles.py`); that test pins the order (lines 617 to 619).
- **No code line of `bundles.py` changed (criterion 7 of the brief).** E3 shows the file at `HEAD`, SHA-256 `c9403886a6d7bd6f3fc61626bafdf08b683af5ac998074c229825c0795be75db`, and the copy of it kept under `/tmp/aiops-89-r1/before/`. E18 is the whole `diff` of that copy against the file as it ends: `196,199c196,199`, the four old lines, the four new ones, and nothing else. E19 compares the two syntax trees, by the script that E20 shows whole (18 lines) with its hash. It prints `ast.dump with the docstrings: 51613 and 51680 characters: DIFFERENT`, which shows that the comparison can tell two files apart, and `ast.dump without the docstrings: 47734 and 47734 characters: EQUAL`. Both files have 314 lines (E19). Line 306 of `bundles.py`, which line 646 of this report cites, is the line it was (by reading).

**Seven unit cases for refusals,** additions only: entries of `NO_PERIOD` on lines 569 to 575 of `test_bundles.py`, under one comment (lines 567 and 568). With `number="5"`: `begin="10" end="inf"`, `begin="10" end="-inf"`, `begin="inf" end="110"` and `begin="-inf" end="110"`. With `vehsPerHour="120"`: `begin="10" end="nan"`, `begin="10" end="-inf"` and `begin="nan" end="110"`. `NO_PERIOD` held 32 entries at `HEAD` and holds 39 (counted in the file).
- **The line that refuses each, by reading (no entry shows it):** line 175 of `bundles.py`, `raise refusal`. `_ms` returns None for a value whose float product with 1000 is not finite (lines 150 to 152), so line 172 leaves `begin` or `end` as None and the condition on line 174 holds. That is before line 182 or line 191 builds the times. It is the `end` in the first, second, fifth and sixth of the seven, and the `begin` in the other three.
- **Where they pass.** `test_flow_without_an_end_or_a_positive_period_refused` (line 580) has one id for each entry of `NO_PERIOD` and expects the message "needs an end and a positive period". E13, the run on `c0`, shows `222 passed` and names the three ids with `vehsPerHour` as `PASSED`. E15 names all seven as `PASSED`; that run was on `x1`, which differs from the code on line 179 only (E8). E6 and E25 show `222 passed` on the host.
- **The header comment of `test_bundles.py`** (lines 276 to 286). The sentence corrected was: "A value written as a decimal half that binary floating point does not hold exactly went up or down with the float product of the value and 1000: the "product" cases". It is now: "A value written as a decimal half that binary floating point does not hold exactly, or an hourly period that as written is a half and whose rate it does not hold exactly, went up or down with the float product of the value, or of the float quotient 3600 / vehsPerHour, and 1000: the "product" cases". The sentence added: "An hourly period whose float quotient times 1000 is exactly on a half, while the exact quotient of the float rate lies below that half, went up: the "hourly-quotient" case (ticket #89)." No other word of the comment changed (by reading the `diff` of the file against `HEAD`). By reading, the corrected sentence fits the `vehsPerHour="18.432"` case: the comment above that case (lines 374 and 375) gives the float product of its hourly period as 195312.50000000003, above the half.

**Twelve sentences corrected in place** (criterion 8 of the brief), each by the fewest words: no other word of its line changed (by reading the word diff of the two files against `HEAD`). Each of the six lines of docs/60 stands outside a code block (by reading), and no output there changed.

| File | Line | Old words | New words |
| --- | --- | --- | --- |
| this report | 14 | "listed at the end." | "listed in "Deviations"." |
| this report | 203 | "at the end of this file." | "in this file." |
| this report | 467 | "The next section says" | "The section "A value exactly halfway between two milliseconds" says" |
| this report | 518 | "(the next section)." | "(the section "The golden worlds do not move")." |
| this report | 612 | "(the section above)." | "(the section "The golden worlds do not move")." |
| this report | 758 | "so the exact quotient lies below 70.3125 s" | "so the exact quotient of the float rate lies below 70.3125 s" |
| docs/60 | 1451 | "Three rounds." | "Rounds 1 to 3." |
| docs/60 | 1455 | "Their words are round 2's" | "Their words, but for round 4's note in each, are round 2's" |
| docs/60 | 1483 | "from the worktree as it ends, before every run" | "from the worktree as it was on 12 Dec 2026, before every run" |
| docs/60 | 2046 | "(the file `/tmp/aiops-39-r3/out/b3-module.txt` is the output above)" | "(the file `/tmp/aiops-39-r3/out/b3-module.txt` was the output above)" |
| docs/60 | 2094 | "`/tmp/aiops-39-r3/main/bundles.py` is `git show a0b265b:sim/simkit/bundles.py`." | "`/tmp/aiops-39-r3/main/bundles.py` was `git show a0b265b:sim/simkit/bundles.py`." |
| docs/60 | 9594 | "on the worktree as it ends." | "on the worktree as it was on 12 Dec 2026." |

**Sentences of the sections for ticket #39 that this ticket makes untrue.** They are not edited: those sections stay as that ticket left them, but for the twelve corrections. Line 757 of this report, which leads into four of them with the words "not done here", stays true of ticket #39.
- **Line 714:** "Measured in SUMO: on the half (`256` and `153.6` in the module, `51.2` in block 12) and above it (`18.432`)." The `51.2` flow is a case of the module now.
- **Line 749:** "`sim/simkit/bundles.py`, `sim/tests/golden/test_m2_flows.py` and `sim/tests/unit/test_bundles.py` are as round 3 left them". It is said of round 4, in the present tense. This ticket changed all three (E24).
- **Line 758:** "No committed case pins the float quotient of an hourly period." and "That flow is in block 12 only; it is not a case of the module." A golden case and a unit pin hold that flow now.
- **Line 759:** "says "as SUMO 1.28.0 makes them", which is wider than "in every flow measured"". The docstring now says "as SUMO 1.28.0 made them in every flow measured". The rest of that bullet stays true.
- **Line 760:** "describes the "product" cases in words that do not fit the `vehsPerHour="18.432"` case". The words were corrected.
- **Line 761:** "`NO_PERIOD` has no case for these inputs." It holds the seven now.
- **"As they end", "as it ends" and "the final"** in the sections for ticket #39 mean the files as that ticket left them, not the files as they are after this one. For `bundles.py` that is the file with the SHA-256 `c9403886...` (docs/60, line 1452), which E3 shows at `HEAD`. E7 shows another hash for the file as it ends, and E18 and E19 show that the two differ in one docstring only. The lines are 434, 492, 537, 545, 552, 572, 608 and 657 of this report, and 1452, 1456, 1469, 1475, 1478, 1556, 3070, 3072, 3080, 3568, 9454, 9456, 9513, 9843 and 10226 of docs/60. In blocks 7 and 8 of docs/60 the same words mean round 2's files, as line 1454 there says.
- **Counts that are ticket #39's own:** "76 golden tests" (line 557), "63 cases" (line 558), "189 cases appended" (line 568), "Tests that failed (of 76)" (line 659) and "all 76 golden tests and all 213 unit tests" (line 758). docs/60 holds such counts too, in its prose (for example lines 1469, 3568, 9608, 9763 and 9790, and the sixteen headings of block 6) and in its outputs. E1 and E2 show 213 and 76 before the first edit. As the files end, the golden module has 77 tests (E12), 64 of them cases of `test_m2_flows_times_match_sumo` (the entries of `FLOWS`, counted in the file), and the unit file has 222 tests (E13), 198 of them under the "ticket #39" header (189 and the nine new ids, by arithmetic). The table of "Each comparison can fail" and the sentences under it are about those 76 tests. Line 694 says "m13 fails every case whose product is exactly on a half" and names the cases; the new case, whose float product is exactly on a half too (by arithmetic), is not among them. Of ticket #39's sixteen copies none was run on the new case; only the replacement of `m3` was, in the copy `k1` (E16, E17).
- **`docs/50-implementations/aiops-m2-fix.md`, line 10,** says that the section for ticket #39 of this report runs "from line 274 to the file's end". This section follows that one, which is lines 274 to 761. That file is the record of another batch and is not edited.

**The searches for pointers by place** (criterion 10 of the brief), run after this section was written, on the files as they end. E30 gives a count only; which lines it counts is by reading.
- **E29, this report, the phrases "next section", "section above", "section below", "at the end", "last section" and "end of this":** 9 lines. Two stand above this section, and neither points to a section: line 262 ("a blocking stop at the end of each loaded arm") and line 491 ("each divided by 1000 at the end"). The other seven are lines of this section, which quote the phrases: five rows of the table of corrections (lines 799 to 803), this bullet (line 824) and the bullet on E31 (line 826). Lines 14, 203, 467, 518 and 612 held a pointer by place and hold none now.
- **E30, this report, the word "last":** 28 lines. 22 stand above this section, and none of them points to a section. Three name a place in a file under `sim/`, and each is still true by reading: "on the last line" of `_ms_flow_times` (line 470), "The last test" of `test_bundles.py` (line 568) and "its last line" of `_ms` (line 691). Line 472 names the attribute `.last`. The other eighteen speak of a vehicle, a time or an interval (lines 76, 130, 300, 324, 331, 414, 440, 452, 480, 507, 509, 530, 580, 584, 591, 594, 597 and 711). The other six are lines of this section: line 768 quotes E5, lines 824 to 826 are the three bullets on the searches, line 828 speaks of the last edit, and line 836 names the word. None of them points to a section.
- **E31, docs/60, the same six phrases and "last block":** two lines, 1460 ("blank lines at the end of an output") and 3076 ("at the end of each"). Neither points to a section. The word "last" alone was not searched there (see "For Ahmad to confirm").

**The verification** (S5 of the brief): its nine commands, run in order after the last edit, are the eleven entries E21 to E31. E29, E30 and E31 are the three searches.
- **E21, E22 and E23.** `git rev-parse HEAD` prints `b810970834fad2a3d0a249c139f1d0b5e13e0fa5`, the head the brief names; every change of this ticket is uncommitted. `git status --short --untracked-files=all` prints six lines: ` M` for this report, docs/60, `sim/simkit/bundles.py`, `sim/tests/golden/test_m2_flows.py` and `sim/tests/unit/test_bundles.py`, and `??` for the batch's evidence file. `git diff --check` prints nothing.
- **E24, `git diff --numstat`,** prints five lines, each with the lines put in, the lines taken out and the file: `88 6 docs/50-implementations/m2-sim-container.md`, `6 6 docs/60-evidence/m2-sim-container.md`, `4 4 sim/simkit/bundles.py`, `10 0 sim/tests/golden/test_m2_flows.py` and `21 3 sim/tests/unit/test_bundles.py`. In this report they are the six corrected lines and the 82 lines that this section adds (one blank line and its own 81). In docs/60 they are the six corrected lines. In `bundles.py` they are the four lines of the docstring. In the golden module nothing was taken out; the ten lines are 38 to 40 and 268 to 274. In the unit file, lines 281 to 283 of the header comment at `HEAD` were taken out and written again as lines 281 to 286; the other fifteen lines put in are 400 to 405 and 567 to 575.
- **E25, `bash sim/tools/host_checks.sh sim/tests/unit/test_bundles.py`:** `All checks passed!` from ruff, and `222 passed`. That is E1's 213 and nine new ids: two for the new entry of `MEASURED` (one of `test_flow_times_are_the_times_sumo_gave` and one of `test_departures_first_and_last_stay_the_flows_begin_and_end`) and seven for the new entries of `NO_PERIOD`.
- **E26, `bash sim/tools/host_checks.sh`:** `All checks passed!` and `1152 passed, 126 deselected`. Before the first edit the same command gave `1143 passed, 125 deselected` (E4). The nine new unit ids make 1152. The new golden case, which that command leaves out (it passes `-m "not golden"` to pytest), makes 126.
- **E27 and E28.** `docker build -q -t simkit:dev sim && docker run --memory 8g --rm --network none simkit:dev pytest -m golden -v` gives `126 passed, 1152 deselected`: the two numbers of E26, crossed. `check_bundles.py` on `sim/tests/golden`, run in that image, prints five lines that end in `file hashes match`.

**For Ahmad to confirm.**
- **The brief changed three of the ticket's criteria.** (1) The ticket asks for the real output in M2's docs/60. The runs are in the batch's evidence file instead, as entries of the evidence script, which is what `ops/aiops/RULES.md` ("Evidence") asks of a fix batch; docs/60 got its six corrections and nothing else. (2) The ticket asks for a search of both reports for pointers by place, the word "last" among them. In docs/60 that word stands on 487 lines, 479 of them inside code blocks (counted in the file), so it was not searched there alone; the six phrases and "last block" were (E31). (3) The ticket asks that every `docker run` have its memory limit straight after `docker run`. That holds for the commands written for this ticket (E2, E5, E12 to E17, E27 and E28). `sim/tools/host_checks.sh` starts its own container without a memory limit (its line 13) and was run as it is (E1, E4, E6, E25 and E26); the brief says that this question is with Ahmad on ticket #90.
- **The name of the new case,** `hourly-quotient-on-half-rate-inexact`, is the one the brief suggested. Its prefix is of no family of the module ("off-grid", "halfway", "product"), so the sentences of the golden module that count the cases of a family stay true (its lines 30, 35, 185 and 193, by reading).
- **Choices in the code and the tests that the ticket does not settle.** The docstring of `flow_times` no longer says "in whole milliseconds": it was kept to four lines so that no other line of `bundles.py` moved, and the docstring of `_ms_flow_times`, which it names, says it. Its words "decides; the others are not read" became "Only the first … is read". The comment of the new golden case stands inside `FLOWS`, directly above its entry. The module docstring has a bullet of its own for the case and calls its kind "hourly-quotient". The corrected sentence of the header comment names both the hourly period as written and the float quotient. The seven entries of `NO_PERIOD` share one comment and write `begin`, `end`, then the rate; the test ids are those strings.
- **Choices in the runs and the documents that the ticket does not settle.** `x1` takes the exact quotient only where `period * 1000` is finite and goes the code's way otherwise; ticket #39's copy `m15` kept the refusals in the same way (docs/60, line 3604). The pre-check E6 stands in the group of S3 in the batch's evidence file. The baseline of the whole host suite was run in this batch, before the first edit, as a fourth entry of S1 (E4), where the brief lists three (E1, E2 and E3). The corrected lines 467, 518 and 612 name their targets by short titles, "A value exactly halfway between two milliseconds" and "The golden worlds do not move", without "(measured)" and "(shown by a run)", as lines 276 and 465 of this report already do.

**SUMO options:** none added, removed or changed. The new golden case runs `sumo` with the options the module already passes (`sim/tests/golden/test_m2_flows.py`, lines 109 to 113).

**Not in this ticket:** a `<vehicle>` or `<trip>` whose `depart` is not a whole number of milliseconds, and a run's begin off the millisecond grid. SUMO was not measured on either.
