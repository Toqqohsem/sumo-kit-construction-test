> **Draft, exported 3 Dec 2026, before the five open questions at the end were answered.** Answer them in the [design doc](https://claude.ai/artifact/X2yiPbek5ejpFDWf8ricoQ), export it as Markdown and replace this file. Committing the replacement is the stage 20 approval. Until then, agents may write module specs from this draft but must list anything that depends on an open question under "Open questions".

# SUMO site-access simulator on AWS — deployment design

3 Dec 2026 · Ahmad Hilman · Stage 20 (full spec) — draft for review

## Summary

Run SUMO, the open-source traffic simulator, as one container per run on AWS Fargate, fanned out by Step Functions. Each study sweeps delivery plans for one KL site (gate, start time, headway, lane closure) across several random seeds. It scores every run on lorry delay and on the jam it adds to public roads, then replays the best and worst runs on a 3D web map.

Prototype in us-east-1 (N. Virginia), the Region with the widest service catalogue. Port to ap-southeast-5 once client site data comes in. Kiro agents build it module by module through pull requests; you approve each spec and merge each PR.

**Where this sits in your pipeline:** stage 20 (full spec). Approve it and answer section 13, then each module goes through stage 30/40 as a Kiro spec.

**In phase 1**

- One site, 1–2 km radius: background traffic plus delivery fleets, with a Malaysian vehicle mix and driver personas set as SUMO parameters.
- Batch studies of 100–1,000 runs, compared on KPIs, with the spread across seeds shown.
- A web viewer: 3D replay of selected runs and a KPI table per study.

**Not in phase 1**

- Whether a vehicle physically fits the gate (swept path, turning circle). SUMO does not model this; it stays with AutoTURN-class tools.
- AR/VR headsets, live traffic or Waze feeds, a Klang Valley-wide model.
- An LLM inside each vehicle. An LLM scenario assistant is phase 2.
- Calibration to real traffic counts. Until then, results compare options; they are not forecasts.

## Workload brief

The workload is a spiky batch sweep: about 1,000 runs of 1 vCPU each, a few times a week, writing a few GB. Each row's origin is marked G (given), I (inferred, with its basis) or U (unknown).

| Dimension | Value | Origin |
| --- | --- | --- |
| Users | 1–3 internal (you plus reviewers); the viewer is opened by a handful at once | I: idea stage, no client yet |
| Request pattern | Studies of 100–1,000 runs, launched a few times a week; idle otherwise | I |
| Model size | 1 site, 1–2 km radius, 1,000–5,000 vehicles active at peak, 6-hour window | I: pilot scope from our last turn |
| Run time | About 10–40 min per run on 1 vCPU | I: MobiVerse ran 1,000 agents at 40× real time on a desktop PC. Measure in module M2 |
| Compute per study | About 330 vCPU-hours (1,000 runs × 20 min); about 100 min wall time at 200 in parallel | I: arithmetic on the row above |
| Data per study | About 10–20 GB of Parquet (trip records plus per-edge stats, about 10–15 MB a run) | I: about 50,000 trips and 3,000 edges × 72 intervals per run |
| Trajectory data | Only for rendered runs: a 1-hour, 500 m clip, about 20–30 MB each | J: kept small so a browser can play it |
| Read/write mix | Write once per run; scans across runs within a study | I |
| Latency | Study results within about 2 hours; viewer replays smoothly | I |
| Availability | Prototype: RTO 1 day. Inputs are in git and versioned S3; outputs are rebuilt by re-running | I |
| Classification | OpenStreetMap (public, ODbL attribution) plus synthetic demand: no personal data. Real site plans make it confidential, which triggers the Malaysia move | I |
| Integrations | OSM extract, GitHub, Kiro; later TomTom or HERE for calibration and Bedrock for the scenario assistant | I |
| AI in the loop | None in the simulation. Phase 2: tens of Bedrock requests a day | I |
| Team | You (CKA, CKS, AWS architect) plus Kiro agents; no on-call | G |
| Budget | AWS spend not a constraint, with a USD 200/month alarm; 100,000 Kiro credits | G, alarm level J |
| What exists | Which AWS organisation and account; your Kiro plan | U |

**The three unknowns that would most change the design**

1. **Which site, which gates, where the lorries come from.** This sets network size and run time. *Which site do we model first, where are its gates, and where do deliveries start (batching plant, quarry, yard)?*
2. **Calibration data.** Without counts or speeds, the results rank options but cannot predict queue lengths. *Is there a Traffic Impact Assessment report for the site with turning counts, or do we license TomTom or HERE speeds?*
3. **First audience.** This decides login (an IP allowlist or Cognito) and when Malaysia residency starts to matter. *Who sees results first: you, Pepper Labs or Majuzen internally, or a contractor client?*

**Shape:** none of the standard shapes fits whole. It is a parameter sweep on containers feeding a small analytics lake, so the pipeline-automation, data-engineering and ECS skills apply.

## Architecture

Everything lives in one workload account in us-east-1. There is no NAT and no public subnet, and simulation tasks have no route to the internet.

_Diagram: study workflow · 4 steps, private compute, static viewer. View it in the design doc (https://claude.ai/artifact/X2yiPbek5ejpFDWf8ricoQ)._

Render re-runs the picked variants on the same Fargate tasks. Nothing inside the VPC can reach the internet; the viewer only ever reads files.

| Layer | Choice | Why, and what was rejected |
| --- | --- | --- |
| Viewer edge | CloudFront with Origin Access Control in front of the private bucket; a WAF IP allowlist | A static app needs no server. Cognito waits for the first outside user |
| Start a study | A CLI, `sim study start <spec.yaml>`, calls Step Functions with execution name = study id | A repeated start returns the first run instead of duplicating it |
| Orchestration | Step Functions Standard; a Distributed Map over the variant list | Waits on each task (`.sync`), retries per run, caps concurrency, redrives failures. Express cannot wait on ECS |
| Compute | ECS on Fargate, one task per run, 1 vCPU and 4 GB; Fargate Spot first, on-demand as fallback | No cluster to run. AWS Batch and EKS were weighed and left out (section 12) |
| Helpers | Two Lambda functions: one expands a study into variants, one writes the study summary | Small Python jobs; no container needed |
| Data | One versioned S3 bucket; Parquet partitioned by study; Glue Data Catalog tables defined in IaC; an Athena workgroup with enforced settings and a scan limit | Runs never change after they finish, and each file has one writer. No crawler, because crawlers rewrite schemas |
| Network | One VPC with two private subnets; an S3 gateway endpoint; interface endpoints for ECR API, ECR Docker and CloudWatch Logs | Images and results move privately. About USD 45/month idle (section 8) |
| Observability | CloudWatch Logs kept 14 days; Step Functions logs at ERROR; an EventBridge rule on failed, timed-out or aborted studies emails you; an alarm on a study with zero valid runs | Covers failed, slow, never started and "succeeded with nothing" |
| Delivery | GitHub Actions with an OIDC role runs `cdk deploy` (CDK in TypeScript); CDK builds the image from `sim/`, and each run records its image digest | Agents never hold AWS credentials |

**Accounts.** This is your six-account pattern scaled down to three: Management (Organizations, no Control Tower yet), Log Archive (organisation trail, multi-Region) and one workload account, `sumo-dev`. Network, Security-Audit and Shared Services wait for client data, which is also the Control Tower trigger. Inside an existing Pepper Labs or Majuzen organisation, this is one new member account.

**Storage layout**

```
s3://sumo-sim-<account>-<region>/
  inputs/net/<site>/<version>/            network, reviewed in netedit
  inputs/demand/<site>/<version>/         background traffic
  studies/<study_id>/spec.yaml            as submitted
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
study_id: site01-night-v1
scenario:
  site: site01
  network_version: v3            # inputs/net/site01/v3
  demand_version: d2             # background traffic
  window: {start: "22:00", end: "04:00"}
personas: kl-mix-v0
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

This expands to 2 × 3 × 2 × 2 × 10 = 240 runs, plus 20 no-delivery baseline runs (closure on and off, 10 seeds).

**The workflow**

1. **Validate and expand** (Lambda). Check the spec against its JSON Schema and refuse more than 5,000 runs unless `allow_large: true` is set. Warn when a lorry over 7.5 t is scheduled into the DBKL city-centre peak ban (06:30–09:30 and 16:30–19:30). Add the baseline runs, then write `variants.jsonl`, each line keyed by a hash of its parameters and seed.
2. **Run the variants** (Distributed Map with Standard child workflows). `MaxConcurrency` = Fargate Spot vCPU quota ÷ task vCPU; `ToleratedFailurePercentage` = 5; the results list goes to S3. Each child runs its task on Fargate Spot (two retries, full jitter, 2-hour timeout), then once on on-demand Fargate if Spot still fails.
3. **Inside each task.** Fetch inputs; build delivery routes and merge background demand; write the SUMO config; run SUMO with Parquet outputs; apply the quality gate; upload outputs to fixed keys; write the run record last. The task receives S3 pointers, not parameters, because ECS container overrides cap at 8,192 characters.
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
| Outputs | An expected file is missing | The task fails outright (a hard stop, not report-only) |

**KPIs per run, compared per variant**

- **Delivery:** median and 90th-percentile travel time from origin to gate; waiting time before the gate; share arriving inside the planned window.
- **Neighbourhood:** extra delay to background traffic against the no-delivery baseline; longest queue on the gate approach; whether that queue reaches the nearest junction.
- **Trust:** the spread of each KPI across seeds. When that spread is wider than the gap between two variants, the summary says they cannot be told apart.

SUMO outputs used: trip records (tripinfo), per-edge statistics (edgeData), a lane-area detector on each gate approach, the statistics output, and trajectories (FCD) for rendered runs only. SUMO has written Parquet directly since 1.24, but the feature is marked experimental, so M2 keeps an XML-to-Parquet fallback.

## Driver personas

Malaysian driving enters the model as SUMO vehicle-type parameters, drawn per vehicle from a distribution, not as LLM agents. The library is a versioned file, `scenarios/personas/kl-mix-v0.yaml`, and every study records the version it used.

| Persona | SUMO class | Parameters that carry the behaviour (direction against SUMO's default) |
| --- | --- | --- |
| Cautious driver | passenger | Longer headway (`tau`), larger `minGap`, lower `speedFactor`, low lane-change assertiveness (`lcAssertive`) |
| Normal driver | passenger | SUMO defaults |
| Assertive driver | passenger | Shorter `tau`, higher `speedFactor`, higher `lcAssertive` and `lcPushy`, accepts smaller gaps at junctions (`jmIgnoreFoeProb`), a short red-light window (`jmDriveAfterRedTime`) |
| Motorcyclist | motorcycle | Rides abreast and filters: sublane model on, small lateral gap (`minGapLat`), free lateral alignment |
| Background lorry | truck, trailer | Lower acceleration, longer body, lorry restrictions apply |
| Delivery fleet | truck, trailer | One type per fleet: concrete mixer, rigid lorry, prime mover with low loader |

- Shares and values are unknown until calibrated. v0 uses SUMO defaults shifted in the directions above, and the viewer labels every result "uncalibrated".
- The three-way car split follows a Klang Valley study that calibrated Cautious, Normal and Aggressive logics in VISSIM. Its 23 parameters belong to a different car-following model, so they cannot be copied across.
- The sublane model (`--lateral-resolution`) is what lets motorcycles ride abreast. It slows runs; M2 measures by how much.
- LLMs can later write who travels where and when (background trip schedules). The driving itself stays parametric, which keeps 1,000 runs cheap and repeatable.

## Viewer

A static web app replays rendered runs on a 3D map and compares variants. It reads files from S3 and calls no backend.

- **Stack:** Vite and TypeScript; MapLibre GL for the map; deck.gl `TripsLayer` for moving vehicles, coloured by class; buildings extruded in 3D where OpenStreetMap has heights.
- **Basemap:** a Protomaps PMTiles extract of Malaysia in the same bucket. No third-party tile server, and it moves to the Malaysia Region unchanged. OSM attribution shows on every map.
- **Screens:** study list, then study summary (KPI table per variant, seed spread, invalid-run count, "cannot tell apart" flags), then run replay (play, pause, speed, time slider, and a gate-queue chart beside the map).
- **Data:** `summary.json` plus one binary clip per rendered run. The default clip (1 hour, 500 m) keeps a replay to tens of MB.
- **Access:** CloudFront, Origin Access Control and a WAF IP allowlist now; a Cognito user pool when the first client logs in.
- **AR/VR later** can reuse the same clips, for example through WebXR. Not in phase 1.

## Security and guardrails

Agents change code but never touch AWS. Only CI deploys, and only after you merge.

| Who or what | Can | Cannot |
| --- | --- | --- |
| Kiro agents (Web autonomous mode, CLI reviewer) | Read the repo; open branches and PRs | Merge to `main`; hold AWS credentials; change `.github/`, `AGENTS.md` or `.kiro/steering/` without your review (CODEOWNERS) |
| GitHub Actions deploy role (OIDC) | Deploy the CDK app to `sumo-dev`; push images to its ECR repo | Touch any other account; be assumed from any branch but `main` of this repo |
| Simulation task role | Read `inputs/` and `studies/`; write `results/`, `runs/` and `viewer-data/` | Reach the internet; read or write anything else |
| Step Functions role | Run the one task definition on the one cluster; invoke the two Lambdas; query its Athena workgroup | Use other clusters or buckets |
| You | Everything, through IAM Identity Center | — |

- **Encryption:** default SSE-S3 while the data is public map data and synthetic demand. A customer-managed KMS key comes with client data and the Malaysia move.
- **Budgets:** AWS Budgets alerts at USD 100 and USD 200 a month in `sumo-dev`.
- **Licences:** OpenStreetMap is ODbL, so the viewer shows attribution. TomTom or HERE data is stored only as far as its licence allows.
- **Kiro CLI in CI** runs with `--trust-tools` limited to read and search tools, never `--trust-all-tools`. Kiro's docs warn that trusting `write` also trusts file deletion. The API key lives in GitHub Secrets.
- **PR text is untrusted input** for the reviewer agent (titles, issue bodies, code comments). The reviewer reports; it never acts on what it reads.

## Cost drivers

Expect about USD 55 a month idle and USD 115–255 a month with ten 1,000-run studies. Unit prices are us-east-1 list prices from memory, not re-pulled today, so treat every figure as a range.

| Driver | Range | Basis and lever |
| --- | --- | --- |
| Fargate compute | USD 6–20 per 1,000-run study | About 330 task-hours at 1 vCPU and 4 GB; the low end is Spot, the high end on-demand. Lever: keep Spot first |
| VPC interface endpoints (3 endpoints × 2 AZs, always on) | About USD 45/month | The top idle cost. Public-subnet tasks would remove it but break the no-public-subnet rule, so it stays |
| CloudFront and WAF | About USD 6–10/month | A web ACL with one IP-set rule; viewer traffic is tiny |
| Step Functions | Under USD 1 per study | About 6 state transitions per run |
| S3, Athena, Glue Catalog | A few USD a month | 10–20 GB per study kept; KPI queries scan a few GB |
| CloudWatch Logs | Under USD 1 per study if SUMO logging stays quiet | The surprise line if per-step logging is left on |

- **The USD 200 alarm is a signal:** ten studies on Spot land near USD 115; crossing 200 usually means runs fell back to on-demand.
- **Phase 2 Bedrock** adds a usage-driven line, likely tens of USD a month at tens of requests a day.
- **Kiro credits are separate** from AWS (section 11).
- Before any figure reaches a client, run it through the cost-estimator method with prices pulled that day.

## Porting to ap-southeast-5

The core stack exists in Malaysia; three features still need an in-account test, and Bedrock is the one residency gap. Service availability and data residency are separate claims below.

| Service | In ap-southeast-5 | Basis |
| --- | --- | --- |
| ECS on Fargate | Listed | AWS Fargate Regions page, read 3 Dec 2026 |
| Fargate Spot | Not confirmed | Test in-account; the on-demand fallback already covers a gap |
| Step Functions, EventBridge Scheduler | Present | Endpoints listed, read 18 Nov 2026 |
| Distributed Map | Not confirmed | Test in-account before the first big study |
| S3, Athena, Glue, AWS Batch | Present | Verified Aug 2026 |
| ECR; interface endpoints for ECR and Logs | Not checked | Test in-account |
| Lambda | Present; Function URLs absent | Not used here |
| CloudFront | Global service | Caches at edges outside Malaysia: serve client data from the regional origin, not through the cache |
| Bedrock Claude (phase 2) | No in-region model; `global.` inference profile only | Verified Aug 2026: prompts may be processed in any commercial Region |

1. The CDK app takes the Region as context; deploy a second account and stack in ap-southeast-5.
2. Raise the Fargate vCPU quota there too: quotas are per Region.
3. Run the same golden study in both Regions with the same image digest. Matching output hashes prove the port.
4. Client site data goes to the Malaysia stack only. For the scenario assistant, either send it only study parameters (gates, times, counts), never site documents, or keep it out of client studies.

## Pre-mortem

The likeliest way this fails is a wrong road network producing confident-looking nonsense, not an AWS outage.

| Failure | How it shows | Mitigation |
| --- | --- | --- |
| OSM-derived network is wrong (missing turn lanes, wrong one-ways, merged junctions) | Teleports, gridlock, KPIs that make no sense | You review every network in netedit before it gets a version; the teleport gate catches what slips. Most of your time goes here |
| Background demand is guessed | Plausible but wrong queue lengths | Results labelled uncalibrated; compare options only until counts or speeds arrive |
| Seed noise is bigger than the gap between options | A "best" plan that is luck | At least 10 seeds; seed spread shown; "cannot tell apart" flag |
| Fargate vCPU quota starts low on the account | Map children fail or queue | Request the increase before the first big study; `MaxConcurrency` derived from the quota |
| Agent code passes its own tests but gets SUMO semantics wrong (seconds as minutes, wrong vehicle class) | Subtly wrong KPIs | A golden scenario with hand-checked KPIs in CI; you review every change to SUMO options |
| A sweep explodes (five parameters × ten values × ten seeds) | A surprise bill | The expand step refuses over 5,000 runs without an explicit flag; budget alarm |

## Building it with Kiro agents

Kiro agents do the building through pull requests in nine modules. You hold four gates: each module's spec, each PR merge, every network review, and every change to SUMO options.

**The loop, per module** (your 10→60 pipeline mapped onto Kiro)

1. **Spec (stages 30 and 40).** Kiro Web in spec mode writes `.kiro/specs/<module>/requirements.md` (the scoped spec) plus `design.md` and `tasks.md` (the plan), as a PR. Gate: you review and merge it.
2. **Execute (stages 50 and 60).** Open an issue from the "Kiro module" template and label it `kiro`. Kiro Web's autonomous mode works in its own sandbox and opens a PR that must carry `docs/50-implementations/<module>.md` and `docs/60-evidence/<module>.md` with real test output.
3. **Adversarial review.** A GitHub Action runs Kiro CLI headless with a different, pinned model and a "refute this" prompt. Autonomous mode picks its own model, so pinning the reviewer is what makes it a second opinion. It posts findings and changes nothing.
4. **Merge.** You merge; CI deploys to `sumo-dev`. Kiro Web runs up to 10 autonomous tasks at once.

| Module | Delivers | Done when |
| --- | --- | --- |
| M0 Foundation | Rules files, steering, CI skeleton, CODEOWNERS, branch protection (starter kit attached to this chat) | An empty PR goes green |
| M1 Infra baseline | CDK: VPC and endpoints, bucket, ECR, ECS, Glue and Athena, IAM roles, budgets, OIDC deploy role | CI deploys; a test task writes to S3 with no internet route |
| M2 Simulation container | Image on a pinned SUMO 1.28 build; `simkit` (assemble, run, gate, outputs); golden tiny-network test | Two golden runs hash-identical; runtime and sublane overhead recorded in evidence |
| M3 Network build | OSM extract, netconvert with pinned options, automated checks, then your netedit review | site01 v1 passes the checks and your review |
| M4 Study runner | Expand Lambda, Distributed Map, Spot-then-on-demand child, publish, summary, alerts | A repeated run changes nothing; a redrive and a duplicate start behave; every alarm fired once |
| M5 Personas and deliveries | Persona library v0, delivery scheduler, lorry-ban warning, baseline runs | The golden study shows the persona mix; the ban warning has a test |
| M6 Viewer | The app, first on fixture data, then on live studies | A golden clip replays smoothly on a laptop; KPI table matches Athena |
| M7 Render pipeline | Trajectory clips for picked runs | A rendered golden clip loads in the viewer |
| M8 Phase 2 | Calibration inputs; scenario assistant on Bedrock | Specified after phase 1 |

_Diagram: module order · 9 modules, 4 waves, 1 gate. View it in the design doc (https://claude.ai/artifact/X2yiPbek5ejpFDWf8ricoQ)._

M4 needs M1 and M2; M5 and M6 need M2's output schema; M7 needs M4 and M6. The network (M3), the personas (M5) and the replay (M7) meet at the phase 1 gate.

**Credits.** Kiro meters credits per request with no fixed price per task, and the model multiplies it. So measure M0 and M1, then extrapolate. A starting split: about half on building, a fifth on review, a fifth on rework, a tenth held back. At the USD 0.04 add-on price, 100,000 credits are worth about USD 4,000, so your review time, not the credits, sets the pace.

**One scheduled task** (Kiro Web schedules): weekly, check for a new SUMO release, bump the pin on a branch, run the golden test, and open a PR only if something changed.

## Decisions and rejected alternatives

Each choice below is the smallest one that meets the brief, with the trigger that would reopen it.

| Decision | Chosen | Rejected, and why | Revisit when |
| --- | --- | --- | --- |
| Run compute | One Fargate task per run under Step Functions | AWS Batch: queues and compute environments add nothing at 330 vCPU-hours per study. EKS with Argo: a cluster to run and patch for 1-vCPU batch jobs | Above about 5,000 vCPU-hours a month, or runs needing more than 16 vCPU or a GPU (then Batch on EC2 Spot) |
| Fan-out style | A task per run, started with `.sync` | AWS's Monte Carlo sample uses Fargate workers polling a Step Functions activity, built for 500,000 short items. At 1,000 runs of minutes each, a task per run is simpler and gives per-run logs and retries | Runs fall under about a minute each |
| Result tables | Plain Parquet, one file per run, partitions registered once per study | Iceberg: 1,000 parallel writers to one table is the multi-writer trap, and runs never change | Results need updates or deletes |
| Catalog | Tables defined in IaC | Glue crawlers: they rewrite hand-set schemas | Never for curated tables |
| Trajectories | Re-render picked runs with trajectory output on | Store trajectories for every run: gigabytes per run that nobody watches | Never, while runs stay reproducible |
| BI surface | Own static viewer | Amazon Quick: per-user pricing for 1–3 users, and it cannot replay trajectories | Stakeholders want KPI dashboards beyond the summary table |
| Driver behaviour | SUMO parameter distributions | An LLM per vehicle: the Berlin persona study needed 43 hours on 8 CPUs and 8 GPUs for a 10% sample | Never for driving; possibly for trip schedules |
| Region now | us-east-1 | ap-southeast-5 first: fewer services, and nothing here is confidential yet | The first real site plan or client schedule |
| IaC | CDK in TypeScript (assumed) | Terraform works equally well | You prefer Terraform (open question 4) |

## Open questions before approval

Five answers unblock the module specs; the first two shape M3 and M5 directly.

- [ ] Which site comes first, where are its gates, and where do deliveries start?
- [ ] Is there a Traffic Impact Assessment with turning counts for that site, or do we license TomTom or HERE speeds?
- [ ] Who sees results first: you, Pepper Labs or Majuzen internally, or a contractor client?
- [ ] CDK in TypeScript, or Terraform?
- [ ] Which AWS organisation and account owns this, Pepper Labs or Majuzen? It decides who owns the code, the data and the bill.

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
