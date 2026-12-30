# AIOps batch m1-fix-2: evidence (stage 60)

The captured output of the checks that kiro-verifier ran on commit `ed6d419cc02b92fc9ce87a3e7dfc81a13ce1e81b` of branch `aiops/m1-fix-2`, one block per command. The batch's report is `docs/50-implementations/aiops-m1-fix-2.md`.

## What this is

- **The verified commit.** The checks ran on `ed6d419cc02b92fc9ce87a3e7dfc81a13ce1e81b` (verification 1), which was the branch's head when they ran. This file and the batch's report are not in that commit: they are committed after it. Verification 3c prints the commit with its parent, `77dffded5f682c60cf4453e20f64bd92be7acada`, and its subject. `git diff --name-only origin/main...HEAD` printed four paths (verification 3a), and verification 3e holds the output of `sha256sum` for those four files. `git status --short --untracked-files=all` printed nothing before the checks and after them (verifications 2 and 13).
- **Ticket #73's own evidence.** It is in `docs/60-evidence/m1-infra-baseline.md`, in the section "Ticket #73: the platform guard's tests pin its stated rules (29 Dec 2026)", from line 3465 to the file's end. This file repeats none of it.
- **What is here.** The captured output of the 20 command lines that kiro-verifier ran: `date -u`, `uname -sr`, the 17 verification commands (verification 3 is five commands, 3a to 3e) and `date -u` again. Under "The order of the run" stands one more block, the output of one `stat` line that kiro-orchestrator ran. Each block starts with `$ ` and the command and ends with the command's exit code as `[exit N]`. All 21 exited 0.

## When and where

The three blocks are the first, the second and the last of the 20 lines: `date -u`, the host's `uname -sr`, and `date -u` again.

```
$ date -u
Tue Dec 29 17:02:20 UTC 2026
[exit 0]
```

```
$ uname -sr
Linux 7.0.0-1018-aws
[exit 0]
```

```
$ date -u
Tue Dec 29 17:09:05 UTC 2026
[exit 0]
```

## How the output was taken, and what is cut

- **How it was taken.** kiro-verifier ran each command as one line of this form: `printf '$ %s\n' '<command>' > <file>; <command> >> <file> 2>&1; echo "[exit $?]" >> <file>`. The 20 lines are in column 4 of `/tmp/aiops-verify-m1-fix-2/lines.tsv`. So a captured file holds `$ ` and the command, then everything the command printed (stdout and stderr together), then `[exit N]`. In the lines of verifications 3c and 12 the command's own single quotes are written `'\''` inside the quoted copy, so that line 1 of `03c.txt` and of `12.txt` shows the command as it ran (`lines.tsv`). Verification 7's command names the captured file of verification 6, `/tmp/aiops-verify-m1-fix-2/verifier/06.txt`.
- **What kiro-verifier's report says of how it sent the lines** (`/tmp/aiops-verify-m1-fix-2/verifier-report.md`, under "open", points (a), (b), (e) and (f)). It sent each of the 20 lines exactly as column 4 has it, each once, in the file's order. Every shell call was a call of its own; the line of verification 4 went out in the same batch as a progress note, which is not a shell call. Every line returned in the foreground before the next was sent. The report also lists calls that are not among the 20 lines: those it names Call 0, R1 and R2 to R5, and four progress notes. They are not in `lines.tsv` and have no captured file, and this file shows nothing of them.
- **Where the captured files are.** `/tmp/aiops-verify-m1-fix-2/verifier/` holds the 20 files: `00-date.txt`, `00-uname.txt`, `01.txt`, `02.txt`, `03a.txt` to `03e.txt`, `04.txt` to `13.txt`, and `14-date.txt`. The folder is outside the repository and is not committed; neither are the other files under `/tmp/aiops-verify-m1-fix-2/` that this file names.
- **Verification 7 prints a line that the block of verification 6 does not show.** Verification 7 prints `346:PASS test/platform.test.ts`, that is line 346 of `06.txt`; that line is above the tail that the block of verification 6 shows (lines 399 to 438), and the captured files are not committed, so this file shows that line's number and text in verification 7's block only.
- **How the blocks got here.** `python3 -B /tmp/aiops-verify-m1-fix-2/fill_blocks.py fill` put each captured file into this file as one block, and its `check` mode compared every block with its captured file afterwards. No line of a block is typed by hand. The script also wrote the table below with the lines after it, the sentence above each block that is a tail, and, under "The order of the run", the block and the sentence after it.
- **What is cut, in this order, and nothing else.**
  1. An output of more than 40 lines is cut to its last 40 lines. The sentence above such a block says so, and of how many lines it is the tail.
  2. Colour codes and carriage returns are removed.
  3. Spaces and tabs at the end of a line are cut.
  4. Lines that are then empty (blank lines), pip's notice lines (they start with `[notice]`) and npm's notice lines (they start with `npm notice`) are dropped.

  No line is added or reordered, and nothing else in a line is changed. The table says, for each captured file, how many lines are dropped or cut and where.

| Captured file | Section of its block | Output lines | Part in the block | Notice lines dropped | Blank lines dropped | Lines with spaces or tabs cut at the end | Lines with colour codes removed | Lines with carriage returns removed |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `00-date.txt` | When and where | 1 | all | none | none | none | none | none |
| `00-uname.txt` | When and where | 1 | all | none | none | none | none | none |
| `14-date.txt` | When and where | 1 | all | none | none | none | none | none |
| `verifier-times.txt` | The order of the run | 20 | all | none | none | none | none | none |
| `01.txt` | Verification 1 | 1 | all | none | none | none | none | none |
| `02.txt` | Verification 2 | 0 | no output | none | none | none | none | none |
| `03a.txt` | Verification 3a | 4 | all | none | none | none | none | none |
| `03b.txt` | Verification 3b | 0 | no output | none | none | none | none | none |
| `03c.txt` | Verification 3c | 1 | all | none | none | none | none | none |
| `03d.txt` | Verification 3d | 1 | all | none | none | none | none | none |
| `03e.txt` | Verification 3e | 4 | all | none | none | none | none | none |
| `04.txt` | Verification 4 | 20 | all | 2 (lines 3 and 4) | 1 (line 2) | none | none | none |
| `05.txt` | Verification 5 | 21 | all | 8 (lines 3, 4, 7, 8, 13, 14, 19 and 20) | 4 (lines 2, 6, 12 and 18) | none | none | none |
| `06.txt` | Verification 6 | 437 | the last 40 lines (lines 399 to 438) | none | 1 (line 413) | none | none | none |
| `07.txt` | Verification 7 | 1 | all | none | none | none | none | none |
| `08.txt` | Verification 8 | 5 | all | none | 1 (line 5) | none | none | none |
| `09.txt` | Verification 9 | 148 | the last 40 lines (lines 110 to 149) | none | 5 (lines 119, 124, 126, 128 and 148) | 2 (lines 117 and 122) | none | none |
| `10.txt` | Verification 10 | 9 | all | none | none | none | none | none |
| `11.txt` | Verification 11 | 123 | the last 40 lines (lines 85 to 124) | none | 1 (line 123) | none | none | none |
| `12.txt` | Verification 12 | 1 | all | none | none | none | none | none |
| `13.txt` | Verification 13 | 0 | no output | none | none | none | none | none |

The line numbers are those of the captured file, whose line 1 is the command. A blank line is a line that is empty or holds only spaces, tabs, colour codes and carriage returns.

In the 21 blocks together, 10 notice lines are dropped (pip's: 10; npm's: 0) and 13 blank lines; 2 lines have spaces or tabs cut at the end, 0 lines have colour codes removed and 0 lines have carriage returns removed.

Each dropped notice line reads as one of these:
- `[notice] A new release of pip is available: 25.0.1 -> 26.3.1`
- `[notice] To update, run: pip install --upgrade pip`

## The order of the run

kiro-orchestrator ran one `stat` line, in the same form as the 20 lines, after the last of them had ended and before this file and the batch's report were written; `/tmp/aiops-verify-m1-fix-2/verifier-times.txt` holds what it wrote. For each captured file, `born` is the time at which the file was created and `last written` the time of the last write to it.

```
$ stat -c '%n | born %w | last written %y' /tmp/aiops-verify-m1-fix-2/verifier/*.txt
/tmp/aiops-verify-m1-fix-2/verifier/00-date.txt | born 2026-12-29 17:02:20.538152531 +0000 | last written 2026-12-29 17:02:20.539152528 +0000
/tmp/aiops-verify-m1-fix-2/verifier/00-uname.txt | born 2026-12-29 17:02:25.375135809 +0000 | last written 2026-12-29 17:02:25.376135805 +0000
/tmp/aiops-verify-m1-fix-2/verifier/01.txt | born 2026-12-29 17:02:30.072119571 +0000 | last written 2026-12-29 17:02:30.073119567 +0000
/tmp/aiops-verify-m1-fix-2/verifier/02.txt | born 2026-12-29 17:02:41.214080251 +0000 | last written 2026-12-29 17:02:41.218080237 +0000
/tmp/aiops-verify-m1-fix-2/verifier/03a.txt | born 2026-12-29 17:02:54.328033985 +0000 | last written 2026-12-29 17:02:54.331692515 +0000
/tmp/aiops-verify-m1-fix-2/verifier/03b.txt | born 2026-12-29 17:02:59.260016941 +0000 | last written 2026-12-29 17:02:59.266016920 +0000
/tmp/aiops-verify-m1-fix-2/verifier/03c.txt | born 2026-12-29 17:03:04.696998159 +0000 | last written 2026-12-29 17:03:04.699998149 +0000
/tmp/aiops-verify-m1-fix-2/verifier/03d.txt | born 2026-12-29 17:03:09.626981146 +0000 | last written 2026-12-29 17:03:09.628981140 +0000
/tmp/aiops-verify-m1-fix-2/verifier/03e.txt | born 2026-12-29 17:03:15.973959244 +0000 | last written 2026-12-29 17:03:15.975959237 +0000
/tmp/aiops-verify-m1-fix-2/verifier/04.txt | born 2026-12-29 17:03:21.629939726 +0000 | last written 2026-12-29 17:04:22.564729444 +0000
/tmp/aiops-verify-m1-fix-2/verifier/05.txt | born 2026-12-29 17:04:30.078703551 +0000 | last written 2026-12-29 17:04:46.541646778 +0000
/tmp/aiops-verify-m1-fix-2/verifier/06.txt | born 2026-12-29 17:04:51.952628080 +0000 | last written 2026-12-29 17:05:23.909517595 +0000
/tmp/aiops-verify-m1-fix-2/verifier/07.txt | born 2026-12-29 17:05:30.452494944 +0000 | last written 2026-12-29 17:05:30.455256910 +0000
/tmp/aiops-verify-m1-fix-2/verifier/08.txt | born 2026-12-29 17:05:38.982465374 +0000 | last written 2026-12-29 17:05:39.223464538 +0000
/tmp/aiops-verify-m1-fix-2/verifier/09.txt | born 2026-12-29 17:05:44.694445572 +0000 | last written 2026-12-29 17:08:09.256939568 +0000
/tmp/aiops-verify-m1-fix-2/verifier/10.txt | born 2026-12-29 17:08:16.538914323 +0000 | last written 2026-12-29 17:08:18.745906672 +0000
/tmp/aiops-verify-m1-fix-2/verifier/11.txt | born 2026-12-29 17:08:23.912888760 +0000 | last written 2026-12-29 17:08:45.854812702 +0000
/tmp/aiops-verify-m1-fix-2/verifier/12.txt | born 2026-12-29 17:08:55.622778865 +0000 | last written 2026-12-29 17:08:55.655778751 +0000
/tmp/aiops-verify-m1-fix-2/verifier/13.txt | born 2026-12-29 17:09:00.663761408 +0000 | last written 2026-12-29 17:09:00.667761394 +0000
/tmp/aiops-verify-m1-fix-2/verifier/14-date.txt | born 2026-12-29 17:09:05.925743198 +0000 | last written 2026-12-29 17:09:05.928174119 +0000
[exit 0]
```

What the lines show: a command line creates its file when it starts and writes it last when it ends, and every file after the first was created after the file before it in the list was last written, so the 20 command lines ran one at a time, in the order of the list.

## Verification 1

```
$ git rev-parse HEAD
ed6d419cc02b92fc9ce87a3e7dfc81a13ce1e81b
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
docs/50-implementations/m1-infra-baseline.md
docs/60-evidence/m1-infra-baseline.md
infra/lib/constructs/platform.ts
infra/test/platform.test.ts
[exit 0]
```

## Verification 3b

```
$ git diff --check origin/main...HEAD
[exit 0]
```

## Verification 3c

```
$ git log --format='%H %P %s' origin/main..HEAD
ed6d419cc02b92fc9ce87a3e7dfc81a13ce1e81b 77dffded5f682c60cf4453e20f64bd92be7acada fix(m1): the platform guard's tests pin its stated rules, and three statements are true (#73)
[exit 0]
```

## Verification 3d

```
$ git rev-parse --abbrev-ref HEAD
aiops/m1-fix-2
[exit 0]
```

## Verification 3e

```
$ sha256sum infra/lib/constructs/platform.ts infra/test/platform.test.ts docs/50-implementations/m1-infra-baseline.md docs/60-evidence/m1-infra-baseline.md
691ae39ae1d6c1ace52dcd0d536f35da8c8e3f02161b90ff56c46b3333c24f66  infra/lib/constructs/platform.ts
4dcf0f452a0dd3f78b58818aa7f77691f0aaf64e7cfaf99713c1251bde5af412  infra/test/platform.test.ts
0483fb4ed78533632d58155accd13dc044688c2b2e83e926e15b5a28c310cce7  docs/50-implementations/m1-infra-baseline.md
2dae45e56e9db2d7be16772e5bb33e2b03b0762f4c93f201577261ef44ef4a4b  docs/60-evidence/m1-infra-baseline.md
[exit 0]
```

## Verification 4

```
$ bash sim/tools/host_checks.sh
All checks passed!
........................................................................ [  6%]
........................................................................ [ 13%]
........................................................................ [ 20%]
........................................................................ [ 27%]
........................................................................ [ 34%]
........................................................................ [ 41%]
........................................................................ [ 48%]
........................................................................ [ 55%]
........................................................................ [ 62%]
........................................................................ [ 69%]
........................................................................ [ 76%]
........................................................................ [ 83%]
........................................................................ [ 90%]
........................................................................ [ 96%]
................................                                         [100%]
1040 passed, 125 deselected in 52.01s
[exit 0]
```

## Verification 5

```
$ bash lambdas/checks.sh lambdas/expand lambdas/summary cli
== lambdas/expand
..............................                                           [100%]
30 passed in 0.19s
== lambdas/summary
............................................................             [100%]
60 passed in 0.27s
== cli
.............................................                            [100%]
45 passed in 0.82s
[exit 0]
```

## Verification 6

The block is the tail of the output: the last 40 of its 437 lines (lines 399 to 438 of `06.txt`).

```
$ bash infra/scripts/ci-local.sh
PASS test/app.test.ts
  the dev app
    ✓ every stack synthesizes without the bootstrap context: network, data, compute, capacity, cost (R9.2) (158 ms)
    ✓ with -c bootstrap=true the bootstrap stack is added, and only then (R6.5, R9.2)
    ✓ every stack passes every guardrail (R9.1) (2 ms)
    ✓ no stack needs a context lookup (R1.5)
    ✓ every stack uses the project qualifier sumosim (OQ-2)
    ✓ every stack is in the stage Region except the cost stack, which is in budget.region; none in us-east-1 (R1.6, OQ-10) (1 ms)
    ✓ every taggable resource carries project, stage and owner, raw CfnResources included (R2.2) (1 ms)
    ✓ every stack name, and every physical name M1 sets, starts with the sumo-sim prefix (R2.1)
    ✓ the prefix allowance accepts exactly the Step Functions log group path, and nothing else new (OQ-21, P8)
    ✓ the Glue tables are the five Parquet result tables plus runs, inside the sumo_sim database
    ✓ no account id, ARN or Region literal in lib/ or bin/ (R1.3) (3 ms)
    ✓ bin/sumo-sim.ts synthesizes the dev app as cdk synth runs it, and a bad stage fails with the file named (R1.4) (1961 ms)
Test Suites: 15 passed, 15 total
Tests:       281 passed, 281 total
Snapshots:   0 total
Time:        4.532 s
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

## Verification 7

```
$ grep -n -e "PASS test/platform.test.ts" /tmp/aiops-verify-m1-fix-2/verifier/06.txt
346:PASS test/platform.test.ts
[exit 0]
```

## Verification 8

```
$ docker build -q -t simkit:dev sim
DEPRECATED: The legacy builder is deprecated and will be removed in a future release.
            Install the buildx component to build images with BuildKit:
            https://docs.docker.com/go/buildx/
sha256:2f172637ef400700ce3a60c9440706cd30420e789b3898c466a6a1b896472078
[exit 0]
```

## Verification 9

The block is the tail of the output: the last 40 of its 148 lines (lines 110 to 149 of `09.txt`).

```
$ docker run --memory 8g --rm --network none simkit:dev pytest -m golden -v
tests/golden/test_m2_flows.py::test_m2_flows_later_begin_drops_the_vehicles_due_before_it[product-on-half-float-below-period-begin-period-29.997-begin-40] PASSED [ 80%]
tests/golden/test_m2_flows.py::test_m2_flows_without_begin_starts_at_the_simulation_begin_and_simkit_refuses_it[begin-50] PASSED [ 80%]
tests/golden/test_m2_flows.py::test_m2_flows_without_begin_starts_at_the_simulation_begin_and_simkit_refuses_it[begin-65] PASSED [ 81%]
tests/golden/test_m5b.py::test_runs_complete PASSED                      [ 82%]
tests/golden/test_m5b.py::test_tripinfo_holds_the_worlds_member_types PASSED [ 83%]
tests/golden/test_m5b.py::test_due_deliveries_appear_in_tripinfo PASSED  [ 84%]
tests/golden/test_m5b.py::test_baselines_hold_no_delivery PASSED         [ 84%]
tests/golden/test_m5b.py::test_storm_speeds_drop_inside_its_window
[m5b golden] baseline=False 22:05-22:10 mean speed (m/s), dry -> storm: CG 13.11 -> 6.40, CN 13.13 -> 6.21, CS 12.73 -> 6.38, CW 12.11 -> 5.73, SC 9.82 -> 5.11, WC 9.44 -> 5.17
[m5b golden] baseline=True 22:05-22:10 mean speed (m/s), dry -> storm: CN 13.11 -> 6.20, CS 12.70 -> 6.38, CW 12.09 -> 5.73, SC 9.81 -> 5.11, WC 9.46 -> 5.26
PASSED [ 85%]
tests/golden/test_m5b.py::test_print_persona_mix
[m5b golden] dry baseline=False valid=True: delivery.golden-mixer-v0 3, persona.passenger.angry 21, persona.passenger.anxious 17, persona.passenger.careful 32, persona.passenger.dissociative 13, persona.passenger.risky 20
[m5b golden] dry baseline=True valid=True: persona.passenger.angry 21, persona.passenger.anxious 17, persona.passenger.careful 32, persona.passenger.dissociative 13, persona.passenger.risky 20
[m5b golden] golden-storm-v0 baseline=False valid=True: delivery.golden-mixer-v0 3, persona.passenger.angry 21, persona.passenger.anxious 17, persona.passenger.careful 32, persona.passenger.dissociative 13, persona.passenger.risky 20
[m5b golden] golden-storm-v0 baseline=True valid=True: persona.passenger.angry 21, persona.passenger.anxious 17, persona.passenger.careful 32, persona.passenger.dissociative 13, persona.passenger.risky 20
PASSED                  [ 86%]
tests/golden/test_m5b.py::test_world_routes_are_sorted_and_hold_no_types PASSED [ 87%]
tests/golden/test_m5b.py::test_same_routes_in_both_worlds PASSED         [ 88%]
tests/golden/test_m5b_defaults.py::test_m5b_defaults_packaged_file_equals_the_image PASSED [ 88%]
tests/golden/test_m5b_defaults.py::test_m5b_defaults_regenerate_byte_identical PASSED [ 89%]
tests/golden/test_m5b_sumo.py::test_m5b_sumo_distribution_members_seed_and_shared_stream PASSED [ 90%]
tests/golden/test_m5b_sumo.py::test_m5b_sumo_types_defined_twice_or_not_at_all_exit_1 PASSED [ 91%]
tests/golden/test_m5b_sumo.py::test_m5b_sumo_fractional_departures_and_run_edges PASSED [ 92%]
tests/golden/test_m5b_sumo.py::test_m5b_sumo_variable_speed_signs PASSED [ 92%]
tests/golden/test_m5b_sumo.py::test_m5b_sumo_rerouter_needs_edges_and_soft_closing PASSED [ 93%]
tests/golden/test_m5b_sumo.py::test_m5b_sumo_lane_closings PASSED        [ 94%]
tests/golden/test_m5b_sumo.py::test_m5b_sumo_lane_closing_cuts_a_kerb_lane_turn PASSED [ 95%]
tests/golden/test_m5b_sumo.py::test_m5b_sumo_delivery_trips PASSED       [ 96%]
tests/golden/test_m5b_sumo.py::test_m5b_sumo_delivery_on_service_roads[delivery pedestrian bicycle--truck-True-1-is not allowed on any lane of via edge] PASSED [ 96%]
tests/golden/test_m5b_sumo.py::test_m5b_sumo_delivery_on_service_roads[delivery pedestrian bicycle--truck-False-1-has no valid route] PASSED [ 97%]
tests/golden/test_m5b_sumo.py::test_m5b_sumo_delivery_on_service_roads[delivery pedestrian bicycle--delivery-True-0-] PASSED [ 98%]
tests/golden/test_m5b_sumo.py::test_m5b_sumo_delivery_on_service_roads[-delivery pedestrian bicycle-truck-False-1-is not allowed to depart] PASSED [ 99%]
tests/golden/test_m5b_sumo.py::test_m5b_sumo_traci_from_sumo_tools PASSED [100%]
=============== 125 passed, 1040 deselected in 143.62s (0:02:23) ===============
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
sha256:2f172637ef400700ce3a60c9440706cd30420e789b3898c466a6a1b896472078
[exit 0]
```

## Verification 13

```
$ git status --short --untracked-files=all
[exit 0]
```
