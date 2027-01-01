# AIOps batch fixes-20261231: completion report (stage 50)

## The batch

- **Branch and commit.** The branch is `aiops/fixes-20261231` (verification 6, entry E6, shows its commits; an `E<n>` without a file is an entry of `docs/60-evidence/aiops-fixes-20261231.md`). The checks ran on `0ebc045fd7a928d547a96c9f90d7bfc469b84a2b` (verification 1, entry E1), which was the branch's head when they ran. This report and the entries of those checks are not in that commit: they are committed after it.
- **The six commits when the checks ran** (verification 6, entry E6), the oldest first.

  | Commit | Ticket | Module | Kind | Subject |
  | --- | --- | --- | --- | --- |
  | `19e28f5` | #66 | M5a | correction to a merged spec | `spec(m5a): design section 7 gains the two gate rules of 28 Dec 2026 (#66)` |
  | `22eac37` | #107 | M4 | fix | `fix(m4): the summary marks a delivery lower bound and gives a null worst case (task 15, #107)` |
  | `7f34ca8` | #76 | M5a | correction to a merged spec | `spec(m5a): a report-only cross-check against Nemotron-Personas-Malaysia, and the search for DOSM's state tables recorded (#76)` |
  | `6ec054d` | #136 | M3 | fix | `fix(m3): reverse_of returns an edge's opposite direction or nothing (#136)` |
  | `2712619` | #135 | M4b | correction to a merged spec | `spec(m4b): Ahmad's six answers on task 1 and what task 1 measured (#135)` |
  | `0ebc045` | #102 | M5a | fix | `fix(m5a): simkit pop refuses a value YAML cannot build and an input file it cannot read, where it ended with a traceback (#102)` |

- **Files.** When the checks ran, 25 files differed from `main` (verification 5, entry E5): 11 under `.kiro/specs/` and `docs/` (E3) and 14 under `sim/`, `lambdas/` and `workflows/` (E4).
- **Why the batch goes out now.** Ahmad asked for it on issue #111 on 31 Dec 2026: "**The pull request of fixes: sooner than 7 Jan 2027.** Send it out once the correction of M4b's spec that follows from these answers is written and reviewed, with the other fixes that have landed by then."
- **Two sets of runs.** Each fix ticket's own runs were made in its workspace before its change was committed (the entries of its evidence file name the commit each ran on: `19e28f5ad437` in `docs/60-evidence/aiops-107.md`, `22eac3791c4b` in `docs/60-evidence/aiops-136.md` and `7f34ca8de3e6` in `docs/60-evidence/aiops-102.md`), and entries E1 to E16 ran on the verified commit, which each of them names as `0ebc045fd7a9`, with all six changes together.

## The tickets

### #66 `spec(m5a): design section 7 gains two gate rules: quote YAML's own value forms, and no key value that names nothing`

**What was wrong, and what is right now:**
M5a's design did not state two rules of the trip model's gate that Ahmad decided on ticket #66 on 28 Dec 2026 and that ticket #97 had built.
§7 now states both, "Quote it" and "No key value that names nothing", under "**Rules decided on ticket #66**" (`.kiro/specs/m5a-population/design.md:359`), each with the gate's reasons in the words that `sim/simkit/pop/config.py` gives them. The commit changes `design.md` only.

**Evidence:** none: a correction to a spec has no evidence file.

**For Ahmad to confirm:**
- The twelve points that the list marks as the build's reading of his decision (ticket #97): eight under "Quote it" (`design.md:369` to `:376`) and four under "No key value that names nothing" (`:380` to `:383`). Each says what the code chose where the decision's words do not settle it.
- The three cases under "**Not covered by these two rules.**" (`design.md:385`; the cases are `:386` to `:388`): whether any of them should be refused, which the design says is his to decide. The third, an unquoted date that does not exist, now ends as #102 left it.

### #107 `fix(m4): build task 15: the delivery lower bound and the null worst case of the summary (Ahmad's answers 1(b) and 2(b) on #85)`

**What was wrong, and what is right now:**
Task 15 of M4's revised spec (`.kiro/specs/m4-study-runner/tasks.md:184`) was not built. It follows Ahmad's answers 1(b) and 2(b) on issue #85. Now, in `workflows/sql/kpi.sql` and `lambdas/summary/sumo_summary/kpi.py`, with one line of M4's report completed (`docs/50-implementations/m4-study-runner.md:59`):
- the KPI query returns `delivery_unfinished`, and a KPI row without that column fails the summary;
- the summary marks a delivery statistic `lower_bound: true` when a valid run of the plan under the condition has a delivery that is due and not finished in `tripinfo` (answer 1(b));
- a plan's worst case on a KPI is null when one of its conditions has no value for it (answer 2(b)).

**Evidence:** `docs/60-evidence/aiops-107.md`, 32 entries. The summary package's tests: `111 passed` (E27 of that file), 84 of them from before the change (the note above E1 of that file) and 27 new. On the code before the change E4 of that file shows `12 failed, 99 passed`: by the note above E3 of that file, the 11 new tests that are not pins and `test_every_column_the_summary_reads_is_an_output`, an existing test whose set gains the column, while the 16 pins pass. By the note above E5 of that file, the pins fail on ten changed copies (E7 to E26 of that file).

**For Ahmad to confirm:** the readings of the ticket's job below, each given in full in its report on issue #107.
- Where the check for the column's key stands, and that a late run's row is dropped unchecked (on issue #107).
- The wording of the message for a row without the column (on issue #107).
- Under a condition, the plan's three delivery statistics carry the same mark where they have values (on issue #107).
- `delivery_trips` above the deliveries due is no mark; that case is ticket #108 (on issue #107).
- `_render` computes its own score, so the render picks stay as they were, until M4's OQ-31 is answered (on issue #107).
- A baseline plan's worst case on `max_gate_queue_m` is null when one of its conditions has no valid run (on issue #107).
- The column's place in the query, against the table of M4's design §7.2 (on issue #107).
- How the ticket's criterion 6(a) was built (on issue #107).
- What the pin of task 15's "Kept" line asserts (on issue #107).
- The word "changes", of an existing test, was read as its assertions (on issue #107).
- The test builder `record(counts=...)` raises when `valid` disagrees with the quality gate (on issue #107).
- The test of the missing column does not pin which run the message names (on issue #107).
- The new text of line 59 of M4's report (on issue #107).

**Left open by the ticket:**
- By the ticket's record on issue #107, its job opened AWS's documentation on 31 Dec 2026 (`API_UpdateStateMachine`, and the developer guide's page on redriving executions): a running execution keeps the definition it started with, so does a redriven one, and an execution started just after the update may still use the previous definition (on issue #107). M4's design §5.2 (`.kiro/specs/m4-study-runner/design.md:226`) and OQ-32 (`requirements.md:211`) name the first two ways a row can arrive without the new column, and not the third; the comment in `_per_run` (`lambdas/summary/sumo_summary/kpi.py:185` to `:189`) names all three.
- Lines of `docs/50-implementations/m5b-personas-deliveries.md` that this change overtakes; the file is not edited. Its lines 272, 346, 351, 352, 354, 376 to 378, 404 to 407, 418, 434, 438 to 444, 458 to 460 and 477 cite lines of `kpi.py`, `conftest.py` or `kpi.sql` by numbers that have moved. Its lines 280, 308 and 453, and 296 ("with no sign of it"), say of the tests or the code what is no longer so. Still true: its lines 210 and 293, which now leave out the mark, and the first two sentences of its line 288.
- Places where the wording of M4's merged spec (`.kiro/specs/m4-study-runner/`) and the built code differ: `design.md:226` with `requirements.md:211`, as the first point says; and `design.md:220`, `:242` and `:405`, which still say "once task 15 is built" or "until task 15 is built". No ticket carries them; they are for the next correction of that spec.

### #76 `spec(m5a): cross-check jobs and employment by age against Nemotron-Personas-Malaysia, and look for DOSM's occupation by state table`

**What was wrong, and what is right now:**
M5a's spec now records how the search for DOSM's labour tables ended: a Source facts row (`.kiro/specs/m5a-population/requirements.md:80`), OQ-20 (`:258`) and a paragraph of task 11 (`tasks.md:173`).
It also specifies, without building it, a report-only cross-check of a finished population against the public dataset Nemotron-Personas-Malaysia: R7.1 to R7.10, D16 to D23, M5a-P6 (`requirements.md:270`), design §15 (`design.md:562`) and tasks 16 to 19. Nothing in how the population is generated changes.

**Evidence:** none: a correction to a spec has no evidence file.

**For Ahmad to confirm:**
- D16 (`requirements.md:226`): the cross-check is a tool beside the generator, not part of it.
- D17 (`:227`): the age groups compared are our nine five-year bands from `20-24` to `60-64`, and one line for all nine together.
- D18 (`:228`): each figure is printed for both sexes together, for women and for men.
- D19 (`:229`): the armed forces are left out of the job mix on the dataset's side, and counted.
- D20 (`:230`): the name maps are one committed file, filled from a listing of the dataset's own values.
- D21 (`:231`): the report is two files with the same numbers, `crosscheck.json` and `crosscheck.md`.
- D22 (`:232`): the exit codes are the ones design §13 has.
- D23 (`:233`): Kiro downloads the dataset and runs the cross-check, and the files stay outside the repository.
- OQ-20 (`:258`): which of DOSM's four state tables, if any, becomes a source. The spec recommends nothing; until he answers, none is used.
- Under OQ-20, one more point: `checks.json` lists "labour status x age within 15-64" under the key `not_covered_by_any_table`, with a note (`sim/simkit/pop/checks.py:14` and `:15`, `sim/simkit/pop/cli.py:242` and `:243`), and the spec now names two published state tables that cross it (D15, `requirements.md:225`). `checks.json` is in the bundle, and a version is never rewritten (R4.3), so a change of that wording has to come before task 13 builds the real population.
- The footer sentence of R7.3 (`requirements.md:198`): it reads the ticket's "The text columns are never read" as allowing the Parquet footer to be opened.

**Left open by the ticket:** nothing is built. A ticket for task 16 (the tool) is opened only after this pull request is merged, and task 19 (the comparison) also waits for task 13's population (on issue #76).

### #136 `fix(m3): reverse_of must return an edge's opposite direction, not another piece of the same way`

**What was wrong, and what is right now:**
`Graph.reverse_of` (`sim/simkit/net/checks/graph.py`) returned the first edge that ran back between the same two junctions and shared an OSM way id. On a way that returns to its own node that edge can be another piece of the way and not the opposite direction, and the connections check and the dead-end check then flagged roads wrongly; Ahmad decided on issue #43 on 31 Dec 2026 to "fix the checker first" (on issue #136).
The function now returns the same piece of road driven the other way, or nothing, and `.kiro/specs/m3-network-build/design.md:163` states the rule.
By the ticket's record on issue #136, a probe of its job on the Klang Valley network that ticket #43 built and kept on the host, and not a recorded entry: the connections check flags 38 edges where it flagged 1,634, and the dead-end check 43 where it flagged 46; no flagged road is accepted, and ticket #43's next round records the run on merged code (on issue #136).

**Evidence:** `docs/60-evidence/aiops-136.md`, 7 entries. 15 new tests with 36 cases (the note above E1 of that file): 30 fail on the code before the change (`30 failed, 130 passed`, E2 of that file), and six are pins, which fail on one changed copy (`34 failed, 126 passed`, E4 of that file). The commit's diff takes no assertion out of an existing test.

**For Ahmad to confirm:**
- The rule, in `reverse_of` and at `design.md:163`: an edge's opposite direction is another edge that runs between the same two junctions the other way, carries one of the same OSM way ids, and is drawn over exactly the same points in reverse order. The points are the `shape` netconvert wrote on the edge; an edge without one runs straight between its two junctions. If no edge fits, the edge has no opposite direction; if more than one fits, the one with the negated id is taken, else the first by id. The rule has no tolerance and no number.
- What the rule rests on: by the ticket's record on issue #136, a probe of its job and not a recorded entry, every pair with the negated id on the kept network is drawn over the same points in reverse (720,054 of 720,054; on issue #136). If a later network held a pair that is not, the function would find no opposite direction, and the two checks would pass an edge that can only turn back, without a word. Ticket #43's next round prints that count for the network it checks (on issue #136).
- A road that OpenStreetMap maps twice: an edge of another OSM way drawn over the same points is never taken as the opposite direction, so it counts as a way on, as under the old rule. By the ticket's record on issue #136, the kept network has 24 such two-way pairs and 13 one-way edges, and whether one of them hides a flagged road is not measured (on issue #136). Ticket #43's next round lists them (on issue #136).

### #135 `spec(m4b): the corrections that follow Ahmad's six answers on task 1 (#111)`

**What was wrong, and what is right now:**
By the ticket's record on issue #111, task 1 of M4b's build measured SUMO's behaviour in the image and stopped with six points for Ahmad, which he answered on 31 Dec 2026 (on issue #111).
M4b's spec now holds each answer where the question stood: OQ-33 (`.kiro/specs/m4b-world-layer/requirements.md:333`) is answered with his option (e). It gains the requirements R2.10 (`:180`), R6.12 (`:226`), R6.13 (`:227`) and R8.7 (`:245`), design §8.7 (`design.md:815`) and four items of task 1, 16 to 19 (`tasks.md:82`, `:87`, `:90` and `:97`). No row, task or item changed its number.

**Evidence:** none: a correction to a spec has no evidence file.

**For Ahmad to confirm:** the rows D32 to D36, each a choice that goes beyond his words, with its alternative.
- D32 (`requirements.md:291`): may a world stop (exit 5, before SUMO starts) on any warning or error line of `duarouter` that simkit does not recognise, and may the world record gain `demand.dropped_unmatched_end` and `demand.placed_one_edge`? The alternative: count such lines and go on.
- D33 (`:292`): the closed-edge check as proposed. It applies to every session run whose condition file holds a closing, the baselines too. Such a run writes `vehroutes.xml` with four options, and the file is not kept. One lorry that entered a closed edge while it was closed fails the gate entry `closed_edge_entry`. The alternatives: keep the route records as a results table, or limit the output to the lorries.
- D34 (`:293`): may `summary.json` gain `invalid_closed_edge_entry` in the study's counts and in each plan's? The alternative: no count.
- D35 (`:294`): does the refusal of R6.11 stay beside the new check while OQ-31 is open? The alternative: no refusal; such sessions run and are marked invalid run by run.
- D36 (`:295`): may the run record gain `inputs.cut.last_edges_not_driven` and the world record `counts.last_edge_not_driven`? The alternative: count such edges under `not_reached`.

**Left open by the ticket:** nothing is built. Task 1's second round (ticket #111) and tasks 2 to 22 go on from this text once the pull request is merged (on issue #135).

### #102 `fix(m5a): simkit pop must end as a refusal, not a traceback, for a YAML value PyYAML cannot build and for a source or polygons file that is not UTF-8`

**What was wrong, and what is right now:**
`simkit pop` ended with a Python traceback and exit 1 for a faulty input file. Now, in `sim/simkit/pop/config.py`, `sources.py` and `polygons.py`:
- a settings file, a sources file or a trip model with a value that YAML cannot build (an unquoted date that does not exist, such as `2026-02-30`; `0x_`; an integer of more than 4300 digits) is invalid input, exit 2;
- a `.csv` source table or a polygons file that is not UTF-8 is invalid input, exit 2;
- a source file or a polygons file that the reader may not open ends with exit 3.

`.kiro/specs/m5a-population/design.md:385` and `:388` say what the build does now for an unquoted date that does not exist, and still leave to Ahmad whether the rule "Quote it" should reach such a date.

**Evidence:** `docs/60-evidence/aiops-102.md`, 10 entries. 18 new tests with 36 cases: 33 fail on the code before the change (`33 failed, 361 passed`, E2 of that file), and 3 are pins, which fail on changed copies (E3 to E6 of that file). The unit tests of the population package: `394 passed` (E7 of that file).

**For Ahmad to confirm:**
- The exit codes of the three cases above: 2, 2 and 3 (`sim/simkit/errors.py:16` and `:34`).

**Left open by the ticket:**
- Each of these still ends as a traceback with exit 1, and each is loud (on issue #102): a value or key nested deeper than Python's stack allows (left on purpose); a source or polygons file in a folder that the reader may not enter; `simkit pop inspect` on a file that the reader may not open; a `.csv` field of more than 131,072 characters; a `.parquet` source that is not Parquet. No ticket carries them; they are noted for the next ticket that changes those files (on issue #102).
- Lines written before this change that it leaves incomplete or overtakes; none is edited: `.kiro/specs/m5a-population/design.md:209`, `:395`, `:540`, `:541` and `:555` and `requirements.md:115`; `docs/50-implementations/m5a-population.md:379`, `:392`, `:396`, `:547` and `:579`; `docs/50-implementations/aiops-m5a-fix.md:50`, which still gives #102 as open.

## Verification

`kiro-verifier` ran the sixteen commands of the table on `0ebc045fd7a928d547a96c9f90d7bfc469b84a2b` (each of the entries E1 to E16 names commit `0ebc045fd7a9`) between 2026-12-31 22:08:21 UTC and 2026-12-31 22:16:50 UTC, the times that the first lines of entries E1 and E16 give.

| N | Command | Entry | Exit | Result line |
| --- | --- | --- | --- | --- |
| 1 | `git rev-parse HEAD` | E1 | 0 | `0ebc045fd7a928d547a96c9f90d7bfc469b84a2b` |
| 2 | `git status --short --untracked-files=all` | E2 | 0 | `?? docs/60-evidence/aiops-fixes-20261231.md` |
| 3 | `git diff --name-only origin/main...HEAD -- .kiro docs` | E3 | 0 | 11 lines: seven files under `.kiro/specs/` (one of M3, three of M4b, three of M5a), `docs/50-implementations/m4-study-runner.md` and the three tickets' evidence files |
| 4 | `git diff --name-only origin/main...HEAD -- sim lambdas workflows infra cli viewer scenarios` | E4 | 0 | 14 lines: four files under `lambdas/summary/`, nine under `sim/` and `workflows/sql/kpi.sql` |
| 5 | `git diff --name-only origin/main...HEAD \| wc -l` | E5 | 0 | `25` |
| 6 | `git log --format="%h %p %s" origin/main..HEAD` | E6 | 0 | six lines: the six commits of the table under "The batch", the newest first, each with its parent and its subject |
| 7 | `sha256sum .kiro/specs/m3-network-build/design.md ... docs/60-evidence/aiops-136.md` (shortened; 11 paths) | E7 | 0 | 11 lines, one hash each: the files of E3 |
| 8 | `sha256sum lambdas/summary/sumo_summary/kpi.py ... workflows/sql/kpi.sql` (shortened; 14 paths) | E8 | 0 | 14 lines, one hash each: the files of E4 |
| 9 | `bash sim/tools/host_checks.sh` | E9 | 0 | `All checks passed!`, `1224 passed, 126 deselected in 64.37s (0:01:04)` |
| 10 | `bash lambdas/checks.sh lambdas/expand lambdas/summary cli` | E10 | 0 | `== lambdas/expand`, `30 passed in 0.19s`, `== lambdas/summary`, `111 passed in 0.54s`, `== cli`, `45 passed in 0.81s` |
| 11 | `bash infra/scripts/ci-local.sh` | E11 | 0 | `Successfully synthesized to /w/infra/cdk.out`, and six stacks with their resource counts: `sumo-sim-dev-network` 17, `sumo-sim-dev-data` 10, `sumo-sim-dev-compute` 6, `sumo-sim-dev-capacity` 1, `sumo-sim-dev-workflow` 15 and `sumo-sim-dev-cost` 2; E11 shows the last 20 of its 437 lines, and the CDK tests' own result line is not among them |
| 12 | `docker build -q -t simkit:dev sim && docker run --memory 8g --rm --network none simkit:dev pytest -m golden -v` | E12 | 0 | `126 passed, 1224 deselected in 142.90s (0:02:22)` |
| 13 | `docker run --memory 8g --rm --network none -v "$PWD/sim/tests:/s:ro" -v "$PWD/sim/tools:/t:ro" simkit:dev python /t/check_bundles.py /s/golden` | E13 | 0 | `net: 2 file hashes match`, `w1: 1 file hashes match`, `w1-overload: 1 file hashes match`, `w2-dry: 1 file hashes match`, `w2-storm: 1 file hashes match`; the other four of E13's nine lines are the four worlds' statistics lines, which state no pass or fail |
| 14 | `bash sim/tools/check_golden_m4.sh` | E14 | 0 | `ALL PASS` |
| 15 | `git status --short --untracked-files=all` | E15 | 0 | `?? docs/60-evidence/aiops-fixes-20261231.md` |
| 16 | `git diff --check origin/main...HEAD` | E16 | 0 | no output |

## Not in this batch

- **#58**, `fix(m3): simkit net fetch must refuse a bad Content-Length and an empty download, and never leave an extract without its record`: open, and not in this batch.
- **#59**, `spec(m3): design section 1 says that simkit net fetch refuses an https reply without Content-Length`: open, and not in this batch.
- **#50**, `fix(m3): upload_network.sh must upload exactly the files it checked`: open, and not in this batch.
- **#93**, `fix(m3): test that an admin_level written before the lookup narrows a district to one relation`: open, and not in this batch.
- **#108**, `fix(m4): a run with more delivery rows in tripinfo than deliveries due passes the summary's check and raises the background-waiting count`: open, and not in this batch.
- **#104**, `fix(m4): cannot_tell_apart grows with the square of the number of plans and nothing caps it: measure where the summary stops fitting`: open, and not in this batch.
- **#96**, `spec(m4b): close the gap and the four nits of round 5, and re-point the citations that main moved`: open, and not in this batch.
- **#100**, `spec(m4b): does M5b's condition-window rule hold for worlds, and what of a window that recurs inside a world's window (D18, OQ-29)`: open, and not in this batch.
- **#133**, `spec(m5b): plan random rain times, drawn from the run's seed`: open, and not in this batch.

What the reviews of the six tickets found and did not hold the changes back for is listed in the pull request's description under "Known issues".

## SUMO options, decisions, proposals

- **SUMO options added, removed or changed by the code of this batch:** none. Checked on the 14 files of verification 4's list (E4): their diff between `4d87d2a`, which E6 gives as the parent of the batch's first commit, and the verified commit (`git diff 4d87d2a 0ebc045 -- sim lambdas workflows infra cli viewer scenarios`) adds and takes out no line that holds an option name, searched for as `--` followed by a letter. The six of them that are not tests are the summary's `kpi.py`, the KPI query, the network checker's `graph.py` and the population build's `config.py`, `polygons.py` and `sources.py`; none of them holds `subprocess`, `run_tool` or `sumocfg`.
- **SUMO options specified by #135 and not built:** the four that M4b-P34 (`.kiro/specs/m4b-world-layer/requirements.md:374`) names for a session run whose condition file holds a closing: `--vehroute-output`, `--vehroute-output.exit-times`, `--vehroute-output.write-unfinished` and `--vehroute-output.last-route`. They are specified, not built, and they are D33's "please confirm" (`requirements.md:292`).
- **Decisions taken by this job:** none.
- **Proposed changes to the full spec or the rules,** in the rows that the tickets added to the specs as text; none is applied anywhere:
  - M5a-P6 (`.kiro/specs/m5a-population/requirements.md:270`): the full spec does not know the cross-check of R7.
  - M4b-P34 (`.kiro/specs/m4b-world-layer/requirements.md:374`): a session run whose condition file holds a closing also writes SUMO's route records into its run folder.
  - M4b-P35 (`:375`): in M4's merged summary contract, the study's counts and each plan's counts gain `invalid_closed_edge_entry`.
  - M4b-P36 (`:376`): a finished world vehicle that SUMO teleported beyond its last edge is written with `-1` for that edge, and `-1` is no exit time.
  - M4b-P37 (`:377`): for sumo.md › Worlds, and FS › Scale › MESO settings and limits, in the row's words "what task 1 measured of a world run".
- **Proposed spec or rule changes by this job:** none.
