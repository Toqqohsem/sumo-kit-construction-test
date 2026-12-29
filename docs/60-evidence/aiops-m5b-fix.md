# AIOps batch m5b-fix: evidence (stage 60)

The output of the 14 verification commands that kiro-verifier ran on the commit that was the head of batch `aiops/m5b-fix` at the time, with the time before and after them and the host's kernel. The batch's report is `docs/50-implementations/aiops-m5b-fix.md`.

## What this is

- **The commit.** The commands ran on `02fbfc1af52da1fc1c554b0635e95b037e5524ef` (verification 1), the head of the batch when they ran. This file and the batch's report are not in that commit: they are committed after it. Against `origin/main` it changes three files (verification 3a). The tree was clean before the checks and after them (verifications 2 and 13).
- **Ticket #38's own evidence is not here.** It is in `docs/60-evidence/m5b-personas-deliveries.md`, in the sections "Ticket #38 (28 Dec 2026): the summary tested with real delivery KPI values" (from line 1951) and "Ticket #38, after the loop's review (28 Dec 2026)" (from line 4147). This file repeats none of it.
- **What is here.** One run of 17 command lines: `date -u`, `uname -sr`, the 14 verification commands, and `date -u` again. Each block starts with `$ ` and the command and ends with the command's exit code as `[exit N]`. All 17 exited 0.

## When and where

The three blocks below are the first, the second and the last of the 17 lines, in the order kiro-verifier ran them. The worktree was `/home/ubuntu/.aiops/worktrees/m5b-fix`: line 5 of `07.txt` names it. That line is above the tail shown under "Verification 7", and the captured files are not committed, so this file does not show it.

```
$ date -u
Mon Dec 28 18:31:48 UTC 2026
[exit 0]
```

```
$ uname -sr
Linux 7.0.0-1018-aws
[exit 0]
```

```
$ date -u
Mon Dec 28 18:37:47 UTC 2026
[exit 0]
```

## How the output was taken, and what is cut

- **How it was taken.** kiro-verifier ran each command from the worktree's root as one line of this form: `printf '$ %s\n' '<command>' > <file>; <command> >> <file> 2>&1; echo "[exit $?]" >> <file>`. So a captured file holds `$ ` and the command, then everything the command printed (stdout and stderr together), then `[exit N]`. In verification 12's line the command's own single quotes are written `'\''` inside the quoted copy, so that line 1 of `12.txt` shows the command as it ran.
- **Where the captured files are.** `/tmp/aiops-verify-m5b-fix/verifier/` holds the 17 files: `00-date.txt`, `00-uname.txt`, `01.txt`, `02.txt`, `03a.txt`, `03b.txt`, `04.txt` to `13.txt` and `14-date.txt`. The folder is outside the repository and is not committed.
- **How the blocks got here.** `python3 -B /tmp/aiops-verify-m5b-fix/fill_blocks.py fill` put each captured file into this file as one block, and its `check` mode compared every block with its captured file afterwards. No line of a block is typed by hand. The script also wrote the table below with the lines after it, and the sentence above each block that is a tail.
- **What is cut, in this order, and nothing else:**
  1. An output of more than 40 lines is cut to its last 40 lines. The sentence above such a block says so, and of how many lines it is the tail.
  2. pip's `[notice]` lines and blank lines are dropped.
  3. Spaces and tabs at the end of a line are cut.

No line is added or reordered, and nothing else in a line is changed. The table says, for each captured file, how many lines are dropped or cut and where. Its line numbers are those of the captured file, whose line 1 is the command.

| Captured file | Heading of its block | Output lines | Part in the block | `[notice]` lines dropped | Blank lines dropped | Lines with spaces or tabs cut at the end |
| --- | --- | --- | --- | --- | --- | --- |
| `00-date.txt` | When and where | 1 | all | none | none | none |
| `00-uname.txt` | When and where | 1 | all | none | none | none |
| `14-date.txt` | When and where | 1 | all | none | none | none |
| `01.txt` | Verification 1 | 1 | all | none | none | none |
| `02.txt` | Verification 2 | 0 | no output | none | none | none |
| `03a.txt` | Verification 3a | 3 | all | none | none | none |
| `03b.txt` | Verification 3b | 0 | no output | none | none | none |
| `04.txt` | Verification 4 | 17 | all | 2 (lines 3 and 4) | 1 (line 2) | none |
| `05.txt` | Verification 5 | 9 | all | 4 (lines 3, 4, 7 and 8) | 2 (lines 2 and 6) | none |
| `06.txt` | Verification 6 | 21 | all | 8 (lines 3, 4, 7, 8, 13, 14, 19 and 20) | 4 (lines 2, 6, 12 and 18) | none |
| `07.txt` | Verification 7 | 420 | the last 40 lines (lines 382 to 421) | none | 1 (line 396) | none |
| `08.txt` | Verification 8 | 5 | all | none | 1 (line 5) | none |
| `09.txt` | Verification 9 | 72 | the last 40 lines (lines 34 to 73) | none | 5 (lines 43, 48, 50, 52 and 72) | 2 (lines 41 and 46) |
| `10.txt` | Verification 10 | 9 | all | none | none | none |
| `11.txt` | Verification 11 | 123 | the last 40 lines (lines 85 to 124) | none | 1 (line 123) | none |
| `12.txt` | Verification 12 | 1 | all | none | none | none |
| `13.txt` | Verification 13 | 0 | no output | none | none | none |

In the 17 blocks together, 14 `[notice]` lines and 15 blank lines are dropped, and 2 lines have spaces or tabs cut at the end.

Each dropped `[notice]` line reads as one of these:
- `[notice] A new release of pip is available: 25.0.1 -> 26.3.1`
- `[notice] To update, run: pip install --upgrade pip`

## Verification 1

```
$ git rev-parse HEAD
02fbfc1af52da1fc1c554b0635e95b037e5524ef
[exit 0]
```

## Verification 2

```
$ git status --short --untracked-files=all
[exit 0]
```

## Verification 3a

```
$ git diff --name-only origin/main...HEAD
docs/50-implementations/m5b-personas-deliveries.md
docs/60-evidence/m5b-personas-deliveries.md
lambdas/summary/tests/test_kpi.py
[exit 0]
```

## Verification 3b

```
$ git diff --check origin/main...HEAD
[exit 0]
```

## Verification 4

```
$ bash sim/tools/host_checks.sh
All checks passed!
........................................................................ [  8%]
........................................................................ [ 17%]
........................................................................ [ 25%]
........................................................................ [ 34%]
........................................................................ [ 42%]
........................................................................ [ 51%]
........................................................................ [ 59%]
........................................................................ [ 68%]
........................................................................ [ 76%]
........................................................................ [ 85%]
........................................................................ [ 93%]
....................................................                     [100%]
844 passed, 49 deselected in 51.28s
[exit 0]
```

## Verification 5

```
$ bash lambdas/checks.sh lambdas/summary
== lambdas/summary
............................................................             [100%]
60 passed in 0.19s
[exit 0]
```

## Verification 6

```
$ bash lambdas/checks.sh lambdas/expand lambdas/summary cli
== lambdas/expand
..............................                                           [100%]
30 passed in 0.18s
== lambdas/summary
............................................................             [100%]
60 passed in 0.19s
== cli
.............................................                            [100%]
45 passed in 0.79s
[exit 0]
```

## Verification 7

The block is the tail of the output: the last 40 of its 420 lines (lines 382 to 421 of `07.txt`).

```
$ bash infra/scripts/ci-local.sh
PASS test/app.test.ts
  the dev app
    ✓ every stack synthesizes without the bootstrap context: network, data, compute, capacity, cost (R9.2) (161 ms)
    ✓ with -c bootstrap=true the bootstrap stack is added, and only then (R6.5, R9.2) (1 ms)
    ✓ every stack passes every guardrail (R9.1) (3 ms)
    ✓ no stack needs a context lookup (R1.5)
    ✓ every stack uses the project qualifier sumosim (OQ-2)
    ✓ every stack is in the stage Region except the cost stack, which is in budget.region; none in us-east-1 (R1.6, OQ-10)
    ✓ every taggable resource carries project, stage and owner, raw CfnResources included (R2.2) (2 ms)
    ✓ every stack name, and every physical name M1 sets, starts with the sumo-sim prefix (R2.1)
    ✓ the prefix allowance accepts exactly the Step Functions log group path, and nothing else new (OQ-21, P8) (1 ms)
    ✓ the Glue tables are the five Parquet result tables plus runs, inside the sumo_sim database
    ✓ no account id, ARN or Region literal in lib/ or bin/ (R1.3) (3 ms)
    ✓ bin/sumo-sim.ts synthesizes the dev app as cdk synth runs it, and a bad stage fails with the file named (R1.4) (1981 ms)
Test Suites: 15 passed, 15 total
Tests:       268 passed, 268 total
Snapshots:   0 total
Time:        4.542 s
Ran all test suites.
+ npx cdk synth --quiet -c stage=dev
WARNING No cross-stack-reference strength configured, defaulting to "strong". We recommend you set feature flag "@aws-cdk/core:defaultCrossStackReferences" to "both", then deploy everywhere, then set it to "weak". Alternatively, set it to "strong" explicitly to lock in the current producer-protecting behavior. (See: https://github.com/aws/aws-cdk/blob/main/packages/aws-cdk-lib/README.md#reference-strength) (Construct Annotations)
   Compute
   Acknowledge with 'Annotation::@aws-cdk/core:crossStackReferencesDefaultStrong'
Successfully synthesized to /w/infra/cdk.out
Supply a stack id (Network, Data, Compute, Capacity, Workflow, Cost) to display its template.
86 feature flags are not configured. Run 'cdk flags --unstable=flags' to learn more.
+ node scripts/synth-summary.js cdk.out
sumo-sim-dev-network     aws://614817374855/ap-southeast-5     17 resources
    EC2::VPC x1, EC2::Subnet x2, EC2::RouteTable x2, EC2::SubnetRouteTableAssociation x2, Custom::VpcRestrictDefaultSG x1, EC2::VPCEndpoint x4, IAM::Role x1, Lambda::Function x1, EC2::SecurityGroup x2, EC2::SecurityGroupIngress x1
sumo-sim-dev-data        aws://614817374855/ap-southeast-5     10 resources
    S3::Bucket x1, S3::BucketPolicy x1, Glue::Database x1, Athena::WorkGroup x1, Glue::Table x6
sumo-sim-dev-compute     aws://614817374855/ap-southeast-5      6 resources
    ECS::Cluster x1, Logs::LogGroup x1, IAM::Role x2, ECS::TaskDefinition x2
sumo-sim-dev-capacity    aws://614817374855/ap-southeast-5      1 resources
    ECS::ClusterCapacityProviderAssociations x1
sumo-sim-dev-workflow    aws://614817374855/ap-southeast-5     15 resources
    Logs::LogGroup x3, IAM::Role x3, Lambda::Function x2, StepFunctions::StateMachine x1, SNS::Topic x1, SNS::Subscription x1, SNS::TopicPolicy x1, Events::Rule x3
sumo-sim-dev-cost        aws://614817374855/ap-southeast-1      2 resources
    Budgets::Budget x1, CDK::Metadata x1
[exit 0]
```

## Verification 8

```
$ docker build -q -t simkit:dev sim
DEPRECATED: The legacy builder is deprecated and will be removed in a future release.
            Install the buildx component to build images with BuildKit:
            https://docs.docker.com/go/buildx/
sha256:f3ed1b85e9ab26f7e974311e084755553d238606d284f4a5e8ea8833738f6b56
[exit 0]
```

## Verification 9

The block is the tail of the output: the last 40 of its 72 lines (lines 34 to 73 of `09.txt`).

```
$ docker run --memory 8g --rm --network none simkit:dev pytest -m golden -v
tests/golden/test_golden.py::test_meso_routes_load_as_session_routes PASSED [ 48%]
tests/golden/test_golden.py::test_vehicle_skipped_by_real_sumo_is_exit_5 PASSED [ 51%]
tests/golden/test_golden.py::test_ssm_conflicts_table PASSED             [ 53%]
tests/golden/test_m5b.py::test_runs_complete PASSED                      [ 55%]
tests/golden/test_m5b.py::test_tripinfo_holds_the_worlds_member_types PASSED [ 57%]
tests/golden/test_m5b.py::test_due_deliveries_appear_in_tripinfo PASSED  [ 59%]
tests/golden/test_m5b.py::test_baselines_hold_no_delivery PASSED         [ 61%]
tests/golden/test_m5b.py::test_storm_speeds_drop_inside_its_window
[m5b golden] baseline=False 22:05-22:10 mean speed (m/s), dry -> storm: CG 13.11 -> 6.40, CN 13.13 -> 6.21, CS 12.73 -> 6.38, CW 12.11 -> 5.73, SC 9.82 -> 5.11, WC 9.44 -> 5.17
[m5b golden] baseline=True 22:05-22:10 mean speed (m/s), dry -> storm: CN 13.11 -> 6.20, CS 12.70 -> 6.38, CW 12.09 -> 5.73, SC 9.81 -> 5.11, WC 9.46 -> 5.26
PASSED [ 63%]
tests/golden/test_m5b.py::test_print_persona_mix
[m5b golden] dry baseline=False valid=True: delivery.golden-mixer-v0 3, persona.passenger.angry 21, persona.passenger.anxious 17, persona.passenger.careful 32, persona.passenger.dissociative 13, persona.passenger.risky 20
[m5b golden] dry baseline=True valid=True: persona.passenger.angry 21, persona.passenger.anxious 17, persona.passenger.careful 32, persona.passenger.dissociative 13, persona.passenger.risky 20
[m5b golden] golden-storm-v0 baseline=False valid=True: delivery.golden-mixer-v0 3, persona.passenger.angry 21, persona.passenger.anxious 17, persona.passenger.careful 32, persona.passenger.dissociative 13, persona.passenger.risky 20
[m5b golden] golden-storm-v0 baseline=True valid=True: persona.passenger.angry 21, persona.passenger.anxious 17, persona.passenger.careful 32, persona.passenger.dissociative 13, persona.passenger.risky 20
PASSED                  [ 65%]
tests/golden/test_m5b.py::test_world_routes_are_sorted_and_hold_no_types PASSED [ 67%]
tests/golden/test_m5b.py::test_same_routes_in_both_worlds PASSED         [ 69%]
tests/golden/test_m5b_defaults.py::test_m5b_defaults_packaged_file_equals_the_image PASSED [ 71%]
tests/golden/test_m5b_defaults.py::test_m5b_defaults_regenerate_byte_identical PASSED [ 73%]
tests/golden/test_m5b_sumo.py::test_m5b_sumo_distribution_members_seed_and_shared_stream PASSED [ 75%]
tests/golden/test_m5b_sumo.py::test_m5b_sumo_types_defined_twice_or_not_at_all_exit_1 PASSED [ 77%]
tests/golden/test_m5b_sumo.py::test_m5b_sumo_fractional_departures_and_run_edges PASSED [ 79%]
tests/golden/test_m5b_sumo.py::test_m5b_sumo_variable_speed_signs PASSED [ 81%]
tests/golden/test_m5b_sumo.py::test_m5b_sumo_rerouter_needs_edges_and_soft_closing PASSED [ 83%]
tests/golden/test_m5b_sumo.py::test_m5b_sumo_lane_closings PASSED        [ 85%]
tests/golden/test_m5b_sumo.py::test_m5b_sumo_lane_closing_cuts_a_kerb_lane_turn PASSED [ 87%]
tests/golden/test_m5b_sumo.py::test_m5b_sumo_delivery_trips PASSED       [ 89%]
tests/golden/test_m5b_sumo.py::test_m5b_sumo_delivery_on_service_roads[delivery pedestrian bicycle--truck-True-1-is not allowed on any lane of via edge] PASSED [ 91%]
tests/golden/test_m5b_sumo.py::test_m5b_sumo_delivery_on_service_roads[delivery pedestrian bicycle--truck-False-1-has no valid route] PASSED [ 93%]
tests/golden/test_m5b_sumo.py::test_m5b_sumo_delivery_on_service_roads[delivery pedestrian bicycle--delivery-True-0-] PASSED [ 95%]
tests/golden/test_m5b_sumo.py::test_m5b_sumo_delivery_on_service_roads[-delivery pedestrian bicycle-truck-False-1-is not allowed to depart] PASSED [ 97%]
tests/golden/test_m5b_sumo.py::test_m5b_sumo_traci_from_sumo_tools PASSED [100%]
===================== 49 passed, 844 deselected in 56.38s ======================
[exit 0]
```

## Verification 10

```
$ docker run --memory 8g --rm --network none -v "$PWD/sim/tests:/s:ro" -v "$PWD/sim/tools:/t:ro" simkit:dev python /t/check_bundles.py /s/golden
net: 2 file hashes match
w1: 1 file hashes match
w1: begin 79200.0 end 80100.0; loaded 113 inserted 113 running 8 waiting 0; teleports 0; collisions 0; warnings 0
w1-overload: 1 file hashes match
w1-overload: begin 79200.0 end 80100.0; loaded 722 inserted 128 running 124 waiting 594; teleports 4; collisions 0; warnings 8
w2-dry: 1 file hashes match
w2-dry: begin 79200.0 end 80100.0; loaded 103 inserted 103 running 9 waiting 0; teleports 0; collisions 0; warnings 0
w2-storm: 1 file hashes match
w2-storm: begin 79200.0 end 80100.0; loaded 103 inserted 103 running 9 waiting 0; teleports 0; collisions 0; warnings 0
[exit 0]
```

## Verification 11

The block is the tail of the output: the last 40 of its 123 lines (lines 85 to 124 of `11.txt`).

```
$ bash sim/tools/check_golden_m4.sh
PASS  golden-m4-overload 54291de66ff5: no conflicts table with SSM off
PASS  golden-m4-overload 633d4a92d872 tripinfo: record rows 128 = Parquet 128
PASS  golden-m4-overload 633d4a92d872 edgedata: record rows 36 = Parquet 36
PASS  golden-m4-overload 633d4a92d872 gate_queue: record rows 3 = Parquet 3
PASS  golden-m4-overload 633d4a92d872 stats: record rows 1 = Parquet 1
PASS  golden-m4-overload 633d4a92d872: no conflicts table with SSM off
PASS  golden-m4-overload 917416ff6f4d tripinfo: record rows 128 = Parquet 128
PASS  golden-m4-overload 917416ff6f4d edgedata: record rows 36 = Parquet 36
PASS  golden-m4-overload 917416ff6f4d gate_queue: record rows 3 = Parquet 3
PASS  golden-m4-overload 917416ff6f4d stats: record rows 1 = Parquet 1
PASS  golden-m4-overload 917416ff6f4d: no conflicts table with SSM off
PASS  twin 266e04d88cf1 tripinfo: byte-identical Parquet
PASS  twin 266e04d88cf1 edgedata: byte-identical Parquet
PASS  twin 266e04d88cf1 gate_queue: byte-identical Parquet
PASS  twin 266e04d88cf1 stats: byte-identical Parquet
twin 266e04d88cf1: record fields that differ: ['study_id', 'tables.edgedata.key', 'tables.gate_queue.key', 'tables.stats.key', 'tables.tripinfo.key', 'timing', 'variant.study_id']
PASS  twin 266e04d88cf1: records differ only in study_id, variant.study_id, tables.<t>.key and timing
PASS  twin bf4ed23afb8a tripinfo: byte-identical Parquet
PASS  twin bf4ed23afb8a edgedata: byte-identical Parquet
PASS  twin bf4ed23afb8a gate_queue: byte-identical Parquet
PASS  twin bf4ed23afb8a stats: byte-identical Parquet
twin bf4ed23afb8a: record fields that differ: ['study_id', 'tables.edgedata.key', 'tables.gate_queue.key', 'tables.stats.key', 'tables.tripinfo.key', 'timing', 'variant.study_id']
PASS  twin bf4ed23afb8a: records differ only in study_id, variant.study_id, tables.<t>.key and timing
PASS  twin e80119dedb04 tripinfo: byte-identical Parquet
PASS  twin e80119dedb04 edgedata: byte-identical Parquet
PASS  twin e80119dedb04 gate_queue: byte-identical Parquet
PASS  twin e80119dedb04 stats: byte-identical Parquet
twin e80119dedb04: record fields that differ: ['study_id', 'tables.edgedata.key', 'tables.gate_queue.key', 'tables.stats.key', 'tables.tripinfo.key', 'timing', 'variant.study_id']
PASS  twin e80119dedb04: records differ only in study_id, variant.study_id, tables.<t>.key and timing
golden-m4 seed 1 tripinfo: {'rows': 113, 'unfinished': 8, 'null_vtype': 0, 'null_depart_delay': 0, 'null_time_loss': 0}
PASS  golden-m4 seed 1 tripinfo: 113 rows, 8 unfinished, no null vtype, depart_delay or time_loss
golden-m4-overload seed 1 tripinfo: {'rows': 128, 'unfinished': 124, 'null_vtype': 0, 'null_depart_delay': 0, 'null_time_loss': 0}
PASS  golden-m4-overload seed 1 tripinfo: 128 rows, 124 unfinished
timeLoss case blocker: depart 0.00 departDelay 0.00 duration 137.00 timeLoss 6.32
timeLoss case late: depart 64.00 departDelay 63.00 duration 85.00 timeLoss 7.72
timeLoss case free: depart 300.00 departDelay 0.00 duration 78.00 timeLoss 6.16
PASS  the held vehicle's timeLoss is well below its departDelay: timeLoss leaves out departDelay
PASS  the held vehicle loses about as much time on the road as the free one
ALL PASS
[exit 0]
```

## Verification 12

```
$ docker image inspect simkit:dev --format '{{.Id}}'
sha256:f3ed1b85e9ab26f7e974311e084755553d238606d284f4a5e8ea8833738f6b56
[exit 0]
```

## Verification 13

```
$ git status --short --untracked-files=all
[exit 0]
```
