# M2 Simulation container: completion report (stage 50)

Built by Claude Code (Opus 5.5) from `.kiro/specs/m2-sim-container/` as merged in PR #3, task by task. The verification output for every task is in `docs/60-evidence/m2-sim-container.md`.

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
- The image is 351,399,394 bytes compressed (R11.4). That is 65 MB more than the bare probe B, mostly pyarrow.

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
- `sim/tools/record_fixtures.sh` recorded five cases into `sim/tests/fixtures/sumo-1.28.0/`. Every simkit-assembled XML config runs with **zero** SUMO warnings. The Parquet case gives only the three "experimental" notices, and the overload case gives its four teleports as 4 + 4 warning lines.

## Task 12: provenance

- The digest comes from the container metadata endpoint itself, `${ECS_CONTAINER_METADATA_URI_V4}`, not from `/task`: the container's own response carries its `ImageID`. The test serves the documented response shape on localhost.
- The `fake_sumo` fixture replays the recorded outputs. It can also exit non-zero, drop or truncate a file, print a warning or N lines, or sleep (used to test SIGTERM).

## Task 13: the D9 outcome (XML vs Parquet)

On the golden run, the two paths give equal row counts in every table and **identical** `tripinfo` and `stats` tables. **Four values differ by 0.01** after normalisation:
- one `edgedata.distance` (XML 2436.09, Parquet 2436.08);
- two `gate_queue.max_jam_length_in_meters` (49.5 vs 49.51; 50.8 vs 50.81);
- one `gate_queue.jam_length_in_meters_sum`.

SUMO writes 32-bit floats to Parquet, so a value that sits on a 2-decimal rounding boundary rounds the other way. Under D9 the direct-Parquet path is therefore **not** used, and `sumo_output_format` stays `xml`. The unit test and golden test 3 encode that rule: equal tables, or the packaged config must be XML. Neither test is loosened.

## Deviations

| # | Task | Plan | What was done | Why |
| --- | --- | --- | --- | --- |
| 1 | 1, 3 | Candidate B is the wheel on `python:3.12-slim`, with no GUI libraries (design §2) | Added six Debian runtime libraries with apt: `libx11-6` 2:1.8.12-1, `libxext6` 2:1.3.4-1+b3, `libxrender1` 1:0.9.12-1, `libgl1` 1.7.0-1+b2, `libatomic1` 14.2.0-19, `libexpat1` 2.9.0-1~deb13u1 | The wheel's `sumo`, `duarouter`, `netconvert` and `netgenerate` link these from the system (`ldd`: "not found"), so `sumo` would not start without them. They are X11 and GL client libraries, not a GUI stack. Their versions come from the pinned base's Debian release rather than individual pins; every run records the image digest it used. |
| 2 | 1 | `probe_image.sh` | Also wrote `probe_inside.sh` (steps inside the candidate) and `probe_compare.py` (row counts with pyarrow) | Neither candidate has pyarrow, so the comparison runs in a separate `python:3.12-slim` container. |
| 3 | all | Commands written for POSIX/Ubuntu | Scripts that bind-mount set `MSYS_NO_PATHCONV=1` and convert host paths with `cygpath` when it exists | The build host is Windows with Git Bash. On Ubuntu both are no-ops. |
| 4 | all | — | Added `sim/.gitattributes` (LF for everything under `sim/`; gzip and Parquet binary) and `sim/.gitignore` | This checkout uses `core.autocrlf=true`. Shell scripts run in Linux containers, and committed fixtures carry SHA-256 hashes, so both must stay byte-exact. |
| 5 | 4 | `conflicts` columns `begin`, `end` (design §7) | `conflict_begin`, `conflict_end` | `END` is an Athena reserved word; the task 4 reserved-word test caught it. |
| 6 | 14 | R5.8: any format warning on the Parquet path fails the run | The exact "Column based formats are still experimental" notice is allowed; any other format warning fails | SUMO writes that notice on every Parquet run (task 1). |
| 7 | 6, 10 | Design §6.1: with `SUMO_HOME` set, the default `--xml-validation local` validates inputs | SUMO validates **only files that declare their schema** (`xsi:noNamespaceSchemaLocation`). An undeclared file with a misspelled attribute runs with exit 0. simkit therefore declares the schema in every file it writes, and the golden route files declare it too. netconvert and SUMO outputs declare theirs already. The network itself is not validated (`--xml-validation.net` defaults to `never`); that default is left as it is, with no new option | Found by check (g), confirmed in the binary. The behaviour stays within R1.7's intent. |
| 8 | 2 | — | Ruff line length 120; `sim/tools/*` is exempt from E501 | One-line PASS/FAIL report strings in task scripts. |
| 9 | 2–6 | — | Added helpers `sim/tools/host_checks.sh` (CI's host steps in `python:3.12-slim`) and `sim/tools/build_golden.py` (reproducible golden bundles) | The host's Python is 3.13, and committed bundle hashes must be reproducible. |
| 10 | 5 | `w1-overload`: demand far beyond what the junction can pass | Same, plus a blocking stop at the end of each loaded arm (WC, SC) | Demand alone gave 0.7% teleports, under the 1% threshold (task 5 notes). |
| 11 | 6 | Design §7 column lists | Columns added or adjusted per the task 6 findings (edgeData +5, gate_queue +3, stats +1, nulls for omitted or NA values) | The real 1.28.0 output. |
