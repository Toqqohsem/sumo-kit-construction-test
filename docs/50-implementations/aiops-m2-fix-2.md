# AIOps batch m2-fix-2: completion report (stage 50)

## The batch

- **Branch and commit.** The branch is `aiops/m2-fix-2` (verification 6, entry E37; every `E<n>` of this report is an entry of `docs/60-evidence/aiops-m2-fix-2.md`). The checks ran on `56f846138329b6fe9d9eac5cb7309371b5ef1ba5` (verification 1, entry E32), which was the branch's head when they ran. This report and the entries of those checks are not in that commit: they are committed after it.
- **The one commit when the checks ran** (verification 5, entry E36): `56f8461`, parent `b810970834fad2a3d0a249c139f1d0b5e13e0fa5`, subject `fix(m2): pin the float quotient of an hourly period (vehsPerHour 51.2) in a golden case and a unit case (#89)`.
- **The six files** that the branch changed against `origin/main` when the checks ran (verification 3, entry E34): `docs/50-implementations/m2-sim-container.md` ("M2's report"), `docs/60-evidence/aiops-m2-fix-2.md`, `docs/60-evidence/m2-sim-container.md`, `sim/simkit/bundles.py`, `sim/tests/golden/test_m2_flows.py` and `sim/tests/unit/test_bundles.py`.
- **#89**, `fix(m2): pin the float quotient of an hourly period (vehsPerHour 51.2), and close what the reviews of #39 carried`. Detail: M2's report, the section whose first line is "## Ticket #89: the float quotient of an hourly period, pinned (30 Dec 2026)", lines 763 to 843. Runs: entries E1 to E31.
  - No behaviour of `simkit` changed: in `sim/simkit/bundles.py` only the docstring of `flow_times` did (line 765).
  - The flow `begin="0" end="300" vehsPerHour="51.2"` became a case of the golden module and a unit pin, and a changed copy of `bundles.py` shows that both fail under another reading of the hourly period (line 765; the runs on that copy are entries E14 and E15).
  - The docstring of `flow_times` and one comment of `test_bundles.py` were corrected, seven unit cases were added for refusals, and twelve sentences of M2's report and of `docs/60-evidence/m2-sim-container.md` were corrected in place; that evidence file got six of the twelve corrections and no new output (line 765).
  - Every value in the new tests is an invented test value; none is a real road or a real traffic figure (line 765).
- **Two sets of runs:** the ticket's own runs, entries E1 to E31, were made before its change was committed, each on the commit it names, `b810970834fa`, which E36 gives as the parent of the verified commit, and entries E32 to E46 ran on the verified commit, which each of them names as `56f846138329`.

## Verification

`kiro-verifier` ran the fifteen commands of the table on `56f846138329b6fe9d9eac5cb7309371b5ef1ba5` (each of the entries E32 to E46 names commit `56f846138329`) between 2026-12-30 22:06:21 UTC and 2026-12-30 22:12:19 UTC, the times that the first lines of entries E32 and E46 give.

| N | Command | Entry | Exit | Result line |
| --- | --- | --- | --- | --- |
| 1 | `git rev-parse HEAD` | E32 | 0 | `56f846138329b6fe9d9eac5cb7309371b5ef1ba5` |
| 2 | `git status --short --untracked-files=all` | E33 | 0 | ` M docs/60-evidence/aiops-m2-fix-2.md` |
| 3 | `git diff --name-only origin/main...HEAD` | E34 | 0 | six lines: the six files named under "The batch" |
| 4 | `git diff --check origin/main...HEAD` | E35 | 0 | no output |
| 5 | `git log --format="%H %P %s" origin/main..HEAD` | E36 | 0 | one line: the commit named under "The batch", with its full hash, its parent and its subject |
| 6 | `git rev-parse --abbrev-ref HEAD` | E37 | 0 | `aiops/m2-fix-2` |
| 7 | `sha256sum sim/simkit/bundles.py ... docs/60-evidence/m2-sim-container.md` (shortened; five paths) | E38 | 0 | five lines, one hash each: the six files named under "The batch" less `docs/60-evidence/aiops-m2-fix-2.md` |
| 8 | `bash sim/tools/host_checks.sh` | E39 | 0 | `All checks passed!`, `1152 passed, 126 deselected in 59.09s` |
| 9 | `bash lambdas/checks.sh lambdas/expand lambdas/summary cli` | E40 | 0 | `== lambdas/expand`, `30 passed in 0.19s`, `== lambdas/summary`, `60 passed in 0.26s`, `== cli`, `45 passed in 0.79s` |
| 10 | `bash infra/scripts/ci-local.sh` | E41 | 0 | `Successfully synthesized to /w/infra/cdk.out`, and six stacks with their resource counts: `sumo-sim-dev-network` 17, `sumo-sim-dev-data` 10, `sumo-sim-dev-compute` 6, `sumo-sim-dev-capacity` 1, `sumo-sim-dev-workflow` 15 and `sumo-sim-dev-cost` 2; E41 shows the last 20 of its 437 lines, and the result line of `npm test` is not among the lines shown |
| 11 | `docker build -q -t simkit:dev sim && docker run --memory 8g --rm --network none simkit:dev pytest -m golden -v` | E42 | 0 | `126 passed, 1152 deselected in 139.48s (0:02:19)` |
| 12 | `docker run --memory 8g --rm --network none -v "$PWD/sim/tests:/s:ro" -v "$PWD/sim/tools:/t:ro" simkit:dev python /t/check_bundles.py /s/golden` | E43 | 0 | `net: 2 file hashes match`, `w1: 1 file hashes match`, `w1-overload: 1 file hashes match`, `w2-dry: 1 file hashes match`, `w2-storm: 1 file hashes match` |
| 13 | `bash sim/tools/check_golden_m4.sh` | E44 | 0 | `ALL PASS` |
| 14 | `git status --short --untracked-files=all` | E45 | 0 | ` M docs/60-evidence/aiops-m2-fix-2.md` |
| 15 | `git diff --numstat` | E46 | 0 | one line: 239 added and 0 taken out in `docs/60-evidence/aiops-m2-fix-2.md`; the 239 was counted before E46 itself was written |

## Not in this batch

- **Ticket #89:** M2's report, the paragraphs that start "Sentences of the sections for" (line 812), "**For Ahmad to confirm.**" (line 835), "**SUMO options:**" (line 841) and "**Not in this ticket:**" (line 843).
- No ticket came out of the reviews of #89.

## SUMO options, decisions, proposals

- **SUMO options added, removed or changed:** none.
- **Decisions taken by this job:** none. The choices the ticket made and lists for Ahmad to confirm are in M2's report, in the paragraph at line 835, and are not repeated here.
- **Proposed spec or rule changes by this job:** none.
