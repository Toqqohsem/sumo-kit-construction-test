# M5b Personas and deliveries: completion report (stage 50)

Built by Claude Code from `.kiro/specs/m5b-personas-deliveries/tasks.md`, tasks 1–11 in order, on 7 Dec 2026. Every verification's real output is in `docs/60-evidence/m5b-personas-deliveries.md`. Nothing here ran against AWS. No real figure entered the repository: the Klang Valley libraries hold `TODO(calibration)` and fail their gates, and every run uses the invented golden fixtures (D13).

## Start condition

- The M5b spec is merged (PR #27), and M2, M3 and M4 are merged. M5a (PR #26) is merged too, but M5b does not need it (D12).
- **Task 1 found no difference from the design.** Every *(measured)* behaviour the design relies on holds in the pinned image, so no spec change was needed.
- **The storm flag (task 10) did not fire.** The invented storm halves lane speeds from 22:05 to 22:10 on M2's golden network. Every edge with traffic in that interval drops to about half its dry speed (13.1 → 6.4 m/s on `CG`). Speeds before the window are identical, and every edge speeds up again after 22:10. So the window was not lengthened.
- **One decision needs Ahmad's confirmation** before merge: how a condition window maps onto a study that crosses midnight (decision 1 below). The build implements the reading that matches design §8; the review found that the literal reading of design §3.5 silently drops storms.

## What was built, by task

| Task | What | Files |
| --- | --- | --- |
| 1 | SUMO 1.28 behaviours the design relies on, as 13 golden checks: persona distributions and drawn members, types defined twice or not at all, fractional departures, speed signs, rerouters and lane closings, delivery trips on service roads, TraCI from `$SUMO_HOME/tools` | `sim/tests/golden/test_m5b_sumo.py` |
| 2 | SUMO 1.28's vehicle-type defaults, read through TraCI in the image and packaged; a golden test re-reads them | `sim/simkit/scenario/{__init__,defaults}.py`, `sim/simkit/scenario/data/sumo-1.28-defaults.yaml`, `sim/pyproject.toml`, `sim/tests/golden/test_m5b_defaults.py` |
| 3 | Library models, the gate (approval, sources, `TODO(calibration)`, the kind rules), the lock, five schemas, the Klang Valley templates, the invented golden fixtures, the versioned example study (M5b-P6) | `sim/simkit/scenario/{models,library,schedule}.py`, `schema_export.py`, `scenarios/schema/*.schema.json`, `scenarios/{personas,fleets,conditions,closures,origins}/*`, `scenarios/libraries.lock`, `scenarios/studies/example-site01-night.yaml`, `sim/tests/fixtures/scenario/*`, `test_library.py`, `test_study.py` |
| 4 | One schedule (D8) and the lorry-ban warning; M4's `deliveries_due` now calls the schedule | `schedule.py`, `ban.py`, `lambdas/summary/sumo_summary/kpi.py`, `test_schedule_ban.py`, `test_import_light.py` |
| 5 | Network reading, persona types (with the bias guard), the type check | `netread.py`, `personas.py`, `check.py`, `sumoxml.py`, `test_personas.py` |
| 6 | The delivery scheduler's route file | `deliveries.py`, `test_deliveries.py` |
| 7 | Conditions (speed signs, soft closings) and lane closures, with their route-file checks | `conditions.py`, `closures.py`, `check.py`, `test_conditions_closures.py` |
| 8 | The run side: library fetch after M2's checks, the four hook bodies, the session network in the context, `RunRecord.scenario`, the run-record schema | `transfer.py`, `sim/simkit/{hooks,assemble,bundles,models,record}.py`, `scenarios/schema/run-record.schema.json`, `test_transfer.py`, `test_assemble.py`, `test_hooks.py`, `test_bundles.py`, `test_record.py`, `test_import_light.py` |
| 9 | The start side: `sim study start` collects, gates, checks and uploads the libraries (manifest last) and prints the ban and not-due warnings; the expand Lambda logs ban warnings; the expand role reads `studies/*/libraries/*` | `cli/simcli/{study,__main__}.py`, `cli/tests/test_study.py`, `lambdas/expand/sumo_expand/handler.py`, `lambdas/expand/tests/test_handler.py`, `infra/lib/workflow-stack.ts`, `infra/test/workflow.test.ts` |
| 10 | The golden runs: the w2 worlds, two conditions, the persona mix, deliveries; the post-merge study `golden-m5b` | `sim/tests/golden/src/w2.rou.xml`, `sim/tests/golden/worlds/{w2-dry,w2-storm}/*`, `sim/tools/{build_golden.py,check_bundles.py,golden_store.sh}`, `sim/tests/conftest.py`, `sim/tests/golden/test_m5b.py`, `sim/tests/golden/README.md`, `scenarios/studies/golden-m5b.yaml`, `sim/tests/unit/test_golden_studies.py`, `infra/scripts/upload-golden-inputs.sh` |
| 11 | CI-equivalent run, this report, the evidence | `docs/50-implementations/m5b-personas-deliveries.md`, `docs/60-evidence/m5b-personas-deliveries.md` |

## Deviations from the plan, with reasons

1. **Task 1's inputs live in the test file.** Tasks.md lists `sim/tests/golden/m5b/*` for the tiny networks and inputs. They are short XML strings in `test_m5b_sumo.py`, written into each test's temporary folder and built there with `netconvert`. Each check then reads next to its input, and no generated network is committed.
2. **Task 2's regeneration check writes into the test's temporary folder**, not onto a writable mount. The golden test runs `defaults.main(["--out", <tmp>])` and compares bytes with the packaged file. The mount command in tasks.md is still how the committed file is regenerated after a SUMO upgrade.
3. **`schedule.py` started in task 3**, holding only `STEP_S`. The persona gate needs the step to refuse a `tau` below it (OQ-17); task 4 added the schedule itself.
4. **`test_study.py` changed in task 3.** The example study's condition is now `flash-flood-closure-v0` (M5b-P6), and two assertions named the old id.
5. **Departure times snap within 1 µs before rounding up** (`schedule.SNAP = 1e-6`). Design §6.1 rounds every departure up to the next step. In floating point, a headway such as 1199.5/120 minutes lands a hair above a step boundary, and rounding up then adds a whole step: 80,400 s instead of 80,399.5 at a 0.5 s step. The schedule computes in `Decimal` from the decimal strings, subtracts 1 µs, then rounds up. A test pins the case, and M4's due counts are unchanged.
6. **`lambdas/summary/tests/test_kpi.py` is unchanged.** Task 4 lists it; M4's existing tests already pin the due counts on M4's fixtures, and they pass unchanged with the shared schedule, which is the check the task asks for. Ticket #38 added cases to the file on 28 Dec 2026 that give the three delivery KPIs values; every such value is an invented test value, and the cases are described under "Ticket #38: the summary tested with real delivery KPI values".
7. **`sumoxml.py` is a new module.** It holds the XML helpers the four writers share: number formatting, the root element with its XSD, and reading plain or gzipped files. Design §2 does not list it.
8. **Task 7's test networks are written in the test** (`_net` in `test_conditions_closures.py`), not committed under `sim/tests/fixtures/scenario/nets/`. The host container has no `netconvert`, so they are hand-written `.net.xml` text, small enough to read beside each case: the side road into lane 0, the left turn reached only from lane 0, the vehicle departing on lane 0, and a bus lane beside the kerb lane. Task 6's permission tests first used a hand-written network too; the review fixes add the cases on M3's fixture network (`sim/tests/fixtures/net/clean.net.xml`): a two-edge approach with `via`, origins on the approach, its service road open to `delivery` only (OQ-7), and an origin past its edge's end.
9. **Task 8's host tests for the hook bodies, `bundles.fetch` and the run record with libraries came late.** Task 8 listed `test_hooks.py`, `test_bundles.py` and `test_record.py` as updated, but its commit covered the hooks only through `test_assemble.py`, `test_transfer.py` and the image's golden test. Writing this report found the gap, and commit `66cbae2` adds the cases:
   - each hook writes its file and reports it;
   - a baseline writes personas only;
   - the libraries are fetched after the world checks, with their hashes;
   - a dry baseline fetches its persona library only;
   - an M2 variant fetches none;
   - the record carries `scenario` (fake SUMO), and an M2 record carries `null`.

   Task 8's closure-only-baseline case was still missing; the review fixes add it (`test_transfer.py`: the baseline and its variant fetch the same closure file and fleet classes, and the fetched file reaches `closures.write`).
10. **`test_personas.py` changed in task 8.** The bias guard pins the single call site of `personas.write`, which moved into `hooks.py` with the hook bodies.
11. **w2's demand keeps only w1's background flows.** Design §11 says w2 is "w1's demand with its background flows typed `persona.passenger.mix` (w1's inline types removed)". The probes and w1's three lorries use those inline types, so they go with them. M5b's deliveries come from the fleet library instead.
12. **The w2 worlds are built with SUMO's microscopic model.** Design §11 names no model. These worlds exist to record each vehicle's drawn member and speed factor for the session (R2.5), and M4b owns the MESO world runs.
13. **The w2 world build keeps SUMO's vehroute records as written and sorts them by (departure, id).** The `arrival` and `exitTimes` attributes stay; SUMO loads them as route input with no warning (`check_bundles.py`: warnings 0). SUMO writes no `vType` for types from an additional file, so the session's persona file stays the only definition (checked by a test).
14. **`build_golden.py` and `check_bundles.py` take the scenario fixtures folder as an optional second argument**, defaulting to `<golden>/../fixtures/scenario`. The build command therefore mounts `sim/tests`, not `sim/tests/golden`; M2's docstring command also lacked the `/t` mount. Both commands are in `sim/tests/golden/README.md`. M2's task 5 command, which mounts only the golden folder, still passes: it checks every hash and skips the w2 worlds' SUMO run with a SKIP line. A rebuild leaves M2's network and w1 worlds byte-identical, and a second build gives the w2 worlds the same SHA-256s. The build also writes `src/w2.personas.sha256`, the persona fixture the worlds were drawn from, and a host test fails if the fixture changes without a rebuild.
15. **`test_deliveries.py` read the golden `gates.json` at import time** (task 6), through a repository-only path. The image collects every test module, so task 10's `pytest -m golden` failed at collection. The gates are now read in a fixture, through a path that works in both layouts. CI's golden step would have caught this.
16. **The golden test and the post-merge study share their variants.** `conftest.py` gains `m5b_variants()` and `place_libraries()`, and `test_golden_studies.py` asserts that `golden-m5b.yaml` expands to the same four variant ids the golden test runs. Variant ids leave out the study id.

17. **`ScenarioInfo.closed_lanes` is a field design §10 does not list.** It records the kerb lanes a run closed (R5.5), and it reaches M1's Glue `runs` table with the rest of `scenario` (`closed_lanes: array<string>`).

## Review before the PR: findings fixed

Three independent reviewers read the whole build against the spec and against M2's, M3's and M4's code. Everything they found is fixed, with a test, except where noted. A fourth reviewer then re-checked the fix commit; its findings are fixed too ("Re-check" below).

**Bugs**
1. **Library files were not kept at LF.** On a `core.autocrlf=true` checkout their SHA-256 differed from a Linux checkout's, so the lock, the CLI's manifest and every run record would pin other hashes for the same approved version. `scenarios/.gitattributes` keeps the five library folders, `libraries.lock` and `studies/` at LF; `sim study start` also uploads study specs by exact bytes (M4), so they are covered too.
2. **A condition window that starts before the study start was dropped in a study across midnight** (a 21:00–23:00 storm in a 22:00–04:00 study gave `None`, so the run was dry with no error). Decision 1 below.
3. **The expand Lambda's warn-only ban path could fail the execution**: a fleet object missing from the bucket, or a manifest that is not JSON, raised after `variants.jsonl` was written. Every failure there is now logged as `ban_warnings_unchecked` with its reason, and the study expands (R4.1: never refuse).
4. **`check_bundles.py` failed on M2's documented command** once the w2 worlds existed (deviation 14).

**Gaps closed**
- **The type check now runs on every session** (R2.6), not only on runs with a library: a persona-typed world without its persona library exits 2 naming the types, instead of SUMO's exit 1 (reported as 4).
- **R2.5's speed factor is guarded:** a route-file vehicle of a persona type whose speed deviation is above 0 and that carries no `speedFactor` exits 2. Without it, SUMO would redraw the speed factor from the shared random stream, and a variant's background would differ from its baseline's.
- **The library gate refuses values SUMO would reject or run silently:**
  - NaN and infinity (in the shape);
  - a factor of 0 or below;
  - parameter values outside SUMO 1.28's XSD (positive `accel`, `decel`, `length`, `mass`, `maxSpeed`, `speedFactor`, `width`; non-negative `minGap`, `minGapLat`, `lcAssertive`, `speedDev`, `jmIgnoreFoeProb`; `jmDriveAfterRedTime` ≥ 0 or −1). The XSD allows a `tau` of 0; the gate already refuses any `tau` below the step (OQ-17);
  - `jmIgnoreFoeProb` and `lcPushy` outside [0, 1] (SUMO's documentation calls them probabilities).
- **More gate rules:**
  - style names other than FS's five (OQ-4's default; a style named `mix` would also have collided with the distribution);
  - a `-v0` persona library marked calibrated (R2.7);
  - an approver that looks like a fixture approver but is not exactly one;
  - more than one `lane_speed_factor` or `closed_edges` change in one condition file (two speed signs on the same lanes would end each other early, and the record keeps one closed window).
  - The gate now lists every shape error, not only the first.
- **The closure checks count lane permissions, trips and flows:**
  - a closure is refused when the edge's other lanes do not allow a class the kerb lane carries (a bus lane beside it: D9's reason for one-lane edges);
  - a fixed route is refused only when the movement had a lane open to the vehicle's class before the closure and none after, so trucks of the fleets' classes still pass;
  - a trip (or a flow without a route) is refused when the closure leaves it no route;
  - flows with a route are checked like vehicles, and count each vehicle in the closed-edge crossings (a probability flow makes the count `null`).
- **Deliveries:**
  - an origin `pos_m` past its edge's end is refused (SUMO would insert at the end with only a warning);
  - an origin on the approach routes only over the approach edges after it.
- **Conditions:**
  - a flood file's network version and edges are checked even when its window misses the run;
  - a condition with only whole-run type factors records the whole run as its window, not `null`.
- **Exit codes:**
  - a manifest that is not JSON exits 2 (it was 1, "bug");
  - for an enabled closure, a closure file listed in the manifest but missing from the store exits 2 (design §4), and a missing fleet needed only for the classes exits 2.
- **Design §8's log line:** each session with a library or closure logs one `scenario` line before `run_started`. It gives the clipped window, the speed-sign groups, the lanes slowed, the edges and kerb lanes closed, and the planned and due deliveries.
- **`scenario.calibrated`** is `false` when no loaded library says whether it is calibrated. Only persona libraries carry the flag; a run with only an invented fleet or storm was labelled calibrated before.
- **The CLI:**
  - a library file that is not UTF-8 YAML is refused with its name, not a traceback;
  - the manifest refusal names the cause: the study's libraries changed since its first start.
- **Tests added for planned cases:**
  - the CLI refusing an unknown origin, an origin file of another network version, and other bytes for a library or the manifest;
  - the CLI collecting the golden study's four libraries;
  - the CLI uploading a closure file and warning on an id it lacks;
  - the expand Lambda logging one line per ban warning, outside a ban region, and on each unreadable input;
  - the storm's speeds restored after 22:10 in the golden test;
  - the bias guard seeing every import alias of `personas.write`.

**Re-check of the fix commit**
- **The first midnight rule still lost a window from the evening before a study that does not cross midnight** (a 22:00–07:00 flood against a 06:00–10:00 study). The rule is now simpler: a window is a time of day that recurs daily, and the run takes its first occurrence that overlaps it (decision 1). `window_s` no longer needs the study's clock times.
- **`condition_window_s` depended on the order of changes in a file.** The timed changes now set it, whatever comes first. A file with only whole-run type factors records the whole run. A file whose timed changes all miss the run records `null`.
- **The closure check could take hours on a region network.** It searched the whole network for every trip source, even for the fleets' classes, which the closure lets through. Now:
  - it skips vehicles of the fleets' classes;
  - it looks only at the steps of a fixed route that touch a closed edge;
  - each reachability search stops when it reaches its target.

  On a 40×40 grid (6,240 edges, 97,952 connections), 400 fleet trips take 1.9 s at a 27 MB peak, against the reviewer's 10.5 s and 219 MB. 50,000 fixed-route cars take 0.6 s.
- **An origin on the approach's last edge at or past the gate** is refused: SUMO would drive a loop round the network to come back to it.
- **A closure file that is listed in the manifest but missing from the store** now exits 2 naming that cause, not "closure X is not defined".
- **The CLI's YAML-error branch** has its own test (the first one reached only the UTF-8 branch).

**Left as they are**
- `test_golden_gate_lane_stays_undefined` cannot fail today, because no closure file exists. It stays as a guard for the first one.
- The design contradicts itself for a variant with deliveries and an enabled closure but no manifest. It exits 3, as a needed library's missing manifest does. M4's redrive and Spot studies have no deliveries and still exit 2.

## Decisions to confirm (Ahmad)

1. **Condition windows around midnight.** Design §3.5 maps a window "with the study window's midnight rule", which moves any time before the study start to the next day. That drops a storm that began before the study start, with no error. Design §8 says "a window starting at or before `begin` applies from `begin`", and §3.5 clips windows to the run, which only matters if a window can start before it. The build reads a window as a time of day that recurs every day: start, then end, on the next day when it is not after the start. The run takes the window's first occurrence that overlaps it, clipped to the run.
   - In a 22:00–04:00 study:
     - 21:00–23:00 covers 22:00–23:00;
     - 18:00–06:00 covers the whole run;
     - 03:00–05:00 covers 03:00–04:00;
     - 05:00–07:00 misses.
   - In a 06:00–10:00 study, 22:00–07:00 covers 06:00–07:00.
   - When a window and a study together last more than a day, a second occurrence can overlap too, and only the first is used: 03:00–23:30 in a 22:00–04:00 study covers 22:00–23:30.

   The cases are pinned in `test_windows_around_midnight`. If you want the literal §3.5 reading instead, such runs are dry and say so only through `condition_window_s: null`.
2. **The gate's value ranges** come from SUMO 1.28's XSD, plus SUMO's documentation for the two probabilities. They are SUMO's limits, not calibration values.
3. **Style names are limited to FS's five** until OQ-4 is answered.

## Recorded for later tasks

- **M4's post-merge check still passes.** `golden_store.sh` now lays out the w2 worlds too; `sim/tools/check_golden_m4.sh` was run on the final code (evidence, "Extra: M4's post-merge check (check_golden_m4.sh), with the w2 worlds in the store").
- **`upload-golden-inputs.sh` uploads the w2 worlds** (post-merge step 1). Keys already there with the same bytes are skipped, so running it again after M5b uploads only `worlds/golden-w2-dry/` and `worlds/golden-w2-storm/`.
- **For M4b (OQ-20):** a world must write `--vehroute-output.speedfactor`, and its vehroute records must be sorted by departure before a session loads them. The w2 build (`sort_by_departure`) is one way to do it.

## SUMO elements and options

- **No change to `run-config.yaml`** and no new command-line option for session runs. The hooks write files that M2's existing call sites add to the route-file and additional-file lists:
  - `personas.add.xml`: one `vType` per persona type and the `vTypeDistribution` `persona.passenger.mix`; every parameter is written explicitly;
  - `deliveries.rou.xml`: one `vType` per fleet and `trip` elements with `departLane="best"`, `departSpeed="0"`, `departPos` and `arrivalPos` (D17);
  - `condition.add.xml`: `variableSpeedSign` elements, and `rerouter`s with `closingReroute`;
  - `closures.add.xml`: `rerouter`s with `closingLaneReroute`.
- **Tools only:** the w2 world build runs `sumo` with `--vehroute-output`, `--vehroute-output.exit-times true` and `--vehroute-output.speedfactor true`, from `--begin 79200` with `--seed 1`.

## Changes to other modules

- **M4's expand role** may read `studies/*/libraries/*` (`workflow-stack.ts`, pinned in `workflow.test.ts`). The expand Lambda logs one `ban_warning` line per warning, or one `ban_warnings_unchecked` line when the uploaded files cannot be read, and its `expanded` line gains `ban_warnings`; its return value is unchanged.
- **M4's study specs** keep LF on every checkout (`scenarios/.gitattributes`), because `sim study start` uploads them by exact bytes.
- **M2's session assembly** runs M5b's type check on every session; every M2 and M4 golden run passes it unchanged.
- **M1's Glue `runs` table** gains the `scenario` struct, because it is built from the regenerated `run-record.schema.json` at synth. `ci-local.sh` synthesises it.
- **M4's summary Lambda**: `kpi.deliveries_due` calls the shared schedule. Its image already copies all of `simkit`.
- **M2's golden tools**: `golden_store.sh`, `check_bundles.py`, `build_golden.py` and `conftest.py` cover the w2 worlds; M2's bundles are unchanged.

## Open questions: defaults shipped

The requirements list OQ-1 to OQ-21 with their defaults; the build ships those defaults. These keep the Klang Valley libraries at `TODO(calibration)`, failing their gates:

- OQ-2: how far each style moves each parameter;
- OQ-3: the style shares;
- OQ-4: which styles;
- OQ-6: the fleets and their sizes and weights;
- OQ-8: the ban's scope;
- OQ-9: rain in numbers;
- OQ-11: flood closures;
- OQ-12: lane closures at a gate.

OQ-1 (the golden site and its origin) is still open, so the Klang Valley origin file holds no origin. OQ-17 keeps risky `tau` at its default.

## Proposed spec or rule changes

M5b-P1 to M5b-P6, as in the requirements. Nothing in `docs/20-specs/`, `AGENTS.md`, `.kiro/steering/` or `.github/` was edited.

- **M5b-P1:** add `studies/<study_id>/libraries/` to the storage layout.
- **M5b-P2:** add the persona and delivery ids to sumo.md; sessions load drawn members, never distributions.
- **M5b-P3:** a rain window lowers speed limits only.
- **M5b-P4:** add `scenarios/fleets/`, `scenarios/closures/` and `scenarios/origins/` to AGENTS §5.
- **M5b-P5:** a run's inputs include its library files' SHA-256s; library ids carry a version.
- **M5b-P6:** version the library names in FS's study-spec example. The repository's copy changed in task 3.

## Ticket #38: the summary tested with real delivery KPI values (28 Dec 2026)

Done in the AIOps loop on the agent host, by Kiro's fix lead, in two rounds with a review inside Kiro between them. It is a tests-only change: `lambdas/summary/tests/test_kpi.py` gained cases after its last line, and nothing under `lambdas/summary/sumo_summary/` changed (docs/60, block 38-16). Every value in the new cases is an invented test value, not a traffic figure. The evidence is in `docs/60-evidence/m5b-personas-deliveries.md`: the section "Ticket #38 (28 Dec 2026): the summary tested with real delivery KPI values", with blocks 38-1 to 38-16, and after it the section "Ticket #38, after the loop's review (28 Dec 2026)", with blocks 38-17 to 38-28.

### What was untested

- **No summary test gave a delivery KPI a value.** The three delivery KPIs are `delivery_median_duration_s`, `delivery_p90_duration_s` and `delivery_waiting_s`. The only assertions on them were null ones (`test_kpi.py`): the null reason of a delivery plan whose rows carry no value (lines 91 to 92), and a null median for every KPI of a study with no valid run (line 160).
- **So a fault in how the summary reads, counts, rounds or compares them passed every test of the file.** Of the 28 changed copies of `kpi.py` below, 16 failed none of the file's 31 earlier tests (block 38-10): m1, m2, m4, m8, m9, m13, m16, m17, m18, m20, m21 and m24 to m28. Among them: all three KPIs read from one column, the mean in place of the median, no rounding, the narrower spread in place of the wider one, and a value of 0 dropped as if it were missing.
- **The summary is what M6 will read.**

### The new tests

Seven test functions, 10 test ids (blocks 38-9 and 38-10). `test_kpi.py` had 31 test ids (block 38-2) and has 41 (block 38-9); none of the 31 is missing (block 38-10). The summary's package had 50 tests (block 38-1) and has 60 (block 38-13). The first round wrote six of the functions (8 test ids). The second round added `bound[mirrored]` and the zero test, after the review inside Kiro (the sub-section "Review inside Kiro: what it found").

| Short name | Test | What it pins |
| --- | --- | --- |
| statistics | `test_delivery_kpis_give_median_min_and_max_per_plan_and_the_baseline_keeps_its_null_reason` | One condition; every seed of both delivery plans has values. The median, minimum and maximum of each delivery KPI of each plan equal hand-computed numbers. Within a plan no two KPIs share a statistic, no column is in seed order, and no median equals the mean. The baseline plan keeps `null` and "not computed until M5b" for all three. |
| rounding | `test_delivery_kpi_statistics_are_rounded_to_two_decimals` | Inputs with three decimals, none on a half of the second decimal. Each KPI has a statistic that goes down and one that goes up. |
| worst case | `test_delivery_kpi_worst_case_names_the_condition_with_the_higher_median` | Two conditions. The statistics per plan and condition, then each delivery KPI's worst case with its value and condition. In each plan one KPI is worst under `storm` and another under `dry`. For headway 4's waiting the highest single value is under `storm` and the higher median under `dry`. The baseline plan's worst case is `null` for all three. |
| bound[below], bound[equal], bound[above], bound[mirrored] | `test_delivery_plans_cannot_be_told_apart_while_the_gap_is_within_the_wider_spread[below]`, `[equal]`, `[above]`, `[mirrored]` | Whole numbers. In the first three cases the median duration's spreads are 4 (headway 4) and 10 (headway 6), and the gap between medians is 8, 10 and 11: listed, listed, not listed. A gap of 8 is above the narrower spread, so the wider one decides. `[mirrored]` swaps the spreads: 10 for headway 4 and 4 for headway 6, with a gap of 8, and the pair is listed. So the wider spread counts whichever plan has it. The listed pair is under `dry` and names the two delivery plans. On the other two delivery KPIs the gaps (58 and 31) are above the wider spreads (12 and 5), and the same two plans are never listed. |
| seed without a value | `test_a_valid_seed_with_no_delivery_value_is_left_out_of_the_delivery_statistics_and_still_counts_as_a_seed` | What the code does today. Of three valid seeds one has no delivery in `tripinfo`: the statistics run over the two seeds that have a value, while `seeds` and `counts.valid` are 3. See "Reported, not fixed" for the question this raises. |
| invalid seed | `test_an_invalid_seed_with_delivery_values_does_not_move_the_delivery_statistics` | One seed is invalid in its record and in its row, and carries values far from the others (880, 895 and 790 s). The statistics run over the other two seeds; `seeds` is 2, and the counts are 3 planned, 2 valid and 1 invalid. |
| zero | `test_a_delivery_kpi_of_zero_is_a_value_in_the_statistics_the_worst_case_and_the_comparison` | One condition. Headway 4's waiting is 0, 7 and 0 s over its three seeds. Its median and minimum are 0, not `null`; its worst case is 0 under `dry`; and the two plans are listed on waiting (gap 4, spreads 7 and 2). Each of those three assertions answers one place where `kpi.py` tells a value from a missing one (lines 257, 268 and 284). |

- **Rows the query can return.** A run with values keeps `delivery_trips` at its 3 deliveries due. A run without values has `delivery_trips` and all three KPIs `None`, with its 3 lorries waiting. A baseline run carries no delivery value. The helper `_delivery_rows` builds them.
- **Expected numbers are literals,** each with its arithmetic in a comment beside it.
- **No existing test changed,** and `conftest.py` and the file's imports are as they were.

### The changed copies of `kpi.py`, and what each failed

Each copy is `kpi.py` with one line changed. The copies live in a scratch folder outside the repository and were never in the worktree. Each was mounted read-only over `kpi.py` for one container run of `test_kpi.py`. There are 28 changed copies and one unchanged control (block 38-5); their diffs and runs are blocks 38-8a to 38-8f.

- **The control passes:** 41 passed (block 38-8a).
- **Every new test id fails under at least one copy** (block 38-10: "new test ids that failed under no changed copy: 0").
- **Where the copies come from:** the ticket's brief names m1 to m10. m11 to m21 were added in Kiro while the tests were written, and m22 to m28 after the review inside Kiro. Each added copy is for an assertion or a fault that the others do not reach.
- **Before the second round's cases, four of the seven new copies passed all 39 test ids** of the first round (block 38-7): m24, m26, m27 and m28.

The counts in this table are block 38-10's.

| Copy | Line | The change | New test ids failed (of 10) | Earlier tests failed (of 31) | The new tests it failed |
| --- | --- | --- | --- | --- | --- |
| m1 | 195 | all three delivery KPIs read the median duration's column | 10 | 0 | all |
| m2 | 232 | the mean where the median is | 8 | 0 | statistics, rounding, worst case, bound[below], bound[equal], bound[above], bound[mirrored], zero |
| m3 | 232 | the median where the maximum is | 10 | 1 | all |
| m4 | 227 | no rounding | 1 | 0 | rounding |
| m5 | 237 | invalid runs count as valid | 1 | 3 | invalid seed |
| m6 | 257 | a missing value reads as 0 and is kept | 4 | 1 | statistics, worst case, seed without a value, zero |
| m7 | 268 | the worst case keeps the lowest median | 1 | 2 | worst case |
| m8 | 289 | `<` where `<=` is | 1 | 0 | bound[equal] |
| m9 | 288 | the narrower spread | 4 | 0 | bound[below], bound[equal], bound[mirrored], zero |
| m10 | 258 | another null reason ("no valid run") | 1 | 1 | statistics |
| m11 | 232 | the median where the minimum is | 10 | 1 | all |
| m12 | 257 | a KPI's values come from every run, not only the valid ones | 1 | 2 | invalid seed |
| m13 | 288 | the sum of the two spreads | 1 | 0 | bound[above] |
| m14 | 259 | `seeds` counts every run | 1 | 1 | invalid seed |
| m15 | 259 | `seeds` counts the runs with a value | 1 | 4 | seed without a value |
| m16 | 290 | the pair names one plan twice | 4 | 0 | bound[below], bound[equal], bound[mirrored], zero |
| m17 | 227 | the third decimal is cut off | 1 | 0 | rounding |
| m18 | 227 | the second decimal always goes up | 1 | 0 | rounding |
| m19 | 290 | the pair carries the KPI's name as its condition | 4 | 1 | bound[below], bound[equal], bound[mirrored], zero |
| m20 | 267 | the worst case goes by the maximum, not the median | 2 | 0 | worst case, zero |
| m21 | 268 | the worst case names the last condition that has a value | 1 | 0 | worst case |
| m22 | 259 | `seeds` counts the KPIs, not the runs | 3 | 2 | statistics, seed without a value, invalid seed |
| m23 | 244 | every valid run counts as having no baseline | 1 | 3 | invalid seed |
| m24 | 288 | the spread of the second plan of the pair only | 2 | 0 | bound[mirrored], zero |
| m25 | 288 | the spread of the first plan of the pair only | 2 | 0 | bound[below], bound[equal] |
| m26 | 257 | a value of 0 is dropped as if it were missing | 1 | 0 | zero |
| m27 | 268 | a median of 0 never becomes the worst case | 1 | 0 | zero |
| m28 | 284 | a plan whose median is 0 is left out of the comparison | 1 | 0 | zero |

**Which assertion each copy reaches.** A second run of each copy, on the new tests only, prints the line each failed test stopped at (blocks 38-11a to 38-11f). Line numbers are `test_kpi.py`'s after this change.

- **The other two KPIs are not listed:** under m1, bound[below], bound[equal] and bound[mirrored] stop at line 555.
- **The baseline's null reason and null worst case:** m6 stops at lines 458 and 518, m10 at line 459.
- **`seeds`:** m22 stops at line 454 (`seeds == 3` in the statistics test; it gives 5), m15 at line 585 (`seeds == 3`), m14 at line 605 (`seeds == 2`).
- **The listed pair's plans and condition:** m16 and m19 stop at line 552 in bound[below], bound[equal] and bound[mirrored], and at line 627 in the zero test.
- **The wider spread, whichever plan has it:** m24 stops at line 552 in bound[mirrored] and passes bound[below]; m25 stops there in bound[below] and bound[equal] and passes bound[mirrored]. So the second plan of the pair is headway 6's in these cases. m24 also stops at line 627 in the zero test, where headway 4 has the wider spread too.
- **The worst case goes by the median and names its condition:** m20 stops at line 498 and, in the zero test, at line 623; m21 stops at line 500.
- **The direction of rounding:** m17 gives 398.12 where 398.13 is expected; m18 gives 412.35 where 412.34 is expected (line 469).
- **A value of 0:** m26 stops at line 619 (it gives 7, 7 and 7 where 0, 0 and 7 are expected), m27 at line 623 (a null worst case where 0 under `dry` is expected) and m28 at line 627 (no pair where one is expected). m11 stops at line 621, headway 6's statistics in that test.
- **m5 fails the invalid-seed test inside `summarize`,** after the test's check of its own input row on line 596, which passes, and before its assertions on the summary (lines 600 to 606): `PlanCounts` refuses counts that do not add up (`kpi.py`, line 238). m12, m14 and m23 reach those assertions (lines 600, 605 and 606). m23 changes `no_baseline` only, and `PlanCounts` accepts any `no_baseline` up to the number of valid runs (`sim/simkit/summary.py`, line 60), so it reaches the counts at line 606.
- **Not shown to fail on their own:**
  - **`counts.valid == 3` in the seed-without-a-value test** (line 585, after `seeds == 3`). Two copies stop at line 585, m15 (block 38-11c, `assert (2 == 3)`) and m22 (block 38-11e, `assert (5 == 3)`), and both print the `seeds` comparison alone. `counts.valid` and `seeds` are the length of the same list (`kpi.py`, lines 240 and 259). A change to that list moves `seeds` as well, and `seeds == 3` is checked first on the same line. A change to line 240 alone gives counts that do not add up to the 3 planned runs, and `PlanCounts` refuses them inside `summarize`. The loop's review named one change that it read as reaching this assertion, on the `counts=` argument of `kpi.py`, line 259 (`counts=counts.model_copy(update={"valid": 2})`): read, not run.
  - **The invalid-seed test's check of its own input row** (line 596). It runs before `summarize`, so no copy of `kpi.py` can reach it. It guards the test's input, not the summary.
  - **Assertions behind an earlier one.** pytest stops a test at its first failed assertion, so blocks 38-11a to 38-11f show 28 of the new tests' 53 assertion lines. Of the other 25, one is line 596. The other 24 compare one more KPI, plan or condition in the same way as a line that is shown: 20 statistics lines and 4 worst-case lines. By their expected values, each of the 20 is false under m3 (every expected maximum is above its median), and each of the 4 under m7 (the two conditions' medians differ in each). No block shows that, because under those copies the test stops at an earlier line.

**The copies ran against `test_kpi.py` only,** not the summary's other two test files.

### Measured, not pinned

Three behaviours were measured through `summarize` in a scratch script (block 38-12). No committed test asserts any of them, and nothing here decides them.

1. **The bound of "cannot tell apart", with values written in decimal.** M4 design §5.2 lists a pair "when the gap between medians is not larger than the wider spread".
   - **(a) Waiting 0.1, 0.2 and 0.3 s against 0.4 s in every seed.** As written, the gap is 0.2 and the wider spread is 0.2, so the design lists the pair. The summary has medians 0.2 and 0.4, spreads `0.19999999999999998` and `0.0`, and gap `0.2`. The pair is **not listed**.
   - **(b) Median duration 300.1, 300.2 and 300.3 s against 300.4 s in every seed.** The same shape. The summary has medians 300.2 and 300.4, spreads `0.19999999999998863` and `0.0`, and gap `0.19999999999998863`. The pair is **listed**.
2. **A statistic exactly on a half of the second decimal.** M4 design §5.2 says: "Floats are rounded as M2 rounds tables (two decimals), and plans and conditions are sorted." (`.kiro/specs/m4-study-runner/design.md`, line 224). M2 rounds with Python's `round(number, decimals)` (`sim/simkit/outputs/normalize.py`, line 46), and `kpi.py`, line 227, makes the same call with two decimals (`round(x, ROUND)`; `ROUND = 2` on line 27), so both results below are that method's. Neither result is pinned by a committed test: the rounding test's inputs avoid a half (`test_kpi.py`, line 467). Both medians print as a half before rounding, and they go opposite ways:
   - two seeds with 10.01 and 10.02: `10.015` before rounding, 10.02 in the summary (up);
   - two seeds with 410.01 and 410.02: `410.015` before rounding, 410.01 in the summary (down).
3. **Two conditions with the same median.** Headway 4's waiting has median 66.0 under `dry` and under `storm`. The worst case is 66.0 under `dry`, the first of the two in the summary's sorted order. No design sentence was found that says which condition a tie names.

### Reported, not fixed

- **Finding: a pair exactly on the bound is listed or not, depending on the size of its values** (measurement 1). Case (a) departs from M4 design §5.2: the gap equals the wider spread as written, and the pair is not listed. Case (b), the same shape at another size, is listed. The cause is that `kpi.py` (lines 288 and 289) subtracts and compares binary floating-point numbers, and 0.3 − 0.1 is not exactly 0.2 there. Whole numbers are exact, so the bound cases and the zero case above are not affected. Nothing under `sumo_summary` was changed, and no committed test asserts either result. What to do about it is for a later ticket.
- **Question, not decided here: what `seeds` means beside a delivery KPI.** The seed-without-a-value test pins what the code does today, as the ticket asks: `seeds` is 3, and each delivery statistic rests on 2 runs.
  - **The design:** "`seeds` is the number of valid runs whose statistics count" (M4 design §7.3; `.kiro/specs/m4-study-runner/design.md`, line 407). `sim/simkit/summary.py`, line 92, says the same.
  - **`extra_delay_s` has a count for the runs it leaves out:** `no_baseline`. The delivery KPIs have no such field, so `summary.json` does not say how many runs a delivery statistic rests on.
  - **Why it matters:** a valid run in which no lorry entered the network is the insertion backlog of AGENTS §9. Its lorries are absent from `tripinfo`, the run is left out of the delivery statistics with no sign of it, and the plan looks better.
  - **Not decided:** what `seeds` should mean is Ahmad's. The test was not changed, and nothing here proposes an answer.
- The new cases showed nothing else to be wrong.

### What the new cases still do not cover

This list holds what is known so far; it does not claim to be complete.
- **The query itself.** The rows are built by hand, as `workflows/sql/kpi.sql` can return them by reading it. No test runs the query, so `approx_percentile` and the NULL rules are not exercised.
- **The handler.** `test_handler.py` passes no delivery value through `summarize`'s caller, so no test reads a `summary.json` that holds delivery statistics.
- **Measurements 1 to 3 above,** on purpose.
- **"Cannot tell apart" on a delivery KPI under two conditions.** The bound cases and the zero case have one condition. The two-condition case (worst case) asserts nothing about `cannot_tell_apart`.
- **Late runs that carry delivery values,** more than two delivery plans, and studies with lane closures.
- **A delivery run with some of its lorries in `tripinfo` and some still waiting.** The query still gives it values; no new case has such a row.
- **What the loop's review added** is under "After the loop's review" in this section.

### Review inside Kiro: what it found

`kiro-reviewer` and Kiro's orchestrator read the first round's result against the ticket, M4's design and `kpi.py`. The reviewer checked every expected number by hand and found none wrong. Everything else they found is fixed in the second round.

**Gaps in the tests**
1. **The bound cases never gave the first plan the wider spread.** In all three, headway 6's spread was the wider one on every delivery KPI. So a summary that looks at the second plan's spread only (m24) passed all 39 test ids (block 38-7a). `bound[mirrored]` now fails under it, and m25, the first plan's spread only, fails bound[below] and bound[equal] (block 38-10).
2. **No case gave a delivery KPI the value 0.** The query can return 0: lorries that never stop have a median `waiting_time` of 0. Three one-line changes that take 0 for a missing value (m26, m27 and m28) each passed all 39 test ids (block 38-7b). The zero test now fails under each of them, at a different assertion for each (block 38-11f).
3. **`seeds == 3` in the statistics test failed under none of the 21 copies,** and this report did not say so. m22 now stops there (line 454, block 38-11e).
4. **The counts of the invalid-seed test were listed as not shown to fail.** m23 now stops at them (line 606, block 38-11e).

**Corrections to this report and to docs/60**
- **Where the copies come from.** The first version said the ticket's brief named m1 to m16. It names m1 to m10.
- **The `seeds` question** moved from "What the new cases still do not cover" to "Reported, not fixed", with the design line and AGENTS §9.
- **"The only assertion" on the delivery KPIs** was not the only one: line 160 also asserts a null median. "What was untested" now names both.
- **One uncovered area was missing:** "cannot tell apart" on a delivery KPI under two conditions.
- **"Not shown to fail on their own"** now gives the reason for each entry, and counts the assertion lines that no block shows.
- **docs/60:**
  - the text of `build_docs60.py` is shown (block 38-15);
  - the stop lines (block 38-11) are the driver's own output. The first version was a `grep` over files that exist only in the scratch folder;
  - every run on the final file was repeated after the last change to `test_kpi.py` (block 38-16).

### After the loop's review (28 Dec 2026)

Blocks 38-17 to 38-28 are in the docs/60 section "Ticket #38, after the loop's review (28 Dec 2026)". The date is block 38-17's.

**What was corrected.** Line numbers are this report's, except the last.
- **Line 35:** the sentence on ticket #38 called the new cases' delivery values "real". They are invented test values.
- **Line 202:** it pointed to the review inside Kiro as the "last part of this section". With this sub-section added, that review is the part before the last, and the line now names it by its heading. This correction was made after blocks 38-27 and 38-28 ran (docs/60, the note under block 38-28).
- **Line 270:** it placed m5's stop "before the test's own assertions". The test's check of its own input row (`test_kpi.py`, line 596) comes before `summarize` and passes.
- **Line 272:** it said "No one-line change reaches it", which is more than the two reasons given there show.
- **Line 285:** it quoted the design's sentence on rounding short, as "two decimals". The sentence is now quoted whole, with the code it points to.
- **Line 294:** it cited line 408 of M4's `design.md` for the sentence on `seeds`. The sentence is on line 407.
- **docs/60, line 1982:** the sentence that said `git status --short` was empty before the run of block 38-1 is removed, because no block shows that status. A note under block 38-15 records the removal.

**Three behaviours that `test_kpi.py` does not pin** (blocks 38-24 to 38-26). The loop's review found three one-line changes to `kpi.py` under which all 41 test ids of `test_kpi.py` pass. Each was run again after the review, on a copy of the package inside a container, against `test_kpi.py` only. Ticket #87 adds a case for each.
- **`kpi.py`, line 257:** `if r.kpi[name] is not None]` becomes `if r.kpi[name] is not None and not r.no_baseline]`. A valid run with no valid baseline is then left out of every KPI, not only of the extra delay. Result: 41 passed (block 38-24). It bears on R6.5, "its other KPIs still count" (`.kiro/specs/m4-study-runner/requirements.md`, line 98), and on M4 design §5.2 and §12 (`design.md` in the same folder, lines 206 and 543).
- **`kpi.py`, line 289:** `abs(sa.median - sb.median)` becomes `sb.median - sa.median`. The gap between two plans' medians then keeps its sign. Result: 41 passed (block 38-25). It bears on M4 design §5.2, "the gap between medians is not larger than the wider spread" (`design.md`, line 219).
- **`kpi.py`, line 232:** `median=_round(statistics.median(values))` becomes `median=statistics.median([_round(v) for v in values])`. Each run's value is then rounded, and their median is not. Result: 41 passed (block 38-26). It bears on M4 design §5.2, "Floats are rounded as M2 rounds tables (two decimals)" (`design.md`, line 224).

**Named by the review, read and not run.** Ticket #87 has them too.
- **`kpi.py`, line 258:** `if len(values) > 1 else` in place of `if values else`. A statistic that rests on one run would then be null.
- **`kpi.py`, line 251:** the delivery KPIs given "not computed until M5b" where the line gives `no valid run`. `test_kpi.py`, line 365, asserts `no valid run` on `extra_delay_s`.

**A row whose `valid` does not fit its backlog** (named by the review; `test_kpi.py` stays as it is; ticket #87). The row of a run without delivery values has 3 vehicles waiting (`test_kpi.py`, lines 398 to 402 and 423) beside `valid` "true" and `vehicles_inserted` "113" (`conftest.py`, lines 74 and 84), a pairing that line 373 of `test_kpi.py` already had. By `sim/simkit/gate.py`, lines 14, 24 and 30, such a run's backlog share is 3 / (113 + 3), above the 0.02 that the fixture record lists as the threshold (`lambdas/summary/tests/fixtures/golden-w1-seed1.record.json`), so its record would say invalid, and the query takes `valid` from the record (`workflows/sql/kpi.sql`, line 7).

**Where the open points went**
- The finding under "Reported, not fixed", a pair exactly on the bound compared in binary floating point, is ticket #86.
- The question about `seeds` is part of ticket #85, which is parked for Ahmad.

**The head moved**
- The runs of blocks 38-1 to 38-16 were on commit `0ad1b89` (block 38-16). The branch head is now `c19e29a` (block 38-20).
- Ten files differ between the two commits: `.kiro/agents/kiro-orchestrator.json` and nine under `ops/aiops/` (block 38-21).
- The ticket's two verification commands were run again on `c19e29a`: 60 passed (block 38-22), and 30, 60 and 45 passed (block 38-23).

## Ticket #86: "cannot tell apart" on the bound, whatever the size of the values (30 Dec 2026)

Done in the AIOps loop on the agent host, by Kiro. A pair of plans is on the bound when the gap between its two medians equals the wider spread, as the statistics are printed. The evidence is in `docs/60-evidence/aiops-m5b-fix-2.md`, entries E1 to E21. Every value in the new cases is an invented test value, not a traffic figure.

### What changed and why

`_cannot_tell_apart` (`lambdas/summary/sumo_summary/kpi.py`) now takes the gap between the medians and the two spreads in decimal, from each statistic's `repr`: the handler writes `summary.json` with `json.dumps` (`lambdas/summary/sumo_summary/handler.py`, line 144), and `json.dumps` printed each of the 1,205 distinct statistics of the second probe's grid as its `repr`. In floats, as the head compared them, a pair on the bound was listed at one size of value and not at another: 0.3 − 0.1 comes out as `0.19999999999999998`, below the `0.2` of 0.4 − 0.2, while 300.3 − 300.1 and 300.4 − 300.2 both come out as `0.19999999999998863` (the first probe below; M5b's docs/60, block 38-12, has the same figures). M4's rule, "not larger" (OQ-6), is unchanged, and the change closes the finding under "Reported, not fixed" in the section for ticket #38 (line 292).

```
was, line 288:  spread = max(sa.max - sa.min, sb.max - sb.min)
was, line 289:  if abs(sa.median - sb.median) <= spread:
is, line 277:   return Decimal(repr(x))    # the new helper _printed(x), lines 275 to 277; its import is line 10
is, line 296:   stats.append((p.plan_id, _printed(s.median), _printed(s.max) - _printed(s.min)))
is, line 299:   if abs(median_a - median_b) <= max(spread_a, spread_b):
```

### The new cases

Sixteen test ids of one test, `test_the_gap_and_the_wider_spread_are_compared_as_the_statistics_are_printed` (`lambdas/summary/tests/test_kpi.py`: its cases from line 683, the function on lines 792 to 813, its comment from line 630 and its helper `_bound_rows` on line 667). The summary's package had 60 tests (E1) and has 76 (E5 in the control copy, E18 in the worktree), and no line that `test_kpi.py` had is changed (E20). A row of the table is one input on each KPI it names, and an id reads `<KPI> <input>: <verdict>`. "Waiting" is `delivery_waiting_s`, "median duration" is `delivery_median_duration_s` and "extra delay" is `extra_delay_s`. Headway 4's three seeds stand before "against" and headway 6's after.

| Input, as the ids have it | KPIs | As printed | The head's `kpi.py` (E3) | The code as it ends (E5, E18) | Fails under |
| --- | --- | --- | --- | --- | --- |
| `0.1, 0.2, 0.3 against 0.4` | waiting, extra delay | gap 0.2, wider spread 0.2: listed | not listed (first probe): both ids fail | listed: both ids pass | the head (E3), c1 (E7), c3 (E11), c4 (E13) |
| `0.4 against 0.1, 0.2, 0.3 (plans swapped)` | waiting, extra delay | gap 0.2, wider spread 0.2: listed | not listed (first probe): both ids fail | listed: both ids pass | the head (E3), c1 (E7), c3 (E11), c4 (E13) |
| `300.1, 300.2, 300.3 against 300.4` | median duration, extra delay | gap 0.2, wider spread 0.2: listed | listed: both ids pass | listed: both ids pass | c1 (E7), c3 (E11), c4 (E13) |
| `300.4 against 300.1, 300.2, 300.3 (plans swapped)` | median duration, extra delay | gap 0.2, wider spread 0.2: listed | listed: both ids pass | listed: both ids pass | c1 (E7), c3 (E11), c4 (E13) |
| `0.1, 0.2, 0.3 against 0.41` | waiting, extra delay | gap 0.21, wider spread 0.2: not listed | not listed: both ids pass | not listed: both ids pass | c2 (E9) |
| `300.1, 300.2, 300.3 against 300.41` | median duration, extra delay | gap 0.21, wider spread 0.2: not listed | not listed: both ids pass | not listed: both ids pass | c2 (E9) |
| `0.1, 0.2, 0.3 against 0.39` | waiting, extra delay | gap 0.19, wider spread 0.2: listed | listed: both ids pass | listed: both ids pass | c3 (E11), c4 (E13) |
| `-0.3, -0.2, -0.1 against -0.4` | extra delay | gap 0.2, wider spread 0.2: listed | not listed (first probe): the id fails | listed: the id passes | the head (E3), c1 (E7), c3 (E11), c4 (E13) |
| `-0.41 against -0.3, -0.2, -0.1 (plans swapped)` | extra delay | gap 0.21, wider spread 0.2: not listed | not listed: the id passes | not listed: the id passes | c2 (E9) |

- **Five ids fail on the head's `kpi.py` and eleven pass** (E3: `5 failed, 71 passed`, in a copy of the head's tree with the tests as they end; E2 shows the hashes). E3 names the five ids; that the head did not list their pairs is the first probe's reading. The eleven pass because the head gave those inputs the verdict as printed, and each of them fails under a changed copy below.
- **What a case asserts:** both plans' median, minimum and maximum as literals (lines 800 and 801), the verdict under its own KPI (line 805 or 808), and for a listed pair whether the plan it names first has the higher median, as a literal (line 813). The literal is True for five ids, the four listed ones with the plans swapped and `-0.3, -0.2, -0.1 against -0.4`, and False for the other six. Those five are the ids in which headway 4 has the higher median, so every listed pair names headway 4's plan first. An extra delay is given as a delivery run's background delay less its baseline's 100.0.

### The changed copies of `kpi.py` (S3)

Five copies of the tree, outside the repository, each run with its own `lambdas/checks.sh`. Each of c1 to c4 differs from the worktree's `kpi.py` in the one line that its `diff` entry shows. The older tests have the short names of the section for ticket #38.
- **c0, unchanged, the control:** its `kpi.py` and `test_kpi.py` have the worktree's hashes (E4), and the result is `76 passed` (E5).
- **c1, line 299, `<` where `<=` is** (E6): `10 failed, 66 passed` (E7), the nine new ids on the bound and the older `bound[equal]`.
- **c2, line 299, `+ Decimal("0.01")` added to the wider spread** (E8): `5 failed, 71 passed` (E9), the five new ids that expect "not listed".
- **c3, line 299, `min(` where `max(` is** (E10): `15 failed, 61 passed` (E11), the eleven new ids that expect "listed" and four older tests: `bound[below]`, `bound[equal]`, `bound[mirrored]` and the zero test.
- **c4, line 300, `plans=[b, a]` where `plans=[a, b]` is** (E12): `11 failed, 65 passed` (E13), the eleven new ids that expect "listed" and no older test.

### Measured: two scratch probes, not entries

- **The head, before the change** (scratch probe, not an entry; Python 3.12.16; through `kpi.summarize` on a copy of the head's tree, with the row values of the new cases). Where an input was given on two KPIs, both gave the same statistics, spread, gap and verdict. 0.1, 0.2, 0.3 against 0.4 in either order, and −0.3, −0.2, −0.1 against −0.4: line 288's spread `0.19999999999999998`, line 289's gap `0.2`, not listed. 300.1, 300.2, 300.3 against 300.4 in either order: spread and gap both `0.19999999999998863`, listed. The gap against 0.41 was `0.20999999999999996` and against 300.41 `0.21000000000003638`, both not listed; against 0.39 it was `0.19`, listed. −0.41 against −0.3, −0.2, −0.1 was not listed with the plans either way round. Every listed pair named headway 4's plan first.
- **Where the new comparison holds** (scratch probe, not an entry; Python 3.12.16; the changed `_cannot_tell_apart` and the head's, each called on the same two plans). The grid: every gap and every wider spread from 0.00 to 1.00 in hundredths; one plan from b to b + spread, with b at 0, 300 and 899 and its median at its minimum, in the middle (rounded down to a hundredth) or at its maximum; the other plan one value in every seed, that median plus the gap; all of it again with every value negated, and with the plan that has the spread first and second in the pair. Each statistic is `_round(hundredths / 100)`. Of 367,236 pairs the changed code differs from exact arithmetic on the statistics' `repr` in 0. The head differs in 404, every one on the bound and every one a pair that exact arithmetic lists and the head does not: 212 with the median in the middle, 192 with it at the maximum, none with it at the minimum. Beyond the grid, a plan with median and maximum B and minimum 0.01 beside a plan at 0.0 in every seed is above the bound (gap B, wider spread B − 0.01): the changed code did not list it for any B tried up to 1e26 and listed it at 1e27, 1e29 and 1e300, and the head did not list it up to 1e14 and listed it from 1e15 on.

### For Ahmad to confirm

- **The form of the comparison, and where it holds.** OQ-6 (`.kiro/specs/m4-study-runner/requirements.md`, line 184) says "not larger" and not in which arithmetic. Kiro chose decimal arithmetic on each statistic's `repr`, that is on the statistics rounded to two decimals, which the head compared too, in `decimal`'s default context, with no tolerance and no number of its own. It gave the exact answer on the whole grid and, beyond it, up to a statistic of 1e26 (the second probe). By reasoning, not a run: that context keeps 28 significant digits, so a difference is exact while it needs no more.
- **A statistic that is not finite.** In the second probe a pair with a NaN statistic, and a pair with a plan whose minimum and maximum are both infinite, raise `decimal.InvalidOperation` in the changed code, where the head returned a verdict. By reading, not a run, no KPI row carries one: M2 stores a NaN as null (`sim/simkit/outputs/normalize.py`, lines 38 and 39); a run hashes each table it writes with `allow_nan=False`, which refuses an infinite value, before it writes its record (`sim/simkit/outputs/rowhash.py`, line 25; `sim/simkit/cli.py`, line 182); and the query makes no such value of its own, since it sums, counts and takes percentiles and maxima, with no division (`workflows/sql/kpi.sql`).
- **The brief added the two cases below zero** (the table's last two rows); the ticket has none. An extra delay has no floor (`kpi.py`, line 216): a delivery run whose background delay is under its baseline's has one below zero.
- **Kiro's choices in the tests.** Waiting carries the inputs near 0 and median duration those near 300, as measurement 1 of the section for ticket #38 had them (block 38-12; E14 names the two KPIs). In each case that expects "not listed", headway 4's plan, which a listed pair names first, has the lower median, so `-0.41` stands on headway 4. By reasoning, not a run: with the other layout such a case would also fail under a gap that keeps its sign (`median_b - median_a`), and that change is ticket #87's to pin (line 347).
- **Noted, not reopened.** The full spec reads the other way on the bound ("When that spread is wider than the gap between two variants", `docs/20-specs/full-spec.md`, line 159). M4's merged answer is "not larger", and this ticket follows it.

### SUMO options, verification and two corrected pointers

- **SUMO options: none.** By the diff, only `_cannot_tell_apart`, its new helper and one import changed, so the summary can differ from before only in `cannot_tell_apart`. On the second probe's grid the changed code and the head differ in 404 of 367,236 pairs, every one on the bound and every one now listed. Beyond the grid they differ in the two places named above: the B tried from 1e15 to 1e26, and a statistic that is not finite.
- **Verification on the code as it ends (S4):** E15 (`HEAD` and `origin/main` are both `deba315dad070cdc5824e9d1de0b4bda145789fc`), E16 (`git status`: this report, `kpi.py` and `test_kpi.py` changed and the evidence file untracked, no other line), E17 (`git diff --check`, no output), E18 (`bash lambdas/checks.sh lambdas/summary`: `76 passed`), E19 (the same for `lambdas/expand lambdas/summary cli`: `30 passed`, `76 passed`, `45 passed`), E20 (`git diff --numstat`: `kpi.py` 20 added and 10 taken out, `test_kpi.py` 186 added and none taken out, this report 2 taken out), E21 (block 38-12's script again, unchanged: both of its H1 inputs are listed; E14 was its trial).
- **Two pointers by position, corrected.** This section comes after the one for ticket #38, so two sentences that placed their target "at the end of this report" no longer name a position. Line 35: `under "Ticket #38: the summary tested with real delivery KPI values" at the end of this report` is now `under "Ticket #38: the summary tested with real delivery KPI values"`. Line 309: `is under "After the loop's review" at the end of this report` is now `is under "After the loop's review" in this section`. No other line above this section changed.

## Ticket #87: summary behaviours that no test pinned (30 Dec 2026)

Done in the AIOps loop on the agent host, by Kiro. Tests only: `lambdas/summary/tests/test_kpi.py` gains eight test ids, in six test functions, after its line 813 (lines 816 to 1019: one comment block from line 816, the first test on line 855). No line that the file had is changed (E45), and nothing under `lambdas/summary/sumo_summary/` (E42). The evidence is in `docs/60-evidence/aiops-m5b-fix-2.md`, entries E22 to E45. Every value in the new cases is an invented test value, not a traffic figure.

### The behaviours, their cases and the changed copies that fail them

A changed copy is a copy of the whole tree, outside the repository, run with its own `lambdas/checks.sh`. Its `kpi.py` differs from the worktree's in the one place that its `diff` entry shows. Line numbers of `kpi.py` are today's, and "design" is `.kiro/specs/m4-study-runner/design.md`.

| Behaviour | Rule | New test id | Changed copy | Entries |
| --- | --- | --- | --- | --- |
| A delivery run with no valid baseline counts in each delivery statistic, and is left out of the extra delay only | R6.5 (`requirements.md` of M4, line 98); design §5.2, line 206; §12, line 543 | `test_a_delivery_run_with_no_valid_baseline_counts_in_each_delivery_statistic_and_not_in_the_extra_delay` | m1, line 258: `and not r.no_baseline` added to the filter | E25, E26: `1 failed, 83 passed` |
| The gap is a distance: a pair well above the wider spread is told apart when the first plan has the higher median | design §5.2, line 219 | `test_a_gap_well_above_the_wider_spread_tells_two_plans_apart_whichever_has_the_higher_median[the first plan has the higher median]` | m2, line 299: `median_b - median_a` where `abs(median_a - median_b)` is | E27, E28: `1 failed, 83 passed` |
| The same, when the second plan has the higher median | design §5.2, line 219 | the same test, `[the second plan has the higher median]` | m3, line 299: `median_a - median_b` | E29, E30: `11 failed, 73 passed` |
| The median of two runs is the mean of the two values, rounded once | design §5.2, lines 219 and 224 | `test_the_median_of_two_runs_is_the_mean_rounded_once_and_not_the_mean_of_the_rounded_values` | m4, line 233: `median=statistics.median([_round(v) for v in values])` | E31, E32: `1 failed, 83 passed` |
| One valid run gives its value as the median, the minimum and the maximum | design §5.2, line 219; the case pins what the code does today | `test_one_valid_run_with_a_value_gives_that_value_as_the_median_the_minimum_and_the_maximum` | m5, line 259: `if len(values) > 1 else` where `if values else` is | E33, E34: `1 failed, 83 passed` |
| A delivery plan with no valid run gives `no valid run` as the reason on each delivery KPI | design §7.3, line 408; §5.2, line 221 | `test_a_delivery_plan_with_no_valid_run_gives_no_valid_run_as_the_reason_on_each_delivery_kpi` | m6, line 252: a delivery KPI gets `not computed until M5b` | E35, E36: `1 failed, 83 passed` |
| The gap is taken in decimal, as the spreads are: 0.5, 0.6, 0.7 against 0.8, in either order, is on the bound and listed | design §5.2, line 219, on the statistics as printed (the section for ticket #86) | `test_a_pair_on_the_bound_is_listed_where_the_gap_taken_in_floats_comes_out_above_the_wider_spread`, ids `[waiting 0.5, 0.6, 0.7 against 0.8]` and `[waiting 0.8 against 0.5, 0.6, 0.7 (plans swapped)]` | m7, lines 296 and 299: the gap taken in floats, `_printed(abs(median_a - median_b))` on medians kept as floats | E37, E38: `2 failed, 82 passed` |

- **The control.** c0 is unchanged: its `kpi.py` and `test_kpi.py` have the worktree's hashes (E23), and the result is `84 passed` (E24). The summary's package had 76 tests (E22) and has 84 (E24 in the control copy, E43 in the worktree).
- **Each new id fails under one copy,** the one of its row, and its `FAILED` line is in that copy's entry. Under m1, m2, m4, m5, m6 and m7 the `FAILED` lines name new ids only, so no older test fails under those six changes.
- **Under m3 ten older ids fail too** (E30): `test_plans_whose_gap_exceeds_the_wider_spread_can_be_told_apart`, the four ids of `test_delivery_plans_cannot_be_told_apart_while_the_gap_is_within_the_wider_spread`, and the five ids of ticket #86's test that expect "not listed". By reading the cases, each of the ten has the lower median on the first plan of a pair that it expects to be told apart; the new id for m2 has the higher median there.
- **What the cases assert.** Expected numbers are literals with their arithmetic beside them. The first case: (median, min, max) of the three delivery KPIs of headway 4's plan over its three valid runs, `counts.valid` 3 and `counts.no_baseline` 1, and the extra delay over the two runs with a baseline, (17.6, 13.4, 21.8). The run without a baseline holds the lowest median duration, the highest p90 duration and the middle waiting, so leaving it out moves each median, one minimum and one maximum (E26 shows the median duration come out as 429.5 where the case expects 412). The two cases on the direction of the gap assert the order of the two delivery plans in the summary before the verdict (line 915), with a message that says why.

### Left out, for ticket #85

Ahmad's decision on ticket #85 (29 Dec 2026) has no spec and no code yet, so no new case asserts `lower_bound` or `worst_case`, and none has a valid run without a delivery value. Where a statistic rests on fewer runs than the plan has seeds, the other runs are invalid in their records and rows, or the study has two seeds, and every delivery run's row carries all three delivery KPIs and `delivery_trips` 3.

### The row that does not agree with its record stays as it is

This is the second way of the ticket's item 6. By reading the files, not a run:
- **The row.** A delivery run without a delivery value gets `vehicles_waiting` 3 (`test_kpi.py`, line 423; line 373 has the same pairing in an older test and keeps it). `kpi_row` gives it `vehicles_inserted` 113 and the record's `valid`, true (`conftest.py`, lines 74 and 84).
- **The record.** It is the golden run's. `record()` (`conftest.py`, lines 38 to 67) changes neither its `counts` (`inserted` 113, `waiting` 0) nor the gate's checks (`backlog_share`: value 0.0, passed, threshold 0.02).
- **Why line 423 is not changed.** The gate reads both numbers from the run's statistics (`sim/simkit/gate.py`, line 19), a record's `counts` come from the same statistics (`sim/simkit/record.py`, lines 86 to 88), and the row's two columns are the `stats` table's (`workflows/sql/kpi.sql`, lines 16, 17, 58 and 59). So the row and its record disagree in the waiting vehicles, 3 against 0, whatever `vehicles_inserted` is. On the row's numbers the backlog share is 3 / (113 + 3) = 0.0259, above 0.02. A `vehicles_inserted` of 148 or more would bring it below (3 / 151 = 0.0199; 147 is on the threshold, 3 / 150 = 0.02) and would then differ from `counts.inserted` 113. A record with 3 waiting needs a change to `conftest.py` or to an older test, which the ticket rules out.
- **Where it is written down.** The comment block of the new cases names the fields (`test_kpi.py`, lines 842 to 852). Line 354 of this report describes the row as it still is.

### For Ahmad to confirm

- **The brief added the two cases on the gap taken in decimal** (the table's last row); the ticket has none.
- **One valid run.** The case pins what the code does today. What the summary says beside a statistic that rests on fewer runs than the plan has seeds is ticket #85's.
- **Kiro's choices in the tests,** which the ticket does not settle:
  - the invalid baseline is seed 2's; the statistics are asserted on headway 4's plan, and on headway 6's only `counts.no_baseline`;
  - the two cases on the direction of the gap are on `delivery_waiting_s`, built with ticket #86's `_bound_rows`: medians 64 and 22, spreads 7 and 4, gap 42. The order of the two delivery plans is asserted as the list of their headways, `[4.0, 6.0]`, not as plan ids, so a change to how plan ids are made that keeps the order does not fail the case;
  - the case on rounding gets its even number of runs from a study of two seeds (`spec(seeds=2)`), not from an invalid seed, and asserts all three delivery KPIs;
  - the cases on one valid run and on no valid run also assert `seeds` and `counts`, and the second asserts that headway 6's plan keeps its waiting statistics.

### SUMO options, verification, line numbers and one corrected pointer

- **SUMO options: none.** No code of the summary changed (E42).
- **Verification on the code as it ends (S3):** E39 (`HEAD` is `38fc5834c28b62c292c38d40f5ce6a18f7ca2c79` and `origin/main` is `2480dd815ff47ad5fb8d855386b3c9e79a08091e`), E40 (`git status`: this report, the evidence file and `test_kpi.py` changed, no other line), E41 (`git diff --check`, no output), E42 (`git diff --stat` of `lambdas/summary/sumo_summary` and `conftest.py`, no output), E43 (`bash lambdas/checks.sh lambdas/summary`: `84 passed`), E44 (the same for `lambdas/expand lambdas/summary cli`: `30 passed`, `84 passed`, `45 passed`), E45 (`git diff --numstat`: `test_kpi.py` 206 added and none taken out, this report 1 taken out, the evidence file none taken out).
- **Line numbers of `kpi.py` in the section for ticket #38.** That section cites `kpi.py` by its line numbers before ticket #86. By reading that ticket's diff (`git diff deba315 73b5d60 -- lambdas/summary/sumo_summary/kpi.py`: 20 lines added, 10 taken out), a line it cites between 10 and 273 is one higher today (`ROUND = 2` was line 27 and is line 28: `from decimal import Decimal` is the new line 10), and `_cannot_tell_apart`, lines 274 to 291 then, is lines 280 to 301 today. No line of that section is changed.
- **One pointer by position, corrected.** Line 142 pointed into M5b's old evidence file (`docs/60-evidence/m5b-personas-deliveries.md`) by position, and three sections now follow the one it meant. `(evidence, last section)` is now `(evidence, "Extra: M4's post-merge check (check_golden_m4.sh), with the w2 worlds in the store")`. No other line above this section changed.
