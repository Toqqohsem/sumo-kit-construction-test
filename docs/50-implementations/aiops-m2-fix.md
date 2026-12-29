# AIOps batch m2-fix: completion report (stage 50)

Batch `aiops/m2-fix` holds one fix ticket of M2 (simulation container), #39. The ticket's own report and evidence are in M2's two files; this report points to them and records the checks that ran on the ticket's commit. The output of each command is in `docs/60-evidence/aiops-m2-fix.md`, in full or as its last 40 lines, with the cuts that file lists.

## The batch

- **Branch and commit.** The branch is `aiops/m2-fix` (verification 3d). The checks ran on `11e9ec5935e207b08fab24342e62968328b5dcff` (verification 1), which was the branch's head when they ran. This report and the evidence file are not in that commit: they are committed after it.
- **What the commit holds.** Its subject is `fix(m2): measure how SUMO expands flows against bundles.flow_times (#39)`, and it was the batch's only commit when the checks ran (verification 3c). Against `origin/main` as it stood then, it changes five files (verification 3a): `docs/50-implementations/m2-sim-container.md`, `docs/60-evidence/m2-sim-container.md`, `sim/simkit/bundles.py`, `sim/tests/golden/test_m2_flows.py` and `sim/tests/unit/test_bundles.py`.
- **The ticket.** #39, `fix(m2): measure how SUMO expands flows against bundles.flow_times`.
- **Where the detail is.** `docs/50-implementations/m2-sim-container.md`, the section "Ticket #39: how SUMO 1.28.0 expands flows (12 Dec 2026)", from line 274 to the file's end; `docs/60-evidence/m2-sim-container.md`, the section with the same heading, from line 1446 to the file's end.
- **What the ticket changed** (M2's report: the first paragraph of that section, line 276, and its sub-section "Files changed", heading at line 555): it added a golden module, `sim/tests/golden/test_m2_flows.py`, with 76 golden tests on how SUMO expands a `<flow>` (line 557), and appended 189 cases to `sim/tests/unit/test_bundles.py` (line 568). In `sim/simkit/bundles.py`, `flow_times` now refuses a flow without `begin` and computes the `period`, `vehsPerHour` and `number` forms in whole milliseconds (lines 276, 563 and 564).
- **Two sets of runs.** Those of M2's evidence section were made on `a0b265b` on 12 Dec 2026, with the ticket's changes uncommitted (line 1448 of `docs/60-evidence/m2-sim-container.md` says so), and those of this batch's evidence file on the verified commit.

## Verification

kiro-verifier ran the 17 commands of the table on `11e9ec5935e207b08fab24342e62968328b5dcff`, between `Tue Dec 29 03:16:15 UTC 2026` and `Tue Dec 29 03:22:28 UTC 2026` (the outputs of `date -u` before the first command and after the last, shown in the evidence file under "When and where"), and every command exited 0; what the order of the run rests on is in the evidence file under "How the output was taken, and what is cut".

| N | Command | Exit | Result line |
| --- | --- | --- | --- |
| 1 | `git rev-parse HEAD` | 0 | `11e9ec5935e207b08fab24342e62968328b5dcff` |
| 2 | `git status --short --untracked-files=all` | 0 | no output |
| 3a | `git diff --name-only origin/main...HEAD` | 0 | `docs/50-implementations/m2-sim-container.md`, `docs/60-evidence/m2-sim-container.md`, `sim/simkit/bundles.py`, `sim/tests/golden/test_m2_flows.py`, `sim/tests/unit/test_bundles.py` |
| 3b | `git diff --check origin/main...HEAD` | 0 | no output |
| 3c | `git log --format='%H %s' origin/main..HEAD` | 0 | `11e9ec5935e207b08fab24342e62968328b5dcff fix(m2): measure how SUMO expands flows against bundles.flow_times (#39)` |
| 3d | `git rev-parse --abbrev-ref HEAD` | 0 | `aiops/m2-fix` |
| 4 | `bash sim/tools/host_checks.sh` | 0 | `All checks passed!`, `1033 passed, 125 deselected in 51.26s` |
| 5 | `bash sim/tools/host_checks.sh sim/tests/unit/test_bundles.py -v` | 0 | `All checks passed!`, `213 passed in 0.29s` |
| 6 | `bash lambdas/checks.sh lambdas/expand lambdas/summary cli` | 0 | `== lambdas/expand`, `30 passed in 0.19s`, `== lambdas/summary`, `50 passed in 0.21s`, `== cli`, `45 passed in 0.83s` |
| 7 | `bash infra/scripts/ci-local.sh` | 0 | `Test Suites: 15 passed, 15 total`, `Tests:       268 passed, 268 total`, `Successfully synthesized to /w/infra/cdk.out` |
| 8 | `docker build -q -t simkit:dev sim` | 0 | `sha256:29261240e8f8cc9b7ed2b645909d95130f487b0512870a01f2aec3234a4603c2` |
| 9 | `docker run --memory 8g --rm --network none simkit:dev pytest -m golden -v` | 0 | `125 passed, 1033 deselected in 143.89s (0:02:23)` |
| 10 | `docker run --memory 8g --rm --network none -v "$PWD/sim/tests:/s:ro" -v "$PWD/sim/tools:/t:ro" simkit:dev python /t/check_bundles.py /s/golden` | 0 | `net: 2 file hashes match`, `w1: 1 file hashes match`, `w1-overload: 1 file hashes match`, `w2-dry: 1 file hashes match`, `w2-storm: 1 file hashes match` |
| 11 | `bash sim/tools/check_golden_m4.sh` | 0 | `ALL PASS` |
| 12 | `docker image inspect simkit:dev --format '{{.Id}}'` | 0 | `sha256:29261240e8f8cc9b7ed2b645909d95130f487b0512870a01f2aec3234a4603c2` |
| 13 | `grep -c -e "test_m2_flows.py::.* PASSED" /tmp/aiops-verify-m2-fix/verifier/09.txt` | 0 | `76` |
| 14 | `git status --short --untracked-files=all` | 0 | no output |

## Not in this batch

- #89, `fix(m2): pin the float quotient of an hourly period (vehsPerHour 51.2), and close what the reviews of #39 carried`: open, not started. M2's report says what it carries, in its sub-section "After the loop's review of round 3 (round 4, 29 Dec 2026: text only)" (heading at line 745), at line 757 and the four lines after it.

## SUMO options, decisions, proposals

- **SUMO options added, removed or changed for runs:** none (M2's report, line 702). Its sub-section "SUMO options" (heading at line 700) lists what the new test passes in its own probes.
- **Decisions taken by this job:** none.
- **Proposed spec or rule changes:** none added here. Those of the ticket are in M2's sub-section "Proposed spec or rule changes (not made)" (heading at line 738) and are not repeated.
