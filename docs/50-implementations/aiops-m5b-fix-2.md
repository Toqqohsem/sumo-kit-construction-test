# AIOps batch m5b-fix-2: completion report (stage 50)

## The batch

- **Branch and commit.** The branch is `aiops/m5b-fix-2` (verification 6, entry E51; every `E<n>` here is an entry of `docs/60-evidence/aiops-m5b-fix-2.md`, "the evidence file"). The checks ran on `4661b72d40ed61e4bdb00694aa62f9b612c1a7e7` (verification 1, entry E46), which was the branch's head when they ran. This report and the entries of those checks are not in that commit: they are committed after it.
- **The four commits when the checks ran** (verification 5, entry E50, `origin/main..HEAD`), two tickets' commits and two merges of `origin/main`: `4661b72` `Merge remote-tracking branch 'origin/main' into aiops/m5b-fix-2`; `167da48` `fix(m5b): tests pin five delivery KPI behaviours of the summary, and the gap taken in decimal (#87)`; `38fc583` `Merge remote-tracking branch 'origin/main' into aiops/m5b-fix-2`; `73b5d60` `fix(m5b): "cannot tell apart" compares the gap and the wider spread as the statistics are printed (#86)`.
- **The four files** that the branch changed against `origin/main` when the checks ran (verification 3, entry E48): `docs/50-implementations/m5b-personas-deliveries.md` ("M5b's report"), `docs/60-evidence/aiops-m5b-fix-2.md`, `lambdas/summary/sumo_summary/kpi.py` and `lambdas/summary/tests/test_kpi.py`.
- **#86**, `fix(m5b): cannot-tell-apart must list a pair whose gap equals the wider spread, whatever the size of the values`. Detail: M5b's report, "## Ticket #86: "cannot tell apart" on the bound, whatever the size of the values (30 Dec 2026)", line 365. Runs: entries E1 to E21.
  - Code (lines 371 and 376): `_cannot_tell_apart` (`lambdas/summary/sumo_summary/kpi.py`) now takes the gap between the medians and the two spreads in decimal, from each statistic's `repr`, through a new helper, `_printed`. M4's rule, "not larger" (OQ-6), is unchanged.
  - Tests (line 383): sixteen test ids of one test, `test_the_gap_and_the_wider_spread_are_compared_as_the_statistics_are_printed`, in `lambdas/summary/tests/test_kpi.py`. With this ticket the summary's package went from 60 tests (E1: `60 passed`) to 76 (E18: `76 passed`). On the `kpi.py` of commit `deba315dad07`, with the tests as ticket #86 leaves them, five of the new ids fail (E3: `5 failed, 71 passed`; E2 shows the hashes).
- **#87**, `fix(m5b): five delivery KPI behaviours of the summary that no test pins, and one test row that does not agree with its record`. Detail: M5b's report, "## Ticket #87: summary behaviours that no test pinned (30 Dec 2026)", line 428. Runs: entries E22 to E45.
  - Tests only (line 430): `lambdas/summary/tests/test_kpi.py` gains eight test ids, in six test functions, after its line 813. No line that the file had is changed (E45: 206 added, 0 taken out), and nothing under `lambdas/summary/sumo_summary/` (E42: no output).
  - The behaviours, and the changed copy of `kpi.py` that fails each new id, are the rows of the table at line 436. With this ticket the summary's package went from 76 tests (E22: `76 passed`) to 84 (E43: `84 passed`) (line 446).
- **Two sets of runs.** Each ticket's own runs were made before its change was committed: E1 to E21 name commit `deba315dad07` and E22 to E45 name `38fc5834c28b`, each the parent of its ticket's commit (E50), and entries E46 to E60 ran on the verified commit.

## Verification

`kiro-verifier` ran the fifteen commands of the table on `4661b72d40ed61e4bdb00694aa62f9b612c1a7e7` (each of the entries E46 to E60 names commit `4661b72d40ed`), in the table's order, between 2026-12-30 18:13:09 UTC and 2026-12-30 18:19:12 UTC, the times that entries E46 and E60 give, and each of these fifteen entries shows exit 0.

| N | Command | Entry | Exit | Result line |
| --- | --- | --- | --- | --- |
| 1 | `git rev-parse HEAD` | E46 | 0 | `4661b72d40ed61e4bdb00694aa62f9b612c1a7e7` |
| 2 | `git status --short --untracked-files=all` | E47 | 0 | one line: ` M docs/60-evidence/aiops-m5b-fix-2.md` |
| 3 | `git diff --name-only origin/main...HEAD` | E48 | 0 | four lines: the four files named under "The batch" |
| 4 | `git diff --check origin/main...HEAD` | E49 | 0 | no output |
| 5 | `git log --format="%H %P %s" origin/main..HEAD` | E50 | 0 | four lines: the four commits named under "The batch", each with its full hash, its parent (a merge: its two parents) and its subject |
| 6 | `git rev-parse --abbrev-ref HEAD` | E51 | 0 | `aiops/m5b-fix-2` |
| 7 | `sha256sum lambdas/summary/sumo_summary/kpi.py lambdas/summary/tests/test_kpi.py docs/50-implementations/m5b-personas-deliveries.md` | E52 | 0 | three lines, one hash each: the four files named under "The batch" less `docs/60-evidence/aiops-m5b-fix-2.md` |
| 8 | `bash sim/tools/host_checks.sh` | E53 | 0 | `All checks passed!`, `1143 passed, 125 deselected in 59.78s` (the last 20 of 21 lines shown) |
| 9 | `bash lambdas/checks.sh lambdas/expand lambdas/summary cli` | E54 | 0 | `== lambdas/expand`, `30 passed in 0.17s`, `== lambdas/summary`, `84 passed in 0.24s`, `== cli`, `45 passed in 0.77s`. E54 shows the last 20 of its 22 lines, and all three result lines are among them |
| 10 | `bash infra/scripts/ci-local.sh` | E55 | 0 | `Successfully synthesized to /w/infra/cdk.out`, and the summary's six stacks with 17, 10, 6, 1, 15 and 2 resources. E55 shows the last 20 of its 437 lines, from `+ npx cdk synth --quiet -c stage=dev` on, so it does not show the result line of `npm test`, which the script starts before the synth (`infra/scripts/ci-local.sh`, lines 38 and 39) |
| 11 | `docker build -q -t simkit:dev sim && docker run --memory 8g --rm --network none simkit:dev pytest -m golden -v` | E56 | 0 | `125 passed, 1143 deselected in 139.71s (0:02:19)` (the last 20 of 153 lines shown). The entry's first line names the image `simkit:dev 20c2adcfb3cf` and says `built` |
| 12 | `docker run --memory 8g --rm --network none -v "$PWD/sim/tests:/s:ro" -v "$PWD/sim/tools:/t:ro" simkit:dev python /t/check_bundles.py /s/golden` | E57 | 0 | `net: 2 file hashes match`, `w1: 1 file hashes match`, `w1-overload: 1 file hashes match`, `w2-dry: 1 file hashes match`, `w2-storm: 1 file hashes match`. The entry's first line names the image `simkit:dev 20c2adcfb3cf`, the ID that E56 names, and does not say `built` |
| 13 | `bash sim/tools/check_golden_m4.sh` | E58 | 0 | `ALL PASS` (the last 20 of 123 lines shown) |
| 14 | `git status --short --untracked-files=all` | E59 | 0 | one line: ` M docs/60-evidence/aiops-m5b-fix-2.md` |
| 15 | `git diff --numstat` | E60 | 0 | one line: 238 added and 0 taken out in `docs/60-evidence/aiops-m5b-fix-2.md`. The 238 counts the lines added before E60 itself was written, so it is not the file's final count |

## Not in this batch

- **Ticket #86:** M5b's report, "### For Ahmad to confirm" (line 414).
- **Ticket #87:** M5b's report, "### Left out, for ticket #85" (line 451), "### The row that does not agree with its record stays as it is" (line 455) and "### For Ahmad to confirm" (line 463).
- **#104**, `fix(m4): cannot_tell_apart grows with the square of the number of plans and nothing caps it: measure where the summary stops fitting`: open, and not in this batch.
- **#85**, `decision(m4): what the summary says when a delivery statistic rests on fewer lorries or runs, when a condition has no value, and on a tie`: open, and not in this batch.

## SUMO options, decisions, proposals

- **SUMO options added, removed or changed:** none. Each ticket's section of M5b's report says so of its own change (lines 424 and 475).
- **Decisions taken by this job:** none. The choices the tickets made and list for Ahmad to confirm are in M5b's report, in the paragraphs at lines 414 and 463, and are not repeated here.
- **Proposed spec or rule changes by this job:** none.
