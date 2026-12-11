# AIOps batch m3-fix: evidence (stage 60)

Real output of the 12 verifications of job `verify-m3-fix`, which kiro-verifier ran on the head commit of batch `aiops/m3-fix` before the batch's PR opens. Verifications 3 and 11 are two commands each (3a and 3b, 11a and 11b), so 14 commands are shown, and each one exited 0. Each block starts with `$ ` and the command, and ends with the command's exit code as `[exit N]`.

**What this is.**
- Batch `aiops/m3-fix`, head commit `848a3bc8f1f6f0fe1424ce9b48d8147cd8dd5570`. It holds two fix tickets of module M3 (network build), #36 and #37. `git log --format='%h %p %s' origin/main..HEAD` lists four commits:
  - `13a2c29`, `fix(m3): upload_network.sh refuses symlinks, special files and a wrong file count (#36)`;
  - `91dbae6`, a merge of `origin/main` at `acbd8bd`;
  - `11ce13f`, `fix(m3): test the https length check of simkit net fetch (#37)`;
  - `848a3bc`, the head, a merge of `origin/main` at `7fa22b3`.
- `docs/50-implementations/aiops-m3-fix.md` is the batch's report.
- Each ticket's own evidence is in `docs/60-evidence/m3-network-build.md`, under "Ticket #36" (line 719) and "Ticket #37" (line 3054). This file does not repeat it.
- CI fails a pull request that changes code without a `docs/50-implementations/*.md` and a `docs/60-evidence/*.md` (`.github/workflows/ci.yml`, lines 22 to 32).

**Which commands.**
- Verifications 1, 2, 3a, 3b and 12 read the git state. Verification 4 checks the syntax of `sim/tools/upload_network.sh`, the script of ticket #36's commit.
- Verification 3a prints the list that CI's evidence rule reads: line 25 of `.github/workflows/ci.yml` runs `git diff --name-only "origin/${{ github.base_ref }}...HEAD"`.
- Verification 3b, `git diff --name-only 11ce13f9861c27057b7f8efcf2a5c47ac9baa2ff HEAD`, shows what the merge `848a3bc` brought: `11ce13f` is that merge's first parent. It lists seven paths. None of them is one of the five paths of 3a, so the merge changed no file of the batch. None of them is a file that the batch's report cites by line: the report names the seven only where it lists them, under "The batch".
- Verifications 5 to 11b are the commands of the table "Commands that matter" in `ops/aiops/CONTEXT.md` (lines 85 to 95), whose last row (line 95) calls them "Everything CI runs". Verification 5 is the table's first command (line 89) with the batch's two test files as its paths, and `-v`. Verifications 9 and 10 are the two commands of the table's one golden line (line 92), each with its own exit code here.
- Read from `.github/workflows/ci.yml`, not run: its test steps are "simkit lint and unit tests" (line 40), "Golden scenario inside the simulation image" (line 47), "Lambda and CLI tests" (line 53), "CDK assertion tests and synth" (line 67) and "Viewer tests and build" (line 75). Verifications 6, 9 with 10, 7 and 8 are the local forms of the first four. The fifth runs only when `viewer/package.json` exists (line 76), and `git ls-files viewer` lists no file at this commit. The bundle check (11a, line 93 of `CONTEXT.md`) and M4's check (11b, line 94) are in the table and are not steps of `ci.yml`.

**When and where.** The two `date -u` blocks give 10 Dec 2026 (UTC), 04:30:14 and 04:36:48. The run was in the worktree `/home/ubuntu/.aiops/worktrees/m3-fix` (line 5 of `08.txt` names it) at commit `848a3bc8f1f6f0fe1424ce9b48d8147cd8dd5570` (verification 1). The three blocks below are the lines kiro-verifier was given first, second and last: `date -u`, the host's `uname -sr`, and `date -u` again.

```
$ date -u
Thu Dec 10 04:30:14 UTC 2026
[exit 0]
```

```
$ uname -sr
Linux 7.0.0-1018-aws
[exit 0]
```

```
$ date -u
Thu Dec 10 04:36:48 UTC 2026
[exit 0]
```

**Who ran what.**
- kiro-verifier ran 17 command lines: `date -u`, `uname -sr`, the 14 verification commands, and `date -u` again. `/tmp/aiops-verify-m3-fix-r2/lines.tsv` holds them, one line each, in that order.
- kiro-orchestrator's report: it wrote `lines.tsv` with a script that stopped unless each of the 14 verification commands stood in the job's brief between two backticks, character for character; the two `date -u` lines and the `uname -sr` line are not among the brief's verifications. The brief is not in the repository, so this file cannot show that. What the script's `table` mode shows is narrower: it printed no `PROBLEM` line, so line 1 of each captured file holds the command that column 3 of `lines.tsv` gives for it.
- kiro-orchestrator's report: it told kiro-verifier to start every line from the worktree's root, one line per call, each once and in its exact form. That the lines ran so, and in the order given, is kiro-verifier's own report, quoted below. The captured files can show only part of it: the second `date -u` output is later than the first, verification 1 printed the batch's head commit, the relative paths of verifications 4 to 9 and 11b and the `$PWD` paths of 11a resolved (each command exited 0), and line 5 of `08.txt` names the worktree.
- kiro-orchestrator wrote the 17 lines (`lines.tsv`) and the script `fill_blocks.py` (its report).
- kiro-doc-writer wrote the text of this file. The script put the blocks in.

**How the output was taken.**
- Each of the 17 lines (column 4 of `lines.tsv`) has this form: `printf '$ %s\n' '<command>' > <file>; <command> >> <file> 2>&1; echo "[exit $?]" >> <file>`. So the line itself writes its captured file: line 1 is `$ ` and the command, then comes everything the command printed (stdout and stderr together), and the last line is `[exit N]`, N being the command's exit code.
- The captured files are in `/tmp/aiops-verify-m3-fix-r2/verifier/`: `00-date.txt`, `00-uname.txt`, `01.txt`, `02.txt`, `03a.txt`, `03b.txt`, `04.txt` to `10.txt`, `11a.txt`, `11b.txt`, `12.txt` and `13-date.txt`. That folder is outside the repository and is not committed.
- kiro-orchestrator's report: it took the `sha256sum` of the 17 files right after the run (`/tmp/aiops-verify-m3-fix-r2/verifier.sha256`, 17 lines). kiro-doc-writer ran `sha256sum -c` on that file before this file was written and again after the blocks were in. Each time it printed `OK` for all 17 files.
- `python3 /tmp/aiops-verify-m3-fix-r2/fill_blocks.py fill` put each captured file into this file as one block, and its `check` mode compared every block of this file with the captured files afterwards. No output is retyped, and no line of a block is written by hand.

**What is cut from the blocks, and nothing else.** The script treats a captured file's output lines in three steps. The numbers are those of its `table` and `detail` modes; line numbers are those of the captured file.
1. An output of more than 60 lines is cut to its last 60 lines. Three blocks are such tails: verification 8 (the last 60 of 383 lines, lines 325 to 384 of `08.txt`), verification 10 (the last 60 of 72 lines, lines 14 to 73 of `10.txt`) and verification 11b (the last 60 of 123 lines, lines 65 to 124 of `11b.txt`). Every other block is the full output. What lies above a tail is in no block: lines 2 to 324 of `08.txt`, lines 2 to 13 of `10.txt` and lines 2 to 64 of `11b.txt`.
2. pip's `[notice] ` lines and blank lines are dropped.
   - `[notice] ` lines: 2 in `05.txt` (lines 3 and 4), 2 in `06.txt` (lines 3 and 4) and 8 in `07.txt` (lines 3, 4, 7, 8, 13, 14, 19 and 20), and none in any other file, above the tails included. They are the pair `[notice] A new release of pip is available: 25.0.1 -> 26.3` and `[notice] To update, run: pip install --upgrade pip`.
   - Blank lines: 3 in `05.txt` (lines 2, 11 and 14), 1 in `06.txt` (line 2), 4 in `07.txt` (lines 2, 6, 12 and 18) and 1 in `09.txt` (line 5); and, among the 60 lines kept of a tail, 3 in `08.txt` (lines 325, 344 and 359), 5 in `10.txt` (lines 43, 48, 50, 52 and 72) and 1 in `11b.txt` (line 123). The other files have none. Above the tails are 20 more blank lines in `08.txt`, 1 in `10.txt` (line 8) and 1 in `11b.txt` (line 6).
3. Spaces and tabs at the end of a line are cut, because the brief allows no blank at a line's end in this file. That touches three lines, all in verification 10: lines 28, 41 and 46 of `10.txt` each end with one space. Each is pytest's line that names a test whose own print follows on the next line: `test_xml_and_parquet_paths`, `test_storm_speeds_drop_inside_its_window` and `test_print_persona_mix`. The space is cut. This is the only change inside a line. Lines 5 and 22 of `08.txt` also end with one space, but they are above the tail and so in no block.

No line is added or reordered. Docker's notice about its legacy builder (lines 2 to 4 of `09.txt`) is not pip's, so it stays in verification 9's block.

**What kiro-verifier reported about its own run.** This is section 2 of its answer, "How I ran them", in its words and in full (`/tmp/aiops-verify-m3-fix-r2/verifier-report.md`, lines 33 to 47). It names two departures. The captured files cannot show any of it, beyond the part listed under "Who ran what".

> I ran the 17 lines in the order given (E1, E2, V1, V2, V3a, V3b, V4, V5, V6, V7, V8, V9, V10, V11a, V11b, V12, E3). Each call had `/home/ubuntu/.aiops/worktrees/m3-fix` as its working directory, with no `cd`. Each line ran alone in its own shell call, once, in its exact form, with no timeout set and no `&`. No other tool call shared a block with a line. I ran no git command of my own before V1 and V2, or at any other point.
>
> No line was moved to the background: every call returned after its line had ended.
>
> After each line I made one shell call to read its captured file, always after that line had ended and before the next line started. No read came before its line or while a line was running. The reads were:
> - `cat` for the files of E1, E2, V1, V2, V3a, V3b, V4, V9, V12 and E3;
> - `wc -l` and `tail -n 8` for V5, V6, V7, V8, V10, V11a and V11b;
> - `grep -c` for V5, V10 and V11b;
> - `grep -n` for V5, V6, V7 and V8, to find the result lines by line number, with `head -n 40` and `tail -n 3` in the V7 read.
>
> Departures from the instructions:
> - **Reads:** I used `grep -n`, and in the V7 read `head -n 40` and `tail -n 3` in place of `tail -n 8`. These are outside the read commands the brief names. They only read captured files.
> - **Progress reports:** I made six progress-report calls, which my agent setup requires. Each was in a block with a read or on its own, never in a block with a line.
>
> There was no other departure. The guard and the permission rules refused nothing, and no request was refused for the rate limit. I ran no test, build, container, `aws` or `sim` command beyond the 17 lines, and changed or deleted no file in the worktree.

**Runs that are not shown.**
- kiro-orchestrator's reports, which this file cannot check:
  - Before kiro-verifier's run it read the worktree's state with `git rev-parse HEAD`, `git status --short --untracked-files=all`, `git branch --show-current`, `git log`, `git show --stat`, `git rev-parse origin/main` and `git ls-files viewer`, and it ran the two commands of verifications 3a and 3b once each, to see that the brief's expectations held before the run. Their output then is not shown.
  - It also ran `docker ps` and `docker image ls`, which start nothing, and read files with `cat`, `grep`, `head`, `sed -n`, `wc` and `ls`.
  - One command of its own was refused by a permission rule of its agent profile (the rule `git merge*`) and did not run: `git merge-base origin/main HEAD`. It did not replace it.
  - It tried `fill_blocks.py` on made-up captures and a made-up evidence file, in a folder of its own under `/tmp/aiops-verify-m3-fix-r2/`, and removed that folder before kiro-verifier's run. None of it was in the worktree or in `verifier/`.
  - After the run it ran `git rev-parse HEAD` and `git status --short --untracked-files=all` again (the same commit, no output), took the `sha256sum` of the 17 captured files, ran the script's `table` and `detail` modes, read the captured files with `cat`, and read the times of the comments on tickets #36, #37 and #50 with `gh issue view`.
  - It ran no test, no build, no container and no `aws` or `sim` command, up to the time it handed the captured files to kiro-doc-writer. Nothing was retried and nothing was fixed.
- That each of the 17 lines ran once is kiro-verifier's report, quoted above.
- kiro-doc-writer ran reading commands and the script, and nothing else:
  - `cat`, `sed -n`, `grep`, `wc`, `cut`, `tail`, `diff` and `sha256sum -c`, with `echo` for labels, on the given files, on files of the worktree and on the script's output, and `date -u` once at the end;
  - `git rev-parse`, `git status --short --untracked-files=all`, `git branch`, `git log` and `git ls-files viewer`;
  - the script's modes `table`, `detail`, `fill`, `check`, `start50` and `check50`.

  It ran no test, no build, no container, no `gh` command and no `aws` or `sim` command. Shell calls of its own that were refused, by the run's permission rules or by the AIOps guard, ran nothing; it made the same reads again in another form.

**No `aws` or `sim` command.** None of the 14 commands is an `aws` or a `sim` command: each starts with `git`, `bash` or `docker` (column 3 of `lines.tsv`). The four scripts they start hold no `aws` or `sim` command line either. Which containers get network access is read from the scripts and the commands, not measured:
- **Verifications 5 and 6,** `sim/tools/host_checks.sh`: one container, started at lines 13 to 14 with no `--network` option, so on Docker's default network. Line 14 runs `pip install`, then `ruff check` and `pytest`, all in that container. Its `docker run` mounts a pip cache volume and the worktree, and sets no environment variable.
- **Verification 7,** `lambdas/checks.sh`: one container, started at line 12 with no `--network` option. `pip install` is at lines 14 and 17, `pytest` at line 18, in that container.
- **Verification 8,** `infra/scripts/ci-local.sh`: line 23 pulls the image `node:24-bookworm-slim`. The first container (line 26) has no `--network` option and runs `npm ci` (line 30). The second (lines 32 to 33) has `--network none`; it mounts only the volume that the first one filled, sets `CDK_DISABLE_CLI_TELEMETRY` and `NO_COLOR` and no other variable, and runs `npm test`, `npx cdk synth` and the stack summary (lines 38 to 40). The second container's own output about `AWS_` variables and `~/.aws` is at lines 34 to 40 of `08.txt`: `grep -c ^AWS_` printed `0` (line 36), and `ls -d /root/.aws` printed `ls: cannot access '/root/.aws': No such file or directory` (line 39). Those lines are above the tail, so they are in no block. The `aws://` strings in verification 8's block are the stacks' environments as the summary of line 40 prints them, in that second container.
- **Verifications 10 and 11a:** `--network none` is in the command itself.
- **Verification 11b,** `sim/tools/check_golden_m4.sh`: its container (line 13) has `--network none` and mounts the worktree read-only.
- **The two builds,** verification 9 and line 11 of `check_golden_m4.sh` (`docker build -q -t simkit:ci`, which line 10 echoes without `-q`): neither has a `--network` option. `sim/Dockerfile` has steps that fetch (`apt-get` at lines 17 to 18, `pip install` at lines 24 and 32). With `-q` a build prints none of its steps: each of the two outputs holds only Docker's notice about its legacy builder, a blank line and the image id (lines 2 to 6 of `09.txt`, lines 3 to 7 of `11b.txt`), so they do not show whether a step ran or came from Docker's cache. Both builds printed the same id (line 6 of `09.txt`, line 7 of `11b.txt`).

Not checked: whether any container opened a connection; the host's Docker network settings; whether a container on the default network can reach the host's instance metadata; and what the tests themselves start inside the containers.

**Versions the outputs print.** Only what a captured file prints.
- `Linux 7.0.0-1018-aws`: line 2 of `00-uname.txt`, in its block.
- `Python 3.12.16, pytest-9.2.0, pluggy-1.7.0`: line 7 of `05.txt`, in verification 5's block; and line 3 of `10.txt`, above the tail.
- pip, `25.0.1 -> 26.3`: line 3 of `05.txt`, line 3 of `06.txt` and lines 3, 7, 13 and 19 of `07.txt`. These are `[notice] ` lines, so they are dropped.
- In `08.txt`, all above the tail: `docker.io/library/node:24-bookworm-slim` (line 3) with `image digest: node@sha256:115c0283a4266dd3efe6c0cd3841738842d8fd66fb8b4fd2eebbaee2ff7d27b8` (line 4); `v24.24.0` after `+ node --version` (lines 30 and 31); `11.21.3` after `+ npm --version` (lines 32 and 33); npm's notice `11.21.3 -> 12.2.3` (line 18); `glob@10.5.0` (line 10), `@parcel/watcher@2.6.0` (line 14) and `sumo-sim-infra@0.1.0` (line 43).
- The image id `sha256:d8985e8d788aee97bb4aed7a4d9dca640ca3b9edf199469e6ec1b84e133671dd`: line 6 of `09.txt`, in verification 9's block; and line 7 of `11b.txt`, above the tail.

No captured file prints a SUMO, Docker, git, bash, ruff, jest or CDK version.

## Verification 1: the head commit

`git rev-parse HEAD` exited 0. The brief expected `848a3bc8f1f6f0fe1424ce9b48d8147cd8dd5570`. The output is that one line.

```
$ git rev-parse HEAD
848a3bc8f1f6f0fe1424ce9b48d8147cd8dd5570
[exit 0]
```

## Verification 2: a clean tree before the checks

`git status --short --untracked-files=all` exited 0. The brief expected no output. `02.txt` has two lines, the command and the exit line.

```
$ git status --short --untracked-files=all
[exit 0]
```

## Verification 3a: the files the batch changes against origin/main

`git diff --name-only origin/main...HEAD` exited 0. The brief expected five paths: `docs/50-implementations/m3-network-build.md`, `docs/60-evidence/m3-network-build.md`, `sim/tests/unit/net/test_fetch.py`, `sim/tests/unit/net/test_upload_network.py` and `sim/tools/upload_network.sh`. It adds: "This is the list CI's evidence rule reads." The output is five lines, those five paths.

```
$ git diff --name-only origin/main...HEAD
docs/50-implementations/m3-network-build.md
docs/60-evidence/m3-network-build.md
sim/tests/unit/net/test_fetch.py
sim/tests/unit/net/test_upload_network.py
sim/tools/upload_network.sh
[exit 0]
```

## Verification 3b: what the merge 848a3bc brought

`git diff --name-only 11ce13f9861c27057b7f8efcf2a5c47ac9baa2ff HEAD` exited 0. The brief expected seven paths and no other: `README.md`, `docs/50-implementations/m1-infra-baseline.md`, `docs/50-implementations/m4-study-runner.md`, `docs/60-evidence/m1-infra-baseline.md`, `docs/60-evidence/m4-study-runner.md`, `infra/config/dev.json` and `infra/test/config.test.ts`. The output is seven lines, those seven paths. A `grep -Fxf` of 3a's five paths against them finds no common line.

```
$ git diff --name-only 11ce13f9861c27057b7f8efcf2a5c47ac9baa2ff HEAD
README.md
docs/50-implementations/m1-infra-baseline.md
docs/50-implementations/m4-study-runner.md
docs/60-evidence/m1-infra-baseline.md
docs/60-evidence/m4-study-runner.md
infra/config/dev.json
infra/test/config.test.ts
[exit 0]
```

## Verification 4: the upload script's syntax

`bash -n sim/tools/upload_network.sh` exited 0. The brief expected exit 0 and no output. `04.txt` has two lines, the command and the exit line.

```
$ bash -n sim/tools/upload_network.sh
[exit 0]
```

## Verification 5: lint, and the batch's two test files

`bash sim/tools/host_checks.sh sim/tests/unit/net/test_upload_network.py sim/tests/unit/net/test_fetch.py -v` exited 0. The brief expected `All checks passed!` from ruff, then `38 passed` (26 and 12), none skipped. The output has `All checks passed!` (line 5 of `05.txt`), `collected 38 items`, 26 dots for `test_upload_network.py` and 12 for `test_fetch.py`, and `38 passed in 0.99s` in its last line. No line of `05.txt` holds "skip" in any case. pytest shows dots and not test names: the script's own `pytest -q` (line 14 of `host_checks.sh`) stands before the command's `-v`.

```
$ bash sim/tools/host_checks.sh sim/tests/unit/net/test_upload_network.py sim/tests/unit/net/test_fetch.py -v
All checks passed!
============================= test session starts ==============================
platform linux -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0
rootdir: /w/sim
configfile: pyproject.toml
collected 38 items
sim/tests/unit/net/test_upload_network.py ..........................     [ 68%]
sim/tests/unit/net/test_fetch.py ............                            [100%]
============================== 38 passed in 0.99s ==============================
[exit 0]
```

## Verification 6: simkit lint and unit tests

`bash sim/tools/host_checks.sh` exited 0. The brief expected `All checks passed!`, then `844 passed, 49 deselected`. It adds: "The merge changed nothing under `sim/`, so a different count is a failure to report, not to explain." The output has `All checks passed!` (line 5 of `06.txt`), 844 dots (lines 6 to 17), and `844 passed, 49 deselected in 49.41s` as its last line. No line holds "fail", "skip" or "error" in any case. None of the seven paths of 3b is under `sim/`.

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
844 passed, 49 deselected in 49.41s
[exit 0]
```

## Verification 7: Lambda and CLI tests

`bash lambdas/checks.sh lambdas/expand lambdas/summary cli` exited 0. The brief expected that every suite passes. It adds: "The merge changed nothing under `lambdas/` or `cli/`." The output has three suites: `30 passed in 0.17s` under `== lambdas/expand`, `50 passed in 0.16s` under `== lambdas/summary` and `45 passed in 0.79s` under `== cli`. No line holds "fail", "skip" or "error" in any case. None of the seven paths of 3b is under `lambdas/` or `cli/`.

```
$ bash lambdas/checks.sh lambdas/expand lambdas/summary cli
== lambdas/expand
..............................                                           [100%]
30 passed in 0.17s
== lambdas/summary
..................................................                       [100%]
50 passed in 0.16s
== cli
.............................................                            [100%]
45 passed in 0.79s
[exit 0]
```

## Verification 8: CDK tests and synth

`bash infra/scripts/ci-local.sh` exited 0. The brief expected that every test suite passes and the synth succeeds. It names no count and asks for the counts the output prints, and it adds that this is the one step whose inputs the merge changed (`infra/config/dev.json` and `infra/test/config.test.ts`, both in 3b's list), and that it needs no credentials and makes no AWS call. The block is the tail, the last 60 of 383 lines. It has `Test Suites: 14 passed, 14 total` (line 360 of `08.txt`), `Tests:       241 passed, 241 total` (line 361), `Successfully synthesized to /w/infra/cdk.out` (line 369) and the summary's six stacks. In the whole of `08.txt`, 14 lines start with `PASS ` and none with `FAIL`, and 241 lines hold a `✓`. The tail holds 2 of those 14 suites and 28 of those 241 lines. The lines above it hold the pull of the image, `npm ci`, the second container's versions and its lines about `AWS_` variables and `~/.aws`, and the other 12 suites, among them `PASS test/config.test.ts` (line 62).

```
$ bash infra/scripts/ci-local.sh
PASS test/workflow.test.ts
  the workflow stack
    ✓ DefinitionSubstitutions supply exactly the template placeholders (4 ms)
    ✓ child timeout, Spot settings, tolerance and KpiParameterCount come from config and kpi.sql
    ✓ the values design §6 takes from config follow config, away from their defaults (230 ms)
    ✓ MaxConcurrency follows R5.2: the smaller quota while Spot is on, the on-demand quota off, ÷ task vCPU, capped (539 ms)
    ✓ names start with the project prefix (R8.6)
    ✓ log groups: the state machine at ERROR without execution data; each Lambda its own (R8.3, R8.6, OQ-21)
    ✓ the state machine role holds exactly the statements of design §8 (R8.4, P13) (2 ms)
    ✓ every state machine role statement has exactly the actions and resources of design §8 (3 ms)
    ✓ every Lambda role statement has exactly the actions and resources of design §8 (R8.5) (2 ms)
    ✓ each rule targets the alerts topic, and the topic policy names exactly those three rules
    ✓ the Lambda roles reach only the keys their Lambdas read and write (R8.5) (1 ms)
    ✓ the three rules: failed executions of this state machine, zero valid runs with none late, late runs (R9)
    ✓ the topic emails the alert address, and only the three rules may publish to it (1 ms)
    ✓ M1's guardrails pass on the workflow stack, and every resource carries the project tags (1 ms)
    ✓ each Lambda image asset stages only the paths the root .dockerignore keeps (design §5, task 11) (176 ms)
    ✓ the outputs the sim command reads
PASS test/app.test.ts
  the dev app
    ✓ every stack synthesizes without the bootstrap context: network, data, compute, capacity, cost (R9.2) (146 ms)
    ✓ with -c bootstrap=true the bootstrap stack is added, and only then (R6.5, R9.2) (1 ms)
    ✓ every stack passes every guardrail (R9.1) (3 ms)
    ✓ no stack needs a context lookup (R1.5)
    ✓ every stack uses the project qualifier sumosim (OQ-2) (1 ms)
    ✓ every stack is in the stage Region except the cost stack, which is in budget.region; none in us-east-1 (R1.6, OQ-10)
    ✓ every taggable resource carries project, stage and owner, raw CfnResources included (R2.2) (2 ms)
    ✓ every stack name, and every physical name M1 sets, starts with the sumo-sim prefix (R2.1)
    ✓ the prefix allowance accepts exactly the Step Functions log group path, and nothing else new (OQ-21, P8)
    ✓ the Glue tables are the five Parquet result tables plus runs, inside the sumo_sim database (1 ms)
    ✓ no account id, ARN or Region literal in lib/ or bin/ (R1.3) (2 ms)
    ✓ bin/sumo-sim.ts synthesizes the dev app as cdk synth runs it, and a bad stage fails with the file named (R1.4) (1918 ms)
Test Suites: 14 passed, 14 total
Tests:       241 passed, 241 total
Snapshots:   0 total
Time:        4.187 s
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

## Verification 9: the simulation image

`docker build -q -t simkit:dev sim` exited 0. The brief states no expected output. The output is Docker's notice about its legacy builder (three lines), a blank line, which is dropped, and the image id.

```
$ docker build -q -t simkit:dev sim
DEPRECATED: The legacy builder is deprecated and will be removed in a future release.
            Install the buildx component to build images with BuildKit:
            https://docs.docker.com/go/buildx/
sha256:d8985e8d788aee97bb4aed7a4d9dca640ca3b9edf199469e6ec1b84e133671dd
[exit 0]
```

## Verification 10: golden tests in the image

`docker run --rm --network none simkit:dev pytest -m golden -v` exited 0. The brief expected `49 passed, 844 deselected`. The block is the tail, the last 60 of 72 lines. Its last output line (line 73 of `10.txt`) holds `49 passed, 844 deselected in 54.16s`. In the whole of `10.txt`, 49 lines hold `PASSED` (44 in the tail, 5 above it) and none holds `FAILED`, `ERROR`, `SKIPPED` or `XFAIL`. The lines above the tail hold pytest's header, `collected 893 items / 844 deselected / 49 selected` (line 7) and the first five tests.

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
===================== 49 passed, 844 deselected in 54.16s ======================
[exit 0]
```

## Verification 11a: the golden bundle check

`docker run --rm --network none -v "$PWD/sim/tests:/s:ro" -v "$PWD/sim/tools:/t:ro" simkit:dev python /t/check_bundles.py /s/golden` exited 0. The brief states no expected output. The output is nine lines: `net: 2 file hashes match`; `1 file hashes match` for each of `w1`, `w1-overload`, `w2-dry` and `w2-storm`; and one line of counts for each of those four.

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

## Verification 11b: M4's local end-to-end check

`bash sim/tools/check_golden_m4.sh` exited 0. The brief expected that its last line is `ALL PASS`. The block is the tail, the last 60 of 123 lines, and its last output line is `ALL PASS` (line 124 of `11b.txt`). In the whole of `11b.txt`, 91 lines start with `PASS` and two spaces (50 in the tail, 41 above it), and no line holds `FAIL`. The lines above the tail hold the two commands the script echoes, Docker's notice and the image id, the 15 lines of the runs, and those first 41 `PASS` lines.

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

## Verification 12: a clean tree after the checks

`git status --short --untracked-files=all` exited 0. The brief expected no output. `12.txt` has two lines, the command and the exit line. The brief places this command after the last check and before any doc is written; that it ran in that place is kiro-verifier's report.

```
$ git status --short --untracked-files=all
[exit 0]
```
