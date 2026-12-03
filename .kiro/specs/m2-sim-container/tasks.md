# M2 Simulation container: tasks

Stage 40 (plan, part 2). Execute in order, and run each task's verification before starting the next (AGENTS §6). Paste every verification's real output into `docs/60-evidence/m2-sim-container.md`. Record every deviation, with its reason, in `docs/50-implementations/m2-sim-container.md`.

Conventions:
- Commands run from the repository root in a POSIX shell (the CI runner is Ubuntu).
- A verification is one command line. It may chain steps with `&&`, and it passes only if the whole line exits 0.
- Verifications that use the image rebuild it first (`docker build -q -t simkit:dev sim`), so they never test a stale image. CI builds `simkit:ci`.
- Bind-mounted runs pass `--user "$(id -u):$(id -g)"`, because the image's user is not root.
- No task calls AWS.

Rules:
- **Stop and ask (Needs attention)** wherever a task says so, and whenever reality departs from `design.md`.
- Never change an expected golden value to match an observed one without a written derivation.
- **Flagged** tasks are the ones this plan is least sure of. Question them in review.
- Before task 1, read the merged spec PR's review comments. Answers to open questions change the run config or contracts in the tasks they touch.

**CI note:** once `sim/Dockerfile` exists, CI runs `pytest -m golden` in the image, and pytest exits 5 when it collects no golden test. CI therefore stays red from task 3 until task 17 lands. Open the build PR only after task 20.

---

- [ ] 1. **Probe both base candidates and choose one** (irreversible) — *flagged*
  - Action:
    - Write `sim/tools/candidates/a/Dockerfile` (`FROM ghcr.io/eclipse-sumo/sumo:1.28.0@sha256:b1298d1fd18244022db4da6498a2e842295c8014147ec78102270eaeb24449cb`).
    - Write `sim/tools/candidates/b/Dockerfile`: `python:3.12-slim` pinned by digest, plus the `manylinux_2_28` `eclipse-sumo==1.28.0` wheel and `sumo-data==1.28.0`, both pinned by hash, with `SUMO_HOME` set.
    - Write `sim/tools/probe_image.sh a|b`. It does the following:
      - Builds the candidate and prints the first line of `sumo --version` and `python3 --version`.
      - Inside `docker run --network none`, builds a 3×3 grid with `netgenerate` and a few dozen trips (with `randomTrips.py` if the build ships it, otherwise a hand-written route file).
      - Runs SUMO for 600 s three times: microscopic with XML outputs; microscopic with `.parquet` outputs for tripinfo, edgeData and an E2 detector; and `--mesosim true --meso-junction-control true` with `--vehroute-output` and `--vehroute-output.exit-times true`.
      - Compares row counts per output on the host with `pyarrow`.
      - Prints the compressed size (`docker save … | gzip -c | wc -c`).
    - Apply the decision rule in design §2. Record the decision, the reasons and both probe outputs.
  - Files: `sim/tools/candidates/a/Dockerfile`, `sim/tools/candidates/b/Dockerfile`, `sim/tools/probe_image.sh`, `docs/50-implementations/m2-sim-container.md`, `docs/60-evidence/m2-sim-container.md`
  - Depends on: none
  - Verify: `bash sim/tools/probe_image.sh a && bash sim/tools/probe_image.sh b`
  - Stop and ask: if only A qualifies, or neither does (design §2, rules 3 and 4).
  - Flag: SUMO's Downloads page says the wheel supports Parquet, but nobody here has tested it. A runs Python 3.10.
  - Requirements: 1.1, 1.2, 1.3, 1.4, 1.8

- [ ] 2. **Package skeleton**
  - Action: Create the `simkit` package with:
    - `requires-python = "==3.12.*"`;
    - runtime dependencies `pydantic` v2, `pyarrow`, `pyyaml` and `sumolib==1.28.0`, each pinned exactly, and a `dev` extra with `pytest` and `ruff`;
    - the console script `simkit = "simkit.cli:main"`, with a stub `main`;
    - `run-config.yaml` declared as package data;
    - pytest config: `testpaths = ["tests"]`, the `golden` marker registered, and `--strict-markers`. Ruff config goes in the same file;
    - `__version__ = "0.1.0"` and one smoke test.
  - Files: `sim/pyproject.toml`, `sim/simkit/__init__.py`, `sim/simkit/cli.py`, `sim/simkit/run-config.yaml`, `sim/tests/conftest.py`, `sim/tests/unit/test_version.py`
  - Depends on: 1
  - Verify: `pip install -e "sim[dev]" && ruff check sim && pytest sim/tests -m "not golden" -q`
  - Requirements: 1.2, 12.1

- [ ] 3. **Dockerfile on the chosen base**
  - Action: Write `sim/Dockerfile` per design §2, §3, §4.1 and §9. It has:
    - a `--platform=linux/amd64` base pinned by digest;
    - `ENV TZ=UTC LC_ALL=C.UTF-8 PYTHONHASHSEED=0 PYTHONDONTWRITEBYTECODE=1` and `SUMO_HOME`;
    - `pip install --require-hashes -r requirements.lock`, where the lock holds the SUMO wheel, `sumo-data==1.28.0`, simkit's dependencies and `pytest`;
    - a copy of `pyproject.toml`, `simkit/` and `tests/` into `/opt/simkit`, then `pip install --no-deps .`;
    - a non-root user, `WORKDIR /opt/simkit` and `CMD ["simkit", "--help"]`, with **no ENTRYPOINT**.

    Generate the lock with a hash-pinning tool, and record the tool and its version in docs/50. Add a `.dockerignore`. Record the compressed size of `simkit:dev` (R11.4).
  - Files: `sim/Dockerfile`, `sim/.dockerignore`, `sim/requirements.lock`
  - Depends on: 1, 2
  - Verify: `docker build -q -t simkit:dev sim && docker run --rm --network none simkit:dev sh -c 'sumo --version | head -1 && test -n "$SUMO_HOME" && python -c "import simkit, sumolib, pyarrow, pydantic, yaml, pytest; print(simkit.__version__)" && simkit --help' && docker save simkit:dev | gzip -c | wc -c`
  - Requirements: 1.1, 1.2, 1.4, 1.5, 1.6, 1.7, 11.4

- [ ] 4. **Contracts: models, variant id, table schemas, schema export** (hard to reverse: M1, M4, M4b, M5b and M6 build on them)
  - Action:
    - Implement `RunInput`, `NetworkManifest`, `WorldManifest`, `RunConfig` and `RunRecord` (design §4.3, §4.4, §4.6, §8), and `variant_id()` (design §4.4, D5).
    - Implement the five table schemas in M1's contract, with sentinel markers (design §7), and the commands `simkit schema` and `simkit variant-id`.
    - Write `scenarios/schema/`, including `variant-id-vectors.json` with the cases listed in design §4.4.
    - Tests:
      - committed schemas equal freshly generated ones (files read inside the test);
      - the vectors recompute;
      - `extra="forbid"` rejects unknown fields;
      - every column type is one of M1's six;
      - no column name is an Athena reserved word (keep the word list in the test, with its source URL).
  - Files: `sim/simkit/models.py`, `sim/simkit/ids.py`, `sim/simkit/outputs/schemas.py`, `sim/simkit/schema_export.py`, `sim/simkit/cli.py`, `scenarios/schema/*`, `sim/tests/unit/test_models.py`, `sim/tests/unit/test_ids.py`, `sim/tests/unit/test_schema_export.py`
  - Depends on: 2
  - Verify: `pytest sim/tests/unit/test_models.py sim/tests/unit/test_ids.py sim/tests/unit/test_schema_export.py -q`
  - Flag: the column lists come from the SUMO docs. Task 6 may change them before anything else depends on them.
  - Requirements: 2.2, 2.5, 5.2, 5.3, 8.1, 12.2

- [ ] 5. **Golden network bundle and world bundles**
  - Action:
    - Write the plain XML for the golden network (design §13.1), build it with `netconvert` inside `simkit:dev`, and commit both the sources and the gzipped network.
    - Write `sites/golden/gates.json` and the two world bundles, `w1` (background vehicles, lorries, both probes) and `w1-overload`. Use the time base in design §5 and a 15-minute window, and set `depart_range_s` to cover it.
    - Write every `manifest.json` with its SHA-256s (design §4.3).
    - In `README.md`, record the `netconvert` command and version, the window, and that everything is synthetic test data.
    - Write `sim/tools/check_bundles.py`. For each world it verifies the manifest hashes, runs SUMO over the world's window on the golden network, and prints the statistic output. It exits non-zero if a hash differs or SUMO fails.
  - Files: `sim/tests/golden/net/**`, `sim/tests/golden/worlds/w1/*`, `sim/tests/golden/worlds/w1-overload/*`, `sim/tests/golden/README.md`, `sim/tools/check_bundles.py`
  - Depends on: 3
  - Verify: `docker build -q -t simkit:dev sim && docker run --rm --network none -v "$PWD/sim/tools:/t:ro" -v "$PWD/sim/tests/golden:/g:ro" simkit:dev python /t/check_bundles.py /g`
  - Requirements: 10.3, 10.5

- [ ] 6. **Confirm SUMO options and output semantics in the image** — *flagged*
  - Action:
    - Write `sim/tools/check_options.sh`. It checks each option in design §6.1 and §6.3 against `sumo --help`, and exits non-zero if any is missing.
    - Write `sim/tools/confirm_semantics.py`. It runs the golden bundles with hand-built configs and prints PASS or FAIL, with the observed values, for each of these:
      - (a) which statistic-output figure equals the tripinfo row count, with and without `write-unfinished`, and whether never-inserted vehicles appear;
      - (b) how `loaded`, `inserted` and `waiting` relate, including vehicles read ahead of the end;
      - (c) every interval of edgeData holds the same edge set, and the rule for a partial last interval;
      - (d) how tripinfo marks an unfinished trip;
      - (e) which tripinfo, edgeData and E2 columns carry -1 for "no value", especially in empty detector intervals;
      - (f) the real attribute names (including `vType` versus `vtype`), and the first line of `sumo --version`;
      - (g) a deliberately misspelled attribute in an additional file fails the run under `--network none`, which shows validation is on;
      - (h) the width of SUMO's default motorcycle vType (used by task 19);
      - (i) the SSM output's element and attribute names for TTC, DRAC and PET, and how a measure that was not computed is written;
      - (j) under `--mesosim`, `--vehroute-output.exit-times` writes one exit time per route edge for each arrived vehicle, and the output header carries a generation timestamp (why design §6.3 hashes rows, not files).
    - Update `outputs/schemas.py` and `scenarios/schema/tables/` to the real output, and list every difference from the docs in docs/50.
  - Files: `sim/tools/check_options.sh`, `sim/tools/confirm_semantics.py`, `sim/simkit/outputs/schemas.py`, `scenarios/schema/tables/*`, `docs/50-implementations/m2-sim-container.md`
  - Depends on: 4, 5
  - Verify: `docker build -q -t simkit:dev sim && docker run --rm --network none -v "$PWD/sim/tools:/t:ro" -v "$PWD/sim/tests/golden:/g:ro" simkit:dev sh -c 'sh /t/check_options.sh && python /t/confirm_semantics.py /g'`
  - Stop and ask: if an option is missing or renamed; if (a), (b), (c) or (j) contradicts the design; or if (g) shows validation is off.
  - Flag: the docs, not the binary, were the source for design §6, §7 and §10.
  - Requirements: 1.7, 1.8, 3.6, 3.7, 3.10, 4.1, 5.2, 5.3, 5.6, 7.2

- [ ] 7. **Time convention**
  - Action: Implement `timewin.py` per design §5:
    - window to begin and end, including windows that cross midnight;
    - SUMO seconds to Malaysia local time and to UTC;
    - equal start and end is invalid.

    Tests repeat every case under `TZ=Asia/Tokyo` and `TZ=America/New_York` (with `time.tzset`) and expect identical results.
  - Files: `sim/simkit/timewin.py`, `sim/tests/unit/test_timewin.py`
  - Depends on: 2
  - Verify: `pytest sim/tests/unit/test_timewin.py -q`
  - Requirements: 1.6, 3.3

- [ ] 8. **Seeded RNG helper**
  - Action: Implement `rng.for_purpose(seed, purpose)` (design §9). Tests:
    - the same inputs give the same sequence in two subprocesses with different `PYTHONHASHSEED` values;
    - different purposes give different sequences;
    - no module under `sim/simkit/` calls a module-level `random.*` function (the test scans the source).
  - Files: `sim/simkit/rng.py`, `sim/tests/unit/test_rng.py`
  - Depends on: 2
  - Verify: `pytest sim/tests/unit/test_rng.py -q`
  - Requirements: 3.2

- [ ] 9. **Run config, store and bundles**
  - Action:
    - `config.py` loads and validates the packaged run config, or an override, and hashes its canonical JSON (D4).
    - `store.py` implements the `Store` protocol and `LocalStore`, with atomic writes and the `results/` and `runs/` key allow-list (design §4.2). A non-`file` scheme is exit 2.
    - `bundles.py` fetches the network and world bundles into the run directory, then checks:
      - the SHA-256s;
      - the site is listed in the network manifest;
      - the world's `network_version` and `population_version` against the variant's;
      - `time_base`;
      - actual departures, and the run interval, against `depart_range_s`;
      - `geo_referenced` against the network (design §4.3).
    - Tests cover each refusal, including post-midnight departures written as 0 to 14,400 s.
  - Files: `sim/simkit/config.py`, `sim/simkit/run-config.yaml`, `sim/simkit/store.py`, `sim/simkit/bundles.py`, `sim/tests/unit/test_config.py`, `sim/tests/unit/test_store.py`, `sim/tests/unit/test_bundles.py`
  - Depends on: 4, 5, 7
  - Verify: `pytest sim/tests/unit/test_config.py sim/tests/unit/test_store.py sim/tests/unit/test_bundles.py -q`
  - Requirements: 2.1, 2.3, 2.4, 2.6, 2.7, 2.8, 2.9, 5.7, 7.6, 8.6

- [ ] 10. **Hooks, configuration assembly and `simkit assemble`**
  - Action:
    - `hooks.py` per design §4.5: identity `session_network` and `cut` (D11); `cut_boundary` returns `None`; `condition` returns nothing for `dry` and raises `Unsupported` otherwise (D10); the other hooks raise `Unsupported` when asked for.
    - `assemble.py` writes the session files (`edgedata.add.xml`, `gates.add.xml` for the variant's site, SSM options when on, `run.sumocfg`) per design §6.1–§6.2. It also writes the world configuration per design §6.3. Both use relative paths, a fixed attribute order and fixed float formatting.
    - Add `simkit assemble`, including `--model meso`.
    - Tests:
      - generated files equal expected files byte for byte;
      - assembling in two different directories gives identical bytes;
      - exit 2 for personas, deliveries, enabled closures, a non-`dry` condition and render;
      - the world config has no `laneAreaDetector`, `lateral-resolution` or `device.ssm` entry;
      - `simkit run` refuses `model: meso` with exit 2.
  - Files: `sim/simkit/hooks.py`, `sim/simkit/assemble.py`, `sim/simkit/cli.py`, `sim/tests/unit/test_assemble.py`, `sim/tests/unit/test_hooks.py`, `sim/tests/unit/expected/*`
  - Depends on: 6, 9
  - Verify: `pytest sim/tests/unit/test_assemble.py sim/tests/unit/test_hooks.py -q`
  - Requirements: 3.1, 3.2, 3.4, 3.5, 3.6, 3.7, 3.8, 3.9, 4.1, 4.2, 4.4

- [ ] 11. **Record fixtures from simkit-assembled configs**
  - Action:
    - Write `sim/tools/golden_store.sh`, which lays out the golden bundles as a store.
    - Run `simkit assemble` for `w1`, `w1-overload` and an SSM-on variant of `w1`. Then run SUMO in the image on each `run.sumocfg`: once on the XML path and, if task 1 showed Parquet works, once on the Parquet path. Also record one MESO run's `vehroutes.xml`.
    - Commit the outputs as fixtures, with the exact commands and each config's SHA-256 in the fixtures README.
    - Write `sim/tools/check_fixtures.py`, which re-assembles each config and confirms the committed fixtures came from a config with that exact hash.
  - Files: `sim/tools/golden_store.sh`, `sim/tools/check_fixtures.py`, `sim/tests/fixtures/sumo-1.28.0/**`, `sim/tests/fixtures/sumo-1.28.0/README.md`
  - Depends on: 10
  - Verify: `docker build -q -t simkit:dev sim && bash sim/tools/golden_store.sh /tmp/simstore && docker run --rm --network none --user "$(id -u):$(id -g)" -v /tmp/simstore:/data -v "$PWD/sim/tools:/t:ro" -v "$PWD/sim/tests/fixtures/sumo-1.28.0:/f:ro" simkit:dev python /t/check_fixtures.py /data /f`
  - Requirements: 12.2

- [ ] 12. **Runner and provenance**
  - Action:
    - `runner.py` starts `sumo -c run.sumocfg` with console output to `sumo.log`. It maps a non-zero SUMO exit to code 4 with a bounded log tail. On SIGTERM it stops SUMO and exits 143.
    - `provenance.py` reads the SUMO version and resolves the image digest per design §8 (D8): from ECS metadata `ImageID` on ECS, ignoring the environment there; from `SIMKIT_IMAGE_DIGEST`, or `unknown`, elsewhere.
    - Add the `fake_sumo` fixture to `conftest.py` (design §13).
    - Test digest resolution against a task-metadata v4 document shaped as in the AWS documentation, saved as a fixture together with the documentation URL.
  - Files: `sim/simkit/runner.py`, `sim/simkit/provenance.py`, `sim/tests/conftest.py`, `sim/tests/unit/test_runner.py`, `sim/tests/unit/test_provenance.py`, `sim/tests/fixtures/ecs-task-metadata-v4.json`
  - Depends on: 10, 11
  - Verify: `pytest sim/tests/unit/test_runner.py sim/tests/unit/test_provenance.py -q`
  - Requirements: 1.4, 8.2, 8.3, 8.5, 9.1

- [ ] 13. **Output readers, normalisation, writer and row hash**
  - Action:
    - XML readers, including the SSM reader, stream the files with `xml.etree.ElementTree.iterparse`. Nothing loads a whole file.
    - `vehroute.py` parses vehroute output into rows for the MESO proof.
    - The Parquet readers map `full` column headers through `outputs/schemas.py`.
    - `normalize.py` applies the fixed schema, types, fills, sentinels, rounding, the `finished` flag and sort keys (design §7).
    - `writer.py` and `rowhash.py` follow design §9.
    - Tests:
      - each recorded fixture normalises without losing rows;
      - where Parquet fixtures exist, both paths give equal row hashes, and if they don't, the difference is reported in docs/50 rather than hidden;
      - writing the same table twice gives identical bytes;
      - missing attributes and -1 sentinels are handled per design §7;
      - the MESO fixture parses into rows with exit times.
  - Files: `sim/simkit/outputs/xml_readers.py`, `sim/simkit/outputs/parquet_readers.py`, `sim/simkit/outputs/vehroute.py`, `sim/simkit/outputs/normalize.py`, `sim/simkit/outputs/writer.py`, `sim/simkit/outputs/rowhash.py`, `sim/tests/unit/test_outputs.py`
  - Depends on: 4, 11
  - Verify: `pytest sim/tests/unit/test_outputs.py -q`
  - Requirements: 4.3, 5.1, 5.2, 5.3, 5.4, 6.1, 6.2, 6.3

- [ ] 14. **Integrity checks and quality gate**
  - Action:
    - `integrity.py` implements design §10.1 (exit 5), including the `conflicts` row count.
    - `gate.py` implements design §10.2: report-only, D1, D2, and `cut_boundary` recorded as `not_evaluated` while no hook is installed.
    - Test inputs are copies of the recorded fixtures with values edited to cross each threshold or break each shape rule. Each copy is named for its edit and listed in the fixtures README as edited.
  - Files: `sim/simkit/integrity.py`, `sim/simkit/gate.py`, `sim/tests/unit/test_integrity.py`, `sim/tests/unit/test_gate.py`, `sim/tests/fixtures/sumo-1.28.0/edited/*`
  - Depends on: 13
  - Verify: `pytest sim/tests/unit/test_integrity.py sim/tests/unit/test_gate.py -q`
  - Requirements: 5.5, 5.6, 5.8, 7.1, 7.2, 7.3, 7.4, 7.5, 7.6, 7.7

- [ ] 15. **Run record and logs**
  - Action: `record.py` builds the record per design §8 and validates it with the pydantic `RunRecord` model. `logs.py` writes JSON lines per design §11. Tests:
    - two records of the same run differ only inside `timing`;
    - an override config sets `run_config_source: "override"`;
    - every log line carries `study_id`, `variant_id` and `image_digest`;
    - there is exactly one `run_completed` line per run;
    - no log line contains `<` followed by a letter (no XML).
  - Files: `sim/simkit/record.py`, `sim/simkit/logs.py`, `sim/tests/unit/test_record.py`, `sim/tests/unit/test_logs.py`
  - Depends on: 12, 14
  - Verify: `pytest sim/tests/unit/test_record.py sim/tests/unit/test_logs.py -q`
  - Requirements: 6.3, 8.1, 8.4, 8.6

- [ ] 16. **`simkit run` end to end on the host**
  - Action: Wire `simkit run` through design §1, steps 1–9. Using `fake_sumo` and a temporary store, test:
    - a valid run, and an invalid run (exit 0, `valid: false`);
    - missing variant (3); id mismatch (2); bundle hash mismatch (2); world network or population mismatch (2); world not covering the window (2); unknown site (2);
    - SUMO error (4), with a tail no longer than `log_tail_lines`;
    - missing output (5); row-count mismatch (5); a Parquet-path format warning (5);
    - SIGTERM (143);
    - the run record is the last key written (a store spy records the order).
  - Files: `sim/simkit/cli.py`, `sim/tests/unit/test_cli_run.py`
  - Depends on: 15
  - Verify: `pytest sim/tests/unit/test_cli_run.py -q`
  - Requirements: 2.1, 2.3, 2.4, 2.7, 2.9, 5.5, 5.6, 5.7, 5.8, 7.7, 9.1, 12.2, 13.1

- [ ] 17. **Golden tests in the image** — *flagged*
  - Action:
    - Write `expected.yaml`, with a value, tolerance and derivation for each probe KPI, and an empty `checked_by` (design §13.1).
    - Write `test_golden.py` with the seven tests in design §13.1. Tests 1–5 and 7 build a temporary store from the golden bundles and call `simkit run`, the same path a study takes. The Parquet and SSM tests use `--run-config`. Test 6 calls `simkit assemble --model meso` and runs SUMO directly.
    - Set `sumo_output_format` from test 3's result (D9). The module must import cleanly on the host without SUMO.
  - Files: `sim/tests/golden/expected.yaml`, `sim/tests/golden/test_golden.py`, `sim/simkit/run-config.yaml`
  - Depends on: 16
  - Verify: `docker build -t simkit:ci sim && docker run --rm simkit:ci pytest -m golden`
  - Stop and ask: if a probe's observed value falls outside its tolerance. Report the derivation and the observation; do not edit the expected value to fit.
  - Flag:
    - Ahmad must hand-check every expected value in the build PR.
    - The overload world may need tuning before it teleports reliably within 15 minutes. Tune the routes, never the gate thresholds.
    - The SSM test may find no conflicts on the golden network. The row-count equality still holds at zero, and docs/50 says so.
  - Requirements: 4.3, 6.1, 6.2, 6.4, 10.1, 10.2, 10.3, 10.4, 10.5, 10.6, 10.7, 10.8

- [ ] 18. **Local run with no network**
  - Action: Run one golden variant with `docker run --network none` against a store laid out by `golden_store.sh`, as in design §4.1.
  - Files: none beyond evidence
  - Depends on: 17
  - Verify: `docker build -q -t simkit:dev sim && bash sim/tools/golden_store.sh /tmp/simstore && docker run --rm --network none --user "$(id -u):$(id -g)" -v /tmp/simstore:/data -e SIMKIT_IMAGE_DIGEST=local simkit:dev simkit run --store file:///data --study-id golden --variant-id "$(cat /tmp/simstore/golden-variant-id)"`
  - Requirements: 1.4, 13.1

- [ ] 19. **Measurements: run time, memory, sublane and SSM overhead, conversion time** — *flagged*
  - Action:
    - Write `sim/bench/build_bench.sh` and `sim/bench/run_bench.py` per design §14.
    - Tune the trip period until the peak running vehicle count is between 1,000 and 5,000, and record both the period and the peak.
    - Report medians of three runs, each from a fresh process, for: sublane off; the two sublane measurement points from task 6 (h); and SSM on with probability 1.
    - Also report XML-to-Parquet time and the image size from task 3, and state the hardware.
  - Files: `sim/bench/build_bench.sh`, `sim/bench/run_bench.py`
  - Depends on: 16
  - Verify: `docker build -q -t simkit:dev sim && docker run --rm --network none -v "$PWD/sim/bench:/bench:ro" simkit:dev sh -c 'sh /bench/build_bench.sh /tmp/bench && python /bench/run_bench.py /tmp/bench'`
  - Flag: the network and demand are synthetic, and the sublane values are measurement points, not a choice (OQ-6). Laptop timings do not equal a 1-vCPU Fargate task.
  - Requirements: 11.1, 11.2, 11.3

- [ ] 20. **Full CI-equivalent run, completion report and evidence; open the build PR**
  - Action:
    - Run the CI commands locally.
    - Finish docs/50: per task, what was built and each deviation with its reason; the base decision; the doc-versus-binary differences from task 6; the D9 outcome.
    - Finish docs/60 with every verification's real output.
    - Open one PR titled `build(M2): Simulation container`, following the PR template:
      - list every SUMO option from design §6.1 and §6.3 under "SUMO options added, removed or changed";
      - list proposed changes P1–P5 from `requirements.md`.

      Then stop.
  - Files: `docs/50-implementations/m2-sim-container.md`, `docs/60-evidence/m2-sim-container.md`
  - Depends on: 1–19
  - Verify: `ruff check sim && pytest sim/tests -m "not golden" && docker build -t simkit:ci sim && docker run --rm simkit:ci pytest -m golden`
  - Requirements: all; AGENTS §12
