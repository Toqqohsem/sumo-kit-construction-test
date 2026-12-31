# M4 Study runner: tasks

Stage 40 (plan, part 2). Execute in order, and run each task's verification before starting the next (AGENTS §6). Paste every verification's real output into `docs/60-evidence/m4-study-runner.md`; record deviations, with reasons, in `docs/50-implementations/m4-study-runner.md`.

Conventions:
- **Start condition:** M1 and M2 are merged (PRs #6–#10), and so is this spec's PR (AGENTS §2). Before task 1, read the merged spec PRs' review comments; an answer to any OQ changes the task it names. Then check `AGENTS.md`, `.kiro/steering/` and `docs/20-specs/` for the rule text of P1–P13, and record in docs/50 which proposals they carry and which rest on the approval in requirements › Ahmad's decisions.
- Commands run from the repository root in a POSIX shell. `sim/tools/host_checks.sh` runs CI's simkit steps in `python:3.12-slim`; task 6 adds `lambdas/checks.sh` for CI's "Lambda and CLI tests" step. `infra/scripts/ci-local.sh` runs CI's CDK step with no network and no credentials.
- No task calls AWS. `cdk synth` runs only through `ci-local.sh`.
- **Flagged** tasks are the ones this plan is least sure of. Stop and ask whenever reality departs from `design.md`.
- **Task 15** was added after the build, for Ahmad's decision of 29 Dec 2026 on ticket #85. Tasks 1–14 are built (PR #22) and are not built again. Task 15 has a start condition of its own, and its evidence and completion report go to the files of the ticket that builds it (in the AIOps loop: `ops/aiops/RULES.md`, "Evidence").

---

### 1. Study spec, expansion and plan id (irreversible: the variant keys)
- **Action:**
  - `sim/simkit/study.py`: `StudySpec` and its parts (with `scenario.worlds` and its validator), `count_runs()`, `expand()`, `plan_id()` and `to_jsonl()`, exactly as design §3. `expand()` checks `count_runs()` against the cap before it builds any run. `plan_id()` leaves out the seed, the condition and the world; the study id may not end in `-a<N>`. Tests for both.
  - Export `study-spec.schema.json` from `schema_export.py`.
  - Add `scenario.worlds` (one world id per condition) to `scenarios/studies/example-site01-night.yaml`, with a comment that cites D7.
- **Files:** `sim/simkit/study.py`, `sim/simkit/schema_export.py`, `scenarios/schema/study-spec.schema.json`, `scenarios/studies/example-site01-night.yaml`, `sim/tests/unit/test_study.py`
- **Depends on:** none
- **Verify:** `bash sim/tools/host_checks.sh sim/tests/unit/test_study.py sim/tests/unit/test_schema_export.py -vv`
- **Requirements:** R1.1–R1.5, R2.1–R2.6, R11.4
- **Stop and ask:** if the vectors in `variant-id-vectors.json` do not round-trip through `RunInput`, or the example does not expand to 480 + 40.

### 2. Summary contract (irreversible: M6 reads it)
- **Action:** `sim/simkit/summary.py`: the `Summary` model of design §7.3, with `baseline` on each plan, `counts` (planned, valid, invalid, failed, `late`, `no_baseline`) per plan and condition, `lower_bound` and `null_reason` on each KPI statistic, null statistics for an empty plan, a nullable `image_digest`, and the `labels` enum. Export `summary.schema.json`.
- **Files:** `sim/simkit/summary.py`, `sim/simkit/schema_export.py`, `scenarios/schema/summary.schema.json`, `sim/tests/unit/test_summary_model.py`
- **Depends on:** 1
- **Verify:** `bash sim/tools/host_checks.sh sim/tests/unit/test_summary_model.py sim/tests/unit/test_schema_export.py -vv`
- **Requirements:** R6.5

### 3. Light imports
- **Action:** A test that imports `simkit.study`, `simkit.summary` and `simkit.ids` in a subprocess where `pyarrow` and `sumolib` raise `ImportError`, as in a Lambda image without them. Move any heavy import that stops this into the function that needs it.
- **Files:** `sim/tests/unit/test_import_light.py` (and `sim/simkit/*` only if an import must move)
- **Depends on:** 2
- **Verify:** `bash sim/tools/host_checks.sh sim/tests/unit/test_import_light.py -vv`
- **Requirements:** OQ-1 (a)

### 4. S3 store — *flagged*
- **Action:**
  - `S3Store` and `open_store()` in `sim/simkit/store.py`, as design §4. `simkit run` and `simkit assemble` accept `s3://`.
  - Pin `boto3` in `sim/pyproject.toml`, and add it with hashes to `sim/requirements.lock`.
  - Stubbed tests for every case in §4. `s3://<bucket>/<path>` stays refused (exit 2), so M2's tests of `s3://bucket/prefix` pass unchanged.
- **Files:** `sim/simkit/store.py`, `sim/simkit/cli.py`, `sim/simkit/errors.py`, `sim/pyproject.toml`, `sim/requirements.in`, `sim/requirements.lock`, `sim/tests/unit/test_store_s3.py`
- **Depends on:** 1
- **Verify:** `bash sim/tools/host_checks.sh && docker build -t simkit:ci sim && docker run --rm --network none simkit:ci pytest -m golden -q`
- **Requirements:** R3.1–R3.4
- **Flag:** adding boto3 changes the image and so its digest. Record the old and new image sizes. If the golden tests change in any way, stop and ask.

### 5. `simkit expand` and the run deadline
- **Action:**
  - `simkit expand --spec FILE [--out FILE]`: validate, expand, write `variants.jsonl` (stdout by default). Exit 2 on an invalid spec, naming the field. For local checks and the CLI.
  - The run deadline, as design §4.1:
    - `simkit run` takes it from `--deadline-s N`, or else from `SIMKIT_DEADLINE_S`;
    - it covers simkit's start until SUMO exits: passed before SUMO starts → exit 7 without starting it; reached while SUMO runs → stop SUMO, write nothing, exit 7 (`DeadlineReached`); after SUMO has exited → no effect;
    - add exit 7 to the exit-code table in `errors.py`.
  - The bounded stop (R3.6) in `runner.py`, for SIGTERM and the deadline alike: wait for SUMO in short polls; to stop it, SIGTERM, then SIGKILL after a 20-second grace period (a module constant the test shortens). Exit codes on SIGTERM (143) stay as M2's.
- **Files:** `sim/simkit/cli.py`, `sim/simkit/runner.py`, `sim/simkit/errors.py`, `sim/tests/unit/test_cli_expand.py`, `sim/tests/unit/test_deadline.py`
- **Depends on:** 1
- **Verify:** `bash sim/tools/host_checks.sh sim/tests/unit/test_cli_expand.py sim/tests/unit/test_deadline.py sim/tests/unit/test_runner.py -vv`
- **Requirements:** R2.4, R3.5, R3.6, R10.1
- **Stop and ask:** if M2's SIGTERM tests change in any way other than the added grace period.

### 6. Expand Lambda — *flagged*
- **Action:**
  - `lambdas/requirements.lock`: pydantic, PyYAML and setuptools at simkit's pins, plus dependencies, with hashes. The Dockerfiles install simkit with `--no-deps --no-build-isolation`.
  - The root `.dockerignore` of design §5, so the local build sees the same context as the CDK asset.
  - `lambdas/expand/sumo_expand/handler.py` as design §5.1, against an injected S3 client: the world id and departure-range checks, the existence check that turns a 403 into `MissingInput`, and no write when `variants.jsonl` already holds the same bytes.
  - `lambdas/expand/Dockerfile` on `public.ecr.aws/lambda/python:3.12`, pinned by digest.
  - `lambdas/checks.sh`: CI's "Lambda and CLI tests" step in `python:3.12-slim`.
  - Tests use an in-memory S3 fake that answers 403 for a missing key, and recorded specs (design §12).
  - Record in docs/50 the boto3 version the verification prints: the Lambda base image's own, which AWS does not publish (design §5).
- **Files:** `.dockerignore`, `lambdas/requirements.lock`, `lambdas/checks.sh`, `lambdas/expand/pyproject.toml`, `lambdas/expand/sumo_expand/handler.py`, `lambdas/expand/Dockerfile`, `lambdas/expand/tests/*`
- **Depends on:** 3, 5
- **Verify:** `bash lambdas/checks.sh lambdas/expand && docker build -f lambdas/expand/Dockerfile -t sumo-sim-expand . && docker run --rm --entrypoint python sumo-sim-expand -c "import boto3, sumo_expand.handler, simkit.study; print('ok, boto3', boto3.__version__)"`
- **Requirements:** R4.1–R4.3, R11.2
- **Flag:** OQ-1. If the image grows past 500 MB, or pulling the Lambda base needs credentials, stop and ask.

### 7. Summary Lambda
- **Action:** `lambdas/summary/sumo_summary/handler.py` (`audit`, `summarize`) and `kpi.py` (baseline join, plan grouping across conditions, extra delay with `lower_bound`, medians, spreads, cannot-tell-apart, render picks from `spec.yaml`, the empty cases, the KPI row's `valid` against the record's, and the row checks of R6.7: `summarize` lists the run records itself, treats a record as late unless written at least 5 s before the query's submission, drops late records with their KPI rows, needs exactly one KPI row per remaining record, and fails on a NULL or different `rows_<table>`), as design §5.2. A late baseline makes its delivery runs `no_baseline`; `late` is counted per plan. `lower_bound` counts background vehicles waiting (deliveries due counted in SUMO seconds against the record's `sumo.end_s` and step length, a null `delivery_trips` read as 0, a negative count fails), background vehicles still driving at the end (a record whose `sumo.options["--tripinfo-output.write-unfinished"]` is not `"true"` fails), and teleports. The output carries `late`. Add the Dockerfile. Commit one run record of the golden run (`golden-w1`, seed 1) as `lambdas/summary/tests/fixtures/golden-w1-seed1.record.json`, made by `simkit run` on the store that `sim/tools/golden_store.sh` builds, in the image; write the command in docs/50. Tests build each case from that record by changing only named fields in code and re-validating with `simkit.models.RunRecord`, so the option keys stay M2's (`--` prefix). They also use a recorded `GetQueryResults` page set.
- **Files:** `lambdas/summary/pyproject.toml`, `lambdas/summary/sumo_summary/handler.py`, `lambdas/summary/sumo_summary/kpi.py`, `lambdas/summary/Dockerfile`, `lambdas/summary/tests/*`
- **Depends on:** 2, 6
- **Verify:** `bash lambdas/checks.sh lambdas/summary && docker build -f lambdas/summary/Dockerfile -t sumo-sim-summary .`
- **Requirements:** R6.1, R6.2, R6.5, R6.6, R6.7, R7.5, R11.2

### 8. KPI query — *flagged*
- **Action:** `workflows/sql/kpi.sql` as design §7.2, with one `?` per table reference, each bound to the study id. Its rows come from `runs`. Each table's per-variant aggregate, with `coalesce(count(*), 0)` as `rows_<table>`, is left-joined to it on `variant_id`, and every table reference, `runs` included, has `study_id = ?` in its own `WHERE` (R6.8). A test checks:
  - that every column the summary Lambda reads is named in the query, and every column the query reads exists in `scenarios/schema/tables/*.json` or the run-record schema;
  - that its outermost `FROM` is `runs`;
  - that it has a `rows_<table>` column, written with `coalesce`, for every table in `scenarios/schema/tables/`;
  - that every table reference has a `study_id = ?` filter, and that the query has no other `?`.
- **Files:** `workflows/sql/kpi.sql`, `lambdas/summary/tests/test_kpi_sql.py`
- **Depends on:** 7
- **Verify:** `bash lambdas/checks.sh lambdas/summary`
- **Requirements:** R6.4, R6.7, R6.8
- **Flag:** no Athena runs before the merge. The SQL is first exercised by the golden study (design §13, step 3). Keep it to plain aggregates.

### 9. State machine template — *flagged*
- **Action:** `workflows/study-runner.asl.json` as design §6, with the `Mode` choice first (D8) and the data flow of §6's table. `infra/test/asl.test.ts` checks it:
  - it substitutes a typed test value for every `${…}` in the file, then parses (task 11 checks that the stack supplies exactly those names);
  - no top-level state after `Mode` reads `$states.input.study_id`, and both Announce states write `valid_runs`, `invalid_runs`, `failed_runs` and `late_runs`;
  - AGENTS §7 holds (`TimeoutSeconds` and full-jitter `Retry` on every Task; `MaxConcurrency` on every Map; `ToleratedFailurePercentage` and a `ResultWriter` on the Distributed Map);
  - no top-level `Catch` reaches a `Fail`, and only the Spot state and `batchCreatePartition` have a `Catch` (design §1);
  - both RunTask states set `PropagateTags` and pass only the two ids, and neither has `States.TaskFailed` in a `Retry`;
  - the Spot state catches `States.ALL` into `AfterSpotFailure`, and `RunOnDemand` has no `Catch`; its only way back to Spot tests `spot_interrupted` and the input's `spot_attempt` against `${SpotRetries}` and passes through `WaitBeforeSpot`; everything else goes to `RunOnDemand` (P12);
  - the file holds no account id, no Region and no ARN with an account in it;
  - `Mode`'s seven `BadInput` rules come first, in the order of design §6 (rule (3) takes `-a<N>` only with N from 2 and no leading zero), then `publish_only` goes to `Audit`, a `variants_key` to `RunVariants`, and anything else to `Expand`;
  - the file declares `"QueryLanguage": "JSONata"` (design §14);
  - `KpiQuery` builds its `ExecutionParameters` from `${KpiParameterCount}`.

  `infra/test/jsonata.test.ts` evaluates the template's own JSONata strings with the `jsonata` package, as design §12 lists. Add `jsonata` to `infra/package.json` as a dev dependency pinned exactly at 2.0.6, the version Step Functions implements (design §14).
- **Files:** `workflows/study-runner.asl.json`, `infra/test/asl.test.ts`, `infra/test/jsonata.test.ts`, `infra/package.json`, `infra/package-lock.json`
- **Depends on:** 8
- **Verify:** `npm --prefix infra test -- asl.test.ts jsonata.test.ts`
- **Requirements:** R5.1–R5.6, R6.1, R6.2, R6.3, R6.4, R6.6, R6.8, R7.4, R7.6, R7.7, R8.1, R8.2, R11.1; D8
- **Flag:**
  - JSONata field forms in a Distributed Map (`ItemReader`, `ItemSelector`, `ResultWriter`) and `batchCreatePartition`'s argument shape are written from the documentation, not run. If the CDK synthesis in task 11 or the first deploy rejects a field, record it and stop and ask.
  - The `ResultWriter` prefix `studies/<id>/map-results/` relies on P6, and the Spot-retry loop on P12, both approved by Ahmad on 4 Dec 2026 (requirements › Ahmad's decisions). Cite that approval in docs/50.
  - The key case of the stop code in `Cause`, and `$merge`, `$random()` and `Output` in `Catch` and `Wait`, follow the documentation (design §14) but have not run in AWS. If the CDK validator or the first deploy rejects one, record it and stop and ask.

### 10. Config additions
- **Action:** `workflow` (with `deadlineMarginSeconds` and `maxConcurrency`, default `null`) and `alerts` blocks in `lib/config.ts` (type, validation, defaults as design §8; `childTimeoutSeconds` 120–86,400) and in `config/dev.json` and the test fixture. Add `runDeadlineSeconds(config)`. A test proves `childTimeoutSeconds` 119 is refused, that 120 accepts a margin of 60, and that `alerts.email` and `budget.email` both null are refused.
- **Files:** `infra/lib/config.ts`, `infra/config/dev.json`, `infra/test/fixtures/config.json`, `infra/test/config.test.ts`
- **Depends on:** none
- **Verify:** `npm --prefix infra test -- config.test.ts`
- **Requirements:** R5.2, R8.3, R9.1; OQ-10, OQ-19

### 11. Workflow stack — *flagged*
- **Action:**
  - `infra/lib/workflow-stack.ts` as design §8: state machine, roles, the two `DockerImageFunction`s (with `ignoreMode: IgnoreMode.DOCKER`, design §14), log groups, topic, three rules and outputs. Wire it into `lib/app.ts`.
  - `infra/lib/compute-stack.ts`: the session container gets `SIMKIT_DEADLINE_S` = `runDeadlineSeconds(config)`; the world container does not (design §4.1). `compute.test.ts` asserts both.
  - The stack counts the `?` in `kpi.sql` and passes it as `${KpiParameterCount}`.
  - `workflow.test.ts` asserts that the stack's `DefinitionSubstitutions` keys equal the template's `${…}` names, the role statements exactly, the rules' patterns (the zero-valid rule on `detail.valid_runs` = 0 with `detail.late_runs` = 0, the late-runs rule on `detail.late_runs` > 0) and the late-runs rule's message (the study and `sim study publish`), logging, the resource and log group names (R8.6), the child's `TimeoutSeconds`, `${KpiParameterCount}`, and `MaxConcurrency` per R5.2: the smaller of the two quotas while Spot is on, the on-demand quota while it is off, each ÷ task vCPU, capped by `maxConcurrency`.
  - `app.test.ts` gains the new stack in its stack list. Its prefix check accepts exactly `/aws/vendedlogs/states/sumo-sim-<stage>-` in front of the prefix (OQ-21, P8), and a new case proves `/aws/vendedlogs/states/other-project` still fails.
- **Files:** `infra/lib/workflow-stack.ts`, `infra/lib/compute-stack.ts`, `infra/lib/app.ts`, `infra/test/workflow.test.ts`, `infra/test/compute.test.ts`, `infra/test/app.test.ts`
- **Depends on:** 9, 10, 6, 7
- **Verify:** `npm --prefix infra test && bash infra/scripts/ci-local.sh`
- **Requirements:** R3.5, R5.2, R5.3, R6.8, R8.3–R8.6, R9.1–R9.3, R11.3
- **Flag:**
  - The `app.test.ts` allowance changes an M1 test. Ahmad approved it on 4 Dec 2026 (P8; requirements › Ahmad's decisions). Make exactly the allowance design §12 describes, and cite the approval in docs/50. P10 (`/sumo-sim/<stage>/` log groups) needs no test change: M1's prefix check already accepts that form (OQ-21).
  - The state machine role's statements beyond aws.md's list rest on P13, approved by Ahmad on 4 Dec 2026; cite it in docs/50.
  - Adding `SIMKIT_DEADLINE_S` changes M1's session task definition, so the next deploy registers a new revision. Record it in docs/50.
  - The image assets build from the repository root through the root `.dockerignore` (design §5); record each asset's staged file list and size, and check that they match the local builds of tasks 6 and 7.
  - If CDK's validator reports a resource type missing in the stage Region (as it did for Budgets in M1), stop and ask.

### 12. The `sim` command
- **Action:** `cli/` as design §9: `start`, `status`, `rerun-failed` and `publish`. `status` says to run `publish` when the summary has late runs, or when a run record is newer than `summary.json` (design §9). `publish` starts the next `<id>-a<N>` with `publish_only` and refuses a study with no `variants.jsonl` or with a running execution; `rerun-failed` with nothing to re-run points to it, and refuses while an execution runs. `start` sends `{"study_id"}` only, and refuses a study id ending in `-a<N>`. `start` never uploads a spec whose bytes equal the stored one, and a test proves no `put_object` call happens then. A new spec is uploaded with `IfNoneMatch="*"`; a test answers it 412 and proves `start` reads the stored spec back and carries on (same bytes) or refuses (other bytes). Another answers it 409, then succeeds, and proves the retry; a third answers 409 four times and proves `start` stops with a message. `Stubber` must accept the `IfNoneMatch` parameter: if the pinned boto3 rejects it, stop and ask. Tests stub `s3`, `stepfunctions` and `cloudformation` with `Stubber`.
- **Files:** `cli/pyproject.toml`, `cli/simcli/*.py`, `cli/tests/*`
- **Depends on:** 5, 11
- **Verify:** `bash lambdas/checks.sh cli`
- **Requirements:** R7.1–R7.3, R7.6, R10.1, R10.2, R11.2

### 13. Golden studies and Ahmad's upload script — *flagged: never run the script*
- **Action:**
  - Write `scenarios/studies/golden-m4.yaml`, `golden-m4-twin.yaml`, `golden-m4-redrive.yaml`, `golden-m4-overload.yaml` and `golden-m4-spot.yaml` as design §13. A test expands each with `simkit expand` and checks:
    - its run count: `golden-m4` 3, `golden-m4-twin` 3, `golden-m4-redrive` 6, `golden-m4-overload` 3, `golden-m4-spot` 6;
    - that `golden-m4` and `golden-m4-twin` give the same variant ids;
    - that `golden-m4-spot` equals `golden-m4-redrive` apart from its study id;
    - that the overload study uses seeds 1, 2 and 3.
  - Write `sim/tools/check_golden_m4.sh`, which repeats design §14's local run. It first builds `simkit:ci` from the working tree, so the image has task 5's `simkit expand`. Then it builds a local store with `sim/tools/golden_store.sh`, expands `golden-m4.yaml`, `golden-m4-twin.yaml`, `golden-m4-redrive.yaml` and `golden-m4-overload.yaml` with `simkit expand --out`, and runs every variant in the image with `simkit run --store file://…`. It prints:
    - each run's exit code and `quality_gate.valid`;
    - for each run, whether its record's `tables.<t>.rows` equals its Parquet file's row count;
    - for `golden-m4` and `golden-m4-twin`, whether each table's bytes are identical and which record fields differ;
    - for `golden-m4`'s seed 1 and `golden-m4-overload`'s seed 1, the `tripinfo` row, null and unfinished counts.

    It then runs design §14's insertion-delay case with `netgenerate` and `sumo` in the image and prints each vehicle's `departDelay` and `timeLoss`. Expect what design §14 records: `golden-m4`'s three runs valid, the redrive study's closure-on runs exit 2, the overload runs invalid, every row count equal, the twin's tables identical with only the study-id fields and `timing` differing, and the held vehicle's `timeLoss` well below its `departDelay`. The script exits non-zero when any result differs, so the verification fails rather than relying on someone reading the output. If they differ, stop and ask.
  - Write `infra/scripts/upload-golden-inputs.sh` (header: agents never run it; `set -euo pipefail`; the bucket from the data stack's output). It builds the golden store with `sim/tools/golden_store.sh`, then copies `inputs/` and `worlds/` only, refusing to overwrite an existing key.
- **Files:** `scenarios/studies/golden-m4*.yaml`, `sim/tests/unit/test_golden_studies.py`, `sim/tools/check_golden_m4.sh`, `infra/scripts/upload-golden-inputs.sh`
- **Depends on:** 5
- **Verify:** `bash sim/tools/host_checks.sh sim/tests/unit/test_golden_studies.py -vv && bash -n infra/scripts/upload-golden-inputs.sh && bash sim/tools/check_golden_m4.sh`
- **Requirements:** OQ-4; design §13

### 14. CI-equivalent run, completion report, evidence, build PR
- **Action:**
  - Run every CI step locally: `sim/tools/host_checks.sh`, the golden step in the image, `lambdas/checks.sh` for each Lambda and `cli`, and `infra/scripts/ci-local.sh`.
  - Write `docs/50-implementations/m4-study-runner.md`: deviations, each OQ as answered or default shipped, image sizes, and design §13 as the post-merge checklist.
  - Write `docs/60-evidence/m4-study-runner.md`, with every verification's real output and each command echoed.
  - Open the build PR. List every proposed change (P1–P13) with Ahmad's approval of 4 Dec 2026, state "No SUMO options changed", and say that the done-when checks run after the merge. Tick AGENTS §12 item by item, including "CI green, nothing weakened" and "no hard-coded Region, account or ARN".
- **Files:** `docs/50-implementations/m4-study-runner.md`, `docs/60-evidence/m4-study-runner.md`
- **Depends on:** 1–13
- **Verify:** `bash sim/tools/host_checks.sh && docker build -t simkit:ci sim && docker run --rm --network none simkit:ci pytest -m golden -q && bash lambdas/checks.sh lambdas/expand lambdas/summary cli && bash infra/scripts/ci-local.sh`
- **Requirements:** all; AGENTS §12

### 15. The delivery `lower_bound` and the null worst case (ticket #85) — *flagged*
- **Start condition:** the spec PR that adds this task is merged (AGENTS §2: no build before its spec merges). Then read Ahmad's comments on that PR, and any answer to OQ-30, OQ-31 or OQ-32. If he has answered any of them otherwise than its "until answered" text, stop: the spec is revised first.
- **Action:** build Ahmad's answers 1(b) and 2(b) of 29 Dec 2026 (requirements OQ-29) as design §5.2 (the bullets "delivery statistics", "worst case" and "render picks"), §7.2 and §7.3 state them. 3(a) changes no code: `_worst_case` already keeps the first condition in sorted order. Find each function by name; line numbers in `kpi.py` move.
  - **The query (1(b)).** `workflows/sql/kpi.sql` gains one column, `delivery_unfinished`, written like `background_unfinished`: `count_if(vtype LIKE 'delivery.%' AND NOT finished)` in the `tripinfo` subquery, and `coalesce(t.delivery_unfinished, 0) AS delivery_unfinished` in the outer query. No other column changes, and the query gains no `?`. In `test_kpi_sql.py`, add the column to the set that `test_every_column_the_summary_reads_is_an_output` requires: that set is written out by hand, so the test checks the new column only once it is there. The file's other checks pass as the tables stand: `finished` is a column of `scenarios/schema/tables/tripinfo.json`, and the new name is an alias. In `conftest.py`, `kpi_row` gains `"delivery_unfinished": "0"`; `test_handler.py` takes its column list from `kpi_row`.
  - **The delivery flag (1(b)).** In `kpi.py`, `_per_run` reads `delivery_unfinished`, a NULL read as 0. A KPI row without the column fails `summarize` (`SummaryCheckFailed`, naming the run and the column; OQ-32): its rows come from a `kpi.sql` older than the Lambda, and `sim study publish` runs the current one. `_per_run` records on the run whether it has a delivery that is due and not finished in `tripinfo`: `delivery_trips` (null read as 0) below `deliveries_due(run, rec)`, or `delivery_unfinished` above 0. `_condition_result` marks a delivery statistic that has a value `lower_bound: true` when any valid run of the plan under the condition is such a run. A null delivery statistic keeps `lower_bound: false` (OQ-30).
  - **The null worst case (2(b)).** For each KPI of `KPIS`, `_worst_case` gives `value` and `condition` null when any condition of the plan has a null statistic for it. Otherwise it is unchanged.
  - **The render picks, kept (OQ-31).** `_render` takes each plan's score from `worst_case["extra_delay_s"].value` today, and skips the plan when that is null. With 2(b) built and `_render` left alone, a plan with one condition without an extra delay would drop out of `render.worst` with no error. So `_render` computes the score itself: the highest extra-delay median among the plan's conditions that have one, and a plan with none is skipped. The rest of `_render` stays: baseline plans are skipped, a plan with a lower bound or no median under any condition is never best, and ties go by plan id.
  - **Not changed:** `sim/simkit/summary.py` and `scenarios/schema/summary.schema.json` (`lower_bound` on every statistic and the nullable `value` and `condition` are there; M6 reads the schema); the null reason's wording (M5b's OQ-19); `_cannot_tell_apart`; `RENDER_BY`; `_extra_delay` and the extra delay's own `lower_bound`.
  - **Tests,** in `test_kpi.py`, built with `conftest`'s builders. Every number is an invented test value, not a traffic figure. A row with fewer `delivery_trips` than deliveries due needs `vehicles_waiting` at least as large as the gap, or `_per_run` fails it.
    - 1(b): a valid run in the statistic with fewer `delivery.` rows than deliveries due marks the three delivery statistics; so does one with `delivery_unfinished` above 0; so does a valid run left out of the statistic (no delivery value, fewer `delivery.` rows than deliveries due), on the statistic the other runs give. With every due delivery of every valid run finished, no delivery statistic is marked. An invalid run with unfinished deliveries marks nothing. A KPI row without the `delivery_unfinished` column fails, naming the run and the column.
    - OQ-30: a null delivery statistic keeps `lower_bound: false`, also when its valid runs have deliveries due and none in `tripinfo`.
    - The mark only marks: with and without it, the delivery medians and spreads, the worst cases, `cannot_tell_apart` and the render picks are equal.
    - 2(b): a plan with values under one condition and none under another has a null worst case, `value` and `condition`, in each case of design §5.2: no valid run (each KPI), no valid baseline (`extra_delay_s`), no delivery value (a delivery KPI). In the last two cases, the plan's worst case on a KPI that has a value under every condition is still the highest median. A baseline plan's worst case is null on `extra_delay_s` and on the delivery KPIs, and the highest median on `max_gate_queue_m`.
    - 3(a), pinned, not changed: equal medians under two conditions name the first in sorted order, also when the medians are equal only after rounding; with equal medians under `Storm` and `dry`, the worst case names `Storm`.
    - OQ-31: a delivery plan with one condition without an extra delay is in `render.worst`, ranked by its highest extra-delay median among the other conditions, in a study whose `render.worst` has room for it and where it is the worse plan; it is never in `render.best`. `conftest.spec()` asks for `worst: 1`, and in `test_a_plan_with_an_unknown_condition_is_not_picked_as_best` the other plan is the worse one, so that test passes with or without such a plan in the ranking.
    - Kept: a `max_gate_queue_m` statistic is never marked; the tests of the extra delay's `lower_bound` pass unchanged.
    - An existing test changes only where 1(b) or 2(b) changes the result it asserts. Name each one in the completion report. No test is weakened or removed.
  - **Comments.** Bring the comments and docstrings of the changed functions and tests in line with the new behaviour: `_render`'s docstring, the comment above the delivery columns in `kpi.sql`, and the docstring of the test that "pins what the code does today" for a valid seed with no delivery value.
- **Files:** `workflows/sql/kpi.sql`, `lambdas/summary/sumo_summary/kpi.py`, `lambdas/summary/tests/test_kpi.py`, `lambdas/summary/tests/test_kpi_sql.py`, `lambdas/summary/tests/conftest.py`; `lambdas/summary/tests/test_handler.py` is run, and changed only if a case of it fails
- **Depends on:** 7, 8 (built)
- **Verify:** `bash lambdas/checks.sh lambdas/summary`
- **Requirements:** R6.5, R11.2; OQ-29 (Ahmad, 29 Dec 2026, ticket #85), OQ-30, OQ-31, OQ-32
- **Flag:**
  - No Athena runs before the merge: `delivery_unfinished` first runs in Athena in the first study after the deploy. Keep it to a `count_if`, like its model.
  - Design §5.2 and OQ-32 name an execution that Step Functions keeps on the definition it started with, while it runs or when it is redriven, as where a KPI row without `delivery_unfinished` would come from. This revision did not open AWS's documentation on that. Confirm it there (docs.aws.amazon.com), cite the page in the completion report, and say so there if it does not hold. The check stays either way.
  - M4b's task 18 changes `kpi.py` and the summary tests too. Neither task assumes which is built first: whichever comes second starts from the other's result.
  - If the build finds that a field or a docstring of `sim/simkit/summary.py` must change, stop and ask: that changes `summary.schema.json`.
  - No SUMO option changes.
