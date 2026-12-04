# M4 Study runner: design

Stage 40 (plan, part 1). Requirement ids (R…), decisions (D…) and open questions (OQ-…) refer to `requirements.md`. "M1 §n" and "M2 §n" are sections of those modules' `design.md`.

## 1. Overview

```
sim study start spec.yaml            (Ahmad's machine: validate + expand locally, upload spec, StartExecution name = study_id)
        │
        ▼
sumo-sim-<stage>-study-runner        Step Functions Standard, QueryLanguage JSONata (D1)
  HasVariants? ── no ──► Expand          Lambda: spec.yaml → variants.jsonl (R4)
        │ yes (rerun-failed, D8)            │
        ▼                                   ▼
  RunVariants   Distributed Map over variants.jsonl (R5)
     └─ child (STANDARD, inline): Spot? → RunOnSpot (2 retries, full jitter, 2 h) ─catch TaskFailed─► RunOnDemand (once) → {}
  Audit          Lambda (summary, action audit): counts, digests, overrides (R6.1, R6.2)
  Refused? ──── yes ──► AnnounceRefused → Fail "StudyRefused"   (a Choice, not a Catch; D3)
  RegisterPartitions   inline Map over the six tables: glue:getTable → glue:batchCreatePartition (R6.3, D4)
  KpiQuery       athena:startQueryExecution.sync with the study id as parameter (R6.4)
  Summarize      Lambda (summary, action summarize) → viewer-data/<study_id>/summary.json (R6.5)
  Announce       events:putEvents study.completed (R6.6) → Succeed
```

Failures anywhere propagate: no state has a `Catch` except the child's Spot-to-on-demand step, which ends in another Task, not a `Fail` (R7.4). A failed execution is redriven (Step Functions redrive) and re-runs only its failed children.

## 2. Files

```
sim/simkit/study.py             StudySpec model, expand(spec) -> list[RunInput], plan_id(run)       (R1, R2)
sim/simkit/summary.py           Summary model (summary.json contract for M6)                         (R6.5)
sim/simkit/store.py             + S3Store, open_store(uri)                                           (R3)
sim/simkit/schema_export.py     + study-spec.schema.json, summary.schema.json
sim/simkit/cli.py               + `simkit expand --spec FILE` (prints variants.jsonl; local use)
sim/pyproject.toml              + boto3 (exact pin)                                                   (OQ-2)
sim/requirements.lock           + boto3 and its dependencies, with hashes (image)
sim/tests/unit/test_study.py    expansion, vectors, the FS example count, determinism
sim/tests/unit/test_store_s3.py S3Store against botocore's Stubber
scenarios/schema/study-spec.schema.json, summary.schema.json   (generated)
scenarios/studies/golden-m4.yaml           the post-merge golden study (OQ-4)
scenarios/studies/golden-m4-overload.yaml  the zero-valid-runs alarm check
scenarios/studies/golden-m4-redrive.yaml   the redrive check (half its runs fail)

lambdas/expand/                 pyproject.toml (dev: pytest, ruff), handler.py, Dockerfile, tests/
lambdas/summary/                pyproject.toml, handler.py (audit, summarize), kpi.py, Dockerfile, tests/
lambdas/requirements.lock       pydantic, PyYAML (+ dependencies), with hashes, for both images (OQ-1)

workflows/study-runner.asl.json the state machine template with ${placeholders} (R8.1)
workflows/sql/kpi.sql           the per-variant KPI query, one `?` parameter (study id)

infra/lib/workflow-stack.ts     state machine, roles, Lambdas, log groups, SNS topic, two rules
infra/lib/config.ts             + workflow, alerts blocks
infra/config/dev.json           + workflow, alerts blocks
infra/lib/app.ts                + WorkflowStack
infra/test/asl.test.ts          AGENTS §7 checks on the template                                    (R11.1)
infra/test/workflow.test.ts     the stack: role statements, rules, log group, guardrails             (R11.3)

cli/                            pyproject.toml (`sim`), simcli/{__main__.py, config.py, study.py}, tests/
infra/scripts/upload-golden-inputs.sh   Ahmad only: golden bundles to the dev bucket (OQ-4)
```

## 3. Study spec and expansion (`simkit/study.py`; R1, R2)

```python
Swept = T | list[T]                      # a single value or a non-empty list of distinct values

class StudyWindow(Strict): start: HHMM; end: HHMM                  # Malaysia local time (M2 §5)
class StudyScenario(Strict):
    region: Name; network_version: Name; population: Name; site: Name
    window: StudyWindow
    world_id: Name                        # D7, until M4b

class DeliverySpec(Strict):
    fleet: Name; count: PositiveInt; origin: Name
    gate: Swept[Name]; first_departure: Swept[HHMM]; headway_min: Swept[PositiveFloat]

class ClosureSpec(Strict):
    id: Name; enabled: Swept[bool]

class RenderSpec(Strict): best: NonNegInt = 0; worst: NonNegInt = 0

class StudySpec(Strict):                  # extra = "forbid"
    study_id: StudyId                     # M2 pattern, ≤ 64 characters (R1.3)
    scenario: StudyScenario
    personas: Name | None = None
    conditions: list[Name]                # ≥ 1, distinct (R1.4)
    deliveries: list[DeliverySpec] = []
    closures: list[ClosureSpec] = []
    seeds: PositiveInt | list[SeedInt]    # N means seeds 1..N; a list gives them exactly (OQ-17)
    render: RenderSpec = RenderSpec()
    allow_large: bool = False
```

**Expansion** (`expand(spec) -> list[RunInput]`):

1. Seeds: `range(1, N + 1)` or the list as given.
2. Delivery grid: the Cartesian product of every swept field of every `DeliverySpec`, in spec order; each combination is a `list[DeliveryRun]`. No deliveries → no delivery runs.
3. Closure grid: the product of every closure's `enabled` values; each combination is a `list[ClosureRun]`. No closures → one empty combination.
4. Runs: for each condition × delivery combination × closure combination × seed, a `RunInput(baseline=False, …)`. Then for each condition × closure combination × seed, one baseline `RunInput(baseline=True, deliveries=[])` (R2.2).
5. `scenario` → M2's `Scenario` with `condition` set; `render = False` on every run (M7 sets it on its re-runs; the id ignores it, R2.6).
6. `variant_id = ids.variant_id(run)`, then `study_id` set. Duplicate ids → `InvalidInput` naming both runs (R2.5).
7. Count > 5,000 and not `allow_large` → `InvalidInput("… expands to N runs; the limit is 5000 unless allow_large: true")` (R2.3). The count includes baselines.
8. Output: runs sorted by `variant_id`; `to_jsonl(runs)` writes each as `model_dump_json(exclude_defaults=False)` on one line (R2.4).

`plan_id(run)` = the first 12 hex characters of SHA-1 over the canonical JSON of `ids.variant_params(run)` without `seed` (R6.5). Two runs share a plan when they differ only in seed.

The full spec's example (with `world_id` added) expands to 480 delivery runs and 40 baselines (R11.4). A test pins that, the `variant-id-vectors.json` round trip through `RunInput`, and the byte-identity of two expansions.

## 4. S3 store (`simkit/store.py`; R3)

```python
def open_store(uri: str) -> Store:        # file:// → LocalStore (unchanged); s3://<bucket> → S3Store; else exit 2

class S3Store:
    def __init__(self, bucket: str):      # client: boto3 "s3", region from AWS_REGION, retries {"mode": "standard", "max_attempts": 5}
    def exists(key)        # head_object: 200 → True; 404 → False; 403 → InputAccessDenied(key)
    def read_bytes(key)    # get_object; NoSuchKey → MissingInput(key) (exit 3); AccessDenied → InputAccessDenied(key) (exit 3, class "access_denied")
    def download(key, dest)
    def put_file(key, src) / put_bytes(key, data)   # put_object (atomic per key); same prefix check as LocalStore (results/, runs/);
                                                    # failure after retries → StoreWriteFailed (exit 6)
```

- No account, Region or bucket literal: the bucket comes from `--store s3://<bucket>`, which the state machine builds from `${Bucket}`; the Region from `AWS_REGION`, which ECS sets.
- The task role (M1 §7) already allows exactly these reads (`inputs/`, `studies/`, `worlds/`) and writes (`results/`, `runs/`), with `ListBucket` on the read prefixes, so a missing key gives 404, not 403.
- Tests use `botocore.stub.Stubber`: 200, 404, 403, a write that fails then succeeds, a write that keeps failing (exit 6), and the prefix refusal. No AWS call.

## 5. Lambdas (R4, R6; OQ-1)

Both are container-image Lambdas: `lambdas/<name>/Dockerfile` on `public.ecr.aws/lambda/python:3.12` pinned by digest. Each installs `lambdas/requirements.lock` with `--require-hashes`, then simkit from `sim/` with `--no-deps` (no pyarrow, no SUMO), then its handler. The CDK `DockerImageFunction` builds the image from the repository root with an `exclude` list that keeps only `sim/simkit`, `sim/pyproject.toml`, `lambdas/` and `scenarios/schema/`. A test imports `simkit.study`, `simkit.summary` and `simkit.ids` with `pyarrow` and `sumolib` blocked, to prove the Lambda needs neither.

### 5.1 Expand (`lambdas/expand/handler.py`)

Input `{"study_id", "spec_key"}`. Output `{"variants_key", "runs", "baselines"}` (R4.3).

1. Read `spec_key`, parse YAML with `yaml.safe_load`, validate `StudySpec`. The spec's `study_id` must equal the input's.
2. Check the network manifest `inputs/net/<region>/<network_version>/manifest.json` and the world manifest `worlds/<world_id>/manifest.json` exist, and that the site is in the network manifest's `sites` (R4.2).
3. `expand(spec)`; write `studies/<study_id>/variants.jsonl`. If it exists with other bytes, fail: the spec changed under the same id (R7.2).
4. Errors raise with the field or key named; the Lambda's error type becomes the Step Functions error (`InvalidSpec`, `MissingInput`), and the execution fails before any run (R4.2).

### 5.2 Summary (`lambdas/summary/handler.py`)

**`audit`** — input `{"study_id", "variants_key"}`:
- read `variants_key`; list `runs/study_id=<id>/`; read each record (thread pool), validate `RunRecord`;
- `failed` = variants with no record (M2 OQ-14); `valid` / `invalid` from `quality_gate.valid`;
- `digests` = distinct `build.image_digest`; `overrides` = records with `run_config_source: override`;
- `refused` = more than one digest, or any override, with `cause` naming them (R6.2).
- Output: `{"completed", "valid", "invalid", "failed", "digests", "refused", "cause"}`; never the records.

**`summarize`** — input `{"study_id", "variants_key", "query_execution_id", "audit": {...}}`:
- read the KPI rows (`athena:GetQueryResults`, paginated), one row per `variant_id` (§7.2);
- join each run to its record's `variant` to get plan, condition, closures, seed and the baseline flag;
- extra delay (OQ-8) = background `time_loss_s` minus that of the baseline with the same condition, closures and seed;
- per plan and condition: each KPI's median and spread (min to max) across the valid runs' seeds; "cannot tell apart" between two plans on a KPI when the gap between medians is not larger than the wider spread (OQ-6);
- render picks: best and worst plans by worst-case extra delay across conditions (OQ-9);
- write `viewer-data/<study_id>/summary.json` (§7.3); output `{"summary_key", "valid", "invalid", "failed"}`.

Both actions are pure functions of what they read: same inputs, same bytes out (R7.5). Floats are rounded as M2 rounds tables (two decimals), and plans and conditions are sorted.

## 6. State machine (`workflows/study-runner.asl.json`; R5–R8)

`QueryLanguage: "JSONata"`. The file is a template: CDK reads it and passes `DefinitionSubstitutions`. Numbers and lists are unquoted placeholders, so the test substitutes typed values before parsing (R11.1).

| Placeholder | From |
| --- | --- |
| `${Bucket}` | data stack bucket |
| `${Cluster}`, `${SessionTaskDefinition}` (family ARN, no revision) | compute stack |
| `${Subnets}` (JSON list), `${SecurityGroup}` | network stack |
| `${SpotEnabled}` (`true`/`false`) | `fargateSpot` |
| `${MaxConcurrency}` | `floor(min(applicable vCPU quotas) / (tasks.session.cpu / 1024))`, at least 1: both quotas while Spot is on (the fallback needs on-demand quota), on-demand only while it is off (R5.2) |
| `${ToleratedFailurePercentage}` | `workflow.toleratedFailurePercentage` (5) |
| `${ChildTimeoutSeconds}` | `workflow.childTimeoutSeconds` (7200) |
| `${SpotRetries}` | `workflow.spotRetries` (2) |
| `${ExpandFunction}`, `${SummaryFunction}` | this stack |
| `${WorkGroup}`, `${GlueDatabase}`, `${Tables}` (JSON list) | data stack |
| `${KpiQuery}` (JSON-escaped string) | `workflows/sql/kpi.sql` |
| `${EventSource}` | `sumo-sim.<stage>` |

**Child (item processor, `ExecutionType: STANDARD`).** Item selector: `{"study_id": $states.context.Execution.Input.study_id, "variant_id": $states.context.Map.Item.Value.variant_id}` (R5.5).

```json
"RunOnSpot": {
  "Type": "Task", "Resource": "arn:aws:states:::ecs:runTask.sync",
  "Arguments": {
    "Cluster": "${Cluster}", "TaskDefinition": "${SessionTaskDefinition}",
    "CapacityProviderStrategy": [{"CapacityProvider": "FARGATE_SPOT", "Weight": 1}],
    "NetworkConfiguration": {"AwsvpcConfiguration": {"Subnets": ${Subnets}, "SecurityGroups": ["${SecurityGroup}"], "AssignPublicIp": "DISABLED"}},
    "PropagateTags": "TASK_DEFINITION",
    "Overrides": {"ContainerOverrides": [{"Name": "sim", "Command": ["simkit", "run", "--store", "s3://${Bucket}",
      "--study-id", "{% $states.input.study_id %}", "--variant-id", "{% $states.input.variant_id %}"]}]}
  },
  "TimeoutSeconds": ${ChildTimeoutSeconds},
  "Retry": [
    {"ErrorEquals": ["ECS.AmazonECSException", "ECS.ServerException"], "IntervalSeconds": 2, "MaxAttempts": 3, "BackoffRate": 2, "JitterStrategy": "FULL"},
    {"ErrorEquals": ["States.TaskFailed"], "IntervalSeconds": 30, "MaxAttempts": ${SpotRetries}, "BackoffRate": 2, "JitterStrategy": "FULL"}
  ],
  "Catch": [{"ErrorEquals": ["States.TaskFailed"], "Next": "RunOnDemand"}],
  "Next": "Done"
}
```

- `RunOnDemand` is the same Task with `FARGATE`, and retries only the ECS API errors: the run itself gets one attempt (R5.3). With `${SpotEnabled}` false, a `Choice` sends the child straight to it (R5.4).
- `States.Timeout` is not retried and not caught: a run that needs more than 2 hours will not finish on a second try (OQ-11).
- `Done` is a `Pass` with `"Output": {}` (D5).
- Retry intervals are Step Functions settings, not traffic data. They are chosen so a Spot interruption is retried after tens of seconds.

**Top level.**
- `Expand`, `Audit` and `Summarize` are `arn:aws:states:::lambda:invoke` Tasks with `TimeoutSeconds` 900. They retry `Lambda.ServiceException`, `Lambda.AWSLambdaException`, `Lambda.SdkClientException` and `Lambda.TooManyRequestsException` (full jitter), never their own errors.
- `RunVariants` has `ItemReader` `arn:aws:states:::s3:getObject` with `ReaderConfig.InputType: JSONL`, the bucket and `variants_key`; `MaxConcurrency` and `ToleratedFailurePercentage` come from the placeholders; it has no `ResultWriter` (D5).
- `RegisterPartitions` is an inline `Map` over `${Tables}` with `MaxConcurrency` 1. It starts no task, so its concurrency has nothing to do with the Fargate quota; aws.md's "derived from the quota" rule is read as applying to Maps that start tasks (P5). Each item runs `aws-sdk:glue:getTable`, then `aws-sdk:glue:batchCreatePartition`, with the partition's storage descriptor built by JSONata: the table's descriptor with `Location` = the table's location + `study_id=<id>/` (D4). A `Choice` fails the item if `Errors` holds any code other than `AlreadyExistsException`. Both Tasks have a timeout and retry `Glue.ConcurrentModificationException`, `Glue.InternalServiceException` and `Glue.OperationTimeoutException`.
- `KpiQuery` is `arn:aws:states:::athena:startQueryExecution.sync` with `QueryString: ${KpiQuery}`, `ExecutionParameters: ["'" & study_id & "'"]` and `WorkGroup: ${WorkGroup}`. The study id pattern (`[a-z0-9-]`) cannot carry a quote. `TimeoutSeconds` 900; it retries `Athena.TooManyRequestsException`.
- `Announce` and `AnnounceRefused` are `arn:aws:states:::events:putEvents` with `Source: ${EventSource}`, `DetailType: study.completed`, and the detail of R6.6 (status `completed`, `completed_with_failures` or `refused`). They retry `EventBridge.InternalException` and `EventBridge.ThrottlingException`.

## 7. Publish (R6)

### 7.1 Partitions

The six tables are `tripinfo`, `edgedata`, `gate_queue`, `stats`, `conflicts` (from `scenarios/schema/tables/`) and `runs` (M1 docs/50). Their names reach the template as `${Tables}` from M1's `tableSpecs()`, so a new table file is registered without editing the ASL. `conflicts` gets a partition even when SSM is off; an empty partition costs nothing.

### 7.2 KPI query (`workflows/sql/kpi.sql`)

One row per `variant_id` of the study, from the `sumo_sim` tables (Trino SQL, `study_id = ?`):

| Column | Unit | From |
| --- | --- | --- |
| `variant_id` | — | `runs` |
| `valid` | — | `runs.quality_gate.valid` |
| `background_time_loss_s` | s | `sum(time_loss)` over `tripinfo` rows whose `vtype` does not start with `delivery.` (OQ-5, OQ-8) |
| `delivery_trips`, `delivery_median_duration_s`, `delivery_p90_duration_s`, `delivery_waiting_s` | —, s, s, s | `tripinfo` rows whose `vtype` starts with `delivery.`; `approx_percentile`. Null until M5b (OQ-5) |
| `max_gate_queue_m` | m | `max(max_jam_length_in_meters)` over `gate_queue` (FS: longest queue on the gate approach) |
| `teleports`, `vehicles_inserted`, `vehicles_waiting` | — | `stats` |

The query computes per-run aggregates only. Joining a run to its baseline, grouping by plan and the seed statistics happen in the summary Lambda, where tests can reach them.

### 7.3 `summary.json` (`simkit.summary.Summary`, exported to `scenarios/schema/summary.schema.json`)

```json
{
  "schema_version": 1,
  "study_id": "...",
  "image_digest": "sha256:...",
  "counts": {"planned": 520, "completed": 518, "valid": 510, "invalid": 8, "failed": 2},
  "kpis": ["extra_delay_s", "max_gate_queue_m", "delivery_median_duration_s", "delivery_p90_duration_s", "delivery_waiting_s"],
  "plans": [
    {"plan_id": "…", "parameters": {"gate": "north", "...": "..."},
     "by_condition": {"dry": {"seeds": 10, "kpi": {"extra_delay_s": {"median": 0.0, "min": 0.0, "max": 0.0}}}},
     "worst_case": {"extra_delay_s": {"value": 0.0, "condition": "flash-flood-closure"}}}
  ],
  "cannot_tell_apart": [{"kpi": "extra_delay_s", "condition": "dry", "plans": ["…", "…"]}],
  "not_computed": {"queue_reaches_junction": "no approach length in the network bundle (OQ-7)"},
  "render": {"best": ["plan_id", "..."], "worst": ["..."], "by": "worst-case extra_delay_s (OQ-9)"},
  "labels": ["uncalibrated"]
}
```

The `uncalibrated` label stays until M8 (FS › Summary: results compare options; they are not forecasts).

## 8. Workflow stack (`infra/lib/workflow-stack.ts`; R8, R9)

`sumo-sim-<stage>-workflow`, in the stage Region; takes the network, data and compute stacks as props (M1 §1).

**Config additions** (`infra/config/<stage>.json`, validated by `lib/config.ts`):

```json
"workflow": {"toleratedFailurePercentage": 5, "childTimeoutSeconds": 7200, "spotRetries": 2, "logRetentionDays": 14},
"alerts": {"email": null}
```

`alerts.email` `null` means `budget.email` (OQ-10). `toleratedFailurePercentage` must be 0–100, `childTimeoutSeconds` 60–86,400, `spotRetries` 0–5, and `logRetentionDays` a CloudWatch value.

**Resources.**
- The state machine `sumo-sim-<stage>-study-runner`: `STANDARD`, from the template, logging `ERROR` with execution data off, to `/aws/vendedlogs/states/sumo-sim-<stage>-study-runner` (retention from config).
- Two `DockerImageFunction`s, `sumo-sim-<stage>-expand` and `sumo-sim-<stage>-summary`: memory 1024 MB, timeout 900 s, architecture from `tasks.architecture`, each with its own log group (`/aws/lambda/<name>`, retention from config).
- The SNS topic `sumo-sim-<stage>-alerts`, with an email subscription to the alert address (Ahmad confirms it once).
- Rule `sumo-sim-<stage>-study-failed`: source `aws.states`, detail-type `Step Functions Execution Status Change`, `detail.status` ∈ {FAILED, TIMED_OUT, ABORTED}, `detail.stateMachineArn` = this state machine (R9.1). Target: the topic, with an input transformer that names the study and the status.
- Rule `sumo-sim-<stage>-zero-valid`: source `sumo-sim.<stage>`, detail-type `study.completed`, `detail.valid_runs` = 0 (numeric) (R9.2). Target: the topic.
- The topic policy allows only these two rules to publish.
- Outputs: `StudyRunnerArn`, `AlertsTopicArn`.

**State machine role** (statements written out, no `grant*`; R8.4):

| Sid | Actions | Resources (conditions) |
| --- | --- | --- |
| RunSessionTask | `ecs:RunTask` | the session task definition family `…:task-definition/sumo-sim-<stage>-session:*` (`ecs:cluster` = the cluster) |
| TrackTasks | `ecs:DescribeTasks`, `ecs:StopTask` | `…:task/<cluster>/*` |
| TagTasks | `ecs:TagResource` | `…:task/<cluster>/*` (`ecs:CreateAction` = `RunTask`) |
| PassTaskRoles | `iam:PassRole` | the task and execution roles (`iam:PassedToService` = `ecs-tasks.amazonaws.com`) |
| SyncRules | `events:PutTargets`, `events:PutRule`, `events:DescribeRule` | `rule/StepFunctionsGetEventsForECSTaskRule`, `rule/StepFunctionsGetEventsForStepFunctionsExecutionRule` |
| ChildExecutions | `states:StartExecution`, `states:DescribeExecution`, `states:StopExecution`, `states:RedriveExecution` | this state machine and its executions, by name (no cycle: the name is fixed) |
| InvokeLambdas | `lambda:InvokeFunction` | the two functions |
| ReadVariants | `s3:GetObject` | `studies/*/variants*.jsonl` |
| AthenaQuery | `athena:StartQueryExecution`, `athena:GetQueryExecution`, `athena:GetQueryResults`, `athena:StopQueryExecution` | the workgroup |
| AthenaData | `s3:GetObject` on `results/*`, `runs/*`; `s3:ListBucket` (`s3:prefix` ∈ `results/*`, `runs/*`, `athena-results/*`); `s3:GetBucketLocation`; `s3:PutObject`, `s3:GetObject`, `s3:AbortMultipartUpload` on `athena-results/*` | the bucket |
| Catalog | `glue:GetDatabase`, `glue:GetTable`, `glue:GetPartition`, `glue:GetPartitions`, `glue:BatchCreatePartition` | catalog, `sumo_sim` and its tables |
| PutEvents | `events:PutEvents` | the default event bus |
| LogDelivery | `logs:CreateLogDelivery`, `logs:GetLogDelivery`, `logs:UpdateLogDelivery`, `logs:DeleteLogDelivery`, `logs:ListLogDeliveries`, `logs:PutResourcePolicy`, `logs:DescribeResourcePolicies`, `logs:DescribeLogGroups` | `*`. These actions take no resource ARN; Step Functions logging needs them. |

**Lambda roles** (R8.5):
- Expand: `s3:GetObject` on `studies/*/spec.yaml`, `inputs/net/*/manifest.json` and `worlds/*/manifest.json`; `s3:PutObject` on `studies/*/variants.jsonl`; `s3:ListBucket` (`s3:prefix` ∈ `studies/*`, `inputs/*`, `worlds/*`); its log group.
- Summary: `s3:GetObject` on `runs/*`, `studies/*/variants*.jsonl` and `athena-results/*`; `s3:ListBucket` (`s3:prefix` ∈ `runs/*`, `studies/*`, `athena-results/*`); `s3:PutObject` on `viewer-data/*`; `athena:GetQueryResults` and `athena:GetQueryExecution` on the workgroup; its log group.

`guardrails.ts` gains no new check; the workflow stack's tests run M1's `checkTemplate` and the tag and prefix checks of `app.test.ts` (R8.6).

## 9. The `sim` command (`cli/`; R7, R10)

`pip install -e sim -e cli` gives `sim`. Commands run with Ahmad's credentials; agents never run them against AWS.

```
sim --stage dev study start <spec.yaml>        validate + expand locally (count, cap, ids); upload spec.yaml; StartExecution
sim --stage dev study status <study_id>        executions (<id>, <id>-a2, …), map-run counts, run records found, summary key
sim --stage dev study rerun-failed <study_id> [--all]
                                               variants with no run record (or all, for the done-when re-run check) →
                                               studies/<id>/variants-a<N>.jsonl → StartExecution "<id>-a<N>" with variants_key
```

- Config comes from `infra/config/<stage>.json` (Region, account); resource names from the stack outputs (`describe-stacks`; R10.2).
- **start.**
  - If `studies/<id>/spec.yaml` exists with other bytes, refuse (R7.2); with the same bytes, carry on.
  - If an execution named `<id>` exists, report it: running, or closed with its status (R7.1). Step Functions returns the existing execution for the same name and input while it runs.
- **rerun-failed.** It refuses `allow_large` studies above 20,000 runs (OQ-12) and studies with nothing to re-run. N is the smallest free suffix.
- Tests stub `stepfunctions`, `s3` and `cloudformation` with `botocore.stub.Stubber`.

## 10. Failure handling

| What fails | Where it shows | Effect | Response |
| --- | --- | --- | --- |
| Invalid spec, too many runs, unknown site, missing network or world | Expand (Lambda error) | execution FAILED before any run; alert | fix the spec under a new study id (R7.2) |
| Spot interrupted or no Spot capacity | child Task | retried twice, then one on-demand attempt | none |
| A run fails deterministically (exit 1, 2, 3, 5) | child | 3 Spot attempts + 1 on-demand, seconds each (OQ-11) | counts toward the tolerated failures |
| More than 5% of runs fail | Map | execution FAILED; alert | fix the cause, then redrive: only failed children re-run |
| A run exceeds 2 h | child Task timeout | not retried; counted as failed | look at the run; raise `childTimeoutSeconds` |
| Two image digests, or an override config | Audit | `refused` event, execution FAILED; alert | new study id |
| Partition creation error other than "already exists" | RegisterPartitions | execution FAILED | redrive after fixing |
| KPI query fails | KpiQuery | execution FAILED; alert | redrive |
| Zero valid runs | Announce | zero-valid alert (the execution succeeds) | look at the quality gate in the run records |
| Same study started twice | CLI / Step Functions | the running execution is reported; no second one | none |
| Distributed Map or Lambda images unsupported in the Region | first deploy | stack fails | OQ-15 |

## 11. Silent failures that apply here (AGENTS §9)

- **An unregistered partition returns zero rows.** RegisterPartitions runs before the KPI query, and the summary compares the KPI rows with the audit's `completed` count: a mismatch fails `summarize` ("N completed runs, M KPI rows").
- **Step Functions log delivery is best effort.** The audit reads the run records, not the logs.
- **Insertion backlog and teleports.** Invalid runs are counted and left out of the KPIs (R6.5), never averaged in.
- **New in M4:**
  - **A missing run record looks like a slow run.** The audit counts missing records as failed only after the map has finished, so a run still being written cannot be miscounted.
  - **A spec edited under the same id.** Refused (R7.2), so `variants.jsonl` cannot drift from `spec.yaml`.
  - **Untagged Fargate spend.** `PropagateTags` on every RunTask (R5.6), asserted by the ASL test.
  - **A JSON key Athena cannot map.** A `runs` record whose shape differs from the generated columns returns NULL fields, not an error (PR #10 review). The summary checks that every completed run has a non-null `valid`.

## 12. Testing (R11)

| File | Asserts |
| --- | --- |
| `sim/tests/unit/test_study.py` | the model accepts the FS example (+`world_id`); 480 + 40 runs; baselines per condition × closure × seed; the cap and `allow_large`; duplicate ids refused; two expansions byte-identical; `variant-id-vectors.json` reproduced through `RunInput`; `plan_id` ignores only the seed |
| `sim/tests/unit/test_store_s3.py` | §4 cases with `Stubber` |
| `sim/tests/unit/test_import_light.py` | `simkit.study`, `simkit.summary` and `simkit.ids` import with `pyarrow` and `sumolib` blocked |
| `lambdas/expand/tests/` | recorded specs (valid, invalid field, over the cap, missing world, changed spec) against an in-memory S3 fake |
| `lambdas/summary/tests/` | `audit` on recorded run records (two digests, an override, missing records); `summarize` on a recorded KPI result: baseline join, medians, spreads, cannot-tell-apart, render picks, the row-count check; byte-identical output twice |
| `infra/test/asl.test.ts` | the template parses after substitution; every placeholder is supplied by the stack and every supplied one is used; every Task has `TimeoutSeconds` and a `Retry` with `JitterStrategy: FULL`; every Map has `MaxConcurrency`; the Distributed Map has `ToleratedFailurePercentage`; no top-level `Catch` reaches a `Fail`; both RunTask states set `PropagateTags` and pass only the two ids |
| `infra/test/workflow.test.ts` | the role statements of §8 exactly; the Lambda roles; the log group and level; both rules' patterns; the topic policy; M1's guardrails and tags; `MaxConcurrency` follows the quotas (200/200 → 200; Spot off → on-demand quota) |
| `cli/tests/` | start (new, same spec, changed spec, already running, closed), status, rerun-failed (`-a2`, `-a3`, nothing to re-run, `--all`), with `Stubber` |

Nothing in M4 runs Athena SQL locally; `kpi.sql` is first exercised by the golden study after the merge (§13).

## 13. Post-merge checks (Ahmad; the done-when)

1. Merge → `deploy-dev` deploys the workflow stack. Confirm the SNS subscription email.
2. `infra/scripts/upload-golden-inputs.sh dev`: M2's golden network and both golden worlds to `inputs/net/golden/v1/`, `worlds/golden-w1/` and `worlds/golden-w1-overload/` (OQ-4).
3. `sim study start scenarios/studies/golden-m4.yaml`. Conditions `[dry]`, 3 seeds, no deliveries or closures, so 3 baseline runs. Expect `SUCCEEDED`, 3 valid runs, six partitions, `summary.json`.
4. **Duplicate start:** run the same command again → the CLI reports the existing execution; no second one is created.
5. **Repeated run:** `sim study rerun-failed golden-m4 --all` → execution `golden-m4-a2`. Compare the bucket before and after: Parquet objects byte-identical (ETags), run records equal apart from `timing` (R7.5).
6. **Redrive and the failure alarm:** `sim study start scenarios/studies/golden-m4-redrive.yaml`. It has one closure with `enabled: [false, true]`; M2 refuses closures (exit 2), so half the runs fail and the map exceeds 5% → FAILED → the failure email. Redrive the execution: only the failed children run again (they fail again, which shows the redrive scope).
7. **Zero-valid alarm:** `sim study start scenarios/studies/golden-m4-overload.yaml` on `golden-w1-overload`. Every run is invalid (M2's golden overload test) → `study.completed` with `valid_runs: 0` → the zero-valid email.
8. Paste the outputs into `docs/60-evidence/m4-study-runner.md` through a follow-up PR.
