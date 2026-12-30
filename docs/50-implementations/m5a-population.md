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

## Ticket #51: the upload script checks and uploads one resolved folder (29 Dec 2026)

Fixed by Kiro in the AIOps loop (ticket #51, batch `aiops/m5a-fix`) on 29 Dec 2026 (UTC), on `main` at `77dffde`. The real output of every test run and of every other command that this section cites from docs/60 is in `docs/60-evidence/m5a-population.md`, under the same title; "docs/60" below means that section, and its parts are named by their headings. What is not there is marked where it stands: three small outputs (the count of the search's hits, `git show HEAD:<file> | wc -l`, and the orchestrator's probe of `CDPATH`), and the runs of earlier rounds, which are kept on the agent host. Line numbers are those of the files as this ticket leaves them, and "at HEAD" means `77dffde`. "The script" is `sim/tools/upload_population.sh`, and "the test file" is `sim/tests/unit/pop/test_pop_upload.py`.

**The fault**

At HEAD the script tested and hashed the bundle's files as `"$dir/..."`, a path the kernel resolves from the current folder (lines 41 to 56 at HEAD), then ran its own `cd "$dir"` (line 61 at HEAD) and listed, counted and uploaded relative names from the folder that bash's `cd` reached (lines 62, 65, 71, 98, 102 and 107 at HEAD). Where `cd` reaches another folder than the kernel does, the script uploaded bytes it had never hashed, then that folder's manifest, and exited 0; a version is never rewritten (R4.3), so the version's name was then spent.

**The three routes** on which `cd "$dir"` and the kernel part ways:
- **R1:** `CDPATH` is exported, `<store>` is a relative name that does not start with `./` or `../`, and the same relative path exists under one of `CDPATH`'s folders. `cd` goes there and prints the folder.
- **R2:** `<store>` is relative and holds `..`, and the current folder was entered through a symlink. `cd` takes the `..` from the text of `$PWD`, the kernel from the real folder. A new bash keeps the symlinked `$PWD` only when it inherits a `PWD` that names the current folder.
- **R3:** `<store>` itself holds a `..` after a part that is a symlink, for example `/data/current/../store` with `/data/current` a symlink to a folder elsewhere. `cd` drops `current/..` from the text; the kernel follows the symlink first. It needs no `CDPATH` and no symlinked current folder.

Each route was run on HEAD's script and on the script as it ends ("The tests" below).

**The form chosen, and why**

One `cd`, made safe, made early. Line 49:

```
CDPATH= cd -P "$dir" 2>/dev/null && [ -f manifest.json ] || die "$dir/manifest.json not found"
```

- **It is the first access to the bundle folder and the only `cd`.** docs/60, "The script as it ends", `grep -nw cd`: lines 5, 44, 47 and 48 are comments, and line 49 is the one command. After it every read names its file relative to the current folder: `manifest.json` (lines 52, 54, 55, 65 and 115), `"./$rel"` (lines 62 and 63), `find .` (lines 70 and 73) and `"$rel"` (lines 106 and 110). `$dir` is left on line 49, for the `cd` and its message, and in the message of line 62 (`grep -n -F '$dir'`; line 48 is a comment).
- **Why this form and not "no `cd` at all".** The ticket leaves the form to the implementer and asks for the reason. The reasons are read from the script and from how bash and the kernel resolve a path. What was measured is in "The tests".
  1. After the `cd` the folder is the process's current folder, held by the kernel, and a relative name is resolved from it. No later read consults `CDPATH`, `$PWD` or the text of the path again. With no `cd`, every read would walk `"$dir/..."` anew.
  2. Every check now comes after the `cd`. So the folder that is checked is the folder that is uploaded, wherever `cd` lands, and a folder whose manifest has another hash than the one given stops at step 2 (line 53).
  3. `CDPATH=` and `-P` then decide which folder it is: the one the kernel resolves `"$dir"` to, as for every other program. `CDPATH=` holds for that one command, so `cd` searches no `CDPATH` folder and prints nothing. `-P` makes the kernel resolve the path, `..` and symlinks included, and not bash from the text of the path or of `$PWD`.
  4. The upload half is untouched. Lines 70 to 116 are HEAD's lines 62 to 108, unchanged (docs/60, `git diff -U0 -- sim/tools/upload_population.sh`: the last hunk removes HEAD's line 61).
  5. It uses no tool that the script did not use at HEAD.
- **The hazard that comes with this form, and how it is held.** Every read now names its file relative to the current folder. So a script that went on after a failed `cd` would read the folder it was started in.
  - At HEAD that could not happen. The `manifest.json not found` test (HEAD's line 41) came before any read, and a failed `cd` (HEAD's line 61) ended the script under `set -e`. This is read from HEAD's script.
  - Now the `|| die` that ends line 49 rules it out.
  - The sixth new case pins it ("The tests" below). On a mutant, the script as it ends without that `|| die`, the case fails: the mutant went on after the failed `cd`, exited 0 and put the eight keys of the bundle it was started in (docs/60, "The sixth case on a script without the refusal"). That is measured.
- **No `--` on that `cd`, on purpose.** At HEAD a `<store>` that starts with `-` stopped at HEAD's line 44, the script's first call of `sha256`, where `sha256sum` took the path for an option: exit 1 and no AWS call. With `--` the script would start to accept such a store, which the ticket rules out ("what the script accepts and refuses today stays"). That is read from the script: no run in docs/60 has a `--` on line 49. An earlier round of this ticket did run a line 49 with `--`, by the orchestrator's account: a case that copies a whole store under the name `-s`, gives `-s` as `<store>` and asserts exit 0 with every listed file and the manifest put passed on the script of that round, and failed on HEAD's script with exit 1 and `sha256sum`'s complaint. The two outputs are kept on the agent host under `/tmp/aiops-51-r1/lead/` (`run4-controls-final-script.out`, and `run4-controls-head-script.out`, which shows the case's text) and are not in docs/60. They do not show that round's line 49, and no copy of that script is kept. Without `--`, `cd` takes the path for an option and fails, and line 49's refusal follows. Control C6 measured this on four names (`-s`, `-P`, `--` and `-`), each with a whole store under that name in the current folder: exit 1 and no call to the stub, on both scripts. Only the words differ. HEAD's script printed `sha256sum`'s complaint. The script now prints `refusing: -s/inputs/population/synthland/syn-2024-v1/manifest.json not found`, for a file that is there. In that case the message is wrong and the refusal is right.
- **`./` before a listed name** (lines 62 and 63; the comment is line 61). At HEAD the hash checks read `"$dir/$rel"`, so a listed name never stood at the start of an argument. `"./$rel"` keeps that for a listed name that starts with `-`. Control C7 ran a bundle that lists `-x.txt`: under the stub both scripts exit 0 and put all nine keys.
- **The header.** Lines 5 and 6 are new:

  ```
  # The bundle folder, <store>/inputs/population/<region>/<version>, is resolved once, by one `cd -P` with CDPATH
  # emptied, before any file in it is read; every check and every upload below reads that one folder.
  ```

  Line 2, the steps 1 to 8, the `Usage` line and the `Needs` line are as they were.
- **No line captures `cd`'s output in a command substitution.** Line 49 is the only command with `cd`, and it is not inside `$(...)`.

**What ticket #50 would copy** (read from the two files named here, not tried)

Ticket #50 (`fix(m3): upload_network.sh must upload exactly the files it checked`) carries the same fault for `sim/tools/upload_network.sh` (112 lines at this commit), which this ticket does not change. There the bundle folder is first read at line 36 (the `manifest.json not found` test) and at line 44 (`find -H "$dir"`), the checks read `"$dir/..."` up to line 62, and the script's own `cd "$dir"` is line 65.
- **From the script,** #50 would copy:
  - line 49 here with its comment (lines 43 to 48), placed before the first read of a bundle file;
  - the header's sentence (lines 5 and 6), with the network prefix;
  - the turn of every later read to a name relative to the current folder;
  - the removal of its own `cd "$dir"`.
- **#50's to settle:** whether its `find -H "$dir"` then becomes `find .`, and what that means for its `Needs` line (line 18, which asks for a `find` with `-H`) and for the comment on its lines 39 to 43, which gives a reason for running that `find` with no `cd`.
- **From the test file,** #50 would copy:
  - the stub's record of each body's SHA-256 (lines 60 to 66);
  - `run`'s keyword parameters and `STUB_BODIES` (lines 100 to 129);
  - the helpers of lines 282 to 424: `_files`, `_assert_decoy`, `_lay`, `_bash`, `_assert_route`, `_r1`, `_r2`, `_r3`, `_bodies`, `_went_up`, `_checked_up`, `_story` and `_assert_the_checked_bundle_goes_up`;
  - the sixth case with its comment (lines 462 to 482), since the same form brings the same hazard there: a script that went on after a failed `cd` would read the folder it was started in.
- **What differs there:** in `sim/tests/unit/net/test_upload_network.py` the stub's `put-object` is one line (line 45), `run` (lines 79 to 98) takes no keyword parameters, and the bundle is written by the `store` fixture (lines 58 to 76), not by a build. So its decoy has to be made another way than `decoy_built` here.

**The tests**

Six new cases. Five are on a route, each with a decoy where `cd "$dir"` lands, and each fails on HEAD's script. The sixth guards the form of the fix, and it passes on HEAD's script. "HEAD's script" is docs/60, "The script at HEAD against the tests as they end" (`5 failed, 26 passed`), quoted from the failure messages for the five that fail. The last column is docs/60, "The script as it ends" (`31 passed`); a case that passes prints no story, so that column says only that the assertion held.

| Case | Route | It asserts | HEAD's script | The script as it ends |
| --- | --- | --- | --- | --- |
| `test_r1_an_exported_cdpath_cannot_swap_the_bundle` | R1 | the checked bundle's bytes went up | exit 0; the decoy's bytes went up for `checks.json`, `households.parquet`, `inputs/settings.yaml`, `persons.parquet` and `manifest.json`; stdout began with the folder that `cd` printed | passes |
| `test_r2_a_symlinked_current_folder_cannot_swap_the_bundle` | R2 | the same | exit 0; the decoy's bytes went up for the same five keys | passes |
| `test_r3_a_dotdot_after_a_symlink_in_the_store_cannot_swap_the_bundle` | R3 | the same | exit 0; the decoy's bytes went up for the same five keys | passes |
| `test_the_skip_rule_compares_the_checked_bundles_bytes[bucket-holds-checked]` | R3, the skip rule (line 106; HEAD's line 98). The bucket already holds the checked bundle's data files. | exit 0; all seven data keys reported `already there, same bytes`; one put, the manifest, with the checked bytes | exit 1; nothing went up; `already holds other bytes` for `checks.json`, after one key skipped | passes |
| `test_the_skip_rule_compares_the_checked_bundles_bytes[bucket-holds-decoy]` | R3, the mirror. The bucket holds the decoy's data files. | a refusal: exit 1, `already holds other bytes` on the first key whose bytes differ, and no put | exit 0; all seven keys skipped as the same bytes; the decoy's manifest went up | passes |
| `test_a_store_that_is_not_there_stops_even_when_started_inside_a_bundle` | none: it tests the form of the fix. `<store>` is a relative name that is not there, and the script is started inside a whole bundle and given that bundle's manifest hash. | a refusal: exit 1; stderr ends with the line `refusing: no-such-store/inputs/population/synthland/syn-2024-v1/manifest.json not found`; no call to the stub; nothing recorded as put | passes. HEAD's script refused the same input at its line 41. | passes. On the mutant it fails: exit 0, and the eight keys of the start folder's bundle put. |

- **The sixth case passes on HEAD's script, and is reported as that.** The ticket's rule is: "Each new test fails on the script as it is at HEAD and passes on the script as it ends", and "A new test that passes on the script at HEAD is reported as that, under open, and is not explained away."
  - Five of the six new cases meet the rule's first sentence. The sixth does not: it is not a test of the fault.
  - It is in the suite all the same, because a review inside Kiro found that no case pinned the refusal the form depends on, the `|| die` of line 49 ("The form chosen" above).
  - What shows that it can fail is a run on a mutant: the script as it ends, with ` || die "$dir/manifest.json not found"` taken off line 49. There the sixth case fails and the other 30 pass (docs/60, "The sixth case on a script without the refusal", `1 failed, 30 passed`). The mutant is not in the repository.
  - The trap is armed before the script runs (lines 472 to 477): the name is not there, the current folder holds `manifest.json`, the folder's files are exactly the listed files and the manifest, and each listed file has its listed hash. The hash the script is given is that manifest's (line 478).
  - That HEAD's line 41 is the line that refused is read from HEAD's script. The run shows only that the case passes there. Control C3, with the same setup, printed the same words of refusal on HEAD's script.
  - It is for the ticket's report to list this case under `open`, as the rule asks.
- **"The checked bundle's bytes went up"** is one assertion (lines 421 to 424): exit 0; every listed file and the manifest put, each with the checked bundle's bytes; the manifest last; and no line on stdout but the script's own.
- **`both`.** `ATTRIBUTION.txt`, `inputs/sources.yaml` and `lineage.json` hold the same bytes in both bundles, and the messages show them as `both`.
- **The skip rule.** The three route cases never reach it: their data keys answer 404, so line 106 does not run. The skip-rule test is the one that fails on that line alone. In its first case HEAD's script refused `checks.json` although the bucket held the checked bundle's bytes, so the MD5 it set against the ETag was not the checked file's. The mirror is added beyond the ticket's one case.
- **What each of the five route cases shows before it runs the script.** `_assert_route` (lines 313 to 324) is called from inside `run`, with the environment and the current folder that the script gets. It shows that the kernel takes `"$dir"` to the checked bundle's manifest, and that a plain `cd` to `"$dir"`, followed by `pwd -P`, in a bash started the same way prints the decoy's folder. Each route adds its own checks:
  - R1 (lines 334 to 336): `declare -p` prints `declare -x CDPATH=...`; `<store>` starts with neither `/`, `./` nor `../`; and the decoy lies under the `CDPATH` folder at the same relative path.
  - R2 (lines 353 to 356): the current folder is a symlink, `<store>` starts with `../`, `$PWD` is the symlinked path and `pwd -P` the real one. The test hands `PWD` over, because `subprocess`'s `cwd=` does not set it.
  - R3 (lines 375 to 377): `<store>` is absolute, the part of it before `/../` is a symlink, and the current folder is a real one.

  A setup that is not a route fails here instead of passing.
- **The decoy** (`decoy_built`, lines 85 to 90; `_assert_decoy`, lines 286 to 294) is a second real build of the same region and version from seed 8; the fixture's seed is 7. Each of the five route cases asserts: the same file names, a manifest whose `sha256` object equals its files' hashes, the same region and version, other bytes in at least one data file, and another manifest hash.
- **Which bytes went up.** For each put the stub appends `<key> <sha256>` to a file `aws.bodies`. It reads the body by the name it was given, from its own current folder (lines 60 to 66). The sixth case asserts that this file stays empty.
- **The existing cases:** 25, all pass on both scripts, none skipped. No line of an existing test changed. The hunks of the test file's change lie in the docstring, the stub, one new fixture and `run`, and the rest is appended after HEAD's last line (docs/60, the hunk headers at the end of "The script as it ends"). `run` gained the keyword-only parameters `store_arg`, `cwd`, `extra_env` and `check_route`. `extra_env` is merged in before the `AWS_*` filter (line 116) and under the seal's own values (lines 117 to 120), so it cannot unseal.

**What did not move (the controls)**

A control file of 11 cases ran against HEAD's script and against the script as it ends, each in a scratch copy of the tree (docs/60, "Controls: what did not move", which holds the file's text). Every case passes on both. Each prints the exit code, the number of calls the stub saw, the keys put and stderr, and `diff` finds these the same on both scripts, but for the words of C6.

| Control | The setup | Both scripts |
| --- | --- | --- |
| C1 | a folder that is not there: the store exists, the version's folder does not | exit 1, no call, `manifest.json not found` |
| C2 | a folder with no manifest | exit 1, no call, `manifest.json not found` |
| C3 | a `<store>` that is not there, with the script started inside a folder that is itself a whole bundle with the hash given | exit 1, no call, `manifest.json not found` |
| C4 | a bundle folder that is a symlink to the real folder | exit 0, 17 calls, the eight keys put |
| C5 | a `<store>` that is a symlink to the real store | exit 0, 17 calls, the eight keys put |
| C6 | a `<store>` that starts with `-`, on four names: `-s`, `-P`, `--` and `-` | exit 1, no call. HEAD's script: `sha256sum: invalid option -- 's'` and the like. The script as it ends: `refusing: -s/inputs/population/synthland/syn-2024-v1/manifest.json not found` and the like. |
| C7 | a listed name that starts with `-` | exit 0, 19 calls, the nine keys put |
| C7b | the same bundle on a rerun, the bucket holding every data key | exit 1, 3 calls, nothing put: `md5sum` complains, then `already holds other bytes` |

- **The limit.** The controls are not in the repository, because each passes on HEAD's script and the ticket asks that each new test fail there.
  - One of them is now in the suite all the same: C3, as the sixth case, because the hazard it guards is new with the form ("The tests" above). C3 has the same setup as that case.
  - C1's words of refusal are now pinned by the sixth case as well. Both take the same branch of line 49: the `cd` fails.
  - Still pinned by no case of the suite: the refusal for a folder that holds no manifest (C2; the `[ -f manifest.json ]` half of line 49), the acceptance of a symlinked bundle folder or store (C4 and C5; R3 does pass through a symlinked part of `<store>`), the refusal of a `<store>` that starts with `-` (C6; the `--` that line 49 leaves out), and the `./` of lines 62 and 63 (C7). A later edit that broke one of them would pass all 31 cases. This is read from the test file and the script.
- The control file's text is in docs/60. Whether the other controls go into the suite is left open ("Left open" below).

**Read, not run**
- **bash 3.2.** No bash 3.2 was run. That line 49 works there is read: an assignment before a builtin holds for that command only, `cd` takes `-P`, and the line has no syntax that the script did not already use.
- **R2's `PWD`.** That a new bash takes a symlinked `$PWD` only from an inherited `PWD` is read. The test shows one direction: bash took the `PWD` it was handed.
- **The container's bash.** Its version was not printed. The three route cases pass in it, each after showing in that same bash that a plain `cd` to `"$dir"` lands in the decoy.
- **`shasum` and `openssl`.** Those branches of the script's `sha256` and `md5` (lines 32 and 33) were not run. The container has `sha256sum` and `md5sum`: their names are in the controls' stderr.
- **The real AWS CLI** never ran. How it takes `--body` with a relative name, or with one that starts with `-`, is not known from here.
- **`CDPATH` after line 49.** That an exported `CDPATH` is still set after that line is read from bash's rule for an assignment before a builtin. The orchestrator reports one probe of it on the agent host's bash, outside the suite; its output is not in docs/60. Nothing in the script depends on it, since there is no later `cd`.
- **What #50 would copy** is read from the network script and its test file.
- **The container and the instance role.** Whether a container on the agent host can reach the instance role was not checked. The statement about AWS below rests on the stub.

**Reported, not fixed.** These lie outside the ticket, and each is the same at HEAD unless it says otherwise. All but the second are read from the script or the test file, not run.
- **A file that changes after its hash check.** Another process can change, add or remove a file in the folder after the check: each file is read again for the MD5 (line 106) and for `--body` (lines 110 and 115).
- **A listed name that starts with `-`, on a rerun.** Lines 106 and 110 hand a listed name to `md5sum` and to `--body` as it is. Control C7b: on a rerun `md5sum` takes `-x.txt` for an option, and the script refuses a key that holds the same bytes (exit 1, nothing put), on both scripts. It errs on the safe side.
- **A relative or empty entry in `PATH`.** With one, programs are looked up from the current folder. At HEAD that was the bundle folder for the commands after its line 61. Now it is the bundle folder for every command after line 49, the hash checks included.
- **An exported function named `cd`** would run in place of the builtin, as at HEAD. Since every check now follows the `cd`, the folder checked and the folder uploaded stay the same one.
- **The test file's stub needs `sha256sum` and `md5sum`** (from the review inside Kiro). The stub hashes each body with `sha256sum` (line 66, new with this ticket), and its `same` mode uses `md5sum` (line 49, as at HEAD's line 46). The script falls back to `shasum` and `openssl` (lines 32 and 33); the stub does not. On a host without them the five route cases would fail, not pass: without `sha256sum` the stub records no hash for a body, and without `md5sum` its `same` answer is empty. The file's docstring names where it runs (line 10): CI's Ubuntu job, or `bash sim/tools/host_checks.sh <this file>`.

**What changes for the sections above**

No sentence above this section is made untrue, and none is edited. The search was `grep -n -i` over lines 1 to 146 for: upload, bash 3.2, symlink, AWS, last, end, below, above. It hits 19 lines, counted from its output while this section was written. Every hit:
- **Line 3** ("Nothing here ran against AWS"): holds for this ticket too.
- **Line 23** (task 9's row): it still names the two files, which this ticket changes.
- **Line 58** (deviation 15): each clause holds for the script as it ends. What it did not say, and what was not so at HEAD on the three routes: that the folder whose files step 3 hashes is the folder step 4 lists. Now it is. Its "runs on bash 3.2" is a statement from reading, here as well.
- **Line 59** (deviation 16 names item 15 "above"): unaffected.
- **Line 89** ("For M3"): not touched by this ticket. Ticket #36 has since dealt with that weakness (`docs/50-implementations/m3-network-build.md`, "Follow-up after M5a", from its line 100), and ticket #50 carries the network script's own `cd`.
- **Lines 106 and 138** (the two headings "What changes for the sections above") and **line 143** ("the list below"): they point within Task 12's and Task 15's own sections, and still do.
- **Line 136** ("at the end"): it speaks of the order of the sections in docs/60, where this ticket's section now follows Task 15's. Line 5 of docs/60 is not edited this time; this ticket's section there says what its own runs read.
- **Lines 22, 32, 38, 41, 42, 43, 44, 48, 80 and 103:** not about the script. A word hit by chance in each: "End to end" in task 8's row (22), `lastname` (32), "ends" (38 and 48), a departure bin's "end" (41), "intends" (42), the "last" category of a draw and its "end" (43), "draws" (44), "depend" (80) and "independent" (103).
- **Line 146** ("Still to do before task 13"), found by reading, since it holds none of the words: it was the document's last line and is now followed by this section. It is still the list for task 13, and this ticket adds nothing to it. Ahmad runs the script after task 13's build, with the manifest hash that task 14 records (`.kiro/specs/m5a-population/tasks.md`, tasks 13 and 14).
- **A line map for other documents that cite this script's lines,** from HEAD to now:

  | At HEAD | Now | What |
  | --- | --- | --- |
  | 37 | 39 | the check of `<region>` |
  | 52 | 60 | the refusal of a listed path that is absolute or holds `..` |
  | 56 and 57 | 65 and 66 | the read of the top-level `sha256` object |
  | 61 | gone | the `cd "$dir"`; the one `cd` is now line 49 |
  | 98, 102 and 107 | 106, 110 and 115 | the MD5 of the skip rule and the two `--body` |

  HEAD's lines 1 to 4 keep their numbers, its lines 5 to 40 are now two higher, and its lines 62 to 108 are now eight higher, each with its text unchanged. Those documents are other modules' and are not edited: `docs/50-implementations/m3-network-build.md` (lines 182, 183, 195, 196 and 199) and `docs/50-implementations/aiops-m3-fix.md` (line 90).

**Counts, and how each was taken**
- **25 older cases:** the lines that end `PASSED [ nn%]` in the upload tests' run of docs/60, "Before any edit", and its result line.
- **6 new cases:** `collected 31 items` in the run of "The script as it ends", less 25.
  - Five fail on HEAD's script: the lines that end `FAILED [ nn%]` in the list of cases of the run on HEAD's script, and its result line, `5 failed, 26 passed`. That run holds ten lines with `FAILED`: these five, and the five of its short summary.
  - One passes there: the last line of that list, the sixth case.
- **1040 and 1046 passed, 125 deselected both times:** the result lines of the two full host runs, before any edit and at the end.
- **11 control cases:** `collected 11 items` in both control runs. C1 to C5, C7 and C7b run once each and C6 on four names.
- **Of the suite's 31 cases 30 run the script:** the test file has 19 test functions, counted as the lines that start `def test_`. Each but `test_header_says_agents_never_run_it` calls `run`, itself or through `_assert_the_checked_bundle_goes_up`. That one only reads the script, and it is one case.
- **The script: 108 lines at HEAD, 116 now. The test file: 246 and 482. The control file: 194. The mutant: 116.** Today's counts are `wc -l` in docs/60. HEAD's are `git show HEAD:<file> | wc -l`, run while this section was written and not in docs/60; the hunk headers of the two diffs in docs/60 give the same difference, 8 lines and 236 lines.
- **Seven data keys and eight keys in all:** the names in the failure messages of the run on HEAD's script. The failure message of the run on the mutant names eight keys as well.

**Proposed spec or rule changes** (proposed here, not made; `.kiro/specs/` is not edited)
- **Design §9, the list of the script's steps** (`.kiro/specs/m5a-population/design.md`, from line 404): it does not say that the bundle folder is resolved once. Proposed sentence, before step 1: "It resolves the bundle folder, `<store>/inputs/population/<region>/<version>`, once, with one `cd -P` under an emptied `CDPATH`, before it reads any file in it; every check and every upload reads that one folder." And in the paragraph on its test (line 414): "The stub records the SHA-256 of each `--body` it is given."
- **Design §14, the row "Upload"** (line 500): add what is now tested. "On each of three routes where bash's `cd` and the kernel part ways (an exported `CDPATH`; a relative `<store>` with `..` from a current folder entered through a symlink; a `<store>` with `..` after a symlink), with a second whole bundle of other bytes where `cd` would land, the checked bundle's bytes go up; and on one of them the skip rule compares the bucket's ETag with the checked bundle's file. A `<store>` that is not there stops the script before any AWS call, even when the script is started inside a whole bundle and given that bundle's manifest hash."
- **tasks.md, task 9's list of cases** (lines 142 to 145): the same additions as for §14's row.
- **Not proposed here:** anything for `AGENTS.md` or the full spec.

**No agent ran the script against AWS**
- **How it is known.** The script reaches AWS only through the `aws` program (lines 82, 88, 102, 110 and 115). Every run of the script in docs/60 was a pytest case that went through `run` of the test file. `run` writes the stub, puts its folder first on `PATH`, and asserts before it starts the script that `command -v aws` is the stub (lines 121 and 122). It also removes every `AWS_*` variable, points the AWS config and credentials files at an empty file, and sets `AWS_EC2_METADATA_DISABLED=true` and a temporary `HOME` (lines 116 to 120).
- **Which runs.** Of the suite's 31 cases 30 run the script, and `test_header_says_agents_never_run_it` only reads it. The 11 control cases run it through the same `run`. The run on the mutant is the same 31 pytest cases with the mutant in the script's place, and the 30 that run a script run the mutant through the same `run`: the mutant keeps every `aws` call of the script (docs/60, the `diff` of the two files shows line 49 alone), and each goes to the stub. All ran in the container that `sim/tools/host_checks.sh` starts.
- **Runs that are not in docs/60.** The lead and the tester ran the same two test files in earlier rounds, and their outputs are kept under `/tmp/aiops-51-r1/lead/` and `/tmp/aiops-51-r1/tester/` on the agent host. The run named under "No `--` on that `cd`" above is one of the lead's. The two earlier evidence sets (`/tmp/aiops-51-r1/final/` and `/tmp/aiops-51-r1/final2/`), which docs/60 names as superseded, and the lead's runs of rounds 3 and 4 (`r3-*.out` and `r4-*.out` under `/tmp/aiops-51-r1/lead/`) are of the same kind. The outputs looked at there are pytest runs in the same container. They were not read in full for this section.
- The script stays AHMAD ONLY.

**Left open.** No decision of Ahmad's was taken here. The proposed spec changes above are his to accept. Whether the other controls (C2, C4, C5, C6 and C7) go into the suite is left to a later ticket.

**Not changed by this ticket:** no SUMO option is added, removed or changed; no file of another module is changed, `sim/tools/upload_network.sh` included; the open questions and their defaults stay as they are; and the script's arguments are as before.

## Ticket #65: the YAML loaders and the trip-model gate refuse five inputs they let through (30 Dec 2026)

Fixed by Kiro in the AIOps loop (ticket #65, batch `aiops/m5a-fix`) on 30 Dec 2026 (UTC), on the batch's branch at `1635e80` ("the head"). The real output of every run cited here is in `docs/60-evidence/aiops-m5a-fix.md` ("the evidence file"; its entries are `E1`, `E2` and so on), not in the "docs/60" of the sections above. "The ticket" is GitHub issue #65, and "the brief" is the job's brief for it. Line numbers are those of the files as this ticket leaves them. The five inputs are those of points 1, 2, 3, 4 and 6 below. The brief's title said four, because point 6 was still to be measured; it was measured as a fault and taken in. Point 5 changes no behaviour.

**What changed**
- **One file of code:** `sim/simkit/pop/config.py`. Two test files are new: `sim/tests/unit/pop/test_pop_yaml_loader.py` (41 cases) and `sim/tests/unit/pop/test_pop_gate_numbers.py` (23 cases). No line of an existing test changed.
- **`_load_yaml`** (lines 142 to 177) reads the settings file, the sources file and the trip model (`load_settings`, line 393; `load_sources`, line 401; `load_trip_model`, line 792). It sorts a failed read into four refusals (lines 147 to 154), composes the document, refuses a node that is reachable from itself (`_self_reference`, lines 119 to 139), and constructs the document through `_UniqueKeyLoader` (lines 61 to 107), a `yaml.SafeLoader` that refuses a key written twice (`_RepeatedKey`, lines 43 to 51).
- **`numbers`,** inside `gate` (lines 567 to 591), gives a NaN and an integer that `float()` cannot hold a reason each.
- **Not changed by this ticket:** no SUMO option is added, removed or changed; `sim/simkit/errors.py` and `sim/simkit/cli.py` are untouched; no pydantic model changed, so the schemas under `scenarios/schema/` stay; no file of another module is changed; and the open questions and their defaults stay as they are.

**The points**
1. **A file that cannot be decoded or read.** At the head `_load_yaml` caught `FileNotFoundError` and `yaml.YAMLError` only, so a file that is not UTF-8, a folder and a file the reader may not open each left `simkit pop build` as a traceback with exit 1. Now the first is `InvalidInput` (exit 2, `... is not UTF-8 text: ...`), a folder is `InputUnreadable` and a file that cannot be read is `InputAccessDenied` (both exit 3, `... cannot be read: <the system's words>`), each with a `command_failed` line and nothing written under the output folder.
   - **The class for a folder is `InputUnreadable`.** `sim/simkit/errors.py` has three classes with exit 3: `MissingInput`, `InputAccessDenied` ("a permission fault, not a missing input", line 32) and `InputUnreadable` ("for a reason other than missing or denied", line 39). A folder is there and is not denied, so the third is the one whose words fit, and `sim/simkit/store.py` sorts a failed read the same way (lines 149 to 160). The other convention in the code is `is_file()` and then `MissingInput` "not found" (`sim/simkit/cli.py` lines 68 and 69, `sim/simkit/pop/cli.py` lines 33 and 34, `pop/polygons.py` lines 108 and 109, `pop/sources.py` lines 209 and 210), which calls a folder missing. It was not taken, because the path exists. The exit code is 3 either way.
   - **The unreadable file is tested.** The test container runs as root, for which mode 000 stops no read. So the loader test gives up root for the read (`os.seteuid(65534)`, restored after), and the build test starts the command as uid 65534. Both first show that the same reader reads a readable copy in the same folder.
2. **A share that is NaN.** At the head both tests of `numbers` were false for a NaN (`v < 0` and the sum test), so the gate gave no reason, and the build exited 0 and wrote a trips table. Now it is one gate reason, `<block>.<key>: NaN is not a share`: a failed gate, exit 0, no trips, and the reason in the manifest and in `checks.json`.
3. **An integer share beyond the float range.** At the head `float(v)` raised `OverflowError`, and the build ended with exit 1 and that exception as the last line on stderr. Now it is one gate reason, `<block>.<key>: an integer beyond the float range is not a share`, without the digits, and for a negative such integer beside `negative`; a mapping that holds one, or a NaN, is not put to the sum rule.
4. **A repeated key.** At the head `yaml.safe_load` kept the last value and said nothing, and a build whose trip model wrote `return_home` a second time exited 0. Now the load stops as `InvalidInput` (exit 2), at any depth, naming the file, both spellings and both lines: `... repeats a key: 'a' at line 3 is the same key as 'a' at line 1; a mapping may write each key once`.
   - **The reading of "the same key"** is the brief's: a mapping is refused when, as loaded, it would hold fewer keys than its text writes. So two spellings that load as one dictionary key are a repeated key (`1` and `1.0`, `yes` and `true`, `a` and `"a"` are tested), and keys that stay apart as loaded are not (`0` and `"0"`, tested).
5. **Three outcomes that had no test** (design §14): a trip-model file that is not YAML, a trip model that is not a mapping, and a model that meets every gate rule but not the model's shape. They are unchanged. Each now has tests, which pass on the head's code and fail on a copy that changes the outcome.
6. **An alias that refers to itself** (`note: &a [*a]`). At the head the trip model loaded as a list that holds itself, `gate` then ran into `RecursionError`, and the build ended with exit 1; the settings and sources files refused the same text already, but for the model's validation errors and not for the alias. Now `_load_yaml` refuses it for all three files as `InvalidInput` (exit 2), before anything is constructed: `... holds an alias that refers to itself: the value that starts at line N contains itself`. It is `InvalidInput` and not a gate reason because it is a property of the file's YAML, like "not YAML" and a repeated key. A guard in the gate alone would hand the value on to the typed model, whose refusal of a `note` that is not text is one of the outcomes the ticket leaves unpinned.

**Measured first** (the brief's criteria 4 and 6 ask for both; neither is an entry of the evidence file)
- **Before `config.py` was edited,** a scratch test run through `host_checks.sh` in a copy of the head's tree printed these. PyYAML is 6.0.4, read as `yaml.__version__` in the container the tests run in (the project pins `pyyaml==6.0.4`, `sim/pyproject.toml` line 16). `yaml.safe_load` returns the last value for a key written twice, at the top level (`{'a': 2}`), in a nested mapping and in a mapping inside a list. It returns one key for `1` and `1.0`, for `yes` and `true` and for `a` and `"a"`, and two keys for `0` and `"0"`. The alias loads as a list that holds itself, `gate` raises `RecursionError`, and the build exits 1. The tests of points 4 and 6 are the evidence for these (E6).
- **Merge keys, on the code as it ends** (no test pins this, by the brief). A mapping that merges another and writes one of the merged keys again (`base: &b {x: 1, y: 2}`, `m: {<<: *b, x: 9}`) still loads, as `{'x': 9, 'y': 2}`, since the check looks at the keys that a mapping's own text writes. A merged mapping that itself writes a key twice is refused. None of the five committed files that `test_the_committed_files_still_load` loads holds `<<` (`grep -c`, run while this section was written).

**Test against point.** One row per group of cases, with the number of cases in brackets. "Head" is the head's code against the tests as they end (E5; by file, E6 for the loader file and E7 for the gate file, which name each failed case with what the head's code did). "End" is the code as it ends (E30).

| Point | Tests (cases) | The code at the head | The code as it ends | Entries |
| --- | --- | --- | --- | --- |
| 1, not UTF-8 | `test_a_file_that_is_not_utf8_is_invalid_input` (3), `test_a_build_with_a_file_that_is_not_utf8_exits_2` (3) | `UnicodeDecodeError` left the loader; the build exited 1 with it | `InvalidInput`, exit 2 | head E6, end E30 |
| 1, a folder | `test_a_folder_is_input_unreadable` (3), `test_a_build_with_a_folder_exits_3` (3) | `IsADirectoryError`; the build exited 1 | `InputUnreadable`, exit 3 | E6, E30 |
| 1, cannot be read | `test_a_file_that_cannot_be_read_is_access_denied` (3), `test_a_build_with_a_file_that_cannot_be_read_exits_3` (3) | `PermissionError`; the build exited 1 | `InputAccessDenied`, exit 3 | E6, E30 |
| 2, NaN | `test_a_nan_share_is_a_gate_reason` (4), `test_a_nan_share_written_in_yaml_is_a_gate_reason` (1), `test_a_build_with_a_nan_share_writes_no_trips` (1) | the gate gave no reason; the build exited 0 and wrote trips | one reason; the build exits 0 with no trips and the reason recorded | E7, E30 |
| 2, infinity (as at the head) | `test_infinity_alone_is_still_refused_through_the_sum` (1), `test_infinity_beside_minus_infinity_is_still_refused_as_negative` (1) | passes: `shares sum to inf, not 1`; `...: negative` | the same | E7, E30; fails on c4 (E18) and c5 (E20) |
| 3, an integer beyond the range | `test_an_integer_beyond_the_float_range_is_a_gate_reason` (2), `test_an_integer_beyond_the_float_range_written_in_yaml_is_a_gate_reason` (1), `test_a_build_with_an_integer_beyond_the_float_range_writes_no_trips` (1) | `OverflowError`; the build exited 1 | one reason; the build exits 0 with no trips | E7, E30 |
| 3, as at the head | `test_an_integer_a_float_can_hold_is_refused_through_the_sum` (1), `test_1_0e309_loads_as_infinity_and_is_refused_through_the_sum` (1), `test_1e309_loads_as_text_and_is_refused_as_not_a_number` (1) | passes: `10**308` gets `shares sum to 1e+308, not 1`; `1.0e+309` loads as infinity and gets the sum reason; `1e309` loads as text and gets `'1e309' is not a number` | the same | E7, E30; fails on c4 (E18) and c6 (E22) |
| 4, a repeated key | `test_a_repeated_key_is_refused` (3), `test_a_repeated_key_is_refused_at_any_depth` (3), `test_two_spellings_that_load_as_one_key_are_refused` (3), `test_a_build_with_a_repeated_key_in_the_trip_model_exits_2` (1) | loaded, the last value won; the build exited 0 | `InvalidInput`, exit 2 | E6, E30 |
| 4, as at the head | `test_two_keys_that_stay_apart_as_loaded_are_not_a_repeated_key` (1), `test_the_committed_files_still_load` (5) | passes | the same; the five committed files load, with the values `yaml.safe_load` gives | E6, E30; fails on c7 (E24) and c8 (E26) |
| 5, not YAML | `test_a_trip_model_that_is_not_yaml_is_invalid_input` (2), `test_a_build_with_a_trip_model_that_is_not_yaml_exits_2` (1) | passes: `InvalidInput`, exit 2 | the same | E6, E30; fails on c1 (E12) |
| 5, not a mapping | `test_a_trip_model_that_is_not_a_mapping_fails_the_gate` (4), `test_a_build_with_a_trip_model_that_is_not_a_mapping_writes_no_trips` (2) | passes: one reason, a failed gate, exit 0, no trips | the same | E7, E30; fails on c2 (E14) |
| 5, the shape | `test_a_model_that_meets_every_gate_rule_but_not_the_shape_is_invalid_input` (1), `test_a_build_with_a_model_that_misses_the_shape_exits_2` (1) | passes: `InvalidInput`, exit 2 | the same | E7, E30; fails on c3 (E16) |
| 6, the alias | `test_an_alias_that_refers_to_itself_is_refused` (3), `test_a_build_with_an_alias_that_refers_to_itself_exits_2` (1) | trip model: loaded, then `RecursionError` in the build (exit 1); settings and sources: refused, but not for the alias | `InvalidInput`, exit 2, for all three files | E6, E30 |

- **42 of the 64 new cases fail on the head's code, and 22 pass there** (E5; by file, E6 `32 failed, 9 passed` and E7 `10 failed, 13 passed`). The 22 are the 11 cases of point 5's three outcomes (3 + 6 + 2) and 11 cases whose outcome the ticket's criteria word as today's (2 + 3 + 6).
- **Each of the 22 is shown failing on a changed copy** of the tree as it ends, with one hunk changed in `config.py`: c1 raises `MissingInput` in the `is not YAML` clause, c2 gives no reason for a model that is not a mapping, c3 has no typed-model check, c4 never fires the sum rule, c5 has no `negative` rule, c6 has no `is not a number` reason, c7 compares keys as text, and c8 remembers keys across the whole document. The odd entries from E11 to E25 are the `diff`s, and the even ones from E12 to E26 the runs. c0, the unchanged copy, is the control: both files pass there (E8, E9 and E10).
- **The third outcome's test** asserts that the gate gives exactly one reason, that it starts with the shape prefix, and that `_unknown_keys` finds nothing. So it holds the typed-model path (`config.py` lines 738 to 742) and not the unknown-key path (line 737).

**The walk of criterion 1.** What `path.read_text(encoding="utf-8")` and the YAML load can raise, and what `_load_yaml` does with each as it ends. "A test" is a case of E30. "Read" is read from the code and from how Python and PyYAML behave, and not run. The walk holds the known ones, not all, and the two comments in `_load_yaml` say so (lines 143 and 144, and 155 to 157). By the brief, none of the rows that say "not caught" is fixed here.

| Raised | What `_load_yaml` does | Known from |
| --- | --- | --- |
| `FileNotFoundError` | `MissingInput`, exit 3, as before | a test (`test_a_model_with_a_shape_error_exits_2` in `test_pop_trips.py` asserts `MissingInput` for a trip model that is not there) |
| `PermissionError` | `InputAccessDenied`, exit 3 | a test |
| `IsADirectoryError` | `InputUnreadable`, exit 3 | a test |
| any other `OSError` (a path under a file, a symlink loop, a name too long, an I/O error) | `InputUnreadable`, exit 3 | read |
| `UnicodeDecodeError` | `InvalidInput`, exit 2 | a test |
| `ValueError` for a path that holds a NUL byte; `MemoryError`; a FIFO or device that never ends | not caught (the last would block) | read |
| `yaml.YAMLError` (scanner, parser, composer, constructor, reader) | `InvalidInput`, exit 2, `is not YAML` | a test for a parser error and for an unhashable key; the others read |
| a key written twice in one mapping | `InvalidInput`, exit 2 | a test |
| a node that is reachable from itself | `InvalidInput`, exit 2 | a test |
| not a `yaml.YAMLError`: `ValueError` (an unquoted date that does not exist, such as `2026-02-30`; an integer of more than 4300 digits; `0x_`), `KeyError`, `IndexError` or `AttributeError` (`!!bool`, `!!int`, `!!timestamp` on text that is not one), `RecursionError` (deep nesting) | not caught: still a traceback, exit 1 | read |

**Read, not run**
- **The ordinary-user branch of the six cannot-be-read cases** (mode 000 alone, with no change of user) is read, not run. CI's runner takes it; the container that ran every entry is root.
- **Every row of the walk marked "read"** is read, not run. A scratch probe that is not in the evidence file showed several of them; it is not evidence.
- **`1` beside `true`** is refused as one key by reading: Python holds the two as one dictionary key, and the loader's docstring names the pair (lines 62 to 68). No test has that pair.
- **A NaN in the settings or sources file** goes to those files' pydantic models, whose refusals `load_settings` and `load_sources` turn into `InvalidInput` (lines 397 and 398, 405 and 406). This is read. Which of their fields refuse a NaN was not checked, and this ticket changes none of those checks.
- **The other callers of `yaml.safe_load`** (seven lines in `sim/simkit`, two in `cli/simcli` and three in `lambdas`, by `grep`) are not changed and were only read: each still keeps the last value of a repeated key. The ticket's report lists them.

**What changes for the sections above.** No sentence above this section is edited. The search was `grep -n -i` over lines 1 to 330 for: gate, YAML, trip model, trip-model, exit 2, exit 3, exits 2, exits 3, traceback, `code_sha256`, passed, deselected, cases, tests, the last, at the end, document's, below, above, `config.py`, loader, not a number, NaN, UTF-8, repeated, alias. Lines 3 and 330 hold none of the words and were found by reading.
- **Line 3** ("Every verification's real output is in `docs/60-evidence/m5a-population.md`"): it speaks of tasks 1 to 10. This ticket's output is in the batch's evidence file. "Nothing here ran against AWS" holds for this ticket too: no entry's command is an `aws` or a `sim` call.
- **Line 15** (task 1's row): it still names `config.py`, which this ticket changes. The two new test files stand beside `test_pop_config.py`.
- **Lines 34 to 39** (deviation 5): each clause holds. The list of what the gate refuses beyond design §7 is no longer complete: a NaN share and an integer share beyond the float range are refused too (points 2 and 3).
- **Line 40** (deviation 6): every sentence holds. Beside "a `--trip-model` path that does not exist exits 3", a path that is a folder or a file that cannot be read now exits 3 as well, and a file that is not UTF-8, writes a key twice or holds an alias that refers to itself exits 2. The same now holds for the settings and sources files.
- **Line 69** ("the template-reading tests skip where `scenarios/` is absent"): it holds, and now also for three of the five cases of `test_the_committed_files_still_load` (`klang-valley`, `sources` and `trip-model-template`), which carry the same skip mark.
- **Line 87** (the proposal for design §7): the design has since taken up deviations 5 to 7 (design.md lines 303, 309 and 333). What this ticket proposes for §7 is new, and is below.
- **`code_sha256`** (lines 109, 119 and 120, of Task 12's and Task 15's own time): `code_sha256` changes with this ticket, as with any change of a file under `simkit/pop` (design §9), because `config.py` changed; no file holds a value of it beside the name (E32: the search prints nothing and exits 0), so nothing is rewritten, and no population has been built from real data yet. Line 119's "28 lines of seven files" is a count of 28 Dec 2026 and was not taken again.
- **Lines 130 and 310** (851 passed with 49 deselected; 1040 and 1046 passed, 125 deselected): counts of their own time. The head gives 1046 passed (E2), and the code as it ends 1110 passed, 125 deselected (E31).
- **Line 5 and line 1408 of `docs/60-evidence/m5a-population.md`** (this report's lines 136 and 290 speak of line 5): this ticket corrected both (E33 shows the two hunks), because since ticket #51's section was added there line 5 was no longer complete, ticket #51 had asked that nothing above its section there be changed, and line 1408 said so; line 5 now names ticket #51 among the exceptions to "no real figure was read" and says that the upload script ran inside pytest cases, and line 1408 says what holds now. Line 136 and line 290 ("Line 5 of docs/60 is not edited this time; ...") tell of their own time and stay.
- **Lines 283 and 292** (ticket #51's "No sentence above this section is made untrue" and "it was the document's last line and is now followed by this section"): both speak of ticket #51's section and of lines 1 to 146, and hold there. Line 330 was the document's last line until now, and this section follows it. Line 146, to which line 143 points, is still the list for task 13, and this ticket adds nothing to it.
- **Every other hit** is unaffected: trips, the gate and the template in general, which hold (lines 8, 20, 33 and 67); a word hit by chance (lines 31, 43, 55, 59, 63, 65, 96, 97 and 111); what `code_sha256` hashes and Task 15's tests of it, with `bundle.py` unchanged (lines 53, 88, 113, 118, 121, 126, 128, 129, 131, 134 and 141); pointers within a section (lines 106 and 138); and the rest of ticket #51's section (lines 150 to 328), which counts its own cases and points within itself, with the upload script and `test_pop_upload.py` unchanged.

**Counts, and how each was taken**
- **41 and 23 cases, 64 in all:** the result lines of E6 (32 + 9) and E7 (10 + 13), and of c0's runs (E9 `41 passed`, E10 `23 passed`); the parametrize lists of the two test files give the same. The brackets of the table's 13 rows add up to 64. The 18 cases of point 1 are six test functions on the three files.
- **42 and 22:** E5's result line, `42 failed, 283 passed`, where 283 is the head's 261 (E1) and 22.
- **325 and 1110 passed:** E30 and E31, which is 261 (E1) and 1046 (E2) with 64 more, 125 deselected as before.
- **Line numbers** of `config.py`, `errors.py`, `store.py`, the four `is_file()` places, `pyproject.toml`, design.md and this report were taken with `grep -n` on the files as they end.

**Proposed spec or rule changes** (proposed here, not made; `.kiro/specs/` is not edited). All are for `.kiro/specs/m5a-population/design.md`.
- **§7, the gate's list, line 299:** "Every numeric leaf is a number, and every set of shares sums to 1 within 1e-9." Proposed, after it: "A NaN and an integer beyond the range of a float are not numbers for this rule: each gets a reason that names the block and the key, and the sum rule is not applied to a set of shares that holds one."
- **§7, "Three outcomes", line 338:** "the file is not YAML; or". Proposed: "the file is not UTF-8 text, is not YAML, writes a key twice in one mapping (keys compared as loaded), or holds an alias that refers to itself; or".
- **§7, "Three outcomes", line 343:** "**A missing input stops the build (exit 3),** before anything is generated: `--trip-model` names a file that does not exist." Proposed: "**An input that is missing or cannot be read stops the build (exit 3),** before anything is generated: `--trip-model` names a file that does not exist, a folder, or a file that cannot be read. The settings and sources files are treated the same."
- **§13, line 483, the first cell:** "Settings, sources or trip model invalid (the trip model: not YAML, an unknown key, or one that meets every gate rule but not the model's shape; §7); name-map gap; a source missing a year, column or district; polygons not matching the districts". Proposed for its bracket: "(any of the three: not UTF-8 text, not YAML, a key written twice in one mapping, or an alias that refers to itself; the trip model also: an unknown key, or one that meets every gate rule but not the model's shape; §7)", with the rest of the cell as it is.
- **§13, line 485, the first cell:** "`--trip-model` names a file that does not exist (§7)". Proposed: "The settings file, the sources file or `--trip-model` names a file that does not exist, a folder, or a file that cannot be read (§7)".
- **§14, line 498, the bullet:** "known from the code only, with no test yet: a trip-model file that is not YAML (exit 2), a trip model that is not a mapping (one reason, a failed gate), and a model that meets every gate rule but not the model's shape (exit 2);". It is no longer true of the three outcomes. Proposed in its place: "three further outcomes of §7, each at the loader or the gate and through `simkit pop build`: a trip-model file that is not YAML (exit 2), a trip model that is not a mapping (one reason, a failed gate), and a model that meets every gate rule but not the model's shape (exit 2);". And one new bullet: "the loader of the settings, sources and trip-model files: for each file, at the loader and through the build, a file that is not UTF-8 (exit 2), a folder and a file that cannot be read (exit 3); a key written twice, at any depth and in two spellings that load as one key, and an alias that refers to itself (exit 2); the committed files still load; and the gate's numbers: a NaN share and an integer share beyond the float range each give one reason and no trips, and infinity keeps its reasons;".
- **Not proposed here:** anything for `AGENTS.md` or the full spec.

**For Ahmad to confirm**
- **The reading of "the same key"** (point 4). It also refuses `1` beside `true`, which Python holds as one key.
- **The class for a folder:** a folder, and any other failure of the read that is neither "missing" nor "denied", is `InputUnreadable`, and a permission fault is `InputAccessDenied`. The module's other readers call a folder missing (`MissingInput`).
- **Every `OSError` of the read is caught,** not only a folder and a permission fault, since the ticket's goal says "cannot be read".
- **The alias that refers to itself is `InvalidInput`** (exit 2) for all three files, not a gate reason (exit 0).
- **A NaN and an integer beyond the range each get a reason of their own,** and the sum rule is not applied to that mapping. Infinity keeps the reasons it had.
- **A merge key (`<<`)** whose mapping writes one of the merged keys again still loads (YAML's merge rule). No test pins it.
- **The title** of this section says five inputs where the brief's said four.

## Ticket #67: the gate refuses the synthetic fixture's approver written as `!!binary` (30 Dec 2026)

Fixed by Kiro in the AIOps loop (ticket #67, batch `aiops/m5a-fix`) on 30 Dec 2026 (UTC), on the batch's branch at `57f1eae`, ticket #65's commit ("the head"). The real output of every run cited here is in entries E34 to E48 of `docs/60-evidence/aiops-m5a-fix.md` ("the evidence file"). "The ticket" is GitHub issue #67, and "the brief" is the job's brief for it. Line numbers are those of the files as this ticket leaves them.

**The fault.** At the head `gate` compared `approval.by` with the text `synthetic fixture` by `==` (`sim/simkit/pop/config.py`, the head's line 530), and a value written as YAML `!!binary` loads as bytes, which never equal text, so the gate gave no reason. The typed model then took the bytes as that text (`Approval.by`, line 466), and `simkit pop build` wrote trips and exited 0 with `SIMKIT_ALLOW_SYNTHETIC_TRIP_MODEL` not set (E37), against design §7 (`.kiro/specs/m5a-population/design.md`, line 307).

**The fix.** A new helper, `_is_synthetic_approver` (lines 519 to 523), compares a bytes value with the approver's text encoded as UTF-8, and any other value with the text as before; `gate` calls it at line 537, and the reason keeps its words (line 538). Bytes are never decoded, no gate reason is added, no typed model changed, and the gate still leaves the type of `approval.by` unchecked (design §7, lines 326 to 331).

**What changed.** One file of code, `config.py` (794 lines at the head, 801 now), which holds the fix and the corrected comment below. One test file is new, `sim/tests/unit/pop/test_pop_gate_approver.py` (96 lines, three cases). No line of an existing test changed, and `popfix.py` is as it was.

**The edge of "as text"** (the brief's criterion 2). "The reason" is the one of line 538, and "the variable" is `SIMKIT_ALLOW_SYNTHETIC_TRIP_MODEL`. "Scratch probe" is one scratch test file, run through `host_checks.sh` in a copy of the head's tree and in a copy of the tree as it ends (Python 3.12.16, PyYAML 6.0.4, pydantic 2.14.4). It is not an entry of the evidence file; the brief allows it for this table and for the comment below. Its two outputs differ in three lines, all of the exact `!!binary` value with the variable not set: the gate, `trips.approved` and the build.

| `approval.by` | The text form | The bytes form at the head | The bytes form now |
| --- | --- | --- | --- |
| exactly `synthetic fixture`, the variable not `1` | refused, with a reason that names `synthetic fixture`; the build exits 0 and its manifest says that no trips were written: `test_the_synthetic_model_needs_the_test_switch` (`test_pop_trips.py`, line 192) and `test_the_synthetic_model_outside_tests_gives_no_trips` (`test_pop_end_to_end.py`, line 89), among the cases of E34 and E45. That the reason is the one of line 538, word for word: scratch probe, not an entry | no reason; the build exits 0 and writes trips (E37) | refused with the same reason; the build exits 0 and writes no trips (E39, E45) |
| exactly `synthetic fixture`, the variable `1` | accepted (the last assertion of the first of those two cases; E34, E45) | accepted (E37) | accepted (E39, E45) |
| `Synthetic Fixture`, or the exact words with a blank before or a blank after | no reason from this rule: it is another approver, and the build writes trips with the variable not set (scratch probe, not an entry) | the same as the text form (scratch probe, not an entry) | the same (scratch probe, not an entry) |
| bytes that are not UTF-8: `!!binary /w==`, the one byte 0xFF, and `!!binary 'synthetic fixture'`, which loads as twelve bytes that are not UTF-8 | there is no text form (read, not run) | no reason from the approval rule. The typed model refuses the value (`trip model shape: ... string_unicode`), `trips.approved` raises `InvalidInput`, and the build exits 2 with no manifest and no traceback; its last line on stderr has the class `invalid_input` (scratch probe, not an entry) | the same, line for line (scratch probe, not an entry) |

**Test against the code.** Each case goes through `_binary_model` (lines 27 to 39 of the new file): it writes the synthetic trip model with `by: !!binary c3ludGhldGljIGZpeHR1cmU=` (`AS_BINARY`, line 24), loads it through `config.load_trip_model`, and asserts that the loaded approver is `bytes` and equals the approver's text in UTF-8.

| Test | It asserts | The code at the head | The code as it ends |
| --- | --- | --- | --- |
| `test_a_binary_approver_is_refused_at_the_gate` (line 53) | `gate(raw, {})` gives exactly the one reason, and `trips.approved` gives no model and that reason | fails: `the gate gave [] with the variable not set` (E37) | passes (E39, E45) |
| `test_a_build_with_a_binary_approver_writes_no_trips_without_the_variable` (line 64) | `simkit pop build` as its own process, the variable taken out of its environment: exit 0, no `trips.parquet`, `trips.written` false and `trips.reasons` exactly the one reason in the manifest, and the reason in the `trip_model_gate` entry of `checks.json` | fails: `exit 0; trips.parquet written; trips reasons []; the manifest's trips.written is True` (E37) | passes (E39, E45) |
| `test_a_binary_approver_is_accepted_with_the_variable_set_to_1` (line 85) | with the variable `1` the gate gives no reason, and `trips.approved` returns a model whose `approval.by` is the text `synthetic fixture` | passes (E37), as the brief expects of this one case | passes (E39, E45); fails on c1 (E41) |

- **The copies.** E37 ran the head's `config.py` with the new test file (E36: the hashes agree): `2 failed, 1 passed`. E39 ran c0, which holds `config.py` and the test file as they end (E38): `3 passed`. E45 is the worktree. c1 changes one hunk, at line 537, so that the bytes form is refused whatever the variable says (E40). There the acceptance case fails with `the gate gave ["approved by 'synthetic fixture': a test fixture, refused outside tests"] with the variable set to 1`, and the two refusal cases pass (E41, `1 failed, 2 passed`). c0 and c1 are this ticket's copies, not those of line 376.

**The comment in `_load_yaml`** (lines 164 and 165, ticket #65's; the brief's criterion 7) is corrected. No line of code in `_load_yaml`, `_self_reference` or `_UniqueKeyLoader` changed (`git diff`, read while this section was written).
- **At the head** it said that a mapping that merges itself (`&a {<<: *a}`) "would recurse without end in `flatten_mapping`".
- **Measured** by the same scratch probe (not an entry), on PyYAML 6.0.4, which `sim/pyproject.toml` pins (line 16): nothing recurses. `yaml.safe_load` returns `{'m': {}}` for `m: &a {<<: *a}` and `{'m': {'x': 1}}` for `m: &a {<<: *a, x: 1}`. For the first text `_self_reference` finds the mapping's node before construction and nothing after it, and the node's pairs go from 1 (the merge pair) to 0; `flatten_mapping` alone does the same, and `yaml.SafeLoader` and `config._UniqueKeyLoader` print the same lines. `config.load_trip_model` refuses both texts on the head's code and on the code as it ends (`... holds an alias that refers to itself: the value that starts at line 1 contains itself`). `note: &a [*a]` loads as a list that holds itself, and `_self_reference` finds its node before construction and after it.
- **The new words:** "Before construction: `flatten_mapping` takes the merge pair out of a mapping that merges itself (`&a {<<: *a}`), so after it this check would find nothing and that mapping would load as `{}`."

**`code_sha256`** changes with this ticket, because `config.py`, a file under `simkit/pop`, changed (design §9), and no file holds a value of it beside the name: verification 6's search prints nothing and exits 0 (E47).

**No word of design §7 needs to change,** so nothing is proposed. Line 307 states the rule whatever way the value is written, and the code now follows it for the `!!binary` form too; lines 326 to 331 still hold, because no value of `approval.by` gets a reason for its type.

**The limit of the fix** (read, not run). The ticket closes the `!!binary` form for the fixture's approver only. Elsewhere the gate still reads a `!!binary` value as not text where the typed model takes it as text: `_todo_paths` looks for `TODO(calibration)` in text only (line 496), and `_matches` compares a row's `key` value by `==` (line 785). The brief leaves both unchanged, and the ticket's report lists them.

**Read, not run.** No value raises in `_is_synthetic_approver`: for a list, a mapping or a number its second branch is the head's expression, and bytes are compared, never decoded. Design §7 was read at lines 296 to 331. That the two older cases of the edge table's first row are among those of E34 and E45 is read from the entries' command, which runs the whole folder, and from their result lines: an entry shows its last 20 lines only.

**What changes for the sections above.** No line above this section is edited (E48: no line is taken out of this report). The search was `grep -n -i` over lines 1 to 436 for: recurs, `config.py`, passed, deselected, cases, tests, the last, at the end, document's, below, above, `code_sha256`, gate, approv, binary, synthetic, fixture, comment, flatten, merge.
- **Ticket #65's line numbers of `config.py`** (line 334, "as this ticket leaves them"). Nothing before line 519 moved, so its numbers below 519 stand. From `gate` on each is now 7 higher: `load_trip_model` is line 799 (line 338 says 792), `numbers` is lines 574 to 598 (line 339 says 567 to 591), the typed-model check is lines 745 to 749 and the unknown-key line is 744 (line 377 says 738 to 742 and 737).
- **Lines 337 and 403** (one file of code and two new test files; "it still names `config.py`"): they tell of ticket #65. This ticket changes `config.py` again, and a third test file stands beside the two.
- **Lines 357, 409 and 417** (`325 passed`; `1110 passed, 125 deselected`; E30 and E31): counts of ticket #65's end, which E34 and E35 give again for the head. The code as it ends gives `328 passed` (E45) and `1113 passed, 125 deselected` (E46). The 41, 23 and 64 cases of ticket #65's two test files are unchanged.
- **Line 408** (`code_sha256`, with lines 109, 119 and 120): it changes again with this ticket, as said above, and again nothing is rewritten.
- **Line 411** ("Line 330 was the document's last line until now"): it tells of ticket #65's time. Line 436 was the last line until this ticket, and this section follows it.
- **Lines 3 and 334** (where the real output is): this ticket's output is in the batch's evidence file too. "Nothing here ran against AWS" (line 3) holds for this ticket: no command of E34 to E48 is an `aws` or a `sim` call.
- **Lines 351, 354, 373 and 392** (every hit of "recurs"): all four speak of `RecursionError`, for a list that holds itself and for deep nesting, and hold. No sentence of the document speaks of the comment at lines 164 and 165, of the fixture's approver or of `!!binary`.
- **Every other hit** is unaffected. The gate in general (lines 8, 33 to 40, 87 and 404) holds: this ticket adds no gate rule, and the approver's rule is design §7's own. Line 379's two comments of `_load_yaml` (lines 143 and 144, and 155 to 157) stand as they were, and line 355's merge keys are another case than a mapping that merges itself.

**Counts, and how each was taken**
- **Three new cases:** the lines that start `def test_` in the new file (`grep -c`, taken while this section was written), none of them parametrized, and `collected 3 items` in E37.
- **325 and 328, 1110 and 1113:** the result lines of E34 and E45, and of E35 and E46. Each second number is the first and the three new cases, with 125 deselected both times.
- **Lines of files:** 801 and 96 by `wc -l` on the files as they end, and the head's 794 by `git show HEAD:sim/simkit/pop/config.py | wc -l`, all taken while this section was written. E48 gives 10 lines added to `config.py` and 3 taken out, which is the 7.
- **Line numbers** of `config.py`, the three test files, `pyproject.toml`, design.md and this report were taken with `grep -n` on the files as they end, and the head's line 530 with `grep -n` on `git show HEAD:sim/simkit/pop/config.py`.

**Not changed by this ticket:** no SUMO option is added, removed or changed; no typed model changed, so the schemas under `scenarios/schema/` stay; `sim/simkit/errors.py`, `sim/simkit/pop/trips.py` and every file of another module are untouched. No decision of Ahmad's was taken here, and the two places of the limit above are left open.

## Ticket #97: the gate says "quote it" for YAML's own value forms, and refuses a key value that names nothing (30 Dec 2026)

Fixed by Kiro in the AIOps loop (ticket #97, batch `aiops/m5a-fix`) on 30 Dec 2026 (UTC), on the batch's branch at `39e8f7c`, ticket #67's commit ("the head"). The real output of every run cited here is in entries E49 to E67 of `docs/60-evidence/aiops-m5a-fix.md` ("the evidence file"). "The ticket" is GitHub issue #97, and "the brief" is the job's brief for it. By the brief, the two refusals are rules 2 and 4 of what Ahmad decided on ticket #66 (28 Dec 2026, 02:48 UTC). Line numbers are those of the files as this ticket leaves them. Both refusals are gate reasons: a failed gate is not an error, and the build exits 0, writes no trips and records each reason (design §7, line 334).

**What changed.** One file of code, `sim/simkit/pop/config.py` (801 lines at the head, 854 now). New in it: `import datetime` (line 8), `KEY_VALUES` (lines 422 to 428, under its comment on lines 420 and 421), `_UNQUOTED_TIME` (line 536), `_is_whole_number` (lines 539 to 541), `_shown` (lines 544 to 549) and five places in `gate`, named below. `_profiles` (lines 824 to 834) now builds from `KEY_VALUES`. One test file is new, `sim/tests/unit/pop/test_pop_gate_quote_and_keys.py` (357 lines, 30 cases). Not changed: no line of an existing test; no typed model, so the schemas under `scenarios/schema/` stay; no SUMO option is added, removed or changed; `sim/simkit/errors.py`, `sim/simkit/pop/trips.py` and every file of another module are untouched (E62 lists the files that changed).

**Rule 2, "quote it".** YAML has value forms of its own. Unquoted, a date loads as a date, a trip count as a whole number, and a time such as `18:00` as the whole number 1080.
- **The date** (lines 565 to 567). At the head the gate had no rule for a date in `approval.date`: alone it got only the typed model's refusal, which stopped the build with exit 2, and beside another failing rule it got no reason at all. Now it gets `approval.date: 2026-12-20 is a date to YAML, not text; quote it ("2026-12-20")`, alone or beside other reasons, and the build exits 0 with no trips.
- **The trip counts** (lines 709 to 711). At the head keys of a `distribution` that are whole numbers of 0 and up got no reason of the gate's own: alone, only the typed model's refusal, and beside another failing rule no reason at all (a negative one got "is not a trip count", and keeps it). Now each whole-number key gets its reason, `trips_per_day[0].distribution: the trip count 0 is a number to YAML, not text; quote it ("0")`.
- **The times** (`day_start`, lines 569 to 571; a bin's start and end, lines 763 to 765). At the head a whole number there got `day_start 600 is not HH:MM` or `depart_profiles[1].bins[0]: '1080' is not HH:MM`, and no bin's times were checked while `day_start` was unusable. Now `day_start` gets `day_start: 600 is a number where a time belongs; YAML reads an unquoted time such as 18:00 as a number, so quote the time, as in "18:00"`, and a bin gets one reason that shows its two ends as loaded, `depart_profiles[1].bins[0]: [1080, 1439] holds a number where a time belongs; YAML reads an unquoted time such as 18:00 as a number, so quote each time, as in "18:00"`. Each stands in place of "is not HH:MM" (the `elif` of line 572; the `continue` of lines 769 and 772), and the bin's reason does not wait for a usable `day_start` (it is given before the test of line 766).
- **`true` is not a whole number** (`_is_whole_number`, line 541). To Python a bool is an int. A `true` as a trip count, as `day_start` or as a bin's start or end keeps the reason it had at the head and is not told to quote.

**Rule 4, a key value that names nothing** (lines 648 to 658, in `keyed`). At the head a row of `trips_per_day`, `purposes` or `modes` whose `key` gave a field a value that no person or household can have got no reason for it: `{sex: femal}` beside a catch-all row passed the gate and the build wrote trips, and a value of a type that the typed model does not take got only that model's refusal when nothing else was wrong, and no reason beside another failing rule. Now the value of each of the five key fields is compared by `==` with the field's values in `KEY_VALUES`, the same values from which `_profiles` builds, and a value that equals none gets `trips_per_day[1]: key sex is 'femal', which names nothing: no person or household has that value (sex is one of: female, male)`, whatever its type (text, a number, null, a list, a mapping and bytes are tested).

**Test against rule.** One row per group of cases, with the number of cases in brackets. "Head" is the head's `config.py` against the new test file, in a copy (E51: the hashes agree; E52: `26 failed, 4 passed`, each `FAILED` line saying what the head's code did). "End" is c0, a copy of the tree as it ends (E53: the hashes; E54: `30 passed`), and the worktree (E64). Every case writes the model as a person writes it, loads it through `config.load_trip_model` (`_model`, lines 78 to 90 of the test file), and first asserts what the loader gave.

| Rule | Tests (cases) | The code at the head (E52) | The code as it ends (E54, E64) |
| --- | --- | --- | --- |
| 2, the date | `test_an_unquoted_date` (2), `test_a_build_with_an_unquoted_date_writes_no_trips` (1) | fails. Alone: the typed model's reason (`trip model shape: ... approval.date ... Input should be a valid string`). Beside `return_home: maybe`: `['return_home must be true or false']`, nothing about the date. The build: `exit 2`, class `invalid_input` | passes: the date's reason, alone and beside the other reason; the build exits 0, writes no `trips.parquet`, and has the reason in its manifest and in the `trip_model_gate` entry of `checks.json` |
| 2, the trip counts | `test_unquoted_trip_counts` (1) | fails: the typed model's reason (`4 validation errors`) | passes: four reasons, for 0, 1, 2 and 3 |
| 2, a bin | `test_an_unquoted_bin` (3: both ends, the start, the end) | fails: `'1080' is not HH:MM` for both ends and for the start, `'1439' is not HH:MM` for the end | passes: one reason, which shows `[1080, 1439]`, `[1080, '23:59']` or `['18:00', 1439]`, and no reason that holds "is not HH:MM" |
| 2, a bin's unquoted time beside a text that is no time | `test_an_unquoted_time_beside_a_text_that_is_no_time` (2: the text as the start, as the end) | fails: `'25:00' is not HH:MM` alone for `["25:00", 18:00, 0.5]`, and `'1080' is not HH:MM` for `[18:00, "25:00", 0.5]` | passes. The text start: two reasons, `'25:00' is not HH:MM` as at the head and the bin's, which shows `['25:00', 1080]`. The text end: the bin's reason alone, which shows `[1080, '25:00']`; the text gets none |
| 2, `day_start`, and a plain number | `test_an_unquoted_day_start` (1), `test_every_time_unquoted` (1), `test_a_plain_number_where_a_time_belongs` (2) | fails: `day_start 600 is not HH:MM`, and that alone when every bin is unquoted too; a plain `1080` in a bin: `'1080' is not HH:MM` | passes: the `day_start` reason; with every time unquoted, four reasons, for `day_start` and for each of the three bins; a plain `600` or `1080` gets the reason of the unquoted time |
| 2, `true` (as at the head) | `test_true_is_not_a_whole_number` (4: a count, `day_start`, a bin's start, a bin's end) | passes: no `FAILED` line names them. Each asserts the one reason it had, `True is not a trip count`, `day_start True is not HH:MM` or, for a bin's start and for its end, `'True' is not HH:MM`, and that no reason holds "quote" | the same. The count's case fails on c1 (E56), that of `day_start` on c2 (E58), and both of the bin on c3 (E60) |
| 4, each block and type | `test_a_key_value_that_names_nothing` (10) | fails. No reason at all for `femal`, for `1`, for `employd` in `purposes` and for `"true"` as `owns_car` in `modes`. The typed model's reason for `[female]`, null, `{a: 1}`, `5`, `1.5` and `85` as `age_band` | passes: exactly the key reason, which shows `'femal'`, `1`, `'employd'`, `'true'`, `['female']`, `None`, `{'a': 1}`, `5`, `1.5` or `85` |
| 4, where no row covers | `test_a_key_value_that_names_nothing_where_no_row_covers` (1) | fails: only `trips_per_day: no row matches ...` | passes: that reason and the key reason |
| 4, `!!binary` | `test_a_binary_key_value_names_nothing` (1) | fails: no reason | passes: the key reason, with `b'female'` |
| 4, through the build | `test_a_build_with_a_key_value_that_names_nothing_writes_no_trips` (1) | fails: `exit 0; trips.parquet written; trips reasons []` | passes: exit 0, no trips, the reason recorded as for the date |

- **26 of the 30 new cases fail on the head's code, and 4 pass there** (E52). The 4 are the cases of `test_true_is_not_a_whole_number`, which pin what stays as it was. Three are those of the brief's criterion 5. The fourth, `true` as a bin's end, was added after the job's inner review and is not one of the brief's exceptions: by the brief's criterion 10 it is reported as a new case that passes on the head's code, with the changed copy that makes it fail (c3, E60). Each of the four is shown failing on a copy of the tree as it ends in which one line takes a bool for a whole number: c1 at the distribution key (line 709), c2 at `day_start` (line 569), c3 at a bin (line 763), where the one line gives a bool at either end the "quote" reason. E55, E57 and E59 are the `diff`s (exit 1, one line changed in each). E56 and E58 are the runs of c1 and c2, each `1 failed, 29 passed`, and E60 is that of c3, `2 failed, 28 passed`: no other case fails, and each failure says that a reason holds "quote". c0 to c3 are this ticket's copies, not those of lines 376 and 465.

**Measured** (the brief's criteria 1, 8 and 14). "Scratch probe" is one scratch test file, run on a copy of the head's tree and on a copy of the tree as it ends (Python 3.12.16, PyYAML 6.0.4, pydantic 2.14.4, by its first line). It is not an entry of the evidence file; the brief allows it for this table, and every cell that holds a result says so. "No trips" is a build that exits 0 and writes no `trips.parquet`. The rows of criteria 8 and 14 are measured only: none is pinned by a test of this ticket, and none is decided here.

| Criterion | The model's text | At the head | As it ends |
| --- | --- | --- | --- |
| 1 | `date: 2026-12-20`, nothing else wrong | one reason, the typed model's; the build exits 2 and leaves no bundle (scratch probe, not an entry) | the date's reason; no trips (scratch probe, not an entry) |
| 1 | the same beside `return_home: maybe` | 1 reason, `return_home must be true or false`, and none about the date; no trips (scratch probe, not an entry) | 2 reasons, the date's and that one; no trips (scratch probe, not an entry) |
| 1 | `distribution: {0: 0.2, 1: 0.3, 2: 0.4, 3: 0.1}` | one reason, the typed model's; the build exits 2 and leaves no bundle (scratch probe, not an entry) | four count reasons; no trips (scratch probe, not an entry) |
| 1 | the bin `[18:00, 23:59, 0.5]`, which loads as `[1080, 1439, 0.5]`; `day_start: 10:00`, which loads as 600 | `'1080' is not HH:MM`; `day_start 600 is not HH:MM`; no trips either time (scratch probe, not an entry) | the bin's reason; the `day_start` reason; no trips either time (scratch probe, not an entry) |
| 1 | unquoted times, as the loader gives them | `6:30`, `9:59`, `10:00`, `18:00` and `23:59` load as the whole numbers 390, 599, 600, 1080 and 1439; `06:00`, `04:00`, `00:00`, `06:30` and `09:59` stay text (scratch probe, not an entry) | the same (scratch probe, not an entry) |
| 1 | a second `trips_per_day` row with key `{sex: femal}`, or `{sex: 1}`, beside the catch-all row | with source `synth`: no reason, and the build exits 0 and writes trips. With source `assumption`: one reason, that `assumption` is not enough for a row that reads sex (R3.4), and no trips (scratch probe, not an entry) | with source `synth`: the key reason. With source `assumption`: that reason and the key reason. No trips either way (scratch probe, not an entry) |
| 8 | `{owns_car: 1, owns_motorcycle: 0}` in place of `true` and `false` | no reason; trips written (scratch probe, not an entry) | the same (scratch probe, not an entry) |
| 8 | key `{sex: TODO(calibration)}`; key `{income: high}` | one reason each, `TODO(calibration) at trips_per_day[1].key.sex` and `trips_per_day[1]: unknown key fields ['income']`; no trips (scratch probe, not an entry) | the same, and no key reason (scratch probe, not an entry) |
| 8 | `key:` null, `[]`, `0`, `""` or `false` | one reason, the typed model's (`Input should be a valid dictionary`); the build exits 2 and leaves no bundle (scratch probe, not an entry) | the same (scratch probe, not an entry) |
| 8 | `key: [sex]`; `key: text` | two reasons each, `key must be a mapping of field to value` and `trips_per_day: no row matches ...`; no trips (scratch probe, not an entry) | the same (scratch probe, not an entry) |
| 14 | `employed_only` with a row for `employed` and a row for `unemployed`: real values that no traveller matches | no reason; trips written (scratch probe, not an entry) | the same (scratch probe, not an entry) |
| 14 | a timestamp, `date: 2026-12-20 10:00:00` | one reason, the typed model's; the build exits 2 (scratch probe, not an entry) | `approval.date: 2026-12-20 10:00:00 is a date to YAML, not text; quote it ("2026-12-20 10:00:00")`; no trips (scratch probe, not an entry) |
| 14 | `18:00.5`, which loads as 1080.5, as a bin's start and as `day_start` | `'1080.5' is not HH:MM`; `day_start 1080.5 is not HH:MM`; no trips (scratch probe, not an entry) | the same (scratch probe, not an entry) |
| 14 | `distribution: {-1: 0.2, "1": 0.8}` | one reason, `-1 is not a trip count`; no trips (scratch probe, not an entry) | that reason and `the trip count -1 is a number to YAML, not text; quote it ("-1")`; no trips (scratch probe, not an entry) |
| 14 | `date: 2026-02-30` | the loader raises `ValueError` (`day is out of range for month`); the build exits 1 with a traceback (scratch probe, not an entry) | the same (scratch probe, not an entry) |

**The four places where the gate reads a `!!binary` value as not text.** Lines 476 and 496 of this report name two, and by the brief the reviews of ticket #67 found two more. As the code ends:
- **Closed by this ticket, for a row's `key` value.** `_matches` compares it by `==` (line 838; line 476 says 785) and is unchanged. But bytes equal none of a field's values, so rule 4 now gives the row a reason: `test_a_binary_key_value_names_nothing` (the brief's criterion 9) fails on the head's code, where the gate gave no reason (E52), and passes on the code as it ends (E54, E64).
- **As they were, and not touched:** `_todo_paths` looks for `TODO(calibration)` in text only (line 506; line 476 says 496); a mode name beside its `!!binary` twin in `mode_vehicle` or in a `modes` row's shares (lines 721 to 732); and blank bytes in a source's `citation`, `url` or `where` (line 585). So line 496's "the two places of the limit above are left open" now holds for `_todo_paths` alone.

**For ticket #66** (proposed, not made; `.kiro/specs/` is not edited). Each sentence of `.kiro/specs/m5a-population/design.md` that this change makes untrue or incomplete. §7 was read from line 269 to line 343, and §14 at line 498.
- **Line 297** ("`approval.by` and `approval.date` are set, and `day_start` is a valid `HH:MM`."): incomplete. Proposed, after it: "A date, a trip count and a time are written in quotes. Unquoted, YAML loads a date as a date, and a trip count or a time such as `18:00` as a whole number. Each gets a reason that says to quote it: `approval.date`, each key of a `distribution`, `day_start`, and a bin's start and end (one reason for the bin, given whether or not `day_start` is usable). For a time that reason stands in place of the reason that it is not `HH:MM`. `true` is not a whole number for this rule."
- **Lines 309 to 331** ("Rules the build added"): incomplete. Proposed, as a new bullet after line 319: "**A key value names somebody.** A row of `trips_per_day`, `purposes` or `modes` whose `key` gives `age_band`, `labour_status`, `sex`, `owns_car` or `owns_motorcycle` a value that no person or household can have, such as `{sex: femal}`, is refused, with the values the field has. Values are compared by `==`. A value that holds `TODO(calibration)` keeps that reason alone."
- **Lines 326 and 328** ("a number, `true` or `false`, a date, a list or a mapping gets no reason for its type", for "`approval.by` and `approval.date`, when the value is not empty"): untrue for a date in `approval.date`. Proposed for line 328: "`approval.by`, when the value is not empty, and `approval.date`, when the value is not empty and not a date;".
- **Line 340** ("it meets every gate rule but does not fit the model's shape"): it holds, and fewer models end there. An unquoted date, unquoted trip counts and a key value of a type that the typed model refuses got only the typed model's reason at the head (E52) and now fail the gate. No wording is proposed.
- **Line 498, the gate's bullet of §14** ("the gate (§7), one failing case each: ..."): incomplete. Proposed, as a new bullet after it: "the gate's "quote it" reasons and its refusal of a key value that names nothing: an unquoted date, alone and beside another failing rule; unquoted trip counts; an unquoted bin (both ends, the start, the end), an unquoted time in a bin beside a text that is no time (as the start, as the end), an unquoted `day_start`, every time unquoted, and a plain whole number in each place; `true` keeps its reasons; a key value that names nothing in each of the three blocks and of each type, where no row covers, and written as `!!binary`; and for each rule a build that writes no trips and records the reason;".
- **Found beside those:** the schema's comments on lines 274 and 275 (`approval: {by: null, date: null}` and `day_start`) do not say that the date and the time go in quotes; lines 280 and 291 already show quoted counts and times. Proposed: add "in quotes" to both comments. Lines 310, 321 and 336 were read and hold.

**For Ahmad to confirm.** Each is a reading of the brief that his words on ticket #66 do not settle, stated as what the code does. The first four are the brief's, and the rest are the job's own choices.
- **`day_start` is one of "the unquoted times"** (lines 569 to 571). Ticket #66's body showed only a bin.
- **The "quote" reason stands in place of "... is not HH:MM",** not beside it (line 572 for `day_start`; lines 768 to 772 for a bin).
- **`owns_car: 1` is left as it is.** To Python `1 == True` and `0 == False`, so line 654 finds a value and the row matches as at the head. By the same `==`, `{sex: true}` and `{owns_car: "true"}` are refused: neither equals a value of its field. For `owns_car: "true"` the key reason shows `'true'` and lists `false, true`: it does not tell the author to take the quotes away, though the other new reasons say "quote it".
- **A `!!binary` key value is refused by rule 4,** since bytes equal no text (line 654).
- **A timestamp in `approval.date` gets the date's reason,** because a `datetime` is a `date` to Python (the `isinstance` of line 565). **`-1` as a trip count gets the count reason beside "is not a trip count"** (lines 709 to 713). That count reason says `quote it ("-1")`, and a model that follows it still fails the gate: a quoted `"-1"` gets "is not a trip count" (line 713). Neither the timestamp nor `-1` is pinned by a test.
- **A bin gets one reason,** also when both ends are whole numbers (line 763). It is given whether or not `day_start` is usable, and also when the bin's other end holds `TODO(calibration)`: lines 763 to 765 stand before the test of line 766.
- **Everything else about a bin is as at the head** (lines 767 to 780). The check ends at the first of start and end that is not HH:MM. So a text start that is not a time keeps its "is not HH:MM" beside the reason for an unquoted end, and a text end after an unquoted start still gets no reason: `test_an_unquoted_time_beside_a_text_that_is_no_time` pins both. That a bin with an unquoted start or end gets no width or straddle reason is read from the code (the `continue` of lines 769 and 772), not pinned.
- **A plain whole number, such as `day_start: 600`, is told to quote "the time"** (lines 570 and 571), since once loaded the gate cannot tell it from `10:00`.
- **How a reason shows a value.** The key reason lists the values the field can have (lines 655 to 658). The count, `day_start`, bin and key reasons show the value as Python's `repr()` prints it (`_shown`): `None`, `True`, `b'female'`, `['female']`. `_shown` prints a placeholder for an integer that Python refuses to print (lines 546 to 549), so building a new reason does not raise. For `day_start` that changes an outcome: at the head such an integer raised from the `!r` of the head's line 544, and now it gets the `day_start` reason (read from the code, not pinned). Where an expression of the head's own prints such an integer (`str(x)` at line 766, `str(k)` at line 712), it raises as at the head.
- **Only text that holds `TODO(calibration)` is passed over by rule 4** (lines 652 and 653); it keeps its own reason. **`KEY_VALUES` is the one definition of the values** (lines 422 to 428), and `_profiles` builds from it (lines 827 to 831).

**Read, not run.** The job's own choices above are read from the code at the lines given. No test pins those marked "not pinned", what a quoted `"-1"` gets, a bin whose other end holds `TODO(calibration)`, `{sex: true}` or `_shown`'s placeholder. That the typed model's reason stood alone at the head, and that beside another failing rule unquoted trip counts and such a key value got no reason there, is read from the head's line 745 (`if not reasons:`, before the typed model is tried): a `FAILED` line of E52 shows the first 240 characters of the gate's list. That `_profiles` builds the profiles it built is read: `KEY_VALUES` holds the tuples that the five loops named, in the loops' order. That the new cases and the older gate tests are among the cases of E64 and E65 is read from the two commands, which run the folder and the whole suite, and from their result lines: an entry shows its last lines only. What Ahmad decided on ticket #66 is quoted from the brief. The job's orchestrator read his comment there on GitHub (28 Dec 2026, 02:48 UTC) before the work began: it is word for word what the brief quotes.

**What changes for the sections above.** No line above this section is edited (E67: no line is taken out of this report or of the evidence file). The search was `grep -n -i` over lines 1 to 496 for: `config.py`, "line" and "lines" before a number, passed, deselected, cases, tests, test files, the last, at the end, document's, below, above, `code_sha256`, gate, quote, a date, `approval.date`, `day_start`, HH:MM, trip count, key, shape, typed model, unchecked, left open, binary, `_todo_paths`, `_matches`, `_profiles`.
- **Line numbers of `config.py`** (lines 334 and 440, "as this ticket leaves them", and line 481). Every one has moved, by `git diff`. The head's lines 8 to 418 are 1 higher (the import), and its lines 419 to 525 are 10 higher (`KEY_VALUES`). `gate` starts 26 higher, at line 552, and the shift grows inside it to 53 from the head's line 720 on. **1 higher:** `_RepeatedKey` 44 to 52; `_UniqueKeyLoader` 62 to 108, its docstring 63 to 69; `_self_reference` 120 to 140; `_load_yaml` 143 to 178, its refusals 148 to 155, its comments 144 and 145, 156 to 158, and 165 and 166; `load_settings` 394 and `load_sources` 402, with 398 and 399, and 406 and 407 (lines 338, 379, 397, 398, 467, 487 and 488 say one less). **10 higher:** `Approval.by` 476 and `_is_synthetic_approver` 529 to 533 (lines 442 and 444 say 466, and 519 to 523). **26 higher:** the approver's call 563 and its reason 564 (line 444 says 537 and 538; lines 448 and 452 say 538; line 465 says 537). **32 higher:** `numbers` 606 to 630 (line 481 says 574 to 598, and line 339 says 567 to 591). **53 higher:** the unknown-key line 797 and the typed-model check 798 to 802 (line 481 says 744, and 745 to 749; line 377 says 737, and 738 to 742); `load_trip_model` 852 (line 481 says 799, and line 338 says 792). The two lines of ticket #67's limit are given above. "The head's line 530" (lines 442 and 494) is of ticket #67's head and stands. Line 481's "its numbers below 519 stand" told of ticket #67's time.
- **Lines 34 to 39, 87 and 404** (deviation 5's list of what the gate refuses beyond design §7, its proposal for design §7, and ticket #65's "no longer complete"): incomplete once more. The gate now also gives the "quote it" reasons and refuses a key value that names nothing. **Line 40** (deviation 6: a model "that passes every gate rule but not the model's shape" exits 2): it holds. An unquoted date and unquoted trip counts no longer pass every gate rule, so they are a failed gate (exit 0) and no longer end there.
- **Lines 444, 474 and 488** (ticket #67: "no gate reason is added", "No word of design §7 needs to change", "this ticket adds no gate rule"): they tell of ticket #67 and hold for `approval.by`. This ticket adds gate reasons, and design lines 326 and 328 no longer hold for a date in `approval.date` ("For ticket #66" above).
- **Lines 476 and 496** (the limit of ticket #67's fix): one of the two places is closed for a row's `key` value, as said above. **Line 392** (an unquoted date that does not exist is not caught by the loader): it holds, and the table above has the measurement.
- **Counts of earlier tickets' time.** Lines 446 and 493 (`config.py` at 801 lines): it has 854 now. Lines 337, 403 and 482 (two, then three new test files): this ticket's is the fourth of the batch. Lines 483 and 492 (`328 passed`; `1113 passed, 125 deselected`): E49 and E50 give them again for the head, and the code as it ends gives `358 passed` (E64) and `1143 passed, 125 deselected` (E65). The 41, 23 and 3 cases of the three older test files, and the counts of lines 130, 212 to 312 and 357 to 417, are of their own time or of files that this ticket does not change.
- **`code_sha256`** (lines 408, 472 and 484, with lines 109, 119 and 120): it changes again with this ticket, because `config.py`, a file under `simkit/pop`, changed (design §9), and no file holds a value of it beside the name: verification 6's search prints nothing and exits 0 (E66). Nothing is rewritten.
- **Pointers to the document's end.** Line 485 ("Line 436 was the last line until this ticket") tells of ticket #67's time, as lines 292 and 411 tell of theirs. Line 496 was the last line until this ticket, and this section follows it. Lines 3, 334 and 440 (where the real output is): this ticket's output is in the batch's evidence file too, and "Nothing here ran against AWS" (line 3) holds for it: no command of E49 to E67 is an `aws` or a `sim` call.
- **Every other hit** is unaffected. Ticket #51's section (lines 148 to 330) cites no line of `config.py` and counts its own cases. The lines of `errors.py`, `store.py`, the `is_file()` places and the older test files that lines 344, 452 and 457 to 463 cite are of files that this ticket does not change. The scratch probe of line 448 and the copies of line 465 are ticket #67's, not this ticket's.

**Counts, and how each was taken** (those by `grep`, `wc -l` and `git diff` were taken while this section was written, and are not entries)
- **30 cases:** the new file has 13 lines that start `def test_` and 23 lines with `pytest.param(` (`grep -c`): six test functions are parametrized over the 23, and seven are not. The result lines of E52 (26 + 4) and E54 (`30 passed`) give the same, and the brackets of the first table's rows add up to 30.
- **328 and 358, 1113 and 1143:** the result lines of E49 and E64, and of E50 and E65. Each second number is the first and the 30 new cases, with 125 deselected both times.
- **Lines of files:** 854 and 357 by `wc -l` on the files as they end, and the head's 801 by `git show HEAD:sim/simkit/pop/config.py | wc -l`. E67 gives 59 lines added to `config.py` and 6 taken out, which is the 53. **Line numbers** of `config.py`, the new test file, design.md and this report were taken with `grep -n` on the files as they end, the head's with `grep -n` on `git show HEAD:sim/simkit/pop/config.py`, and the shifts from `git diff`.
