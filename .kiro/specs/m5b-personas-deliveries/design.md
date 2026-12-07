# M5b Personas and deliveries: design

Stage 40 (plan, part 1). This design implements the requirements (R…), decisions (D1–D17) and open questions (OQ-1–OQ-21) in `requirements.md`.

SUMO 1.28.0 behaviour marked *(measured)* was checked in the pinned image during the spec review (7 Dec 2026). Task 1 repeats each check as a committed golden test, and the build stops on any difference.

## 1. Overview

```
sim study start <spec.yaml> [--scenarios DIR]          (M4's CLI, extended; DIR defaults to simcli.config.repo_root()/scenarios)
  1. validate and expand the spec, as today (M4)
  2. collect and gate the libraries it names (§4); refuse a failed gate or a missing file; warn on a missing closure
  3. warn about the lorry ban and about departures not due (§6.1, §7); never refuse for them
  4. upload spec.yaml (M4), then studies/<id>/libraries/<kind>/<id>.yaml once each, then libraries/manifest.json
  5. start the execution (M4)

expand Lambda: reads the manifest and fleets, logs ban warnings (§7)

each session run (M2's assemble; hook call sites unchanged)
  bundles.fetch       network and world checks (M2), then the study's libraries (§4)
  hooks.cut           world routes (M2; M4b later)
  hooks.deliveries    deliveries.rou.xml (§6)
  hooks.personas      personas.add.xml (§5)
  hooks.closures      closures.add.xml (§9)
  hooks.condition     condition.add.xml (§8)
  scenario.check      types defined once and reachable; closures and closed edges against route-file vehicles (§5.4, §8, §9)
  run record          + RunRecord.scenario (§10)
```

## 2. Files

```
sim/simkit/scenario/
  __init__.py       imports nothing (keeps the light modules light, D1)
  models.py         pydantic: Number, PersonaLibrary, Fleet, Condition, ClosureFile, OriginFile, Defaults   (light)
  library.py        load and gate, shared by every kind; the approval lock (§3.1)                     (light)
  transfer.py       manifest, CLI upload, run fetch (§4)                                                (light)
  schedule.py       departures (§6.1)                                                                   (light)
  ban.py            §7; the ban regions list is a constant here                                         (light)
  defaults.py       read SUMO's defaults in the image (TraCI imported lazily); `python -m simkit.scenario.defaults --out FILE`
  netread.py        streaming reads of a network file: lane speeds, permissions, connections (as M3's graph.py)
  personas.py       §5
  deliveries.py     §6
  conditions.py     §8
  closures.py       §9
  check.py          §5.4, and §8's and §9's route-file checks
  data/sumo-1.28-defaults.yaml        packaged with simkit, so it is in the image (D4)
sim/simkit/hooks.py        four bodies replaced; RunContext gains `session_net: Path | None` (set after session_network) and
                           `report: ScenarioReport` (a mutable collector the hooks fill, §10)
sim/simkit/assemble.py     calls scenario.check after the hooks; Assembled gains `scenario: ScenarioInfo | None`
sim/simkit/bundles.py      Inputs gains `libraries: Libraries | None = None`; fetched after the network and world checks
sim/simkit/models.py       + RunRecord.scenario (optional, §10)
sim/simkit/record.py       + writes it
sim/simkit/schema_export.py + five library schemas; run-record schema regenerated
sim/pyproject.toml         package data: simkit/scenario/data/*.yaml
cli/simcli/study.py        start: steps 2-4
cli/simcli/__main__.py     --scenarios on `sim study start`
lambdas/expand/sumo_expand/handler.py    + ban warnings in its log
lambdas/summary/sumo_summary/kpi.py      deliveries_due calls simkit.scenario.schedule (D8)
infra/lib/workflow-stack.ts             the expand role may read studies/*/libraries/*
infra/test/workflow.test.ts             its pinned list of readable keys
scenarios/libraries.lock               "<kind>/<id> <sha256>" for every approved file (R1.4)
scenarios/personas/kl-mix-v0.yaml       template (OQ-2-OQ-4, OQ-17)
scenarios/fleets/concrete-mixer-v0.yaml template (OQ-6)
scenarios/conditions/{afternoon-storm-v0,flash-flood-closure-v0,monsoon-continuous-rain-v0}.yaml   templates (OQ-9-OQ-11)
scenarios/closures/README.md            no site yet (OQ-1)
scenarios/origins/klang-valley.yaml     no origin yet (OQ-1)
scenarios/schema/{persona-library,fleet,condition,closures,origins}.schema.json
scenarios/studies/golden-m5b.yaml       the post-merge golden study (R7.3)
scenarios/studies/example-site01-night.yaml   library names versioned (M5b-P6)
sim/tests/fixtures/scenario/            invented libraries: unit fixtures (synthetic fixture) and golden ones (golden fixture)
sim/tests/golden/src/, sim/tools/build_golden.py   + the w2 worlds' source and build (§11)
sim/tests/golden/worlds/{w2-dry,w2-storm}/
sim/tools/{golden_store.sh,check_bundles.py}, sim/tests/conftest.py   + the w2 worlds; check_bundles loads the golden persona file
infra/scripts/upload-golden-inputs.sh   + the w2 worlds (Ahmad runs it)
```

## 3. Library files

### 3.1 Common shape, the gate and the lock

Every library file has:

```yaml
id: kl-mix-v0                      # = file name; ends -v<N> (closures and origins: the site or region, R1.1)
approval: {by: null, date: null}   # you set both when you approve this version
sources:
  - {id: schrader2023, citation: "Schrader, Al Abdraboh & Bittle (2023). SUMO Conference Proceedings, 4", url: "https://doi.org/10.52825/scp.v4i.214", where: "results"}
```

- **A number** is `{value: <x>, source: <sources id> | assumption}`, or the string `TODO(calibration)`.
  - A fleet's mass and registered weight may also be `unknown` (D16).
  - `sumo-1.28-defaults` is a built-in source id for a value equal to the packaged defaults (§3.2).
- **Times** (`HH:MM`) and edge lists are numbers too: each carries a source.
- **The gate** returns every reason it fails, as M5a's trip-model gate does:
  - **approval:** `approval.by` and `approval.date` are set;
  - **fixture approvers:**
    - `synthetic fixture` is refused unless `SIMKIT_ALLOW_SYNTHETIC_LIBRARIES=1`;
    - `golden fixture` is refused unless the study's region is `golden` (D15);
  - **no `TODO(calibration)`** remains;
  - **sources:** every `source` is an id in `sources` (with a non-empty citation, url and where), `assumption`, or `sumo-1.28-defaults` with an equal value;
  - **kind rules:** the rules of each kind below hold, and the model validates.
- **The lock** (`scenarios/libraries.lock`, R1.4) lists `<kind>/<id> <sha256>` for every approved file under `scenarios/`. A host test fails when:
  - an approved file is missing from the lock;
  - a file's bytes differ from its line;
  - a line names no file.

  Approving a version therefore means setting `approval` and adding its line, in one reviewed PR. Fixture files are not locked.

### 3.2 SUMO's defaults (D4)

`python -m simkit.scenario.defaults --out <file>` runs in the image, writing to a mounted folder (the image's site-packages are read-only to its user). It imports TraCI from `$SUMO_HOME/tools` *(measured: `import traci` fails by default; from SUMO's tools it reports SUMO 1.28.0)*. For `passenger`, `motorcycle`, `truck`, `trailer`, `bus` and `delivery` it records:
- **Through `traci.vehicletype`** (on a type defined by `vClass` only): `tau`, `minGap`, `speedFactor`, `speedDev`, `minGapLat`, `accel`, `decel`, `length`, `width`, `mass`, `maxSpeed`, and also `impatience`, which M4b's MESO worlds use.
- **From a running vehicle:**
  - `lcAssertive`, through `traci.vehicle.getParameter`;
  - `lcPushy`, with `--lateral-resolution` set, because it is a sublane-model parameter.
- **From SUMO's documentation:** `jmIgnoreFoeProb` (0) and `jmDriveAfterRedTime` (−1). They cannot be read when unset *(measured)*. The file labels each value `read` or `documented`.

Its output is committed as `simkit/scenario/data/sumo-1.28-defaults.yaml`, with the SUMO version. A golden test re-reads every `read` value in the image and fails on any difference.

### 3.3 Persona library (`scenarios/personas/<id>.yaml`)

```yaml
id: kl-mix-v0
approval: {by: null, date: null}
calibrated: false                         # v0 results are uncalibrated (R2.7)
defaults: sumo-1.28
sources: [...]
styles:                                   # cars only (FS › How: "cars by style"); FS's five names (OQ-4)
  careful:      {share: TODO(calibration), shift: {tau: {factor: TODO(calibration)}, minGap: {factor: TODO(calibration)},
                                                   speedFactor: {factor: TODO(calibration)}, lcAssertive: {factor: TODO(calibration)}}}
  risky:        {share: TODO(calibration), shift: {tau: {factor: TODO(calibration)}, speedFactor: {factor: TODO(calibration)},
                                                   lcAssertive: {factor: TODO(calibration)}, lcPushy: {set: TODO(calibration)},
                                                   jmIgnoreFoeProb: {set: TODO(calibration)}}}
  angry:        {share: TODO(calibration), shift: {}}      # no shift without a cited source (R2.4)
  anxious:      {share: TODO(calibration), shift: {}}
  dissociative: {share: TODO(calibration), shift: {}}
classes:                                  # one type each (R2.1)
  motorcycle: {shift: {minGapLat: {set: TODO(calibration)}}}
  truck: {shift: {}}
  trailer: {shift: {}}
  bus: {shift: {}}
urgency: null                             # OQ-5
```

**Shifts**
- A shift is `{factor: <number>}` (the default times the factor) or `{set: <number>}` (replaces the default).
- Only FS's eight parameters may be shifted (R2.2).
- `factor` is refused where the default is ≤ 0: `lcPushy`, `jmIgnoreFoeProb`, `jmDriveAfterRedTime`.

**FS's directions** (gate rules):
- careful: `tau` and `minGap` factors ≥ 1; `speedFactor` and `lcAssertive` factors ≤ 1;
- risky: `tau` factor ≤ 1; `speedFactor` and `lcAssertive` factors ≥ 1; `lcPushy` and `jmIgnoreFoeProb` ≥ their defaults;
- nothing else, and no rule on risky `minGap`;
- angry, anxious and dissociative may shift only with a published source, not `assumption` (R2.4).

**Other gate rules**
- Style shares sum to 1 within 1e-9. A share of 0 is allowed: SUMO never draws it *(measured)*.
- No `tau` may fall below `schedule.STEP_S` (1 s, SUMO's default step, which M2 never changes; OQ-17). With the passenger default `tau` of 1.0, risky `tau` therefore stays at its default until OQ-17 is answered.
- `urgency` must be null in v0.

### 3.4 Fleet (`scenarios/fleets/<id>.yaml`)

```yaml
id: concrete-mixer-v0
approval: {by: null, date: null}
sources: [...]
vclass: truck                                              # OQ-7
length_m: {value: 7.1, source: sumo-1.28-defaults}         # each equal to the packaged default for vclass
width_m:  {value: 2.4, source: sumo-1.28-defaults}
accel:    {value: 1.3, source: sumo-1.28-defaults}
decel:    {value: 4.0, source: sumo-1.28-defaults}
mass_kg:  TODO(calibration)                                # laden mass, SUMO's mass; or unknown (D16)
gvw_kg:   TODO(calibration)                                # registered gross vehicle weight (BDM), for the ban; or unknown
```

The values shown are the measured SUMO 1.28 `truck` defaults. The tool writes them, and the gate checks each against the packaged file.

### 3.5 Condition (`scenarios/conditions/<id>.yaml`)

```yaml
id: monsoon-continuous-rain-v0
approval: {by: null, date: null}
sources:
  - {id: beijing-rain, citation: "Influence of rainfall on traffic flow characteristics of urban expressways in Beijing (Springer, s13177-018-0162-x)", url: "…", where: "free-flow speed and capacity by intensity"}
changes:
  - {kind: lane_speed_factor, window: whole_run, factor: TODO(calibration)}               # OQ-9
  - {kind: vtype_factors, window: whole_run,
     factors: {tau: TODO(calibration), minGap: TODO(calibration), accel: TODO(calibration), decel: TODO(calibration)}}
```

**Windows**
- A window is `whole_run`, or `{start, end}` in `HH:MM` Malaysia time, each with a source.
- It maps to SUMO seconds with the study window's midnight rule (`timewin`) and is clipped to the run's `[begin, end)`.
- A window that misses the run changes nothing, and the run record says so (§10).

**Kinds**
- `lane_speed_factor`: a factor in (0, 1].
- `vtype_factors`:
  - its parameters are `tau`, `minGap`, `accel` and `decel` (FS: "longer gaps and gentler acceleration");
  - only with `window: whole_run` (D6);
  - each factor ≥ 1 for `tau` and `minGap`, ≤ 1 for `accel` and `decel`.
- `closed_edges`: `{network_version, edges: [...], window}` (D10).

**The first library** (R5.3; all `TODO(calibration)` where OQ-9 and OQ-11 are open):
- `afternoon-storm-v0`: one `lane_speed_factor` in a window;
- `monsoon-continuous-rain-v0`: the file above;
- `flash-flood-closure-v0`: one `closed_edges`, with no edges.

`dry` needs no file (M2 D10).

### 3.6 Closures and origins

```yaml
# scenarios/closures/<site>.yaml
id: <site>
approval: {...}
sources: [...]
closures:
  - {id: kerb-lane-gate-north, approaches: [north.a1], source: assumption}      # OQ-12
```

```yaml
# scenarios/origins/<region>.yaml
id: klang-valley
approval: {...}
sources: [...]
network_version: null                    # the network these edge ids belong to (D10)
origins: []                              # OQ-1; e.g. {id: batching-plant-a, edge: <edge id>, pos_m: {value: 10, source: assumption}}
```

## 4. Getting libraries to runs (D3; R6)

**Keys** (M5b-P1):

```
studies/<study_id>/libraries/manifest.json             {"<kind>/<id>": "<sha256>", ...}; sorted keys
studies/<study_id>/libraries/<kind>/<id>.yaml          the file, byte for byte
```

**The CLI** (`sim study start`, after M4's validation):
1. **Collect names:**
   - the persona library, if any;
   - each delivery's fleet;
   - each condition but `dry`;
   - if `closures` is non-empty, the site's closure file;
   - if `deliveries` is non-empty, the region's origin file.
2. **Load and gate** each from `--scenarios` (default: `simcli.config.repo_root()` + `/scenarios`). A missing file or a failed gate refuses the study, except a missing closure file or closure id, which is a warning (R5.6).
3. **Check what the files can check:**
   - every delivery's origin is in the origin file;
   - the origin file's `network_version` equals the study's;
   - every delivery's gate has exactly one approach in the site's `gates.json` (OQ-18). The CLI reads that file from S3 with the user's credentials, as it reads the bucket today.
4. **Print** the ban warnings and not-due warnings (§6.1, §7).
5. **Upload** each file with `IfNoneMatch="*"`, as M4 uploads the spec: the same bytes already there are fine; other bytes refuse the start (R6.2). The manifest goes last, and only when at least one library is collected. No library, no manifest: every M4 golden study.

**The run** (`bundles.fetch`):
- **When:** after M2's network and world checks, so M2's existing errors keep their codes.
- **Fetch:** it reads the manifest if the variant needs a persona library, fleet, condition or origin file:
  - a missing manifest or key exits 3;
  - a SHA-256 mismatch exits 2;
  - the files are loaded with the same gate.
- **Closures:** the run also reads the manifest when a closure is enabled, and fetches the site's closure file and the study's fleets from it, for their classes (§9). For an enabled closure, a missing manifest, file or id exits 2 in the closures hook (R5.6), never 3. So M4's redrive and Spot checks still exit 2, and a unit test pins that `golden-gate-lane` is defined nowhere.
- **Where the files land:** `Inputs.libraries` carries the loaded files to the hooks.

**The expand Lambda** reads the manifest and the fleets to log ban warnings (§7). Its IAM gains `s3:GetObject` on `studies/*/libraries/*` (`workflow-stack.ts`, with its test). Expansion is otherwise unchanged (M4 OQ-22).

## 5. Personas (R2)

### 5.1 Generation

`personas.write(library, defaults, factors, path)` writes `personas.add.xml`, declaring its XSD (M2's `assemble.XSI`/`SCHEMA`):
- **Car types:** one `<vType id="persona.passenger.<style>" vClass="passenger" …>` per style.
- **Other classes:** one `<vType id="persona.<vclass>" vClass="<vclass>" …>` each.
- **Parameters:** every type writes every parameter of §3.2 explicitly, computed as the default, then the shift, then the whole-run `factors` of the condition (§8). The `lc*` and `jm*` parameters go where SUMO's vType XSD puts them.
- **Speed factors:** a session keeps each background vehicle's drawn `speedFactor` from its world (R2.5): the world writes it with `--vehroute-output.speedfactor` (M4b; OQ-20), and the w2 golden worlds do too (§11).
- **The world mix:** `<vTypeDistribution id="persona.passenger.mix" vTypes="…" probabilities="…"/>` *(measured: this form loads, and the draw is reproducible with the same seed)*.
- **Output form:** values rounded to 6 decimals; types and attributes in a fixed sorted order; no timestamp. Equal inputs give equal bytes.

### 5.2 Vehicles and their types (R2.5)

- **Worlds** (M4b) type background cars `persona.passenger.mix`, or a member type once M5a's styles exist; other classes get `persona.<vclass>`. SUMO draws each car's member, and the world's route output records the member id *(measured)*.
- **Sessions** load those member ids. A session route file that names `persona.passenger.mix` is refused by the check (§5.4). SUMO's draw shares one random stream with every other per-vehicle draw, so a variant's deliveries would change its background's personas *(measured: 2 added trips changed 18 of 40 members)*.
- **A null style** (M5a OQ-6) never reaches M5b: M4b draws from the mix.

### 5.3 Bias guard (R2.3)

- `personas.write` takes the library, the defaults and the condition's factors only: no population table, no person attribute, no vehicle class beyond the type it writes.
- A test inspects its signature and its single call site, as M5a's style draw does.
- The gate allows one style-share table only (R2.3).

### 5.4 The type check (R2.6, R5.4)

`check.types(route_files, additional_files, factors)` streams the files before SUMO starts:
- **Defined once:** every type defined in any loaded file, used or not, must be defined exactly once, and every type named by a vehicle must be defined. Otherwise the run exits 2, listing up to 20 ids. SUMO would exit 1 on either *(measured)*.
- **No distributions in sessions:** a distribution id named by a vehicle exits 2.
- **Reach of the factors:** when the condition has `vtype_factors`, every vehicle's type must be a `persona.*` or `delivery.*` type. A vehicle with no `type` uses SUMO's `DEFAULT_VEHTYPE` and is out of reach. Otherwise the run exits 2, naming the types the factors cannot reach (R5.4).

## 6. Deliveries (R3)

### 6.1 Schedule (D8)

`schedule.STEP_S = 1`: SUMO's default step length, which M2 never changes. It is the one constant `kpi.deliveries_due` also uses, in place of its own `DEFAULT_STEP_S`.

`schedule.departures(delivery, window) -> list[int]` returns, for k = 0…count−1, the value `t0 + k × headway_min × 60`, rounded up to the next multiple of `STEP_S` *(measured: SUMO inserts a fractional departure at the next step and books the fraction as `departDelay`)*:
- `t0` = `hhmm_to_seconds(first_departure)`, plus 86,400 when the window crosses midnight and `first_departure` is before its start (M4 OQ-28 (a));
- the arithmetic is in `Decimal`, built as `Decimal(str(headway_min))`, so 0.1 minute is exactly 6 s.

`schedule.due(departures, begin, end)` keeps `begin` ≤ t ≤ `end` − step, M4's rule *(measured: 9.5 with begin 10 is dropped silently; 99.5 with end 100 is never inserted)*.

`kpi.deliveries_due` calls both functions. A test shows M4's counts are unchanged on its fixtures, and the CLI warns for every swept combination with a departure not due.

### 6.2 Routes and permissions

- **Origin:** the origin file's `edge`, with `departPos` = `pos_m`. The run exits 2 if the file's `network_version` differs from the run's (D10).
- **Gate:** the single approach whose `gate` equals the delivery's gate (OQ-18). The trip's:
  - `from` is the origin edge;
  - `via` is the approach's edges but the last;
  - `to` is the last approach edge;
  - `arrivalPos` is the approach's `end_pos`.

  It has no `arrivalLane` (D17).
- **Permissions:** `netread` streams the session network once for the origin edge and the approach lanes. If no lane of the origin edge allows the fleet's class, or a lane in the approach's lane sequence (`gates.json`) does not, the run exits 2, naming it (R3.4). Other lanes of an approach edge, such as a bus lane, do not matter.
  - The check never loads the whole network into sumolib's object model, which a region network would overrun in a 4 GB task (M3 `checks/graph.py`).
  - No path at all ends in SUMO's own error *(measured: "has no valid route", exit 1)*, which M2 maps.

### 6.3 The file

`deliveries.rou.xml`, declaring its XSD:
- **Types:** one `<vType id="delivery.<fleet>" vClass=… length width accel decel tau minGap mass>` per fleet. `tau` and `minGap` are the class defaults. The condition's whole-run factors apply to `tau`, `minGap`, `accel` and `decel`, as on persona types (§5.4 counts these types as reached). When `mass_kg` is `unknown`, `mass` is omitted, so SUMO's default stays and the run record says so.
- **Trips:** only the due departures, sorted by time, then by id. Ids are `delivery.<fleet>.<i>-<n>` *(measured: dots and hyphens are valid)*, with `departLane="best" departSpeed="0"` (D17).
- **Counts:** the planned and due counts per delivery go to the run record.

## 7. The lorry-ban warning (R4)

`ban.warnings(spec, fleets) -> list[Warning]`:
- **Regions:** `BAN_REGIONS = ("klang-valley",)`, a constant in `ban.py` (the Lambda images carry only `sim/simkit`).
- **Windows:** `[06:30, 09:30)` and `[16:30, 19:30)` Malaysia time, as SUMO seconds on the study's day and on the next morning (a window past midnight reaches into it).
- **Which deliveries:** every swept combination of `first_departure` and `headway_min`, for each fleet whose `gvw_kg` is over 7,500 or `unknown`. Departures come from `schedule.departures` before the due filter.
- **Each warning names:**
  - the fleet, gate, first departure and headway;
  - the registered weight, or "not known: may be over 7.5 t";
  - the departures inside a ban window;
  - "departure times only; the ban's area and time on the road are not checked (OQ-8)".
- **Where it shows:**
  - the CLI prints each warning before uploading;
  - the expand Lambda logs one line per warning and adds `ban_warnings: <n>` to its `expanded` line.

  Neither refuses.

## 8. Conditions (R5)

`conditions.write(condition, session_net, window, path)` writes `condition.add.xml`, declaring its XSD:

- **`lane_speed_factor`:**
  - `netread` groups the session network's non-internal lanes by their speed limit.
  - Each group gets one `<variableSpeedSign id="cond.vss.<n>" lanes="…">` with two steps: at the window's start, `speed` = the group's limit × factor; at its end, `speed` = the group's limit *(measured: one sign sets one speed for all its lanes; `speed="-1"` resets every lane to the first lane's limit, so an explicit limit per group is required; 19,600 lanes in one sign load in 3 s)*.
  - A window starting at or before `begin` applies from `begin` *(measured)*.
- **`closed_edges`:**
  - One `<rerouter id="cond.closed" edges="…">` holds `<interval begin end>` with `<closingReroute id="<edge>"/>` (soft, OQ-11). Its `edges` are every edge with a connection into a closed edge *(measured: `edges` is required at run time; a soft closing reroutes only vehicles that pass a rerouter edge in the interval)*.
  - The world under the same condition has already routed around the closure (M4b).
  - `check.closed_edges` counts the route-file vehicles whose route includes a closed edge and whose departure is before the window's end, and the run record holds the count.
  - An edge missing from the network, or a file whose `network_version` differs from the run's, exits 2.
- **`vtype_factors`:** none here. `personas.write` and the fleet types apply them, so no type is defined twice. §5.4 checks their reach.
- **Log line:** the hook logs the window in SUMO seconds, the groups and lanes changed, and the edges closed, as counts.

## 9. Closures (R5.5, R5.6)

`closures.write(closure_file, enabled_ids, gates, fleet_classes, session_net, path)` writes `closures.add.xml`, declaring its XSD:
- **The classes:** `fleet_classes` are the classes of every fleet the study names (from its manifest), the same for every run of the study, baselines included (D9).
- **One rerouter per enabled closure:** `<rerouter id="closure.<id>" edges="<the approach edges>">` with `<interval begin end>` over the run, holding `<closingLaneReroute id="<edge>_0" …/>` for each approach edge.
  - With fleets, it carries `allow="<fleet classes>"`; with none, it carries neither attribute, which closes the lane to every class.
  - An empty `allow` is never written.
  - *(Measured: the lane closes for the interval, and permissions change for every vehicle, whatever the rerouter's `edges`. `allow="truck"` lets every truck through; `allow=""` leaves the lane open with no warning.)*
- **Refusals:**
  - An approach edge with one lane is refused, exit 2 (D9).
  - An undefined closure id is refused, exit 2 (R5.6).
- **Cut connections** *(measured: a fixed route through a connection that only uses the closed lane fails the run, exit 1; so does a vehicle departing on the closed lane)*. `check.closures` finds, on each closed edge:
  - the incoming edges whose every connection enters lane 0;
  - the outgoing edges reached only from lane 0, such as a left turn from the kerb lane.

  If any route-file vehicle's route uses such a pair, or a vehicle departs on the closed lane (`departLane="0"`), the run exits 2, naming it (OQ-12).

## 10. Run record, context and labels (R2.7, R6.2)

**New fields**, each with a default, so M2's call sites and earlier records stay valid:
- `RunContext.session_net: Path | None`: set by `assemble` after `hooks.session_network`, so the hooks see the session's network, not the region's. This matters once M4b cuts a sub-network.
- `Inputs.libraries: Libraries | None = None`.
- `Assembled.scenario: ScenarioInfo | None = None`.

- `RunContext.report: ScenarioReport`: a mutable collector inside the frozen context. The hooks record their counts in it: planned and due departures, the clipped window, crossings, and fleets of unknown mass. `assemble` turns it into `Assembled.scenario` after the checks.

`RunRecord.scenario: ScenarioInfo | None = None`. It is None when the run loaded no library and enabled no closure (every M4 golden run).

```
ScenarioInfo:
  libraries: dict[str, Sha256]          # "<kind>/<id>" -> sha256, as in the manifest
  generated: dict[str, Sha256]          # personas.add.xml, deliveries.rou.xml, condition.add.xml, closures.add.xml
  calibrated: bool                      # false while any loaded library says calibrated: false
  condition_window_s: list[int] | None  # after clipping; null when the condition changed nothing in this run
  deliveries_planned: int               # all departures of the run's deliveries
  deliveries_due: int                   # those written (§6.1)
  closed_edge_crossings: int | None     # §8
  sublane_params_active: bool           # false while lateral_resolution_m is null: minGapLat and lcPushy are inert (OQ-16)
  fleet_mass_unknown: list[str]         # fleets whose SUMO mass stayed the default (D16)
```

- **Schemas:** `run-record.schema.json` is regenerated. The Glue `runs` table is built from it at synth (M1 `glue-table.ts`), so the merge changes that table. Task 8 runs the infra tests and `ci-local.sh`, and the PR says so.
- **Ids:** `variant_id` does not change, because no `RunInput` field is added.

## 11. Golden fixtures (R7.2, R7.3)

**Invented libraries** in `sim/tests/fixtures/scenario/`, all approved by `golden fixture` (D15), each with invented values and a README:
- persona library `golden-mix-v0`: five styles with invented shares. Careful and risky have invented shifts in FS's directions, with risky `tau` at its default (OQ-17). Angry, anxious and dissociative have no shift (R2.4);
- fleet `golden-mixer-v0`: class `truck`, invented size and weights, `gvw_kg` over 7,500;
- condition `golden-storm-v0`: a speed factor from 22:05 to 22:10, inside the golden window 22:00–22:15;
- origins `golden`: edge `WC`, on network `v1`;
- closures: none, because every golden edge has one lane (D9).

**Worlds** `w2-dry` and `w2-storm`:
- **source:** `sim/tests/golden/src/w2.rou.xml`, `w1`'s demand with its background flows typed `persona.passenger.mix` (w1's inline types removed). The golden network and flows are unchanged.
- **build:** `sim/tools/build_golden.py`, extended. It runs SUMO in the image over that demand, with the persona file `personas.write` makes from `golden-mix-v0`. It writes `--vehroute-output` with `--vehroute-output.exit-times` and `--vehroute-output.speedfactor`, sorts by departure, strips the header comment, and gzips it as M2's worlds are. So the worlds record drawn member ids and speed factors (R2.5). The two worlds differ only in their manifest's condition;
- manifests carry conditions `dry` and `golden-storm-v0`;
- `check_bundles.py` loads the golden persona file for them, and `golden_store.sh` and `conftest.py` copy them.

**Golden test** (`sim/tests/golden/test_m5b.py`, in the image), on M2's golden store with the libraries placed as the CLI would place them. For each condition it runs one delivery variant (3 × `golden-mixer-v0` from 22:01, 2-minute headway, gate `east`) and its baseline. It asserts:
- the runs complete;
- `tripinfo` holds the persona member types;
- every due delivery appears as a `delivery.golden-mixer-v0` row (R7.2);
- the baselines hold no delivery;
- the storm run's speeds on its lanes drop inside 22:05–22:10.

It prints the persona mix per condition.

**`scenarios/studies/golden-m5b.yaml`** runs the same after merge, started with `--scenarios sim/tests/fixtures/scenario`.

## 12. Silent failures that apply here (AGENTS §9)

| Silent failure | Guard |
| --- | --- |
| A delivery departing before `begin` or too late to insert disappears with no warning | Only due departures are written; planned and due counts go to the run record; the CLI warns (§6.1) |
| Background personas change between a variant and its baseline | Sessions load member types only (§5.2, §5.4) |
| A route file naming an undefined or twice-defined type | The type check (§5.4) |
| A "rain" run that leaves world-typed vehicles dry | The factors' reach is checked (§5.4) |
| A condition window that misses the run | The clipped window is in the run record; the golden test asserts the speed drop |
| A speed sign resetting lanes to the wrong limit | One sign per original limit, explicit restore (§8) |
| A soft flood closure that cut vehicles drive through | Crossings counted in the run record (§8); the world routes around it (M4b) |
| A closure id or condition that matches nothing, so the run is a baseline | Unknown ids exit 2 |
| A closure with an empty `allow`, which leaves the lane open | Never written: no fleets, no attribute (§9) |
| A baseline whose closure lets different vehicles through than its variants' | The fleets' classes are taken study-wide (D9) |
| A generated file with a misspelt attribute, loaded with exit 0 | Every generated file declares its XSD |
| SUMO defaults that change with a release | Re-read in the image by a golden test (§3.2) |
| An approved library edited in place | The lock test (§3.1) |
| A delivery type without the `delivery.` prefix, counted as background | Ids are generated (D5); the golden test checks `tripinfo` |
| `minGapLat` and `lcPushy` written but inert | `sublane_params_active` in the run record |

## 13. Failure handling

| Failure | Where | Exit / effect |
| --- | --- | --- |
| A named persona, fleet, condition or origin file missing, or its gate failing | `sim study start` | refused before upload, every reason listed |
| A gate with several approaches; an origin not in the file; another network version | `sim study start` | refused |
| A closure file or id missing | start: warning; run: closures hook | run exits 2 (R5.6) |
| The libraries manifest or a needed key missing | run (after M2's checks) | exit 3 |
| A library's bytes differ from the manifest | run | exit 2 |
| Another network version in an origin or condition file | run | exit 2 |
| A delivery's class not allowed on its origin or approach | run | exit 2, naming the edge |
| A type undefined, defined twice, a distribution in a session, or out of the factors' reach | run | exit 2 |
| A one-lane closure; a closure cutting a connection on a vehicle's route, or closing the lane a vehicle departs on | run | exit 2 |
| No path for a delivery; a generated file SUMO rejects | run | SUMO's error, mapped by M2 (exit 4), with the log tail |
| A lorry-ban match; a departure not due | start (and expand, for the ban) | warning only |

## 14. Testing

| Level | Where | What |
| --- | --- | --- |
| Unit | CI host | **Gate and lock:**<br>- each gate rule, one failing case each, including a shift against FS's direction, `assumption` on a shift for angry, anxious or dissociative, `factor` on a zero default, `tau` below the step, shares not summing to 1, `vtype_factors` with a window, and both fixture approvers;<br>- the lock: a file edited after approval, a missing line, a stale line.<br>**Personas:** generated files byte-identical across runs; XSD declared; the bias guard (signature and single call site); per-parameter order (default, shift, factor).<br>**Schedule and ban:**<br>- departures across midnight and with a fractional headway (rounded up; 0.1 minute is exactly 6 s), equal to M4's counts on its fixtures;<br>- the due filter at `begin` and `end`;<br>- the ban windows on both days, weights under, over and `unknown`, and the "not checked" note.<br>**Deliveries:** origin and approach permissions on M3's fixture network, naming the edge; another `network_version`; the file's order and ids.<br>**Conditions:** speed signs grouped by limit with explicit restore; a window across midnight, clipped, and one that misses the run.<br>**Closures and the type check:**<br>- the one-lane refusal;<br>- an incoming side road and an outgoing kerb-lane turn on a vehicle's route; a vehicle departing on the closed lane;<br>- the study-wide classes (a baseline closes what its variants close); no fleets, no `allow`;<br>- undefined types and types defined twice (used or not); a distribution in a session; factors out of reach, including a vehicle with no `type`.<br>**Transfer:** the manifest, once-only uploads (same bytes accepted, other bytes refused), fetch with a tampered file and with a missing key; the CLI refusing, warning and printing; `golden-gate-lane` defined nowhere; an enabled undefined closure exits 2 with no manifest.<br>**Light imports:** `simkit.scenario.{models,library,transfer,schedule,ban}` and `simkit.bundles` import with pyarrow, sumolib and TraCI blocked.<br>**Updated:** `test_hooks.py`, `test_assemble.py`'s refusals and `test_bundles.py` become library cases; every other M2 and M4 test unchanged; variant-id vectors unchanged. |
| Lambda, CLI, infra | `lambdas/checks.sh`, `ci-local.sh` | The expand log's ban lines and count; `deliveries_due` unchanged; the CLI's start; the expand role's readable keys; the Glue `runs` table from the new schema |
| Golden | Image (`pytest -m golden`) | **Task 1:** every *(measured)* behaviour above. The defaults re-read. The two-condition runs of §11. |
| Post-merge | AWS (Ahmad) | Upload the w2 worlds; start `golden-m5b` with `--scenarios sim/tests/fixtures/scenario`; query `tripinfo` by `vtype` per condition in Athena (D11); `check_golden_m4.sh` still passes |
