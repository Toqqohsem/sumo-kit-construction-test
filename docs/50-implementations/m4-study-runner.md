# M4 Study runner: completion report (stage 50)

Built by Claude Code from `.kiro/specs/m4-study-runner/tasks.md`, tasks 1–14 in order, on 6–7 Dec 2026. Every verification's real output is in `docs/60-evidence/m4-study-runner.md`. Nothing here was run against AWS: the post-merge checks of design §13 are Ahmad's.

## Start condition

- M1 and M2 are merged (PRs #6–#10), and so is the M4 spec (PRs #11–#18).
- **The spec fixes this build relies on.** The build branch sits on `spec/m4-before-build`, a spec revision not yet merged. It reads M2's `--`-prefixed option keys, counts deliveries as due only from `sumo.begin_s`, applies the midnight rule only to windows that cross midnight, and adds the golden-run record fixture (OQ-28). Merge that spec PR before this build PR.
- **Rule files.** `AGENTS.md`, `.kiro/steering/` and `docs/20-specs/` carry the text of none of P1–P13 yet (checked on `main`, 6 Dec 2026). Every proposal this build relies on therefore rests on Ahmad's approval in requirements › Ahmad's decisions (4 Dec 2026). That covers:
  - P1 and P7: boto3 in simkit and the CLI;
  - P2: container-image Lambdas;
  - P3: worlds per condition;
  - P4: `delivery.<fleet>`;
  - P5, P9, P11: MaxConcurrency;
  - P6: `variants-a<N>.jsonl` and `map-results/`;
  - P8, P10: log group names;
  - P12: Spot retries only after an interruption;
  - P13: the state machine role.

  The paste-ready rule text is in the descriptions of PRs #13, #14 and #16.

## What was built, by task

| Task | What | Files |
| --- | --- | --- |
| 1 | `StudySpec`, `count_runs`, `expand`, `plan_id`, `to_jsonl`; the `-a<N>` ban; `study-spec.schema.json`; `worlds` in the full spec's example | `sim/simkit/study.py`, `schema_export.py`, `scenarios/schema/study-spec.schema.json`, `scenarios/studies/example-site01-night.yaml`, `sim/tests/unit/test_study.py` |
| 2 | The `summary.json` contract, with per-plan `late` and counts that must add up | `sim/simkit/summary.py`, `scenarios/schema/summary.schema.json`, `test_summary_model.py` |
| 3 | `simkit.study`, `summary`, `ids`, `models` and `bundles` import with pyarrow and sumolib blocked | `test_import_light.py` |
| 4 | `S3Store`, `open_store("s3://<bucket>")`, boto3 1.44.18 (M1's pin) in simkit and the image lock | `sim/simkit/store.py`, `errors.py`, `pyproject.toml`, `requirements.in`, `requirements.lock`, `test_store_s3.py` |
| 5 | `simkit expand`; the run deadline (`--deadline-s` or `SIMKIT_DEADLINE_S`, exit 7); the bounded stop (SIGTERM, SIGKILL after 20 s) | `cli.py`, `runner.py`, `errors.py`, `test_cli_expand.py`, `test_deadline.py`, `tests/conftest.py` (the fake SUMO can ignore SIGTERM) |
| 6 | Expand Lambda; `lambdas/requirements.lock`; root `.dockerignore`; `lambdas/checks.sh` | `lambdas/expand/*`, `lambdas/requirements.lock`, `.dockerignore`, `lambdas/checks.sh` |
| 7 | Summary Lambda: `audit`, `summarize`, all rules of design §5.2; a committed golden-run record | `lambdas/summary/*`, `lambdas/summary/tests/fixtures/golden-w1-seed1.record.json` |
| 8 | The KPI query and its schema checks | `workflows/sql/kpi.sql`, `lambdas/summary/tests/test_kpi_sql.py` |
| 9 | The state machine template; `asl.test.ts`; `jsonata.test.ts` with `jsonata` 2.0.6 | `workflows/study-runner.asl.json`, `infra/lib/workflow-template.ts`, `infra/test/{asl,jsonata}.test.ts`, `workflow-helpers.ts`, `infra/package*.json` |
| 10 | `workflow` and `alerts` config blocks; `runDeadlineSeconds`, `alertEmail`, `maxConcurrency` | `infra/lib/config.ts`, `infra/config/dev.json`, `infra/test/fixtures/config.json`, `config.test.ts` |
| 11 | The workflow stack; `SIMKIT_DEADLINE_S` on the session container; app wiring | `infra/lib/workflow-stack.ts`, `compute-stack.ts`, `app.ts`, `infra/test/{workflow,compute,app,guardrails,cost}.test.ts` |
| 12 | `sim study start / status / rerun-failed / publish` | `cli/pyproject.toml`, `cli/simcli/*`, `cli/tests/test_study.py` |
| 13 | The five golden studies; `check_golden_m4.sh`; Ahmad's upload script | `scenarios/studies/golden-m4*.yaml`, `sim/tests/unit/test_golden_studies.py`, `sim/tools/check_golden_m4.{sh,py}`, `infra/scripts/upload-golden-inputs.sh` |
| 14 | CI-equivalent run, this report, the evidence | `docs/50-implementations/m4-study-runner.md`, `docs/60-evidence/m4-study-runner.md` |

## Deviations from the plan, with reasons

1. **S3 retries: 1 + 5 attempts, not 5.** Design §4 sets `retries {"mode": "standard", "max_attempts": 5}`, and the code does exactly that. In botocore's `Config`, `max_attempts` counts the retries after the first attempt (`total_max_attempts` would count all), so a write that keeps failing is tried 6 times. The test asserts 6.
2. **A third read failure class.** Design §4 names "missing" and "access denied". A read can also fail after the store's retries for another reason, such as a 503 or a network error. That raises `InputUnreadable` (exit 3, class `input_unreadable`), rather than passing as a bug (exit 1).
3. **S3 retry tests use a `before-send` hook.** botocore's `Stubber` answers above the retry logic, so it cannot show a retry. The "fails then succeeds" and "keeps failing" tests answer below it with a `before-send` hook, so botocore's real retries run. The other S3 tests use `Stubber`, as planned.
4. **Lambda image size (task 6 flag: "past 500 MB, stop and ask").** The expand image is 787,356,910 bytes uncompressed, and the summary image 787,489,126. AWS's own `public.ecr.aws/lambda/python:3.12` base, which design §5 chose, is 757,752,710 bytes, so M4 adds about 30 MB. The 500 MB in the flag was written without the base image's size, which no M4 choice changes. Flagged here, and in the PR, for Ahmad.
5. **No `--platform` on the Lambda `FROM` line.** The pinned digest is a multi-architecture index. The CDK asset passes the platform from `tasks.architecture`, as M1 does for the sim image.
6. **`check_golden_m4.sh` calls a Python checker.** The script builds the image and runs `sim/tools/check_golden_m4.py` inside it. The checks are design §14's, and the script exits non-zero on any difference. Design §2 listed only the `.sh`.
7. **Local pip cache.** `sim/tools/host_checks.sh` and `lambdas/checks.sh` mount a named Docker volume as pip's cache. On this host PyPI's file host ran at about 25 KB/s, and each run would otherwise download every wheel again. CI does not use these scripts.
8. **M1 tests changed, as the spec foresaw:**
   - `app.test.ts`: the stack lists gain the workflow stack. The name check also covers state machines, topics and rules, and accepts exactly `/aws/vendedlogs/states/sumo-sim-<stage>-` (P8). A new case proves `/aws/vendedlogs/states/other-project` still fails.
   - `guardrails.test.ts`: the dev app now has 7 stacks, and every guard still runs on each.
   - `config.test.ts` and `cost.test.ts`: where `budget.email` is null, the test now sets `alerts.email`, because a config with neither is refused (design §8).
   - `compute.test.ts`: gains the `SIMKIT_DEADLINE_S` case.
9. **IAM statements split.** Design §8's "AthenaData" row mixes resources and conditions that one IAM statement cannot hold. It becomes `AthenaReadTables`, `AthenaListPrefixes`, `AthenaBucket` and `AthenaResults`. "ChildExecutions" becomes `StartChildExecutions` (the state machine) and `ChildExecutions` (its executions). The actions and resources are those of the design.
10. **Choices design §7.2 and §7.3 left open, made here for M5b to confirm:**
    - `delivery_waiting_s` is the median of the delivery rows' `waiting_time`;
    - `delivery_trips` is NULL when a run has no delivery row;
    - a plan's `worst_case` is its highest median across conditions;
    - `parameters` holds the plan's variant parameters without seed, condition and world.

    No M4 run has deliveries (they exit 2 until M5b).
11. **A valid run with no gate queue rows fails `summarize`.** Every M2 site has gate detectors, so a NULL `max_gate_queue_m` on a valid run is a data error, not a reason the contract's `null_reason` list holds.
12. **The Lambdas' bucket variable is named `BUCKET`.** The design left the name open.
13. **`infra/package-lock.json`.** npm 11 dropped a stale root `bin` entry when it added `jsonata`; `package.json` declares no `bin`.
14. **Fixes from the pre-PR review** (two independent Claude reviewers, then a re-check):
    - **Render picks.** A plan is never picked as best when any condition's `extra_delay_s` is a lower bound or null. Its worst case is then only a lower bound, or unknown. Design §5.2 bars only the worst condition's lower bound; this is the same rule, applied to the whole worst case.
    - **Streaming errors.** A body that breaks off while `read_bytes` or `download` reads it raises `InputUnreadable` (exit 3), not a bug, and leaves no partial file. botocore's retries do not cover the body.
    - **`rerun-failed`.** The CLI writes `variants-a<N>.jsonl` with a conditional write (a variant list is never overwritten, AGENTS §8). On a 412 it reuses the list when its bytes match, since an earlier attempt wrote it but never started the execution; otherwise it takes the next N. Without this, a failed `StartExecution` would have left `rerun-failed` stuck for good.
    - **`status`.** It also says to publish again when the study has more run records than the summary counted. Such records landed while `summarize` was reading.
    - **The map's results.** The `ResultWriter` prefix is `studies/<id>/map-results`, without the final `/`, because Step Functions adds `/<uuid>/` itself. Results land in `studies/<id>/map-results/<uuid>/`, inside P6's prefix.
    - **Lambda trust policies** carry no `aws:SourceAccount` condition. Lambda's execution-role documentation shows none, and `iam:PassRole` already limits who can hand the role to a function. The state machine's trust policy keeps the condition, which Step Functions documents.
    - **The upload script** skips a key that already holds the same bytes (its single-part ETag is the file's MD5), so a run that broke off part-way can be run again. It still refuses a key that holds other bytes. It hashes with `openssl md5`, so it runs on Linux, macOS or Git Bash, and it is committed executable, as design §13 step 2 runs it.
    - **`check_golden_m4.sh`** passes Docker a Windows path from Git Bash.
    - **Tests.** The workflow test now checks every IAM statement's actions, resources and condition keys against a table, ties each rule to the topic and the topic policy to the rules, and checks the config-driven values away from their defaults.
15. **Risk for the first study (§13 step 3), not a change.** The state machine role has no `lakeformation:GetDataAccess`, which the Step Functions Athena `.sync` sample policy includes. If the account enforces Lake Formation on new catalog objects rather than IAM-only access, the KPI query is denied, and the error names the action.
16. **`cdk synth` warns** that no cross-stack-reference strength is configured, and defaults to "strong". This is CDK 2.278's notice, not an error. The workflow stack adds references to the network, data and compute stacks, as M1's compute stack does.

## Recorded for the post-merge checks

- **Images:**
  - `simkit:ci` is 1,506,661,093 bytes with boto3, against 1,448,833,444 before (+57.8 MB, task 4's flag). The golden tests pass unchanged (9 passed, task 4).
  - The expand Lambda image is 787,356,910 bytes and the summary image 787,489,126. Both are on a 757,752,710-byte AWS base, so M4 adds about 30 MB to each.
- **The Lambda base image's boto3** (AWS does not publish it): 1.43.127, with Python 3.12.16 (digest `sha256:755c7aa5…`). The handlers use only long-standing calls.
- **`jsonata`:** pinned at 2.0.6, the version Step Functions implements. All template expressions pass under it.
- **The golden-run record fixture** was made in the image with M2's golden store:

  ```
  bash sim/tools/golden_store.sh /tmp/gs
  SIMKIT_IMAGE_DIGEST=sha256:000…0 python -m simkit.cli run --store file:///tmp/gs --study-id golden --variant-id fe241ffbd111 --workdir /tmp/w
  ```

## Open questions: answered or default shipped

- **Answered** by Ahmad, and built as answered:
  - OQ-1 (a), OQ-2, OQ-3, OQ-5 (the `delivery.` naming), OQ-11, OQ-19, OQ-21;
  - OQ-23, OQ-24, OQ-26, OQ-27;
  - OQ-25, interim: the `runs` table keeps OpenX.
- **OQ-28:** its choices are built in, and merging the spec PR approves them.
- **Defaults shipped:** OQ-4, OQ-6, OQ-7, OQ-8, OQ-9, OQ-10, OQ-13 to OQ-18, OQ-20, OQ-22.

## Post-merge checklist

Design §13, steps 1–9, unchanged. Two items do not exist yet: the golden site and its delivery origin, which stay open in CLAUDE.md.
