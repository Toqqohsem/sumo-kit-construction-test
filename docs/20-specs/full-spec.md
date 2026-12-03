> **Stage 20 full spec, exported from the [design doc](https://claude.ai/artifact/X2yiPbek5ejpFDWf8ricoQ) on 3 Dec 2026 (doc rev 113).** All twelve open questions are answered; one item remains open (the golden site and its delivery origin). Merging the PR that commits this file is the stage 20 approval. Anything that depends on the open item goes under "Open questions" in a module spec.

# SUMO site-access simulator on AWS — deployment design

3 Dec 2026 · Ahmad Hilman · Stage 20 (full spec) — draft for review

## Summary

Run SUMO, the open-source traffic simulator, as one container per run on AWS Fargate, fanned out by Step Functions. Each study sweeps delivery plans for one KL site (gate, start time, headway, lane closure) across several random seeds. It scores every run on lorry delay and on the jam it adds to public roads, then replays the best and worst runs on a 3D web map.

Build in ap-southeast-5 (Malaysia) from the start, in the testing-pmo POC account. A service Malaysia lacks runs in the nearest Region that has it. Kiro agents build it module by module through pull requests; you approve each spec and merge each PR.

**Where this sits in your pipeline:** stage 20 (full spec). Your answers to the eight open questions are recorded near the end; approve it, then each module goes through stage 30/40 as a Kiro spec.

**In phase 1**

- Any site, point to point: a cached world for the Klang Valley in SUMO's fast mesoscopic model, and detailed sessions along the route to the gate, with driver personas built from DOSM population data and Malaysian driving-style surveys, set as SUMO parameters.
- Batch studies of 100–1,000 runs, compared on KPIs, with the spread across seeds shown.
- A web viewer: 3D replay of selected runs and a KPI table per study.
- Named scenario conditions, starting with the monsoon (continuous rain, flood road closures), each with its own baseline, and a delivery plan recommended on its worst case.

**Not in phase 1**

- Whether a vehicle physically fits the gate (swept path, turning circle). SUMO does not model this; it stays with AutoTURN-class tools.
- AR/VR headsets, live traffic or Waze feeds, worlds for more than one region.
- An LLM inside each vehicle. An LLM scenario assistant is phase 2.
- Calibration to real traffic counts. Until then, results compare options; they are not forecasts.

## Workload brief

The workload is a spiky batch sweep: about 1,000 runs of 1 vCPU each, a few times a week, writing a few GB. Each row's origin is marked G (given), I (inferred, with its basis) or U (unknown).

| Dimension | Value | Origin |
| --- | --- | --- |
| Users | 1–3 internal now; later pitched to construction contractors and planners | G: your own project, to pitch to users |
| Request pattern | Studies of 100–1,000 runs, launched a few times a week; idle otherwise | I |
| Model size | Any site, point to point. World: a region's full population, hundreds of thousands of drivers. Session: one corridor and gate, 1,000–5,000 vehicles active at peak, 6-hour window | G: anywhere, hundreds of thousands of agents, the Klang Valley first; session size I |
| Run time | Session: about 10–40 min per run on 1 vCPU. World: hours per run on one large task | I: MobiVerse ran 1,000 agents at 40× real time on a desktop PC. MESO took about 29 hours for 3.2 million trips in the MANTA benchmark. Measure sessions in M2 and worlds in M4b |
| Compute per study | About 330 vCPU-hours (1,000 runs × 20 min); about 100 min wall time at 200 in parallel | I: arithmetic on the row above |
| Data per study | About 10–20 GB of Parquet (trip records plus per-edge stats, about 10–15 MB a run) | I: about 50,000 trips and 3,000 edges × 72 intervals per run |
| Trajectory data | Only for rendered runs: a 1-hour, 500 m clip, about 20–30 MB each | J: kept small so a browser can play it |
| Read/write mix | Write once per run; scans across runs within a study | I |
| Latency | Study results within about 2 hours; viewer replays smoothly | I |
| Availability | Prototype: RTO 1 day. Inputs are in git and versioned S3; outputs are rebuilt by re-running | I |
| Classification | OpenStreetMap (public, ODbL attribution) plus synthetic demand: no personal data. Real site plans make it confidential; it already runs in Malaysia | I |
| Integrations | OSM extracts, OpenDOSM tables, GitHub, Kiro; RTVM 2024 for calibration; MetMalaysia warnings and JPS InfoBanjir for monsoon conditions; Bedrock later for the scenario assistant | I |
| AI in the loop | None in the simulation. Phase 2: tens of Bedrock requests a day | I |
| Team | You (CKA, CKS, AWS architect) plus Kiro agents; no on-call | G |
| Budget | AWS spend not a constraint, with a USD 200/month alarm; 100,000 Kiro credits | G, alarm level J |
| What exists | The testing-pmo POC account, shared with other POCs; your Kiro plan | U |

**The three unknowns that would most change the design**

All three were answered on 3 Dec 2026 (see Open questions): any site, point to point; no traffic study exists, so we build our own data; and it is your own project, to pitch to users.

**Shape:** none of the standard shapes fits whole. It is a parameter sweep on containers feeding a small analytics lake, so the pipeline-automation, data-engineering and ECS skills apply.

## Architecture

Everything lives in the testing-pmo POC account in ap-southeast-5, apart from the pieces listed under Malaysia first. There is no NAT and no public subnet, and simulation tasks have no route to the internet.

_Diagram: study workflow · 4 steps, private compute, static viewer. View it in the design doc (https://claude.ai/artifact/X2yiPbek5ejpFDWf8ricoQ)._

Render re-runs the picked variants on the same Fargate tasks. Nothing inside the VPC can reach the internet; the viewer only ever reads files.

| Layer | Choice | Why, and what was rejected |
| --- | --- | --- |
| Viewer edge | CloudFront with Origin Access Control in front of the private bucket; a WAF IP allowlist | A static app needs no server. Cognito waits for the first outside user |
| Start a study | A CLI, `sim study start <spec.yaml>`, calls Step Functions with execution name = study id | A repeated start returns the first run instead of duplicating it |
| Orchestration | Step Functions Standard; a Distributed Map over the variant list | Waits on each task (`.sync`), retries per run, caps concurrency, redrives failures. Express cannot wait on ECS |
| Compute | ECS on Fargate, one task per run, 1 vCPU and 4 GB; Fargate Spot first, on-demand as fallback. World runs: one long on-demand task each, sized by memory | No cluster to run. AWS Batch and EKS were weighed and left out (see Decisions) |
| Helpers | Two Lambda functions: one expands a study into variants, one writes the study summary | Small Python jobs; no container needed |
| Data | One versioned S3 bucket; Parquet partitioned by study; Glue Data Catalog tables defined in IaC; an Athena workgroup with enforced settings and a scan limit | Runs never change after they finish, and each file has one writer. No crawler, because crawlers rewrite schemas |
| Network | One VPC with two private subnets; an S3 gateway endpoint; interface endpoints for ECR API, ECR Docker and CloudWatch Logs | Images and results move privately. About USD 45/month idle (see Cost drivers) |
| Observability | CloudWatch Logs kept 14 days; Step Functions logs at ERROR; an EventBridge rule on failed, timed-out or aborted studies emails you; an alarm on a study with zero valid runs | Covers failed, slow, never started and "succeeded with nothing" |
| Delivery | GitHub Actions with an OIDC role runs `cdk deploy` (CDK in TypeScript); CDK builds the image from `sim/`, and each run records its image digest | Agents never hold AWS credentials |

**Accounts.** The workload runs in the existing testing-pmo POC account, so there is no landing zone to build. Other POCs share that account, so every resource carries the `sumo-sim` name prefix and project tags, the task role reaches only this project's bucket, and the budget alarm filters on the project tag. Check before M1 that the account's service control policies allow ap-southeast-5 and the us-east-1 viewer stack. Network, Security-Audit and Shared Services accounts wait for client data.

**Storage layout**

```
s3://sumo-sim-<account>-<region>/
  inputs/net/<region>/<version>/          network from OSM, passed the automated checks
  inputs/population/<region>/<version>/   households, persons, trips (Parquet)
  worlds/<world_id>/                      routes with exit times, edge travel times, run record
  studies/<study_id>/spec.yaml            as submitted; a session is a study with a world_id
  studies/<study_id>/variants.jsonl       one line per run
  results/<table>/study_id=<id>/<variant_id>.parquet
  runs/study_id=<id>/<variant_id>.json    run record, written last
  viewer-data/<study_id>/                 summary.json, trajectory clips
  viewer/                                 the static app
  map/malaysia.pmtiles                    basemap
```

## How a study runs

A study is one YAML file. The workflow expands it into runs, executes them in parallel, checks each run and publishes a summary.

**Study spec (example)**

```yaml
study_id: klv-site01-night-v1
scenario:
  region: klang-valley
  network_version: v1            # inputs/net/klang-valley/v1
  population: klv-2024-v1        # synthetic population version (M5a)
  site: site01                   # gate area cut from the cached world (M4b)
  window: {start: "22:00", end: "04:00"}
personas: kl-mix-v0              # mapping table version (M5b)
conditions: [dry, flash-flood-closure]   # swept, from the scenario library
deliveries:
  - fleet: concrete-mixer
    count: 24
    origin: batching-plant-a
    gate: [north, south]                          # swept
    first_departure: ["22:00", "23:00", "00:00"]  # swept
    headway_min: [6, 10]                          # swept
closures:
  - id: kerb-lane-gate-north
    enabled: [false, true]                        # swept
seeds: 10
render: {best: 2, worst: 2}
```

This expands to 2 × 3 × 2 × 2 × 10 = 240 delivery runs for each of the 2 conditions, 480 in all, plus 40 no-delivery baseline runs (closure on and off, 10 seeds, for each condition).

**The workflow**

1. **Validate and expand** (Lambda). Check the spec against its JSON Schema and refuse more than 5,000 runs unless `allow_large: true` is set. Warn when a lorry over 7.5 t is scheduled into the DBKL city-centre peak ban (06:30–09:30 and 16:30–19:30). Add the baseline runs, then write `variants.jsonl`, each line keyed by a hash of its parameters and seed.
2. **Run the variants** (Distributed Map with Standard child workflows). `MaxConcurrency` = Fargate Spot vCPU quota ÷ task vCPU; `ToleratedFailurePercentage` = 5; the results list goes to S3. Each child runs its task on Fargate Spot (two retries, full jitter, 2-hour timeout), then once on on-demand Fargate if Spot still fails.
3. **Inside each task.** Fetch inputs; cut background traffic from the cached world and add the delivery routes; write the SUMO config; run SUMO with Parquet outputs; apply the quality gate; upload outputs to fixed keys; write the run record last. The task receives S3 pointers, not parameters, because ECS container overrides cap at 8,192 characters.
4. **Publish.** A direct Step Functions SDK call to Glue `BatchCreatePartition` registers the study on each table. Athena runs the KPI query (`.sync`), and the summary Lambda writes `summary.json` and picks the runs to render.
5. **Render.** Re-run the picked variants with trajectory output on (a 1-hour clip within 500 m of the gate, lon/lat) and convert each to a compact clip for the viewer, at most 4 at a time.
6. **Announce.** Put a `study.completed` event carrying the study id, status and the counts of valid and invalid runs.

**Re-run rules**

- A run's output depends only on network version, demand version, variant parameters, seed, SUMO version and image digest. A re-run writes the same keys with the same bytes; module M2's first test proves it by hashing two runs.
- One study, one image digest. Publish refuses a study whose run records show two digests; new code means a new study id.
- A failed study is redriven within 14 days, which re-runs only the failed children. A study that finished with tolerated failures is completed with `sim study rerun-failed <id>`, a new execution for those variants only.
- No top-level `Catch` that ends in a `Fail` state: a redrive would land in it again. Let the execution fail and let the alert rule report it.
- Execution names are `<study_id>`, then `<study_id>-a2`, because a closed name stays locked for 90 days.

**Quality gate, per run.** It starts as report-only: invalid runs are kept for inspection but left out of the summary. Thresholds are starting guesses to tune after the first studies.

| Check | Run marked invalid when | Usually means |
| --- | --- | --- |
| Teleports | More than 1% of inserted vehicles teleport | Gridlock, or a broken junction in the network |
| Insertion backlog | More than 2% of planned vehicles never enter | Demand larger than the network can take |
| Collisions | Any, when collision checks are on | Driver parameters out of range |
| Cut boundary (sessions only) | A queue reaches an edge on the cut boundary | Traffic backing up beyond the session's area, which the run cannot see |
| Outputs | An expected file is missing | The task fails outright (a hard stop, not report-only) |

**KPIs per run, compared per variant**

- **Delivery:** median and 90th-percentile travel time from origin to gate; waiting time before the gate; share arriving inside the planned window.
- **Neighbourhood:** extra delay to background traffic against the no-delivery baseline; longest queue on the gate approach; whether that queue reaches the nearest junction.
- **Trust:** the spread of each KPI across seeds. When that spread is wider than the gap between two variants, the summary says they cannot be told apart.
- Safety: near-miss conflicts below the time-to-collision threshold, per scenario and per persona.

SUMO outputs used: trip records (tripinfo), per-edge statistics (edgeData), a lane-area detector on each gate approach, the statistics output, near-miss conflicts from the SSM device, and trajectories (FCD) for rendered runs only. SUMO has written Parquet directly since 1.24, but the feature is marked experimental, so M2 keeps an XML-to-Parquet fallback.

## Scale: a cached world and point-to-point sessions

One detailed simulation cannot carry hundreds of thousands of drivers, so the work splits in two. A **world** runs a region's whole synthetic population in SUMO's mesoscopic model once per condition and seed, and is cached. A **session** answers one point-to-point request: it cuts the corridor and gate area out of a world and sweeps delivery plans there in full detail.

_Diagram: world and session · 7 steps, 1 cache. View it in the design doc (https://claude.ai/artifact/X2yiPbek5ejpFDWf8ricoQ)._

A new request in a region already run costs only the cut and the sweep; the world is reused.

Why not one big detailed run: for 3.2 million trips in the San Francisco Bay Area, SUMO's microscopic model was extrapolated to nearly 87 days and its mesoscopic model took about 29 hours ([MANTA, 2020](https://arxiv.org/pdf/2007.03614)). The mesoscopic model (MESO) reads the same input files and runs up to 100 times faster, because it moves vehicles through queues ([SUMO: Meso](https://sumo.dlr.de/docs/Simulation/Meso.html)).

|  | World | Session |
| --- | --- | --- |
| Answers | What background traffic looks like across a region | Which delivery plan works on one route to one gate |
| Scope | One region and its full population: hundreds of thousands of drivers | The corridor from origin to site plus the gate area: 1,000–5,000 vehicles at peak |
| SUMO model | Mesoscopic (`--mesosim`) | Microscopic, sublane model on |
| Persona parameters used | `minGap`, `maxSpeed`, `speedFactor`, `speedDev`, `impatience`, `tau`; `accel` and `decel` only at junctions | All of them, including motorcycle filtering |
| Runs | One per region × condition × population version × seed; reused when cached | One per delivery variant × seed, as the study runner does today |
| Compute | One long on-demand Fargate task, sized by memory | Fargate Spot first, 1 vCPU and 4 GB, as today |
| Key and execution name | `world_id` = hash of network, population, condition, seed, SUMO version and image digest | `session_id` = hash of `world_id`, origin, site and plan grid |
| Output | Every vehicle's route with exit times; travel times per edge | The trips, queues and KPIs the study runner already writes |

**The first world: the Klang Valley.** It has no official boundary, so the district list is the definition: Kuala Lumpur, Putrajaya, and the Selangor districts of Petaling, Klang, Gombak, Hulu Langat, Sepang and Kuala Langat ([Wikipedia](https://en.wikipedia.org/wiki/Klang_Valley)). Around 9 million people lived there in 2022; Petaling alone had about 2.4 million in 2025 ([DOSM](https://www.dosm.gov.my/portal-main/release-content/current-population-estimates-by-administrative-district-2025)). A world simulates the trips in the study window, not every resident, and that trip count is unknown until M5a builds the population. So M4b measures one peak hour, then the six-hour window, before a full day is planned.

**Sizing a world task.** Fargate tasks go up to 32 vCPU with 60, 120 or 244 GiB ([AWS, June 2026](https://aws.amazon.com/about-aws/whats-new/2026/06/amazon-ecs-fargate-32vcpu)). SUMO uses one core, so a world task takes the smallest size whose memory fits. M4b measures run time and memory on the Klang Valley; M2 only proves the image runs MESO on the golden tiny network. On-demand, not Spot: a run of hours should not be interrupted.

**The cut step**

1. The world writes full routes with exit times (`--vehroute-output` with `--vehroute-output.exit-times`). `cutRoutes.py` needs routes listed edge by edge, not just origin and destination ([sumo-user](https://www.eclipse.org/lists/sumo-user/msg04260.html)).
2. The session builds its sub-network: the origin-to-site route plus a buffer around the gate, its width set in config.
3. `cutRoutes.py` keeps every world vehicle whose route crosses the sub-network, with departure times taken from the exit times ([SUMO: route tools](https://sumo.sourceforge.net/docs/Tools/Routes.html)).
4. Each kept vehicle keeps its world id, so it gets its full persona back from the population tables.
5. The delivery fleet for each variant is added, and the sweep runs as a normal study.

**Spillback guard.** A new quality-gate check marks a session run invalid when a queue reaches an edge on the cut boundary. The cut cannot see traffic backing up beyond it, so such a run would flatter the plan.

**MESO settings and limits.** Junction control is off by default and suited mainly to motorways, so urban worlds set `--meso-junction-control true`. MESO has no sublane model and no lane-area detectors, so motorcycle filtering and gate queues exist only in sessions ([SUMO: Meso](https://sumo.dlr.de/docs/Simulation/Meso.html)). An ETH Zurich study found MESO starts upstream queues late, clears them early and underestimates congestion, worst on short edges ([Ni et al.](https://arxiv.org/pdf/2606.09282)). So the world supplies volumes and timing only; congestion near the site comes from the session. M4b compares world and session volumes on the golden corridor before any world is trusted.

**Networks for any location.** Each region's network is built from an OpenStreetMap extract with netconvert on pinned options. A hand review in netedit cannot keep up with every region, so automated checks gate each network:

- No disconnected islands on the main road classes.
- Every junction has connections; no dead ends on two-way roads.
- An empty-network test run finishes with zero teleports.
- The network is geo-referenced, because `--fcd-output.geo` silently writes x/y on one that is not.

You review only a site's gate area in netedit, and only before its results go to a user.

**Calibration.** With no traffic impact study, the world is calibrated against the Ministry of Works' *Road Traffic Volume Malaysia 2024* (Highway Planning Division, 187 pages). It has a traffic volume chapter per state plus toll expressways, road length and vehicle registration ([UniSZA library record](https://cendekia.unisza.edu.my/neuseal/Record/0000102864/Details)). It is a printed book held by university libraries, not an API. M8 matches world edge volumes at its census stations; until then results compare options and are not forecasts.

## Driver personas and the synthetic population

Each simulated driver is built in three layers: **who** they are, **why** they are on the road today, and **how** that turns into SUMO settings. Real data decides who they are, not an LLM. Sources for every claim below are in the research doc, [Driver personas: research sources](https://claude.ai/artifact/72pvRN7QJPegK4AbqqmH74).

### Who: the synthetic population (module M5a)

A population generator samples households and people for every district in a world's region, with a fixed seed, so each district's mix matches the published figures.

| Attribute | Source | Note |
| --- | --- | --- |
| Residents by age and sex | OpenDOSM `population_district` | District totals |
| Jobs and labour force | OpenDOSM `lfs_district`; job mix from `employment_sector` and `wages_occupation` | The job mix tables are national, so the Kuala Lumpur mix is an approximation |
| Household income band | OpenDOSM `hh_income_district`: mean and median monthly household income per district, 2019–2024 | Fit a log-normal curve per district from the mean and median, then check it against `hh_poverty_district` |
| Vehicle | JPJ monthly registrations by vehicle and fuel type (data.gov.my) | Counts new vehicles, not the fleet on the road: a starting point only |
| Driving style | Malaysian MDSI studies: careful, risky, angry, anxious, dissociative | Survey shares are a starting guess; calibration targets observed traffic |
| Route familiarity | A labelled assumption: no traffic impact study exists |  |

- Attributes are sampled from these distributions, never chosen by an LLM. An LLM may write a readable bio from attributes it is given; that is optional and off by default.
- **Build test:** the generated population's district totals must match the DOSM figures within a set tolerance, or the build fails. It also reports feasibility (generated combinations that exist in the real data) and diversity (real combinations the generated data covers).
- Every population has a version (`population_version`), and each run record names it.
- APU has no data agreement with DOSM, so the population is generated by us from the published tables (answered 3 Dec 2026).

### Synthetic microdata

The generator writes three linked tables per `population_version`, so every SUMO vehicle traces back to a person and a household. This is our own microdata, generated from published DOSM tables: it is not DOSM microdata, and no row is a real person.

| Table | One row per | Key columns | Drawn from |
| --- | --- | --- | --- |
| `households` | Household | `household_id`, `district`, `size`, `income_band`, `below_poverty_line`, `vehicles` | `population_district`, `hh_income_district`, `hh_poverty_district`; vehicles from JPJ registrations as a starting point |
| `persons` | Resident | `person_id`, `household_id`, `age_band`, `sex`, `job`, `sector`, `driving_style` | `population_district`, `lfs_district`, `employment_sector`, `wages_occupation`; style from the MDSI studies |
| `trips` | Trip on the study day | `trip_id`, `person_id`, `trip_no`, `purpose`, `origin`, `destination`, `depart_time`, `vehicle_class` | Trip mix: a labelled assumption until it is calibrated against RTVM volumes |

- SUMO vehicle id = `person_id` + `-` + `trip_no`. A world vehicle cut into a session keeps its persona and household.
- Every attribute carries its lineage: source table, data year and draw method, for example `hh_income_district 2024, log-normal fit`.
- No table has an ethnicity, religion or name column. The import drops such columns, and a test fails if one appears.

### Why: today's trip

- **Trip purpose:** work, delivery, school run, leisure, site delivery. Leisure trips predicted speeding on Malaysian federal roads.
- **Time pressure:** minutes late, or a delivery deadline.
- **Pay model:** per trip or salaried.
- **Fatigue:** hours into the shift.
- These combine into an **urgency** score. No public dataset gives the trip mix, so it comes from the site's traffic impact study or a survey (open question).

### How: SUMO settings (module M5b)

- A versioned **mapping table** turns style and urgency into SUMO vehicle-type parameters (`tau`, `minGap`, `speedFactor`, `lcAssertive`, `lcPushy`, `jmIgnoreFoeProb`, `jmDriveAfterRedTime`, `minGapLat`). You sign off each version.
- **Style sets the base; urgency shifts it within a bounded range.** In a simulator study, differences between drivers were larger than the effect of time pressure within one driver.
- v0 is SUMO's defaults shifted per style, and every result is labelled uncalibrated. Defaults approximate average measured behaviour, though not its spread.
- Starting directions for careful drivers: longer `tau`, larger `minGap`, lower `speedFactor` and `lcAssertive`. For risky drivers: shorter `tau`, higher `speedFactor`, `lcAssertive`, `lcPushy` and `jmIgnoreFoeProb`. Angry, anxious and dissociative get directions in M5b only with a cited basis: on a Malaysian on-road test, angry and anxious styles did not show up in acceleration.
- Vehicle classes stay as before: cars by style; motorcycles on the sublane model with a small lateral gap (`minGapLat`); background lorries; one type per delivery fleet.

### Bias guard

- Race, ethnicity, religion and names are never attributes. DOSM demography tables and HIES microdata carry ethnicity, so the import code drops it, and a test fails if it ever appears.
- Income, job and age never set driving style. They may set vehicle, pay model and trip timing, and each such link needs a cited source.
- Why this matters: audits of LLM-generated personas found large demographic skews. Observational data also contradicts stereotypes: delivery riders in Shah Alam used phones more but ran red lights less than other riders.

### What is recorded per vehicle

- Persona id, population version, job, trip purpose, urgency and style, so every KPI can be grouped by motive.
- **Speeding:** mean speed against the limit per persona type and road (edgeData by vehicle type); per-vehicle detail in rendered runs (FCD).
- **Near-misses:** SUMO's SSM device on equipped vehicles logs time-to-collision, deceleration to avoid a crash (DRAC) and post-encroachment time (PET).

## Scenario conditions

A study also sweeps named conditions. Each condition changes the road or the demand, gets its own no-delivery baseline, and multiplies the run count.

**First library: the Northeast Monsoon.** The 2026/27 season began on 27 October and runs to March 2027, with three to five episodes of continuous heavy rain expected between November and January ([The Star](https://www.thestar.com.my/news/nation/2026/10/23/start-of-northeast-monsoon-expected-on-oct-27-metmalaysia-says)). MetMalaysia names six states for that rain: Kelantan, Terengganu, Pahang, Johor, Sabah and Sarawak ([SAYS](https://says.com/my/news/metmalaysia-warns-of-heavy-rain-floods-heatwaves-during-northeast-monsoon)). The warnings so far this season cover east-coast and Sabah districts ([Bernama](https://bernama.com/en/region/news.php?id=2630948)), so a Klang Valley route sees less of it than an east-coast one. The first test is in the Klang Valley, so its golden study uses dry weekday, afternoon storm and flash-flood road closure; JPS monitors 29 rivers around the capital ([NST](https://www.nst.com.my/amp/news/nation/2026/04/1423111/did-records-one-river-kl-exceeding-danger-level)). Continuous monsoon rain waits for the first east-coast route.

| Condition | How it enters SUMO | Basis for the size of the change |
| --- | --- | --- |
| Rain, light or heavy | Lower speeds, longer gaps and gentler acceleration for every vehicle type during the rain window | Beijing expressways: capacity down 7–17% and free-flow speed down 3–7% by intensity. A Klang Valley radar study is next to read for local values. Timing follows MET Malaysia patterns |
| Monsoon continuous rain | The heavy-rain change held for the whole study day, in the world and the session | Same speed and gap changes as the rain row; timing from MetMalaysia continuous-rain warnings for the region |
| Flood road closure | Named edges closed near rivers that pass their danger level; traffic reroutes in the world | JPS Public InfoBanjir danger levels for stations near the route; the closed edges are listed per condition |
| Sale or mall event | Extra trips to one destination in a time window: cars to the car park, delivery riders and vans | No public data: mall car-park counts, or a stated and labelled assumption |
| Incident | A stopped vehicle blocks a lane for a set time | Validation target: a blocked lane cuts each remaining lane's discharge by about 50% |
| Rubbernecking | Speed drop on the opposite carriageway near an incident | Validation target: about 30% lower discharge with no lane blocked |
| Lane closure | The existing `closures` in the study spec | Site plan |

- A named **scenario library** (`scenarios/conditions/`) starts with the monsoon set: dry weekday, monsoon continuous rain, flood road closure and a west-coast afternoon storm. Mall sale and storm plus sale follow. Studies cross delivery plans with a short list, not every combination.
- **Every condition gets its own no-delivery baseline,** so congestion caused by rain is not charged to the lorries.
- **The recommended plan** has the lowest worst-case delivery and neighbourhood delay across the scenarios, with the seed spread shown. The summary names the scenario that breaks each plan.
- Live forecasts (MET Malaysia API) come later, as a "deliver tomorrow?" check. They are not in phase 1.

## Viewer

A static web app replays rendered runs on a 3D map and compares variants. It reads files from S3 and calls no backend.

- **Stack:** Vite and TypeScript; MapLibre GL for the map; deck.gl `TripsLayer` for moving vehicles, coloured by class; buildings extruded in 3D where OpenStreetMap has heights.
- **Basemap:** a Protomaps PMTiles extract of Malaysia in the same bucket. No third-party tile server, and it sits in the Malaysia Region with the rest. OSM attribution shows on every map.
- **Screens:** study list, then study summary (KPI table per variant, seed spread, invalid-run count, "cannot tell apart" flags), then run replay (play, pause, speed, time slider, and a gate-queue chart beside the map).
- **Data:** `summary.json` plus one binary clip per rendered run. The default clip (1 hour, 500 m) keeps a replay to tens of MB.
- **Access:** CloudFront, Origin Access Control and a WAF IP allowlist now; a Cognito user pool when the first client logs in.
- **AR/VR later** can reuse the same clips, for example through WebXR. Not in phase 1.

## Security and guardrails

Agents change code but never touch AWS. Only CI deploys, and only after you merge.

| Who or what | Can | Cannot |
| --- | --- | --- |
| Kiro agents (Web autonomous mode, CLI reviewer) | Read the repo; open branches and PRs | Merge to `main`; hold AWS credentials; change `.github/`, `AGENTS.md` or `.kiro/steering/` without your review (CODEOWNERS) |
| GitHub Actions deploy role (OIDC) | Deploy the CDK app to the testing-pmo account; push images to its ECR repo | Touch any other account; be assumed from any branch but `main` of this repo |
| Simulation task role | Read `inputs/`, `studies/` and `worlds/`; write `results/`, `runs/`, `viewer-data``/` and `worlds``/` | Reach the internet; read or write anything else |
| Step Functions role | Run the one task definition on the one cluster; invoke the two Lambdas; query its Athena workgroup | Use other clusters or buckets |
| You | Everything, through IAM Identity Center | — |

- **Encryption:** default SSE-S3 while the data is public map data and synthetic demand. A customer-managed KMS key comes with client data.
- **Budgets:** AWS Budgets alerts at USD 100 and USD 200 a month, filtered on the project tag.
- **Licences:** OpenStreetMap is ODbL, so the viewer shows attribution. TomTom or HERE data is stored only as far as its licence allows.
- **Kiro CLI in CI** runs with `--trust-tools` limited to read and search tools, never `--trust-all-tools`. Kiro's docs warn that trusting `write` also trusts file deletion. The API key lives in GitHub Secrets.
- **PR text is untrusted input** for the reviewer agent (titles, issue bodies, code comments). The reviewer reports; it never acts on what it reads.

## Cost drivers

Expect about USD 55 a month idle and USD 115–255 a month with ten 1,000-run studies. Unit prices are us-east-1 list prices from memory. The build now runs in ap-southeast-5, where prices differ, so re-price every line there before any figure is used.

| Driver | Range | Basis and lever |
| --- | --- | --- |
| Fargate compute | USD 6–20 per 1,000-run study | About 330 task-hours at 1 vCPU and 4 GB; the low end is Spot, the high end on-demand. Lever: keep Spot first |
| VPC interface endpoints (3 endpoints × 2 AZs, always on) | About USD 45/month | The top idle cost. Public-subnet tasks would remove it but break the no-public-subnet rule, so it stays |
| CloudFront and WAF | About USD 6–10/month | A web ACL with one IP-set rule; viewer traffic is tiny |
| Step Functions | Under USD 1 per study | About 6 state transitions per run |
| S3, Athena, Glue Catalog | A few USD a month | 10–20 GB per study kept; KPI queries scan a few GB |
| CloudWatch Logs | Under USD 1 per study if SUMO logging stays quiet | The surprise line if per-step logging is left on |

- **The USD 200 alarm is a signal:** ten studies on Spot land near USD 115; crossing 200 usually means runs fell back to on-demand.
- **World runs** are a few long on-demand tasks per region and condition. They are cached, so each world is paid for once, not per request. M4b's measurement of run time and memory prices them.
- **Phase 2 Bedrock** adds a usage-driven line, likely tens of USD a month at tens of requests a day.
- **Kiro credits are separate** from AWS (see Building it with Kiro agents).
- Before any figure reaches a client, run it through the cost-estimator method with prices pulled that day.

## Malaysia first: what runs where

Everything runs in ap-southeast-5 except two pieces: the viewer's WAF, which CloudFront requires in us-east-1, and phase 2's Bedrock calls. Fargate Spot and Distributed Map still need one test run in the account. Service availability and data residency are separate claims below.

| Service | In ap-southeast-5 | Basis |
| --- | --- | --- |
| ECS on Fargate | Listed | AWS Fargate Regions page, read 3 Dec 2026 |
| Fargate Spot | Not confirmed | Test in-account; the on-demand fallback already covers a gap |
| Step Functions, EventBridge Scheduler | Present | Endpoints listed, read 18 Nov 2026 |
| Distributed Map | Likely | Its September 2025 update shipped to every commercial Region with Step Functions ([AWS](https://aws.amazon.com/about-aws/whats-new/2025/09/aws-step-functions-data-source-options-observability-distributed-map)); the first test run confirms it |
| S3, Athena, Glue, AWS Batch | Present | Verified Aug 2026 |
| ECR; interface endpoints for ECR and Logs | Present | ECR endpoints listed for ap-southeast-5, including `api.ecr` and `dkr.ecr` ([AWS](https://docs.aws.amazon.com/general/latest/gr/ecr.html), read 3 Dec 2026); interface endpoints: test in-account |
| Lambda | Present; Function URLs absent | Not used here |
| CloudFront | Global service | Caches at edges outside Malaysia: serve client data from the regional origin, not through the cache |
| WAF for CloudFront | Created in us-east-1 only | The viewer's WAF lives in its own small stack there; it holds no project data |
| Bedrock Claude (phase 2) | No in-region model; `global.` inference profile only | Verified Aug 2026: prompts may be processed in any commercial Region |

1. The CDK app reads the Region from config: ap-southeast-5 by default, with the viewer's WAF stack pinned to us-east-1.
2. Raise the Fargate vCPU quota in ap-southeast-5 before the first big study.
3. The first test run in the account confirms Fargate Spot and Distributed Map. If Spot is missing, the on-demand fallback runs everything.
4. Phase 2's scenario assistant calls Bedrock through a global inference profile, which may process prompts outside Malaysia. Send it study parameters only (gates, times, counts), never site documents.

## Pre-mortem

The likeliest way this fails is a wrong road network producing confident-looking nonsense, not an AWS outage.

| Failure | How it shows | Mitigation |
| --- | --- | --- |
| OSM-derived network is wrong (missing turn lanes, wrong one-ways, merged junctions) | Teleports, gridlock, KPIs that make no sense | Automated checks gate every region's network; you review a site's gate area in netedit before its results go to a user; the teleport gate catches what slips |
| Background demand is guessed | Plausible but wrong queue lengths | Results labelled uncalibrated; compare options only until world volumes match the RTVM census stations |
| The world understates congestion (MESO starts queues late and clears them early) | Background traffic reaches the corridor too evenly; delays look small | The world supplies volumes and timing only; congestion near the site comes from the session; M4b compares world and session volumes on the golden corridor |
| The cut misses a queue backing up from outside the corridor | A plan looks fine because the queue sits beyond the boundary | The spillback gate marks the run invalid; widen the buffer and rerun |
| Seed noise is bigger than the gap between options | A "best" plan that is luck | At least 10 seeds; seed spread shown; "cannot tell apart" flag |
| Fargate vCPU quota starts low on the account | Map children fail or queue | Request the increase before the first big study; `MaxConcurrency` derived from the quota |
| Agent code passes its own tests but gets SUMO semantics wrong (seconds as minutes, wrong vehicle class) | Subtly wrong KPIs | A golden scenario with hand-checked KPIs in CI; you review every change to SUMO options |
| A sweep explodes (five parameters × ten values × ten seeds) | A surprise bill | The expand step refuses over 5,000 runs without an explicit flag; budget alarm |
| Personas carry stereotypes | Driving style tracks income, job or ethnicity | Attributes sampled from data; style only from driving-style survey shares; bias tests in M5a |
| Scenario list grows without limit | Run counts and cost jump | Named scenario library; the 5,000-run cap; each condition justified by a source |

## Building it with Kiro agents

Kiro agents do the building through pull requests in eleven modules. You hold four gates: each module's spec, each PR merge, every gate-area review, and every change to SUMO options.

**The loop, per module** (your 10→60 pipeline mapped onto Kiro)

1. **Spec (stages 30 and 40).** Kiro Web in spec mode writes `.kiro/specs/<module>/requirements.md` (the scoped spec) plus `design.md` and `tasks.md` (the plan), as a PR. Gate: you review and merge it.
2. **Execute (stages 50 and 60).** Open an issue from the "Kiro module" template and label it `kiro`. Kiro Web's autonomous mode works in its own sandbox and opens a PR that must carry `docs/50-implementations/<module>.md` and `docs/60-evidence/<module>.md` with real test output.
3. **Adversarial review.** A GitHub Action runs Kiro CLI headless with a different, pinned model and a "refute this" prompt. Autonomous mode picks its own model, so pinning the reviewer is what makes it a second opinion. It posts findings and changes nothing.
4. **Merge.** You merge; CI deploys to the testing-pmo account. Kiro Web runs up to 10 autonomous tasks at once.

| Module | Delivers | Done when |
| --- | --- | --- |
| M0 Foundation | Rules files, steering, CI skeleton, CODEOWNERS, branch protection (starter kit attached to this chat) | An empty PR goes green |
| M1 Infra baseline | CDK: VPC and endpoints, bucket, ECR, ECS, Glue and Athena, IAM roles, budgets, OIDC deploy role | CI deploys; a test task writes to S3 with no internet route |
| M2 Simulation container | Image on a pinned SUMO 1.28 build; `simkit` (assemble, run, gate, outputs); golden tiny-network test | Two golden runs hash-identical; runtime and sublane overhead recorded in evidence |
| M3 Network build | OSM extract per region, netconvert with pinned options, automated checks; your netedit review of a site's gate area | The golden region passes the automated checks; you approve the golden site's gate area |
| M4 Study runner | Expand Lambda, Distributed Map, Spot-then-on-demand child, publish, summary, alerts | A repeated run changes nothing; a redrive and a duplicate start behave; every alarm fired once |
| M4b World layer | Mesoscopic world runs per region × condition × population × seed, cached by world_id; the cut step; the spillback gate | A repeat request reuses the cached world; a session cut from the golden world matches the world's corridor volumes within tolerance |
| M5a Population generator | Synthetic population from DOSM tables, versioned, with the match test and the bias tests | District totals match DOSM within tolerance; no ethnicity field anywhere |
| M5b Personas and deliveries | Mapping table v0, delivery scheduler, lorry-ban warning, scenario conditions library, baselines per condition | The golden study shows the persona mix under two conditions; the ban warning has a test |
| M6 Viewer | The app, first on fixture data, then on live studies | A golden clip replays smoothly on a laptop; KPI table matches Athena |
| M7 Render pipeline | Trajectory clips for picked runs | A rendered golden clip loads in the viewer |
| M8 Phase 2 | Calibration against counts and speeds, with incident and rubbernecking targets; scenario assistant on Bedrock | Specified after phase 1 |

_Diagram: module order · 11 modules, 4 waves, 1 gate. View it in the design doc (https://claude.ai/artifact/X2yiPbek5ejpFDWf8ricoQ)._

M4 needs M1 and M2; M5a, M5b and M6 need M2's output schema; M7 needs M4 and M6; M5b needs M5a; M4b needs M3, M4 and M5a. The network (M3), the personas (M5a, M5b), the world (M4b) and the replay (M7) meet at the phase 1 gate.

**Credits.** Kiro meters credits per request with no fixed price per task, and the model multiplies it. So measure M0 and M1, then extrapolate. A starting split: about half on building, a fifth on review, a fifth on rework, a tenth held back. At the USD 0.04 add-on price, 100,000 credits are worth about USD 4,000, so your review time, not the credits, sets the pace.

**One scheduled task** (Kiro Web schedules): weekly, check for a new SUMO release, bump the pin on a branch, run the golden test, and open a PR only if something changed.

## Decisions and rejected alternatives

Each choice below is the smallest one that meets the brief, with the trigger that would reopen it.

| Decision | Chosen | Rejected, and why | Revisit when |
| --- | --- | --- | --- |
| Scale | A cached mesoscopic world per region, plus detailed sessions cut from it | One detailed run of a whole region: 3.2 million trips were extrapolated to nearly 87 days. A fixed small area: misses the traffic arriving from outside it | M4b shows a region runs in detail within a few hours, or world and session volumes disagree on the golden corridor |
| Where studies run | Any location, point to point; networks built per region from OSM and gated by automated checks | One hand-reviewed site: too narrow to pitch to many users | A client brings its own site plan; that gate area then gets a full netedit review |
| Run compute | One Fargate task per run under Step Functions | AWS Batch: queues and compute environments add nothing at 330 vCPU-hours per study. EKS with Argo: a cluster to run and patch for 1-vCPU batch jobs | Above about 5,000 vCPU-hours a month, or runs needing more than 16 vCPU or a GPU (then Batch on EC2 Spot) |
| Fan-out style | A task per run, started with `.sync` | AWS's Monte Carlo sample uses Fargate workers polling a Step Functions activity, built for 500,000 short items. At 1,000 runs of minutes each, a task per run is simpler and gives per-run logs and retries | Runs fall under about a minute each |
| Result tables | Plain Parquet, one file per run, partitions registered once per study | Iceberg: 1,000 parallel writers to one table is the multi-writer trap, and runs never change | Results need updates or deletes |
| Catalog | Tables defined in IaC | Glue crawlers: they rewrite hand-set schemas | Never for curated tables |
| Trajectories | Re-render picked runs with trajectory output on | Store trajectories for every run: gigabytes per run that nobody watches | Never, while runs stay reproducible |
| BI surface | Own static viewer | Amazon Quick: per-user pricing for 1–3 users, and it cannot replay trajectories | Stakeholders want KPI dashboards beyond the summary table |
| Driver behaviour | SUMO parameter distributions | An LLM per vehicle: the Berlin persona study needed 43 hours on 8 CPUs and 8 GPUs for a 10% sample | Never for driving; possibly for trip schedules |
| Region | ap-southeast-5; a service Malaysia lacks runs in the nearest Region that has it | us-east-1 first, then a port: two builds and a second round of testing | A needed service is missing in Malaysia: move only that piece, and record where it ran |
| IaC | CDK in TypeScript | Terraform works equally well | A client requires Terraform |
| Who the people are | Sampled from DOSM tables and Malaysian survey shares; an LLM may only write the bio | An LLM-generated population: persona audits found large demographic skews, and a small model trained on real records beat prompting GPT-4o | DOSM microdata becomes available |
| Plan recommendation | Lowest worst-case delay across named scenarios | Best on a dry weekday: wins on paper, fails on the first storm | The client weights scenarios by how often they happen |

## Open questions before approval

You answered all eight on 3 Dec 2026, and the sections above already reflect them. Four follow-ups were answered the same day; one question remains, below the table.

| # | Question | Your answer | What changed in the design |
| --- | --- | --- | --- |
| 1 | Which site comes first, where are its gates, where do deliveries start? | The site is the construction location; make it anywhere, as a point-to-point analysis | Worlds per region and sessions per route; networks built from OSM and gated by automated checks |
| 2 | Is there a traffic impact study, or do we license TomTom or HERE? | None; we create our own data | Synthetic population; RTVM 2024 as the calibration source |
| 3 | Who sees results first? | Your own project, to pitch to users | The Users row of the brief; Cognito arrives with the first outside user |
| 4 | CDK in TypeScript, or Terraform? | Use the recommendation; the agents must run in the hundreds of thousands, possibly as sessions | CDK in TypeScript stays; the world and session design |
| 5 | Which AWS organisation and account owns this? | You will sign in later | Claude Code stays blocked from AWS; you run the one-time bootstrap. The account is settled in row 9 |
| 6 | Where do the job and trip mix come from? | Jobs from OpenDOSM, trip mix from a traffic impact study | No such study exists, so the trip mix is a labelled assumption until RTVM calibration |
| 7 | Does APU have a DOSM microdata agreement? | No; generate it ourselves, with a proper microdata link to the personas | Households, persons and trips tables with lineage; vehicle id = person id plus trip number |
| 8 | Which conditions go in the first scenario library? | The current season, the monsoon | Monsoon set: continuous rain, flood road closure, west-coast afternoon storm |
| 9 | Whose AWS account holds the workload? | The testing-pmo POC account | No landing zone to build; name prefix, tags and a tag-filtered budget keep this project apart from other POCs there |
| 10 | Which AWS Region? | ap-southeast-5; use another Region only for a service Malaysia lacks | Built in Malaysia from the start; only the viewer's WAF (us-east-1) and phase 2's Bedrock calls run elsewhere |
| 11 | Can you borrow Road Traffic Volume Malaysia 2024 through APU? | Yes, as an APU student | RTVM 2024 is the calibration source for M8 |
| 12 | Which place makes the golden test? | The Klang Valley first, the most populated part | The first world covers the Klang Valley districts; RTVM's Selangor and Kuala Lumpur chapters calibrate it; the DBKL lorry ban applies; the golden study uses storm and flash-flood conditions rather than continuous monsoon rain |

- [ ] Which construction site in the Klang Valley, and which delivery origin (a batching plant, quarry or yard)?

## Sources

Pages opened while writing this; Region availability facts marked "verified Aug 2026" or "18 Nov 2026" come from your residency and pipeline skills.

- [SUMO Tabular Output](https://sumo.dlr.de/docs/TabularOutputs.html): Parquet output since 1.24.0, experimental
- [SUMO Download](https://sumo.dlr.de/Download): latest release 1.28.0
- [Supported Regions for Amazon ECS on AWS Fargate](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/AWS_Fargate-Regions.html): ap-southeast-5 listed
- [Run Monte Carlo simulations at scale with AWS Step Functions and AWS Fargate](https://aws.amazon.com/blogs/containers/run-monte-carlo-simulations-at-scale-with-aws-step-functions-and-aws-fargate) (AWS, Dec 2023): activity-worker pattern, 8,192-character override limit
- [MobiVerse](https://arxiv.org/pdf/2506.21784): 1,000 to 20,000 agents in SUMO on a desktop PC
- [GTA: Generative Traffic Agents](https://arxiv.org/pdf/2601.16778): LLM personas with SUMO, 43 hours for a 10% Berlin sample
- [Impact of AVs on driving behaviour on Malaysian highways](https://link.springer.com/article/10.1007/s11067-026-09744-z) (Networks and Spatial Economics, May 2026): Cautious, Normal, Aggressive; 23 parameters
- [Big lorries banned from entering KL during peak hours](https://paultan.org/2022/06/22/big-lorries-banned-from-entering-kl-during-peak-hours) (paultan.org, June 2022): over 7.5 t, 06:30–09:30 and 16:30–19:30
- [Introducing Kiro autonomous agent](https://kiro.dev/blog/introducing-kiro-autonomous-agent/): up to 10 concurrent tasks, `kiro` label
- [Kiro autonomous mode](https://kiro.dev/docs/web/autonomous-mode/): model chosen automatically, isolated sandbox
- [Kiro CLI headless mode](https://kiro.dev/docs/cli/headless/): `--no-interactive`, `--trust-tools`, `--model`
- [Kiro steering](https://kiro.dev/docs/steering/): inclusion modes, AGENTS.md on every surface
- [Kiro pricing](https://kiro.dev/pricing/): USD 0.04 per add-on credit, no fixed credits per task
- Driver personas: research sources (claude.ai doc, 3 Dec 2026): every persona, bias, rubbernecking and calibration source in APA 7, with a search log
- OpenDOSM hh_income_district and hh_poverty_district (CC BY 4.0): district household income and poverty, 2019–2024
- DOSM, MoU with universities: microdata with sample weights for the Census, Household Income, Household Expenditure and Labour Force surveys
- Influence of rainfall on traffic flow characteristics of urban expressways in Beijing (Springer, s13177-018-0162-x): capacity and free-flow speed reductions by rain intensity
- [SUMO: Meso](https://sumo.dlr.de/docs/Simulation/Meso.html): same inputs, up to 100 times faster; the vType parameters it uses; no sublane model, no lane-area detectors, junction control off by default
- [MANTA](https://arxiv.org/pdf/2007.03614) (2020): 3.2 million trips, SUMO micro extrapolated to nearly 87 days, MESO about 29 hours
- [Revisiting mesoscopic traffic flow simulation in SUMO](https://arxiv.org/pdf/2606.09282) (Ni et al., ETH Zurich): late spillback, underestimated congestion, edge-length sensitivity
- [SUMO route tools](https://sumo.sourceforge.net/docs/Tools/Routes.html): `cutRoutes.py`, departure times from exit times; [sumo-user, May 2019](https://www.eclipse.org/lists/sumo-user/msg04260.html): it needs fully specified routes
- [Amazon ECS with AWS Fargate now supports 32vCPU](https://aws.amazon.com/about-aws/whats-new/2026/06/amazon-ecs-fargate-32vcpu) (AWS, June 2026): 60, 120 or 244 GiB
- [Road Traffic Volume Malaysia 2024](https://cendekia.unisza.edu.my/neuseal/Record/0000102864/Details) (UniSZA library record): Ministry of Works Highway Planning Division, 187 pages, chapters per state
- [Start of Northeast Monsoon expected on Oct 27](https://www.thestar.com.my/news/nation/2026/10/23/start-of-northeast-monsoon-expected-on-oct-27-metmalaysia-says) (The Star, 23 Oct 2026); [METMalaysia warns of heavy rain](https://says.com/my/news/metmalaysia-warns-of-heavy-rain-floods-heatwaves-during-northeast-monsoon) (SAYS): the six states; [Continuous rain expected in Kelantan, Terengganu and Sabah](https://bernama.com/en/region/news.php?id=2630948) (Bernama, 6 Nov 2026)
- [Klang Valley](https://en.wikipedia.org/wiki/Klang_Valley) (Wikipedia): around 9 million people in 2022; no official boundary; the districts it is taken to cover
- [Current Population Estimates by Administrative District, 2025](https://www.dosm.gov.my/portal-main/release-content/current-population-estimates-by-administrative-district-2025) (DOSM): Petaling about 2.4 million, Ulu Langat about 1.5 million
- [DID records one river in KL exceeding danger level](https://www.nst.com.my/amp/news/nation/2026/04/1423111/did-records-one-river-kl-exceeding-danger-level) (NST, 21 Apr 2026): JPS monitors 29 rivers around the capital
