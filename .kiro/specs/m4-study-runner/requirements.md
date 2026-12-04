# M4 Study runner: requirements

Stage 30 (scoped spec). Written from the approved full spec (doc rev 113, 3 Dec 2026), `AGENTS.md`, both steering files, and the merged M1 and M2 builds (PRs #6–#10). "FS › X" cites a full-spec section by name; "aws.md › X" and "sumo.md › X" cite a steering section; "M1 …" and "M2 …" cite the merged module specs and completion reports.

## Scope

M4 turns a study spec into runs and a published result (FS › How a study runs; FS › Building it with Kiro agents, M4 row: "Expand Lambda, Distributed Map, Spot-then-on-demand child, publish, summary, alerts"). It delivers:

- the study spec model and its expansion into runs, in `simkit`, with the spec's JSON Schema;
- an `s3://` store for `simkit run`, so a Fargate task reads and writes the bucket (M2 OQ-3);
- the expand and summary Lambdas;
- the study-runner state machine (`workflows/study-runner.asl.json`) and its CDK `workflow` stack: roles, log group, failure and zero-valid-runs alerts;
- the `sim` command (`cli/`): start a study, show its status, re-run its failed variants.

**Done when** (FS module table): a repeated run changes nothing; a redrive and a duplicate start behave; every alarm fired once. All three need AWS, so the build PR proves everything it can locally, and Ahmad runs the post-merge checks in design §13.

## Depends on

- **M1** (merged, PR #9): the cluster, `FARGATE`/`FARGATE_SPOT` capacity, the session task definition and its roles, the bucket, the Glue database and its six tables, the Athena workgroup, the stage config and the CDK app.
- **M2** (merged, PRs #6–#10): `simkit run` (design §4.1), the store layout (§4.2), the run input and `variant_id` with its test vectors (§4.4), the run record (§8, one line since PR #10), exit codes (§11), the quality gate (§10.2) and the table schemas (§7).
- **Inputs in S3.** A study needs a network bundle (M3) and a cached world (M4b). Neither module has run, so M4's post-merge proof uses M2's golden network and world, uploaded by Ahmad (OQ-4).

## Used by

- **M4b:** the session study path: `world_id` resolution in expand, and the cut-boundary result in the summary.
- **M5a, M5b:** the expand step's place for personas, deliveries, closures and conditions; the baseline runs per condition (FS › Scenario conditions).
- **M6:** `viewer-data/<study_id>/summary.json` and its schema.
- **M7:** the render picks in `summary.json`, and the run path (the same image and task definition) it re-runs with trajectory output on.

## Not in this module

- Building worlds and cutting sessions (M4b); networks (M3); populations, personas, delivery scheduling, the scenario-condition library and the DBKL lorry-ban warning (M5a, M5b; FS module table, M5b row).
- The render pipeline (M7): `workflows/render.asl.json`, trajectory clips.
- The viewer and its hosting (M6).
- Calibration and the scenario assistant (M8).
- Changing M1's network, data, compute, capacity or cost stacks, beyond reading their constructs and adding config fields.
- Running anything in AWS from an agent's machine (CLAUDE.md). Ahmad runs the post-merge checks.

## Requirements

EARS keywords: **shall** (always), **When** (event), **While** (state), **Where** (optional feature), **If … then** (unwanted case).

### R1 Study spec

- **R1.1** `simkit` shall define the study spec as a pydantic model, and `simkit schema` shall export it as `scenarios/schema/study-spec.schema.json`. *sumo.md › Study spec ("one source of truth"); FS › How a study runs (study spec example)*
- **R1.2** The model shall accept the full spec's example (`scenarios/studies/example-site01-night.yaml`) with `scenario.world_id` added (OQ-3). *FS › How a study runs*
- **R1.3** The study id shall be 1–64 characters of lowercase letters, digits and hyphens, starting with a letter or digit, as M2's run input requires. *M2 design §4.4 (`study_id` pattern)*
- **R1.4** Swept fields (gate, first departure, headway, closure `enabled`) shall accept a single value or a list; `conditions` and `seeds` shall be required. *FS › How a study runs (study spec example)*

### R2 Expansion

- **R2.1** When a spec is expanded, simkit shall produce one run per combination of condition, delivery parameters, closure settings and seed, in the form of M2's `RunInput`, with `variant_id` computed by M2's `ids.variant_id`. *FS › How a study runs, step 1; M2 design §4.4*
- **R2.2** The expansion shall add a no-delivery baseline run for every condition, closure setting and seed. *FS › How a study runs, step 1; sumo.md › Study spec; FS › Scenario conditions ("every condition gets its own no-delivery baseline")*
- **R2.3** If a spec expands to more than 5,000 runs and does not set `allow_large: true`, then expansion shall refuse it, naming the count. *FS › How a study runs, step 1; sumo.md › Study spec*
- **R2.4** The expansion shall be deterministic: the same spec gives the same `variants.jsonl` bytes, one compact JSON line per run, sorted by `variant_id`. *AGENTS §4 (re-runs write the same bytes)*
- **R2.5** If two runs of one study get the same `variant_id`, then expansion shall refuse the spec, naming both. *AGENTS §4 (each run writes only its own keys)*
- **R2.6** Expansion shall set `render: false` on every run. M7's re-runs set it to true, and the run keeps its `variant_id`. *M2 design §4.4 (render is excluded from the id); FS › How a study runs, step 5*

### R3 S3 store in simkit

- **R3.1** `simkit run --store s3://<bucket>` shall read and write the bucket with the same keys and the same write rules as the local store (only `results/` and `runs/`; the run record last). *M2 design §4.2; M2 OQ-3; AGENTS §4*
- **R3.2** The S3 store shall take its Region from `AWS_REGION` and its credentials from the task role, and hold no account, Region or bucket literal. *AGENTS §10*
- **R3.3** If a key is absent, the S3 store shall report it as missing input (exit 3); if access is denied, it shall report a store error that names the key and does not look like "missing". *M1 design §7 (`ListBucket` lets a task tell 404 from 403)*
- **R3.4** If a write fails after the store's retries, then `simkit run` shall exit 6. *M2 design §11*

### R4 Expand step (Lambda)

- **R4.1** The expand Lambda shall read `studies/<study_id>/spec.yaml`, validate and expand it (R1, R2), and write `studies/<study_id>/variants.jsonl`. *FS › How a study runs, step 1; FS › Architecture › Storage layout*
- **R4.2** If the spec is invalid, too large, or names a network bundle or world that is not in the bucket, then the expand step shall fail with a message that names the field or the missing key, before any run starts. *FS › How a study runs, step 1; AGENTS §11 rule 6*
- **R4.3** The expand Lambda shall return only counts and keys to the state machine, never the variants themselves. *AGENTS §4 ("Step Functions … never transforms data or carries it. Pass pointers.")*

### R5 Running the variants

- **R5.1** The state machine shall run every line of `variants.jsonl` in a Distributed Map with `STANDARD` child workflows, reading the items straight from S3. *FS › How a study runs, step 2; aws.md › Workflows*
- **R5.2** The map's `MaxConcurrency` shall be derived from the Fargate vCPU quota and the session task size in config, never a literal, and its `ToleratedFailurePercentage` shall be set explicitly (5 in `dev`). *FS › How a study runs, step 2; AGENTS §4; aws.md › Cost guards*
- **R5.3** Each child shall start the session task on `FARGATE_SPOT` with two retries (exponential backoff, full jitter) and a 2-hour timeout, then once on `FARGATE` if Spot still fails. *FS › How a study runs, step 2; aws.md › Workflows*
- **R5.4** Where `fargateSpot` is `false` in config, each child shall start the task on `FARGATE` only. *M1 R5.2 (`FARGATE_SPOT` is associated only while `fargateSpot` is true); M1 docs/50, Needs attention 2*
- **R5.5** The child shall pass the task only the study id and the variant id (as container command arguments), never the run's parameters. *AGENTS §4 (container overrides cap at 8,192 characters); FS › How a study runs, step 3*
- **R5.6** Every RunTask shall propagate the task definition's tags to the task. *M1 design §14 (Fargate spend is untagged unless the task is)*

### R6 Publish

- **R6.1** When the map finishes, the state machine shall count completed, valid, invalid and failed runs from the run records (`runs/study_id=<id>/`), treating a missing record as a failed run. *FS › How a study runs (quality gate is report-only); M2 OQ-14 (failed runs write no record)*
- **R6.2** If the study's run records show more than one image digest, or any record with `run_config_source: override`, then publish shall refuse the study and name the cause. *FS › How a study runs › Re-run rules ("one study, one image digest"); M2 design §4.1*
- **R6.3** The state machine shall register the study's partition on each Glue table with a direct Step Functions SDK integration, not a Lambda, and re-registering shall not fail. *FS › How a study runs, step 4; aws.md › Workflows; AGENTS §9 (unregistered partition returns zero rows)*
- **R6.4** The state machine shall run the KPI query in the project's Athena workgroup and wait for it (`.sync`), passing the study id as a query parameter. *FS › How a study runs, step 4*
- **R6.5** The summary Lambda shall write `viewer-data/<study_id>/summary.json` with, per plan (a run's parameters without its seed): each KPI's median and spread across seeds, the "cannot tell apart" flags, the invalid-run count, and the render picks. Invalid runs shall be left out of the KPIs and counted. *FS › How a study runs (KPIs; quality gate); FS › Viewer › Data*
- **R6.6** The state machine shall put a `study.completed` event carrying the study id, the status and the counts of valid, invalid and failed runs. *FS › How a study runs, step 6*

### R7 Re-runs, redrive and duplicate starts

- **R7.1** `sim study start` shall start the state machine with execution name = study id; when that execution is still running with the same input, it shall report it instead of starting a second. *AGENTS §4; FS › Architecture (start a study)*
- **R7.2** If a study's spec already exists in the bucket with different content, then `sim study start` shall refuse, saying a changed spec needs a new study id. *AGENTS §8 (inputs immutable); FS › Re-run rules*
- **R7.3** `sim study rerun-failed <study_id>` shall start a new execution named `<study_id>-a<N>` (the next free N) that runs only the variants with no run record. *FS › Re-run rules; AGENTS §4*
- **R7.4** The state machine shall have no top-level `Catch` that ends in a `Fail` state, so a failed execution can be redriven and re-runs only its failed children. *AGENTS §4; FS › Re-run rules*
- **R7.5** Running a completed study again shall change no object in the bucket except the `timing` block of run records. *FS › Re-run rules; M4 done-when*

### R8 Workflow definition and stack

- **R8.1** The state machine definition shall live in `workflows/study-runner.asl.json` with `${placeholders}` resolved through `DefinitionSubstitutions`; no definition inline in TypeScript. *aws.md › Workflows; AGENTS §5*
- **R8.2** Every Task state shall have `TimeoutSeconds` and a `Retry` with backoff and full jitter, and every Map shall set `MaxConcurrency`. *AGENTS §4, §7*
- **R8.3** The state machine shall log at level `ERROR` to a `/aws/vendedlogs/states/` log group with the retention in config (14 days). *aws.md › Workflows; FS › Architecture, Observability row*
- **R8.4** The state machine role shall be able only to: run this project's session task definition on its cluster with tags, pass the task and execution roles, invoke the two Lambdas, use its Athena workgroup and the result prefixes it reads and writes, read the Glue tables and create their partitions, read `variants.jsonl`, and put events. *aws.md › IAM; M1 R2.3*
- **R8.5** Each Lambda role shall reach only the keys its Lambda reads and writes: expand reads `studies/*/spec.yaml` and input manifests and writes `studies/*/variants.jsonl`; summary reads `runs/`, Athena results and writes `viewer-data/`. *aws.md › IAM; AGENTS §8*
- **R8.6** Every M4 resource shall carry the project tags and the `sumo-sim-<stage>` prefix, and M1's guardrail checks shall pass on the workflow stack. *aws.md › CDK; M1 R2.1, R2.2, R9.1*

### R9 Alerts

- **R9.1** An EventBridge rule shall send this project's study-runner executions that end `FAILED`, `TIMED_OUT` or `ABORTED` to an SNS topic that emails the address in config, and match no other state machine in the account. *aws.md › Workflows; FS › Architecture, Observability row*
- **R9.2** A second rule shall send a `study.completed` event with zero valid runs to the same topic. *FS › Architecture, Observability row ("an alarm on a study with zero valid runs")*

### R10 The `sim` command

- **R10.1** The `sim` command shall provide `study start <spec.yaml>`, `study status <study_id>` and `study rerun-failed <study_id>`, and shall validate a spec locally with simkit's model before uploading it. *FS › Architecture (start a study); FS › Re-run rules*
- **R10.2** The `sim` command shall take its stage, Region and resource names from `infra/config/<stage>.json` and the deployed stack outputs, never from literals. *AGENTS §10*

### R11 Tests

- **R11.1** The ASL test shall load `study-runner.asl.json` and fail if a Task lacks `TimeoutSeconds` or `Retry` with full jitter, a Map lacks `MaxConcurrency` or `ToleratedFailurePercentage`, or a top-level `Catch` ends in `Fail`. *AGENTS §7*
- **R11.2** The Lambda and CLI tests shall use recorded inputs and stubbed AWS clients, and make no AWS call. *AGENTS §7*
- **R11.3** The CDK tests shall cover the workflow stack: the state machine, its role statements, the Lambda roles, the log group and the two rules, plus M1's guardrails. *AGENTS §7*
- **R11.4** A test shall reproduce `scenarios/schema/variant-id-vectors.json` through the expansion path, and expand the full spec's example into 480 delivery runs and 40 baselines. *M2 design §4.4; FS › How a study runs*

## Decisions (please confirm)

- **D1 One state machine, inline child.** `sumo-sim-<stage>-study-runner` holds the whole flow. Its Distributed Map's item processor is a `STANDARD` child defined inline (aws.md: "Child workflows of the Distributed Map are STANDARD"), so there is no second state machine to deploy and version.
- **D2 Expansion lives in simkit, the Lambda only calls it.** The spec model, the expansion and `variant_id` are simkit code, used by the CLI (local pre-check) and the expand Lambda, so the rules exist once. That needs pydantic in the Lambda (OQ-1).
- **D3 Audit before publish.** The summary Lambda has two actions: `audit` (counts, digests, overrides; R6.1, R6.2) right after the map, and `summarize` (R6.5) after the KPI query. A refusal ends in a `Fail` reached through a `Choice`, not a `Catch`: refusing a study is final, so a redrive should land there again.
- **D4 Partitions from each table's own storage descriptor.** For each of the six tables, a `glue:getTable` then a `glue:batchCreatePartition` whose storage descriptor is the table's with `Location` set to the study's prefix (JSONata). Re-registering reports `AlreadyExistsException` per partition, not a failure (R6.3).
- **D5 Children return nothing.** Each child's output is `{}`, and the map writes no result file. The run records are the audit trail (AGENTS §9), and a large map's results would otherwise approach Step Functions' 256 KB state limit (OQ-12).
- **D6 Zero-valid-runs as an event rule.** The `study.completed` event carries the counts, so the "zero valid runs" alarm is an EventBridge rule on that event, not a CloudWatch metric (R9.2).
- **D7 World id given in the spec until M4b.** The study spec carries `scenario.world_id`, and expand checks that `worlds/<world_id>/manifest.json` exists. M4b replaces this with the world-id hash and the cache lookup (OQ-3).
- **D8 Execution input.** `{"study_id": "...", "variants_key": "studies/<study_id>/variants.jsonl"}`. A re-run of failed variants writes `studies/<study_id>/variants-a<N>.jsonl` and passes its key, so expand is skipped (OQ-12).

## Open questions

| # | Question | Until answered |
| --- | --- | --- |
| OQ-1 | **How the Lambdas get simkit's models.** The expand Lambda needs pydantic and PyYAML (D2); AGENTS §3 says Lambdas use "standard library plus `boto3` where possible". Options: (a) container-image Lambdas built from `lambdas/<name>/Dockerfile` on the AWS Lambda Python 3.12 base, installing simkit's models with pydantic and PyYAML, no SUMO; (b) zip Lambdas with only the standard library, which would duplicate validation and expansion; (c) expand as a Fargate task in the sim image, which departs from FS ("Lambda"). | (a). It keeps one source of truth, and the image builds at deploy time like M1's assets, so synthesis needs no network. Proposed as P2. |
| OQ-2 | **boto3 in simkit.** The S3 store (R3) needs boto3 in the sim image. AGENTS §3 lists boto3 for Lambdas. (M2 OQ-3 suggested M4 adds the store, with M2's P3.) | Added to simkit and the image lock. Proposed as P1. |
| OQ-3 | **World id before M4b.** FS: `world_id` = hash of network, population, condition, seed, SUMO version and image digest. The image digest is known only after the image is pushed, and no world exists yet. | The spec names `scenario.world_id`; expand checks the world is in the bucket (D7). M4b replaces it. |
| OQ-4 | **Inputs for the post-merge proof.** Upload M2's golden network (`inputs/net/golden/v1/`) and world (`worlds/golden-w1/`) to the dev bucket, and run a small golden study? | Yes, with a script for Ahmad (design §13). The golden study has no deliveries or closures, because M2's hooks refuse them until M5b. |
| OQ-5 | **Delivery KPIs.** Travel time origin→gate, waiting before the gate, share inside the window (FS › KPIs) need delivery vehicles told apart from background traffic, and their origin and gate. M5b schedules them. | The KPI query computes them for vehicles whose `vtype` starts with `delivery.` (proposed for M5b); until M5b they are null. |
| OQ-6 | **Spread and "cannot tell apart".** FS: "When that spread is wider than the gap between two variants, the summary says they cannot be told apart." Which spread (min–max, interquartile, standard deviation) and which gap? | Spread = min to max across seeds. Two plans cannot be told apart on a KPI when the gap between their medians is not larger than the wider of their two spreads. Marked as a starting rule. |
| OQ-7 | **"Whether that queue reaches the nearest junction".** Needs each gate approach's length to its upstream junction, which no bundle carries yet (M3 gates hold lanes and positions only). | Not computed; the field is null with a reason. |
| OQ-8 | **Extra delay to background traffic.** FS: "extra delay to background traffic against the no-delivery baseline". | Sum of `time_loss` over non-delivery `tripinfo` rows, minus the same sum in the baseline run with the same condition, closures and seed. Until M5b every row counts as background, so the figure is the run's total minus its baseline's. |
| OQ-9 | **Render picks.** `render: {best: 2, worst: 2}`: best and worst by which KPI? | By the plan's worst-case extra delay (OQ-8) across conditions, valid runs only; ties broken by plan id. M7 consumes the picks. |
| OQ-10 | **Alert email.** | `budget.email` from config, through a new `alerts.email` that defaults to it. |
| OQ-11 | **Spot retries on deterministic failures.** FS retries every Spot failure twice, then tries on-demand. Exit codes 1, 2, 3 and 5 (M2 §11) will fail again, and Step Functions cannot tell exit codes apart in `Retry`. | Follow FS. These failures take seconds, so the waste is small; recorded as a cost note. |
| OQ-12 | **Map result size.** Without a result writer, a map's output must stay under 256 KB. With `{}` per child that allows tens of thousands of runs; `allow_large` studies could exceed it. A result writer needs a prefix the storage layout lacks (`studies/<id>/map/`). | No result writer (D5); the CLI refuses `allow_large` studies above 20,000 runs until this is answered. |
| OQ-13 | **Partitions without a crawler.** Whether Athena reads partitions created by `BatchCreatePartition` with the table's storage descriptor copied (D4) is not confirmed without AWS. | D4; the first study confirms it. The fallback is `ALTER TABLE … ADD PARTITION` through Athena (`.sync`), still no Lambda. |
| OQ-14 | **Changing a spec.** Is "a changed spec needs a new study id" (R7.2) right, including for typo fixes before any run started? | Yes: any change needs a new id. |
| OQ-15 | **Lambda container images and Distributed Map in ap-southeast-5.** Both are likely; neither is confirmed (FS › Malaysia first). | The first deploy confirms them. |
| OQ-16 | **What "valid" counts in the alarm.** A study whose runs all completed but all failed the quality gate has zero valid runs. Alarm then too? | Yes: zero valid runs alarms, whatever the cause. |
| OQ-17 | **Which seeds.** FS writes `seeds: 10` but does not say which values. The values matter: a seed is part of `variant_id` and of every run's result. | `seeds: N` means seeds 1 to N (M2's golden run uses seed 1); a list gives the seeds exactly. |
| OQ-18 | **The DBKL lorry-ban warning.** sumo.md › Study spec lists it with the study spec rules, but FS's module table gives it to M5b ("the ban warning has a test"), and it needs fleet masses that only M5b defines. | M5b; M4 leaves it out (Not in this module). |

## Proposed changes to the full spec or rules

- **P1** AGENTS §3: `simkit` may depend on `boto3` for its S3 store (OQ-2; carries M2's P3).
- **P2** AGENTS §3 and aws.md: a Lambda that needs simkit's models runs as a container image built from the repository, so the study spec has one source of truth (OQ-1).
- **P3** FS › How a study runs, step 1 and sumo.md › Study spec: until M4b, a study names its world explicitly (OQ-3, D7).
- **P4** sumo.md › Vehicles and personas (for M5b): delivery vehicle types are named `delivery.<fleet>`, so the KPI query can tell them apart (OQ-5).
- **P5** aws.md › Cost guards: "`MaxConcurrency` of every Map is derived from the Fargate vCPU quota" → "of every Map that starts tasks". The partition-registration Map (design §6) starts no task, and runs with `MaxConcurrency` 1.
- **P6** FS › Architecture › Storage layout and AGENTS §8: add `studies/<study_id>/variants-a<N>.jsonl`, the variant list of a re-run execution (D8, R7.3).
