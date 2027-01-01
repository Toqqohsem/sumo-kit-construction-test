# M5a Population generator: tasks

Stage 40 (plan, part 2). Execute in order, with two exceptions. Task 15, added by the revision of 10 Dec 2026, runs before task 13 (see task 13's "Depends on"). Tasks 16 to 19, added by the revision of 31 Dec 2026 (ticket #76), build and run the cross-check of requirements › R7: tasks 16 to 18 wait for nothing in tasks 11 to 15 and may run before them, and task 19 runs after task 13 (see each task's "Depends on"). Run each task's verification before starting the next (AGENTS §6). Each verification uses only what this task and earlier ones built. Paste every verification's real output into `docs/60-evidence/m5a-population.md`. Record deviations, with reasons, in `docs/50-implementations/m5a-population.md`.

Conventions:
- **Start condition.** This spec's PR is merged, and M2 is merged (D1). M3 is needed only by task 13 and by the tasks that wait for it (14 and 19). Task 15 also needs the spec revision of 10 Dec 2026 merged (AGENTS §2). Tasks 16 to 19 need the spec revision of 31 Dec 2026 (ticket #76) merged.
- **Commands.** They run from the repository root in a POSIX shell. A verification is one command line; `&&` chains are allowed. Host tests run in `sim/tools/host_checks.sh`'s container (`python:3.12-slim`, as CI's host), which is how this Windows build host runs them. In Git Bash, `docker run` commands need `MSYS_NO_PATHCONV=1` and `$(pwd -W)` for `$PWD`, as M2's deviation 3 records.
- **No AWS.** No task calls AWS. Network access: task 11 needs it, and it is Kiro's (D3). Since the revision of 31 Dec 2026 (ticket #76), so do task 17, for its download of the dataset, and task 19, if the files must be fetched again; both are Kiro's (D23). The comparison of R7 itself runs with no network.
- **Flagged** tasks are the ones this plan is least sure of. Stop and ask whenever reality departs from `design.md`.
- **Synthetic until task 12.** Tasks 1–10 use only the synthetic region (D7). No real figure enters the repository before Kiro's source task, and every fixture says it is invented.
- **Three deliveries, a fourth, and four more.**
  1. The build PR carries tasks 1–10, proven on the synthetic region.
  2. Tasks 11 and 13 are Kiro worker tasks, written after the build PR merges.
  3. Tasks 12 and 14 are Claude Code PRs.

  The build PR says this split plainly (AGENTS §12). Trips wait for OQ-9–OQ-11 in any case. The revision of 10 Dec 2026 adds a fourth delivery: task 15, a build PR of its own (code, docs/50 and docs/60). The revision of 31 Dec 2026 (ticket #76) adds four more, for the cross-check of requirements › R7: task 16, a build PR of its own (code, docs/50 and docs/60); task 17, a Kiro worker task; task 18, a PR of its own for the name maps; and task 19, a Kiro worker task after task 13.

---

- [ ] 1. **Settings, sources and trip-model models; the synthetic region** (the settings shape is hard to change once populations exist)
  - Action:
    - `config.py`: pydantic models for the settings (design §3), the sources file (§4) and the trip model (§7). The gate is a function that returns every reason it fails.
    - The synthetic region (D7): two districts; tables in each published shape; a FeatureCollection of MultiPolygons; settings; sources; and the synthetic approved trip model. Everything is invented and labelled, with a README.
    - `scenarios/population/`:
      - `.gitattributes`;
      - the template `trip-model.yaml` (every value `TODO(calibration)`);
      - `klang-valley.yaml` as design §3;
      - `sources.yaml` with every URL and a null hash, which `build` and `check-sources` refuse (exit 2).
    - Extend `simkit schema` with the three schemas.
  - Files: `sim/simkit/pop/{__init__,config}.py`, `sim/simkit/schema_export.py`, `scenarios/schema/{population-settings,population-sources,trip-model}.schema.json`, `scenarios/population/{.gitattributes,klang-valley.yaml,sources.yaml,trip-model.yaml}`, `sim/tests/fixtures/pop/*`, `sim/tests/unit/pop/test_pop_config.py`
  - Depends on: spec merged
  - Verify: `bash sim/tools/host_checks.sh sim/tests/unit/pop/test_pop_config.py sim/tests/unit/test_schema_export.py`
  - Requirements: R1.1, R1.5, R3.1, R3.2

- [ ] 2. **Import: readers, forbidden columns, name map, state substitutions, percent tables**
  - Action: `sources.py` per design §4–§5. Host tests on the synthetic tables:
    - every reader checks its columns;
    - only `overall` ethnicity rows survive, and the column is gone;
    - `religion` and `nama` planted in test copies are dropped and named, but `trace` is kept;
    - name keys resolve by source id and year range;
    - a district missing from a table stops the build, unless it is sent to a state table;
    - percent shares outside their rounding bound stop the build;
    - a hash mismatch stops the build.
  - Files: `sim/simkit/pop/sources.py`, `sim/tests/unit/pop/test_pop_sources.py`
  - Depends on: 1
  - Verify: `bash sim/tools/host_checks.sh sim/tests/unit/pop/test_pop_sources.py`
  - Requirements: R1.1–R1.6

- [ ] 3. **Persons and ids**
  - Action: `persons.py` (D2) and `ids.py` (R2.9). Tests:
    - exact cell counts, with a `Decimal` case where float rounding would differ, at fractions 1 and 0.01;
    - ids unique and usable in SUMO;
    - the same seed gives the same persons.
  - Files: `sim/simkit/pop/{persons,ids}.py`, `sim/tests/unit/pop/test_pop_persons.py`
  - Depends on: 2
  - Verify: `bash sim/tools/host_checks.sh sim/tests/unit/pop/test_pop_persons.py`
  - Requirements: R2.1, R2.9, R4.4

- [ ] 4. **Households: sizes, income, vehicles, home places** — *flagged*
  - Action: `households.py` and `polygons.py` per design §6. Tests:
    - the λ solve hits the published mean to 1e-12, and the inversion draws are zero-truncated;
    - every person sits in exactly one household, with a head of 20 or over;
    - the stops for m ≤ 1, too few heads, and mean ≤ median;
    - the log-normal's median and mean match the fit's;
    - exact vehicle counts;
    - the band index agrees with a plain ray cast on the synthetic polygons;
    - every home lies inside its district;
    - a polygons file missing a district stops the build.
  - Files: `sim/simkit/pop/{households,polygons}.py`, `sim/tests/unit/pop/test_pop_households.py`
  - Depends on: 3
  - Verify: `bash sim/tools/host_checks.sh sim/tests/unit/pop/test_pop_households.py`
  - Flag: if the synthetic region cannot exercise every stop with plausible invented values, change the fixture, not the method.
  - Requirements: R2.2, R2.3, R2.5, R2.7

- [ ] 5. **Labour, sector, occupation, driving style, route familiarity**
  - Action: `labour.py` (D9, D10) and `style.py` (R2.6). Tests:
    - the IPF meets both margins, and stops after 1,000 rounds on an impossible table;
    - largest-remainder ties break in the fixed order;
    - only employed persons have a sector and job;
    - sex-specific mixes;
    - style null without shares;
    - with synthetic shares, `style.draw` takes only the shares and the generator (its signature and single call site are checked);
    - `route_familiarity` is null.
  - Files: `sim/simkit/pop/{labour,style}.py`, `sim/tests/unit/pop/test_pop_labour_style.py`
  - Depends on: 3
  - Verify: `bash sim/tools/host_checks.sh sim/tests/unit/pop/test_pop_labour_style.py`
  - Requirements: R2.4, R2.6, R2.8, R3.4

- [ ] 6. **Trips, behind the gate** — *flagged*
  - Action: `trips.py` per design §7. Tests:
    - the template fails the gate with every reason listed;
    - each rule of the gate, one failing case each, including `assumption` on a block keyed on `labour_status`;
    - the synthetic model is refused without `SIMKIT_ALLOW_SYNTHETIC_TRIP_MODEL=1`;
    - with the synthetic approved model:
      - trip ids equal the SUMO vehicle ids;
      - departures are in order per person;
      - a bin before `day_start` maps past 86,400;
      - trip 1 starts at home, and with `return_home` the last trip ends there;
      - a `no_vehicle` trip has a null `vehicle_class`.
  - Files: `sim/simkit/pop/trips.py`, `sim/tests/unit/pop/test_pop_trips.py`
  - Depends on: 4, 5
  - Verify: `bash sim/tools/host_checks.sh sim/tests/unit/pop/test_pop_trips.py`
  - Flag: the trip model's shape (design §7) is a first draft. If your answers to OQ-9–OQ-11 need another shape, that is a spec change.
  - Requirements: R3.1–R3.4

- [ ] 7. **Lineage, row hash, checks, bundle, `simkit pop` commands**
  - Action:
    - `lineage.py`, `rowhash.py`, `checks.py`, `bundle.py` and `cli.py` (`inspect`, `check-sources`, `build`) per design §8–§13;
    - `PopulationChecksFailed` (exit 9) in `errors.py`;
    - `simkit pop` registered in `sim/simkit/cli.py`.
    - Host tests:
      - every column has a lineage entry;
      - the streamed row hash equals M2's `row_hash`;
      - the forbidden-column check fails on a planted column;
      - the rounding bound at fractions 1 and 0.01;
      - an existing version refused;
      - the manifest has no timestamps or paths, and `code_sha256` ignores `.pyc` files;
      - `--version` of the wrong form refused;
      - bias-corrected Cramér's V on hand-computed tables (0 when independent, about 1 when perfectly associated);
      - the relative-poverty share against the analytic Φ(ln(threshold / median) / σ);
      - feasibility and diversity on a toy table, including a combination that rounds to zero;
      - `inspect` prints columns, years and names without a sources file.
  - Files: `sim/simkit/pop/{lineage,rowhash,checks,bundle,cli}.py`, `sim/simkit/errors.py`, `sim/simkit/cli.py`, `sim/tests/unit/pop/test_pop_bundle_checks.py`
  - Depends on: 6
  - Verify: `bash sim/tools/host_checks.sh sim/tests/unit/pop/test_pop_bundle_checks.py`
  - Requirements: R4.1–R4.4, R5.1–R5.5, R6.1

- [ ] 8. **End to end on the synthetic region**
  - Action: a host test that runs `simkit pop build` on the synthetic region:
    - twice, as separate processes with different `PYTHONHASHSEED`, asserting identical row hashes and manifest bytes;
    - with the template trip model (no trips; reasons recorded);
    - with the synthetic approved model (trips written, one past 86,400);
    - no table in the bundle has a forbidden column;
    - the synthetic region's cells sum exactly to its published totals; a test copy of the sources file whose total row for one district is raised by 5.0 thousand and re-pinned gives exit 9, `match_totals` naming that district, and no bundle; a copy raised by only 1.0 thousand still builds.
  - Files: `sim/tests/unit/pop/test_pop_end_to_end.py`
  - Depends on: 7
  - Verify: `bash sim/tools/host_checks.sh sim/tests/unit/pop/test_pop_end_to_end.py`
  - Requirements: R4.4, R5.1, R5.4, R6.3, R6.4

- [ ] 9. **Upload script for Ahmad** — *flagged: never run it against AWS*
  - Action: `sim/tools/upload_population.sh` per design §9, steps 1–8, and its host test against the sealed stub design §9 describes. Cases:
    - a wrong manifest hash, a tampered file, a stray file and a bad version name each stop it before any AWS call;
    - an existing version and a 403 each stop it before any upload;
    - a rerun skips keys that hold the same bytes, and stops on a key that holds other bytes;
    - a 404 uploads every file, with the manifest last.
  - Files: `sim/tools/upload_population.sh`, `sim/tests/unit/pop/test_pop_upload.py`
  - Depends on: 7
  - Verify: `bash -n sim/tools/upload_population.sh && bash sim/tools/host_checks.sh sim/tests/unit/pop/test_pop_upload.py`
  - Requirements: R4.5

- [ ] 10. **CI-equivalent run, completion report, evidence, build PR**
  - Action:
    - Run CI's steps.
    - Finish docs/50 and docs/60 for tasks 1–9.
    - Open the build PR. State that tasks 11–14 follow, and that trips wait for OQ-9–OQ-11. List M5a-P1–P5.
  - Files: `docs/50-implementations/m5a-population.md`, `docs/60-evidence/m5a-population.md`
  - Depends on: 1–9
  - Verify: `bash sim/tools/host_checks.sh && docker build -t simkit:ci sim && docker run --rm simkit:ci pytest -m golden`
  - Requirements: all but the Klang Valley figures; AGENTS §12

- [ ] 11. **Fetch and transcribe the sources** — *flagged: Kiro worker task, needs network access* (D3)
  - Action: after the build PR merges, Claude Code writes one Kiro worker task from the template, with exact commands. Kiro:
    - runs `docker info` first;
    - downloads every source in design §4's table, at the URL given, or the Parquet link the named page shows, which it reports;
    - reports each file's size and SHA-256;
    - runs `simkit pop inspect` on each table, under `docker run --network none`;
    - transcribes Table 3.8 of the *Basic Amenities Survey Report 2024* (pp. 86, 88), and works out the average household size from Table 3 of the *Special Report: Living Quarters Malaysia* (OQ-15), both as design §4 says, in its CSV vocabulary; reports each report's SHA-256 and the page numbers it read, and does not commit the pages;
    - reports any published occupation × industry table, any published occupation by state table (by sex too, if one is published), and any labour-force table by age at district or state level (OQ-18; D10; D15), each with its URL, years, grain and licence, or says that none was found;
    - reports a source that states no reuse licence.

    Kiro decides nothing: a URL that fails, a column that differs or an unreadable page is reported, not worked around.

    **How the search for those tables ended** (added by the revision of 31 Dec 2026, ticket #76). It was made on 24 Dec 2026, on DOSM's time-series page. It found four state tables: the labour force by age group, and employed persons by age group, by occupation and by industry (requirements › Source facts; OQ-20). No occupation by industry table and no district table was seen on that page. The annual Labour Force Survey report was not read. Ahmad closed the search on 31 Dec 2026 (ticket #42), in his words: "the search is closed with what was found on 24 Dec 2026." So the report line above asks for no further search.
  - Files (Kiro's PR): `kiro-runs/<issue>/sources/*`, `kiro-runs/<issue>/inspect.txt`, `docs/60-evidence/kiro-<issue>.md`
  - Depends on: the build PR merged. OQ-1, OQ-5, OQ-15 and OQ-18 change what is fetched: their answers apply where given, their defaults otherwise, and the issue names which.
  - Verify: the commands the issue lists, with their output in Kiro's evidence
  - Requirements: R1.1, R6.2

- [ ] 12. **Review and commit the sources; fill the Klang Valley settings** (Claude Code)
  - Action:
    - Check every transcribed value against its page, and recompute each average household size from its two printed counts. The reports are not in the repository: fetch each by its URL and check its SHA-256.
    - Copy the files to `scenarios/population/sources/`, and fill `sources.yaml` with their hashes.
    - Bring both settings files into line with design §3 and §4 as revised on 24 Dec 2026: `census2020_kf_district` becomes `living_quarters_2020_t3`, and Kuala Lumpur and Putrajaya get their names in that source. In `sources.yaml`:
      - the renamed entry gets its own `url`, `file`, `publisher`, `document`, `table` and `pages`, and `document` says that the averages are this project's calculation;
      - the Amenities entry's `table` says sheet `3.8`;
      - both transcribed entries get their `document_sha256`, and a `licence` in place of the placeholder, because the bundle's `ATTRIBUTION.txt` prints it. It says what task 11 found: the report says "All rights reserved"; DOSM's site terms allow reuse with the source named; "Data source: Department of Statistics Malaysia"; and the link to the Malaysian Government Open Data Terms of Use 1.0.
    - `test_klang_valley_settings_and_sources_load_and_agree` asserts that every source hash is null, which stops being true here. Make it assert that every source hash, and each transcription's `document_sha256`, is set. The polygons' hash stays null until M3's task 14.
    - In `lineage.py`, the text of `households.size` says "published average household size", and "the published average covers private households". Make it say that the average is worked out from the census's counts for housing units (OQ-15). The docstring of `households.py` follows. In `cli.py`, the `household_size` check writes `source_mean` in place of `published_mean` (design §11); no other behaviour changes.
    - Record these code changes in docs/50.
    - Confirm the settings' spellings, years and state substitutions against `inspect.txt` and the two CSV files.
    - Run `check-sources`. Any licence question goes to Ahmad first.
  - Files: `scenarios/population/{sources.yaml,klang-valley.yaml}`, `scenarios/population/sources/*`, `sim/simkit/pop/{cli.py,households.py,lineage.py}`, `sim/tests/unit/pop/test_pop_config.py`, `docs/50-implementations/m5a-population.md`, `docs/60-evidence/m5a-population.md`
  - Depends on: 11; OQ-17, answered by Ahmad on 9 Dec 2026 (ticket #42): `population_district.parquet` is committed as published, with its `ethnicity` column, and the reader keeps dropping that column on import (R1.3)
  - Verify: `bash sim/tools/host_checks.sh sim/tests/unit/pop && docker build -q -t simkit:dev sim && docker run --rm --network none -v "$PWD:/w:ro" -w /w simkit:dev simkit pop check-sources --settings scenarios/population/klang-valley.yaml` (exits 0; prints each table's rows, years and districts; it does not read the polygons file, which may not exist until M3's task 14)
  - Requirements: R1.1–R1.6

- [ ] 13. **Build the Klang Valley population** — *flagged: Kiro worker task* (D14)
  - Action: after task 12 merges and M3's task 14 has committed `scenarios/regions/klang-valley.geojson`, Claude Code writes one Kiro worker task. Kiro:
    - runs `docker info` first;
    - builds `klv-2024-v1` twice, into two stores, with the template trip model, so no trips until OQ-9 is answered, and the commands below;
    - reports wall time and peak memory (`build-metrics.json`), rows per table, each district's polygon vertex count and tries per home, the full `checks.json`, both manifests and their SHA-256s, which must be equal.

    On exit 9, or an out-of-memory kill, it reports and stops. It never changes a source or a setting to pass.
  - Files (Kiro's PR): `kiro-runs/<issue>/{checks.json,manifest.json,build-metrics.json,figures.txt}`, `docs/60-evidence/kiro-<issue>.md`
  - Depends on: 12; M3 task 14; 15, because a version is never rewritten (R4.3), so the first real manifest must carry `code_sha256` as design §9 now defines it, not the narrower hash
  - Before building: the polygons entry in the settings is filled with the hash and network version of the committed `klang-valley.geojson` (task 12's PR, or a small follow-up), so the build can verify it.
  - Verify, in order:
    1. `mkdir -p "$HOME/popstore" "$HOME/popstore2" "$HOME/popwork" && docker build -q -t simkit:dev sim`
    2. `docker run --rm --network none --user "$(id -u):$(id -g)" -v "$PWD:/w:ro" -v "$HOME/popstore:/store" -v "$HOME/popwork:/work" -w /w simkit:dev simkit pop build --settings scenarios/population/klang-valley.yaml --version klv-2024-v1 --trip-model scenarios/population/trip-model.yaml --out /store --work /work/klv-2024-v1`
    3. the same with `$HOME/popstore2` as `/store` and `--work /work/klv-2024-v1-b`
    4. `diff -q "$HOME/popstore/inputs/population/klang-valley/klv-2024-v1/manifest.json" "$HOME/popstore2/inputs/population/klang-valley/klv-2024-v1/manifest.json" && sha256sum "$HOME/popstore/inputs/population/klang-valley/klv-2024-v1/manifest.json"` (`diff -q` compares the two files byte for byte; the AIOps loop's shell lists, in `ops/aiops/kiro/make_agents.py`, have `diff` and no `cmp`)
  - Flag: memory for Petaling (about 2.4 million persons) is unmeasured. An out-of-memory kill is a finding for Ahmad, not a failure of the task.
  - Requirements: R2.1–R2.9, R5.1–R5.5, done-when

- [ ] 14. **Record the Klang Valley run** (Claude Code, after reviewing Kiro's PR)
  - Action:
    - Add the figures, `checks.json` and the manifest SHA-256 (the upload script's argument) to docs/60, and any finding to docs/50.
    - Raise each report-only finding with Ahmad, for example the relative-poverty misfit.
  - Files: `docs/50-implementations/m5a-population.md`, `docs/60-evidence/m5a-population.md`
  - Depends on: 13
  - Verify: `grep -q "<the manifest SHA-256 from Kiro's evidence>" docs/60-evidence/m5a-population.md` (the issue's real hash, written into the command when the task runs)
  - Requirements: done-when

- [ ] 15. **`code_sha256` covers the four files design §9 adds** (added by the revision of 10 Dec 2026; runs before task 13)
  - Action:
    - In `bundle.code_sha256`, hash the seven items of design §9: every `*.py` file of `simkit/pop`, `simkit/rng.py` and `simkit/timewin.py`, as today, and now also `simkit/outputs/rowhash.py`, `simkit/models.py`, `simkit/errors.py` and `simkit/__init__.py`. The sort order and what each file contributes stay as they are. Bring the function's docstring into line.
    - Tests, in `test_pop_bundle_checks.py`:
      - the scratch package of `test_code_sha256_ignores_pyc` holds all seven items, and its hash still equals the installed package's. The test keeps its present assertions: `.pyc` files leave the hash unchanged, and a byte added to a file of `simkit/pop` changes it;
      - the scratch package's hash equals one the test computes itself, as `bundle.py` does today: for each file, in the order of its POSIX path relative to the `simkit` package, the path, a newline, the length in bytes as a decimal number, a newline, then the bytes. So the order and the framing cannot change unnoticed;
      - a byte added to each of the four new files changes the hash, one case each (each case fails on the code as it is before this task);
      - a `*.py` file outside the seven leaves the hash unchanged, two cases: `simkit/outputs/__init__.py` changed in the scratch package (design §9 names it as not hashed), and a new file added under `simkit/` (the list is exact; it is not every file of simkit).
    - Committed values: none to update. On 10 Dec 2026 a search of the whole repository, `sim/tests`, `scenarios` and `docs` included, found the name `code_sha256` only in this spec, `bundle.py`, the test file, a comment in `sim/tools/upload_population.sh`, docs/50 (prose) and docs/60 (a test name), and no committed population manifest. Repeat the search (`grep -rn code_sha256 --exclude-dir=.git --exclude-dir=node_modules .`) before building; if a file now holds a value, stop and ask.
    - Record in docs/50 that design §9's change is built and that the value of `code_sha256` changed with it. Paste the verification's output into docs/60. CI fails a code change that does not carry both files.
  - Files: `sim/simkit/pop/bundle.py`, `sim/tests/unit/pop/test_pop_bundle_checks.py`, `docs/50-implementations/m5a-population.md`, `docs/60-evidence/m5a-population.md`
  - Depends on: 7, 8; the spec revision of 10 Dec 2026 merged by Ahmad (AGENTS §2: no build before its spec merges)
  - Verify: `bash sim/tools/host_checks.sh sim/tests/unit/pop/test_pop_bundle_checks.py sim/tests/unit/pop/test_pop_end_to_end.py`
  - Requirements: R4.4; D14; design §9

- [ ] 16. **The cross-check tool and its tests** (added by the revision of 31 Dec 2026, ticket #76; a build PR of its own; needs no file of the dataset and nothing of tasks 11 to 15)
  - Action:
    - `sim/tools/pop_crosscheck.py`, with its three steps `values`, `check-maps` and `compare`, as design §15 has them. It imports nothing from `simkit`, and no file under `sim/simkit/` changes.
    - `sim/tools/pop_crosscheck.yaml`: the dataset's name, version, holders, licence, URL and commit, and the three files with their sizes and SHA-256 values, each copied from requirements › R7. The four maps are empty; task 18 fills them.
    - The host tests of design §14, row "Cross-check". Every table is invented and labelled so. The tests need no file of the dataset and no network. Two of them are for R7.3: the spy on the reading calls, and the marker columns.
    - Record in docs/50 what was built and every deviation. Paste the verification's output into docs/60. CI fails a code change that does not carry both files.
  - Files: `sim/tools/pop_crosscheck.py`, `sim/tools/pop_crosscheck.yaml`, `sim/tests/unit/pop/test_pop_crosscheck.py`, `docs/50-implementations/m5a-population.md`, `docs/60-evidence/m5a-population.md`
  - Depends on: 7, 8; the spec revision of 31 Dec 2026 (ticket #76) merged by Ahmad (AGENTS §2: no build before its spec merges)
  - Verify: `bash sim/tools/host_checks.sh sim/tests/unit/pop/test_pop_crosscheck.py` (passes, with no test skipped: the module skips where `sim/tools/pop_crosscheck.py` is absent, and one test where `scenarios/` is absent; here both are present)
  - Flag: design §15 relies on two things about `pyarrow` that nobody has measured for this project: that a read with `columns=` decodes no other column, and what opening a file takes from its footer. The spy shows what the tool asks for, not what `pyarrow` then does. If a test can show more, add it and say so in docs/50; if a behaviour differs from design §15, stop and ask.
  - Requirements: R7.1–R7.10, all but the runs on the real files (tasks 17 and 19)

- [ ] 17. **Fetch the dataset and list its values** — *flagged: Kiro worker task; the download needs network access, the listing runs with none* (added by the revision of 31 Dec 2026, ticket #76; D23)
  - Action: after task 16 merges, Claude Code writes one Kiro worker task from the template, with exact commands and each file's address (D23). Kiro:
    - runs `docker info` first;
    - downloads the three files of requirements › R7 into `$HOME/nemotron-personas-malaysia/`, outside the repository, under the paths R7 gives, each from the address the issue names;
    - reports each file's size, its SHA-256 and the address used;
    - runs the `values` step with the command below, under `docker run --network none`;
    - reports the listing whole, and compares three things in it with ticket #76's words: the total row count, the smallest and the largest `age`, and the number of rows without an `age` (design §15, "What `values` lists");
    - commits the listing, and never a file of the dataset.

    Kiro decides nothing and fills no map. A size or a hash that differs, a missing column, a column of another type, or a listing that departs from ticket #76 in one of those three things is reported, and the task stops.
  - Files (Kiro's PR): `kiro-runs/<issue>/crosscheck-values.json`, `docs/60-evidence/kiro-<issue>.md`
  - Depends on: 16
  - Verify: `mkdir -p "$HOME/popcheck" && docker build -q -t simkit:dev sim && docker run --memory 8g --rm --network none --user "$(id -u):$(id -g)" -v "$PWD:/w:ro" -v "$HOME/nemotron-personas-malaysia:/d:ro" -v "$HOME/popcheck:/out" -w /w simkit:dev python sim/tools/pop_crosscheck.py values --config sim/tools/pop_crosscheck.yaml --dataset /d --out /out/values` (exits 0 and writes `$HOME/popcheck/values/crosscheck-values.json`; exits 3 or 2, and writes nothing, when a file is missing or is not the pinned one; `/out/values` must be absent or empty, so a second run needs another folder)
  - Requirements: R7.2, R7.3, R7.4, R7.9

- [ ] 18. **Fill the name maps from the listing** (added by the revision of 31 Dec 2026, ticket #76; a PR of its own; D20)
  - Action:
    - Fill the four maps of `sim/tools/pop_crosscheck.yaml` from task 17's `crosscheck-values.json`. Each entry's value is copied from the listing, never typed from memory or taken from the dataset's documentation. Every value that a map must cover gets an entry (design §15, "The name maps").
    - Stop before filling anything in the cases design §15 names: the rows read as employed do not show ten job groups, none of them reads as the armed forces, or a district of ours has no pair. The spec is then revised, or Ahmad answers, first.
    - A value whose place its own words do not settle goes to Ahmad, and the task waits (AGENTS §11 rule 6).
    - A reviewer who did not fill the maps checks each entry against the listing before the PR opens (AGENTS §6 item 6).
    - Record in docs/50 how the values were placed: every `labour_status` and `sex` entry, every `occupation` entry with the armed forces' and each `no_group` among them, and every pair that maps to one of our districts; all other pairs map to `outside`. Paste the verification's output into docs/60.
  - Files: `sim/tools/pop_crosscheck.yaml`, `docs/50-implementations/m5a-population.md`, `docs/60-evidence/m5a-population.md`
  - Depends on: 17
  - Verify: `docker build -q -t simkit:dev sim && docker run --memory 8g --rm --network none -v "$PWD:/w:ro" -w /w simkit:dev python sim/tools/pop_crosscheck.py check-maps --config sim/tools/pop_crosscheck.yaml --settings scenarios/population/klang-valley.yaml --values kiro-runs/<issue>/crosscheck-values.json` (the number of task 17's issue is written into the command when the task runs, as task 14 does with its hash; it exits 0 when every listed value that a map must cover has an entry and each of our districts has a pair, and exits 2, naming what is missing, on the maps as task 16 left them)
  - Requirements: R7.7

- [ ] 19. **Run the cross-check on the Klang Valley population** — *flagged: Kiro worker task, after task 13* (added by the revision of 31 Dec 2026, ticket #76; D23)
  - Action: after tasks 13 and 18 are merged, Claude Code writes one Kiro worker task from the template, with exact commands. Kiro:
    - runs `docker info` first;
    - uses the three files of task 17 if they are still in `$HOME/nemotron-personas-malaysia/`, or downloads them again as task 17 does. Every run checks their sizes and hashes before it reads a row;
    - uses task 13's store, `$HOME/popstore`, mounted read only, or, if it is gone, a rebuild by task 13's commands. Either way the SHA-256 of its `manifest.json` must equal the one in task 13's evidence, which task 14 records. If it differs, Kiro reports it and stops;
    - runs `compare` with the command below, with no network;
    - reports both report files whole;
    - commits the two report files, and never a file of the dataset.

    Kiro judges no difference, and changes no source, no setting and no map to change what the report shows. When the tool stops (exit 2, 3 or 6), or is killed at the memory limit, it reports and stops.
  - Files (Kiro's PR): `kiro-runs/<issue>/{crosscheck.json,crosscheck.md}`, `docs/60-evidence/kiro-<issue>.md`
  - Depends on: 13, and so what task 13 waits for (task 12, task 15 and M3's task 14); 17; 18
  - Verify: `mkdir -p "$HOME/popcheck" && docker build -q -t simkit:dev sim && docker run --memory 8g --rm --network none --user "$(id -u):$(id -g)" -v "$PWD:/w:ro" -v "$HOME/nemotron-personas-malaysia:/d:ro" -v "$HOME/popstore:/store:ro" -v "$HOME/popcheck:/out" -w /w simkit:dev python sim/tools/pop_crosscheck.py compare --config sim/tools/pop_crosscheck.yaml --dataset /d --bundle /store/inputs/population/klang-valley/klv-2024-v1 --out /out/compare && sha256sum "$HOME/popstore/inputs/population/klang-valley/klv-2024-v1/manifest.json"` (exits 0 whatever the two sides show, and writes `crosscheck.json` and `crosscheck.md` into `$HOME/popcheck/compare/`; the last line is the manifest's SHA-256, to compare with the one task 14 records; `/out/compare` must be absent or empty)
  - Flag: memory for about 9 million persons rows is unmeasured. A kill at the limit (exit 137) is a finding, reported with the limit, not worked around.
  - After the review of Kiro's PR the report goes to Ahmad with it. It decides nothing: OQ-20 stays his.
  - Requirements: R7.1–R7.10
