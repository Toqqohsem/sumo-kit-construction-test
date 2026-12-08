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
6. **`lambdas/summary/tests/test_kpi.py` is unchanged.** Task 4 lists it; M4's existing tests already pin the due counts on M4's fixtures, and they pass unchanged with the shared schedule, which is the check the task asks for.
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

- **M4's post-merge check still passes.** `golden_store.sh` now lays out the w2 worlds too; `sim/tools/check_golden_m4.sh` was run on the final code (evidence, last section).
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
