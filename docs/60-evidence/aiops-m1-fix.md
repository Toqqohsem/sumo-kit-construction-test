# AIOps batch m1-fix: evidence (stage 60)

## What this is

This file holds the real output of the 12 commands of job `verify-m1-fix`. `kiro-verifier` ran them on the head commit of batch `aiops/m1-fix`, before the batch's pull request opens. Each of the 12 exited 0.

- **The batch** holds one commit on top of `origin/main`. Read from `git log --oneline origin/main..HEAD`, it is `5f04e12 fix(m1): refuse a task architecture the simulation image is not built for (#40)`.
- **The head** is `5f04e120b5c7f760867571f461c0487e11393270` (verification 1).
- **Ticket #40's own evidence** is in `docs/60-evidence/m1-infra-baseline.md`, from line 2171, under the heading "Ticket #40: synthesis refuses a task architecture the simulation image is not built for (11 Dec 2026)". It is not repeated here.
- **The batch's report** is `docs/50-implementations/aiops-m1-fix.md`.

## Which commands

The job's brief lists the 12 commands. Two files were read for this section, and nothing in them was run for it: `.github/workflows/ci.yml` and the table "Commands that matter" in `ops/aiops/CONTEXT.md` (lines 85 to 95).

- **Verifications 1, 2, 3a, 3b and 11 read the git state:** the head commit, the working tree before and after the run, the files changed against `origin/main`, and white-space errors in that change. The list of verification 3a is the one CI's evidence rule reads (`ci.yml`, lines 22 to 32; the `git diff --name-only` is on line 25). CI writes the base as the pull request's base branch; the brief's command names `origin/main`.
- **Verifications 4 to 10 are the commands of CONTEXT.md's table,** whose last row (line 95) calls them "Everything CI runs":
  - verification 4 is line 89, run with no path;
  - verification 5 is line 90;
  - verification 6 is line 91;
  - verifications 7 and 8 are line 92, the table's one golden line, split at its `&&` so that each command has its own exit code;
  - verification 9 is line 93, the golden bundle check;
  - verification 10 is line 94, M4's local end-to-end check.
- **The test steps of `ci.yml`,** read from the workflow and not run: "simkit lint and unit tests" (line 40), "Golden scenario inside the simulation image" (line 47), "Lambda and CLI tests" (line 53), "CDK assertion tests and synth" (line 67) and "Viewer tests and build" (line 75). Verifications 4, 7 with 8, 5 and 6 are the local forms of the first four. The viewer step runs only when `viewer/package.json` exists (line 76); the worktree has no `viewer/` folder.
- **Verifications 9 and 10** are in the table and are not steps of `ci.yml`.
- **Not verifications:** the two `date -u` lines, the `uname -sr` line and the read after verification 6.

## When and where

On 11 Dec 2026 (UTC), on the agent host, in the worktree `/home/ubuntu/.aiops/worktrees/m1-fix` (branch `aiops/m1-fix`), on the commit that verification 1 prints.

`date -u` before the first verification:

```
$ date -u
Fri Dec 11 14:38:12 UTC 2026
[exit 0]
```

The host's `uname -sr`:

```
$ uname -sr
Linux 7.0.0-1018-aws
[exit 0]
```

`date -u` after the last verification:

```
$ date -u
Fri Dec 11 14:43:35 UTC 2026
[exit 0]
```

## Who ran what

- **`kiro-verifier` ran 16 command lines,** in the order kiro-orchestrator gave them: `date -u`, `uname -sr`, verifications 1 to 6, the read of `06.txt`, verifications 7 to 11, and `date -u` again. The command in each verification line is the one the job's brief writes, character for character. That was checked in `lines.tsv`, column 3, against the list in kiro-doc-writer's sub-brief, which gives the commands as the job's brief writes them. Line 1 of each captured file holds the same command.
- **What kiro-orchestrator told it:** to start every line from the worktree's root, one line per shell call, once each.
- **What rests on `kiro-verifier`'s own report:** that the lines ran in that order, from that folder, one at a time and each in its exact form. The report is quoted in its section below.
- **What the captured files show of that,** and no more:
  - the two `date -u` outputs are in order: the one after the last verification gives a later time than the one before the first;
  - verification 1 gives the head commit of the worktree's branch, the commit that `git log --oneline origin/main..HEAD` names;
  - the relative paths of verifications 4 to 7 and 10 resolved, and so did the `$PWD` paths of verification 9: each of those commands exited 0 and printed the output of its own checks;
  - line 5 of `06.txt` names the worktree: it mounts `/home/ubuntu/.aiops/worktrees/m1-fix` into the container as the source. That line is above the tail, so it is in no block;
  - the read after verification 6 printed lines 346, 397 and 398 of `06.txt`, so it ran after verification 6 had written them.

  The captured files do not show that each line ran once, alone and in its own shell call.
- **kiro-orchestrator** wrote the 16 lines (`make_lines.py`, `lines.tsv`) and `fill_blocks.py`, took the sha256 of the 16 captured files right after the run (`verifier.sha256`) and saved `kiro-verifier`'s answer (`verifier-report.md`). It ran none of verifications 3a to 10 itself. Before the run and after it, it read the git state on its own (`git rev-parse HEAD`, `git status`, `git log`, `git show`), outside the captured run; the blocks of verifications 1, 2 and 11 are `kiro-verifier`'s lines. These are its own statements, in its sub-briefs to kiro-doc-writer. The 16 files still have the hashes of `verifier.sha256`: the script's `check` compares them.
- **kiro-doc-writer** wrote the text of this file. The script put the blocks and the quote in.

## How the output was taken

Each of the 16 command lines has this form (`lines.tsv`, column 4):

`printf '$ %s\n' '<command>' > <file>; <command> >> <file> 2>&1; echo "[exit $?]" >> <file>`

It writes one captured file:
- line 1 is `$ ` and the command;
- then comes everything the command printed, stdout and stderr together;
- the last line is `[exit N]`, N being the command's exit code.

The 16 captured files are in `/tmp/aiops-verify-m1-fix/verifier/`: `00-date.txt`, `00-uname.txt`, `01.txt`, `02.txt`, `03a.txt`, `03b.txt`, `04.txt`, `05.txt`, `06.txt`, `06-grep.txt`, `07.txt`, `08.txt`, `09.txt`, `10.txt`, `11.txt` and `12-date.txt`. That folder is outside the repository and is not committed.

`python3 /tmp/aiops-verify-m1-fix/fill_blocks.py fill` put each captured file into this file as one block. `python3 /tmp/aiops-verify-m1-fix/fill_blocks.py check` compared every block with its captured file afterwards. No output is retyped, and no line of a block is written by hand.

Each block starts with `$ ` and the command and ends with `[exit N]`. When the output has 60 lines or fewer, the block holds all of it, less what the next section lists. When it has more, the block holds its last 60 lines, less what the next section lists, and the text above the block says that it is the tail and of how many lines.

## What is cut from the blocks, and nothing else

The script treats the output lines of a captured file in three steps. The numbers below are those of its `table` and `detail` modes. File line numbers count line 1, the command line.

1. **An output of more than 60 lines is cut to its last 60 lines.** That makes three blocks tails:
   - `06.txt`: the last 60 of its 420 output lines, file lines 362 to 421;
   - `08.txt`: the last 60 of its 72 output lines, file lines 14 to 73;
   - `10.txt`: the last 60 of its 123 output lines, file lines 65 to 124.
2. **pip's `[notice] ` lines and blank lines are dropped.**
   - 10 `[notice] ` lines: 2 in `04.txt` (file lines 3 and 4) and 8 in `05.txt` (file lines 3, 4, 7, 8, 13, 14, 19 and 20). Each reads either `[notice] A new release of pip is available: 25.0.1 -> 26.3` or `[notice] To update, run: pip install --upgrade pip`.
   - 14 blank lines: 1 in `04.txt` (file line 2), 4 in `05.txt` (file lines 2, 6, 12 and 18), 2 in `06.txt` (file lines 381 and 396), 1 in `07.txt` (file line 5), 5 in `08.txt` (file lines 43, 48, 50, 52 and 72) and 1 in `10.txt` (file line 123).
3. **Spaces and tabs at a line's end are cut.** That touches 3 lines, all in `08.txt`: file lines 28, 41 and 46, one space each. They are pytest's lines for `test_xml_and_parquet_paths`, `test_storm_speeds_drop_inside_its_window` and `test_print_persona_mix`. In the block, each of the three is followed by lines that the test itself prints, and its `PASSED` comes after them.

In all blocks together: 10 `[notice] ` lines dropped, 14 blank lines dropped, 3 lines with a blank cut at the end.

| Captured file | Output lines | Output lines in the block | `[notice] ` lines dropped | Blank lines dropped | Line ends cut |
| --- | --- | --- | --- | --- | --- |
| `00-date.txt` | 1 | 1 | 0 | 0 | 0 |
| `00-uname.txt` | 1 | 1 | 0 | 0 | 0 |
| `01.txt` | 1 | 1 | 0 | 0 | 0 |
| `02.txt` | 0 | 0 | 0 | 0 | 0 |
| `03a.txt` | 5 | 5 | 0 | 0 | 0 |
| `03b.txt` | 0 | 0 | 0 | 0 | 0 |
| `04.txt` | 17 | 14 | 2 | 1 | 0 |
| `05.txt` | 21 | 9 | 8 | 4 | 0 |
| `06.txt` | 420 | 58 | 0 | 2 | 0 |
| `06-grep.txt` | 3 | 3 | 0 | 0 | 0 |
| `07.txt` | 5 | 4 | 0 | 1 | 0 |
| `08.txt` | 72 | 55 | 0 | 5 | 3 |
| `09.txt` | 9 | 9 | 0 | 0 | 0 |
| `10.txt` | 123 | 59 | 0 | 1 | 0 |
| `11.txt` | 0 | 0 | 0 | 0 | 0 |
| `12-date.txt` | 1 | 1 | 0 | 0 | 0 |

**Above a tail, and so in no block:**
- `06.txt`, file lines 2 to 361. Among them are 22 blank lines and two lines that end with a space (file lines 5 and 22, the two `docker run` lines that `ci-local.sh` prints). Also among them are npm's five `npm notice` lines (file lines 17 to 21) and the new suite's line, `PASS test/platform.test.ts` (file line 346), which the read after verification 6 shows.
- `08.txt`, file lines 2 to 13. One of them is blank (file line 8).
- `10.txt`, file lines 2 to 64. One of them is blank (file line 6). Docker's notice about its legacy builder is among them (file lines 3 to 5).

**Nothing else is cut.** No line is added or reordered, and no output is paraphrased. Docker's notice about its legacy builder and npm's `npm notice` lines are not pip's, and the script does not drop them. Docker's notice is in the block of verification 7 (file lines 2 to 4 of `07.txt`). npm's lines are in no block only because they are above the tail of `06.txt`.

## What `kiro-verifier` reported about its own run, in its words

The lines below are lines 26 to 37 of `kiro-verifier`'s answer as kiro-orchestrator received it (`/tmp/aiops-verify-m1-fix/verifier-report.md`), put in by the script. In them E1, E2 and E3 are the `date -u`, `uname -sr` and `date -u` lines, V1 to V11 are verifications 1 to 11, and R6 is the read after verification 6.

> I ran the 16 lines in the order given: E1, E2, V1, V2, V3a, V3b, V4, V5, V6, R6, V7, V8, V9, V10, V11, E3. Every call had `/home/ubuntu/.aiops/worktrees/m1-fix` as its working directory, and no call contained a `cd`. Each line ran alone in its own shell call, once, in its exact form.
>
> I set the time limit to 1800000 ms for V4, V5, V6, V7, V8, V9 and V10, and left the default for the others. No line was moved to the background, and no two lines ran at the same time. I ran no `git`, `aws`, `sim`, test, build or container command of my own.
>
> I read each captured file once, after its line had ended, with shell reads only:
> - `cat` for `00-date.txt`, `00-uname.txt`, `01.txt`, `02.txt`, `03a.txt`, `03b.txt`, `06-grep.txt`, `11.txt` and `12-date.txt`.
> - `tail -n 6` for `07.txt`, `08.txt`, `09.txt` and `10.txt`.
> - `grep -n ... | tail` for `04.txt`, `05.txt` and `06.txt`, to pick out the result lines and the exit line.
>
> I read `01.txt` and `02.txt` right after V2 and before V3a; both matched, so the run went on. Some reads went out together in one tool round (the four after V2, the two after R6, the two after E3), each as its own shell call. I read `11.txt` after E3 had run, not between V11 and E3.
>
> There was no refusal from the guard, the permission rules or the rate limit. There is no other departure from the sub-brief.

## Verification 1: the head commit

Expected: `5f04e120b5c7f760867571f461c0487e11393270`. The block shows that commit.

```
$ git rev-parse HEAD
5f04e120b5c7f760867571f461c0487e11393270
[exit 0]
```

## Verification 2: the working tree before the run

Expected: no output. The block shows none.

```
$ git status --short --untracked-files=all
[exit 0]
```

## Verification 3a: the files changed against `origin/main`

Expected: exactly five paths, which are M1's docs/50 and docs/60, `infra/lib/compute-stack.ts`, `infra/lib/constructs/platform.ts` and `infra/test/platform.test.ts`. The block shows those five and no other. The list was taken before this file and the batch's report were written.

```
$ git diff --name-only origin/main...HEAD
docs/50-implementations/m1-infra-baseline.md
docs/60-evidence/m1-infra-baseline.md
infra/lib/compute-stack.ts
infra/lib/constructs/platform.ts
infra/test/platform.test.ts
[exit 0]
```

## Verification 3b: white-space errors in the change

Expected: no output and exit 0. The block shows both.

```
$ git diff --check origin/main...HEAD
[exit 0]
```

## Verification 4: simkit lint and unit tests

Expected: `All checks passed!` from ruff, then a pytest result line of the form `<N> passed, 49 deselected`, with nothing failed and nothing skipped. The block shows ruff's line, and a result line with 822 passed and 49 deselected that names no failed and no skipped test. The batch changes no file under `sim/` (verification 3a).

```
$ bash sim/tools/host_checks.sh
All checks passed!
........................................................................ [  8%]
........................................................................ [ 17%]
........................................................................ [ 26%]
........................................................................ [ 35%]
........................................................................ [ 43%]
........................................................................ [ 52%]
........................................................................ [ 61%]
........................................................................ [ 70%]
........................................................................ [ 78%]
........................................................................ [ 87%]
........................................................................ [ 96%]
..............................                                           [100%]
822 passed, 49 deselected in 49.70s
[exit 0]
```

## Verification 5: Lambda and CLI tests

Expected: every suite passes. The block shows three suites, `lambdas/expand`, `lambdas/summary` and `cli`, with 30, 50 and 45 tests passed. The batch changes no file under `lambdas/` or `cli/` (verification 3a).

```
$ bash lambdas/checks.sh lambdas/expand lambdas/summary cli
== lambdas/expand
..............................                                           [100%]
30 passed in 0.18s
== lambdas/summary
..................................................                       [100%]
50 passed in 0.20s
== cli
.............................................                            [100%]
45 passed in 0.78s
[exit 0]
```

## Verification 6: CDK tests and synth

This is the step the batch changes: its tests hold the new suite. The same command ran for ticket #40 (`docs/60-evidence/m1-infra-baseline.md`, line 2703). Expected: `Test Suites: 15 passed, 15 total`, `Tests:       268 passed, 268 total` and `Successfully synthesized`. The block is the tail: the last 60 of 420 output lines. It shows the three expected lines. Its first output line is file line 362 of `06.txt`, a test of the new suite, `test/platform.test.ts`; the suite's own `PASS` line is file line 346, above the tail.

```
$ bash infra/scripts/ci-local.sh
      ✓ a first stage on linux/arm64 and a last stage on linux/amd64 is accepted with X86_64 (77 ms)
      ✓ a first stage on linux/arm64 and a last stage on linux/amd64 is refused with ARM64, naming linux/amd64 (14 ms)
      ✓ a commented-out FROM after the real one is ignored: accepted with X86_64 (79 ms)
      ✓ a commented-out FROM after the real one is ignored: refused with ARM64, naming linux/amd64 (14 ms)
    the platform is compared as written, by its first two parts
      ✓ linux/arm64/v8 with ARM64 is accepted (76 ms)
      ✓ linux/arm64/v8 with X86_64 is refused, naming linux/arm64/v8 in full (13 ms)
      ✓ linux/arm/v7 is refused with X86_64 (14 ms)
      ✓ linux/arm/v7 is refused with ARM64 (16 ms)
    continued lines
      ✓ a continued RUN whose next line starts with "from" is not a FROM: accepted with X86_64 (75 ms)
      ✓ a continued RUN whose next line starts with "from" is not a FROM: refused with ARM64, naming linux/amd64 (14 ms)
      ✓ a platform on the continuation line of a FROM is read: refused with X86_64 (14 ms)
      ✓ a platform on the continuation line of a FROM is read: accepted with ARM64 (78 ms)
      ✓ a blank after the backslash, then a comment line and an empty line, do not end the FROM: refused with X86_64 (14 ms)
    CRLF line endings
      ✓ a pinned FROM is refused with X86_64, and the named platform holds no carriage return (13 ms)
      ✓ a pinned FROM is accepted with ARM64 (75 ms)
      ✓ a platform on the continuation line of a FROM is still read: refused with X86_64 (16 ms)
PASS test/app.test.ts
  the dev app
    ✓ every stack synthesizes without the bootstrap context: network, data, compute, capacity, cost (R9.2) (197 ms)
    ✓ with -c bootstrap=true the bootstrap stack is added, and only then (R6.5, R9.2) (1 ms)
    ✓ every stack passes every guardrail (R9.1) (3 ms)
    ✓ no stack needs a context lookup (R1.5)
    ✓ every stack uses the project qualifier sumosim (OQ-2)
    ✓ every stack is in the stage Region except the cost stack, which is in budget.region; none in us-east-1 (R1.6, OQ-10) (1 ms)
    ✓ every taggable resource carries project, stage and owner, raw CfnResources included (R2.2) (1 ms)
    ✓ every stack name, and every physical name M1 sets, starts with the sumo-sim prefix (R2.1) (1 ms)
    ✓ the prefix allowance accepts exactly the Step Functions log group path, and nothing else new (OQ-21, P8)
    ✓ the Glue tables are the five Parquet result tables plus runs, inside the sumo_sim database
    ✓ no account id, ARN or Region literal in lib/ or bin/ (R1.3) (3 ms)
    ✓ bin/sumo-sim.ts synthesizes the dev app as cdk synth runs it, and a bad stage fails with the file named (R1.4) (1909 ms)
Test Suites: 15 passed, 15 total
Tests:       268 passed, 268 total
Snapshots:   0 total
Time:        4.243 s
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

The read below is not a verification. It ran right after verification 6, on that verification's captured file, because the tail does not show the new suite's own line. `grep -n` puts the file's line number before each line it prints: the suite's `PASS` line is file line 346, and the two totals are file lines 397 and 398.

```
$ grep -n -e "test/platform.test.ts" -e "Test Suites:" -e "Tests:" /tmp/aiops-verify-m1-fix/verifier/06.txt
346:PASS test/platform.test.ts
397:Test Suites: 15 passed, 15 total
398:Tests:       268 passed, 268 total
[exit 0]
```

## Verification 7: the simulation image builds

Expected: exit 0 and one image id. The block shows Docker's notice about its legacy builder, then one image id, and exit 0.

```
$ docker build -q -t simkit:dev sim
DEPRECATED: The legacy builder is deprecated and will be removed in a future release.
            Install the buildx component to build images with BuildKit:
            https://docs.docker.com/go/buildx/
sha256:5acf6b9e69b075ff4196b1d93a43aac5193203426e4cacc73101e32f0edc3ec8
[exit 0]
```

## Verification 8: golden tests in the image

Expected: a result line of the form `49 passed, <N> deselected`, where N is the number verification 4 passed. The block is the tail: the last 60 of 72 output lines. Its result line has 49 passed and 822 deselected, and 822 is the number verification 4 passed.

```
$ docker run --rm --network none simkit:dev pytest -m golden -v
tests/golden/net_build/test_net_build.py::test_the_site_resolves_to_a_kerb_lane_sequence PASSED [ 12%]
tests/golden/net_build/test_net_build.py::test_a_second_build_is_byte_identical PASSED [ 14%]
tests/golden/net_build/test_net_build.py::test_an_existing_version_is_refused PASSED [ 16%]
tests/golden/net_build/test_net_build.py::test_each_broken_fixture_fails_exactly_its_check[island-islands] PASSED [ 18%]
tests/golden/net_build/test_net_build.py::test_each_broken_fixture_fails_exactly_its_check[dead_end-dead_ends] PASSED [ 20%]
tests/golden/net_build/test_net_build.py::test_each_broken_fixture_fails_exactly_its_check[no_connection-connections] PASSED [ 22%]
tests/golden/net_build/test_net_build.py::test_each_broken_fixture_fails_exactly_its_check[stuck-test_run] PASSED [ 24%]
tests/golden/net_build/test_net_build.py::test_a_wrong_extract_hash_stops_the_build PASSED [ 26%]
tests/golden/net_build/test_net_build.py::test_a_region_file_without_a_pin_stops_the_build PASSED [ 28%]
tests/golden/net_build/test_net_build.py::test_several_matching_relations_stop_the_lookup_and_list_them PASSED [ 30%]
tests/golden/net_build/test_net_build.py::test_an_unknown_district_stops_the_lookup PASSED [ 32%]
tests/golden/net_build/test_net_build.py::test_a_review_pack_is_produced PASSED [ 34%]
tests/golden/test_golden.py::test_same_seed_twice_is_identical PASSED    [ 36%]
tests/golden/test_golden.py::test_different_seed_changes_tripinfo PASSED [ 38%]
tests/golden/test_golden.py::test_xml_and_parquet_paths
[golden 3] XML vs Parquet: 4 differing values [('edgedata', 'distance', 2436.09, 2436.08), ('gate_queue', 'max_jam_length_in_meters', 49.5, 49.51), ('gate_queue', 'jam_length_in_meters_sum', 9563.45, 9563.46), ('gate_queue', 'max_jam_length_in_meters', 50.8, 50.81)]
PASSED           [ 40%]
tests/golden/test_golden.py::test_probe_kpis PASSED                      [ 42%]
tests/golden/test_golden.py::test_overload_is_invalid_but_completes PASSED [ 44%]
tests/golden/test_golden.py::test_meso_runs_and_is_deterministic PASSED  [ 46%]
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
===================== 49 passed, 822 deselected in 53.48s ======================
[exit 0]
```

## Verification 9: golden bundle check

Expected: exit 0. The block shows exit 0, and a line of matching file hashes for `net` and for each of `w1`, `w1-overload`, `w2-dry` and `w2-storm`.

```
$ docker run --rm --network none -v "$PWD/sim/tests:/s:ro" -v "$PWD/sim/tools:/t:ro" simkit:dev python /t/check_bundles.py /s/golden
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

## Verification 10: M4's local end-to-end check

Expected: the last line is `ALL PASS`. The block is the tail: the last 60 of 123 output lines. Its last output line is `ALL PASS`.

```
$ bash sim/tools/check_golden_m4.sh
PASS  golden-m4-twin e80119dedb04: no conflicts table with SSM off
PASS  golden-m4-redrive 81446bd6b0cd tripinfo: record rows 113 = Parquet 113
PASS  golden-m4-redrive 81446bd6b0cd edgedata: record rows 36 = Parquet 36
PASS  golden-m4-redrive 81446bd6b0cd gate_queue: record rows 3 = Parquet 3
PASS  golden-m4-redrive 81446bd6b0cd stats: record rows 1 = Parquet 1
PASS  golden-m4-redrive 81446bd6b0cd: no conflicts table with SSM off
PASS  golden-m4-redrive e76b07157b00 tripinfo: record rows 113 = Parquet 113
PASS  golden-m4-redrive e76b07157b00 edgedata: record rows 36 = Parquet 36
PASS  golden-m4-redrive e76b07157b00 gate_queue: record rows 3 = Parquet 3
PASS  golden-m4-redrive e76b07157b00 stats: record rows 1 = Parquet 1
PASS  golden-m4-redrive e76b07157b00: no conflicts table with SSM off
PASS  golden-m4-redrive f9d12e5d7c37 tripinfo: record rows 113 = Parquet 113
PASS  golden-m4-redrive f9d12e5d7c37 edgedata: record rows 36 = Parquet 36
PASS  golden-m4-redrive f9d12e5d7c37 gate_queue: record rows 3 = Parquet 3
PASS  golden-m4-redrive f9d12e5d7c37 stats: record rows 1 = Parquet 1
PASS  golden-m4-redrive f9d12e5d7c37: no conflicts table with SSM off
PASS  golden-m4-overload 54291de66ff5 tripinfo: record rows 128 = Parquet 128
PASS  golden-m4-overload 54291de66ff5 edgedata: record rows 36 = Parquet 36
PASS  golden-m4-overload 54291de66ff5 gate_queue: record rows 3 = Parquet 3
PASS  golden-m4-overload 54291de66ff5 stats: record rows 1 = Parquet 1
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

## Verification 11: the working tree after the run

Expected: no output. The block shows none.

```
$ git status --short --untracked-files=all
[exit 0]
```
