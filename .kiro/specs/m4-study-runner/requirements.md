# M4 Study runner: requirements

Stage 30 (scoped spec). Written from the approved full spec (doc rev 113, 3 Dec 2026), `AGENTS.md`, both steering files, and the merged M1 and M2 builds (PRs #6–#10). "FS › X" cites a full-spec section by name, and "FS silent" marks a requirement the full spec does not address; "aws.md › X" and "sumo.md › X" cite a steering section; "M1 …" and "M2 …" cite the merged module specs and completion reports.

Revised after the Kiro review of PR #11 (see "Changes after the review" at the end), again with Ahmad's decisions of 4 Dec 2026 (see "Ahmad's decisions"), and after the Kiro reviews of PRs #13 to #16, two of them of #16 (see the "Changes after the review" sections at the end).

## Scope

M4 turns a study spec into runs and a published result (FS › How a study runs; FS › Building it with Kiro agents, M4 row: "Expand Lambda, Distributed Map, Spot-then-on-demand child, publish, summary, alerts"). It delivers:

- the study spec model and its expansion into runs, in `simkit`, with the spec's JSON Schema;
- an `s3://` store for `simkit run`, so a Fargate task reads and writes the bucket (M2 OQ-3);
- the expand and summary Lambdas;
- the study-runner state machine (`workflows/study-runner.asl.json`) and its CDK `workflow` stack: roles, log groups, and the failure, zero-valid-runs and late-runs alerts;
- the `sim` command (`cli/`): start a study, show its status, re-run its failed variants.

**Done when** (FS module table): a repeated run changes nothing; a redrive and a duplicate start behave; every alarm fired once. All of these need AWS, so the build PR proves everything it can locally, and Ahmad runs the post-merge checks in design §13. "A repeated run changes nothing" is checked two ways there: starting the same study again creates nothing, and a twin study of the same runs under another id gives byte-identical tables (FS › Re-run rules).

## Depends on

- **M1** (merged, PR #9): the cluster with `FARGATE` capacity, plus `FARGATE_SPOT` while `fargateSpot` is true (it is `false` in `dev`); the session task definition and its roles; the bucket; the Glue database and its six tables; the Athena workgroup with its `athena-results/` location (M1 P1); the stage config and the CDK app.
- **M2** (merged, PRs #6–#10): `simkit run` (design §4.1), the store layout (§4.2), the world checks (§4.3), the run input and `variant_id` with its test vectors (§4.4), the run record (§8, one line since PR #10), exit codes (§11), the quality gate (§10.2) and the table schemas (§7).
- **Inputs in S3.** A study needs a network bundle (M3) and a cached world for each condition (M4b). Neither module has run, so M4's post-merge proof uses M2's golden network and worlds, uploaded by Ahmad (OQ-4).

## Used by

- **M4b:** the session study path: world resolution in expand, and the cut-boundary result in the summary.
- **M5a, M5b:** the expand step's place for personas, deliveries, closures and conditions; the baseline runs per condition (FS › Scenario conditions).
- **M6:** `viewer-data/<study_id>/summary.json` and its schema.
- **M7:** the render picks in `summary.json`, and the run path (the same image and task definition) it re-runs with trajectory output on.

## Not in this module

- Building worlds and cutting sessions (M4b); networks (M3); populations, personas, delivery scheduling, the scenario-condition library and the DBKL lorry-ban warning (M5a, M5b; FS module table, M5b row; OQ-18).
- Implementing personas, deliveries, closures or conditions other than `dry`: until M5b, M2 refuses them at run time (exit 2), and M4 passes them through (OQ-22).
- The render pipeline (M7): `workflows/render.asl.json`, trajectory clips.
- The viewer and its hosting (M6).
- Calibration and the scenario assistant (M8).
- Changing M1's stacks, beyond reading their constructs and these listed edits, which merging this spec approves:
  - config fields (`workflow`, `alerts`) in `lib/config.ts`, `config/dev.json` and the test fixture;
  - `SIMKIT_DEADLINE_S` on the session container in `compute-stack.ts`, so the next deploy registers a new session task definition revision (R3.5), with its assertion in `compute.test.ts`;
  - the workflow stack wired into `lib/app.ts`, and `app.test.ts`'s stack lists extended to it;
  - the one test allowance in OQ-21.
- Per-study write scoping for the task role (M1 docs/50, risk 3; OQ-20).
- Running anything in AWS from an agent's machine (CLAUDE.md). Ahmad runs the post-merge checks.

## Requirements

EARS keywords: **shall** (always), **When** (event), **While** (state), **Where** (optional feature), **If … then** (unwanted case).

### R1 Study spec

- **R1.1** `simkit` shall define the study spec as a pydantic model, and `simkit schema` shall export it as `scenarios/schema/study-spec.schema.json`. *FS › How a study runs, step 1 ("its JSON Schema"); sumo.md › Study spec ("one source of truth")*
- **R1.2** The model shall accept the full spec's example (`scenarios/studies/example-site01-night.yaml`) with `scenario.worlds` added (OQ-3). *FS › How a study runs (study spec example)*
- **R1.3** The study id shall be 1–64 characters of lowercase letters, digits and hyphens, starting with a letter or digit, as M2's run input requires, and shall not end in `-a` followed by digits, which names a study's later executions (R7.3, R7.6). *FS › How a study runs (`study_id: klv-site01-night-v1`); FS silent on the pattern; M2 design §4.4*
- **R1.4** Swept fields (gate, first departure, headway, closure `enabled`) shall accept a single value or a list; `conditions` and `seeds` shall be required. *FS › How a study runs (study spec example)*
- **R1.5** `scenario.worlds` shall name one world id for each condition in `conditions`, and no other. *FS › Scale (one world per region × condition × population × seed); M2 `bundles.py` (a run's world must have its condition); OQ-3*

### R2 Expansion

- **R2.1** When a spec is expanded, simkit shall produce one run per combination of condition, delivery parameters, closure settings and seed, in the form of M2's `RunInput`, with `variant_id` computed by M2's `ids.variant_id` and `scenario.world_id` taken from `scenario.worlds` for the run's condition. *FS › How a study runs, step 1; M2 design §4.4*
- **R2.2** The expansion shall add a no-delivery baseline run for every condition, closure setting and seed. *FS › How a study runs, step 1; FS › Scenario conditions ("every condition gets its own no-delivery baseline"); sumo.md › Study spec*
- **R2.3** If a spec would expand to more than 5,000 runs and does not set `allow_large: true`, then expansion shall refuse it, naming the count, before building any run. *FS › How a study runs, step 1; sumo.md › Study spec*
- **R2.4** The expansion shall be deterministic: the same spec gives the same `variants.jsonl` bytes, one compact JSON line per run, sorted by `variant_id`. *FS › Re-run rules ("A re-run writes the same keys with the same bytes"); AGENTS §4*
- **R2.5** If two runs of one study get the same `variant_id`, then expansion shall refuse the spec, naming both. *FS › Storage layout (one file per variant); AGENTS §4 (each run writes only its own keys)*
- **R2.6** Expansion shall set `render: false` on every run. M7's re-runs set it to true, and the run keeps its `variant_id`. *FS › How a study runs, step 5; M2 design §4.4 (render is excluded from the id)*

### R3 S3 store in simkit

- **R3.1** `simkit run --store s3://<bucket>` shall read and write the bucket with the same keys and the same write rules as the local store: writes only under `results/` and `runs/`, the run record last. *FS › How a study runs, step 3 ("upload outputs to fixed keys; write the run record last"); M2 design §4.2; M2 OQ-3*
- **R3.2** The S3 store shall take its Region from `AWS_REGION` and its credentials from the task role, and hold no account, Region or bucket literal. *FS › Architecture, Delivery row; AGENTS §10*
- **R3.3** If a key is absent, the S3 store shall report it as missing input; if access is denied, it shall report "access denied" for that key, with a different error class and message from "missing", so a permission fault is not mistaken for a missing input. Both exit 3 (input not readable). *FS silent; M2 design §11; M1 design §7*
- **R3.4** If a write fails after the store's retries, then `simkit run` shall exit 6. *FS silent; M2 design §11*
- **R3.5** When `simkit run` has a deadline of N seconds (`--deadline-s N`, or `SIMKIT_DEADLINE_S` without the flag), and N seconds pass after it starts before SUMO has exited, it shall stop SUMO (R3.6), write no table and no record, and exit 7 ("deadline"). Once SUMO has exited, the deadline shall no longer apply. *FS › How a study runs, step 2 (2-hour timeout); FS silent on how the task ends; Ahmad, 4 Dec 2026*
- **R3.6** When simkit stops SUMO, on SIGTERM or at its deadline, it shall send SUMO SIGTERM and, if SUMO has not exited within 20 seconds, SIGKILL. *FS silent; M2 design §11 (SIGTERM, exit 143); Kiro review of PR #13 (M2's runner waits with no limit)*

### R4 Expand step (Lambda)

- **R4.1** The expand Lambda shall read `studies/<study_id>/spec.yaml`, validate and expand it (R1, R2), and write `studies/<study_id>/variants.jsonl`. *FS › How a study runs, step 1; FS › Architecture › Storage layout*
- **R4.2** If the spec is invalid or too large, names a network bundle or site that is not in the bucket, or names a world that is missing, whose id, region, network, population or condition differ from what the runs need, or whose departure range does not cover the study window, then the expand step shall fail with a message that names the field or key, before any run starts. *FS › How a study runs, step 1; M2 design §4.3; AGENTS §11 rule 6*
- **R4.3** The expand Lambda shall return only counts and keys to the state machine, never the variants themselves. *FS › How a study runs, step 3 ("The task receives S3 pointers, not parameters"); AGENTS §4*

### R5 Running the variants

- **R5.1** The state machine shall run every line of its variant list in a Distributed Map with `STANDARD` child workflows, reading the items straight from S3 and writing the map's results list to S3. *FS › How a study runs, step 2 ("the results list goes to S3"); aws.md › Workflows*
- **R5.2** The map's `MaxConcurrency` shall be the smaller of the Fargate Spot and on-demand vCPU quotas divided by the session task's vCPU (the on-demand quota alone while `fargateSpot` is false), so one study's on-demand attempts fit the on-demand quota. The quota is account-wide, so other studies and other POCs can still use it up (OQ-19). It shall be capped by `workflow.maxConcurrency` when config sets it, and never be a literal. Its `ToleratedFailurePercentage` shall be set explicitly (5 in `dev`). *FS › How a study runs, step 2 (formula changed by P11); aws.md › Cost guards; OQ-19; Ahmad, 4 Dec 2026*
- **R5.3** Each child shall start the session task on `FARGATE_SPOT` with a 2-hour timeout. If ECS interrupted the Spot task (stop code `SpotInterruption`), the child shall start it on Spot again, at most twice, each time after a wait with exponential backoff and full jitter. Any other Spot failure, and a Spot timeout, shall go straight to one attempt on `FARGATE`. The session task definition shall give every task a deadline (R3.5) a margin below that timeout, so a task normally stops itself before the state times out. The state timeout is a backstop: when it fires, the on-demand attempt may start while the Spot task is still stopping. Both write the same tables with the same bytes, and their run records differ only in `timing`; a record that lands less than 5 s before the KPI query's submission, or after it is counted as late (R6.7, R9.3), and one that lands after the summary has listed the records counts as failed until `sim study publish` (design §4.1, §9). *FS › How a study runs, step 2; aws.md › Workflows; AGENTS §4; OQ-11; Ahmad, 4 Dec 2026 (P12)*
- **R5.4** While `fargateSpot` is `false` in config, each child shall start the task on `FARGATE` only. *FS › Malaysia first, step 3 ("If Spot is missing, the on-demand fallback runs everything"); M1 R5.2*
- **R5.5** The child shall pass the task only the study id and the variant id (as container command arguments), never the run's parameters. The run deadline comes from the task definition (R3.5), not from the child. *FS › How a study runs, step 3; AGENTS §4 (container overrides cap at 8,192 characters)*
- **R5.6** Every RunTask shall propagate the task definition's tags to the task. *FS › Security and guardrails (budgets filtered on the project tag); M1 design §14*

### R6 Publish

- **R6.1** When the map finishes, the state machine shall count the study's completed, valid, invalid and failed runs from its run records (`runs/study_id=<id>/`), over the study's full variant list (`studies/<id>/variants.jsonl`), whatever subset the execution ran, treating a missing record as a failed run. *FS › How a study runs (quality gate is report-only); FS › Re-run rules; M2 OQ-14 (failed runs write no record)*
- **R6.2** If the study's run records show more than one image digest, or any record with `run_config_source: override`, then publish shall refuse the study and name the cause. *FS › Re-run rules ("One study, one image digest"); M2 design §4.1*
- **R6.3** The state machine shall register the study's partition on each Glue table with a direct Step Functions SDK integration, not a Lambda, and registering again shall not fail. *FS › How a study runs, step 4; aws.md › Workflows; AGENTS §9 (unregistered partition returns zero rows)*
- **R6.4** The state machine shall run the KPI query in the project's Athena workgroup and wait for it (`.sync`), passing the study id as a query parameter (R6.8). *FS › How a study runs, step 4*
- **R6.5** The summary Lambda shall write `viewer-data/<study_id>/summary.json` with, per plan (a run's parameters without its seed, condition and world, so a plan spans every condition): each KPI's median and spread across seeds, the "cannot tell apart" flags, the counts of planned, valid, invalid, failed and late runs, and the render picks. Invalid runs shall be left out of every KPI and counted. A delivery run whose baseline is invalid or missing shall be left out of the extra delay only, and counted; its other KPIs still count. A study with no valid run, or no run record, shall still get a `summary.json`, with empty statistics. *FS › How a study runs (KPIs; quality gate); FS › Summary (worst case across scenarios); FS › Viewer › Data*
- **R6.6** The state machine shall put a `study.completed` event whose detail is `{"study_id", "execution", "status", "valid_runs", "invalid_runs", "failed_runs", "late_runs"}`, with numeric counts. *FS › How a study runs, step 6; FS › Architecture, Observability row (the zero-valid alarm reads it); FS silent on late runs (R9.3)*
- **R6.7** A run record written less than a margin before the KPI query's submission (design §5.2), or after it, shall be late: it shall be left out of that summary, together with its KPI row if the query returned one, and counted as late. If the KPI rows and the records that are not late do not name the same variants, one KPI row each, or a run's row count for a table is missing or differs from the count in its run record (zero for a table the record does not list), then the summary step shall fail, naming the run and the table. *FS silent; AGENTS §9 (an unregistered partition returns zero rows; Parquet output is experimental, check row counts); Kiro reviews of PRs #14, #15 and #16*
- **R6.8** The KPI query shall filter every table it reads on the study id, so runs of another study that share a `variant_id` never enter its rows. *FS › Storage layout (tables partitioned by `study_id`); FS silent on the query; Kiro review of PR #15*

### R7 Re-runs, redrive and duplicate starts

- **R7.1** `sim study start` shall start the state machine with execution name = study id; when that execution is still running with the same input, it shall report it instead of starting a second. It shall not upload a spec whose bytes equal the stored one, and shall upload a new spec with a conditional write, so a repeated start, or two starts at once, create no second object version. *FS › Architecture (start a study: "A repeated start returns the first run"); AGENTS §4*
- **R7.2** If a study's spec already exists in the bucket with different content, then `sim study start` shall refuse, saying a changed spec needs a new study id. *FS › Re-run rules ("new code means a new study id"); AGENTS §8 (inputs immutable)*
- **R7.3** `sim study rerun-failed <study_id>` shall start a new execution named `<study_id>-a<N>` (the next free N) that runs only the variants with no run record. When every variant has a record, it shall refuse and point to `sim study publish`, and while an execution of the study is running, it shall refuse. *FS › Re-run rules; AGENTS §4*
- **R7.4** The state machine shall have no top-level `Catch` that ends in a `Fail` state, so a failed execution can be redriven and re-runs only its children that did not succeed. *FS › Re-run rules; AGENTS §4*
- **R7.5** Running a study's runs again, under the same or another study id, shall give byte-identical result tables. Only the run records' `timing` and the fields that hold the study id (`study_id`, `variant.study_id`, `tables.<t>.key`) may differ. *FS › Re-run rules; M4 done-when; M2 design §8 (wall-clock values go to `timing`)*
- **R7.6** `sim study publish <study_id>` shall start a new execution named `<study_id>-a<N>` (the next free N) that runs no variant and repeats the audit, the partitions, the KPI query and the summary for the whole study. It shall refuse a study with no variant list, or with an execution still running. *FS › Re-run rules (execution names `<study_id>-a<N>`); FS silent on publishing again; Kiro review of PR #15 (a redrive re-reads the old query result)*
- **R7.7** If an execution's study id breaks R1.3, or its name does not fit its input (`<study_id>` for a start; `<study_id>-a<N>`, with N from 2 as the CLI numbers them, for a publish, or for a rerun whose variant list is `studies/<study_id>/variants-a<N>.jsonl`), then the state machine shall fail it before any run. *FS silent; AGENTS §4 (execution name = study id, then `-a2`, `-a3`; starting the same study twice must not create a second run); Kiro review of PR #16*

### R8 Workflow definition and stack

- **R8.1** The state machine definition shall live in `workflows/study-runner.asl.json` with `${placeholders}` resolved through `DefinitionSubstitutions`; no definition inline in TypeScript. *FS silent; aws.md › Workflows; AGENTS §5*
- **R8.2** Every Task state shall have `TimeoutSeconds` and a `Retry` with backoff and full jitter, and every Map shall set `MaxConcurrency`. *FS › Architecture, Orchestration row ("retries per run, caps concurrency"); AGENTS §4, §7*
- **R8.3** The state machine shall log at level `ERROR` to a `/aws/vendedlogs/states/` log group with the retention in config (14 days). *FS › Architecture, Observability row; aws.md › Workflows*
- **R8.4** The state machine role shall be able only to: run, track and stop this project's session tasks on its cluster with tags, pass the task and execution roles, keep the `.sync` event rules that Step Functions manages, start, track, stop and redrive its own child executions, invoke the two Lambdas, use its Athena workgroup and the result prefixes it reads and writes, read the Glue tables and create their partitions, read the study's variant lists, write the map results, put events, and deliver its logs. *FS › Security and guardrails (Step Functions role row); aws.md › IAM, widened by P13; M1 R2.3*
- **R8.5** Each Lambda role shall reach only the keys its Lambda reads and writes: expand reads `studies/*/spec.yaml`, `studies/*/variants.jsonl` and input and world manifests and writes `studies/*/variants.jsonl`; summary reads `runs/`, `studies/*/spec.yaml`, the study's variant lists and Athena results, and writes `viewer-data/`. *FS › Security and guardrails; aws.md › IAM; AGENTS §8*
- **R8.6** Every M4 resource shall carry the project tags, and every name M4 sets shall start with `sumo-sim-<stage>`, or `/sumo-sim/<stage>/` for log groups, except the state machine's log group, whose path aws.md fixes (OQ-21). M1's guardrail checks shall pass on the workflow stack. *FS › Architecture › Accounts; aws.md › CDK; M1 R2.1, R2.2, R9.1*

### R9 Alerts

- **R9.1** An EventBridge rule shall send this project's study-runner executions that end `FAILED`, `TIMED_OUT` or `ABORTED` to an SNS topic that emails the address in config, and match no other state machine in the account. *FS › Architecture, Observability row; aws.md › Workflows*
- **R9.2** A second rule shall send a `study.completed` event with zero valid runs and no late run to the same topic. *FS › Architecture, Observability row ("an alarm on a study with zero valid runs")*
- **R9.3** A third rule shall send a `study.completed` event with late runs (R6.7) to the same topic, naming the study and `sim study publish`. *FS silent; AGENTS §9 (silent failures: no error, wrong data; a summary that leaves runs out is one); Kiro review of PR #16*

### R10 The `sim` command

- **R10.1** The `sim` command shall provide `study start <spec.yaml>`, `study status <study_id>`, `study rerun-failed <study_id>` and `study publish <study_id>`, and shall validate a spec locally with simkit's model before uploading it. *FS › Architecture (start a study); FS › Re-run rules*
- **R10.2** The `sim` command shall take its stage, Region and resource names from `infra/config/<stage>.json` and the deployed stack outputs, never from literals. *FS silent; AGENTS §10*

### R11 Tests

- **R11.1** The ASL test shall load `study-runner.asl.json` and fail if:
  - a Task lacks `TimeoutSeconds` or a `Retry` with full jitter;
  - a Map lacks `MaxConcurrency`, or the Distributed Map lacks `ToleratedFailurePercentage`;
  - a top-level `Catch` ends in `Fail`;
  - the file holds an account id, a Region, or an ARN with an account in it.

  *FS › Pre-mortem ("Agent code passes its own tests…": a golden scenario and reviewed options); FS silent on ASL tests; AGENTS §7, §10*
- **R11.2** The Lambda and CLI tests shall use recorded inputs and stubbed AWS clients, and make no AWS call. *FS silent; AGENTS §7*
- **R11.3** The CDK tests shall cover the workflow stack: the state machine, its role statements, the Lambda roles, the log groups and the three rules, plus M1's guardrails. *FS silent; AGENTS §7*
- **R11.4** A test shall reproduce `scenarios/schema/variant-id-vectors.json` through `RunInput` and `ids.variant_id`, the path expansion uses (the vectors include a `render: true` case that expansion never produces), and expand the full spec's example into 480 delivery runs and 40 baselines. *FS › How a study runs (the example's counts); M2 design §4.4*

## Decisions (please confirm)

- **D1 One state machine, inline child.** `sumo-sim-<stage>-study-runner` holds the whole flow. Its Distributed Map's item processor is a `STANDARD` child defined inline (aws.md: "Child workflows of the Distributed Map are STANDARD"), so there is no second state machine to deploy and version.
- **D2 Expansion lives in simkit, the Lambda only calls it.** The spec model, the expansion and `variant_id` are simkit code, used by the CLI (local pre-check) and the expand Lambda, so the rules exist once. That needs pydantic in the Lambda (OQ-1).
- **D3 Audit before publish.** The summary Lambda has two actions: `audit` (counts, digests, overrides; R6.1, R6.2) right after the map, and `summarize` (R6.5) after the KPI query. Both always work on the whole study (`studies/<id>/variants.jsonl`), never on the subset an execution ran. A refusal ends in a `Fail` reached through a `Choice`, not a `Catch`: refusing a study is final, so a redrive should land there again.
- **D4 Partitions from each table's own storage descriptor.** For each of the six tables, a `glue:getTable` then a `glue:batchCreatePartition` whose storage descriptor is the table's with `Location` set to the study's prefix (JSONata). Re-registering reports `AlreadyExistsException` per partition, which the state machine accepts (R6.3; OQ-13).
- **D5 Map results to S3.** The map writes its results list to `studies/<study_id>/map-results/` (FS step 2; P6), and each child's output is `{}`. The run records stay the audit trail (AGENTS §9); the results list serves `sim study status`.
- **D6 Zero-valid-runs as an event rule.** The `study.completed` event carries the counts, so the "zero valid runs" alarm is an EventBridge rule on that event, not a CloudWatch metric (R9.2). The late-runs alarm is a third rule on the same event (R9.3).
- **D7 Worlds named per condition until M4b.** The study spec carries `scenario.worlds: {condition: world_id}`, and expand checks each world's manifest against the runs (R1.5, R4.2). M4b replaces this with the world-id hash and the cache lookup (OQ-3).
- **D8 Execution input.** `sim study start` passes `{"study_id": "..."}` only, and `Mode` sends it to Expand, which writes `studies/<study_id>/variants.jsonl` and returns its key. A re-run of failed variants writes `studies/<study_id>/variants-a<N>.jsonl` and passes its key, so expand is skipped (P6). Audit and summary still read the full list (D3). Publishing again passes `{"study_id": "...", "publish_only": true}`: no expand, no map (R7.6).

## Ahmad's decisions (4 Dec 2026)

Ahmad answered in the Claude Code session that built this spec. The Kiro review of PR #12 had pointed out that merging a spec is not a rule approval.

- **Rule proposals.** He approved every proposal in this file: P1–P8, plus P9–P11 below. Agents never edit `AGENTS.md`, `.kiro/steering/` or `docs/20-specs/` (AGENTS §2), so Ahmad applies the rule text himself; the exact text is in the description of the PR that adds this section. The build cites this approval wherever it relies on a proposal.
- **Spot timeout.** `simkit run --deadline-s` (R3.5, R5.3), so a Spot task stops itself before its on-demand attempt starts.
- **Concurrency.** The smaller of the two quotas (R5.2, P11).
- **The route.** These answers go into this spec before the build, so the build follows the spec with no deviation for them.
- **Record.** Ahmad merged this section in PR #13. The rule files keep their old text until he edits them; the build records in docs/50 which of them carry the approved text (tasks, start condition).
- **Spot retries (later the same day).** After the Kiro review of PR #13, Ahmad chose that only an interrupted Spot task is tried on Spot again. Every other Spot failure, the deadline (exit 7) included, goes straight to the one on-demand attempt (R5.3, P12).
- **The authoring agent's choices (later the same day).** After the Kiro review of PR #16, Ahmad approved OQ-23 (a)–(t) and OQ-24's default as the M4 design, and P13 below. For OQ-25 he chose to keep the OpenX SerDe for `runs` for now, and to switch only if R6.7's checks ever catch a misread. He merged this record in PR #16.
- **After the second Kiro review of PR #16 (the same day).** Ahmad approved OQ-26 (a)–(f) as the M4 design.
- **After the Kiro review of PR #17 (6 Dec 2026).** Ahmad approved OQ-27 (a)–(c) as the M4 design.
- **On ticket #85 (29 Dec 2026).** Ahmad answered the ticket's three questions on what the summary says about a delivery statistic and a plan's worst case: 1(b), 2(b) and 3(a). OQ-29 holds the questions and his words, and design §5.2 states the three rules. He made the decision in chat with Claude Code, which posted it for him on the ticket.

The first four bullets are the record as merged in PR #13. "Record" and "Spot retries" came with PR #14, "The authoring agent's choices" with PR #16, the OQ-26 bullet with PR #17, the OQ-27 bullet with the PR after #17, and the ticket #85 bullet with the spec PR of that ticket. Two later details are the authoring agent's, not Ahmad's: the deadline reaches the task through its task definition, not the command (OQ-23 (b)), and the stop is bounded (R3.6, OQ-23 (a)).

These approvals settle OQ-1 (a), OQ-2, OQ-3, OQ-5 (the `delivery.` naming only; the share-in-window default through OQ-23 (q)), OQ-11, OQ-19, OQ-21, OQ-23, OQ-24, OQ-26 and OQ-27, and set OQ-25's interim answer. The decision of 29 Dec 2026 answers OQ-29. The other open questions ship their defaults until answered.

## Open questions

| # | Question | Until answered |
| --- | --- | --- |
| OQ-1 | **How the Lambdas get simkit's models.** The expand Lambda needs pydantic and PyYAML (D2). AGENTS §3 says Lambdas use "standard library plus `boto3` where possible", and FS › Architecture calls the helpers "Small Python jobs; no container needed". Options:<br>(a) container-image Lambdas built from `lambdas/<name>/Dockerfile` on the AWS Lambda Python 3.12 base, installing simkit's models with pydantic and PyYAML, no SUMO;<br>(b) zip Lambdas with only the standard library, which would duplicate validation and expansion;<br>(c) expand as a Fargate task in the sim image, which departs from FS ("Lambda"). | Answered: (a), P2, approved by Ahmad on 4 Dec 2026. It keeps one source of truth, and the image builds at deploy time like M1's assets, so synthesis needs no network. |
| OQ-2 | **boto3 in simkit.** The S3 store (R3) needs boto3 in the sim image. AGENTS §3 lists boto3 for Lambdas. M2 OQ-3 suggested M4 adds the store, with M2's P3. | Answered: added to simkit and the image lock, P1, approved by Ahmad on 4 Dec 2026. |
| OQ-3 | **Worlds before M4b.** FS: `world_id` = hash of network, population, condition, seed, SUMO version and image digest, one world per region × condition × population × seed. The image digest is known only after the image is pushed, no world exists yet, and FS does not say which world seed a session seed uses. M2 checks a world's condition against the run but not its seed. | Answered: the spec names one world per condition (`scenario.worlds`, D7), P3, approved by Ahmad on 4 Dec 2026. Every seed of a condition uses that world. M4b replaces it. |
| OQ-4 | **Inputs for the post-merge proof.** Upload M2's golden network (`inputs/net/golden/v1/`) and worlds (`worlds/golden-w1/`, `worlds/golden-w1-overload/`) to the dev bucket, and run small golden studies? | Yes, with a script for Ahmad (design §13). The studies have no deliveries, so M2's hooks run them. |
| OQ-5 | **Delivery KPIs.** Travel time origin→gate, waiting before the gate, share inside the window (FS › KPIs) need delivery vehicles told apart from background traffic, and their origin and gate. M5b schedules them. | Answered by Ahmad on 4 Dec 2026 (P4): vehicles whose `vtype` starts with `delivery.` are deliveries, and the KPI query computes their KPIs; until M5b they are null. Added later as a default, not yet answered: the share inside the window needs M5b's schedule, so `summary.json` lists it under `not_computed` until then (OQ-23 (q)). |
| OQ-6 | **Spread and "cannot tell apart".** FS: "When that spread is wider than the gap between two variants, the summary says they cannot be told apart." Which spread (min–max, interquartile, standard deviation) and which gap? | Spread = min to max across seeds. Two plans cannot be told apart on a KPI when the gap between their medians is not larger than the wider of their two spreads. Marked as a starting rule. |
| OQ-7 | **"Whether that queue reaches the nearest junction".** Needs each gate approach's length to its upstream junction, which no bundle carries yet (M3 gates hold lanes and positions only). | Not computed; the field is null with a reason. |
| OQ-8 | **Extra delay to background traffic.** FS: "extra delay to background traffic against the no-delivery baseline". | Sum of `time_loss + depart_delay` over non-delivery `tripinfo` rows, minus the same sum in the baseline run with the same condition, closures and seed. `depart_delay` counts vehicles held before entering; SUMO 1.28's `time_loss` leaves it out, so nothing is counted twice (design §14). Vehicles that never entered are not in `tripinfo`, a vehicle still driving at the end has its `time_loss` cut off there, and teleported vehicles skip part of their jam. So when a run has, against its baseline, more background vehicles waiting to enter, more background vehicles still driving at the end, or more teleports, its extra delay is marked a lower bound. The flag is a sign, not a guarantee: equal counts can hide a longer hold. Background vehicles waiting = `vehicles_waiting` − ((deliveries departing at or before the run's last step) − `delivery_trips`, null read as 0), so the run's own lorries still waiting to enter do not count, and a negative value fails the summary. The departures and the last step are in SUMO seconds: `first_departure` from HH:MM, `headway_min` × 60, and the record's `sumo.end_s` minus its step length (design §5.2, OQ-27). M5b, whose delivery runs are the first to have an extra delay, confirms that count and revisits the flag (design §5.2). An extra-delay statistic is a lower bound when any run in it is; the delivery statistics have their own rule (OQ-29). Until M5b every row counts as background. When that baseline is invalid or missing, only the run's extra delay is null: it is left out of the extra-delay statistics and counted as `no_baseline`, and its other KPIs still count (R6.5). |
| OQ-9 | **Render picks.** `render: {best: 2, worst: 2}`: best and worst by which KPI? | By the plan's worst-case extra delay (OQ-8) across conditions, valid runs only, delivery plans only; ties broken by plan id. A plan whose worst case is a lower bound is never picked as best, since its true delay may be higher; an unflagged plan can still understate (OQ-8). The counts come from `spec.yaml`. M7 consumes the picks. Since Ahmad's decision of 29 Dec 2026 (OQ-29, 2(b)), a plan with a condition that has no extra delay has a null worst case; how it is picked is OQ-31. |
| OQ-10 | **Alert email.** | `budget.email` from config, through a new `alerts.email` that defaults to it. |
| OQ-11 | **What "Spot still fails" covers.** FS: two Spot retries, then once on-demand. Two cases are open:<br>(1) A run that fails deterministically (exit 1, 2, 3, 5; M2 §11) fails again on every attempt, and Step Functions' `Retry` cannot tell exit codes apart. Each attempt starts a task and pulls the 351,597,079-byte image (M2 docs/50); the time and cost per attempt are not measured.<br>(2) A run that hits the 2-hour timeout would take 2 more hours per retry. | Answered (P12, Ahmad, 4 Dec 2026). Only a Spot interruption is retried on Spot, at most twice. Every other Spot failure, including a deterministic failure, the deadline (exit 7) and a timeout, gets the one on-demand attempt and no Spot retry. A deterministic failure now costs 2 attempts, not 4. The post-merge redrive check records the time per failed attempt. |
| OQ-12 | (Withdrawn after the review: the map now writes its results to S3, as FS says; D5.) | — |
| OQ-13 | **Partitions without a crawler.** Two points are not confirmed without AWS: whether Athena reads partitions created by `BatchCreatePartition` with the table's storage descriptor copied (D4), and whether registering again reports `AlreadyExistsException` per partition. | D4. The first study confirms both. The fallback is `ALTER TABLE … ADD PARTITION` through Athena (`.sync`), still no Lambda. |
| OQ-14 | **Changing a spec.** Is "a changed spec needs a new study id" (R7.2) right, including for typo fixes before any run started? | Yes: any change needs a new id. |
| OQ-15 | **Lambda container images and Distributed Map in ap-southeast-5.** Both are likely; neither is confirmed (FS › Malaysia first). | The first deploy confirms them. |
| OQ-16 | **What "valid" counts in the alarm.** A study whose runs all completed but all failed the quality gate has zero valid runs. Alarm then too? | Yes: zero valid runs alarms, whatever the cause. |
| OQ-17 | **Which seeds.** FS writes `seeds: 10` but does not say which values. The values matter: a seed is part of `variant_id` and of every run's result. | `seeds: N` means seeds 1 to N (M2's golden run uses seed 1); a list gives the seeds exactly. |
| OQ-18 | **The DBKL lorry-ban warning.** sumo.md › Study spec lists it with the study spec rules, but FS's module table gives it to M5b ("the ban warning has a test"), and it needs fleet masses that only M5b defines. | M5b; M4 leaves it out (Not in this module). |
| OQ-19 | **A concurrency ceiling in a shared account.** The Fargate quota is account-wide, and other POCs share testing-pmo. With `dev`'s 200 vCPU, one study could use all of it. | Answered: `workflow.maxConcurrency` in config caps R5.2's figure (P9, approved by Ahmad on 4 Dec 2026); `null` (the default) means no cap. Ahmad sets it if other POCs need headroom. |
| OQ-20 | **Overwrites across studies.** M1's task role may write any `results/`, `runs/` and `worlds/` key (aws.md › IAM), so IAM cannot stop a run from overwriting another study's keys (M1 docs/50, risk 3). | Unchanged in M4. simkit writes only its own keys (AGENTS §4), and the S3 store keeps M2's prefix check. Per-study scoping is a question for M4b. |
| OQ-21 | **The state machine's log group name.** aws.md › Workflows requires a `/aws/vendedlogs/states/` log group, while aws.md › CDK and M1's `app.test.ts` require names that start with the project prefix. The two rules conflict for this one resource. | Answered (P8, P10, approved by Ahmad on 4 Dec 2026): name it `/aws/vendedlogs/states/sumo-sim-<stage>-study-runner`. Extend M1's prefix test to accept exactly that AWS-required path in front of the prefix, and nothing else (P8). Merging this spec approves that test change; without it, the build stops and asks. The Lambda log groups are `/sumo-sim/<stage>/lambda/<name>`, which already pass. |
| OQ-22 | **Features with no implementation yet.** Personas, deliveries, enabled closures and conditions other than `dry` pass expand, then fail at run time (exit 2) until M5b. Each such run costs task starts (OQ-11). Should expand refuse them early instead? | No. Expand refuses spec errors only (R4.2), and leaves feature support to the run (M2's hooks), so M5b can add features without touching expand. The redrive check (design §13) relies on run-time failures. |
| OQ-23 | **Choices made while fixing the reviews of PRs #13, #14 and #15.** FS and the rules do not settle these, and no one has answered them:<br>(a) the grace between SIGTERM and SIGKILL when simkit stops SUMO (R3.6);<br>(b) the run deadline comes from the session task definition (`SIMKIT_DEADLINE_S`), not from the child (R3.5, R5.5);<br>(c) the spec upload is a conditional write, retried up to 3 times on `409` (R7.1);<br>(d) `childTimeoutSeconds` is at least 120, so a valid margin always exists (design §8);<br>(e) `summary.json` labels are an enum in the schema (design §7.3);<br>(f) the KPI query starts from `runs` and counts each table's rows per run (R6.7);<br>(g) the Spot state catches every error it can (`States.ALL`), so any Spot failure reaches on-demand (R5.3);<br>(h) `sim study publish`, with `-a<N>` execution names, publishes a study again (R7.6);<br>(i) the KPI query binds the study id to one `?` per table reference (R6.8);<br>(j) the summary counts the run records it reads itself, not the audit's, so a record that lands after the audit is counted (R6.7);<br>(k) the Spot path is tested locally with the `jsonata` package, a new dev dependency of `infra/` (design §12);<br>(l) a plan leaves out the condition and its world, so it spans conditions (design §3);<br>(m) a study id may not end in `-a<N>` (R1.3);<br>(n) baseline runs form their own plans, never picked for rendering (design §5.2, §7.3);<br>(o) a root `.dockerignore` gives the Lambda images the same build context locally and in CDK (design §5);<br>(p) a delivery run with no valid baseline loses only its extra delay, and its other KPIs count (R6.5);<br>(q) the share of deliveries inside the window is listed as not computed until M5b (OQ-5);<br>(r) `lower_bound` counts background waiting and teleports against the baseline, and bars a plan from the best picks (OQ-8, OQ-9);<br>(s) a record written after the KPI query started is counted as late, not as a failure (R6.7);<br>(t) an execution input whose `publish_only` is not the boolean `true`, or whose study id does not match M2's pattern, fails at `Mode` (design §6). | Answered: approved by Ahmad on 4 Dec 2026, after the Kiro review of PR #16, as written. (a) is 20 s: under ECS's default container stop timeout of 30 s (design §14), a process-stop setting, not traffic data. |
| OQ-24 | **Near-miss conflicts as a KPI.** FS › KPIs lists "near-miss conflicts below the TTC threshold". sumo.md › Outputs leaves open which vehicles carry the SSM device and which thresholds apply (M2 OQ-16). | Answered: approved by Ahmad on 4 Dec 2026 (OQ-23 approval). Not computed; `summary.json` lists it under `not_computed` until the thresholds are set; the `conflicts` table is still registered and counted (R6.7). |
| OQ-25 | **The SerDe of M1's `runs` table.** M1 reads run records with the OpenX JSON SerDe (M1 docs/50). Athena's page on that SerDe warns that it can return extra or missing rows, or nulls not in the data, and suggests the Hive JSON SerDe (`org.apache.hive.hcatalog.data.JsonSerDe`). Switch? | Ahmad, 4 Dec 2026: keep OpenX for now; M4 builds against it, and R6.7's checks fail the summary on any misread (design §11). Switch to the Hive JSON SerDe in a small M1 fix PR if those checks ever fire. Stays open until then. |
| OQ-26 | **Choices made while fixing the second Kiro review of PR #16, and two reviews of the whole spec after it.** FS and the rules do not settle these; the authoring agent chose them:<br>(a) a record is late unless written at least 5 s before the KPI query's submission; a late record's KPI row is dropped with it, a late baseline makes its delivery runs `no_baseline`, and `late` is counted per plan (R6.5, R6.7, design §5.2, §7.3);<br>(b) `Mode` refuses a study id ending in `-a<N>`, and an execution whose name does not fit its input, a rerun's list included; a hand-made rerun that overlaps a running execution is still stopped only by the CLI (R7.7, design §6);<br>(c) `lower_bound` also counts background vehicles still driving at the end, and is a sign, not a guarantee; M5b revisits it (OQ-8, design §5.2);<br>(d) background waiting counts deliveries due by the end − 1 s, reads a null `delivery_trips` as 0, and fails the summary when negative (OQ-8, design §5.2);<br>(e) late runs go into the event (`late_runs`) and, through a third rule, to the alert email, and the zero-valid rule waits until no run is late; `sim study status` shows late runs and records newer than the summary, and a post-merge step fires the late-runs rule once with a test event (R6.6, R9.2, R9.3, design §8, §9, §13);<br>(f) `jsonata.test.ts` pins `jsonata` 2.0.6, the version Step Functions implements (design §12, §14).<br>A note on OQ-23, whose approved text stays as merged: its question was written before Ahmad answered it, and its items (q)–(t) came from the first review of PR #16. Its (s) says "after the KPI query started"; (a) above makes that "less than 5 s before the query's submission, or after it". | Answered: approved by Ahmad on 4 Dec 2026, after the second Kiro review of PR #16, as written. |
| OQ-27 | **Choices made while fixing the Kiro review of PR #17.** FS and the rules do not settle these; the authoring agent chose them:<br>(a) the deliveries due are counted in SUMO seconds: `first_departure` through M2's `timewin.hhmm_to_seconds` (plus 86,400 s when earlier than the window's start), `headway_min` × 60 s, due at or before the record's `sumo.end_s` minus the step length from its `sumo.options` (1 s when unset). OQ-26 (d)'s "end − 1 s" assumed SUMO's default step; this states it in general (design §5.2);<br>(b) `summarize` fails a study whose run record does not show `tripinfo-output.write-unfinished` as `"true"`, since `background_unfinished` would read 0 with no error (design §5.2);<br>(c) `Mode` accepts `-a<N>` names only with N from 2 and no leading zero, as the CLI numbers them (R7.7, design §6). | Answered: approved by Ahmad on 6 Dec 2026, after the Kiro review of PR #17, as written. |
| OQ-28 | **Choices made while checking this spec against M2's code before the build.** FS and the rules do not settle these; the authoring agent chose them:<br>(a) the 86,400 s that OQ-27 (a) adds to an early `first_departure` applies only when the window crosses midnight, as `timewin.window_to_sumo` does for the window's end;<br>(b) a delivery is due only when `sumo.begin_s` ≤ its departure ≤ `sumo.end_s` − the step length, because SUMO drops departures before `begin` with no warning (M2 docs/50);<br>(c) how SUMO treats a departure between two steps is left for M5b to check, before it relies on a `headway_min` that is not whole seconds;<br>(d) the summary tests start from one committed record of the golden run, changed field by field in code and re-validated with `RunRecord`, so they use M2's real option keys.<br>A note on OQ-27, whose approved text stays as written: (a) and (b) above refine its (a), and its (b) names the option without the `--` prefix that M2's record uses (design §5.2). | Until answered: these defaults. |
| OQ-29 | **What the summary says about a delivery statistic and a plan's worst case (ticket #85, written 28 Dec 2026).** The built summary did three things that this spec did not state. The ticket's questions, in short:<br>(1) A delivery statistic can rest on fewer lorries, or fewer runs, than the summary shows. A valid run in which no lorry reached `tripinfo` is left out of it, while `seeds` counts the run; a lorry still driving at the run's end counts with its duration so far; and the statistic is never marked `lower_bound`. Options: (a) leave it; (b) "Mark the statistic `lower_bound: true` when a run in it, or a valid run left out of it, has a delivery that is due and not finished in `tripinfo`"; (c) say how many runs each delivery statistic rests on, as a count in `summary.json`.<br>(2) The worst case skips a condition that has no value. Options: (a) leave it; (b) "The worst case is null when a condition of the plan has no value for that KPI", and "`worst_case` of `extra_delay_s` changes with it unless you say otherwise".<br>(3) Two conditions with the same median: the worst case names the first in sorted order, and no sentence of this spec said which. Options: (a) "Keep it, and write it into design §5.2"; (b) another rule.<br>Notes on OQ-23, OQ-26 and OQ-27, whose approved texts stay as written: the `lower_bound` of OQ-23 (r) and OQ-26 (c) is the extra delay's, and a delivery statistic's `lower_bound` (1(b)) compares nothing with a baseline and bars no plan from the best picks; 1(b) uses the count of deliveries due of OQ-27 (a), as OQ-28 (a) and (b) refine it, unchanged; OQ-23 (l) and (n) are unchanged. | Answered by Ahmad on 29 Dec 2026, on ticket #85: "**Decision: 1(b), 2(b), 3(a).**"<br>"1. **(b)** Mark a delivery statistic `lower_bound: true` when it rests on missing or unfinished lorries, as the ticket's option (b) describes. No new count in the summary."<br>"2. **(b)** The worst case is null when a condition of the plan has no value for that KPI."<br>"3. **(a)** On a tie, keep the first in sorted order, and write that into design §5.2."<br>Design §5.2 states each rule once. 2(b) covers every KPI of the summary, `extra_delay_s` too: the option's words say so, and the decision makes no exception (a note by Claude Code on the ticket, not Ahmad's words). Task 15 builds 1(b) and 2(b), after this revision is merged; 3(a) changes no code. What the answers do not settle is in OQ-30 and OQ-31; a choice that came with the query's new column is in OQ-32. |
| OQ-30 | **A delivery statistic with no value at all (OQ-29, 1(b)).** When no valid run of a plan under a condition has a delivery value, the statistic is null (`not computed until M5b`; M5b's OQ-19 keeps that wording). Option (b) names "a valid run left out of it", and the decision speaks of a statistic that "rests on missing or unfinished lorries". Neither says in so many words whether a null statistic carries the mark when a valid run left out of it has a delivery that is due and not finished in `tripinfo`. Options:<br>(a) a null delivery statistic is never marked: its `lower_bound` stays `false`;<br>(b) it is marked `lower_bound: true` when a valid run left out of it has such a delivery.<br>Under either, the plan's worst case on that KPI is null (2(b)), and the statistic carries its `null_reason`. | Until answered: what the summary does today, which is (a). A null delivery statistic has `lower_bound: false`, whatever its runs' deliveries (design §5.2; task 15 keeps it). |
| OQ-31 | **Render picks for a plan whose worst-case extra delay is null (OQ-29, 2(b)).** The picks go by "the plan's worst-case extra delay (OQ-8) across conditions" (OQ-9). Under 2(b), a delivery plan with a condition that has no extra delay has a null worst case. Neither the decision nor OQ-9 says how such a plan is picked. Options:<br>(a) as the summary does today: the plan is ranked by the highest extra-delay median among its conditions that have one; it is never picked as best, and it can be picked as worst;<br>(b) the plan is not picked at all, as best or as worst. | Until answered: what the summary does today, which is (a). A delivery plan with no extra-delay median under any condition is not picked, also as today. Task 15 keeps the picks as they are when it builds 2(b) (design §5.2). |
| OQ-32 | **A KPI row with no `delivery_unfinished` column (OQ-29, 1(b)).** Task 15 adds the column to the KPI query. The query's text is part of the state machine's definition (`${KpiQuery}`, design §6), and the definition names the summary Lambda by an ARN with no version (`${SummaryFunction}`), so a call reaches the Lambda as it is deployed. An execution that keeps an older definition would therefore hand the Lambda of task 15 rows from the query before it: an execution that started before the deploy of task 15 and is still running at the deploy, or one that started before it and is redriven after it. `kpi_rows` builds each row from the query's own column list, so such a row has no `delivery_unfinished` key. Whether Step Functions keeps a running or a redriven execution on the definition it started with was not opened in AWS's documentation in this revision; task 15 confirms it. One case does not turn on that: by design §10, a redrive of an execution that failed at `Summarize` reads its old query result again. What does the summary do with a KPI row that has no such column? Options:<br>(a) `summarize` fails, naming the run and the column, and `sim study publish` starts a new execution, which runs the current query;<br>(b) the count reads as 0, as `_per_run` reads an absent count column today (`_number(...) or 0.0`): the summary is written, and a lorry still driving at the run's end does not mark the delivery statistic, with no error. | Until answered: (a). This is the authoring agent's choice, made after the review inside this revision found the gap, and in line with OQ-27 (b). Unlike OQ-30 and OQ-31, this row cannot take what the summary does today as its default: the column is new, so today's summary does not read it. (b) would let the unmarked lorry pass with no error (AGENTS §9). Design §5.2 states the check, and task 15 builds it. |

## Proposed changes to the full spec or rules

- **P1** AGENTS §3: `simkit` may depend on `boto3` for its S3 store (OQ-2; carries M2's P3).
- **P2** AGENTS §3, aws.md and FS › Architecture (Helpers row, "no container needed"): a Lambda that needs simkit's models runs as a container image built from the repository, so the study spec has one source of truth (OQ-1).
- **P3** FS › How a study runs, step 1 and sumo.md › Study spec: until M4b, a study names one world per condition (OQ-3, D7).
- **P4** sumo.md › Vehicles and personas (for M5b): delivery vehicle types are named `delivery.<fleet>`, so the KPI query can tell them apart (OQ-5).
- **P5** aws.md › Cost guards: "`MaxConcurrency` of every Map is derived from the Fargate vCPU quota" becomes "of every Map that starts tasks". The partition-registration Map (design §6) starts no task, and runs with `MaxConcurrency` 1.
- **P6** FS › Architecture › Storage layout and AGENTS §8: add `studies/<study_id>/variants-a<N>.jsonl` (the variant list of a re-run execution; D8, R7.3) and `studies/<study_id>/map-results/` (the map's results list; D5, R5.1).
- **P7** AGENTS §3: the `sim` command may use `boto3`, since it starts executions and uploads specs (R10).
- **P8** aws.md › CDK: a name may begin with a path that AWS requires (`/aws/vendedlogs/states/`) before the project prefix. M1's `app.test.ts` accepts that one path (OQ-21).
- **P9** aws.md › Cost guards: a stage may cap `MaxConcurrency` in config (`workflow.maxConcurrency`) below the quota-derived figure, because the account's Fargate quota is shared with other POCs (OQ-19).
- **P10** aws.md › CDK: a log group's name may start with `/sumo-sim/<stage>/` (the prefix after CloudWatch's leading slash) (R8.6).
- **P11** FS › How a study runs, step 2: `MaxConcurrency` = min(Spot vCPU quota, on-demand vCPU quota) ÷ task vCPU while Spot is on, so one study's on-demand attempts fit the on-demand quota (R5.2).
- **P12** FS › How a study runs, step 2 and aws.md › Workflows ("two retries … then one attempt on FARGATE"): the two Spot retries are for Spot interruptions only. Any other Spot failure, a run's own error, its deadline, a failed start, and a Spot timeout, goes straight to the one on-demand attempt (R5.3, OQ-11).

- **P13** aws.md › IAM, state machine role: besides the task definitions, `iam:PassRole`, the two Lambdas, Athena on its workgroup and Glue partitions, the role also manages its own Distributed Map child executions (start, describe, stop, redrive), the `.sync` event rule Step Functions manages for ECS, and log delivery to its log group. It also puts events on the default bus, reads the study's variant lists, writes the map results, and reads and writes Athena's result prefix (R8.4, design §8).

All of P1–P13 were approved by Ahmad on 4 Dec 2026 ("Ahmad's decisions"). The rule files do not carry their text yet; the build records which ones do (tasks, start condition).

- **P14** FS › Scenario conditions ("The summary names the scenario that breaks each plan"): add that a plan's worst case on a KPI is null, and names no scenario, when one of the plan's scenarios has no value for that KPI; the summary then shows which scenario has none, by the reason on its null statistic. This follows Ahmad's decision 2(b) of 29 Dec 2026 on ticket #85 (OQ-29), for which the sentence's "each plan" leaves no room.

P14 came with the revision for ticket #85. Ahmad has not approved it.

## Changes after the review

The Kiro review of PR #11 found errors in the merged spec. This revision:
- **Worlds:** names one world per condition (R1.5, D7), because M2 refuses a world whose condition differs from the run's.
- **Whole-study audit:** the audit and summary always use the whole study (R6.1, D3), so a re-run of failed variants cannot skew `summary.json`.
- **Map results:** the map writes its results list to S3, as FS step 2 says (R5.1, D5).
- **Spot timeout:** a timed-out Spot run gets the one on-demand attempt (R5.3).
- **`MaxConcurrency`:** uses FS's formula, plus an optional ceiling (R5.2, OQ-19). Superseded by P11: the smaller of the two quotas.
- **`--all` dropped:** "a repeated run changes nothing" is now checked by a twin study and a duplicate start (R7.5).
- **Spec errors fail early:** expand refuses them before building runs, including oversized specs (R2.3, R4.2).
- **Log group names:** settled (R8.6, OQ-21, P8).
- **Store errors:** "access denied" is told apart from "missing" (R3.3).
- **Undefined extra delay:** a run whose baseline is invalid or missing is left out of the KPIs (R6.5, OQ-8).
- **Citations:** every requirement now cites a full-spec section or says "FS silent".
- **Proposals:** P7 (boto3 in the CLI) and P8 (the log group path) are added.

## Changes after the review of PR #13

The Kiro review of PR #13 found errors in the merged spec. This revision:
- **The deadline comes from the task definition:** the session container's `SIMKIT_DEADLINE_S`, not a command argument, so the task still receives only the two ids (R3.5, R5.5, AGENTS §4).
- **A bounded stop:** M2's runner waits for SUMO with no limit. simkit now sends SIGTERM, then SIGKILL after 20 s (R3.6).
- **The deadline covers SUMO only:** once SUMO has exited, the uploads go ahead, so a finished simulation is not thrown away for a late upload (R3.5).
- **Tables without a record:** the KPI query takes its rows from `runs`, so tables left by a run stopped during its uploads never reach the KPIs (design §7.2).
- **Spot retries:** only an interrupted Spot task is tried on Spot again; the deadline and every other failure go straight to on-demand (R5.3, OQ-11, P12).
- **Overstated guarantees:** the on-demand quota fits one study, not the shared account (R5.2, P11). The state timeout can still let the on-demand attempt start while the Spot task stops (R5.3).
- **Stale text:** the `workflow.test.ts` row now asserts P11's formula; "uses FS's formula" is marked superseded.
- **Config range:** `childTimeoutSeconds` starts at 120, so a valid margin always exists.
- **Two starts at once:** the spec upload is a conditional write (R7.1).
- **`summary.json` labels:** an enum in the schema (design §7.3).

## Changes after the review of PR #14

The Kiro review of PR #14 found these errors in the merged spec. This revision:
- **Every Spot error reaches on-demand:** the Spot state catches `States.ALL`. Before, `ECS.ServerException` after its retries, or any unlisted error, failed the child with no on-demand attempt (R5.3, design §6). Only `RunOnDemand` can now fail a child, so a redrive never reads an unset `spotAttempt` (since replaced by `spot_attempt` in the child's state data; see the review of PR #16).
- **Overlapping attempts:** the two tasks write the same table bytes, but their run records differ in `timing`, and the last one written stays. The spec no longer says "the same bytes" for records (R5.3, design §4.1).
- **A missing partition no longer hides as NULL:** the KPI query counts each table's rows per run, and `summarize` fails when a count differs from the run record's (R6.7, design §7.2).
- **`409` on the spec upload:** retried up to 3 times; then the CLI stops with a message (design §9).
- **Unasked choices:** the grace period and the other choices made to fix the reviews are listed as OQ-23, with their defaults.
- **Notes:** the deadline applies to M7's renders too, and an ad-hoc Athena query that does not join `runs` can see tables without a record (design §4.1).

## Changes after the review of PR #15

The Kiro review of PR #15 found these errors in the merged spec. This revision:
- **Studies mixed in the KPI query:** every table reference is filtered on the study id, bound to one `?` each (R6.8). Without it, the twin study, which shares every variant id, would have doubled its row counts.
- **A redrive could not clear a publish failure:** it re-reads the old query result. `sim study publish` starts a publish-only execution, `<id>-a<N>`, after the fix (R7.6, D8). It also publishes a study whose last execution failed at the map; the redrive check now uses it (design §13 step 6).
- **NULL counts:** each `rows_<table>` is `coalesce(count(*), 0)`, and a NULL count fails the summary (R6.7).
- **Rows and records:** the summary counts the records it reads itself and needs exactly one KPI row per record, so a record that lands after the audit is counted, not half-counted (R6.7).
- **The Spot path never ran in `dev`:** `jsonata.test.ts` evaluates the template's expressions locally, and a post-merge check runs the first study with Spot on (design §12, §13 step 8).
- **Overstated claims:** `States.ALL` does not catch `States.Runtime` or `States.DataLimitExceeded`. The row count cannot catch wrong values. Byte-identical tables across hosts rest on §13 step 5.
- **Citations and records:** R6.7 cites "FS silent". The Ahmad's-decisions line no longer says how the task gets its deadline, which was the authoring agent's choice (OQ-23 (b)), not his. OQ-23 lists the new choices.

A full re-review of the spec before this revision went to a PR also found, and this revision fixes:
- **Starts skipped Expand:** D8 gave a start a `variants_key`, which `Mode` sends straight to the map. A start now passes `{"study_id"}` only (D8, design §9).
- **Data flow between states:** each top-level state's arguments and outputs are now specified, and every state takes the study id from the execution context (design §6).
- **Plans and conditions:** `plan_id` leaves out the condition and its world, so the worst case across conditions exists (R6.5, design §3).
- **Render counts:** the summary reads them from `spec.yaml`, and its role may (R8.5).
- **Roles:** expand may read `variants.jsonl`; the Athena, Glue and child-execution statements match what the integrations call (R8.4, design §8).
- **The event:** its detail is defined, and tests tie it to the zero-valid rule (R6.6).
- **Empty studies:** a study with no valid run still gets `summary.json`, so step 7's alert is the zero-valid one (R6.5).
- **Extra delay:** it counts `depart_delay`, and is marked a lower bound when vehicles never entered (OQ-8).
- **Names:** study ids cannot end in `-a<N>` (R1.3); `rerun-failed` refuses while an execution runs (R7.3).
- **Expand's checks:** the world id and its departure range, and a missing key reported as missing under the role's 403 (R4.2, design §5.1).
- **The post-merge checks:** the redrive study's aborted runs, the twin study's record fields and the golden seeds' validity are restated (design §13).
- **Smaller fixes:** column names, the Lambda packages and lock, the EventBridge and RunTask retries, config validation, and citations. OQ-24 covers the near-miss KPI.
- **Summary contract:** per plan and condition, `summary.json` counts planned, valid, invalid, failed and `no_baseline` runs, and each null statistic says why (design §7.3). R6.5, OQ-8 and design §5.2 state one rule for a run with no valid baseline.
- **Build context:** a root `.dockerignore` makes the local Lambda builds match the CDK assets (design §5).

## Changes after the review of PR #16

The Kiro review of PR #16, and checks run before the push (design §14), found these. This revision:
- **The decision record:** the "Spot timeout" bullet is back to its text as merged in PR #13; the details that were the authoring agent's are said so outside it. OQ-5 separates the approved naming (P4) from a later default.
- **Late records:** a record written after the KPI query started is counted as late and left out, instead of failing the summary; `sim study publish` picks it up (R6.7, design §5.2).
- **`lower_bound`:** counts only background vehicles waiting, so a run's own lorries do not trigger it, and also teleports; a lower-bound plan is never picked as best (OQ-8, OQ-9).
- **`publish_only`:** an input whose value is not the boolean `true` fails at `Mode` instead of re-running the study (design §6).
- **The KPI parameters:** the `$map` is wrapped in `[ ]`. A local check showed that a one-element `$map` returns a single string, not a list (design §6, §14).
- **Verification:** design §14 records what was checked before the build, by local runs in the image, by evaluating the JSONata, and against the AWS documentation.
- **Task 13:** its verification is a command (`sim/tools/check_golden_m4.sh`).
- **Expand:** also checks the network manifest's region and version, as M2 does.
- **OQ-23 (q)–(t):** the new defaults are listed for Ahmad to answer.
- **Checked against the AWS documentation:**
  - `athena:GetDataCatalog` is dropped (needed only for external catalogs).
  - `Mode` validates the study id, because Athena parses parameter values as SQL.
  - The zero-valid rule uses EventBridge's numeric matcher.
  - The Spot attempt count lives in the child's state data, since a redrive resumes a child at its failed state, and the stop-code match accepts either key case.
  - `AmazonECS.Unknown`, `Lambda.ClientExecutionTimeoutException` and `Glue.AlreadyExistsException` are handled.
  - OQ-25 raises the OpenX SerDe warning for M1's `runs` table.
- **Approvals:** Ahmad approved OQ-23 (a)–(t), OQ-24's default and P13, and kept OpenX for `runs` for now (OQ-25), on 4 Dec 2026 ("Ahmad's decisions").

## Changes after the second review of PR #16

Kiro's second review of PR #16 arrived before the merge. Two independent reviews of the whole spec followed this revision's first draft. This revision:
- **Late records:**
  - A late record's KPI row is dropped with it. Before, a record that Athena read after the query was submitted failed the summary's own row check.
  - A record counts as late unless it was written at least 5 s before the submission. S3 gives `LastModified` to the second, so a record written just after the submission could look earlier than it.
  - `late` is counted per plan, and a late baseline makes its runs `no_baseline` until `sim study publish` (R6.5, R6.7, design §5.2, §7.3).
- **Execution input:** `Mode` refuses a study id ending in `-a<N>`, and an execution whose name does not fit its input. Without that, a console start, or a `-a<N>` name carrying a start's input, would run the whole study a second time. A rerun's variant list must be the one its name gives. The rules were evaluated locally in 29 cases (R7.7, design §6, §14).
- **`lower_bound`:** also counts background vehicles still driving at the end, whose `time_loss` stops there. It is described as a sign, not a guarantee, and M5b revisits it (OQ-8, OQ-9, design §5.2, §7.2).
- **Background waiting:** deliveries count as due by the end − 1 s, a null `delivery_trips` reads as 0, and a negative count fails the summary instead of being hidden (OQ-8, design §5.2).
- **Late runs are no longer silent:** the event carries `late_runs`, a third rule emails it, and a post-merge step fires the rule once. The zero-valid rule waits until no run is late, so a study whose valid runs are all late does not get a false zero-valid email. A record that lands after `summarize` has listed the records still counts as failed with no email; `sim study status` shows it by comparing the records with `summary.json` (R6.6, R9.2, R9.3, design §4.1, §8, §9, §11).
- **R5.3 and design §4.1:** the Spot backstop's overlap no longer "costs time, not correctness"; its late record is now named.
- **Stale text:**
  - design §1 names both states that have a `Catch`, and the ASL test checks that no other state has one;
  - the ASL test's study-id rule exempts `Mode`, whose input is the execution input;
  - the sentence on which bullets of "Ahmad's decisions" came from which PR (OQ-23's approved text stays as merged; OQ-26 notes what changed around it);
  - "started" becomes "submitted" for the KPI query;
  - the header names PR #16, and the files list `check_golden_m4.sh`;
  - design §4.1 and §5.1 no longer contradict §14.
- **Results and evidence:**
  - design §14 names the build task that repeats each local check, and calls the results assertions until then;
  - task 13's script now covers the twin, overload, row-count and `tripinfo` checks too, and builds the image first;
  - task 9 asserts the template's `"QueryLanguage"`;
  - task 6 prints the Lambda base image's boto3 version;
  - `jsonata.test.ts` pins 2.0.6.
- **Test rows:** the summary, `jsonata.test.ts`, `workflow.test.ts` and CLI rows of design §12 cover the new behaviour; task 7's requirements line lists R6.6, not R8.5.
- **Checked, no change needed:**
  - SUMO 1.28's `timeLoss` excludes `departDelay`, so extra delay counts insertion delay once (design §14).
  - The "Spot timeout" bullet in "Ahmad's decisions" equals its text in PR #13's merge (`6cbc2b9`) word for word.
  - A plan cannot mix network or population versions, because Expand checks every world's manifest against the study's one network and population (design §5.1).
- **Left as they are:**
  - `MaxConcurrency` 1 on `RegisterPartitions` rests on P5.
  - The role statements beyond aws.md rest on P13, which needs its rule text in aws.md.
  - The chained verifications of tasks 13 and 14 are one command line each, like the earlier tasks'.
  - The Spot, throttling and Athena output-shape risks are post-merge checks already (design §13).
- **OQ-26** lists the new choices; Ahmad approved them on 4 Dec 2026 ("Ahmad's decisions").

## Changes after the review of PR #17

The Kiro review of PR #17 found these. This revision:
- **Units in the deliveries-due count:** the count is in SUMO seconds. `first_departure` is HH:MM and `headway_min` is minutes, and the design added them to seconds with no conversion. The run's end and step length now come from the run record (`sumo.end_s`, `sumo.options`) instead of a literal 1 s (OQ-8, OQ-27 (a), design §5.2).
- **Unfinished trips switched off:** `summarize` fails a study whose record shows `tripinfo-output.write-unfinished` off, instead of reading 0 unfinished vehicles (OQ-27 (b), design §5.2).
- **Execution names:** `Mode` refuses `-a0`, `-a1` and `-a01`, which the CLI never makes (R7.7, OQ-27 (c), design §6). Evaluated locally (design §14).
- **Rewritten records:** a record that an overlapping attempt rewrites after the KPI query counts as late; design §5.2 now says so.
- **A `Mode` failure in the service:** design §13 step 3 says what to do if the service evaluates `Mode` differently from the package, since the failed start keeps the study's name for 90 days.
- **`LastModified` precision:** design §5.2 and §14 no longer state that `ListObjectsV2` gives whole seconds; the margin works either way.
- **Not changed:** the approvals Kiro could not verify are recorded under "Ahmad's decisions" and were merged by Ahmad in PRs #16 and #17. §14's local results stay assertions until the build repeats them, as §14 says.
- **OQ-27** lists the new choices; Ahmad approved them on 6 Dec 2026 ("Ahmad's decisions").

## Changes before the M4 build

Found by checking this spec against M2's code before the build:
- **Option keys:** M2's run record keys every SUMO option with its `--` prefix (`assemble.py`), so `summarize` reads `sumo.options["--tripinfo-output.write-unfinished"]` and `sumo.options["--step-length"]`. Read without the prefix, the write-unfinished check would have failed every real summary. The summary tests start from one committed golden-run record (OQ-28 (d)), so a key mismatch fails a test (design §5.2, §12; task 7).
- **Midnight:** OQ-27 (a) adds 86,400 s to a `first_departure` earlier than the window's start. That applies only to a window that crosses midnight, as M2's `timewin.window_to_sumo` does for the window's end; design §5.2 says so, and a test covers a window that does not (OQ-28 (a)).
- **Departures before the window:** a delivery is due only from `sumo.begin_s`, because SUMO drops earlier departures with no warning. Counted as due, such a lorry would have pushed background waiting below 0 and failed the summary falsely (OQ-28 (b)).
- **Test records:** M2 refuses deliveries and any option outside its list, so no M2-written record with deliveries or `--step-length` exists. The tests start from one committed golden-run record and change named fields in code (OQ-28 (d), design §12, task 7).
- **Departures between steps:** how SUMO 1.28 treats them is not yet checked. Design §5.2 leaves the check to M5b, before it relies on a `headway_min` that is not whole seconds (OQ-28 (c)).
- **OQ-28** lists these choices for Ahmad.

## Changes after Ahmad's decision on ticket #85

M4 is built and merged (PR #22). Ticket #85 put three things the built summary does, and this spec did not state, to Ahmad as three questions. He answered on 29 Dec 2026: 1(b), 2(b), 3(a) (OQ-29, "Ahmad's decisions"). This revision writes the three answers into the spec. It changes no code: task 15 builds 1(b) and 2(b) once this revision is merged, and 3(a) is what the code already does.
- **1(b), the delivery statistics:** design §5.2 says what a delivery statistic runs over, and when it is marked `lower_bound: true`: when a run in it, or a valid run left out of it, has a delivery that is due and not finished in `tripinfo`. It says what the flag marks and what it does not. Design §7.2 adds one column to the KPI query, `delivery_unfinished`, so the summary can tell a lorry still driving at the run's end; the delivery row there no longer says "Null until M5b". Design §7.3 says that `seeds` counts every valid run, that a delivery statistic can rest on fewer, and that the summary gains no count. Design §11 lists the lorries that never entered, or are still driving at the end, among the silent failures, and points to §5.2.
- **2(b), the null worst case:** design §5.2 now defines a plan's worst case on a KPI, which no sentence did, and says when it is null, with the cases for each KPI, `extra_delay_s` included. Design §7.3 points to it.
- **3(a), ties:** design §5.2 says which condition the worst case names when medians are equal, in which order, and which medians are compared. The example in design §7.3 named `flash-flood-closure` as the worst case beside an equal median under `dry`; it now names `dry`.
- **Sentences the answers made untrue:**
  - design §5.2 said "A KPI statistic is marked `lower_bound: true` when any run in it is"; that is the extra delay's rule, and it now says so. OQ-8 says the same;
  - the render picks of design §5.2, and OQ-9, went by the worst-case extra delay alone, which 2(b) makes null for a plan with a condition that has no extra delay. Both now point to OQ-31, and design §5.2 states the picks as the summary makes them today;
  - the paragraphs after the bullets of "Ahmad's decisions" name the new bullet and OQ-29.
- **Not settled by the answers, and not decided here:** whether a delivery statistic with no value carries the mark (OQ-30), and how the render picks treat a plan whose worst-case extra delay is null (OQ-31). Each ships what the summary does today until Ahmad answers.
- **A KPI row without the new column:** `summarize` fails on it, naming the run and the column, instead of reading the count as 0 (design §5.2 and §11). The review inside this revision found that an old query's rows could otherwise hide a lorry still driving. This is the authoring agent's choice, in line with the check on `--tripinfo-output.write-unfinished` (OQ-27 (b)). It waits for Ahmad's answer in OQ-32, and ships as chosen until then.
- **The full spec:** FS › Scenario conditions says "The summary names the scenario that breaks each plan". A null worst case names none, so P14 proposes the words; the full spec is not edited (AGENTS §2).
- **Tests and tasks:** the summary row of design §12 lists the cases task 15 adds. Task 15 is new; tasks 1 to 14 are unchanged.
- **Approved texts:** OQ-23, OQ-26 and OQ-27 stay as written; OQ-29 notes what the decision means for them.
