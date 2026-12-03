# M3 Network build: requirements

Stage 30 (scoped spec). Written from the approved full spec (doc rev 113, 3 Dec 2026), `AGENTS.md` and `.kiro/steering/sumo.md`. "FS › X" cites a full-spec section by name.

**Delivers** (FS › Building it with Kiro agents, M3 row): an OSM extract per region, netconvert with pinned options, the automated checks, and your netedit review of a site's gate area.

**Done when** (same row): the golden region passes the automated checks, and you approve the golden site's gate area. The golden region is the Klang Valley (FS › Open questions, row 12). The golden site and its delivery origin are the spec's one open item, so the gate-area half of done-when waits for them (OQ-1). Everything else can be built and proven now.

EARS forms: ubiquitous ("The network build shall…"), event ("When…"), unwanted behaviour ("If…, then…"), optional feature ("Where…").

## Depends on

- **M0.** CI and the rules.
- **M2's image, for the build only** (D1). The network build runs in the simkit image, so netconvert, SUMO and sumolib are the same 1.28.0 build that runs every study. M3's build PR therefore starts after M2's build has merged its `sim/Dockerfile`. The module table lists only M0 for M3, so this is a proposed change (P1).
- **Network bundle contract.** M2 design §4.3 defines it; this spec adopts it (M2 OQ-9).

## Used by

| Module | Uses from M3 |
| --- | --- |
| M2 Simulation container | `inputs/net/<region>/<version>/`: manifest, network, per-site `gates.json` |
| M4b World layer | The region network that worlds run on; the region polygon; sites, for the session sub-network |
| M5a Population generator | The district polygons in the region file, to place households and trip ends |
| M5b Personas and deliveries | Edge and lane ids from a network version, for closures and delivery routes |
| M7 Render pipeline | The `geo_referenced` guarantee before `--fcd-output.geo` |
| You | The gate-area review pack, and the review record per site and network version |

## Not in this module

- **Running worlds or sessions, building the session sub-network, and the cut** (M4b).
- **Closures and conditions:** lane closures and flood-closed edges are M5b's. They reference edge and lane ids from a network version that M3 published.
- **Uploading to S3.** That needs AWS, so Ahmad runs it (R8.3, OQ-8).
- **Calibration against RTVM 2024 census stations** (M8). Every network is uncalibrated: speeds and lane counts come from OSM tags and SUMO's OSM typemap.
- **Swept-path or turning-circle checks** (FS › Not in phase 1).
- **Choosing the golden site or its delivery origin** (OQ-1). M3 never picks one.

## Requirements

### R1 Region definition

- **R1.1** The network build shall define the Klang Valley region as the union of the administrative boundaries of the districts FS names: Kuala Lumpur, Putrajaya, and the Selangor districts of Petaling, Klang, Gombak, Hulu Langat, Sepang and Kuala Langat. *FS › Scale › The first world*
- **R1.2** The region file `scenarios/regions/klang-valley.yaml` shall record, for each district:
  - its name as FS gives it;
  - the OSM boundary relation id, found in the extract and never typed from memory;
  - the relation's `name` and `admin_level` tags.

  *FS › Scale › The first world; AGENTS §8 (do not invent); D2*
- **R1.3** If a district name matches no boundary relation, or more than one, in the extract, then the build shall stop and name the district. *FS silent; AGENTS §11 rule 6; OQ-15*
- **R1.4** The region file shall be the single source for the region's polygon, so that M4b and M5a read the same boundary. *FS › Scale (a world is one region); FS › Driver personas › Who (districts)*

### R2 OSM extract

- **R2.1** The network build shall record the extract's source URL, its SHA-256, and the OSM data timestamp read from the file, in the region file and in the bundle's `build.json`. *FS › Scale › Networks for any location (built from an OpenStreetMap extract); AGENTS §8 (inputs immutable once versioned); OQ-2*
- **R2.2** If the extract's SHA-256 differs from the one in the region file, then the build shall stop before netconvert runs. *AGENTS §8, §9*
- **R2.3** The network build shall clip the extract to the region polygon, keeping every way that crosses the boundary whole. *FS › Scale › Networks for any location; D3*
- **R2.4** Every network bundle shall carry the OpenStreetMap attribution and the ODbL licence notice. *FS › Security and guardrails (Licences); FS › Workload brief (Classification)*

### R3 netconvert on pinned options

- **R3.1** The network build shall run SUMO 1.28.0's netconvert from the simkit image, with every option taken from one committed options file. *FS › Scale › Networks for any location ("netconvert on pinned options"); AGENTS §3; sumo.md*
- **R3.2** The options file shall set left-hand traffic, because Malaysia drives on the left. *FS silent; netconvert's default is right-hand traffic; D8*
- **R3.3** The options file shall write the network with a geographic projection recorded in its `<location>` element, and shall keep the OSM way ids on the edges (`--output.original-names`). *FS › Scale › Networks for any location (geo-referenced); D6*
- **R3.4** Every netconvert option shall be confirmed against `netconvert --help` in the pinned image, and listed in the build PR as a SUMO option change. *sumo.md (confirm every option); AGENTS §11 rule 2; FS › Building it with Kiro agents (SUMO option changes are your gate)*
- **R3.5** When the same extract and options file are built twice, the networks shall be identical, apart from netconvert's generated header comment. *FS › How a study runs › Re-run rules (a run depends on the network version); AGENTS §4*
- **R3.6** The network build shall record netconvert's warning count and the first warnings in `build.json`, never in the logs in bulk. *AGENTS §9 (logs: never dump XML)*

### R4 Automated checks

- **R4.1** The network build shall run four checks on every network and write each one's verdict, measured values and threshold to `checks.json`:
  - islands;
  - connections and dead ends;
  - the empty-network test run;
  - geo-referencing.

  *FS › Scale › Networks for any location*
- **R4.2 Islands.** The check shall fail when the edges of the main road classes form more than one weakly connected component, ignoring components shorter in total than the configured minimum length. *FS (first bullet: "No disconnected islands on the main road classes"); OQ-4, OQ-6*
- **R4.3 Connections.** The check shall fail when a non-internal edge that has successor edges at its end junction has no outgoing connection. That is a junction a vehicle cannot pass. *FS (second bullet: "Every junction has connections")*
- **R4.4 Dead ends.** The check shall fail when an edge of a two-way road in the configured scope ends at a dead-end junction inside the region polygon. Dead ends outside the polygon, where clipped ways end, are exempt. *FS (second bullet: "no dead ends on two-way roads"); D3; OQ-5*
- **R4.5 Empty-network test run.** The check shall run SUMO on the network with a light synthetic test load, seeded, and shall fail if the statistic output shows any teleport. *FS (third bullet: "An empty-network test run finishes with zero teleports"); OQ-7*
- **R4.6 Geo-referencing.** The check shall fail if the network's `<location>` has no geographic projection. It shall also fail if converting sampled junctions back to longitude and latitude misses their OSM node coordinates by more than the configured tolerance. *FS (fourth bullet); AGENTS §9 (`--fcd-output.geo` writes x/y on a network that is not geo-referenced)*
- **R4.7** The checks shall never modify the network. *FS › Pre-mortem (a wrong network produces confident-looking nonsense); D4*
- **R4.8** If any check fails, then the build shall write no network bundle, and shall exit non-zero with the failing checks named. *FS › Scale › Networks for any location ("automated checks gate each network"); FS › Architecture › Storage layout ("passed the automated checks")*
- **R4.9** The check thresholds and scopes shall come from the region file, and `checks.json` shall record the values used. *FS silent; AGENTS §8 (no invented numbers); OQ-4–OQ-7*

### R5 Network bundle

- **R5.1** When every check passes, the build shall write the bundle `inputs/net/<region>/<version>/` in M2's contract:
  - `manifest.json`, with a SHA-256 for every file;
  - `net.net.xml.gz`;
  - `sites/<site>/gates.json` for each defined site;
  - plus `build.json`, `checks.json` and `ATTRIBUTION.txt`.

  *FS › Architecture › Storage layout; M2 design §4.3*
- **R5.2** The manifest's `geo_referenced` flag shall be `true` only when the geo check passed, which every published bundle requires. *FS › Scale › Networks for any location; M2 R2.8*
- **R5.3** `build.json` shall record:
  - the region file's hash;
  - the extract's URL, SHA-256 and OSM timestamp;
  - the options file and its hash;
  - the netconvert version read from the binary;
  - the osmium version;
  - the build host's CPU architecture;
  - the wall time and peak memory.

  *AGENTS §4 (a run depends on the network version), §8*
- **R5.4** If the target version already exists, then the build shall refuse to write it. A change of extract, options or region means a new version. *AGENTS §8 ("a change is a new version")*

### R6 Sites and gates

- **R6.1** A site file `scenarios/sites/<site>.yaml` shall define each gate approach by OSM way ids, direction and detector length. That stays stable across rebuilds, unlike SUMO edge ids. *FS › Scale (sessions per site); AGENTS §5 (`scenarios/sites/`); D6*
- **R6.2** When a network version is built, the build shall resolve each site's gate approaches to lane sequences, and write `sites/<site>/gates.json` in M2's contract. *M2 design §4.3*
- **R6.3** If a gate approach's OSM ways are missing from the network, or do not form a continuous lane sequence of the stated length, then the build shall fail and name the site and approach. *AGENTS §9; FS › Pre-mortem*
- **R6.4** Where no site is defined, the build shall publish the region network with an empty `sites` list. *FS › Open questions (golden site still open)*

### R7 Gate-area review

- **R7.1** When asked for a review pack for a site and network version, the build shall write:
  - a cropped network around the site's gates, for netedit;
  - a checklist covering the failure modes in FS › Pre-mortem: turn lanes, one-way directions, merged junctions, lane counts, signals, gate connections.

  *FS › Scale › Networks for any location ("you review only a site's gate area in netedit"); FS › Pre-mortem; OQ-9*
- **R7.2** A review record `scenarios/sites/<site>/review-<network_version>.md` shall hold:
  - the checklist outcome;
  - the reviewer;
  - the date;
  - the network bundle's manifest hash.

  Only Ahmad writes or approves it. *FS › Building it with Kiro agents (every gate-area review is one of your four gates)*
- **R7.3** The build shall never mark a gate area approved. *FS › Building it with Kiro agents; AGENTS §6*

### R8 Running without AWS

- **R8.1** The network build shall run in `docker run` against local folders, with no AWS credentials. *CLAUDE.md, "No AWS from this machine"; AGENTS §10*
- **R8.2** Only fetching the OSM extract shall need network access. Every other step shall run under `docker run --network none`. *FS › Architecture (no internet for tasks); AGENTS §11 rule 3*
- **R8.3** The repository shall carry an upload script for Ahmad. Its header shall say that agents never run it. It shall refuse to overwrite an existing version in the bucket. *AGENTS §8; CLAUDE.md*

### R9 Tests

- **R9.1** The check logic shall have unit tests that run on the CI host without SUMO, on small committed network fixtures. *AGENTS §7; `ci.yml` (`pytest sim/tests -m "not golden"`)*
- **R9.2** A golden test inside the image shall build a synthetic OSM fixture end to end. It shall assert that the clean fixture passes every check, and that each broken fixture fails exactly the check it was broken for. *AGENTS §7; FS › Pre-mortem*
- **R9.3** The golden test shall build the clean fixture twice and assert the networks are identical apart from the header comment (R3.5). *AGENTS §4*

### R10 Measurements

- **R10.1** The evidence shall record the Klang Valley build's results:
  - netconvert wall time and peak memory;
  - network size (edges, junctions, kilometres by road class, signals);
  - bundle size;
  - every check's result.

  A failing check is reported as found, not tuned away. *FS › Workload brief (What exists: unknown); FS › Pre-mortem*

## Decisions (please confirm)

| # | Decision | Why |
| --- | --- | --- |
| D1 | **The build lives in simkit.** M3's code goes in `sim/simkit/net/` and runs in the simkit image, as `simkit net …`. | The same netconvert and SUMO 1.28.0 build the network and run it. CI already runs `pytest -m golden` in that image, so the network checks get CI coverage without a CI change. The cost: M3's build waits for M2's Dockerfile (P1). |
| D2 | **Boundary relations are looked up, not recalled.** District relation ids are found in the extract by name and recorded in the region file with their tags. | AGENTS §8: nothing invented. Names vary ("Hulu Langat"/"Ulu Langat"), so the lookup stops on any ambiguity (R1.3). |
| D3 | **Clip keeping crossing ways whole** (osmium `extract` with the complete-ways strategy). Dead ends outside the polygon are exempt. | Roads that leave the region would otherwise end in artificial dead ends inside it. The exemption needs no distance threshold. |
| D4 | **Checks never repair.** No `--keep-edges.components` and no `--remove-edges.isolated`: an island fails the build instead of disappearing. | Auto-removal would silently delete real roads cut off by a mis-tagged bridge, which is the "confident-looking nonsense" in FS › Pre-mortem. |
| D5 | **Versions** are `v1`, `v2`, … per region, matching FS's `network_version: v1`. A version is written only when every check passes, and never overwritten. | AGENTS §8. |
| D6 | **Gates are anchored to OSM way ids**, kept on edges by `--output.original-names` and resolved to lane ids per build. | SUMO edge ids change when options or the extract change; OSM way ids mostly do not. |
| D7 | **The empty-network test run uses a synthetic test load**, generated by SUMO's `randomTrips.py` with a fixed seed. It is labelled test data, not traffic data. | FS wants a run that finds broken junctions. With zero vehicles nothing can teleport, so "empty" must mean lightly loaded (OQ-7 sets the load). |
| D8 | **Left-hand traffic** (`--lefthand true`). | Malaysia drives on the left. netconvert's default is right-hand traffic, which would mirror every turn and lane change. |

## Open questions

| # | Question | Until answered |
| --- | --- | --- |
| OQ-1 | **The golden site and its delivery origin** (FS's one open item). | No site files. The Klang Valley network is published with `sites: []`. The site/gate path is proven on the synthetic fixture. The gate-area review, and that half of done-when, wait. |
| OQ-2 | **Extract source and pin.** Which source? Geofabrik's Malaysia, Singapore and Brunei extract is the usual one. And should a copy of the exact file be kept, given that `-latest` changes daily? | The build accepts any URL. The region file pins it by SHA-256 and OSM timestamp, and the clipped extract goes into the bundle (OQ-13). |
| OQ-3 | **Which roads to import.** Every road a vehicle may use, including residential and service roads, or a coarser set for worlds? FS uses one network for worlds and sessions (MESO "reads the same input files"). | Every road a passenger car, motorcycle, truck, delivery van or bus may use (`--keep-edges.by-vclass`). Size is reported (R10.1). |
| OQ-4 | **Main road classes** for the island and dead-end checks. | `motorway`, `trunk`, `primary`, `secondary`, `tertiary` and their `_link` types. |
| OQ-5 | **Dead-end scope.** Real cul-de-sacs are dead ends on two-way roads. Apply the rule to the main classes only, or to every road? | Main classes fail the check. Dead ends on other roads are counted and listed in `checks.json`, not failed. |
| OQ-6 | **Island tolerance.** Does any island fail, or only islands above a minimum total length? | Any island fails (minimum 0 m). |
| OQ-7 | **Test-run load.** How light is "empty", and for how long? | One test vehicle per 10 s for one simulated hour, from `randomTrips.py` with `--validate` and a fixed seed. This is a test parameter to question, not traffic data. |
| OQ-8 | **Where the build runs and how bundles reach S3.** On Ahmad's machine with the upload script, or in a CI workflow with its own narrow role (a `.github/` change, yours to make)? | Locally in Docker; Ahmad uploads. |
| OQ-9 | **Review-pack crop size.** How far around the gates? FS sets the session buffer "in config" without a value (M4b). | A configurable radius, with no default value. The review pack needs it on the command line. |
| OQ-10 | **Typemap defaults.** Where OSM lacks `maxspeed` or `lanes`, SUMO's OSM typemap fills in defaults that come from no Malaysian source. Keep them (labelled uncalibrated), or supply a Malaysian typemap with cited values? | SUMO's default typemap, recorded in `build.json`. |
| OQ-11 | **Network bundle contract.** Adopt M2 design §4.3 as written? | Adopted. |
| OQ-12 | **Traffic signals.** Guess signals where OSM tags are missing (`--tls.guess-signals`)? Which program type: netconvert's default `static`, or `actuated`? | Signals from OSM tags only; `static` programs. Signal count reported. |
| OQ-13 | **Store the clipped extract in the bundle?** It makes a version rebuildable, at the cost of size. | Yes, as `source/region.osm.pbf`. |
| OQ-14 | **Who enforces "review before results go to a user"?** FS says the gate-area review comes before results go to a user, but the module that publishes to users (M4's summary or M6) is not named. | M3 writes the review record. Enforcement is proposed for M6 (P3). |
| OQ-15 | **District matching.** Kuala Lumpur and Putrajaya are federal territories; the six Selangor districts sit at a different OSM administrative level. Which admin levels count? | Match by name, accepting any `boundary=administrative` relation. Stop on zero or several matches (R1.3). |

## Proposed changes to the full spec or rules

- **P1:** FS › Building it with Kiro agents, module order: M3 needs M2's image for its build (D1).
- **P2:** Add `scenarios/regions/` to the AGENTS §5 project structure, as the single source for region polygons (R1.4).
- **P3:** Name the module that refuses to show a site's results to a user before its gate-area review is recorded (OQ-14). The suggestion is M6.
- **P4:** Add a silent failure to AGENTS §9: **right-hand traffic by default.** netconvert builds right-hand networks unless told otherwise. A Malaysian network built that way runs without error, with every turn mirrored.
