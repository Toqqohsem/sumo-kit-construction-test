# M4 Study runner: tasks

Stage 40 (plan, part 2). Execute in order, and run each task's verification before starting the next (AGENTS §6). Paste every verification's real output into `docs/60-evidence/m4-study-runner.md`; record deviations, with reasons, in `docs/50-implementations/m4-study-runner.md`.

Conventions:
- **Start condition:** M1 and M2 are merged (PRs #6–#10). Before task 1, read the merged spec PRs' review comments; an answer to any OQ changes the task it names. Then check `AGENTS.md`, `.kiro/steering/` and `docs/20-specs/` for the rule text of P1–P12, and record in docs/50 which proposals they carry and which rest on the approval in requirements › Ahmad's decisions.
- Commands run from the repository root in a POSIX shell. `sim/tools/host_checks.sh` runs CI's simkit steps in `python:3.12-slim`; task 6 adds `lambdas/checks.sh` for CI's "Lambda and CLI tests" step. `infra/scripts/ci-local.sh` runs CI's CDK step with no network and no credentials.
- No task calls AWS. `cdk synth` runs only through `ci-local.sh`.
- **Flagged** tasks are the ones this plan is least sure of. Stop and ask whenever reality departs from `design.md`.

---

### 1. Study spec, expansion and plan id (irreversible: the variant keys)
- **Action:**
  - `sim/simkit/study.py`: `StudySpec` and its parts (with `scenario.worlds` and its validator), `count_runs()`, `expand()`, `plan_id()` and `to_jsonl()`, exactly as design §3. `expand()` checks `count_runs()` against the cap before it builds any run.
  - Export `study-spec.schema.json` from `schema_export.py`.
  - Add `scenario.worlds` (one world id per condition) to `scenarios/studies/example-site01-night.yaml`, with a comment that cites D7.
- **Files:** `sim/simkit/study.py`, `sim/simkit/schema_export.py`, `scenarios/schema/study-spec.schema.json`, `scenarios/studies/example-site01-night.yaml`, `sim/tests/unit/test_study.py`
- **Depends on:** none
- **Verify:** `bash sim/tools/host_checks.sh sim/tests/unit/test_study.py sim/tests/unit/test_schema_export.py -vv`
- **Requirements:** R1.1–R1.5, R2.1–R2.6, R11.4
- **Stop and ask:** if the vectors in `variant-id-vectors.json` do not round-trip through `RunInput`, or the example does not expand to 480 + 40.

### 2. Summary contract (irreversible: M6 reads it)
- **Action:** `sim/simkit/summary.py`: the `Summary` model of design §7.3. Export `summary.schema.json`.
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
  - Stubbed tests for every case in §4.
- **Files:** `sim/simkit/store.py`, `sim/simkit/cli.py`, `sim/simkit/errors.py`, `sim/pyproject.toml`, `sim/requirements.lock`, `sim/tests/unit/test_store_s3.py`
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
  - `lambdas/requirements.lock`: pydantic and PyYAML at simkit's pins, plus dependencies, with hashes.
  - `lambdas/expand/handler.py` as design §5.1, against an injected S3 client.
  - `lambdas/expand/Dockerfile` on `public.ecr.aws/lambda/python:3.12`, pinned by digest.
  - `lambdas/checks.sh`: CI's "Lambda and CLI tests" step in `python:3.12-slim`.
  - Tests use an in-memory S3 fake and recorded specs.
- **Files:** `lambdas/requirements.lock`, `lambdas/checks.sh`, `lambdas/expand/pyproject.toml`, `lambdas/expand/handler.py`, `lambdas/expand/Dockerfile`, `lambdas/expand/tests/*`
- **Depends on:** 3, 5
- **Verify:** `bash lambdas/checks.sh lambdas/expand && docker build -f lambdas/expand/Dockerfile -t sumo-sim-expand . && docker run --rm --entrypoint python sumo-sim-expand -c "import handler, simkit.study; print('ok')"`
- **Requirements:** R4.1–R4.3, R11.2
- **Flag:** OQ-1. If the image grows past 500 MB, or pulling the Lambda base needs credentials, stop and ask.

### 7. Summary Lambda
- **Action:** `lambdas/summary/handler.py` (`audit`, `summarize`) and `kpi.py` (baseline join, plan grouping, medians, spreads, cannot-tell-apart, render picks, the row-count checks against the KPI rows and each record's `tables.<table>.rows`), as design §5.2. Add the Dockerfile. Tests use recorded run records and a recorded `GetQueryResults` page set.
- **Files:** `lambdas/summary/pyproject.toml`, `lambdas/summary/handler.py`, `lambdas/summary/kpi.py`, `lambdas/summary/Dockerfile`, `lambdas/summary/tests/*`
- **Depends on:** 2, 6
- **Verify:** `bash lambdas/checks.sh lambdas/summary && docker build -f lambdas/summary/Dockerfile -t sumo-sim-summary .`
- **Requirements:** R6.1, R6.2, R6.5, R6.7, R7.5, R11.2

### 8. KPI query — *flagged*
- **Action:** `workflows/sql/kpi.sql` as design §7.2, with one `?` parameter. Its rows come from `runs`; each table's per-variant aggregate, with its `count(*)` as `rows_<table>`, is left-joined to it on `variant_id`. A test checks that every column the summary Lambda reads is named in the query, that the query has exactly one `?`, that its outermost `FROM` is `runs`, and that it has a `rows_<table>` column for every table in `scenarios/schema/tables/`.
- **Files:** `workflows/sql/kpi.sql`, `lambdas/summary/tests/test_kpi_sql.py`
- **Depends on:** 7
- **Verify:** `bash lambdas/checks.sh lambdas/summary`
- **Requirements:** R6.4, R6.7
- **Flag:** no Athena runs before the merge. The SQL is first exercised by the golden study (design §13, step 3). Keep it to plain aggregates.

### 9. State machine template — *flagged*
- **Action:** `workflows/study-runner.asl.json` as design §6. `infra/test/asl.test.ts` checks it:
  - it substitutes typed test values, then parses;
  - every placeholder used is supplied, and every one supplied is used;
  - AGENTS §7 holds (`TimeoutSeconds` and full-jitter `Retry` on every Task; `MaxConcurrency` on every Map; `ToleratedFailurePercentage` and a `ResultWriter` on the Distributed Map);
  - no top-level `Catch` reaches a `Fail`;
  - both RunTask states set `PropagateTags` and pass only the two ids, and neither has `States.TaskFailed` in a `Retry`;
  - the Spot state catches `States.ALL` into `AfterSpotFailure`, and `RunOnDemand` has no `Catch`; its only way back to Spot tests `SpotInterruption` and `$spotAttempt < ${SpotRetries}` and passes through `WaitBeforeSpot`; everything else goes to `RunOnDemand` (P12);
  - the file holds no account id, no Region and no ARN with an account in it.
- **Files:** `workflows/study-runner.asl.json`, `infra/test/asl.test.ts`
- **Depends on:** 8
- **Verify:** `npm --prefix infra test -- asl.test.ts`
- **Requirements:** R5.1–R5.6, R6.1, R6.3, R6.4, R6.6, R7.4, R8.1, R8.2, R11.1
- **Flag:**
  - JSONata field forms in a Distributed Map (`ItemReader`, `ItemSelector`, `ResultWriter`) and `batchCreatePartition`'s argument shape are written from the documentation, not run. If the CDK synthesis in task 11 or the first deploy rejects a field, record it and stop and ask.
  - The `ResultWriter` prefix `studies/<id>/map-results/` relies on P6, and the Spot-retry loop on P12, both approved by Ahmad on 4 Dec 2026 (requirements › Ahmad's decisions). Cite that approval in docs/50.
  - Where the stop code sits in the error (`Cause` with `StopCode`), JSONata's `$random()` and `Assign` in `Catch` and `Wait` are written from the documentation, not run. If the CDK validator or the first deploy rejects one, record it and stop and ask.

### 10. Config additions
- **Action:** `workflow` (with `deadlineMarginSeconds` and `maxConcurrency`, default `null`) and `alerts` blocks in `lib/config.ts` (type, validation, defaults as design §8; `childTimeoutSeconds` 120–86,400) and in `config/dev.json` and the test fixture. Add `runDeadlineSeconds(config)`. A test proves `childTimeoutSeconds` 119 is refused, and that 120 accepts a margin of 60.
- **Files:** `infra/lib/config.ts`, `infra/config/dev.json`, `infra/test/fixtures/config.json`, `infra/test/config.test.ts`
- **Depends on:** none
- **Verify:** `npm --prefix infra test -- config.test.ts`
- **Requirements:** R5.2, R8.3, R9.1; OQ-10, OQ-19

### 11. Workflow stack — *flagged*
- **Action:**
  - `infra/lib/workflow-stack.ts` as design §8: state machine, roles, the two `DockerImageFunction`s, log groups, topic, two rules and outputs. Wire it into `lib/app.ts`.
  - `infra/lib/compute-stack.ts`: the session container gets `SIMKIT_DEADLINE_S` = `runDeadlineSeconds(config)`; the world container does not (design §4.1). `compute.test.ts` asserts both.
  - `workflow.test.ts` asserts the role statements exactly, the rules' patterns, logging, the log group names, the child's `TimeoutSeconds`, and `MaxConcurrency` per R5.2: the smaller of the two quotas while Spot is on, the on-demand quota while it is off, each ÷ task vCPU, capped by `maxConcurrency`.
  - `app.test.ts` gains the new stack in its stack list. Its prefix check accepts exactly `/aws/vendedlogs/states/sumo-sim-<stage>-` in front of the prefix (OQ-21, P8), and a new case proves `/aws/vendedlogs/states/other-project` still fails.
- **Files:** `infra/lib/workflow-stack.ts`, `infra/lib/compute-stack.ts`, `infra/lib/app.ts`, `infra/test/workflow.test.ts`, `infra/test/compute.test.ts`, `infra/test/app.test.ts`
- **Depends on:** 9, 10, 6, 7
- **Verify:** `npm --prefix infra test && bash infra/scripts/ci-local.sh`
- **Requirements:** R8.3–R8.6, R9.1, R9.2, R11.3
- **Flag:**
  - The `app.test.ts` allowance changes an M1 test. Ahmad approved it on 4 Dec 2026 (P8; requirements › Ahmad's decisions). Make exactly the allowance design §12 describes, and cite the approval in docs/50. P10 (`/sumo-sim/<stage>/` log groups) needs no test change: M1's prefix check already accepts that form (OQ-21).
  - Adding `SIMKIT_DEADLINE_S` changes M1's session task definition, so the next deploy registers a new revision. Record it in docs/50.
  - The image assets build from the repository root with an `exclude` list (design §5); record each asset's staged size.
  - If CDK's validator reports a resource type missing in the stage Region (as it did for Budgets in M1), stop and ask.

### 12. The `sim` command
- **Action:** `cli/` as design §9: `start`, `status` and `rerun-failed`. `start` never uploads a spec whose bytes equal the stored one, and a test proves no `put_object` call happens then. A new spec is uploaded with `IfNoneMatch="*"`; a test answers it 412 and proves `start` reads the stored spec back and carries on (same bytes) or refuses (other bytes). Another answers it 409, then succeeds, and proves the retry; a third answers 409 four times and proves `start` stops with a message. `Stubber` must accept the `IfNoneMatch` parameter: if the pinned boto3 rejects it, stop and ask. Tests stub `s3`, `stepfunctions` and `cloudformation` with `Stubber`.
- **Files:** `cli/pyproject.toml`, `cli/simcli/*.py`, `cli/tests/*`
- **Depends on:** 5, 11
- **Verify:** `bash lambdas/checks.sh cli`
- **Requirements:** R7.1–R7.3, R10.1, R10.2, R11.2

### 13. Golden studies and Ahmad's upload script — *flagged: never run the script*
- **Action:**
  - Write `scenarios/studies/golden-m4.yaml`, `golden-m4-twin.yaml`, `golden-m4-redrive.yaml` and `golden-m4-overload.yaml` as design §13. A test expands each with `simkit expand` and checks:
    - its run count;
    - that `golden-m4` and `golden-m4-twin` give the same variant ids;
    - that the overload study uses seeds 1, 2 and 3.
  - Write `infra/scripts/upload-golden-inputs.sh` (header: agents never run it; `set -euo pipefail`; the bucket from the data stack's output). It builds the golden store with `sim/tools/golden_store.sh`, then copies `inputs/` and `worlds/` only, refusing to overwrite an existing key.
- **Files:** `scenarios/studies/golden-m4*.yaml`, `sim/tests/unit/test_golden_studies.py`, `infra/scripts/upload-golden-inputs.sh`
- **Depends on:** 5
- **Verify:** `bash sim/tools/host_checks.sh sim/tests/unit/test_golden_studies.py -vv && bash -n infra/scripts/upload-golden-inputs.sh`
- **Requirements:** OQ-4; design §13

### 14. CI-equivalent run, completion report, evidence, build PR
- **Action:**
  - Run every CI step locally: `sim/tools/host_checks.sh`, the golden step in the image, `lambdas/checks.sh` for each Lambda and `cli`, and `infra/scripts/ci-local.sh`.
  - Write `docs/50-implementations/m4-study-runner.md`: deviations, each OQ as answered or default shipped, image sizes, and design §13 as the post-merge checklist.
  - Write `docs/60-evidence/m4-study-runner.md`, with every verification's real output and each command echoed.
  - Open the build PR. List every proposed change (P1–P12) with Ahmad's approval of 4 Dec 2026, state "No SUMO options changed", and say that the done-when checks run after the merge.
- **Files:** `docs/50-implementations/m4-study-runner.md`, `docs/60-evidence/m4-study-runner.md`
- **Depends on:** 1–13
- **Verify:** `bash sim/tools/host_checks.sh && bash lambdas/checks.sh lambdas/expand lambdas/summary cli && bash infra/scripts/ci-local.sh`
- **Requirements:** all; AGENTS §12
