# M5a Population generator: completion report (stage 50)

Built by Claude Code from `.kiro/specs/m5a-population/tasks.md`, tasks 1–10 in order, on 7 Dec 2026. Every verification's real output is in `docs/60-evidence/m5a-population.md`. Nothing here ran against AWS, and no real figure entered the repository: tasks 1–10 use only the invented synthetic region (D7).

## Start condition

- The M5a spec is merged (PR #24), and M2 is merged (D1). M3 is needed only from task 13 on.
- **Three deliveries** (tasks.md). This build PR carries tasks 1–10, proven on the synthetic region. Tasks 11 and 13 are Kiro worker tasks, written after this PR merges. Tasks 12 and 14 are Claude Code PRs. Trips wait for OQ-9 to OQ-11 in any case: until a trip model is approved, every build writes households and persons only.
- **M3's build (PR #25) merged while this was built.** This branch was rebased onto it. Both modules add a subcommand to `sim/simkit/cli.py`, an exit code to `sim/simkit/errors.py` (8 and 9) and schemas to `sim/simkit/schema_export.py`; the conflicts were resolved by keeping both, and the CLI's failure line names a subcommand generically (`net build`, `pop build`). A test now builds a `region.geojson` with M3's own `region_geojson` and checks that M5a loads it and agrees with M3's point-in-polygon on every point. M5a reads the real Klang Valley file only from task 13 on.

## What was built, by task

| Task | What | Files |
| --- | --- | --- |
| 1 | Settings, sources and trip-model models; the trip-model gate; the synthetic region; the Klang Valley settings, sources file and trip-model template; three schemas | `sim/simkit/pop/{__init__,config}.py`, `schema_export.py`, `scenarios/schema/{population-settings,population-sources,trip-model}.schema.json`, `scenarios/population/*`, `sim/tests/fixtures/pop/*`, `sim/tests/unit/pop/{popfix,test_pop_config}.py` |
| 2 | Import: hashes, readers per shape, forbidden columns, name map, state substitutions, percent tables | `sim/simkit/pop/sources.py`, `test_pop_sources.py` |
| 3 | Persons from the published cells (D2) and ids (R2.9) | `persons.py`, `ids.py`, `test_pop_persons.py` |
| 4 | Household sizes, members, income, vehicles, home places; polygons with a band index | `households.py`, `polygons.py`, `test_pop_households.py` |
| 5 | Labour status by IPF (D9), sector and occupation (D10), driving style, route familiarity | `labour.py`, `style.py`, `test_pop_labour_style.py` |
| 6 | Trips behind the gate | `trips.py`, `test_pop_trips.py` |
| 7 | Lineage, streamed row hash, checks, bundle; `simkit pop inspect | check-sources | build`; exit 9 | `lineage.py`, `rowhash.py`, `checks.py`, `bundle.py`, `pop/cli.py`, `sim/simkit/{cli,errors}.py`, `test_pop_bundle_checks.py` |
| 8 | End to end, in separate processes | `test_pop_end_to_end.py` |
| 9 | Ahmad's upload script and its sealed-stub test | `sim/tools/upload_population.sh`, `test_pop_upload.py` |
| 10 | CI-equivalent run, this report, the evidence | `docs/50-implementations/m5a-population.md`, `docs/60-evidence/m5a-population.md` |

## Deviations from the plan, with reasons

1. **Fixture tables are CSV, turned into Parquet at test time.** Task 1 asks for tables "in each published shape". The repository holds them as labelled CSV (reviewable as text); `sim/tests/unit/pop/popfix.py` writes them as Parquet, with the published column names and types, into each test's temporary folder, and pins their hashes. The two transcribed tables stay CSV, as design §4 has them.
2. **Readers check the columns they need, not an exact column set.** Design §5.2 says a reader "stops on any difference". The published tables carry columns the build never reads (`lf`, `u_rate`, `wages_mean`…), and DOSM adds such columns over time; refusing them would stop the build for no reason. Each reader therefore requires its shape's columns and checks every value's type. Every figure the build uses must be finite and not negative, or the build stops naming the table and row; a gap in a district or year the build never reads is left alone, so a suppressed value elsewhere in a DOSM table cannot stop the Klang Valley build. Two exceptions make the reader stricter than "required columns":
   - `population_district` must have a column named exactly `ethnicity`. Without it the `overall` filter cannot run (review finding: a column renamed `ethnic_group` was dropped as forbidden, and every ethnic group's rows survived).
   - Any repeated row (two rows for one cell, sex, sector or occupation) stops the build, so no figure is silently overwritten by a later row.
3. **More forbidden tokens than design §5.3 lists.** Added: `races`, `racial`, `surname(s)`, `fullname`, `firstname`, `lastname`, `forename(s)`. R1.3 asks for "every other column whose name is about … race … or a person's name"; the token split cannot see plurals and compounds. `trace`, `rename` and `embraces` still pass. Proposed for design §5.3.
4. **The `gravity` destination rule is not built.** Design §7 lists it with named parameters. With no answer to OQ-11 there is no parameter set to build or test against, so the gate refuses `gravity` with a reason (no trips, exit 0), rather than running a rule nobody has specified. `same_district` and `uniform_in_region` are built.
5. **The gate refuses more than design §7 lists.** Each addition closes a way an approved model could be read differently from what its author meant:
   - every person whom `who_travels` selects must match exactly one row of `trips_per_day`, `purposes` and `modes` (the design refuses overlaps; a gap would leave a person with nothing to draw from);
   - one depart profile per purpose (a second would silently replace the first);
   - no `destination.parameters` for a rule that takes none, and no `who_travels.age_bands` under a rule other than `by_age_band` (both would be ignored);
   - a bin that starts and ends at the same time is refused (at `day_start` it would otherwise read as a whole day);
   - a mistyped block (a list or number where a mapping or list belongs) is a reason, not a crash.
6. **A trip model with a misspelt or extra key exits 2, as does one that passes every gate rule but not the model's shape.** Design §13 says an invalid trip model exits 2, and §7 that a failed gate exits 0. Unknown keys are reported at the top level and in every block, whatever else is wrong, so a typo such as `destinaton:` stops the build rather than quietly giving no trips. A `--trip-model` path that does not exist exits 3, like any missing input. With no `--trip-model`, the build writes no trips (R3.2).
7. **A departure bin may end exactly at `day_start`.** Design §7 maps a time "before `day_start`" to the next morning. Applied to a bin's end, that rule refused `["00:00", "04:00"]` with `day_start` 04:00 as straddling, although it closes the day. A bin's end equal to `day_start` now maps to the next morning too (`map_end_to_day`); starts keep the design's rule.
8. **IPF convergence is measured over both half-steps.** Design §6 stops "when no cell changes by more than 1e-9 persons between rounds". A seed the margins cannot fit can settle into a table the row step and the column step keep swapping between, which looks unchanged from round to round while missing the margins. Movement is therefore measured after the row step and after the column step; the test's impossible table now fails after 1,000 rounds, as the design intends.
9. **Shares from percent tables sum to 1 within Decimal's 28 digits, not exactly.** `x / total` in Decimal rounds at the 28th digit. Every categorical draw (`choose` in `simkit/pop/__init__.py`) gives the last category any float remainder, so no draw falls off the end.
10. **Two shared helpers outside design §2's file list.** `cumulative` and `choose` (sorted categories and their draw) live in `simkit/pop/__init__.py`; `polygons.point` draws one place over one or more districts and serves both homes and `uniform_in_region` destinations (uniform over the districts' union, by rejection from their joint bounding box).
11. **Choices the design left open:**
    - departure bins are drawn in order of their mapped start time;
    - the mode is drawn per trip, from the household's ownership;
    - income bands include both ends; an income in no band or in two stops the build (OQ-4 has no bands yet);
    - feasibility and diversity are measured on three published cross-tables (district × sex × age band; sex × sector; sex × occupation), and the overall shares are weighted by the persons each covers;
    - the poverty checks name the source of each published figure (`published_source`), so a federal territory's state figure is visible (R1.6);
    - `labour_working_age_base` reports the labour-force base scaled by the sample fraction, to compare like with like;
    - `bias_fail_threshold`, when set, fails the build if any style association exceeds it; while it is null (OQ-13) the check reports only;
    - `code_sha256` hashes each file as its path, a newline, its length, a newline, then its bytes;
    - `build-metrics.json` stays in `--work`; with the default temporary work folder, it goes with the folder on success, and the summary line prints the metrics.
12. **Limits that stop a build with exit 2:** a district over 9,999,999 persons or households (seven-digit ids); a sample fraction that leaves a district with no persons; no home place found in 1,000,000 tries; a polygons file without a 64-hex `extract_sha256` (M3 always writes it); a transcription without `document_sha256` (design §4's edition proof).
13. **Memory.** Households, persons and trips are written from `array` buffers straight into Arrow, and trips in slices of at most 1,000,000 rows with their ids made per slice, so a district's peak stays near its own columns (design §10).
14. **The style-association test** uses `hh_income` as a stand-in source id for invented style shares; the settings model needs a sources id, and the synthetic region has no style source.
15. **The upload script** refuses symlinks and special files in the bundle folder, checks that the folder holds exactly the files the manifest lists (both directions), refuses a listed path that is absolute or contains `..`, and runs on bash 3.2.
16. **Fixes from the pre-PR review** (three independent Claude reviewers, then a fresh reviewer who re-checked every fix by reverting it in a scratch copy and running the tests): items 2, 3, 5–7, 12, 13 and 15 above, and these:
    - store write errors in step 7 exit 6 and remove the staged folder (they exited 1);
    - the build-time forbidden-column check reads the written Parquet schemas (it read the static column list);
    - the car shares are range-checked (a dict merge had dropped them);
    - the CSV reader skips blank lines and a byte-order mark, and refuses ragged rows and repeated headers;
    - `sample_fraction` must be finite;
    - `simkit pop inspect` prints the columns of a table that does not fit its shape, then exits 2 with the usual `command_failed` line;
    - `--version` accepts ASCII digits only, and no trailing newline;
    - the trip-model template's departure bins are `TODO(calibration)`;
    - the two transcribed fixture tables say they are invented;
    - the template-reading tests skip where `scenarios/` is absent (inside the image);
    - the CLI names a failed subcommand generically (`pop build`, `net build`), so merging M3 keeps both.

## Recorded for later tasks

- **Not yet measured:** wall time, peak memory and tries per home on the Klang Valley (task 13; design §10). On the synthetic region a build takes under a second per district.
- **The Kiro source task (11)** is written after this PR merges, from the Kiro worker task template, with `simkit pop inspect` under `docker run --network none`.
- **OQ-17** (how the raw population table, which has an ethnicity column, is kept) must be answered before task 12 commits any source file.

## Open questions: defaults shipped

Every open question in requirements.md ships its default, as the spec states: OQ-1 to OQ-16, OQ-18 and OQ-19 (OQ-14 is closed). OQ-17 has no default and blocks task 12 only. The golden site and its delivery origin stay open in CLAUDE.md; M5a does not depend on them.

## Proposed spec or rule changes

- **Full spec and rules:** M5a-P1 to M5a-P5, as requirements.md words them, go in the PR description. This build adds none.
- **For a later revision of M5a's own design** (not made here):
  - design §5.3: the extra forbidden tokens of deviation 3;
  - design §7: the gate rules of deviations 5–7;
  - design §9: widen `code_sha256` to the other simkit code that shapes the bundle: `simkit/outputs/rowhash.py` (its `_clean` is part of the row hash), `simkit/models.py`, `simkit/errors.py` and `simkit/__init__.py`. Today a change there would alter `row_hashes` or behaviour without changing `code_sha256`. The manifest would still differ, so D14's check holds; only the diagnosis is weaker.
- **For M3 (merged in PR #25; a fix belongs in its own PR):** `sim/tools/upload_network.sh` has the weakness deviation 15 fixes here: a listed file that is a symlink passes its hash check but is never uploaded, while the manifest still goes up last.

## Task 12: the Klang Valley sources (24 Dec 2026)

Built on `main` at `6e80d42`, after the spec revision that answers OQ-15 (PR #80) and task 11's three deliveries (PRs #77 to #79).

**What was built**
- **The twelve source files** are in `scenarios/population/sources/`, byte for byte as in `kiro-runs/42/sources/`, each pinned by SHA-256 in `sources.yaml`.
- **The settings follow design §3 and §4:** `census2020_kf_district` is now `living_quarters_2020_t3`, and Kuala Lumpur and Putrajaya have their names in it. Both transcribed entries carry their document's hash, their pages, and the licence text task 11 found.
- **Household size is no longer called published.** The lineage text of `households.size` and the docstring of `households.py` say that the Klang Valley's average is worked out from the census's counts for housing units. In `checks.json`, the `household_size` check writes `source_mean` in place of `published_mean`. The income check keeps its `published_mean`. No figure or draw changes.
- **The values were checked again:** the three report files were fetched again from DOSM and have the pinned hashes, and both scripts in `docs/60-evidence/kiro-42.md` give the same two CSV files.

**Beyond the task's text**
1. **One more assertion in the test.** `test_klang_valley_settings_and_sources_load_and_agree` also runs `sources.verify` on the committed files, so CI fails if a source file and its pin ever disagree. `check-sources` itself does not run in CI.
2. **`by` and `checked_by`** are filled for both transcriptions: Claude Code transcribed them, and an independent Claude reviewer checked them. Task 11 was written for Kiro; `docs/60-evidence/kiro-42.md` says why it ran here.
3. **`sources/README.md`** is rewritten. It said the folder was empty.

**What changes for the sections above**
- OQ-15 and OQ-17 are answered. The other open questions still ship their defaults.
- Task 11's sources are delivered. Two of its checks stay open on ticket #42: the search of the Labour Force Survey report, and `docker info` with `inspect` inside the image.
- `code_sha256` changes with this task, because three files of `simkit/pop` change. No population has been built from real data yet, so no committed manifest is affected. Task 15 changes it again, before task 13.

**Still to do before task 13:** task 15; M3's task 14, which commits the district polygons; and the polygons' hash and network version in `klang-valley.yaml`.

## Task 15: `code_sha256` covers the four files design §9 adds (28 Dec 2026)

Built by Kiro in the AIOps loop (ticket #82) on 28 Dec 2026 (UTC), on `main` at `c19e29a`, after the spec revision of 10 Dec 2026 (PR #71), which widened design §9's definition and added this task. The real output of every run named here is in `docs/60-evidence/m5a-population.md`, under "Task 15".

**What was built**
- **Design §9's change is built.** `bundle.code_sha256` hashes the seven items of design §9: every `*.py` file of `simkit/pop`, `simkit/rng.py` and `simkit/timewin.py`, as before, and now also `simkit/outputs/rowhash.py`, `simkit/models.py`, `simkit/errors.py` and `simkit/__init__.py`. The order of the files and what each one adds to the hash are as they were, and the docstring says what the code does. Nothing else in `bundle.py` changed.
- **The value of `code_sha256` changed with it.** For the same commit the function gives another value than it gave before this task. Nothing had to be rewritten: task 15's search, repeated before any edit, finds the name on 28 lines of seven files, and none of them holds a value.
- **What it costs:** from now on an edit to any of the four added files changes `code_sha256`, and with it the manifest's SHA-256, even an edit that leaves the population as it was. Design §9 names this cost for `simkit/models.py` and `simkit/errors.py`, which other modules edit. A rebuild from the same commit still matches (D14).
- **Seven new test cases** in `test_pop_bundle_checks.py`, on a scratch copy of the seven items and of `simkit/outputs/__init__.py`, which design §9 names as not hashed:
  - one computes the hash itself, from its own list of the six single files and `pop`, in the order of the paths, and compares it with the function's;
  - four add a byte to one of the four new files each, and the hash changes;
  - two leave the hash as it was: a byte added to `simkit/outputs/__init__.py`, and a new file under `simkit/`.

  `test_code_sha256_ignores_pyc` builds its scratch copy with the same helper, so its copy now holds all seven items, and it keeps its three assertions.
- **Each new case was seen failing**, as the ticket asks:
  - on the function as it was, 5 tests fail: the four that add a byte, and the one that computes the hash itself (step A);
  - on a function that hashed every `*.py` file of simkit, for that one run, 4 tests fail: the two that expect no change, the one that computes the hash itself, and `test_code_sha256_ignores_pyc` (step B);
  - on the final function all pass: 36 tests in the task's verification (step C), and 851 in the full host run, with 49 deselected.
- **A limit of the tests:** they see only the package as it is today, the scratch copy, and a few changes to that copy: a byte added to a file, `.pyc` files, a new file under `simkit/`. A wrong function that gives the same values as this one for all of those passes every test. Two examples: one sorts by path parts, where this one sorts the paths as strings, and for the files there are today the order is the same; the other leaves out the subfolders of `simkit/pop`, and no `*.py` file is in one today. Once files that are not in a `__pycache__` folder separate either of these two from this function, the test that computes the hash itself fails.

**Beyond the task's text**
1. **One more assertion.** Each of the two cases for a file outside the seven first checks its own setup: `simkit/outputs/__init__.py` is in the scratch copy, and the new file is not.
2. **Step B** is the ticket's, not the task's. The function it ran on is shown in the evidence and was never part of the build.
3. **One sentence of the evidence's introduction is corrected** (line 5 of `docs/60-evidence/m5a-population.md`). It said that Task 12, "at the end", was the one exception to "no real figure was read". Task 15's section now follows Task 12's, and its full host run includes `test_klang_valley_settings_and_sources_load_and_agree`, which checks the committed source files against their pinned hashes, so the sentence now names both tasks.

**What changes for the sections above**
- **Line 8** ("Three deliveries"): task 15 is a fourth delivery, a build PR of its own, as tasks.md says since the revision of 10 Dec 2026.
- **Line 53** (deviation 11) still holds: each file adds its path, a newline, its length, a newline, then its bytes.
- **Line 88** (the proposal for design §9): the revision of 10 Dec 2026 took it up, and it is now built. Its sentence "Today a change there would alter `row_hashes` or behaviour without changing `code_sha256`" no longer holds: a change to any of the four files now changes `code_sha256`.
- **Line 109** (Task 12): "Task 15 changes it again, before task 13" has happened here.
- **Line 111** (Task 12's "Still to do before task 13"): task 15 is done, and the list below takes that one's place.
- **Not changed by this task:** no SUMO option is added, removed or changed, no file of another module is changed, and the open questions and their defaults stay as they are.

**Still to do before task 13:** M3's task 14, which commits the district polygons; and the polygons' hash and network version in `klang-valley.yaml`.
