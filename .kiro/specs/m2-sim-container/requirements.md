# M2 Simulation container: requirements

Stage 30 (scoped spec). Written from the approved full spec (doc rev 113, 3 Dec 2026), `AGENTS.md` and `.kiro/steering/sumo.md`.

**Delivers** (FS › Building it with Kiro agents, M2 row): the image on a pinned SUMO 1.28 build; `simkit` (assemble, run, gate, outputs); the golden tiny-network test.

**Done when** (same row): two golden runs are hash-identical, and runtime and sublane overhead are recorded in the evidence. FS › Scale › Sizing a world task adds one more item: M2 proves the image runs MESO (`--mesosim`) on the golden tiny network. Measuring a Klang Valley world belongs to M4b.

Notation:
- "FS › X" names a full-spec section. "FS silent" means the full spec does not cover the point, so the rule file named after it is the only source.
- D1–D12 are decisions this spec makes for you to confirm. OQ-1–OQ-17 are open questions. Both lists are at the end.
- "A run" is one execution of `simkit run` for one variant: one session run, in the spec's terms.
- EARS forms: ubiquitous ("simkit shall…"), event ("When…"), unwanted behaviour ("If…, then…"), optional feature ("Where…").

## Depends on

- **M0.** CI already builds `sim/` and runs the golden step once `sim/Dockerfile` exists.
- Nothing else. M2 runs locally with no AWS.

## Used by

| Module | Uses from M2 |
| --- | --- |
| M1 Infra baseline | `sim/Dockerfile` as the CDK image asset; the command form (no entrypoint); table schema files under `scenarios/schema/tables/` in M1's contract; measured memory for task sizes |
| M3 Network build | The network bundle contract (design §4.3): manifest, network, per-site gates |
| M4 Study runner | The `simkit run` invocation, exit codes, store layout, run record, and `variant_id` with its test vectors |
| M4b World layer | The world bundle contract (design §4.3); the session-network, cut and cut-boundary hooks (design §4.5); the MESO configuration and its golden proof (design §6.3) |
| M5a, M5b | The time convention; the RNG helper; the persona, delivery, closure and condition hooks |
| M6 Viewer | Table schemas, sentinel handling and the time convention |
| M7 Render pipeline | The render hook and the `geo_referenced` check |

## Not in this module

- **S3 access from the container** (an `s3://` store). M2 ships the store interface and a local-folder store (OQ-3).
- **The sweep.** The study spec in sweep form, its expansion into variants, baselines, the 5,000-run cap and the lorry-ban warning are M4's and M5b's work (OQ-12).
- **Running a world, the real cut, the session sub-network and the cut-boundary check.** These are M4b's: its row lists "the cut step; the spillback gate". M2 provides the hooks and an identity cut (D11), and proves MESO runs (D12).
- **Personas, delivery routes, closures and non-default conditions** (M5b; a closure's network side is M3). M2 refuses a variant that asks for one with no implementation installed (R3.8).
- **Population tables** (M5a), and **networks** (M3).
- **KPI queries across runs**, seed spread, the "cannot tell apart" flag and `summary.json` (M4).
- **Trajectory output and clips** (M7).
- **Task definitions, IAM and the Glue tables** (M1; OQ-10). **Calibration** (M8).

## Requirements

### R1 Pinned SUMO image

- **1.1** The image shall contain Eclipse SUMO 1.28.0, installed from a source pinned by content digest or hash. *FS › Building it with Kiro agents (M2 row); AGENTS §3*
- **1.2** The image shall run `simkit` on Python 3.12. *FS silent; AGENTS §3*
- **1.3** The completion report shall state which base was chosen (the official image or the `eclipse-sumo` wheel), why, and whether SUMO's direct Parquet output works in that build. *FS › How a study runs (SUMO outputs used); AGENTS §3*
- **1.4** The image shall complete a run with no network access. *FS › Architecture (simulation tasks have no route to the internet)*
- **1.5** The image shall include the golden test, its fixtures and pytest, so that the container command `pytest -m golden` runs them. *FS › Pre-mortem (golden scenario in CI); `.github/workflows/ci.yml`*
- **1.6** No output of the image shall depend on the container's time zone, locale or Python hash seed. *FS › How a study runs › Re-run rules; AGENTS §4, §8*
- **1.7** The image shall set `SUMO_HOME`, so that SUMO validates its XML inputs against the schemas shipped with the build. *FS › Pre-mortem (agent code gets SUMO semantics wrong); AGENTS §9*
- **1.8** The image shall run SUMO's mesoscopic model (`--mesosim`) as well as the microscopic one. *FS › Scale › Sizing a world task ("M2 only proves the image runs MESO on the golden tiny network"); AGENTS §3*

### R2 Run input

- **2.1** When started, simkit shall take a store location, a study id and a variant id, and shall read the run's parameters from `studies/<study_id>/variants.jsonl` in that store. *FS › How a study runs, step 3 (the task receives S3 pointers); AGENTS §4*
- **2.2** simkit shall compute `variant_id` as the first 12 hex characters of SHA-1 over the canonical JSON of the variant's parameters plus seed (D5). *FS › How a study runs, step 1; sumo.md › Study spec*
- **2.3** If the variant line is missing, fails its schema, appears more than once, or carries a `variant_id` that differs from the recomputed one, then simkit shall exit non-zero without running SUMO. *FS › How a study runs, step 1; AGENTS §9*
- **2.4** If the network bundle or the world bundle named by the variant is missing or incomplete, or does not match the hashes in its manifest, then simkit shall exit non-zero without running SUMO. *FS › Architecture › Storage layout (versioned inputs; cached worlds); AGENTS §8, §9*
- **2.5** simkit shall generate, from its pydantic models, the JSON Schemas for the run input, run record, run config and both bundle manifests, into `scenarios/schema/`. *FS › How a study runs, step 1 ("its JSON Schema"); sumo.md › Study spec*
- **2.6** simkit shall never write under `inputs/`, `studies/` or `worlds/`. *FS › Security and guardrails (simulation task role); AGENTS §8. M4b writes `worlds/`.*
- **2.7** If the world bundle's departures do not cover the run's simulated interval, or fall outside the time range its manifest declares, then simkit shall exit non-zero without running SUMO. *FS › Scale › The cut step (departure times from exit times); AGENTS §8 (convert time explicitly)*
- **2.8** If the network manifest's `geo_referenced` flag disagrees with the network file, then simkit shall exit non-zero without running SUMO. *FS › Scale › Networks for any location; AGENTS §9*
- **2.9** If the world bundle names a network version other than the variant's, then simkit shall exit non-zero without running SUMO. *FS › Scale (world_id hashes the network); AGENTS §9*

### R3 SUMO configuration (sessions)

- **3.1** simkit shall generate one `.sumocfg` per run from the variant, the input bundles and the run config. No configuration is edited by hand. *FS › How a study runs, step 3 ("write the SUMO config"); sumo.md › Runs*
- **3.2** simkit shall pass the variant's seed to SUMO `--seed`, and shall derive every Python random generator it uses from that seed. *FS › How a study runs › Re-run rules; AGENTS §4*
- **3.3** simkit shall convert the study window from Malaysia local time (UTC+8) to SUMO begin and end times explicitly, including windows that cross midnight. *FS › How a study runs (study spec `window`); AGENTS §8*
- **3.4** simkit shall leave `--time-to-teleport`, `--step-length`, `--precision` and SUMO's threading at their defaults. *FS › Pre-mortem (you review every change to SUMO options); sumo.md › Runs*
- **3.5** Where the run config sets a lateral resolution, simkit shall pass it as `--lateral-resolution`; otherwise SUMO's default applies. The run record shall carry the value either way. *FS › Scale (session: "sublane model on"); sumo.md › Runs; OQ-6*
- **3.6** simkit shall configure these outputs for every session run:
  - trip records (tripinfo);
  - per-edge statistics (an edgeData definition, with the interval from the run config);
  - one lane-area detector per gate approach;
  - the statistic output.

  *FS › How a study runs (SUMO outputs used); sumo.md › Outputs*
- **3.7** Where the run config equips vehicles with the SSM device, simkit shall configure it to log TTC, DRAC and PET, and write the `conflicts` table. *FS › How a study runs (SUMO outputs used: near-miss conflicts from the SSM device); FS › Driver personas › What is recorded per vehicle; sumo.md › Outputs; OQ-16*
- **3.8** If a variant asks for personas, deliveries, enabled closures, a condition other than `dry`, or render mode, and no implementation for it is installed, then simkit shall exit non-zero instead of ignoring the request. *FS › How a study runs, step 3; AGENTS §9, §11 rule 6; D10*
- **3.9** simkit shall not enable trajectory (FCD) output. *FS › How a study runs, step 5 (render only); sumo.md › Outputs*
- **3.10** The SUMO option tables in `design.md` shall list every option simkit sets, and the build PR shall list each one as an option change. *FS › Building it with Kiro agents (SUMO option changes are one of your four gates); AGENTS §11 rule 2*

### R4 MESO proof (worlds)

- **4.1** When asked for a world configuration (`simkit assemble --model meso`), simkit shall write a `.sumocfg` with these options:
  - `--mesosim true` and `--meso-junction-control true`;
  - `--vehroute-output` with `--vehroute-output.exit-times true`;
  - tripinfo, edgeData and the statistic output.

  *FS › Scale (world: mesoscopic; MESO settings and limits; The cut step, step 1); sumo.md › Worlds (MESO)*
- **4.2** A world configuration shall contain no lane-area detector, no `--lateral-resolution` and no SSM device. *FS › Scale › MESO settings and limits; sumo.md › Worlds (MESO)*
- **4.3** When the golden MESO configuration runs twice in the image with the same seed, the parsed vehroute rows shall hash identically. Every vehicle that left the network shall carry exit times. *FS › Scale › Sizing a world task; FS › How a study runs › Re-run rules*
- **4.4** `simkit run` shall refuse `model: meso` with a non-zero exit until M4b supplies the world runner (D12). *FS › Building it with Kiro agents (M4b row)*

### R5 Outputs and tables

- **5.1** When SUMO exits 0, simkit shall write one Parquet file per table (`tripinfo`, `edgedata`, `gate_queue`, `stats`, and `conflicts` where SSM is on) to `results/<table>/study_id=<study_id>/<variant_id>.parquet`. *FS › Architecture › Storage layout; aws.md › Data; P5*
- **5.2** Each table shall have one fixed schema, published in `scenarios/schema/tables/` in the contract M1 reads, whatever subset of attributes SUMO wrote for that run. *FS › Decisions (Catalog: tables defined in IaC; crawlers rewrite schemas); M1 design §6*
- **5.3** Raw table columns shall keep SUMO's units (seconds, metres, metres per second), and the schema shall state each column's unit. SUMO's "no value" sentinels shall become null (D7). Any derived column shall carry its unit or meaning in its name. *FS › Pre-mortem (seconds as minutes); AGENTS §8*
- **5.4** simkit shall read SUMO's direct Parquet output only where the golden test proves that path gives the same normalised tables as the XML path (D9), and shall keep the XML path working either way. *FS › How a study runs (SUMO outputs used: experimental, XML fallback kept); sumo.md › Outputs*
- **5.5** If an expected SUMO output file is missing or unreadable, then simkit shall exit non-zero and write no run record. *FS › How a study runs › Quality gate (Outputs row: a hard stop); AGENTS §9*
- **5.6** If a table's row count disagrees with the count implied by the statistic output or the run's configuration (design §10.1), then simkit shall exit non-zero and write no run record (D3). *AGENTS §9 ("check row counts against the statistics output")*
- **5.7** simkit shall write only its own keys, and shall write the run record last, after every table. *FS › Architecture › Storage layout ("run record, written last"); AGENTS §4*
- **5.8** If SUMO's log on the direct-Parquet path contains a warning about the output format, then simkit shall exit non-zero and write no run record. *FS › How a study runs (SUMO outputs used); AGENTS §9*

### R6 Determinism

- **6.1** When the same variant runs twice in the same image, simkit shall produce identical row hashes for every table. *FS › How a study runs › Re-run rules ("M2's first test proves it by hashing two runs"); AGENTS §4*
- **6.2** When the same variant runs twice in the same image, simkit shall produce byte-identical Parquet files. *FS › How a study runs › Re-run rules ("same keys with the same bytes")*
- **6.3** simkit shall keep wall-clock values out of the tables and confine them to the run record's `timing` block. *FS › How a study runs › Re-run rules; P1*
- **6.4** When only the seed differs, the golden test shall observe a different `tripinfo` row hash. *FS › How a study runs › Re-run rules (the seed is an input)*

### R7 Quality gate (report-only)

- **7.1** When teleports exceed the configured share of inserted vehicles (starting at 1%), simkit shall mark the run invalid. *FS › How a study runs › Quality gate; sumo.md › Quality gate; OQ-7*
- **7.2** When vehicles still waiting for insertion at the end of the run exceed the configured share of planned vehicles (starting at 2%), simkit shall mark the run invalid (D1). *Same sources*
- **7.3** When the statistic output reports more collisions than the configured maximum (starting at 0), simkit shall mark the run invalid. *Same sources; OQ-4*
- **7.4** When a run inserts no vehicle, simkit shall mark the run invalid (D2). *FS › Architecture (Observability row: "succeeded with nothing")*
- **7.5** Where a cut-boundary check is installed (M4b), simkit shall run it and record its result. Where none is installed, simkit shall record the check as `not_evaluated`, never as passed. *FS › How a study runs › Quality gate (Cut boundary, sessions only); FS › Scale › Spillback guard*
- **7.6** simkit shall read the thresholds from the run config, and shall record each check's threshold, measured value and verdict in the run record. *FS › How a study runs › Quality gate (thresholds are starting guesses to tune)*
- **7.7** When a run is marked invalid, simkit shall still write every table and the run record, and exit 0. *FS › How a study runs › Quality gate (invalid runs kept for inspection); AGENTS §9*

### R8 Run record and logs

- **8.1** The run record shall carry at least:
  - study id, variant id, seed and the variant's parameters;
  - the network version, world id and population version, each with its file hashes;
  - the condition;
  - the SUMO version, read from the binary at run time;
  - the image digest and the simkit version;
  - the run-config hash and its source, and the generated `.sumocfg` hash;
  - the lateral resolution and SSM settings;
  - the vehicle counters;
  - row counts and file hashes per table;
  - the quality-gate result, integrity warnings, and timing.

  *FS › How a study runs › Re-run rules; FS › Driver personas (each run record names the population version); AGENTS §4, §9; sumo.md › Runs*
- **8.2** When running on ECS, simkit shall read the image digest from the ECS task metadata (`ImageID`) and ignore any digest given in the environment. If the metadata cannot be read, it shall exit non-zero (D8). *FS › How a study runs › Re-run rules (one study, one image digest); aws.md › CDK*
- **8.3** Where simkit runs outside ECS, it shall take the image digest from `SIMKIT_IMAGE_DIGEST` when that is set. Otherwise it shall record `unknown` and log a warning. *FS silent; AGENTS §10*
- **8.4** simkit shall log JSON lines carrying `study_id`, `variant_id` and the image digest, with exactly one summary line per run. It shall never log XML or table rows. *FS › Cost drivers (CloudWatch Logs); AGENTS §9*
- **8.5** simkit shall switch off SUMO's per-step progress log and keep SUMO's own console output out of the container log, except for a bounded tail when SUMO fails. *FS › Cost drivers (CloudWatch Logs: "if SUMO logging stays quiet")*
- **8.6** Where a run uses a run config other than the one packaged in the image, the run record shall say so (D4). *FS › How a study runs › Re-run rules*

### R9 Exit codes

- **9.1** simkit shall exit 0 when a run completes, valid or invalid. Otherwise it shall exit with a distinct non-zero code for each failure class:
  - invalid input;
  - missing input;
  - SUMO error;
  - missing or inconsistent output;
  - store write failure;
  - termination by signal.

  *FS › How a study runs, step 2 (retries per run); AGENTS §9*

### R10 Golden test

- **10.1** The golden test shall run the tiny network in `sim/tests/golden/` twice inside the image and assert identical row hashes. *FS › Building it with Kiro agents (M2 done-when); AGENTS §7*
- **10.2** The golden test shall assert KPIs within a stated tolerance of expected values. Each expected value's derivation shall be written beside it, for Ahmad to check by hand. *FS › Pre-mortem ("a golden scenario with hand-checked KPIs in CI"); AGENTS §7*
- **10.3** The golden scenario shall produce rows in `tripinfo`, `edgedata`, `gate_queue` and `stats`, including at least one gate queue. *FS › How a study runs (SUMO outputs used)*
- **10.4** Where direct Parquet output is available, the golden test shall run both output paths and assert they give identical normalised tables (D9). *FS › How a study runs (SUMO outputs used)*
- **10.5** The golden test shall include a run that the quality gate marks invalid, and assert that it still exits 0 and writes its record. *FS › How a study runs › Quality gate (report-only); AGENTS §9 (teleports)*
- **10.6** The golden test shall run the MESO proof in R4.3. *FS › Scale › Sizing a world task*
- **10.7** The golden test shall run one variant with the SSM device on, and assert that the `conflicts` table matches the schema and that its row count equals the conflicts in SUMO's SSM output. It shall not assert conflict values (OQ-16). *FS › How a study runs (SUMO outputs used)*
- **10.8** CI shall run the golden test through the existing step, `docker run --rm simkit:ci pytest -m golden`, unchanged. *FS › Pre-mortem; AGENTS §6, §11 rule 1*

### R11 Measurements

- **11.1** The evidence shall record three figures for a benchmark network sized to a session (1,000 to 5,000 vehicles active at peak), with the hardware stated:
  - wall time per simulated hour;
  - real-time factor;
  - peak memory.

  *FS › Workload brief (Run time row: "Measure sessions in M2 and worlds in M4b"; Model size row)*
- **11.2** The evidence shall record the run-time overhead of the sublane model on the same benchmark. *FS › Building it with Kiro agents (M2 row)*
- **11.3** The evidence shall record the run-time overhead of the SSM device, with every vehicle equipped, on the same benchmark. *FS › How a study runs (SUMO outputs used); input to OQ-16*
- **11.4** The evidence shall record the chosen image's compressed size, because every Fargate task pulls it. *FS › Architecture (Compute row)*

### R12 Tests and lint

- **12.1** `ruff check sim` and `pytest sim/tests -m "not golden"` shall pass on a CI runner with no SUMO installed. *FS silent; AGENTS §7; `ci.yml`*
- **12.2** Every `simkit` module shall have unit tests. Tests that need the SUMO binary shall carry the `golden` marker, and every test module shall import without SUMO and without files outside `sim/`. *FS silent; AGENTS §7*

### R13 Local runs

- **13.1** A developer shall be able to run one variant with `docker run`, a local folder laid out like the bucket, and no AWS credentials. *FS › Security and guardrails (agents never hold AWS credentials); AGENTS §10*

## Decisions (please confirm in the spec review)

Each decision is reversible until M4, M4b and M5b build on it.

| # | Decision | Why |
| --- | --- | --- |
| D1 | **Backlog definition.** "Planned vehicles" in the backlog check = vehicles inserted plus vehicles still waiting for insertion at the end. Backlog = `vehicles.waiting`. | SUMO documents `waiting` as vehicles "still waiting for insertion at simulation end". `loaded` can include vehicles due after the end, because routes are read ahead. |
| D2 | **No insertions means invalid.** A run that inserts no vehicle is invalid. | Otherwise the shares in D1 and 7.1 are undefined, and the run "succeeds with nothing". |
| D3 | **Row-count mismatch is a hard failure** (exit 5), like a missing file. | It means damaged output, not bad traffic. The full spec makes damaged outputs a hard stop. |
| D4 | **Run config packaged in the image**, so the image digest covers it. `--run-config` is for tests only, and the record marks such runs. | Keeps a run a function of the inputs in AGENTS §4. |
| D5 | **`variant_id` inputs.** The hash leaves out `study_id`, `variant_id`, `render`, and fields at their default value. | A render re-run keeps its id, and a field added later with a default does not change existing ids. |
| D6 | **`study_id` form.** Matches `^[a-z0-9][a-z0-9-]*$`, at most 64 characters. | `<study_id>-a<n>` must fit Step Functions' 80-character execution-name limit (FS › How a study runs › Re-run rules). |
| D7 | **Sentinels become null.** Values SUMO writes as -1 to mean "no value" become null (task 6 lists which). tripinfo gets a derived boolean `finished`. | A -1 in a seconds or m/s column averages silently into KPIs. |
| D8 | **Image digest source on ECS.** Only the task metadata (`ImageID`, which AWS documents as the image manifest digest). M1's smoke test records `ImageID` after the first deploy, so the two can be compared there. | An environment variable could carry a CDK asset hash, and then "one study, one digest" would pass trivially. |
| D9 | **XML by default.** Direct Parquet is used only if, after normalisation, it gives the same tables as XML. Normalisation rounds doubles to SUMO's `--precision` (default 2 decimals). | At default precision SUMO writes 32-bit floats to Parquet, which never equal the XML's 2-decimal values exactly. |
| D10 | **Condition `dry` changes nothing.** Any other condition needs M5b's implementation; without one, exit 2. | The dry weekday is the base state (FS › Scenario conditions). Every other condition changes road or demand, and its size needs a cited source. |
| D11 | **Identity cut in M2.** The session runs on the region network bundle with the whole world route set. M4b replaces the session-network and cut hooks with the real sub-network and `cutRoutes.py`. | The golden network is tiny, so an identity cut is exact for it. M4b owns the cut (FS › Building it with Kiro agents). |
| D12 | **MESO is a proof only.** `simkit assemble --model meso` and a golden test, with no world runner. | FS › Scale › Sizing a world task gives M2 the proof and M4b the worlds. |

## Open questions

Each one says what M2 does until it is answered.

| # | Question | Until answered |
| --- | --- | --- |
| OQ-1 | **Warm-up.** Should a session start before the study window, so background traffic is already on the network, and for how long? | No warm-up. The record shows `warmup_s: 0`. |
| OQ-2 | **`runs` table format.** FS › Storage layout stores run records as JSON; aws.md lists `runs` as a Parquet table. Should Glue read the JSON, or should simkit also write Parquet? | JSON record only. |
| OQ-3 | **S3 inside the container.** Which module adds the `s3://` store, and may `simkit` depend on `boto3`? AGENTS §3 lists `boto3` for Lambdas only. | Store interface and local store only. Suggested: M4 adds the S3 store, with P3. |
| OQ-4 | **Collision checks.** FS invalidates a run on "any [collision], when collision checks are on". SUMO checks junction collisions only when asked (`--collision.check-junctions`, default false). Switch junction checks on? | SUMO's collision defaults stay. |
| OQ-5 | **Unfinished trips.** May simkit set `--tripinfo-output.write-unfinished`? Then SUMO's trip averages in `stats` include the truncated trips. | Proposed on, pending your approval. |
| OQ-6 | **Lateral resolution** for sessions. FS says sessions run "sublane model on", but gives no value. | Off (SUMO's default) until a value is chosen. The benchmark measures two points taken from SUMO's own default motorcycle width (design §14). |
| OQ-7 | **Teleport share.** SUMO counts teleport events, so a vehicle that teleports twice counts twice. Is events over inserted vehicles acceptable for the 1% rule? | Events over inserted vehicles, the stricter reading. |
| OQ-8 | **Where the session sub-network and cut live.** FS › How a study runs, step 3, cuts background traffic inside each task. FS › Storage layout has no prefix for a session sub-network or cut routes. Does each task build both from the region network and `worlds/<world_id>/`, or does M4b build them once per study, and if so under which prefix? | Identity cut (D11). The hooks accept either answer. |
| OQ-9 | **Network bundle contract.** Does M3 adopt design §4.3: a manifest, the gzipped network, and `sites/<site>/gates.json` with gate lanes per network version? | M2 builds against §4.3; the M3 spec proposes the same. |
| OQ-10 | **Glue tables.** Does M1 or M4 create them from `scenarios/schema/tables/` (M1 OQ-6)? | M2 publishes schema files in M1's contract. |
| OQ-11 | **CPU architecture.** x86_64 or ARM64 Fargate? The digest differs per architecture, and one study takes one digest (M1 OQ-11). | x86_64. |
| OQ-12 | **Study spec model.** Which module owns the pydantic model for the study spec in sweep form (`region`, `population`, `conditions`, the swept delivery fields)? | Suggested: M4 owns `StudySpec` and expansion, and M5b owns the delivery, persona and condition fields, all inside `simkit` so the schema stays single-source. M2 defines only the resolved variant. |
| OQ-13 | **Gate detector interval.** The brief's 72 intervals (5 minutes) describe per-edge statistics. What interval should the gate-queue detectors use? | 300 s, aligned with edgeData. |
| OQ-14 | **Failed runs.** A hard failure writes no run record. Should simkit write a failure record, and under which prefix? | No failure record; the exit code and the JSON log line carry it. |
| OQ-15 | **Time base.** Design §5 sets SUMO time = seconds since 00:00 Malaysia time, continuing past 86,400 after midnight. This binds M4b's world exit times, M5a's `depart_time` and M5b. Adopt it? | M2 uses it, and refuses a world bundle that declares another (2.7). |
| OQ-16 | **SSM device.** Which vehicles carry it (all, delivery lorries only, a share), and which thresholds apply? FS gives neither (sumo.md › Outputs). | Off in the packaged run config. The golden test turns it on to prove the table path, and the benchmark measures its cost (11.3). |
| OQ-17 | **World bundle contract.** Does M4b adopt design §4.3 for `worlds/<world_id>/`: a manifest, routes with exit times, the time base and `depart_range_s`? | M2 builds against §4.3 with a synthetic golden world. |

## Proposed changes to the full spec or rules

- **P1:** FS › How a study runs › Re-run rules says a re-run writes "the same keys with the same bytes". The run record carries timing, so it cannot be byte-identical. Proposed wording: "the same bytes for every results table; the same run record apart from its `timing` block".
- **P2:** Settle OQ-2 in aws.md › Data.
- **P3:** If OQ-3 goes that way, add `boto3` to simkit's stack in AGENTS §3.
- **P4:** Add `sim/tools/` (image probe, option and semantics checks) and `sim/bench/` (benchmark) to the AGENTS §5 project structure.
- **P5:** Add `conflicts` (SSM near-miss conflicts) to the Glue tables in aws.md › Data. FS lists SSM among the SUMO outputs and near-misses among the KPIs, but aws.md names only four results tables.
