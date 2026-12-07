# M3 Network build: requirements

Stage 30 (scoped spec). Written from the approved full spec (doc rev 113, 3 Dec 2026), `AGENTS.md` and `.kiro/steering/sumo.md`. "FS › X" cites a full-spec section by name.

Amended on 7 Dec 2026, before the build. The amendment checks the spec against M2's and M4's merged code, Kiro's review of PR #4, and three independent Claude reviews: one against the code, one on SUMO and osmium semantics (read from SUMO 1.28.0's source), and one of the revised spec against the build's code. Changed: R1.4, R2.1, R2.3, R3.1, R3.3, R3.5, R4.2–R4.6, R4.8, R5.1, R5.3, R5.4, R6.1, R6.3, R6.5, R8.1, R8.3, R9.2, R10.1, D3, D9, D10; OQ-2, OQ-3, OQ-5, OQ-7, OQ-8, OQ-12, OQ-15; new OQ-16 to OQ-19 and P5.

**Delivers** (FS › Building it with Kiro agents, M3 row): an OSM extract per region, netconvert with pinned options, the automated checks, and your netedit review of a site's gate area.

**Done when** (same row): the golden region passes the automated checks, and you approve the golden site's gate area. The golden region is the Klang Valley (FS › Open questions, row 12). The golden site and its delivery origin are the spec's one open item, so the gate-area half of done-when waits for them (OQ-1). Everything else can be built and proven now.

EARS forms: ubiquitous ("The network build shall…"), event ("When…"), unwanted behaviour ("If…, then…"), optional feature ("Where…").

## Depends on

- **M0.** CI and the rules.
- **M2's image, for the build only** (D1). The network build runs in the simkit image, so netconvert, SUMO and sumolib are the same 1.28.0 build that runs every study. M2's build merged in PR #6 (follow-ups #7, #8, #10). The module table lists only M0 for M3, so this is a proposed change (P1).
- **Network bundle contract.** M2 design §4.3 defines it; this spec adopts it (M2 OQ-9). M2's code is the contract, not only its spec:
  - `NetworkManifest` and `GateApproach` in `sim/simkit/models.py` forbid extra fields;
  - `bundles.fetch` downloads and hash-checks every file the manifest lists, on every run;
  - `sim/simkit/errors.py` holds the exit codes, where M4 took 7 for a run's deadline.
- **This amendment.** Its spec PR merges before M3's build PR opens.

## Used by

| Module | Uses from M3 |
| --- | --- |
| M2 Simulation container | `inputs/net/<region>/<version>/`: manifest, network, per-site `gates.json` |
| M4b World layer | The region network that worlds run on; the region polygon (`region.geojson`); sites, for the session sub-network |
| M5a Population generator | The district polygons in the bundle's `region.geojson`, to place households and trip ends |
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
- **R1.3** If a district name matches no boundary relation, or more than one, in the extract, then the build shall stop, name the district, and list the candidate relations with their `name`, `name:en`, `name:ms` and `admin_level`. *FS silent; AGENTS §11 rule 6; OQ-15*
- **R1.4** The region file shall be the single source for which boundary relations make the region. Each network bundle shall carry the districts' polygons as `region.geojson`, so that M4b and M5a read the same boundary without the source extract. *FS › Scale (a world is one region); FS › Driver personas › Who (districts)*

### R2 OSM extract

- **R2.1** The network build shall record the extract's source URL, its SHA-256, and the OSM data timestamp read from the file, in the bundle's `build.json`. `simkit net check-region --write` records the same pin in a copy of the region file. *FS › Scale › Networks for any location (built from an OpenStreetMap extract); AGENTS §8 (inputs immutable once versioned); OQ-2*
- **R2.2** If the region file pins no extract, or the extract's SHA-256 differs from the pinned one, then the build shall stop before netconvert runs. *AGENTS §8, §9*
- **R2.3** The network build shall clip the extract to the region's districts, keeping every way that crosses a boundary whole. *FS › Scale › Networks for any location; D3*
- **R2.4** Every network bundle shall carry the OpenStreetMap attribution and the ODbL licence notice. *FS › Security and guardrails (Licences); FS › Workload brief (Classification)*

### R3 netconvert on pinned options

- **R3.1** The network build shall run SUMO 1.28.0's netconvert from the simkit image, with every option taken from one committed options file. Only the input and output file paths come from the command line. *FS › Scale › Networks for any location ("netconvert on pinned options"); AGENTS §3; sumo.md*
- **R3.2** The options file shall set left-hand traffic, because Malaysia drives on the left. *FS silent; netconvert's default is right-hand traffic; D8*
- **R3.3** The options file shall write the network with a geographic projection recorded in its `<location>` element, and shall keep the OSM way ids on the lanes (`--output.original-names`, as each lane's `origId` parameter). *FS › Scale › Networks for any location (geo-referenced); D6*
- **R3.4** Every option of netconvert, SUMO, duarouter, `randomTrips.py` and osmium that the build uses shall be confirmed against the tool's `--help` in the pinned image, and listed in the build PR as a SUMO option change. *sumo.md (confirm every option); AGENTS §11 rule 2; FS › Building it with Kiro agents (SUMO option changes are your gate)*
- **R3.5** When the same extract and options file are built twice, the bundle's network file shall be identical byte for byte. The build removes netconvert's generated header comment (its date and options; `build.json` keeps the options) and gzips with mtime 0, as M2's golden bundles do (`sim/tools/build_golden.py`). *FS › How a study runs › Re-run rules (a run depends on the network version); AGENTS §4*
- **R3.6** The network build shall record netconvert's warning count and the first warnings in `build.json`, never in the logs in bulk. *AGENTS §9 (logs: never dump XML)*

### R4 Automated checks

- **R4.1** The network build shall run FS's four checks on every network and write each one's verdict, measured values and threshold to `checks.json`, as five entries (connections and dead ends are separate):
  - islands;
  - connections and dead ends;
  - the empty-network test run;
  - geo-referencing.

  `checks.json` holds only what the network and the settings decide, so two builds of the same inputs write the same bytes; timings and memory go to `build.json`. *FS › Scale › Networks for any location*
- **R4.2 Islands.** The check shall fail when a main-class edge lies outside the network's largest weakly connected component, in a component that lies wholly inside the region polygon and is longer in total than the configured minimum. Components are taken over the whole imported network, so a main road joined to the rest only through minor roads is not an island. A component with a junction outside the polygon is where the clip cut a road off (D3): it is listed, not failed. The check also reports the network's strongly connected components, which show one-way traps. *FS (first bullet: "No disconnected islands on the main road classes"); D3; OQ-4, OQ-6*
- **R4.3 Connections.** The check shall fail when an edge has a way on at its end junction (an edge leaving it other than its own reverse) but no connection to any of those ways on. That is a junction a vehicle cannot pass. A connection counts by where it leads, not by its direction code: the turnaround onto the edge's own reverse, which netconvert adds by default and OSM turn restrictions leave in place, does not count; the link netconvert writes onto the other carriageway at the end of a dual carriageway, also coded as a turnaround (`dir` "T" in a left-hand network), does. *FS (second bullet: "Every junction has connections")*
- **R4.4 Dead ends.** The check shall fail when a two-way edge of a road in the configured scope leads to a dead end inside the region polygon. A dead end is where nothing leaves the edge's end junction except the edge's own reverse; netconvert types the end of a two-way road `priority` with a turnaround, not `dead_end`. Dead ends outside the polygon, where clipped ways end, are exempt. One-way edges in scope that end at a dead end inside the polygon are counted and listed, not failed: FS names two-way roads only. *FS (second bullet: "no dead ends on two-way roads"); D3; OQ-5*
- **R4.5 Empty-network test run.** The check shall run SUMO on the network with a light synthetic test load, seeded, and shall fail if the statistic output shows any teleport or no vehicle was inserted. Test trips are generated without validation and then route-checked with duarouter, so the check can report the trips the network could not route; it also reports the vehicles still waiting or running at the end. These are reported, not failed, so a load that mostly never entered is visible. *FS (third bullet: "An empty-network test run finishes with zero teleports"); AGENTS §9 (insertion backlog); OQ-7*
- **R4.6 Geo-referencing.** The check shall fail if the network's `<location>` has no UTM WGS84 projection. It shall also fail if converting sampled junctions back to longitude and latitude misses their OSM node coordinates by more than the configured tolerance, if a sampled node is missing from the extract, or if no junction can be sampled. The conversion needs no new dependency (D10). *FS (fourth bullet); AGENTS §9 (`--fcd-output.geo` writes x/y on a network that is not geo-referenced); OQ-16*
- **R4.7** The checks shall never modify the network. *FS › Pre-mortem (a wrong network produces confident-looking nonsense); D4*
- **R4.8** If any check fails, then the build shall write no network bundle, keep `checks.json` and `build.json` in its work folder, and exit 8 with the failing checks named. Exit 7 is M4's deadline (`sim/simkit/errors.py`). *FS › Scale › Networks for any location ("automated checks gate each network"); FS › Architecture › Storage layout ("passed the automated checks")*
- **R4.9** The check thresholds and scopes shall come from the region file, and `checks.json` shall record the values used. *FS silent; AGENTS §8 (no invented numbers); OQ-4–OQ-7, OQ-16*

### R5 Network bundle

- **R5.1** When every check passes, the build shall write the bundle `inputs/net/<region>/<version>/` in M2's contract:
  - `manifest.json`, with exactly the seven fields of M2's `NetworkManifest`;
  - `net.net.xml.gz`;
  - `sites/<site>/gates.json` for each site given;
  - plus `region.geojson`, `build.json`, `checks.json`, `ATTRIBUTION.txt` and `source/region.osm.pbf`.

  The manifest's `sha256` covers every file except `source/region.osm.pbf`, whose hash `build.json` records. M2 downloads every file the manifest hashes on every run, and no run needs the extract. *FS › Architecture › Storage layout; M2 design §4.3; `sim/simkit/bundles.py`*
- **R5.2** The manifest's `geo_referenced` flag shall be `true` only when the geo check passed, which every published bundle requires. *FS › Scale › Networks for any location; M2 R2.8*
- **R5.3** `build.json` shall record:
  - the region file's hash and the districts' relations;
  - the extract's URL, SHA-256 and OSM timestamp, and the clipped extract's SHA-256;
  - the options file and its hash, and the type file it names, with its path and hash;
  - the netconvert and osmium versions;
  - the build host's CPU architecture, model and floating-point feature flags (FMA, AVX);
  - netconvert's own wall time (s) and peak memory (MiB), measured on the netconvert process alone, and the same for each test-run tool;
  - the network's size: edges, junctions, signalised junctions (typed `traffic_light…`), signal programs (`tlLogic`, fewer under `--tls.join`), and kilometres by edge type.

  *AGENTS §4 (a run depends on the network version), §8; R10.1*
- **R5.4** If the target version already exists, then the build shall refuse to write it, before any work starts. A change of extract, options, region or sites means a new version. *AGENTS §8 ("a change is a new version"); M2's manifest lists the sites; OQ-17*

### R6 Sites and gates

- **R6.1** A site file `scenarios/sites/<site>.yaml` shall define each gate approach by OSM way ids, direction and detector length, and optionally the gate's OSM node (`end_node`) when the gate is not at the end of the last way. These stay stable across rebuilds, unlike SUMO edge ids. *FS › Scale (sessions per site); AGENTS §5 (`scenarios/sites/`); D6*
- **R6.2** When a network version is built, the build shall resolve each site's gate approaches to lane sequences, and write `sites/<site>/gates.json` in M2's contract. *M2 design §4.3*
- **R6.3** If a gate approach's OSM ways are missing from the network, do not form one continuous road in the stated direction, end at a gate node that is not a junction of the network (merged by `--geometry.remove` or joined by `--junctions.join`), or do not give a lane sequence of the stated length whose lanes connect lane to lane, then the build shall fail and name the site and approach. *AGENTS §9; FS › Pre-mortem*
- **R6.4** Where no site is given, the build shall publish the region network with an empty `sites` list. *FS › Open questions (golden site still open)*
- **R6.5** The build shall take its site files on the command line, and refuse a site of another region or a site given twice. *FS silent*

### R7 Gate-area review

- **R7.1** When asked for a review pack for a site and network version, the build shall write:
  - a cropped network around the site's gates, for netedit;
  - a checklist covering the failure modes in FS › Pre-mortem: turn lanes, one-way directions, merged junctions, lane counts, signals (including signals OSM tags on approach nodes, OQ-12, and signals at the crop's edge, which netconvert recomputes), gate connections.

  *FS › Scale › Networks for any location ("you review only a site's gate area in netedit"); FS › Pre-mortem; OQ-9*
- **R7.2** A review record `scenarios/sites/<site>/review-<network_version>.md` shall hold:
  - the checklist outcome;
  - the reviewer;
  - the date;
  - the network bundle's manifest hash.

  Only Ahmad writes or approves it. *FS › Building it with Kiro agents (every gate-area review is one of your four gates)*
- **R7.3** The build shall never mark a gate area approved. *FS › Building it with Kiro agents; AGENTS §6*

### R8 Running without AWS

- **R8.1** The network build shall run in `docker run` against local folders, with no AWS credentials, and refuse an output that is not a local folder. *CLAUDE.md, "No AWS from this machine"; AGENTS §10; M2 R2.6; P5*
- **R8.2** Only fetching the OSM extract shall need network access. Every other step shall run under `docker run --network none`. *FS › Architecture (no internet for tasks); AGENTS §11 rule 3*
- **R8.3** The repository shall carry an upload script for Ahmad. Its header shall say that agents never run it. It shall:
  - refuse a bundle whose `net.net.xml.gz` SHA-256 differs from the one given on its command line, whose manifest names another region or version, whose files no longer match their manifest and `build.json` hashes, or whose folder holds any other file;
  - refuse to overwrite an existing version in the bucket, and go on only when the bucket answers "404 Not Found" for the version's manifest;
  - upload the manifest last.

  *AGENTS §8; CLAUDE.md; D9*

### R9 Tests

- **R9.1** The check logic shall have unit tests that run on the CI host without SUMO or osmium, on small committed network fixtures and their synthetic OSM sources, read in pure Python. *AGENTS §7; `ci.yml` (`pytest sim/tests -m "not golden"`)*
- **R9.2** A golden test inside the image shall build a synthetic OSM fixture end to end. It shall assert that the clean fixture passes every check, and that each broken fixture fails exactly the check it was broken for. It shall also show the stops of R1.3, R2.2 and R5.4. *AGENTS §7; FS › Pre-mortem*
- **R9.3** The golden test shall build the clean fixture twice and assert the bundles' network file, gates, `region.geojson` and `checks.json` are identical byte for byte (R3.5). *AGENTS §4*

### R10 Measurements

- **R10.1** The evidence shall record the Klang Valley build's results:
  - netconvert wall time and peak memory;
  - network size (edges, junctions, kilometres by road class, signals);
  - bundle size;
  - every check's result.

  A failing check is reported as found, not tuned away. A Kiro worker task makes this run (D9). *FS › Scale › Networks for any location ("automated checks gate each network"); FS › Pre-mortem; AGENTS §6 (Kiro: worker tasks only)*

## Decisions (please confirm)

| # | Decision | Why |
| --- | --- | --- |
| D1 | **The build lives in simkit.** M3's code goes in `sim/simkit/net/` and runs in the simkit image, as `simkit net …`. | The same netconvert and SUMO 1.28.0 build the network and run it. CI already runs `pytest -m golden` in that image, so the network checks get CI coverage without a CI change. The cost: M3's build waits for M2's Dockerfile (P1). |
| D2 | **Boundary relations are looked up, not recalled.** District relation ids are found in the extract by name and recorded in the region file with their tags. | AGENTS §8: nothing invented. Names vary ("Hulu Langat"/"Ulu Langat"), so the lookup stops on any ambiguity (R1.3). |
| D3 | **Clip keeping crossing ways whole**: one osmium `extract` per district with the complete-ways strategy, all in one osmium run (one config file), then `osmium merge`. Dead ends and cut-off components outside the polygon are exempt. | Roads that leave the region would otherwise end in artificial dead ends inside it. osmium reads only the first feature of a GeoJSON polygon file and leaves overlapping parts of one multipolygon undefined, so the districts are never folded into one polygon. The exemption needs no distance threshold. |
| D4 | **Checks never repair.** No `--keep-edges.components` and no `--remove-edges.isolated`: an island fails the build instead of disappearing. | Auto-removal would silently delete real roads cut off by a mis-tagged bridge, which is the "confident-looking nonsense" in FS › Pre-mortem. |
| D5 | **Versions** are `v1`, `v2`, … per region, matching FS's `network_version: v1`. A version is written only when every check passes, and never overwritten. | AGENTS §8. |
| D6 | **Gates are anchored to OSM way ids**, kept on lanes by `--output.original-names` and resolved to lane ids per build. | SUMO edge ids change when options or the extract change; OSM way ids mostly do not. |
| D7 | **The empty-network test run uses a synthetic test load**, generated by SUMO's `randomTrips.py` with a fixed seed. It is labelled test data, not traffic data. | FS wants a run that finds broken junctions. With zero vehicles nothing can teleport, so "empty" must mean lightly loaded (OQ-7 sets the load). |
| D8 | **Left-hand traffic** (`--lefthand true`). | Malaysia drives on the left. netconvert's default is right-hand traffic, which would mirror every turn and lane change. |
| D9 | **Kiro runs the real region; Ahmad rebuilds it to upload.** After the build PR merges and OQ-2 is answered, Claude Code writes one Kiro worker task. Kiro: fetches the extract; runs `check-region --write`, which writes a pinned copy of the region file under `kiro-runs/<issue>/`; and builds Klang Valley v1 from that copy. Kiro's PR carries the pinned region file, the figures, `checks.json`, `build.json`, the manifest and the bundle's `region.geojson` (the district polygons M5a and M4b need; a few MB), never the network or the extract. Claude Code reviews Kiro's PR, checking the matched admin levels (one level for the six Selangor districts, one for the two federal territories), and commits the pinned region file as is, and the polygons as `scenarios/regions/klang-valley.geojson` with the ODbL attribution (task 14). `--write` drops the region file's comments; design §3 documents its fields. Region files keep LF endings on every checkout (`scenarios/regions/.gitattributes`). Ahmad rebuilds from it and the same extract, and the upload script refuses unless his `net.net.xml.gz` has the SHA-256 in Kiro's manifest. | AGENTS §6: data collection and runs are Kiro's. A Kiro PR cannot carry a bundle of this size. The network file is what runs use, and R3.5 makes it byte-identical across rebuilds. `build.json` holds timings and host facts, so it differs between the two builds and is not compared. A match also proves determinism on real data, across machines. |
| D10 | **simkit inverts the UTM projection itself** for the geo check: the WGS84 transverse Mercator series, in pure Python. | `sumolib`'s `convertXY2LonLat` imports `pyproj`, which neither the image nor the CI host has, and AGENTS §3 pins the stack. An independent inverse also makes the round trip a real check of netconvert's projection. |

## Open questions

| # | Question | Until answered |
| --- | --- | --- |
| OQ-1 | **The golden site and its delivery origin** (FS's one open item). | No site files. The Klang Valley network is published with `sites: []`. The site/gate path is proven on the synthetic fixture. The gate-area review, and that half of done-when, wait. |
| OQ-2 | **Extract source and pin.** Which source? Geofabrik's Malaysia, Singapore and Brunei extract is the usual one. And should a copy of the exact file be kept, given that `-latest` changes daily? Ahmad's rebuild for upload (D9) needs the same file Kiro used. | The build accepts any URL. The region file pins it by SHA-256 and OSM timestamp, and the clipped extract goes into the bundle (OQ-13). The Kiro task (D9) is not written until this is answered: the URL is a decision Kiro may not make. |
| OQ-3 | **Which roads to import.** Every road a vehicle may use, including residential and service roads, or a coarser set for worlds? FS uses one network for worlds and sessions (MESO "reads the same input files"). | Every road open to one of the project's vehicle classes in sumo.md (`passenger`, `motorcycle`, `truck`, `trailer`, `bus`) or to `delivery` (`--keep-edges.by-vclass`). `delivery` keeps service roads (OQ-19). Size is reported (R10.1). |
| OQ-4 | **Main road classes** for the island and dead-end checks. | `motorway`, `trunk`, `primary`, `secondary`, `tertiary` and their `_link` types. |
| OQ-5 | **Dead-end scope.** Real cul-de-sacs are dead ends on two-way roads. Apply the rule to the main classes only, or to every road? | Main classes fail the check. Dead ends on other roads, and one-way main roads ending at a dead end inside the polygon, are counted and listed in `checks.json`, not failed. Should a one-way dead end fail too? A vehicle that enters one can only teleport out. |
| OQ-6 | **Island tolerance.** Does any island fail, or only islands above a minimum total length? | Any island with a main-class road fails (minimum 0 m). Components cut off by the clip are listed, not failed (R4.2). |
| OQ-7 | **Test-run load.** How light is "empty", and for how long? | One test vehicle per 10 s for one simulated hour, from `randomTrips.py` with a fixed seed, route-checked by duarouter; the run is capped at one more hour (`end_extra_s`). Test parameters to question, not traffic data. Unroutable trips and vehicles still waiting or running at the end are reported, not failed (R4.5). |
| OQ-8 | **Where the build runs and how bundles reach S3.** On Ahmad's machine with the upload script, or in a CI workflow with its own narrow role (a `.github/` change, yours to make)? | Locally in Docker. Kiro makes the first Klang Valley run; Ahmad rebuilds and uploads (D9). |
| OQ-9 | **Review-pack crop size.** How far around the gates? FS sets the session buffer "in config" without a value (M4b). | A configurable radius, with no default value. The review pack needs it on the command line. |
| OQ-10 | **Typemap defaults.** Where OSM lacks `maxspeed` or `lanes`, SUMO's OSM typemap fills in defaults that come from no Malaysian source. Keep them (labelled uncalibrated), or supply a Malaysian typemap with cited values? | SUMO's default typemap, recorded in `build.json`. |
| OQ-11 | **Network bundle contract.** Adopt M2 design §4.3 as written? | Adopted. |
| OQ-12 | **Traffic signals.** OSM often tags a signal on the approach nodes before an intersection rather than on the intersection itself. Without `--tls.guess-signals`, netconvert makes those nodes mid-block signals and leaves the intersection unsignalised. SUMO's OSM import page recommends `--tls.guess-signals --tls.discard-simple --tls.join`. Set those two as well? Guess signals where OSM has none (`--tls.guess`)? Which program type: netconvert's default `static`, or `actuated`? | `--tls.join` only; signals from OSM tags as tagged; `static` programs. Signal count reported; the review checklist covers the approach-node pattern. |
| OQ-13 | **Store the clipped extract in the bundle?** It makes a version rebuildable, at the cost of size. | Yes, as `source/region.osm.pbf`. |
| OQ-14 | **Who enforces "review before results go to a user"?** FS says the gate-area review comes before results go to a user, but the module that publishes to users (M4's summary or M6) is not named. | M3 writes the review record. Enforcement is proposed for M6 (P3). |
| OQ-15 | **District matching.** Kuala Lumpur and Putrajaya are federal territories; the six Selangor districts sit at a different OSM administrative level, and several district names are also mukim names. Which admin levels count? | Match by name or alias, accepting any `boundary=administrative` relation, or only the `admin_level` the region file records before the lookup. Stop on zero or several matches and list the candidates (R1.3). |
| OQ-16 | **Geo check settings.** How far may a junction's round trip miss its OSM node, and how many junctions are sampled? | 1.0 m and 50 junctions, sampled with a fixed seed. Test settings to question, not traffic data, recorded in `checks.json`. |
| OQ-17 | **Sites and network versions.** M2's manifest lists a version's sites, and `world_id` hashes the network version. Adding the golden site to Klang Valley v1 therefore needs v2, with the same network, and every world run on v1 goes stale. Options: (a) accept a new version per site change; (b) let gate bundles be added beside a version without changing its manifest (an M2 contract change); (c) hash the network file, not the version name, in `world_id` (an M4b decision). | (a). No world exists yet, so nothing goes stale before this is answered. |
| OQ-18 | **OSM import options netconvert leaves off.** `--osm.turn-lanes` (OSM `turn:lanes` tags), `--osm.lane-access` (bus lanes) and `--osm.annotate-defaults` (marks edges that use typemap defaults, which would measure OQ-10). Turn any on? | All off, as netconvert's defaults. |
| OQ-19 | **Service roads and the delivery fleets.** SUMO's default typemap opens an untagged `highway=service` road to `delivery`, bicycles and pedestrians only, and `highway=track` to motorcycles, mopeds, bicycles and pedestrians. A `truck` cannot use the service road that usually leads to a site gate, a batching plant or a quarry. Options: a project typemap overlay that opens service roads and tracks to the fleets' classes (with a cited reason), or fleets of vClass `delivery` (M5b). | Service roads are kept (`delivery` in OQ-3's list), and nothing else changes. M5b answers how lorries use them. |

## Proposed changes to the full spec or rules

- **P1:** FS › Building it with Kiro agents, module order: M3 needs M2's image for its build (D1).
- **P2:** Add `scenarios/regions/` to the AGENTS §5 project structure, as the single source for which boundaries make a region (R1.4).
- **P3:** Name the module that refuses to show a site's results to a user before its gate-area review is recorded (OQ-14). The suggestion is M6.
- **P4:** Add a silent failure to AGENTS §9: **right-hand traffic by default.** netconvert builds right-hand networks unless told otherwise. A Malaysian network built that way runs without error, with every turn mirrored.
- **P5:** M2 R2.6 says "simkit shall never write under `inputs/`, `studies/` or `worlds/`". Scope it to the bucket and to `simkit run`: `simkit net build` writes `inputs/net/…` into a local store only (R8.1), and Ahmad uploads.
