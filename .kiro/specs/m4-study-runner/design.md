# M4 Study runner: design

Stage 40 (plan, part 1). Requirement ids (R…), decisions (D…) and open questions (OQ-…) refer to `requirements.md`. "M1 §n" and "M2 §n" are sections of those modules' `design.md`.

## 1. Overview

```
sim study start spec.yaml            (Ahmad's machine: validate + expand locally, upload spec, StartExecution name = study_id, input {"study_id"})
        │
        ▼
sumo-sim-<stage>-study-runner        Step Functions Standard, QueryLanguage JSONata (D1)
  Mode?   a bad study id, or a name that does not fit the input ► Fail "InvalidExecutionInput" (R7.7)
        │ publish_only (sim study publish, D8) ─────────────► Audit (below); no runs
        │ variants_key in the input (rerun-failed, D8) ──► RunVariants
        │ neither (sim study start) ──► Expand   Lambda: spec.yaml → variants.jsonl (R4) ──► RunVariants
        ▼
  RunVariants   Distributed Map over the execution's variant list; results list → studies/<id>/map-results/ (R5, D5)
     └─ child (STANDARD, inline): Spot? → RunOnSpot (2 h) ─interrupted: wait (full jitter), back to Spot, at most 2 times─┐
                                                          └─any other failure, or timeout─► RunOnDemand (once) → {}  (P12)
        (the session task definition sets SIMKIT_DEADLINE_S = 2 h − margin, so a task ends itself before the state times out; §4.1)
  Audit          Lambda (summary, action audit) over the whole study's variants.jsonl: counts, digests, overrides (R6.1, R6.2, D3)
  Refused? ──── yes ──► AnnounceRefused → Fail "StudyRefused"   (a Choice, not a Catch; D3)
  RegisterPartitions   inline Map over the six tables: glue:getTable → glue:batchCreatePartition (R6.3, D4)
  KpiQuery       athena:startQueryExecution.sync, the study id bound to every `?` (R6.4, R6.8)
  Summarize      Lambda (summary, action summarize) → viewer-data/<study_id>/summary.json (R6.5)
  Announce       events:putEvents study.completed (R6.6; the zero-valid and late-runs rules read it) → Succeed
```

Failures anywhere propagate. Two states have a `Catch`, and neither leads to a `Fail` (R7.4): the child's Spot step, which leads through a `Choice` to another Task, and `RegisterPartitions`' `batchCreatePartition`, which catches only `Glue.AlreadyExistsException` and ends the item in a `Pass` (§6). A failed execution is redriven (Step Functions redrive) and re-runs only its failed children. A redrive restarts the failed state with its old input, so after a fix outside the execution (a partition, a Parquet file), or after a run that failed at the map, the study is published again with `sim study publish` (R7.6, §9).

## 2. Files

```
sim/simkit/study.py             StudySpec model, expand(spec) -> list[RunInput], plan_id(run)       (R1, R2)
sim/simkit/summary.py           Summary model (summary.json contract for M6)                         (R6.5)
sim/simkit/store.py             + S3Store, open_store(uri)                                           (R3)
sim/simkit/runner.py, errors.py + the run deadline (`--deadline-s` or `SIMKIT_DEADLINE_S`, exit 7 "deadline"),
                                  and a bounded stop of SUMO (SIGTERM, then SIGKILL after 20 s)       (R3.5, R3.6)
sim/simkit/schema_export.py     + study-spec.schema.json, summary.schema.json
sim/simkit/cli.py               + `simkit expand --spec FILE` (prints variants.jsonl; local use)
sim/pyproject.toml              + boto3 (exact pin)                                                   (OQ-2)
sim/requirements.lock           + boto3 and its dependencies, with hashes (image)
sim/tests/unit/test_study.py    expansion, vectors, the FS example count, determinism
sim/tests/unit/test_store_s3.py S3Store against botocore's Stubber
sim/tests/unit/test_summary_model.py, test_import_light.py, test_cli_expand.py, test_deadline.py, test_golden_studies.py
sim/requirements.in             + boto3 (the lock's input; must match pyproject.toml)
sim/tools/check_golden_m4.sh    the golden studies and §14's SUMO case, run in the image (task 13)
scenarios/schema/study-spec.schema.json, summary.schema.json   (generated)
scenarios/studies/golden-m4.yaml           the post-merge golden study (OQ-4)
scenarios/studies/golden-m4-twin.yaml      the same runs under another study id (the repeated-run check)
scenarios/studies/golden-m4-overload.yaml  the zero-valid-runs alarm check
scenarios/studies/golden-m4-redrive.yaml   the redrive check (half its runs fail)
scenarios/studies/golden-m4-spot.yaml      the redrive spec under its own id, for the first study with Spot on

lambdas/expand/                 pyproject.toml (dev: pytest, ruff), sumo_expand/handler.py, Dockerfile, tests/
lambdas/summary/                pyproject.toml, sumo_summary/{handler.py (audit, summarize), kpi.py}, Dockerfile, tests/
lambdas/requirements.lock       pydantic, PyYAML, setuptools (+ dependencies), with hashes, for both images (OQ-1)
lambdas/checks.sh               CI's "Lambda and CLI tests" step, locally in python:3.12-slim
lambdas/summary/tests/test_kpi_sql.py   kpi.sql against the table schemas
.dockerignore                   the Lambda images' build context: everything out except the four paths in §5

workflows/study-runner.asl.json the state machine template with ${placeholders} (R8.1)
workflows/sql/kpi.sql           the per-variant KPI query, one `?` per table reference, each bound to the study id

infra/lib/workflow-stack.ts     state machine, roles, Lambdas, log groups, SNS topic, three rules
infra/lib/compute-stack.ts      + SIMKIT_DEADLINE_S on the session container (§4.1)
infra/lib/config.ts             + workflow, alerts blocks; runDeadlineSeconds(config)
infra/config/dev.json           + workflow, alerts blocks
infra/lib/app.ts                + WorkflowStack
infra/test/asl.test.ts          AGENTS §7 checks on the template                                    (R11.1)
infra/test/workflow.test.ts     the stack: role statements, rules, log group, guardrails             (R11.3)
infra/test/compute.test.ts      + the session container's SIMKIT_DEADLINE_S                           (R3.5)
infra/test/config.test.ts, fixtures/config.json   + the workflow and alerts blocks
infra/test/jsonata.test.ts      the template's JSONata evaluated locally with the `jsonata` package    (§6)
infra/package.json              + jsonata (dev dependency, exact pin)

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
    worlds: dict[Name, Name]              # condition -> world_id (D7, R1.5), until M4b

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

Model validators check that `scenario.worlds` has exactly the keys in `conditions` (R1.5), and that `study_id` does not end in `-a` followed by digits (`-a[0-9]+$`), because `<study_id>-a<N>` names a study's later executions (R1.3, R7.3, R7.6).

**Count first** (`count_runs(spec) -> int`): the number of runs is computed by arithmetic before any run is built:
`conditions × seeds × closure combinations × (delivery combinations + 1)`, or `conditions × seeds × closure combinations` with no deliveries.
Over 5,000 without `allow_large` → refuse, naming the count (R2.3). A huge `seeds: N` is refused there, before it can fill the Lambda's memory.

**Expansion** (`expand(spec) -> list[RunInput]`):

1. Seeds: `range(1, N + 1)` or the list as given.
2. Delivery grid: the Cartesian product of every swept field of every `DeliverySpec`, in spec order; each combination is a `list[DeliveryRun]`. No deliveries → no delivery runs.
3. Closure grid: the product of every closure's `enabled` values; each combination is a `list[ClosureRun]`. No closures → one empty combination.
4. Runs: for each condition × delivery combination × closure combination × seed, a `RunInput(baseline=False, …)`. Then for each condition × closure combination × seed, one baseline `RunInput(baseline=True, deliveries=[])` (R2.2).
5. `scenario` → M2's `Scenario` with `condition` set and `world_id = scenario.worlds[condition]`; `render = False` on every run (M7 sets it on its re-runs; the id ignores it, R2.6).
6. `variant_id = ids.variant_id(run)`, then `study_id` set. Duplicate ids → `InvalidInput` naming both runs (R2.5).
7. Output: runs sorted by `variant_id`; `to_jsonl(runs)` writes each as `model_dump_json(exclude_defaults=False)` on one line (R2.4).

`plan_id(run)` = the first 12 hex characters of SHA-1 over the canonical JSON of `ids.variant_params(run)` without `seed`, `scenario.condition` and `scenario.world_id` (R6.5). Two runs share a plan when they differ only in seed and condition, since a condition brings its own world (D7). So one plan spans every condition, and its worst case across conditions can be computed (FS › Summary). Baseline runs form their own plans, one per closure setting, with `baseline: true`.

The full spec's example (with `worlds` added) expands to 480 delivery runs and 40 baselines (R11.4). A test pins that, the `variant-id-vectors.json` round trip through `RunInput`, and the byte-identity of two expansions.

## 4. S3 store (`simkit/store.py`; R3)

```python
def open_store(uri: str) -> Store:        # file:// → LocalStore (unchanged); s3://<bucket> → S3Store;
                                          # s3://<bucket>/<path> and any other scheme → exit 2, so M2's tests of
                                          # "s3://bucket/prefix" stay unchanged

class S3Store:
    def __init__(self, bucket: str):      # client: boto3 "s3", region from AWS_REGION, retries {"mode": "standard", "max_attempts": 5}
    def exists(key)        # list_objects_v2(Prefix=key, MaxKeys=1): the key listed → True; nothing → False;
                           # AccessDenied → InputAccessDenied(key)
    def read_bytes(key)    # get_object; on 404, or on 403 where exists(key) is False → MissingInput(key) (M2's class: exit 3, "missing_input");
                           # on 403 where the key exists or cannot be listed → InputAccessDenied(key) (new: exit 3, class "access_denied")
    def download(key, dest)
    def put_file(key, src) / put_bytes(key, data)   # put_object (atomic per key); same prefix check as LocalStore (results/, runs/);
                                                    # failure after retries → StoreWriteFailed (exit 6)
```

- No account, Region or bucket literal: the bucket comes from `--store s3://<bucket>`, which the state machine builds from `${Bucket}`; the Region from `AWS_REGION`, which ECS sets.
- The task role (M1 §7) reads `inputs/`, `studies/` and `worlds/`, with `ListBucket` limited to those prefixes. It may write `results/`, `runs/`, `viewer-data/` and `worlds/`. The S3 store writes only `results/` and `runs/`, by the same prefix check as the local store (OQ-20).
- `exists()` lists rather than heads. Under a prefix-conditioned `ListBucket`, a `HeadObject` on a missing key may answer 403, not 404 (the condition key `s3:prefix` is not set on `HeadObject`). A `ListObjectsV2` call with `Prefix` = the key does carry `s3:prefix`, so it tells "missing" from "denied" (R3.3). The unit tests cover both branches. No golden study reads a missing key, so AWS first confirms the branch when a real run meets one.
- Tests use `botocore.stub.Stubber`: 200, 404, 403, a write that fails then succeeds, a write that keeps failing (exit 6), and the prefix refusal. No AWS call.

### 4.1 Run deadline (R3.5, R3.6, R5.3)

- **Where N comes from.** `simkit run` takes the deadline from `--deadline-s N`, or, without the flag, from the environment variable `SIMKIT_DEADLINE_S`. With neither, there is no deadline and simkit behaves as in M2 (local runs, the golden test).
- **In AWS.** The session task definition sets `SIMKIT_DEADLINE_S` = `childTimeoutSeconds − deadlineMarginSeconds` (`runDeadlineSeconds(config)`, §8), so every task has it and the state machine passes only the two ids (R5.5, AGENTS §4). The world task definition (M4b) does not get it.
- **What the deadline covers.** The clock starts when simkit starts.
  - If the deadline has passed before SUMO starts, simkit exits **7** without starting SUMO.
  - If it passes while SUMO runs, simkit stops SUMO (the bounded stop below), writes no table and no record, and exits **7** (`DeadlineReached`, class `deadline`, "retry helps: rarely").
  - Once SUMO has exited, the deadline no longer applies. The tables and the record are uploaded, record last, so a finished simulation is never thrown away because its uploads were late.
- **Bounded stop (R3.6).** M2's runner sends SUMO SIGTERM and then waits with no time limit (`runner.py`, `on_term`). M4 bounds it: SIGTERM, then SIGKILL if SUMO has not exited within 20 s. The same stop serves SIGTERM from ECS (a Spot interruption) and the deadline. ECS sends SIGKILL itself after the container's stop timeout, 30 s by default according to the ECS task definition documentation (§14); 20 s stays under it. The 20 s is a process-stop setting, not traffic data (OQ-23).
- **After exit 7.** A run stopped at its deadline leaves only its work folder behind; its keys in the bucket are untouched.
- **Tables without a record.** A SIGTERM during the uploads (a Spot interruption) can still leave some tables with no record, as in M2. Every reader goes through the run records: the audit counts records (§5.2), and `kpi.sql` takes its rows from `runs` (§7.2), so such tables never reach the KPIs. A later attempt overwrites them with the same bytes (AGENTS §4). An ad-hoc Athena query that reads a table without joining `runs` can still see them.
- **Renders.** M7's re-runs use the session task definition, so the deadline applies to them too. M7's spec decides whether renders need a longer one.
- **The margin.** It covers what happens outside simkit's clock but inside the state's: task placement, the image pull, the uploads, and the container's stop (SUMO's part bounded at 20 s). So the task normally ends, and Step Functions sees `States.TaskFailed`, before the state's own timeout. The deadline is also what ends the task when the state does time out: Step Functions documents stopping a `.sync` task when the execution is aborted, not when a state times out (§14).
- **The backstop.** If start, uploads and stop take longer than the margin, the state's timeout fires first. The on-demand attempt can then start while the Spot task is still stopping. Both write the same tables with the same bytes (AGENTS §4, R7.5; §13 step 5 checks this across two runs in AWS). Their run records differ only in `timing`, as M2 designed them (the statistic output's wall-clock values go to the record's `timing` block, never to a table), and whichever lands last stays. So the overlap costs Fargate time and leaves the tables right. A record that lands less than 5 s before the KPI query's submission, or after it is left out of that summary as late, and the late-runs email says to publish again (§5.2, R9.3). One that lands after `summarize` has listed the records counts as failed in that summary, with no email; `sim study status` shows it and says to publish again (§9). Nobody has measured a task's start in the account yet: the first golden study records it (§13), and the fix is a larger margin.
- **Runs that need longer.** A run that needs between N and 7,200 s of simkit time, which the 2-hour timeout alone would have let finish, now fails at its deadline. The response is a larger `childTimeoutSeconds` (§10).

## 5. Lambdas (R4, R6; OQ-1)

Both are container-image Lambdas: `lambdas/<name>/Dockerfile` on `public.ecr.aws/lambda/python:3.12` pinned by digest. Each installs `lambdas/requirements.lock` with `--require-hashes` (the lock includes `setuptools` at M2's pin, so nothing is downloaded unhashed), then simkit from `sim/` with `--no-deps --no-build-isolation` (no pyarrow, no SUMO), then its handler package. boto3 comes with the Lambda base image, whose version AWS does not publish; the handlers use only long-standing calls (`get_object`, `put_object`, `list_objects_v2`, `get_query_results`, `get_query_execution`), and task 6 prints the version in the pinned image into docs/50. Each Lambda has its own package name (`sumo_expand`, `sumo_summary`), so CI, which installs both into one environment, cannot import the wrong `handler`. The image's command is `sumo_expand.handler.handle` or `sumo_summary.handler.handle`. Both images build from the repository root. A root `.dockerignore` keeps only `sim/simkit`, `sim/pyproject.toml`, `lambdas/` and `scenarios/schema/` (`*`, then a `!` line for each). The local `docker build -f lambdas/<name>/Dockerfile .` and the CDK `DockerImageFunction` (ignore mode `DOCKER`, which reads that file) therefore see the same context. No other image builds from the root: M1's smoke image and M2's sim image have their own folders. A test imports `simkit.study`, `simkit.summary` and `simkit.ids` with `pyarrow` and `sumolib` blocked, to prove the Lambda needs neither.

### 5.1 Expand (`lambdas/expand/sumo_expand/handler.py`)

Input `{"study_id"}`. Output `{"variants_key", "runs", "baselines"}` (R4.3).

1. Read `studies/<study_id>/spec.yaml`, parse YAML with `yaml.safe_load`, validate `StudySpec`. The spec's `study_id` must equal the input's.
2. Check that the network manifest `inputs/net/<region>/<network_version>/manifest.json` exists, that its `region` and `version` match, and that it lists the site. Then, for each condition, check `worlds/<world_id>/manifest.json`:
   - it exists;
   - its `world_id`, `region`, `network_version`, `population_version` and `condition` match the runs;
   - its `depart_range_s` covers the run interval, which M2's `timewin.window_to_sumo` computes from the study window.

   These are M2's run-time manifest checks (`bundles.py`), done once before any task starts (R4.2). M2's other checks, that the world has departures at all and that they lie inside its declared `depart_range_s`, need the routes file and stay at run time.
3. Each key is first checked with `list_objects_v2(Prefix=key, MaxKeys=1)`, as `S3Store.exists()` does (§4). Under the role's prefix-conditioned `ListBucket`, a `GetObject` on a missing key may answer 403 rather than 404 (not documented, §14). A missing key raises `MissingInput(key)`, naming it.
4. `expand(spec)`; write `studies/<study_id>/variants.jsonl`. If the key exists with the same bytes, write nothing (a Lambda retry or a redrive). With other bytes, fail: the spec changed under the same id (R7.2).
5. Errors raise with the field or key named; the Lambda's error type becomes the Step Functions error (`InvalidSpec`, `MissingInput`), and the execution fails before any run (R4.2).

### 5.2 Summary (`lambdas/summary/sumo_summary/handler.py`)

**`audit`** — input `{"study_id"}`:
- read the whole study's list, `studies/<id>/variants.jsonl`, whatever subset this execution ran (D3); list `runs/study_id=<id>/`; read each record (thread pool), validate `RunRecord`;
- `failed` = variants with no record (M2 OQ-14); `valid` / `invalid` from `quality_gate.valid`;
- `digests` = distinct `build.image_digest`; `overrides` = records with `run_config_source: override`;
- `refused` = more than one digest, or any override, with `cause` naming them (R6.2).
- Output: `{"completed", "valid", "invalid", "failed", "digests", "refused", "cause"}`; never the records.

**`summarize`** — input `{"study_id", "query_execution_id"}` (the whole study, D3):
- read `studies/<id>/spec.yaml` for the render counts (`render.best`, `render.worst`), which no run carries;
- read the KPI rows (`athena:GetQueryResults`, paginated), one row per `variant_id` (§7.2);
- list `runs/study_id=<id>/` again and read the records. These, not the audit's counts, are the summary's completed runs, because a record can land after the audit (§4.1, the backstop). A record is late unless its `LastModified` is at least 5 s before the KPI query's submission time (`athena:GetQueryExecution`, rounded down to the second). S3 may give `LastModified` only to the second (§14), and the two times come from different services, so the margin keeps a record that the query may have missed from counting as not late. The 5 s is a timing setting, not traffic data. The query may or may not have read a late record, perhaps with only some of its tables, so the record is left out of this summary together with its KPI row, if Athena returned one, and counted in `counts.late`; `sim study publish` includes it later. A late baseline counts as missing for this summary, so its delivery runs are `no_baseline` until then. A record that an overlapping attempt rewrites after the submission (§4.1) also counts as late, although the query read its first version; the rewrite has the same tables, and `sim study publish` settles it. In the normal flow, the task's stop, the audit and the partition registration all come between a run's record and the query, so a record should be late only when its task outlived its state (§4.1); the first study's `counts.late` of 0 confirms the gap (§13 step 3). If the records show a second image digest or an override, `summarize` fails with the audit's cause (R6.2);
- check the rows (R6.7): once the late records' rows are dropped, the KPI rows and the records that are not late name the same variants, one KPI row each; every KPI row's `valid` (read by Athena through the OpenX SerDe) is non-null and equals the record's `quality_gate.valid`; every `rows_<table>` is a number (NULL means the query is wrong) and equals the record's `tables.<table>.rows`, or 0 for a table the record does not list. Any mismatch fails `summarize`, naming the run and the table. After the fix, `sim study publish` runs the publish steps again (§9). If the S3 and Athena clocks ever differed by more than the margin, a record could count as not late and still be missed. The check would then fail, naming the run, and `sim study publish` would repair the summary;
- join each run to its record's `variant` to get plan, condition, closures, seed and the baseline flag;
- extra delay (OQ-8) = the run's `background_delay_s` minus that of the baseline with the same condition, closures and seed. When that baseline is invalid or has no record, only the run's extra delay is null: it is left out of the extra-delay statistics and counted as `no_baseline`, while the run's other KPIs, which do not depend on the baseline, still count (R6.5). The extra delay is a lower bound when, against its baseline, the run has:
  - more background vehicles still waiting to enter, since those are missing from `tripinfo`;
  - more background vehicles still driving at the end (`background_unfinished`, §7.2), since their `time_loss` stops at the run's end;
  - or more teleports, since a teleported vehicle skips part of its jam.

  Background waiting = `vehicles_waiting` − (the run's deliveries due − its `delivery_trips`), with a null `delivery_trips` read as 0, so the run's own lorries still waiting to enter do not count. (`vehicles_waiting` counts vehicles not yet inserted; a lorry queued at the gate is already inserted, and is in `tripinfo`.) `vehicles_waiting` counts only vehicles due before the run's end (M2 docs/50, task 6 (b)), and SUMO's last step is one step length before the end. So "the run's deliveries due" is the number of deliveries that depart at or before the run's last step, all in SUMO seconds:
  - the run's end is the record's `sumo.end_s`, and the step length is the record's `sumo.options["--step-length"]`, or SUMO's default of 1 s when the option is absent, as it is in M2's runs. M2's record keys every option with its `--` prefix (`assemble.py` builds `options={f"--{k}": v ...}`);
  - delivery k of a `DeliveryRun` (k from 0 to `count` − 1) departs at `timewin.hhmm_to_seconds(first_departure)` + k × `headway_min` × 60 s; `first_departure` is Malaysia local time, as is SUMO's clock in these runs (M2 §5), and when the window crosses midnight (its end is earlier than its start) and `first_departure` is earlier than the window's start, 86,400 s are added, as M2's `timewin.window_to_sumo` does for such a window's end. In a window that does not cross midnight, a `first_departure` before the start keeps its value, and is not due (below);
  - it is due when `sumo.begin_s` ≤ that time ≤ `sumo.end_s` − the step length. SUMO drops a departure before `begin` with no warning (M2 docs/50, "Departures before the session's begin"), so such a delivery is neither waiting nor in `tripinfo`. How SUMO 1.28 treats a departure that falls between two steps (a `headway_min` that is not whole seconds) has not been checked; M5b checks it in the image before it relies on such headways.

  A negative result means the schedule and `tripinfo` disagree, so `summarize` fails, naming the run. Until M5b every delivery run exits 2 (OQ-22), so no M4 run uses this count; M5b, which builds the delivery schedule, confirms it. A NULL `background_unfinished` (a run with no `tripinfo` rows) counts as 0. `background_unfinished` needs unfinished trips in `tripinfo`, so `summarize` fails, naming the run, when a record's `sumo.options["--tripinfo-output.write-unfinished"]` is not `"true"`: with it off, the count would read 0 with no error. M2's packaged run config sets it.

  The flag is a sign, not a guarantee. Equal counts can still hide an understatement: the same number of vehicles still driving at the end, held longer in a lorry queue in the run than in its baseline, leaves the flag off. M5b's delivery runs are the first to have an extra delay, and M5b revisits the rule (OQ-8). Two candidates: the accumulated wait of vehicles still waiting, which SUMO's statistic output gives (M2's `trip_depart_delay_waiting`), and a drain period after the window, so vehicles can finish. An extra-delay statistic is marked `lower_bound: true` when any run in it is (OQ-8). A delivery statistic has its own rule, in the delivery bullet below;
- per plan and condition: each KPI's median and spread (min to max) across the valid runs' seeds; "cannot tell apart" between two plans on a KPI when the gap between medians is not larger than the wider spread (OQ-6);
- delivery statistics (Ahmad's decision of 29 Dec 2026 on ticket #85, answer 1(b); OQ-29; the summary does this once task 15 is built). The statistic of each delivery KPI (`delivery_median_duration_s`, `delivery_p90_duration_s`, `delivery_waiting_s`) runs over the valid runs that have a value for it. A run has no value where the KPI query returns NULL, as it does for a run with no `delivery.` row in `tripinfo` (§7.2). Such a run is left out of the statistic, and `seeds` still counts it (§7.3). The rule, in the words of the option Ahmad chose: the statistic is marked `lower_bound: true` "when a run in it, or a valid run left out of it, has a delivery that is due and not finished in `tripinfo`".
  - **Which runs.** Every valid run of the plan under the condition is either in the statistic or left out of it, so the rule reads all of them. Invalid, failed and late runs are in neither group and mark nothing.
  - **Which deliveries.** "Due" is the run's deliveries due, as counted above for background waiting. A run has a delivery that is due and not finished in `tripinfo` in two cases:
    - it has fewer `delivery.` rows than deliveries due (`delivery_trips`, a null read as 0, is below the deliveries due): a lorry still waiting to enter has no row;
    - or it has a `delivery.` row whose `finished` is false (`delivery_unfinished` is above 0, §7.2): a lorry still driving at the run's end.

    A NULL `delivery_unfinished` (a run with no `tripinfo` rows) counts as 0. A KPI row that has no `delivery_unfinished` column at all fails `summarize`, naming the run and the column (OQ-32): its rows then come from a `kpi.sql` older than the summary Lambda, and read as 0 the count would hide a lorry still driving with no error. `sim study publish` starts a new execution, which runs the current query (§9). Such a row would come from an execution that started before the deploy of task 15: one still running at the deploy, or one redriven after it. Whether Step Functions keeps such an execution on the definition, and so on the query, it started with was not opened in AWS's documentation for this revision; it is to be confirmed in task 15, and the check is safe either way. The count needs unfinished trips in `tripinfo`, like `background_unfinished`; the check above, that the record shows `--tripinfo-output.write-unfinished` as `"true"`, covers it.
  - **What the flag marks.** The statistic rests on fewer lorries than were due, or on a trip cut off at the run's end; with a run left out, it also rests on fewer runs than `seeds`. A lorry that never entered is missing from the statistic, and a lorry still driving counts with its duration so far. By the ticket's reading, the lorries that never entered are the late ones, so the plan looks better than it is (ticket #85; AGENTS §9, insertion backlog).
  - **What it does not.** Like the extra delay's flag, it is a sign, not a guarantee.
    - It does not say how many lorries or runs are missing: the decision adds no count to the summary (§7.3).
    - It compares nothing with a baseline: one such delivery in one valid run marks the statistic.
    - It does not show a planned departure that is not due (above): such a delivery is neither waiting nor in `tripinfo`, and the rule does not count it.
    - It only marks. The statistic's median and spread, the plan's worst case, "cannot tell apart" and the render picks are computed as they are without it.
  - **A statistic with no value.** When no valid run has a value, the statistic is null (`not computed until M5b`, §7.3). Whether it then carries the mark is open (OQ-30). Until that is answered, a null delivery statistic keeps `lower_bound: false`, as before the decision.
  - **The other KPIs.** The rule changes neither `max_gate_queue_m`, whose statistic is never marked, nor the extra delay's own rule above;
- worst case (FS › Summary, "a delivery plan recommended on its worst case"; FS › Scenario conditions; Ahmad's decision of 29 Dec 2026 on ticket #85, answers 2(b) and 3(a); OQ-29). A plan's worst case on a KPI is the highest median among the plan's conditions. `summary.json` gives it as `worst_case.<kpi>`, with that median (`value`) and the condition that has it (`condition`), for every KPI in the summary's `kpis` list, `extra_delay_s` included, and for baseline plans too. No sentence of this spec defined it before: "the highest median" is what the build chose (M4 docs/50, deviation 10), the ticket's questions describe it, and the decision builds on it. The plan's conditions are the keys of its `by_condition`: every condition under which the plan has a planned run, whatever the run's status. Expansion crosses every plan with every condition (§3), so they are the study's conditions.
  - **Null when a condition has no value (2(b)).** In Ahmad's words: "The worst case is null when a condition of the plan has no value for that KPI." A condition has no value when its statistic for the KPI is null. `value` and `condition` are then both null, so the worst case names no condition (P14); the condition without a value is the one whose statistic carries a `null_reason` (§7.3). The cases:
    - any KPI: a condition with no valid run (`no valid run`). Its runs may be invalid, failed or late; a late run is left out only until `sim study publish`;
    - `extra_delay_s`: a condition where no valid run has a valid baseline (`no valid baseline`); and every condition of a baseline plan (`reference`), so a baseline plan's worst case on the extra delay is always null;
    - a delivery KPI: a condition where no valid run has a value (`not computed until M5b`). A baseline plan has no delivery, so its worst case on each delivery KPI is always null;
    - `max_gate_queue_m` has no case of its own: a valid run with no gate queue rows fails `summarize`.

    That 2(b) covers `extra_delay_s` rests on the option's words, "`worst_case` of `extra_delay_s` changes with it unless you say otherwise", and on the decision, which makes no exception. The sentence on ticket #85 that says so is a note by Claude Code, not Ahmad's words. Before the decision, the worst case skipped a condition with no value, and was null only when no condition had one; the built summary still does, until task 15 is built.
  - **Ties (3(a)).** In Ahmad's words: "On a tie, keep the first in sorted order". When two or more conditions have the same highest median, the worst case names the first of them by condition name. The names are sorted as strings, character by character by code point (Python's `sorted`), not by an alphabet's rules: `Storm` comes before `dry`. With 66.0 under `dry` and under `storm`, the worst case names `dry`. The code does this already, so 3(a) changes none. The medians compared are the statistics' medians as `summary.json` holds them, already rounded to two decimals (below), so two medians that round to the same value tie;
- render picks: best and worst delivery plans by worst-case extra delay across conditions (OQ-9); baseline plans are never picked, and a plan whose worst case is a lower bound is never picked as best. Under 2(b), a delivery plan with a condition that has no extra delay has a null worst case, and neither the decision nor OQ-9 says how such a plan is picked (OQ-31). Until that is answered, the picks stay as the summary made them before the decision:
  - a delivery plan is ranked by the highest extra-delay median among its conditions that have one. Where every condition has one, that is the `value` of its worst case;
  - a plan with a condition that has no extra-delay median is never picked as best, as a plan with a lower bound under any condition is not (M4 docs/50, deviation 14). It can be picked as worst;
  - a plan with no extra-delay median under any condition is not picked;
  - ties go by plan id (OQ-9);
  - the picks read the extra-delay statistics only, so a delivery statistic's `lower_bound` does not change them;
- empty cases never raise: with no valid run, or no record at all, `summary.json` is still written, with `seeds: 0`, null medians and spreads, no render picks, and `image_digest` null when there is no record. The execution then reaches `Announce`, so a study with zero valid runs gets the zero-valid alert (R9.2), not a failure;
- write `viewer-data/<study_id>/summary.json` (§7.3); output `{"summary_key", "valid", "invalid", "failed", "late"}`, counted from these records; `Announce` sends these counts (R6.6).

Both actions are pure functions of what they read: same inputs, same bytes out (R7.5). Floats are rounded as M2 rounds tables (two decimals), and plans and conditions are sorted.

## 6. State machine (`workflows/study-runner.asl.json`; R5–R8)

`QueryLanguage: "JSONata"`. The file is a template: CDK reads it and passes `DefinitionSubstitutions`. Numbers and lists are unquoted placeholders, so the test substitutes typed values before parsing (R11.1).

| Placeholder | From |
| --- | --- |
| `${Bucket}` | data stack bucket |
| `${Cluster}`, `${SessionTaskDefinition}` (family ARN, no revision) | compute stack |
| `${Subnets}` (JSON list), `${SecurityGroup}` | network stack |
| `${SpotEnabled}` (`true`/`false`) | `fargateSpot` |
| `${MaxConcurrency}` | `floor(quota / (tasks.session.cpu / 1024))`, at least 1, where `quota` is `min(quotas.fargateSpotVcpu, quotas.fargateOnDemandVcpu)` while Spot is on (P11) and `quotas.fargateOnDemandVcpu` while it is off; then capped by `workflow.maxConcurrency` when set (R5.2, OQ-19, P9). This lets one study's on-demand attempts fit the on-demand quota. The quota is account-wide, so other studies, world tasks (M4b) and other POCs can still use it up; a task that cannot be placed fails its run, which counts toward the tolerated failures and is retried by a redrive. |
| `${ToleratedFailurePercentage}` | `workflow.toleratedFailurePercentage` (5) |
| `${ChildTimeoutSeconds}` | `workflow.childTimeoutSeconds` (7200) |
| `${SpotRetries}` | `workflow.spotRetries` (2) |
| `${ExpandFunction}`, `${SummaryFunction}` | this stack |
| `${WorkGroup}`, `${GlueDatabase}`, `${Tables}` (JSON list) | data stack |
| `${KpiQuery}` (JSON-escaped string) | `workflows/sql/kpi.sql` |
| `${KpiParameterCount}` | the number of `?` in `kpi.sql`, counted by the stack (R6.8) |
| `${EventSource}` | `sumo-sim.<stage>` |

**Data flow between the top-level states.** A state's input is the previous state's output, so every top-level state after `Mode` takes the study id from `$states.context.Execution.Input.study_id`, never from `$states.input`. `Mode` is the first state, so its input is the execution input.

| State | Arguments (JSONata) | Output / Assign |
| --- | --- | --- |
| `Mode` (Choice) | Rules in order; the first match wins. Each of (1)–(7) → `BadInput`, a `Fail` with error `InvalidExecutionInput`, reached through the `Choice`, not a `Catch` (R7.7). Written out below the table:<br>(1) the study id is not a string;<br>(2) it breaks M2's pattern or ends in `-a<N>` (R1.3);<br>(3) the execution name is neither the study id nor the study id + `-a<N>`, N from 2 with no leading zero, as the CLI numbers them;<br>(4) `publish_only` is present but not the boolean `true`, or comes with `variants_key`;<br>(5) the name is the study id, and the input has `variants_key` or `publish_only` (a start carries neither);<br>(6) the name is `<id>-a<N>`, and the input has neither (a rerun or publish carries one);<br>(7) `variants_key` is not `studies/<id>/variants-a<N>.jsonl` with the name's N.<br>Then `publish_only` → `Audit`; `variants_key` → `RunVariants`; otherwise → `Expand` | input passed on |
| `Expand` | `Payload: {"study_id": <id>}` | `Output: $states.result.Payload` (has `variants_key`) |
| `RunVariants` | `ItemReader` key `$states.input.variants_key` (from Expand's output, or from a rerun's execution input) | `Output: {}` |
| `Audit` | `Payload: {"action": "audit", "study_id": <id>}` | `Assign: {"audit": $states.result.Payload}` |
| `Refused?` (Choice) | `$audit.refused` → `AnnounceRefused` | — |
| `RegisterPartitions` | `Items: ${Tables}`; each item reads the table name and `<id>` | `Output: {}` |
| `KpiQuery` | `QueryString`, `QueryExecutionContext: {"Catalog": "AwsDataCatalog", "Database": "${GlueDatabase}"}`, `WorkGroup`, `ExecutionParameters` (below) | `Assign: {"queryExecutionId": $states.result.QueryExecution.QueryExecutionId}`. The `.sync` output's shape is not documented by AWS; the first study confirms it (§13 step 3) |
| `Summarize` | `Payload: {"action": "summarize", "study_id": <id>, "query_execution_id": $queryExecutionId}` | `Assign: {"summary": $states.result.Payload}` |
| `Announce` | one entry, `Source: ${EventSource}`, `DetailType: study.completed`, `Detail` from `$summary` (below) | — |
| `AnnounceRefused` | the same entry with `status: "refused"` and counts from `$audit` | — |

`Mode`'s rules, written without the JSON string escaping (`$i` stands for `$states.input`, `$n` for `$states.context.Execution.Name`; the template spells both out):

```
(1) $not($type($i.study_id) = "string")
(2) $not($contains($i.study_id, /^[a-z0-9][a-z0-9-]{0,63}$/)) or $contains($i.study_id, /-a[0-9]+$/)
(3) $not($n = $i.study_id
      or ($substring($n, 0, $length($i.study_id)) = $i.study_id
          and $contains($substring($n, $length($i.study_id)), /^-a([2-9]|[1-9][0-9]+)$/)))
(4) $exists($i.publish_only) and ($i.publish_only != true or $exists($i.variants_key))
(5) $n = $i.study_id and ($exists($i.variants_key) or $exists($i.publish_only))
(6) $n != $i.study_id and $not($exists($i.variants_key) or $exists($i.publish_only))
(7) $exists($i.variants_key)
      and $i.variants_key != "studies/" & $i.study_id & "/variants" & $substring($n, $length($i.study_id)) & ".jsonl"
```

Step Functions refuses a second execution with the same name, and that is what stops a study from running twice (AGENTS §4). So the name must fit the input. A start runs under the study id. A rerun or publish runs under `<id>-a<N>` and carries its own input, and a rerun's variant list is the one its name gives. An execution started outside the CLI under another name, or a `-a<N>` name carrying a start's input, would run the whole study a second time, so it fails here. Rule (1) comes first, so the later rules only ever see a string id.

One overlap is left: a rerun or publish started by hand while another execution of the study runs passes `Mode`, and only the CLI's running check (R7.3, R7.6) stops it. A publish in the middle of runs would count the runs still in flight as failed. A redrive resumes at its failed state, so it does not pass through `Mode` again.

The `study.completed` detail (R6.6) is `{"study_id", "execution", "status", "valid_runs", "invalid_runs", "failed_runs", "late_runs"}`. `execution` is `$states.context.Execution.Name`. `status` is `refused`, `completed_with_failures` (when `failed_runs` > 0) or `completed`. `late_runs` is `$summary.late`, and 0 in `AnnounceRefused`, since the audit has no late records. The counts are numbers. The zero-valid rule matches `detail.valid_runs` = 0 and the late-runs rule `detail.late_runs` > 0 (§8), and the tests tie the rules to the detail (§12).

**Child (item processor, `ExecutionType: STANDARD`).** Item selector: `{"study_id": $states.context.Execution.Input.study_id, "variant_id": $states.context.Map.Item.Value.variant_id}` (R5.5). The child keeps its Spot attempt count in its state data (`spot_attempt`), not in a variable: a redrive resumes a STANDARD child at its failed state with that state's input (§14), and state data travels with it.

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
    {"ErrorEquals": ["AmazonECS.Unknown", "ECS.AmazonECSException", "ECS.ServerException"],
     "IntervalSeconds": 5, "MaxAttempts": 6, "BackoffRate": 2, "JitterStrategy": "FULL"}
  ],
  "Catch": [{"ErrorEquals": ["States.ALL"],
             "Output": "{% $merge([$states.input, {\"spot_interrupted\": <SpotInterrupted, below>}]) %}",
             "Next": "AfterSpotFailure"}],
  "Next": "Done"
},
"AfterSpotFailure": {
  "Type": "Choice",
  "Choices": [{"Condition": "{% $states.input.spot_interrupted = true and ($exists($states.input.spot_attempt) ? $states.input.spot_attempt : 0) < ${SpotRetries} %}",
               "Next": "WaitBeforeSpot"}],
  "Default": "RunOnDemand"
},
"WaitBeforeSpot": {
  "Type": "Wait",
  "Seconds": "{% 1 + $floor($random() * 30 * $power(2, ($exists($states.input.spot_attempt) ? $states.input.spot_attempt : 0))) %}",
  "Output": "{% $merge([$states.input, {\"spot_attempt\": ($exists($states.input.spot_attempt) ? $states.input.spot_attempt : 0) + 1}]) %}",
  "Next": "RunOnSpot"
}
```

`<SpotInterrupted>` is this JSONata (written here without the JSON string escaping). The key's case is not documented: the ECS API writes `stopCode`, and Step Functions may pass the task on as `StopCode`. So the match accepts both:

```
$states.errorOutput.Error = "States.TaskFailed"
  and $contains($states.errorOutput.Cause, /"[Ss]topCode"\s*:\s*"SpotInterruption"/)
```

- **First state.** The `Choice` on `${SpotEnabled}`. With Spot off, the child goes straight to `RunOnDemand` (R5.4). No state in the child uses a variable, so a redrive has nothing to restore beyond each state's input.
- **What goes back to Spot (P12).** A Spot task that ECS stopped with stop code `SpotInterruption`. Per the ECS documentation, that code also covers a task that found no Fargate Spot capacity, so missing capacity is retried on Spot as well (§14). The task waits between 1 s and 30 × 2^attempt s (full jitter), then runs on Spot again, at most `${SpotRetries}` (2) times.
- **What goes straight to on-demand.** Every other Spot failure gets the one on-demand attempt with no Spot retry (R5.3, OQ-11):
  - the run's own error (exit 1, 2, 3, 5);
  - its deadline (exit 7);
  - a task that failed to start for another reason;
  - a RunTask call that still fails after its retries. `AmazonECS.Unknown` is the error the documentation gives for RunTask answering with `failures`; `ECS.AmazonECSException` and `ECS.ServerException` are not documented and are kept in case the API errors surface that way;
  - a Spot timeout (`States.Timeout`);
  - any other error the Spot state raises.
- **The `Catch`.** It catches `States.ALL`. That matches every error except `States.Runtime` and the terminal `States.DataLimitExceeded`, which `States.ALL` does not cover (§14). Both come from a fault in the template or the payload, not from the run, so an on-demand attempt would hit them too; they fail the child. Every other Spot failure reaches the on-demand attempt (R5.3). Its `Output` keeps the two ids and adds `spot_interrupted`.
- **Redrive.** Apart from those two errors, only `RunOnDemand` can fail a child. A redrive resumes a failed STANDARD child at its failed state (§14), so at `RunOnDemand` with its recorded input. An aborted child (stopped when the Map Run failed) resumes at the state it was in, `RunOnSpot`, `RunOnDemand` or `WaitBeforeSpot`, with that state's input, `spot_attempt` included.
- **Where the Spot path is tested.** With Spot off, as in `dev`, the child goes straight to `RunOnDemand`, so the Spot states do not run in AWS until Spot is turned on. `jsonata.test.ts` evaluates their expressions locally (§12, §14), and the first study with Spot on is a post-merge check (§13 step 8).
- **Retries of the API call.** `RunOnSpot` and `RunOnDemand` retry only RunTask-call errors, with full jitter (R8.2): 6 retries (7 attempts in all) from 5 s, because up to `MaxConcurrency` children call RunTask at once. Which error ECS throttling surfaces as is confirmed by the first study with more runs than the golden ones. `States.TaskFailed` is never in a `Retry`: it matches every error except `States.Timeout`, so it would retry the run's own failures too.
- **`RunOnDemand`.** It is the same Task with `FARGATE` and no `Catch`. The run gets one on-demand attempt, and a failure or timeout there fails the child.
- **Not yet run in AWS.** No AWS page documents the `Cause` of a failed `runTask.sync` state. Step Functions' documentation says a service integration's `Cause` is a JSON string, and the ECS API's task has `stopCode`. The redrive check (§13 step 6) reads a failed run's `Cause` and records the key's exact name and case. A `Cause` that is not JSON, or has no stop code, counts as "not interrupted" and goes to on-demand: the safe side.
- `Done` is a `Pass` with `"Output": {}` (D5).
- Retry and wait intervals are Step Functions settings, not traffic data. They are chosen so an interrupted run is tried again after tens of seconds.

**Top level.**
- `Mode` is the first state, a `Choice` on the execution input (D8), as in the data-flow table above.
- `Expand`, `Audit` and `Summarize` are `arn:aws:states:::lambda:invoke` Tasks with `TimeoutSeconds` 900. They retry `Lambda.ServiceException`, `Lambda.AWSLambdaException`, `Lambda.SdkClientException` and `Lambda.ClientExecutionTimeoutException`, the set Step Functions' best practices recommend, plus `Lambda.TooManyRequestsException` (full jitter), never their own errors.
- `RunVariants` has no `Retry`: a retry of a Map state starts a new Map Run and runs the succeeded children again. Recovery is a redrive (§10), which runs only the unsuccessful ones. `RunVariants` has `ItemReader` `arn:aws:states:::s3:getObject` with `ReaderConfig.InputType: JSONL`, the bucket and `variants_key`. `MaxConcurrency` and `ToleratedFailurePercentage` come from the placeholders. Its `ResultWriter` (`arn:aws:states:::s3:putObject`) writes to `${Bucket}`, prefix `studies/<study_id>/map-results/` (D5, R5.1).
- **ARNs in the template.** The service integration identifiers (`arn:aws:states:::ecs:runTask.sync`, `lambda:invoke`, `athena:startQueryExecution.sync`, `events:putEvents`, `s3:getObject`, `aws-sdk:glue:…`) name a Step Functions integration. They hold no account and no Region. Every account-specific ARN comes from a placeholder, and the ASL test fails on an account id, a Region or an ARN with an account in it (R11.1).
- `RegisterPartitions` is an inline `Map` over `${Tables}` with `MaxConcurrency` 1. It starts no task, so its concurrency has nothing to do with the Fargate quota; aws.md's "derived from the quota" rule is read as applying to Maps that start tasks (P5). Each item runs `aws-sdk:glue:getTable`, then `aws-sdk:glue:batchCreatePartition`, with the partition's storage descriptor built by JSONata: the table's descriptor with `Location` = the table's location + `study_id=<id>/` (D4). A `Choice` fails the item if `Errors` holds any code other than `AlreadyExistsException`. The Glue API reference also lists `AlreadyExistsException` as an error of the whole call, so `batchCreatePartition` also catches `Glue.AlreadyExistsException` into a `Pass` that ends the item: registering again never fails, whichever way Glue reports it (R6.3). Both Tasks have a timeout and retry `Glue.ConcurrentModificationException`, `Glue.InternalServiceException` and `Glue.OperationTimeoutException` (SDK integration errors are `Glue.` plus the exception name, §14).
- `KpiQuery` is `arn:aws:states:::athena:startQueryExecution.sync` with `QueryString: ${KpiQuery}`, `WorkGroup: ${WorkGroup}`, `QueryExecutionContext` naming `${GlueDatabase}` (so the table names in `kpi.sql` resolve there), and `ExecutionParameters` = `${KpiParameterCount}` copies of the quoted study id, one per `?` (`[$map([1..${KpiParameterCount}], function($i) { "'" & $states.context.Execution.Input.study_id & "'" })]`, wrapped in `[ ]` because a one-element `$map` returns a single value, not a list (§14); R6.8). Athena parses each parameter value as SQL text, not as bound data, so `Mode` refuses an execution whose study id does not match M2's pattern (`^[a-z0-9][a-z0-9-]{0,63}$`) before any state uses it; such an id cannot carry a quote. Whether `study_id = ?` still prunes partitions is not documented; the first study records the bytes scanned (§13 step 3). `TimeoutSeconds` 900; it retries `Athena.TooManyRequestsException`.
- `Announce` and `AnnounceRefused` are `arn:aws:states:::events:putEvents` with `Source: ${EventSource}`, `DetailType: study.completed`, and the detail of R6.6 (status `completed`, `completed_with_failures` or `refused`). They retry `EventBridge.InternalException`, `EventBridge.ThrottlingException` and `EventBridge.FailedEntry`, the error the integration raises when an entry fails.

## 7. Publish (R6)

### 7.1 Partitions

The six tables are `tripinfo`, `edgedata`, `gate_queue`, `stats`, `conflicts` (from `scenarios/schema/tables/`) and `runs` (M1 docs/50). Their names reach the template as `${Tables}` from M1's `tableSpecs()`, so a new table file is registered without editing the ASL. `conflicts` gets a partition even when SSM is off; an empty partition costs nothing.

### 7.2 KPI query (`workflows/sql/kpi.sql`)

One row per run record of the study, from the `sumo_sim` tables (Trino SQL):

| Column | Unit | From |
| --- | --- | --- |
| `variant_id` | — | `runs` |
| `valid` | — | `runs.quality_gate.valid` |
| `background_delay_s` | s | `sum(time_loss + coalesce(depart_delay, 0))` over `tripinfo` rows with `coalesce(vtype, '') NOT LIKE 'delivery.%'` (`vtype` is nullable; OQ-5, OQ-8) |
| `background_unfinished` | — | `count_if(NOT finished)` over the same background rows: vehicles still driving at the run's end, whose `time_loss` stops there (`finished` is false; M2 docs/50, task 6 (d); OQ-8) |
| `delivery_trips`, `delivery_median_duration_s`, `delivery_p90_duration_s`, `delivery_waiting_s` | —, s, s, s | `tripinfo` rows whose `vtype` starts with `delivery.`; `approx_percentile`. Every such row counts, finished or not. Null for a run with no such row, as every run was until M5b (OQ-5) |
| `delivery_unfinished` | — | `count_if(NOT finished)` over the same delivery rows: lorries still driving at the run's end (`finished` is false), as `background_unfinished` counts the background vehicles (§5.2, delivery statistics; ticket #85; added by task 15) |
| `max_gate_queue_m` | m | `max(max_jam_length_in_meters)` over `gate_queue` (FS: longest queue on the gate approach) |
| `teleports`, `vehicles_inserted`, `vehicles_waiting` | — | `stats`: `teleports_total AS teleports`, `vehicles_inserted`, `vehicles_waiting` |
| `rows_tripinfo`, `rows_edgedata`, `rows_gate_queue`, `rows_stats`, `rows_conflicts` | — | `coalesce(count(*), 0)` of each table for the run (R6.7) |

- **Names.** Every column the query reads exists in `scenarios/schema/tables/*.json` or the run-record schema, and a test checks it (§12). The share of deliveries inside the planned window (FS › KPIs) is not in the query: it needs M5b's schedule, so `summary.json` lists it under `not_computed` (OQ-5).
- **Deliveries due and not finished (§5.2; ticket #85).** The query cannot count a lorry that never entered: it has no row. `summarize` finds such lorries by comparing `delivery_trips` with the run's deliveries due, which it counts from the schedule (§5.2). A lorry still driving at the run's end has a row, with `finished` false. That row is in `delivery_trips` and in `delivery_median_duration_s`, `delivery_p90_duration_s` and `delivery_waiting_s`, which have no `finished` filter, and none of those columns tells it from a finished one. So the query returns one more count, `delivery_unfinished`. The summary gains no count from it (§7.3). The column is not in `kpi.sql` until task 15 is built.
- **Study filter (R6.8).** Every table reference, `runs` included, has `study_id = ?` in its own `WHERE`, so each subquery reads only this study's partition. Variant ids repeat across studies (the twin study shares all of them, §13 step 5), so a join on `variant_id` without that filter would mix studies. The state machine binds the study id to every `?` (§6).
- **Shape.** The rows come from `runs`. Each table is aggregated per `variant_id` in its own filtered subquery and left-joined to `runs` on `variant_id`. A table written without a record, for example by a run stopped during its uploads (§4.1), never reaches the KPIs.
- **Row counts (R6.7).** Each subquery also returns its `count(*)`, and the outer query writes `coalesce(<count>, 0) AS rows_<table>`, so a run with no rows in a table gets 0, not NULL. With a left join, a table whose partition was never registered shows up as zero counts and NULL KPIs, not as missing rows. `summarize` compares each `rows_<table>` with the run record (§5.2). The check catches a different number of rows; it cannot catch wrong values with the right count. Inside each run, M2 already compares the `tripinfo` rows with the statistic output (M2 §10.1).

The query computes per-run aggregates only. Joining a run to its baseline, grouping by plan and the seed statistics happen in the summary Lambda, where tests can reach them.

### 7.3 `summary.json` (`simkit.summary.Summary`, exported to `scenarios/schema/summary.schema.json`)

```json
{
  "schema_version": 1,
  "study_id": "...",
  "image_digest": "sha256:...",          // null when the study has no run record
  "counts": {"planned": 520, "completed": 518, "valid": 510, "invalid": 8, "failed": 2, "late": 0},
  "kpis": ["extra_delay_s", "max_gate_queue_m", "delivery_median_duration_s", "delivery_p90_duration_s", "delivery_waiting_s"],
  "plans": [
    {"plan_id": "…", "baseline": false, "parameters": {"gate": "north", "...": "..."},
     "by_condition": {"dry": {"seeds": 10,
                              "counts": {"planned": 10, "valid": 10, "invalid": 0, "failed": 0, "late": 0, "no_baseline": 0},
                              "kpi": {"extra_delay_s": {"median": 0.0, "min": 0.0, "max": 0.0, "lower_bound": false, "null_reason": null}}}},
     "worst_case": {"extra_delay_s": {"value": 0.0, "condition": "dry"}}}
  ],
  "cannot_tell_apart": [{"kpi": "extra_delay_s", "condition": "dry", "plans": ["…", "…"]}],
  "not_computed": {"queue_reaches_junction": "no approach length in the network bundle (OQ-7)",
                   "delivery_share_in_window": "needs M5b's delivery schedule (OQ-5)",
                   "near_miss_conflicts": "SSM thresholds and equipped vehicles are open (OQ-24)"},
  "render": {"best": ["plan_id", "..."], "worst": ["..."], "by": "worst-case extra_delay_s (OQ-9)"},
  "labels": ["uncalibrated", "worlds-shared-across-seeds"]
}
```

- The JSON above is an example; `//` marks a note, not part of the file.
- `seeds` is the number of valid runs whose statistics count. `counts` gives, per plan and condition, the runs planned, valid, invalid (failed the quality gate), failed (no record), late (a record that landed less than 5 s before the KPI query's submission, or after it, left out until `sim study publish`; §5.2) and `no_baseline` (valid, but with no valid baseline in this summary, so left out of `extra_delay_s` only; §5.2). At the top, `valid` + `invalid` + `late` = `completed` (the runs with a record `summarize` found) and `failed` = `planned` − `completed`. Per plan and condition, which have no `completed` field, `valid` + `invalid` + `failed` + `late` = `planned`.
- `seeds` counts every valid run of the plan under the condition, also one that a statistic leaves out. `extra_delay_s` leaves out the runs counted in `no_baseline`. A delivery statistic leaves out a valid run with no delivery value, so it can rest on fewer runs than `seeds`, and on fewer lorries than were due. The summary has no count for either: Ahmad's decision of 29 Dec 2026 on ticket #85 says "No new count in the summary". The sign is `lower_bound: true` on the delivery statistic, by the rule of §5.2, which reads the runs in the statistic and the valid runs left out of it. A delivery statistic with no value keeps `lower_bound: false` until OQ-30 is answered.
- A null statistic carries `null_reason`: `no valid run`, `no valid baseline`, `reference` (a baseline plan's `extra_delay_s`) or `not computed until M5b` (the delivery KPIs). With no valid run, `seeds` is 0 (§5.2).
- `worst_case` holds, per KPI, the plan's worst case as §5.2 defines it: `value` and `condition`, both null when the worst case is null.
- `labels` is an enum in `simkit.summary` (`uncalibrated`, `worlds-shared-across-seeds`), exported to `summary.schema.json`, so M6 reads the full set from the schema. Adding or removing a label is a schema change.
- The `uncalibrated` label stays until M8 (FS › Summary: results compare options; they are not forecasts).
- `worlds-shared-across-seeds` stays until M4b. Every seed of a condition uses one world (OQ-3), so the background traffic does not vary with the seed, and the spreads, and with them the "cannot tell apart" verdicts, can understate the real variation.

## 8. Workflow stack (`infra/lib/workflow-stack.ts`; R8, R9)

`sumo-sim-<stage>-workflow`, in the stage Region; takes the network, data and compute stacks as props (M1 §1).

**Config additions** (`infra/config/<stage>.json`, validated by `lib/config.ts`):

```json
"workflow": {"toleratedFailurePercentage": 5, "childTimeoutSeconds": 7200, "deadlineMarginSeconds": 300,
             "spotRetries": 2, "logRetentionDays": 14, "maxConcurrency": null},
"alerts": {"email": null}
```

`alerts.email` `null` means `budget.email` (OQ-10); validation refuses both being null, since the topic would have no subscriber and every alert would be lost. `maxConcurrency` `null` means no cap (OQ-19). `toleratedFailurePercentage` must be 0–100, `childTimeoutSeconds` 120–86,400 (so a valid margin always exists), `spotRetries` 0–5, `maxConcurrency` a positive integer or null, `deadlineMarginSeconds` from 60 to half of `childTimeoutSeconds`, and `logRetentionDays` a CloudWatch value. `runDeadlineSeconds(config)` = `childTimeoutSeconds − deadlineMarginSeconds`; the compute stack writes it into the session container as `SIMKIT_DEADLINE_S` (§4.1). The 300-second margin is a timing setting for the task's start, uploads and stop, not traffic data; the first golden study records how long a task takes to start (§13).

**Resources.**
- The state machine `sumo-sim-<stage>-study-runner`: `STANDARD`, from the template, logging `ERROR` with execution data off, to `/aws/vendedlogs/states/sumo-sim-<stage>-study-runner` (retention from config).
- Two `DockerImageFunction`s, `sumo-sim-<stage>-expand` and `sumo-sim-<stage>-summary`: memory 1024 MB, timeout 900 s, architecture from `tasks.architecture`. Each logs to its own group, `/sumo-sim/<stage>/lambda/<name>` (retention from config), set through the function's logging configuration, so no `/aws/lambda/` group is created (R8.6).
- The state machine's log group, `/aws/vendedlogs/states/sumo-sim-<stage>-study-runner`. aws.md fixes the path, and M1's prefix test gets one narrow allowance for it (OQ-21, P8).
- The SNS topic `sumo-sim-<stage>-alerts`, with an email subscription to the alert address (Ahmad confirms it once).
- Rule `sumo-sim-<stage>-study-failed`: source `aws.states`, detail-type `Step Functions Execution Status Change`, `detail.status` ∈ {FAILED, TIMED_OUT, ABORTED}, `detail.stateMachineArn` = this state machine (R9.1). Target: the topic, with an input transformer that names the study and the status.
- Rule `sumo-sim-<stage>-zero-valid`: source `sumo-sim.<stage>`, detail-type `study.completed`, `detail.valid_runs` matched with `[{"numeric": ["=", 0]}]`, which matches the JSON number 0 in any spelling, and `detail.late_runs` with the same matcher (R9.2). A study whose valid runs are all late gets the late-runs email instead, and the zero-valid one only if it still has none after `sim study publish`. Target: the topic.
- Rule `sumo-sim-<stage>-late-runs`: the same source and detail-type, `detail.late_runs` matched with `[{"numeric": [">", 0]}]` (R9.3). Target: the topic, with an input transformer that names the study and says to run `sim study publish <study_id>`.
- The topic policy allows only these three rules to publish.
- Outputs: `StudyRunnerArn`, `AlertsTopicArn`.

**State machine role** (statements written out, no `grant*`; R8.4):

| Sid | Actions | Resources (conditions) |
| --- | --- | --- |
| RunSessionTask | `ecs:RunTask` | the session task definition family `…:task-definition/sumo-sim-<stage>-session:*` (`ecs:cluster` = the cluster) |
| TrackTasks | `ecs:DescribeTasks`, `ecs:StopTask` | `…:task/<cluster>/*` |
| TagTasks | `ecs:TagResource` | `…:task/<cluster>/*` (`ecs:CreateAction` = `RunTask`) |
| PassTaskRoles | `iam:PassRole` | the task and execution roles (`iam:PassedToService` = `ecs-tasks.amazonaws.com`) |
| SyncRules | `events:PutTargets`, `events:PutRule`, `events:DescribeRule` | `rule/StepFunctionsGetEventsForECSTaskRule`, `rule/StepFunctionsGetEventsForStepFunctionsExecutionRule` |
| ChildExecutions | `states:StartExecution` on this state machine; `states:DescribeExecution`, `states:StopExecution` and `states:RedriveExecution` on its executions, `…:execution:sumo-sim-<stage>-study-runner:*`, and its Distributed Map child executions, `…:execution:sumo-sim-<stage>-study-runner/*` | as listed (no cycle: the name is fixed). The child ARN form is written from the Distributed Map IAM documentation; the first study confirms it |
| InvokeLambdas | `lambda:InvokeFunction` | the two functions |
| ReadVariants | `s3:GetObject` | `studies/*/variants*.jsonl` |
| WriteMapResults | `s3:PutObject`, `s3:GetObject`, `s3:AbortMultipartUpload`, `s3:ListMultipartUploadParts` | `studies/*/map-results/*` |
| AthenaQuery | `athena:StartQueryExecution`, `athena:GetQueryExecution`, `athena:GetQueryResults`, `athena:StopQueryExecution` | the workgroup. `athena:GetDataCatalog` is needed only for an external catalog (Athena API reference), so it is left out; if the first study is denied an action, the error names it |
| AthenaData | `s3:GetObject` on `results/*`, `runs/*`; `s3:ListBucket` (`s3:prefix` ∈ `results/*`, `runs/*`, `athena-results/*`) and `s3:ListBucketMultipartUploads` on the bucket; `s3:GetBucketLocation`; `s3:PutObject`, `s3:GetObject`, `s3:AbortMultipartUpload`, `s3:ListMultipartUploadParts` on `athena-results/*` | the bucket |
| Catalog | `glue:GetDatabase`, `glue:GetTable`, `glue:GetPartition`, `glue:GetPartitions`, `glue:BatchGetPartition`, `glue:BatchCreatePartition` | catalog, `sumo_sim` and its tables |
| PutEvents | `events:PutEvents` | the default event bus |
| LogDelivery | `logs:CreateLogDelivery`, `logs:GetLogDelivery`, `logs:UpdateLogDelivery`, `logs:DeleteLogDelivery`, `logs:ListLogDeliveries`, `logs:PutResourcePolicy`, `logs:DescribeResourcePolicies`, `logs:DescribeLogGroups` | `*`. These actions take no resource ARN; Step Functions logging needs them. |

**Lambda roles** (R8.5):
- Expand: `s3:GetObject` on `studies/*/spec.yaml`, `studies/*/variants.jsonl`, `inputs/net/*/manifest.json` and `worlds/*/manifest.json`; `s3:PutObject` on `studies/*/variants.jsonl`; `s3:ListBucket` (`s3:prefix` ∈ `studies/*`, `inputs/*`, `worlds/*`); its log group.
- Summary: `s3:GetObject` on `runs/*`, `studies/*/spec.yaml`, `studies/*/variants*.jsonl` and `athena-results/*`; `s3:ListBucket` (`s3:prefix` ∈ `runs/*`, `studies/*`, `athena-results/*`); `s3:PutObject` on `viewer-data/*`; `athena:GetQueryResults` and `athena:GetQueryExecution` on the workgroup; its log group.

The Athena and Glue statements take, from the Step Functions documentation's policy for `athena:startQueryExecution.sync`, only what a `SELECT` over this database and its result location needs. That policy grants S3 on every bucket and Glue write and delete actions, which this role must not have. The first study (§13 step 3) confirms them. `guardrails.ts` gains no new check; the workflow stack's tests run M1's `checkTemplate` and the tag and prefix checks of `app.test.ts` (R8.6).

## 9. The `sim` command (`cli/`; R7, R10)

`pip install -e sim -e cli` gives `sim`. Commands run with Ahmad's credentials; agents never run them against AWS.

```
sim --stage dev study start <spec.yaml>        validate + expand locally (count, cap, ids); upload spec.yaml; StartExecution
sim --stage dev study status <study_id>        executions (<id>, <id>-a2, …), map-run counts, run records found, summary key, late runs
sim --stage dev study rerun-failed <study_id>
                                               variants with no run record →
                                               studies/<id>/variants-a<N>.jsonl → StartExecution "<id>-a<N>" with variants_key
sim --stage dev study publish <study_id>      StartExecution "<id>-a<N>" with publish_only: audit, partitions, KPI query, summary
```

- Config comes from `infra/config/<stage>.json` (Region, account); resource names from the stack outputs (`describe-stacks`; R10.2).
- **Execution inputs (D8).** `start` sends `{"study_id"}` only; `rerun-failed` adds `variants_key`; `publish` adds `publish_only: true`. A start must never carry `variants_key`, or `Mode` would skip Expand.
- **start.**
  - Validate the spec locally, including the study id pattern, which refuses an id ending in `-a<N>` (R1.3).
  - If `studies/<id>/spec.yaml` exists with other bytes, refuse (R7.2). With the same bytes, carry on without uploading it again: the bucket is versioned, so an upload would add a version (R7.1).
  - If it does not exist, upload it with a conditional write (`put_object(..., IfNoneMatch="*")`). When two starts race, S3 lets the first to finish write and answers the other `412 Precondition Failed`. The loser reads the stored spec and goes back to the step above, so the key gets one version (R7.1). S3 answers `409 ConditionalRequestConflict` when a conflicting operation, such as a delete, completes during the upload, and the PutObject reference says to retry then. The CLI retries the upload up to 3 times after a short jittered wait, then handles 412 or success as above. If it still gets 409, it stops and says so (exit non-zero). Conditional writes are written from the S3 documentation: the first golden study's start sends one, so a bucket that rejects the header fails there, visibly. The `IfNoneMatch` parameter needs a boto3 that knows it; the CLI test calls `put_object` through `Stubber`, which validates parameters against the pinned boto3's service model.
  - If an execution named `<id>` exists, report it: running, or closed with its status (R7.1). Step Functions returns the existing execution for the same name and input while it runs.
- **status.** Besides the executions and counts, it reads `summary.json`. It says to run `sim study publish` when the summary's `counts.late` is above 0, or when a run record is newer than `summary.json` (a record that landed after `summarize` listed the records, which the summary counts as failed; §4.1).
- **rerun-failed.** It refuses a study with nothing to re-run, and points to `publish`. It also refuses while an execution of the study (`<id>` or `<id>-a<N>`) is running, because runs still in flight have no record yet and would start twice. N is the next free suffix. The new execution's audit and summary still cover the whole study (D3).
- **publish (R7.6).** It starts `<id>-a<N>` (the next free N) with `{"study_id": "<id>", "publish_only": true}`: the audit, partitions, KPI query and summary for the whole study, with no runs (D8). It refuses a study with no `studies/<id>/variants.jsonl` (never expanded), and a study with an execution still running (`<id>` or `<id>-a<N>`). Use it after fixing what made a publish step fail, since a redrive would re-read the old query result, to publish a study whose last execution failed at the map (§13 step 6), and to include late records (§5.2). It sends `study.completed` again, so a study with zero valid runs alerts again.
- Tests stub `stepfunctions`, `s3` and `cloudformation` with `botocore.stub.Stubber`. Execution names and inputs are built by functions the tests call directly.

## 10. Failure handling

| What fails | Where it shows | Effect | Response |
| --- | --- | --- | --- |
| Invalid spec, too many runs, unknown site, a world that does not fit the runs | Expand (Lambda error) | execution FAILED before any run; alert | fix the spec under a new study id (R7.2) |
| A network bundle or world that is not in the bucket yet | Expand (`MissingInput`) | execution FAILED before any run; alert | upload the input, then redrive: Expand runs again |
| Spot task interrupted | child | back to Spot after a jittered wait, at most twice, then one on-demand attempt (P12) | none |
| Spot task fails to start, or RunTask keeps failing on Spot (no Spot capacity, if ECS reports it that way) | child | one on-demand attempt; an ECS API error is first retried up to six times (full jitter, from 5 s) | none |
| A run fails deterministically (exit 1, 2, 3, 5) | child | 1 Spot attempt + 1 on-demand (P12); each starts a task and pulls the image, time not yet measured (OQ-11) | counts toward the tolerated failures |
| More than 5% of runs fail | Map | the Map Run fails as soon as the failures pass the tolerance, and Step Functions stops the children still running (ABORTED); execution FAILED; alert | fix the cause, then redrive: failed and aborted children run again, succeeded ones do not. A cause fixed in the image needs a new study id: the redriven runs would carry a new image digest, and the audit refuses a study with two (R6.2) |
| A run reaches its deadline | simkit exits 7 before the state's timeout (§4.1) | on Spot: one on-demand attempt, no Spot retry (P12); on-demand: the child fails | look at the run; a run that needs longer than the deadline needs a larger `childTimeoutSeconds` |
| An on-demand task cannot be placed (the shared account's quota is used up) | child | the run fails | counts toward the tolerated failures; redrive later |
| RunTask stays throttled past its retries (many children starting at once) | child | on Spot: the on-demand attempt, which may be throttled too; then the run fails | redrive; if it recurs, lower `workflow.maxConcurrency` |
| An execution input with a study id that breaks R1.3, or a name that does not fit its input (§6) | `Mode` | execution FAILED (`InvalidExecutionInput`) before any run; alert | start it with the CLI, which sends only valid inputs and names (R7.7). If the failed execution took the bare name `<id>`, Step Functions keeps that name for 90 days, so the study needs a new id |
| A run exceeds 2 h on Spot without its deadline firing (backstop) | child Task timeout | one on-demand attempt, which may start while the Spot task is still stopping (§4.1) | if it recurs, raise `deadlineMarginSeconds` |
| A run exceeds 2 h on-demand | child Task timeout | counted as failed | look at the run; raise `childTimeoutSeconds` |
| Two image digests, or an override config | Audit | `refused` event, execution FAILED; alert | new study id |
| Partition creation error other than "already exists" | RegisterPartitions | execution FAILED | redrive after fixing |
| KPI query fails | KpiQuery | execution FAILED; alert | redrive |
| The KPI rows and the run records name different variants, or a table's row count is NULL or differs from its run record (R6.7), including a record the query missed though it was written more than the margin before the submission (§5.2) | Summarize | execution FAILED; alert | fix the partition, file or query named in the error, then `sim study publish` (a redrive would re-read the old query result) |
| A study's last execution failed at the map | Map | execution FAILED; alert; no `summary.json` | `rerun-failed` or redrive; if runs still fail, `sim study publish` writes the summary with them counted as failed |
| Zero valid runs, none late | Announce | zero-valid alert (the execution succeeds) | look at the quality gate in the run records |
| A run record lands less than 5 s before the KPI query's submission, or after it (a task that outlived its state, §4.1) | Summarize | left out of `summary.json` with its KPI row, counted as late; the late-runs alert (the execution succeeds) | `sim study publish` |
| A run record lands after `summarize` has listed the records (the same backstop) | after Summarize | counted as failed in `summary.json`; no alert | `sim study status` shows the newer record; `sim study publish` |
| Same study started twice | CLI / Step Functions | the running execution is reported; no second one | none |
| Distributed Map or Lambda images unsupported in the Region | first deploy | stack fails | OQ-15 |

## 11. Silent failures that apply here (AGENTS §9)

- **An unregistered partition returns zero rows.** RegisterPartitions runs before the KPI query, and `summarize` checks two things. A missing `runs` partition gives KPI rows that do not match the records. A missing table partition gives `rows_<table>` = 0 against the record's count. Either fails `summarize` (R6.7).
- **Parquet output is experimental.** The per-table check compares how many rows Athena reads with how many simkit wrote (R6.7); wrong values with the right count pass it. Inside each run, M2 compares the `tripinfo` rows with the statistic output (M2 §10.1).
- **Step Functions log delivery is best effort.** The audit reads the run records, not the logs.
- **Insertion backlog and teleports.** Invalid runs are counted and left out of the KPIs (R6.5), never averaged in.
- **New in M4:**
  - **A missing run record looks like a slow run.** The audit counts missing records as failed only after the map has finished, so a run still being written cannot be miscounted.
  - **A spec edited under the same id.** Refused (R7.2), so `variants.jsonl` cannot drift from `spec.yaml`.
  - **Tables without a run record.** A run stopped during its uploads leaves tables with no record. The audit counts records and the KPI query takes its rows from `runs`, so those tables are ignored (§4.1, §7.2).
  - **Untagged Fargate spend.** `PropagateTags` on every RunTask (R5.6), asserted by the ASL test.
  - **Vehicles that never entered.** They are absent from `tripinfo`, so a delivery plan that keeps background vehicles from entering looks better. The quality gate marks a run invalid above 2% backlog (M2 §10.2); below it, a run with more background vehicles waiting than its baseline gets `lower_bound: true` on its extra delay (§5.2), and `depart_delay` counts the late entries (§7.2).
  - **Vehicles still driving at the end.** Their `time_loss` stops at the run's end, so a plan that leaves more background traffic on the road looks better. A run with more of them than its baseline gets `lower_bound: true` (§5.2). Equal counts can still hide a longer hold, so the flag is a sign, not a guarantee; M5b revisits it (OQ-8).
  - **Lorries that never entered, or still driving at the end.** A lorry that never entered has no `tripinfo` row, and one still driving at the run's end counts with its duration so far, so a delivery statistic can rest on fewer lorries, or fewer runs, than the summary shows. Once task 15 is built, the statistic is then marked `lower_bound: true` (§5.2; Ahmad's decision of 29 Dec 2026 on ticket #85, 1(b)). The summary has no count of them, and a delivery statistic with no value keeps `lower_bound: false` until OQ-30 is answered.
  - **KPI rows from an older query.** Once task 15 is built, a KPI row without the `delivery_unfinished` column fails `summarize`: read as 0, it would hide a lorry still driving at the run's end, with no error (§5.2, OQ-32).
  - **Late records.** A record that lands less than 5 s before the KPI query's submission, or after it is left out of `summary.json`. `counts.late`, the event's `late_runs`, the late-runs email and `sim study status` say so, and `sim study publish` includes it (§5.2, §8, §9). A record that lands after `summarize` has listed the records counts as failed, and no alert fires; only `sim study status`, which compares the records with `summary.json`, shows it (§9).
  - **The alert never matching its event.** The zero-valid rule reads `detail.valid_runs` and the late-runs rule `detail.late_runs`. The ASL test checks that both Announce states write those keys, `jsonata.test.ts` that they come out as numbers, and the stack test that the rules read them (§12).
  - **Interruptions read as other failures.** If the `Cause` of an interrupted Spot task has another shape than §6 expects, every interruption goes straight to on-demand. The runs still complete, at the on-demand price, and nothing alerts except the budget alerts (M1). The first real interruption shows which it is.
  - **Studies mixed in the KPI query.** Variant ids repeat across studies. Every table reference in `kpi.sql` is filtered on the study, and a test checks it (R6.8, §12).
  - **A JSON key Athena cannot map, or the SerDe misreading.** A `runs` record whose shape differs from the generated columns may return NULL fields rather than an error (PR #10 review). Athena's page on the OpenX JSON SerDe, which M1 chose for `runs`, also warns that it can return extra or missing rows, or nulls not in the data. `summarize` checks that the KPI rows match the records one to one and that each `valid` equals the record's (§5.2, R6.7), so such a misread fails the summary instead of reaching it. Whether `runs` should move to the Hive JSON SerDe is an M1 question (OQ-25).

## 12. Testing (R11)

| File | Asserts |
| --- | --- |
| `sim/tests/unit/test_study.py` | the model accepts the FS example (+`worlds`); `worlds` must match `conditions` exactly; the run count is computed before any run is built, and a huge `seeds` is refused fast; 480 + 40 runs; baselines per condition × closure × seed; the cap and `allow_large`; duplicate ids refused; two expansions byte-identical; `variant-id-vectors.json` reproduced through `RunInput`; `plan_id` ignores the seed, the condition and the world, and nothing else; a study id ending in `-a2` is refused |
| `sim/tests/unit/test_store_s3.py` | §4 cases with `Stubber` |
| `sim/tests/unit/test_deadline.py` | with a fake SUMO that sleeps, `--deadline-s 2` stops it, writes no table or record, and exits 7; `SIMKIT_DEADLINE_S` does the same without the flag; a deadline already passed before SUMO starts exits 7 without starting it; a deadline that passes after SUMO has exited still uploads every table and the record (exit 0); a fake SUMO that ignores SIGTERM is killed after the grace period (shortened by the test); with neither flag nor variable the run completes (§4.1) |
| `sim/tests/unit/test_import_light.py` | `simkit.study`, `simkit.summary` and `simkit.ids` import with `pyarrow` and `sumolib` blocked |
| `lambdas/expand/tests/` | recorded specs (valid, invalid field, over the cap, missing world, a world whose `world_id` or `depart_range_s` does not fit, changed spec, the same spec again with no new write) against an in-memory S3 fake that answers 403, like S3 under the prefix-conditioned role, for a missing key; a missing manifest raises `MissingInput` naming the key |
| `lambdas/summary/tests/` | `audit` on recorded run records (two digests, an override, missing records); `summarize` on a recorded KPI result: baseline join, medians, spreads, cannot-tell-apart, render picks; the row checks (a record with no KPI row; a KPI row with no record; a NULL `rows_<table>`; a `rows_<table>` of 0 against a record count above 0; a `conflicts` count above 0 for a record without `conflicts`); a KPI row whose `valid` is NULL or differs from its record; `counts` per plan and condition, including `no_baseline`, and `null_reason` on each null statistic; a delivery run with an invalid baseline keeps its other KPIs; a record that landed after the audit and at least 5 s before the query's submission is counted; a record written 4 s before the query's submission, or after it, is counted as late and does not fail, also when Athena returned a KPI row for it (the row is dropped), while one written 6 s before is checked; a late baseline makes its delivery runs `no_baseline`; `late` per plan and condition, and `valid` + `invalid` + `late` = `completed`; `lower_bound` ignores the run's own waiting lorries and counts teleports and background vehicles still driving at the end; the deliveries due, in SUMO seconds: three at a 10-minute headway from 22:00 depart at 79,200, 79,800 and 80,400 s; with `sumo.end_s` 80,400 and no `--step-length` option, the first two are due and the third is not; with `--step-length` 0.5, a departure at 80,399.5 is due; a `first_departure` of 00:30 in a window from 22:00 to 02:00 departs at 88,200 s, and one of 21:30 in a window from 22:00 to 23:00 stays at 77,400 s, before `sumo.begin_s`, and is not due; a record whose `sumo.options` has `--tripinfo-output.write-unfinished` `"false"` fails, naming the run. The run records in these tests start from one record of the golden run, committed as a fixture by task 7. Each case changes only named fields in code and re-validates with `simkit.models.RunRecord`, which needs only pydantic, so the option keys stay the ones M2 writes; a null `delivery_trips` reads as 0; a negative background-waiting count fails, naming the run; the output carries `late`; a lower-bound plan is not picked as best; a second digest among the records fails; all runs invalid, and no record at all, still write `summary.json` (nulls, `seeds: 0`) and report `valid: 0`; `lower_bound` when a run has more vehicles waiting than its baseline; plans span conditions; render picks come from `spec.yaml` and skip baseline plans; byte-identical output twice. Added by task 15 (ticket #85; §5.2, §7.2): the query returns `delivery_unfinished`, and the summary reads it; a KPI row without that column fails, naming the run and the column (OQ-32); a delivery statistic is marked `lower_bound: true` by a valid run in it with fewer `delivery.` rows than deliveries due, by one with a `delivery.` row not finished, and by a valid run left out of it with fewer `delivery.` rows than deliveries due; it is not marked when every due delivery of every valid run is finished, nor by an invalid run; a null delivery statistic keeps `lower_bound: false` (OQ-30); the mark changes no median, spread, worst case, "cannot tell apart" verdict or render pick; a plan's worst case on a KPI is null, `value` and `condition`, when a condition has no value for it: no valid run (each KPI), no valid baseline (`extra_delay_s`), no delivery value (a delivery KPI); in the last two cases the plan's worst case on a KPI that has a value under every condition stays the highest median; a baseline plan's worst case is null on `extra_delay_s` and on the delivery KPIs, and the highest median on `max_gate_queue_m`; equal medians name the first condition in sorted order, also when they are equal only after rounding; a delivery plan with a condition that has no extra delay is still picked as worst by its highest extra-delay median, in a study whose `render.worst` has room for it, and never as best (OQ-31); a `max_gate_queue_m` statistic is never marked, and the extra delay's `lower_bound` is as before |
| `infra/test/asl.test.ts` | the template parses after substituting a test value for every `${…}` in it; `Mode` sends `publish_only` to `Audit`, a `variants_key` to `RunVariants` and anything else to `Expand`, after its seven `BadInput` rules in the order of §6; the file declares `"QueryLanguage": "JSONata"` (§14); `KpiQuery` builds its `ExecutionParameters` from `${KpiParameterCount}` and sets `QueryExecutionContext`; no top-level state after `Mode` reads `$states.input.study_id`; `Refused?` sends `$audit.refused` to `AnnounceRefused` and then a `Fail`, and anything else to `RegisterPartitions`; both Announce states write `valid_runs`, `invalid_runs`, `failed_runs` and `late_runs`; only two states have a `Catch`, the Spot state (`States.ALL`) and `batchCreatePartition` (`Glue.AlreadyExistsException` only, into a `Pass`); every Task has `TimeoutSeconds` and a `Retry` with `JitterStrategy: FULL`; every Map has `MaxConcurrency`; the Distributed Map has `ToleratedFailurePercentage` and a `ResultWriter`; no top-level `Catch` reaches a `Fail`; both RunTask states set `PropagateTags` and pass only the two ids; neither RunTask state has `States.TaskFailed` in a `Retry`; the Spot state catches `States.ALL` into `AfterSpotFailure`, whose only way back to Spot tests `spot_interrupted` and the input's `spot_attempt` against `${SpotRetries}` and passes through `WaitBeforeSpot`; the child holds no variable; the file holds no account id, Region or account-bearing ARN |
| `infra/test/jsonata.test.ts` | evaluates the template's own JSONata strings (read from the substituted file, so the JSON escaping is tested too) with the `jsonata` package pinned at 2.0.6, the version Step Functions implements (§14). It covers at least every case §14 lists. `<SpotInterrupted>` is true for `States.TaskFailed` with a `Cause` in the documented stopped-task shape and `StopCode` or `stopCode` `SpotInterruption`; false for `EssentialContainerExited`, for `States.Timeout`, for `AmazonECS.Unknown` with no `Cause`, and for a `Cause` that is not JSON. `WaitBeforeSpot` gives whole seconds in [1, 30 × 2^attempt] for attempts 0 and 1 over many draws. `AfterSpotFailure` stops sending work back to Spot at `${SpotRetries}`. `KpiQuery`'s parameters are N quoted copies of the study id, taken from the execution context while the state's input is RegisterPartitions' output. `Mode` routes the three execution inputs of D8 under their CLI names as §6 says, and sends each wrong input or name of §14's fourth pass to `BadInput` at the rule named there. Under repeated interruptions a child goes Spot, Spot, then on-demand. `KpiQuery`'s parameters stay a list with one placeholder. `Announce` turns a sample `$summary` into the detail of §6, with numeric counts (`late_runs` included) and the right `status`, and `AnnounceRefused` turns a sample `$audit` into the same detail with `status: "refused"`. Step Functions' JSONata may differ from the package in detail, so this proves the expressions' logic and escaping, not the service |
| `infra/test/workflow.test.ts` | the stack's `DefinitionSubstitutions` keys equal the `${…}` names in the template; the child's `TimeoutSeconds` equals `childTimeoutSeconds`; `${KpiParameterCount}` equals the number of `?` in `kpi.sql`; the names of the state machine, functions, topic and the three rules (R8.6); the zero-valid rule matches `detail.valid_runs` = 0 with `detail.late_runs` = 0, and the late-runs rule `detail.late_runs` > 0, whose message names the study and `sim study publish`; the role statements of §8 exactly; the Lambda roles; the log groups, their names and the logging level; the rules' patterns; the topic policy; M1's guardrails and tags; `MaxConcurrency` follows R5.2 (Spot on → the smaller of the two quotas; Spot off → the on-demand quota; each ÷ task vCPU; `maxConcurrency` caps both) |
| `infra/test/compute.test.ts` | the session container's `SIMKIT_DEADLINE_S` equals `childTimeoutSeconds − deadlineMarginSeconds`, and is below `childTimeoutSeconds`; the world container (when configured) has no `SIMKIT_DEADLINE_S` |
| `infra/test/app.test.ts` | M1's prefix check accepts `/aws/vendedlogs/states/sumo-sim-<stage>-` and nothing else new (OQ-21); a test proves `/aws/vendedlogs/states/other-project` still fails |
| `cli/tests/` | status (it prints the publish hint for a summary whose `counts.late` is above 0, and for a run record newer than `summary.json`; with no summary yet it still lists the executions), start (new, same spec, changed spec, already running, closed, a conditional upload answered 412 then read back as the same spec, one answered 409 then accepted, and one answered 409 four times); start sends `{"study_id"}` only and refuses an id ending in `-a2`; rerun-failed (`-a2`, `-a3`, nothing to re-run points to `publish`, refuses while an execution runs), publish (starts the next `-a<N>` with `publish_only`; refuses with no `variants.jsonl` and while an execution runs), with `Stubber` |

Nothing in M4 runs Athena SQL locally; `kpi.sql` is first exercised by the golden study after the merge (§13). `test_kpi_sql.py` checks every column it reads against the table schemas, so a misspelt column fails before the merge.

## 13. Post-merge checks (Ahmad; the done-when)

The golden studies use M2's golden inputs: region `golden`, network `v1`, site `golden`, population `golden-synthetic`, window 22:00–22:15 (the worlds' `depart_range_s` is 79,200–80,100 s), condition `dry`, no deliveries, no personas.

1. Merge → `deploy-dev` deploys the workflow stack. Confirm the SNS subscription email.
2. `infra/scripts/upload-golden-inputs.sh dev` puts M2's golden network and both golden worlds into `inputs/net/golden/v1/`, `worlds/golden-w1/` and `worlds/golden-w1-overload/` (OQ-4).
3. **First study.** `sim study start scenarios/studies/golden-m4.yaml`: `worlds: {dry: golden-w1}`, seeds 1–3, so 3 baseline runs. Expect `SUCCEEDED`, 3 valid runs (M2's evidence shows seed 1 valid on `golden-w1`; task 13 runs seeds 2 and 3 in the image and records theirs), six partitions, a results list under `studies/golden-m4/map-results/`, and `summary.json` with `counts.late` 0. This study also confirms:
   - that Athena reads the registered partitions (OQ-13);
   - that the KPI query runs (§7.2), and how many bytes it scanned (pruning to the study's partitions is not documented for a `?` predicate, §6);
   - how long a task takes from RunTask to running, and from SUMO's end to stopped, against the 300-second margin (§4.1). The child execution's history shows the task's timestamps;
   - that the service evaluates `Mode` as the `jsonata` package did (§14). If the execution fails at `Mode` instead, for example with `States.QueryEvaluationError`, Step Functions keeps the name `golden-m4` for 90 days: fix the template, then run the same spec under a new id (`golden-m4b`).
4. **Duplicate start:** run the same command again → the CLI reports the existing execution. No second execution is created, and `studies/golden-m4/spec.yaml` keeps a single object version (R7.1).
5. **Repeated run:** with no deploy since step 3 (a new image would change `build.image_digest`), `sim study start scenarios/studies/golden-m4-twin.yaml`, the same spec under the study id `golden-m4-twin`. Its variant ids equal `golden-m4`'s. Each table's Parquet object for each variant is byte-identical across the two studies: the records' `tables.<t>.sha256` and `row_hash` match. The run records differ only in `study_id`, `variant.study_id`, `tables.<t>.key` and `timing` (R7.5). Both studies' `summary.json` pass the row checks, which shows each KPI query read only its own study (R6.8).
6. **Redrive and the failure alarm:** `sim study start scenarios/studies/golden-m4-redrive.yaml`: `worlds: {dry: golden-w1}`, seeds 1–3, and one closure with `enabled: [false, true]`, so 6 runs, 3 with the closure on. M2 refuses enabled closures (exit 2, before SUMO starts) and runs the others. One failure in 6 runs already passes the 5% tolerance, so the Map Run fails and Step Functions stops the children still running. The closure-on runs end FAILED; each closure-off run ends SUCCEEDED or ABORTED, depending on timing. Record which from the Map Run's counts. The execution ends FAILED → the failure email. Then:
   - Redrive the execution: failed and aborted children run again; no succeeded child does. A succeeded run's record keeps its `timing`, which shows it did not run again.
   - Record the time each failed attempt took (OQ-11).
   - Each failed child went from Spot to on-demand with no Spot retry (P12; with Spot off in `dev`, straight to on-demand). One failed run's `Cause` shows `StopCode` (`EssentialContainerExited`), confirming where `<SpotInterrupted>` looks (§6).
   - `sim study rerun-failed golden-m4-redrive` starts `golden-m4-redrive-a2` with the variants that still have no record. The closure-on runs fail again, so `-a2` also ends FAILED at the map, with no summary.
   - `sim study publish golden-m4-redrive` starts `golden-m4-redrive-a3`, publish-only. It writes `summary.json` for the whole study; its failed count equals the variants with no record at that moment, at least the closure-on half (D3, R7.6). If no closure-off run ever succeeded, it reports `valid_runs: 0` and the zero-valid email also arrives.
7. **Zero-valid alarm:** `sim study start scenarios/studies/golden-m4-overload.yaml`: `worlds: {dry: golden-w1-overload}`, seeds `[1, 2, 3]`. M2's evidence shows those seeds invalid in this window (3.1% teleports, 82.3% backlog; M2 docs/50, task 5). So `study.completed` arrives with `valid_runs: 0` → the zero-valid email.
   - **Late-runs alarm.** No study can be made to produce a late record on purpose. In the EventBridge console (Send events), send one event on the default bus with source `sumo-sim.dev`, detail-type `study.completed` and detail `{"study_id": "golden-m4", "execution": "golden-m4", "status": "completed", "valid_runs": 3, "invalid_runs": 0, "failed_runs": 0, "late_runs": 1}` → the late-runs email, whose message names `golden-m4` and `sim study publish`.
8. **Spot (when `fargateSpot` is turned on).** `sim study start scenarios/studies/golden-m4-spot.yaml`, the redrive spec under its own id. As in step 6, the Map Run fails at the first failure, so some runs end ABORTED. Each failed child's history shows `RunOnSpot` → `AfterSpotFailure` → `RunOnDemand` with no wait (P12). This is the first time the Spot states' JSONata runs in AWS. An interruption cannot be forced, so `WaitBeforeSpot` first runs on a real one.
9. Paste the outputs into `docs/60-evidence/m4-study-runner.md` through a follow-up PR.

## 14. Checked before the build (4 Dec 2026)

The authoring agent ran these checks before this spec went to its PR, with no AWS call. Until the build repeats them they are its results, not evidence (AGENTS §6). The build repeats each local one and pastes the output into docs/60:
- every run in the image, the row-count and `tripinfo` checks, and the SUMO case below: task 13 (`check_golden_m4.sh`);
- the JSONata: task 9 (`jsonata.test.ts`); the template's `"QueryLanguage"`: task 9 (`asl.test.ts`);
- boto3: task 12 (`Stubber`);
- the `.dockerignore` check: task 11, against the local builds of tasks 6 and 7.

The documentation findings stay assertions until the first deploy checks them (§13).

**In the simulation image** (`simkit:ci` built from `main`, `docker run --network none`, a script in the scratchpad using M2's golden bundles):
- `golden-m4`: seeds 1, 2 and 3 on `golden-w1` each exit 0 and are valid (113 inserted, 0 teleports, 0 backlog). So §13 step 3's 3 valid runs hold.
- `golden-m4-redrive`: the three closure-on runs exit 2 with no record in about 0.2 s; the three closure-off runs exit 0, valid, in about 0.5 s. A closure-on run fails before the others finish, so the Map Run can fail while closure-off runs are still going (§13 step 6).
- `golden-m4-twin`: the same variants under another study id give byte-identical Parquet files (`sha256` and `row_hash` equal). The records differ in exactly `study_id`, `variant.study_id`, `tables.<t>.key` and `timing`; `sumo.sumocfg_sha256` and `sumo.options` are equal (R7.5).
- Every record's `tables.<t>.rows` equals its Parquet file's row count, and with SSM off no `conflicts` table is written (R6.7).
- `tripinfo` on `golden-w1` seed 1: 113 rows, none with a null `vtype`, `depart_delay` or `time_loss`; 8 unfinished. The golden world's vehicle types are `lorry`, `probe_car` and `probe_lorry`, so every row counts as background. `stats` has `vehicles_waiting` and `teleports_total` (§7.2).
- `golden-m4-overload`: seeds 1, 2 and 3 on `golden-w1-overload` are invalid (128 inserted, 3.125% teleports, 82.3% backlog), as §13 step 7 expects. On seed 1, 124 of the 128 `tripinfo` rows are unfinished.

**SUMO 1.28.0's `timeLoss` does not include `departDelay`** (checked after the review of PR #16), so `background_delay_s` counts insertion delay once (§7.2). The case, run with `sumo` in the image:
- the network: `netgenerate --grid --grid.x-number 3 --grid.y-number 1 --grid.length 500 --default.lanenumber 1 --no-turnarounds true`, a straight road of two 500 m edges;
- one vehicle stopped for 60 s 12 m into the first edge, a second due at t = 1 s behind it, and a third due at t = 300 s on an empty road.

The second vehicle entered 63 s late (`departDelay` 63) and then lost 7.72 s (`timeLoss`), against 6.16 s for the third. Had `timeLoss` included the wait, it would have been above 63 s.

**The JSONata**, written as JSON strings the way the template holds them, in five passes (the fifth, after the Kiro review of PR #17, re-ran the fourth, plus four cases, with rule (3)'s `N` from 2, under 2.0.6 and 2.3.1): the first two with the `jsonata` package 2.3.1, the second after the documentation findings below; the third and fourth after the second review of PR #16. The fourth pass, and the second again, also ran with 2.0.6, the version Step Functions implements, with the same results:
- The Spot `Catch` output: `spot_interrupted` is true for `States.TaskFailed` with `StopCode` or `stopCode` `SpotInterruption`. It is false for `EssentialContainerExited` (exit 7), `States.Timeout`, and `AmazonECS.Unknown` with no `Cause`, and the input's `spot_attempt` is kept.
- `AfterSpotFailure` sends work back to Spot with no attempt yet and at attempt 1, and stops at 2. Under repeated interruptions the path is Spot, Spot, then on-demand.
- `WaitBeforeSpot` gave whole seconds from 1 to 30 (no attempt yet) and 1 to 60 (attempt 1) over 5,000 draws each, and its output raises `spot_attempt` by one.
- `Mode` routes start, rerun and publish inputs as §6 says. It sends to `BadInput`: `publish_only` as the string `"true"` or as `false`, a study id with a quote, an upper-case one, a missing one, and one of 65 characters. A 64-character id passes.
- `Mode`'s seven rules of §6 (fourth pass, 29 cases; the third pass tried the first three). Every condition returned a boolean. These pass: a start under `<id>`, a rerun under `<id>-a2` and `<id>-a12` with its own list, a publish under `<id>-a3`, a study id ending in `-a` with no digits, and a 64-character id. These reach `BadInput` at the rule named:
  - (1) a missing, null or numeric study id;
  - (2) a study id ending in `-a2`, one with a quote, an upper-case one, and one of 65 characters;
  - (3) execution names that are another name, `<id>-a`, `<id>-a2x`, the name of a longer study id that starts with this one (`golden-m4` for the study `golden`), or one shorter than the study id;
  - (3), fifth pass, after the Kiro review of PR #17: `<id>-a0`, `<id>-a1` and `<id>-a01`, which the CLI never makes; `<id>-a2`, `<id>-a10` and `<id>-a12` still pass;
  - (4) `publish_only` as the string `"true"`, as `false`, or with a `variants_key`;
  - (5) the bare name with a `variants_key` or with `publish_only`;
  - (6) `<id>-a7` with a start's input, which would have run the whole study again;
  - (7) `<id>-a2` with the `-a3` list, the full list, another study's list, a null `variants_key`, or a numeric one.
- `KpiQuery`'s parameters: a one-element `$map` returned a single string, not a list, so the expression is wrapped in `[ ]`. Wrapped, it gives a list for one placeholder and six quoted copies for six, while the state's input is RegisterPartitions' output.
- The `Announce` and `AnnounceRefused` details come out with numeric counts and the right `status`.

Step Functions' JSONata may still differ from the package in detail. The first deploy and the Spot check (§13 step 8) are where that would show.

**boto3 1.44.18** (M1's pin), offline with `Stubber`: `put_object` accepts `IfNoneMatch` (sent as `If-None-Match`). Answers of 412 `PreconditionFailed` and 409 `ConditionalRequestConflict` reach the caller as `ClientError` with those codes. An unknown parameter is refused, so the CLI tests do check the parameter names.

**CDK 2.278.0:** `DockerImageAsset` reads `.dockerignore` from the build folder. With the keep-list of §5, `IgnoreStrategy.docker` keeps exactly the files that `docker build` sees (checked on a mock tree). CDK reads `.dockerignore` in every ignore mode, and `DOCKER` is the effective default in CDK v2; the workflow stack still sets `ignoreMode: IgnoreMode.DOCKER` explicitly. `DefinitionBody.fromFile` does not apply CDK's `queryLanguage` property, so the template file itself carries `"QueryLanguage": "JSONata"`, and holds no literal `${` other than its placeholders.

**Against the AWS documentation** (Step Functions, ECS and Athena developer guides and API references, read on 4 Dec 2026):
- Confirmed:
  - `Catch` may use `Assign` and `Output` with `$states.errorOutput` and `$states.input`; a service integration's `Cause` is a JSON string.
  - `Wait` accepts a JSONata integer from 0.
  - Step Functions implements JSONata 2.0.6 and adds `$random`, `$parse`, `$partition`, `$range`, `$hash` and `$uuid`.
  - `States.ALL` does not cover `States.Runtime` or `States.DataLimitExceeded`; `States.TaskFailed` matches everything except `States.Timeout`.
  - `MaxAttempts` counts retries.
  - `EventBridge.FailedEntry` is raised when an entry fails, and `Detail` may be an object.
  - A Distributed Map Run fails when failures exceed `ToleratedFailurePercentage`, and its running STANDARD children end ABORTED. Redriving the parent redrives only unsuccessful children, resuming each at its failed state.
  - Child ARNs are `…:execution:<stateMachine>/<mapRunLabel>:<name>`.
  - The ECS stop codes include `SpotInterruption`, which also covers missing Spot capacity. Fargate's `stopTimeout` defaults to 30 s (2–120), and the Spot warning arrives as SIGTERM.
  - SDK integration errors are `<Service>.<Exception>`.
  - Athena's `ExecutionParameters` bind in order, need at least one item, and take a string literal with its quotes.
- Not documented, so left to the first deploy:
  - the key case of `StopCode` in a `runTask.sync` `Cause` (the match accepts both);
  - the error names of a failing RunTask call other than `AmazonECS.Unknown`;
  - the `.sync` Athena output's shape;
  - whether `BatchCreatePartition` reports an existing partition per partition or for the whole call (both are handled);
  - Distributed Map and JSONata in `ap-southeast-5` (OQ-15).
- Changed by these findings:
  - the child's attempt count moved from a variable into its state data;
  - `AmazonECS.Unknown` was added to the RunTask retries, and `Lambda.ClientExecutionTimeoutException` to the Lambda retries;
  - `Glue.AlreadyExistsException` is caught;
  - `Mode` guards `publish_only` with `$exists`;
  - the deadline is named as what ends a timed-out task.
- Also confirmed:
  - Athena's `ExecutionParameters` are positional and parsed as SQL text, with a string carrying its single quotes.
  - `GetObject` and `HeadObject` on a missing key answer 404 with `s3:ListBucket` and 403 without it, and `ListObjectsV2`'s `Prefix` is what `s3:prefix` tests.
  - `If-None-Match: *` gives 412 when the key exists, also on a versioned bucket (a delete marker counts as absent), and needs no extra permission. boto3 and botocore accept it from 1.35.2 (20 Aug 2024).
  - EventBridge matches numbers by their text, so the zero-valid rule uses the numeric matcher.
  - The Step Functions status events carry `status` and `stateMachineArn` as the failure rule reads them.
  - The HTTP `Last-Modified` header, an HTTP-date, has no unit finer than a second. Whether `ListObjectsV2`'s `LastModified` is ever finer is not documented; §5.2's late margin works either way.
  - A Map state's own `Retry` would start a new Map Run.
- Not documented, so left to the first deploy:
  - whether a `?` predicate prunes partitions (bytes scanned, §13 step 3);
  - whether `GetObject` under a prefix-conditioned `ListBucket` answers 403 or 404 for a missing key (`exists()` lists first, so either works);
  - the boto3 version in the Lambda base image.
- Changed by these findings:
  - `athena:GetDataCatalog` dropped;
  - `Mode` validates the study id;
  - `RunVariants` has no `Retry`;
  - the zero-valid rule uses the numeric matcher;
  - the 409 wording;
  - OQ-25 raises the OpenX SerDe warning for M1's `runs` table.
