# AIOps batch m1-fix-2: completion report (stage 50)

Batch `aiops/m1-fix-2` holds one fix ticket of M1 (infra baseline), #73. The ticket's own report and evidence are in M1's two files; this report points to them and records the checks that ran on the ticket's commit. The output of each command is in `docs/60-evidence/aiops-m1-fix-2.md`, in full or as its last 40 lines, with the cuts that file lists.

## The batch

- **Branch and commit.** The branch is `aiops/m1-fix-2` (verification 3d). The checks ran on `ed6d419cc02b92fc9ce87a3e7dfc81a13ce1e81b` (verification 1), which was the branch's head when they ran. This report and the evidence file are not in that commit: they are committed after it.
- **What the commit holds.** Its subject is `fix(m1): the platform guard's tests pin its stated rules, and three statements are true (#73)`, and it was the batch's only commit when the checks ran (verification 3c). `git diff --name-only origin/main...HEAD` printed four paths (verification 3a): `docs/50-implementations/m1-infra-baseline.md`, `docs/60-evidence/m1-infra-baseline.md`, `infra/lib/constructs/platform.ts` and `infra/test/platform.test.ts`.
- **The ticket.** #73, `fix(m1): the platform guard's tests must pin its stated rules, and three statements must be true`.
- **Where the detail is.** `docs/50-implementations/m1-infra-baseline.md`, the part "Ticket #73 (29 Dec 2026)", from line 404 to the file's end; `docs/60-evidence/m1-infra-baseline.md`, the section "Ticket #73: the platform guard's tests pin its stated rules (29 Dec 2026)", from line 3465 to the file's end.
- **What the ticket changed** (M1's report: the part's first paragraph, line 406, and its paragraph "Files changed", line 415): it adds thirteen tests, rewords the refusal's reason, gives a `Dockerfile` that is a folder an error that names its path, removes one dead branch and corrects the two code comments (line 406). The code is in `infra/lib/constructs/platform.ts` (line 416) and `infra/test/platform.test.ts` (line 417); the ticket also changes M1's report and M1's evidence (line 418).
- **Two sets of runs.** Those of M1's evidence section for the ticket were made on `e2571d8` with the ticket's change uncommitted (M1's report, line 408, says so), and those of this batch's evidence file on the verified commit.

## Verification

kiro-verifier ran the 17 commands of the table on `ed6d419cc02b92fc9ce87a3e7dfc81a13ce1e81b`, between `Tue Dec 29 17:02:20 UTC 2026` and `Tue Dec 29 17:09:05 UTC 2026` (the outputs of `date -u` before the first command and after the last, shown in the evidence file under "When and where"), and every command exited 0.

| N | Command | Exit | Result line |
| --- | --- | --- | --- |
| 1 | `git rev-parse HEAD` | 0 | `ed6d419cc02b92fc9ce87a3e7dfc81a13ce1e81b` |
| 2 | `git status --short --untracked-files=all` | 0 | no output |
| 3a | `git diff --name-only origin/main...HEAD` | 0 | `docs/50-implementations/m1-infra-baseline.md`, `docs/60-evidence/m1-infra-baseline.md`, `infra/lib/constructs/platform.ts`, `infra/test/platform.test.ts` |
| 3b | `git diff --check origin/main...HEAD` | 0 | no output |
| 3c | `git log --format='%H %P %s' origin/main..HEAD` | 0 | `ed6d419cc02b92fc9ce87a3e7dfc81a13ce1e81b 77dffded5f682c60cf4453e20f64bd92be7acada fix(m1): the platform guard's tests pin its stated rules, and three statements are true (#73)` |
| 3d | `git rev-parse --abbrev-ref HEAD` | 0 | `aiops/m1-fix-2` |
| 3e | `sha256sum infra/lib/constructs/platform.ts infra/test/platform.test.ts docs/50-implementations/m1-infra-baseline.md docs/60-evidence/m1-infra-baseline.md` | 0 | `691ae39ae1d6c1ace52dcd0d536f35da8c8e3f02161b90ff56c46b3333c24f66  infra/lib/constructs/platform.ts`, `4dcf0f452a0dd3f78b58818aa7f77691f0aaf64e7cfaf99713c1251bde5af412  infra/test/platform.test.ts`, `0483fb4ed78533632d58155accd13dc044688c2b2e83e926e15b5a28c310cce7  docs/50-implementations/m1-infra-baseline.md`, `2dae45e56e9db2d7be16772e5bb33e2b03b0762f4c93f201577261ef44ef4a4b  docs/60-evidence/m1-infra-baseline.md` |
| 4 | `bash sim/tools/host_checks.sh` | 0 | `All checks passed!`, `1040 passed, 125 deselected in 52.01s` |
| 5 | `bash lambdas/checks.sh lambdas/expand lambdas/summary cli` | 0 | `== lambdas/expand`, `30 passed in 0.19s`, `== lambdas/summary`, `60 passed in 0.27s`, `== cli`, `45 passed in 0.82s` |
| 6 | `bash infra/scripts/ci-local.sh` | 0 | `Test Suites: 15 passed, 15 total`, `Tests:       281 passed, 281 total`, `Successfully synthesized to /w/infra/cdk.out` |
| 7 | `grep -n -e "PASS test/platform.test.ts" /tmp/aiops-verify-m1-fix-2/verifier/06.txt` | 0 | `346:PASS test/platform.test.ts` |
| 8 | `docker build -q -t simkit:dev sim` | 0 | `sha256:2f172637ef400700ce3a60c9440706cd30420e789b3898c466a6a1b896472078` |
| 9 | `docker run --memory 8g --rm --network none simkit:dev pytest -m golden -v` | 0 | `=============== 125 passed, 1040 deselected in 143.62s (0:02:23) ===============` |
| 10 | `docker run --memory 8g --rm --network none -v "$PWD/sim/tests:/s:ro" -v "$PWD/sim/tools:/t:ro" simkit:dev python /t/check_bundles.py /s/golden` | 0 | `net: 2 file hashes match`, `w1: 1 file hashes match`, `w1-overload: 1 file hashes match`, `w2-dry: 1 file hashes match`, `w2-storm: 1 file hashes match` |
| 11 | `bash sim/tools/check_golden_m4.sh` | 0 | `ALL PASS` |
| 12 | `docker image inspect simkit:dev --format '{{.Id}}'` | 0 | `sha256:2f172637ef400700ce3a60c9440706cd30420e789b3898c466a6a1b896472078` |
| 13 | `git status --short --untracked-files=all` | 0 | no output |

## Not in this batch

- What the ticket reports and does not fix is in M1's report, in the paragraph of that part that starts "**Reported, not fixed.**" (line 572).
- What the ticket leaves to Ahmad is in M1's report, in the paragraph of that part that starts "**Not in this ticket (Ahmad's).**" (line 660).
- No ticket came out of the reviews of #73.

## SUMO options, decisions, proposals

- **SUMO options added, removed or changed:** none (M1's report says the same of the ticket, line 647).
- **Decisions taken by this job:** none. The choices that the ticket made and lists for Ahmad to confirm are in M1's report, in the paragraph "SUMO options, other modules, decisions" (line 646), from line 649; this report repeats none of them and adds none.
- **Proposed spec or rule changes:** none by this job.
