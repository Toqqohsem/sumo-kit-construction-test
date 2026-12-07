# M5b Personas and deliveries: requirements

Stage 30 (scoped spec). Written from:
- the approved full spec (doc rev 113, 3 Dec 2026);
- `AGENTS.md` and both steering files;
- the research doc the full spec cites (*Driver personas: research sources*, 3 Dec 2026);
- the merged code of M2, M3 and M4, and M5a's build branch (`build/m5a-population`, not yet merged);
- SUMO 1.28.0 behaviour measured in the pinned image during the spec review (7 Dec 2026). Task 1 repeats those checks as committed tests.

"FS › X" cites a full-spec section by name.

**Delivers** (FS › Building it with Kiro agents, M5b row): the persona mapping table v0, the delivery scheduler, the lorry-ban warning, the scenario-conditions library, and baselines per condition.

**Done when** (same row): the golden study shows the persona mix under two conditions; the ban warning has a test.

**What can be built now, and what cannot.** M5b's machinery needs no new data:
- persona vehicle types;
- delivery schedules and trips;
- the ban warning;
- conditions and lane closures in SUMO;
- getting all of these to each run.

Most of its numbers have no published source yet:
- how far each driving style moves each SUMO parameter;
- the style shares;
- the fleets' sizes, masses and registered weights;
- how rain maps onto gaps and acceleration;
- the storm's hours;
- the edges a flood closes.

The research doc found "no study … that maps MDSI styles to microsimulation parameters". AGENTS §8 forbids inventing such numbers. So every library file is gated, as M5a gates its trip model:
- it holds `TODO(calibration)` where no source exists;
- it is used only after you approve it, with every number citing a source or labelled `assumption` (D2).

The done-when is proven on M2's golden network with invented libraries (D13). The Klang Valley libraries wait for the open questions.

EARS forms: ubiquitous ("The … shall…"), event ("When…"), unwanted behaviour ("If…, then…"), optional feature ("Where…").

## Depends on

- **M2's code** (merged):
  - **the hooks** `personas`, `deliveries`, `closures` and `condition` (`sim/simkit/hooks.py`): M5b replaces their bodies and keeps their call sites in `assemble.py` (M2 design §4.5);
  - **`RunInput`**: `personas: Name | None`, `deliveries: list[DeliveryRun]`, `closures: list[ClosureRun]`, `scenario.condition: Name = "dry"`. M5b adds no field to it, so no `variant_id` changes;
  - **helpers**: `simkit.rng.for_purpose` and `simkit.timewin`. The time base is seconds since 00:00 Malaysia time, past 86,400 after midnight (M2 OQ-15);
  - **route-file rules**: a hook's route file must be sorted by departure, or the run exits 5. An unsorted world file exits 2 before SUMO starts. SUMO drops a departure before `begin` without a warning (M2 docs/50). SUMO validates only files that declare their XSD (M2 deviation 7).
- **M3's code** (merged):
  - **the network bundle**: `net.net.xml.gz` and `sites/<site>/gates.json`, holding `GateApproach{id, gate, lanes, pos, end_pos}`;
  - **OSM ids**: they survive only as each lane's `origId` parameter (`--output.original-names`), and edge ids change between builds (M3 D6). So M5b names edges of one pinned network version, never OSM ways (D10);
  - **the hand-over**: M3's "Not in this module" says "lane closures and flood-closed edges are M5b's. They reference edge and lane ids from a network version that M3 published".
- **M4's code** (merged):
  - **`StudySpec` and `expand()`**: they already add a no-delivery baseline for every condition, closure setting and seed (M4 R2.2);
  - **`sim study start`**: it validates and uploads `studies/<id>/spec.yaml` once;
  - **the expand Lambda and its IAM role** (`infra/lib/workflow-stack.ts`);
  - **`kpi.deliveries_due`**: counts a delivery as due when `begin` ≤ t ≤ `end` − step;
  - **the KPI query**: counts as deliveries the `tripinfo` rows whose `vtype` starts with `delivery.` (M4 P4, approved 4 Dec 2026);
  - **the post-merge redrive and Spot checks**: they rely on the undefined closure `golden-gate-lane` exiting 2 (M4 design §13 step 6; `sim/tools/check_golden_m4.py`).
- **M5a**: not needed to build or test M5b (D12). M4b later joins M5a's persons (style) and trips (purpose) to M5b's types.

## Used by

| Module | What it uses |
| --- | --- |
| M4b World layer | **Persona library:** the vehicle types and distributions for world demand. A world records each vehicle's drawn type.<br>**Condition library:** each world runs under one condition, and its `world_id` should hash the condition file's content (OQ-20). |
| M6 Viewer | Persona and delivery vehicle-type ids in clips and tables |
| M7 Render | The same hooks, in render mode |
| M8 Phase 2 | The library format, when calibration replaces `TODO(calibration)` with measured values |

## Not in this module

- **Assigning a persona to each world vehicle from the population tables** (M4b; FS › Scale: a cut vehicle "gets its full persona back"). M5b supplies the types; M4b writes them into world demand. M5a's styles are null until M5a OQ-6, so M4b draws from the distributions meanwhile.
- **Applying a condition inside a world** (M4b). That includes routing world traffic around a flood closure (FS › Scenario conditions: "traffic reroutes in the world").
- **Urgency per vehicle.** It needs trip purpose and time pressure (FS › Why), which wait for M5a's trip model and M4b. v0 generates no urgency variant (OQ-5).
- **Route familiarity**: stays null (M5a OQ-16). It is not in M5b's row.
- **Near-miss conflicts per persona** (SSM device: M2 OQ-16, M4 OQ-24). **Speeding per persona and road** (edgeData by vehicle type: a change to M2's outputs).
- **Incidents, rubbernecking and mall events.** They are not in the first library (sumo.md › Scenario conditions).
- **The golden site, its gates and the delivery origin** (CLAUDE.md, still open; OQ-1). **The turn into the site** (D7; OQ-21).

## Requirements

### R1 Libraries

- **R1.1** Persona libraries, fleets and conditions shall each be one YAML file under `scenarios/` (`personas/`, `fleets/`, `conditions/`), whose id ends in a version (`-v<N>`) and equals the file name. Closures shall be one file per site (`scenarios/closures/<site>.yaml`) and origins one file per region (`scenarios/origins/<region>.yaml`). Each kind has a pydantic model in `simkit` and a JSON Schema in `scenarios/schema/`. *sumo.md › Vehicles and personas ("generated from `scenarios/personas/<library>.yaml`"); › Scenario conditions; › Study spec ("one source of truth")*
- **R1.2** Every number, time and edge list in a library file shall carry a citation from the file's `sources`, or the label `assumption` with the file's approval. Where no source exists, the file shall hold `TODO(calibration)`. *AGENTS §8; sumo.md › Scenario conditions ("No source, no number"); › Vehicles and personas ("Never invent shares or values")*
- **R1.3** A library file shall be used only after its gate passes: an approver and a date are set, no `TODO(calibration)` remains, and every citation names an entry in `sources`. If the gate fails, then `sim study start` shall refuse the study with every reason listed. *FS › How: SUMO settings ("You sign off each version"); AGENTS §8*
- **R1.4** Once approved, a library file shall never change. A change is a new version (a new id and file), and a test shall fail if an approved file's bytes differ from its pinned SHA-256. *AGENTS §8 ("Inputs are immutable once versioned"); AGENTS §4*
- **R1.5** A file approved by `synthetic fixture` shall be refused unless `SIMKIT_ALLOW_SYNTHETIC_LIBRARIES=1` is set, and only tests set it. A file approved by `golden fixture` shall be accepted only in a study whose region is `golden` (D15). *M5a D5 (the same rule for its trip model); AGENTS §8*

### R2 Personas

- **R2.1** For a study that names a persona library, each run shall load a SUMO additional file holding:
  - for cars, one vehicle type per style, with id `persona.passenger.<style>`;
  - for each other vehicle class in sumo.md (`motorcycle`, `truck`, `trailer`, `bus`), one type, with id `persona.<vclass>`;
  - for worlds, a `vTypeDistribution` `persona.passenger.mix` whose probabilities are the style shares.

  *FS › How: SUMO settings ("cars by style; motorcycles … ; background lorries"); sumo.md › Vehicles and personas*
- **R2.2** Each persona type's parameters shall be SUMO 1.28's defaults for its vehicle class, as packaged with simkit (D4), moved by the style's shifts. Only FS's parameters may shift: `tau`, `minGap`, `speedFactor`, `lcAssertive`, `lcPushy`, `jmIgnoreFoeProb`, `jmDriveAfterRedTime`, `minGapLat`. *FS › How ("v0 is SUMO's defaults shifted per style"); sumo.md › Vehicles and personas*
- **R2.3** A vehicle's persona shall depend on its style alone. One style-share table shall serve every vehicle that has a style, unless a cited source gives shares per vehicle class. Income, job, age, vehicle class and trip purpose shall never set a style or its shares. Urgency (when a version adds it) shall shift parameters only within the bounds the library states, and only from inputs OQ-5 approves. *FS › Bias guard; FS › How ("Style sets the base; urgency shifts it within a bounded range"); AGENTS §8; M5a OQ-19 and M5a-P5 ("the question goes to M5b too")*
- **R2.4** Angry, anxious and dissociative shall carry no shift unless the shift cites a published source (not `assumption`). *FS › How ("…get directions in M5b only with a cited basis")*
- **R2.5** A session shall load the drawn member type and the drawn speed factor of every background vehicle, as the world recorded them, never a distribution id. SUMO draws both from a random stream shared with every other per-vehicle draw, so adding delivery vehicles would change the background's personas and speeds between a variant and its baseline. *Measured in SUMO 1.28: two added trips changed 18 of 40 members, and one added trip changed 7 of 10 speed factors (spec review; task 1 check 1). AGENTS §4: a baseline must differ only by the deliveries.*
- **R2.6** If a route file of the run names a vehicle type that no loaded file defines, or a type is defined twice, then the run shall exit 2, naming the types, before SUMO starts. *SUMO exits 1 on both (task 1); AGENTS §9*
- **R2.7** Every run that loaded a persona library shall record the library's id and SHA-256, and whether it is calibrated. A v0 library is uncalibrated. *FS › How ("every result is labelled uncalibrated"); research doc F (record every vType value)*

### R3 Deliveries

- **R3.1** A fleet file shall give one delivery fleet's:
  - vehicle class;
  - length, width and acceleration;
  - simulated mass;
  - registered gross vehicle weight, for the ban warning.

  Each value carries a citation, or the approved value `unknown` (D16). Its vehicle-type id is `delivery.<fleet>`. *sumo.md › Vehicles and personas ("Delivery fleets set length, width, mass and acceleration per fleet"); M4 P4*
- **R3.2** For each delivery of a run, the scheduler shall plan `count` departures, at `first_departure` plus k × `headway_min` (k from 0), each rounded up to the next whole simulation step. When the study window crosses midnight, a clock time before its start shall map past 86,400. It shall be the same function M4's `deliveries_due` uses. *FS › How a study runs; M4 design §5.2 and OQ-28 (a), (c); SUMO rounds a fractional departure up to the next step (task 1 check 2)*
- **R3.3** The run shall write only the departures due in its run (`begin` ≤ t ≤ `end` − step, as M4 counts them) and record how many it left out. `sim study start` shall warn when a swept combination leaves departures out. *M4 OQ-28 (b); M2 docs/50 (departures before `begin` dropped silently)*
- **R3.4** Each delivery vehicle shall travel from its origin edge, along its gate approach's edges, to the approach's end. If no lane of the origin edge allows the fleet's class, or a lane in the approach's lane sequence (`gates.json`) does not, then the run shall exit 2, naming it. SUMO's own routing error, when no path exists, ends the run as M2 maps SUMO errors. *FS › KPIs ("travel time from origin to gate"); M3 OQ-19 (service roads); task 1 check 5*
- **R3.5** The delivery route file shall be sorted by departure, with unique vehicle ids usable in SUMO, and shall declare its XSD. *M2 docs/50; M2 deviation 7*

### R4 The lorry-ban warning

- **R4.1** When a study in a region under the ban (the Klang Valley; OQ-8) schedules a delivery whose fleet's registered gross weight is over 7.5 t, or `unknown`, to depart in 06:30–09:30 or 16:30–19:30 Malaysia time, `sim study start` and the expand Lambda's log shall warn. The warning names the delivery, the weight (or "not known: may be over 7.5 t") and the departures in the window. It shall not refuse the study. *sumo.md › Study spec ("Warn (do not refuse)…"); FS › How a study runs, step 1; M4 OQ-18 (M5b owns it)*
- **R4.2** The warning shall say what it does not check: the ban's area and time on the road (OQ-8). *AGENTS §11 rule 6*

### R5 Conditions and closures

- **R5.1** Condition `dry` shall change nothing (M2 D10). Every other condition shall come from a condition file. *FS › Scenario conditions; M2 D10*
- **R5.2** A condition file shall describe its change as any of:
  - a factor on lane speed limits during a time window;
  - named edges of a pinned network version closed during a time window;
  - factors on vehicle-type parameters for the whole run (D6, OQ-10).

  Each change carries its window and citations. *FS › Scenario conditions (table); sumo.md › Scenario conditions*
- **R5.3** The first library shall hold `afternoon-storm-v0`, `flash-flood-closure-v0` and `monsoon-continuous-rain-v0`, beside `dry`. *sumo.md › Scenario conditions; FS › Open questions, row 12*
- **R5.4** If a condition's vehicle-type factors cannot reach every vehicle type the run's route files use, then the run shall exit 2, naming the types. Otherwise a "rain" run would be partly dry. *FS › Scenario conditions (rain: "for every vehicle type")*
- **R5.5** A closure file shall describe, per site, each lane closure a study can switch on by id. An enabled closure shall close its lanes for the run to every class but those of the study's fleets, in every run of the study, baselines included. Background vehicles of those classes pass too (OQ-12). *FS › Scenario conditions ("Lane closure: the existing `closures` in the study spec"); M3 "Not in this module"*
- **R5.6** If a run enables a closure that its site's closure file does not define, then the run shall exit 2, as M2 does today. *M2 R3.8; M4 OQ-22 and design §13 step 6*
- **R5.7** The expansion shall keep adding a no-delivery baseline for every condition, closure setting and seed, and the golden study shall show one per condition. *FS › Scenario conditions; M4 R2.2*

### R6 Getting libraries to runs

- **R6.1** When `sim study start` starts a study, it shall:
  - gate every library the study names;
  - refuse a failed gate, or a missing persona, fleet, condition or origin file;
  - warn about a missing closure;
  - upload each file once to the study's prefix, pinned by SHA-256.

  *AGENTS §4, §8; M4 R7.1*
- **R6.2** Each run shall read its libraries only from its study's prefix, check their SHA-256s, and record them. A library file changed under the same study shall be refused. *AGENTS §4, §8; M4 R7.2*

### R7 Tests and the golden study

- **R7.1** Unit tests shall cover:
  - each library gate rule;
  - persona generation;
  - the schedule and the ban warning;
  - deliveries;
  - conditions and closures;
  - the CLI's upload and the run's fetch.

  They shall run on the CI host. *AGENTS §7*
- **R7.2** A golden test in the image shall run M2's golden network under two conditions, with an invented persona library and an invented fleet. It shall show the persona mix (vehicles per persona type, per condition, from `tripinfo`), and every scheduled delivery as a `delivery.<fleet>` row. *FS › module table (M5b done-when); M4 design §5.2 (M5b confirms the count of deliveries due)*
- **R7.3** A golden study shall do the same in AWS after merge (Ahmad's post-merge check, D15). *FS › module table; M4 design §13*

## Decisions (please confirm)

| # | Decision | Why |
| --- | --- | --- |
| D1 | **M5b lives in simkit** (`sim/simkit/scenario/`). The CLI, M2's hooks and the expand Lambda call it. Its light modules import neither pyarrow, sumolib nor TraCI. No new dependency. | One package, CI coverage; the Lambda images carry simkit's light modules (M4 OQ-1). |
| D2 | **Libraries are gated like M5a's trip model:** your approval; a source or `assumption` for every value; `TODO(calibration)` where neither exists. | FS: "You sign off each version"; AGENTS §8. |
| D3 | **Libraries reach runs through the study's prefix** (`studies/<id>/libraries/`): the CLI uploads them with a SHA-256 manifest, and each run fetches and checks them. The expand role may read them. | The image is built from `sim/` and cannot hold `scenarios/`. A study's prefix pins one content per study, as the spec is pinned. It needs M5b-P1. |
| D4 | **SUMO 1.28's defaults are packaged with simkit** (`simkit/scenario/data/sumo-1.28-defaults.yaml`). A tool reads them through TraCI from SUMO's own tools folder (no new install). `jmIgnoreFoeProb` and `jmDriveAfterRedTime` cannot be read that way, so they come from SUMO's documentation and are labelled so. A golden test re-reads them in the image. | sumo.md: "v0 is SUMO defaults"; defaults shift silently between releases (AGENTS §11 rule 2). |
| D5 | **Ids:**<br>- persona types `persona.passenger.<style>` and `persona.<vclass>`;<br>- the world distribution `persona.passenger.mix`;<br>- delivery types `delivery.<fleet>` (P4);<br>- delivery vehicles `delivery.<fleet>.<i>-<n>` (i: the delivery's index in the run; n from 1). | P4 needs the prefix; persona ids group KPIs by persona (FS › What is recorded per vehicle). |
| D6 | **Rain enters a session as lowered speed limits** (variable speed signs, one per original limit) during its window. Vehicle-type factors apply only to a condition covering the whole run. | One SUMO speed sign sets one speed for all its lanes (measured). SUMO has no additional-file mechanism to change a type's parameters mid-run; that needs TraCI (OQ-10). |
| D7 | **Deliveries end at the gate.** Each is a `trip` from the origin edge, via the approach edges, arriving at the approach's `end_pos`. Consequence: a lorry leaves the simulation at the gate, so its turn into the site, and any dwell there, are not modelled (OQ-21). | `gates.json` has no edge past the gate (M3); FS's KPI is origin to gate. |
| D8 | **One schedule function** (`simkit.scenario.schedule`, light) serves the scheduler, the ban warning, the CLI's not-due warning and M4's `deliveries_due`. | They must agree (M4 design §5.2). |
| D9 | **Closures are per site and close lanes**: each named approach's kerb lane (`<edge>_0` on every approach edge), with SUMO's `closingLaneReroute`, to every class but the study's fleets' classes. The classes are taken study-wide, so a baseline closes exactly what its variants close. A study with no fleet closes the lane to every class. A closure that would close an edge's only lane is refused. An undefined closure id still exits 2. | The study holds closure ids only; M4's redrive check relies on an unknown id failing at run time. One-lane edges would close the road (measured on the golden network). An empty `allow` would leave the lane open with no warning (measured). |
| D10 | **Origins and flood-closed edges name edge ids of one pinned network version** (`network_version` in the file). A run on another version exits 2. | M3 keeps OSM ids only as lane `origId`s, edge ids change between builds (M3 D6), and runs have no OSM geometry. A resolver from OSM ways needs the extract (OQ-1, OQ-11). |
| D11 | **No summary schema change.** The persona mix is shown from `tripinfo` (golden test; an Athena query after merge). | It keeps M4's and M6's contract; OQ-15. |
| D12 | **M5b does not wait for M5a.** FS's module order says "M5b needs M5a"; M5b needs M5a only through M4b's persona assignment, which is not M5b's. | Nothing M5b builds reads a population table. |
| D13 | **The done-when is proven with invented libraries on M2's golden network.** The Klang Valley libraries hold `TODO(calibration)` until OQ-2 to OQ-12 are answered. | AGENTS §8: no invented numbers in real libraries. |
| D14 | **Library ids carry a version (`-v<N>`), and approved files are frozen** (R1.4). A run's output therefore depends only on inputs named by version and pinned by hash. | AGENTS §4 lists a run's inputs; library content becomes one of them (M5b-P5). |
| D15 | **`golden fixture`: a second fixture approver, valid only in a study whose region is `golden`.** `sim study start --scenarios sim/tests/fixtures/scenario` starts `golden-m5b` in AWS. | The post-merge golden study (R7.3) must run outside tests, but invented values must never reach a real region. |
| D16 | **`unknown` is an approved value, distinct from `TODO(calibration)`**, for a fleet's mass or registered weight. The ban warning then says "may be over 7.5 t". | Otherwise an unknown mass fails the gate and the warning never reaches anyone. |
| D17 | **Insertion attributes**: delivery trips depart with `departLane="best"` and `departSpeed="0"`, at `departPos` from the origin file. `arrivalLane` is not set. | Each affects results; a set `arrivalLane` would aim lorries at a lane a closure may close. |

## Open questions

| # | Question | Default until answered |
| --- | --- | --- |
| OQ-1 | **The golden site, its gates and the delivery origin** (CLAUDE.md, still open). | The golden study uses M2's golden network: origin edge `WC`, gate `east`. The Klang Valley origins file holds no origin. |
| OQ-2 | **How far each style moves each parameter.** FS gives directions only:<br>- careful: longer `tau`, larger `minGap`, lower `speedFactor` and `lcAssertive`;<br>- risky: shorter `tau`, higher `speedFactor`, `lcAssertive`, `lcPushy` and `jmIgnoreFoeProb`.<br>No study maps MDSI styles to SUMO parameters (research doc, Gaps). Set the sizes as `assumption` with your approval, or choose a source. | `kl-mix-v0` holds `TODO(calibration)` for every shift and fails its gate. |
| OQ-3 | **Style shares.** Nasaruddin et al. (2024) is the version to use for shares (research doc C), but only its abstract was read. Can you get the full text through APU? M5a's `driving_style_shares` (M5a OQ-6) should use the same table. | `TODO(calibration)`. |
| OQ-4 | **Which styles.** Karjanto et al. (2017) found four (careful, risky, anxious-dissociative, angry). FS lists five (M5a-P3). Kamaludin et al. (2025) saw careful, risky and dissociative in acceleration, but not angry or anxious. | FS's five names. Angry, anxious and dissociative carry no shift until a source is cited (R2.4). |
| OQ-5 | **Urgency.** How is it scored (deadline, pay per trip, fatigue; FS › Why), from which inputs, and how far may it shift each parameter? Purpose and pay model link to job (M5a OQ-19, M5a-P5), so each input needs a citation. | No urgency variant. |
| OQ-6 | **Fleets.** Which delivery fleets (concrete mixer, tipper, flatbed trailer…), and the published source for each one's length, width, laden mass, acceleration and registered gross weight? | `concrete-mixer-v0`: class `truck`, SUMO's `truck` defaults for size and acceleration, mass and registered weight `TODO(calibration)`. It fails its gate until filled (or set to `unknown`, D16). |
| OQ-7 | **Lorries on service roads** (M3 OQ-19). SUMO's typemap opens untagged `highway=service` roads to class `delivery`, not `truck`, and a `truck` route over one fails the whole run (measured). Should fleets use class `delivery`, should M3 overlay the typemap, or should nothing change? | Fleets keep class `truck`; such a run exits 2 (origin or approach) or fails in SUMO (path). |
| OQ-8 | **The ban's scope.** The DBKL ban covers the city centre, by registered gross weight. Which roads or area? Should a lorry on the road during the ban count, not only one departing in it? | Departure times only, against windows `[06:30, 09:30)` and `[16:30, 19:30)`, for every Klang Valley study. The warning says what it does not check. |
| OQ-9 | **Rain in numbers:**<br>- the storm's hours ("timing follows MET Malaysia patterns");<br>- one speed factor per condition (FS's basis gives a range: free-flow speed −3 to −7% by intensity, Beijing expressways);<br>- how the capacity drop (−7 to −17%) becomes gaps and acceleration. | `TODO(calibration)` for every value. The condition files cite the Beijing study as the candidate source. |
| OQ-10 | **Gaps and acceleration inside a rain window only.** That needs TraCI (a change to how M2 runs SUMO). | Vehicle-type factors only in a whole-run condition (`monsoon-continuous-rain-v0`); a storm window lowers speed limits only (D6). |
| OQ-11 | **Flood closures.** Which edges close, and when: rivers near the route at danger level (JPS InfoBanjir)? It depends on OQ-1. Also how they close in a session: SUMO's soft closing reroutes only vehicles passing a rerouter edge, and its hard closing fails the run when a cut vehicle's fixed route crosses the edge (measured). | No edges: `flash-flood-closure-v0` fails its gate. The mechanism, when edges exist, is a soft closing, with the closed edge's incoming edges as rerouter edges. The world, under the same condition, has already routed traffic around it (M4b). The run records how many route-file vehicles still cross a closed edge in its window. |
| OQ-12 | **Lane closures at a gate.** What closes (the kerb lane of the whole approach, or a length of it), for whom, and for how long? A kerb-lane closure cuts every connection that uses only that lane: side roads entering it, and turns leaving it (in Malaysia, left turns usually leave from the kerb lane). A fixed route through such a connection, or a vehicle departing on the closed lane, fails the run (measured). Background vehicles of the fleets' class also pass the closure. | The kerb lane of each approach edge, for every class but the fleets', for the whole run. A closure that would cut a connection on a route-file vehicle's route, or close the lane a vehicle departs on, is refused (exit 2), naming it. |
| OQ-13 | **Share of deliveries inside the planned window** (M4 OQ-5). What is the planned window? | Not computed; `summary.json` keeps it under `not_computed`. |
| OQ-14 | **M4's `lower_bound` rule** for extra delay (M4 OQ-8, OQ-26 (c)). | M4's rule stays. The golden test confirms that every due delivery appears as a `delivery.` `tripinfo` row (R7.2). |
| OQ-15 | **Persona mix in `summary.json`?** | No (D11). |
| OQ-16 | **The sublane model.** `minGapLat` and `lcPushy` act only with `--lateral-resolution`, which M2's run config leaves null (M2 OQ-6). | Null. Both are written but inert, and the run record says so. |
| OQ-17 | **`tau` below the step length.** M2 runs SUMO's default step of 1 s, and the passenger default `tau` is 1.0 s (measured). A `tau` below the step makes SUMO warn of collisions every run, and the collision quality gate may then mark runs invalid. So FS's "shorter `tau`" for risky drivers is impossible at a 1 s step. Allow it, keep risky `tau` at 1.0, or shorten the step (a change to M2's runs)? | The gate refuses a `tau` below 1 s, so risky `tau` stays at its default until this is answered. |
| OQ-18 | **A gate with several approaches.** `DeliveryRun.gate` names a gate, not an approach. Should the study name the approach, or SUMO choose? | Refused at `sim study start` until answered; the golden gate has one approach. |
| OQ-19 | **Summary wording.** Two texts go stale: `NullReason` "not computed until M5b" (`summary.py`, a schema enum M6 reads), for a delivery plan with no lorry in `tripinfo`, and `kpi.NOT_COMPUTED["delivery_share_in_window"]` ("needs M5b's delivery schedule"). Change them? | Unchanged. |
| OQ-20 | **For M4b:** should `world_id` hash the condition file's content? Should `WorldManifest` record the persona library a world used, so a session can check it loads the same one? And worlds must write each vehicle's drawn speed factor (`--vehroute-output.speedfactor`) for R2.5. | M5b records the libraries in each session's run record; M4b decides its keys and options. |
| OQ-21 | **The turn into the site.** Should M3 publish a site-access edge past each gate, so lorries turn in and dwell? | Lorries leave at the gate (D7). |

## Proposed changes to the full spec or rules

- **M5b-P1:** AGENTS §8 and FS › Architecture › Storage layout: add `studies/<study_id>/libraries/`, holding the persona, fleet, condition, closure and origin files a study uses, with their SHA-256 manifest (D3).
- **M5b-P2:** sumo.md › Vehicles and personas: add the ids of D5, together with P4's `delivery.<fleet>`, approved on 4 Dec 2026 and not yet in sumo.md. Sessions load drawn member types, never distributions (R2.5).
- **M5b-P3:** FS › Scenario conditions (rain row: "longer gaps and gentler acceleration … during the rain window") and sumo.md › Scenario conditions: a rain window lowers speed limits only. Gap and acceleration factors need a whole-run condition until OQ-10 is answered (D6).
- **M5b-P4:** AGENTS §5, project structure: add `scenarios/fleets/`, `scenarios/closures/` and `scenarios/origins/`.
- **M5b-P5:** AGENTS §4 and FS › How a study runs › Re-run rules: a run's inputs include the SHA-256s of the library files it loads; library ids carry a version, and approved files never change (D14).
- **M5b-P6:** FS › How a study runs, the study-spec example: version its library names (`concrete-mixer-v0`, `flash-flood-closure-v0`). The repository's copy, `scenarios/studies/example-site01-night.yaml`, changes with M5b's build.
