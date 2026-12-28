# AIOps batch m5b-fix: completion report (stage 50)

Batch `aiops/m5b-fix` holds one fix ticket of M5b (personas and deliveries), #38. The ticket's own report and evidence are in M5b's two files. This report points to them and records the verification of the ticket's commit, which was the batch's head when the checks ran; the output of each command, in full or as its last 40 lines and with the cuts that file lists, is in `docs/60-evidence/aiops-m5b-fix.md`.

## The batch

- **Branch and verified commit:** `aiops/m5b-fix`. The checks ran on `02fbfc1af52da1fc1c554b0635e95b037e5524ef` (verification 1), which was the branch's head then. This report and the evidence file are not in that commit: they are committed after it.
- **The commit that was verified:** `02fbfc1`, `fix(m5b): test the summary with delivery KPI values (#38)`, the batch's only commit when the checks ran. Against `origin/main` it changes three files (verification 3a): `docs/50-implementations/m5b-personas-deliveries.md`, `docs/60-evidence/m5b-personas-deliveries.md` and `lambdas/summary/tests/test_kpi.py`. The branch's name, the commit's subject and the count of commits are from `git rev-parse --abbrev-ref HEAD` and `git log origin/main..HEAD`, read when this report was written; no block of the evidence shows them.
- **The ticket:** #38, `fix(m5b): test the summary with real delivery KPI values`.
- **What the ticket added** (M5b's report, lines 190 and 192): cases in `lambdas/summary/tests/test_kpi.py` that test the summary with delivery KPI values, and no change under `lambdas/summary/sumo_summary/`; verification 3a lists no path under that folder.
- **Where the detail is.** This report repeats none of it.
  - `docs/50-implementations/m5b-personas-deliveries.md`: the section "Ticket #38: the summary tested with real delivery KPI values (28 Dec 2026)", from line 190 to the file's end.
  - `docs/60-evidence/m5b-personas-deliveries.md`: the sections "Ticket #38 (28 Dec 2026): the summary tested with real delivery KPI values", from line 1951, and "Ticket #38, after the loop's review (28 Dec 2026)", from line 4147.

## Verification

kiro-verifier ran the 14 commands below, in this order, on commit `02fbfc1af52da1fc1c554b0635e95b037e5524ef`, between `Mon Dec 28 18:31:48 UTC 2026` and `Mon Dec 28 18:37:47 UTC 2026` (`date -u` before the first command and after the last). Every command exited 0.

| N | Command | Exit | Result line |
| --- | --- | --- | --- |
| 1 | `git rev-parse HEAD` | 0 | `02fbfc1af52da1fc1c554b0635e95b037e5524ef` |
| 2 | `git status --short --untracked-files=all` | 0 | no output |
| 3a | `git diff --name-only origin/main...HEAD` | 0 | `docs/50-implementations/m5b-personas-deliveries.md`, `docs/60-evidence/m5b-personas-deliveries.md`, `lambdas/summary/tests/test_kpi.py` |
| 3b | `git diff --check origin/main...HEAD` | 0 | no output |
| 4 | `bash sim/tools/host_checks.sh` | 0 | `All checks passed!`, then `844 passed, 49 deselected in 51.28s` |
| 5 | `bash lambdas/checks.sh lambdas/summary` | 0 | `60 passed in 0.19s` |
| 6 | `bash lambdas/checks.sh lambdas/expand lambdas/summary cli` | 0 | `30 passed in 0.18s` under `== lambdas/expand`, `60 passed in 0.19s` under `== lambdas/summary`, `45 passed in 0.79s` under `== cli` |
| 7 | `bash infra/scripts/ci-local.sh` | 0 | `Test Suites: 15 passed, 15 total`, `Tests:       268 passed, 268 total`, `Successfully synthesized to /w/infra/cdk.out` |
| 8 | `docker build -q -t simkit:dev sim` | 0 | `sha256:f3ed1b85e9ab26f7e974311e084755553d238606d284f4a5e8ea8833738f6b56` |
| 9 | `docker run --memory 8g --rm --network none simkit:dev pytest -m golden -v` | 0 | `49 passed, 844 deselected in 56.38s` |
| 10 | `docker run --memory 8g --rm --network none -v "$PWD/sim/tests:/s:ro" -v "$PWD/sim/tools:/t:ro" simkit:dev python /t/check_bundles.py /s/golden` | 0 | `net: 2 file hashes match`, `w1: 1 file hashes match`, `w1-overload: 1 file hashes match`, `w2-dry: 1 file hashes match`, `w2-storm: 1 file hashes match` |
| 11 | `bash sim/tools/check_golden_m4.sh` | 0 | `ALL PASS` |
| 12 | `docker image inspect simkit:dev --format '{{.Id}}'` | 0 | `sha256:f3ed1b85e9ab26f7e974311e084755553d238606d284f4a5e8ea8833738f6b56`, the image id of verification 8 |
| 13 | `git status --short --untracked-files=all` | 0 | no output |

## Not in this batch

- #86, `fix(m5b): cannot-tell-apart must list a pair whose gap equals the wider spread, whatever the size of the values`: open, not started.
- #87, `fix(m5b): five delivery KPI behaviours of the summary that no test pins, and one test row that does not agree with its record`: open, not started.
- #85, `decision(m4): what the summary says when a delivery statistic rests on fewer lorries or runs, when a condition has no value, and on a tie`: waits for Ahmad's answer.

## SUMO options, decisions, proposals

- **SUMO options added, removed or changed:** none.
- **Decisions taken in this batch:** none.
- **Proposed spec or rule changes:** none beyond those that M5b's report already lists under "Proposed spec or rule changes" (`docs/50-implementations/m5b-personas-deliveries.md`, from line 179). They are not repeated here.
