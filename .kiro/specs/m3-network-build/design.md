# M3 Network build: design

Stage 40 (plan, part 1). This design implements the requirements (R…), decisions (D1–D10) and open questions (OQ-1–OQ-19) in `requirements.md`.

Option names and behaviours below were written from the SUMO and osmium documentation and SUMO 1.28.0's source, not run. Task 2 confirms each against `--help` in the pinned image before anything relies on it (sumo.md).

Amended on 7 Dec 2026 against M2's and M4's merged code and three independent reviews (see `requirements.md`). M2's image is the eclipse-sumo 1.28.0 wheel on `python:3.12-slim` (Debian 13), with `SUMO_HOME=/usr/local/lib/python3.12/site-packages/sumo`.

## 1. Overview

```
simkit net fetch --url URL --out DIR
    (network access; the only step that needs it) -> DIR/<file name from the URL> and DIR/<file>.fetch.json
simkit net check-region --region FILE --extract FILE [--url URL] [--write FILE]
    steps 1-2 only: hash the extract, match the districts, print them; --write writes a pinned copy of the region file
simkit net build --region FILE --extract FILE --version v1 --out STORE [--site FILE]... [--work DIR]
    (runs under --network none)
  1. region       load the region file; refuse an existing version (R5.4); verify the pinned SHA-256 (R2.2)
  2. boundary     find each district's relation in the extract (the recorded ids must still match); export polygons (R1)
  3. clip         one osmium extract per district, complete-ways strategy, merged (R2.3; D3); then OSM XML for netconvert
  4. convert      netconvert -c netconvert.osm.cfg; remove the header comment; assert lefthand="true" (R3)
  5. check        islands, connections and dead ends, test run, geo (R4) -> checks.json, build.json in the work folder
  6. sites        resolve each --site file to sites/<site>/gates.json (R6); skipped, network unread, with no site
  7. bundle       write inputs/net/<region>/<version>/ (R5)
simkit net check --net FILE --region FILE --extract FILE
    step 5 only, for a network built elsewhere (debugging)
simkit net review-pack --bundle DIR --site S --radius-m R --out DIR   (R7)
```

- Steps 1–4 stop before writing anything to the store if an input is wrong.
- Step 5 never changes the network (R4.7).
- Step 7 runs only when every check passed (R4.8); otherwise the build exits 8 and keeps its work folder. It never overwrites an existing version (R5.4).
- `STORE` is a local folder laid out like the bucket; an `s3://` or other URL is refused (R8.1; P5). Ahmad uploads it (§9).
- `fetch` names its file after the URL's last path segment, which must end in `.osm.pbf`. It refuses a file of that name already in the folder, so fetching a `-latest` URL again cannot replace a pinned extract. It refuses a download shorter than its `Content-Length` (Python's reader returns an early close as a normal end), and leaves no `.part` file behind.
- `build` refuses a region file with no extract URL (R2.1), and clears `checks.json` and `build.json` from a reused `--work` folder before it starts. Under `docker run --rm`, `--work` must be a mounted folder, or a failed build's records vanish with the container.

## 2. Files

```
sim/simkit/net/
  __init__.py
  cli.py                 `simkit net fetch | check-region | build | check` (registered under `simkit`)
  region.py              Region model (pydantic), load/validate, district lookup
  osm.py                 osmium wrappers: fileinfo (timestamp), tags-filter/cat/export (boundaries), extract and merge
                         (clip), getid (node and way samples); the download for fetch
  polygon.py             district multipolygons; point-in-polygon (pure Python, no new dependency)
  utm.py                 UTM on WGS84 both ways (Krüger series) for the geo check (D10)
  convert.py             run netconvert and other tools with their own peak memory; strip the header; assert lefthand
  netconvert.osm.cfg     the pinned options (package data; §4)
  checks/
    __init__.py          run_all() -> checks.json content
    graph.py             the network as an edge graph, read by streaming its XML (§5)
    report.py            CheckResult, checks.json
    islands.py           R4.2
    connections.py       R4.3, R4.4
    testrun.py           R4.5 (randomTrips.py, duarouter, sumo)
    geo.py               R4.6
  sites.py               SiteSpec model; resolve OSM ways -> lane sequences -> gates.json (R6)
  bundle.py              write the bundle, manifest and hashes; refuse an existing version
  review.py              review pack: cropped network + checklist (R7); `simkit net review-pack`
  attribution.txt        "© OpenStreetMap contributors", ODbL 1.0 notice and link (package data)
sim/simkit/errors.py     + ToolFailed (exit 4, class tool_error) and NetworkChecksFailed (exit 8)
sim/pyproject.toml       package data: net/netconvert.osm.cfg, net/attribution.txt (the image installs non-editable)
sim/tests/unit/net/      host tests (no SUMO, no osmium): region, polygon, utm, graph, islands, connections, geo, sites,
                         bundle, and the upload script against a stub `aws` (§12)
  netfix.py              helpers: the committed fixtures, and their OSM sources parsed in pure Python
sim/tests/fixtures/net/  the committed .net.xml fixtures, one per OSM fixture (built in the image, task 3)
sim/tests/golden/net_build/
  osm/clean.osm          synthetic OSM XML: a 1.1 km square district (a boundary relation); a ring road (tertiary);
                         a two-way primary crossing it east-west, cut by the district edge; a two-way secondary
                         crossing it north-south; a signal where they meet; a one-way residential street; a site's
                         service road; a primary way wholly outside the district (clipped away)
  osm/island.osm         clean + a two-way primary loop connected to nothing        -> fails islands only
  osm/dead_end.osm       clean + a two-way secondary spur ending inside the district -> fails dead ends only
  osm/no_connection.osm  clean + a two-way street whose two turn restrictions leave its southbound edge
                         only the turnaround onto its own reverse
                                                                                     -> fails connections only
  osm/stuck.osm          clean + a primary way tagged maxspeed=0.2: vehicles crawl below 0.1 m/s, count as
                         waiting, and teleport                                       -> fails the test run only
  regions/fixture.yaml   region file for the fixtures (ids and pin null; the test fills them with check-region)
  sites/fixture-site.yaml
  test_net_build.py      @pytest.mark.golden
sim/tools/make_net_fixtures.py    writes the five OSM fixtures (one place for the "one defect each" rule)
sim/tools/check_net_fixtures.py   builds the network fixtures through the build's own steps; checks or writes them
sim/tools/check_net_options.sh    task 2: every option against --help, and answers (a)-(f)
sim/tools/upload_network.sh       Ahmad only; agents never run it (R8.3)
scenarios/regions/klang-valley.yaml
scenarios/regions/.gitattributes  LF endings for region files on every checkout (D9)
scenarios/schema/region.schema.json, site.schema.json   (exported by `simkit schema`, as M2 does)
docs/50-implementations/m3-network-build.md
docs/60-evidence/m3-network-build.md
```

The image needs `osmium-tool`. M3 adds it to the `apt-get install` line in `sim/Dockerfile`, so this module touches M2's Dockerfile; the build PR lists that change. Like M2's six runtime libraries, it is not pinned to a Debian version (M2 docs/50, deviation 1: a pin breaks the image build when Debian replaces the package). `build.json` records the osmium version each build used (R5.3), and the image digest pins it for runs.

Every fixture is synthetic, generated by `make_net_fixtures.py`, and labelled as such: positive invented ids, invented names. No real OSM data is committed apart from what the Klang Valley build records. The synthetic nodes carry real-looking latitude and longitude near Kuala Lumpur, so the UTM zone (47N) matches the real build. They are not real places. The broken-junction fixture of the first draft became `stuck.osm`: no junction geometry reliably makes a vehicle stand still for 300 s under a light load, while a crawl-speed edge does, and a mis-tagged `maxspeed` is a real OSM error class.

## 3. Region file (`scenarios/regions/klang-valley.yaml`)

```yaml
region: klang-valley
source: "FS › Scale › The first world"
districts:                       # names exactly as FS gives them; ids from check-region --write (D2, D9)
  - {name: "Kuala Lumpur", osm_relation: null, osm_name: null, admin_level: null}
  - {name: "Putrajaya",    osm_relation: null, osm_name: null, admin_level: null}
  - {name: "Petaling",     osm_relation: null, osm_name: null, admin_level: null}
  - {name: "Klang",        osm_relation: null, osm_name: null, admin_level: null}
  - {name: "Gombak",       osm_relation: null, osm_name: null, admin_level: null}
  - {name: "Hulu Langat",  osm_relation: null, osm_name: null, admin_level: null, aliases: ["Ulu Langat"]}
  - {name: "Sepang",       osm_relation: null, osm_name: null, admin_level: null}
  - {name: "Kuala Langat", osm_relation: null, osm_name: null, admin_level: null}
extract:                         # OQ-2
  url: null
  sha256: null
  osm_timestamp: null
checks:
  main_road_classes: [motorway, motorway_link, trunk, trunk_link, primary, primary_link,
                      secondary, secondary_link, tertiary, tertiary_link]   # OQ-4
  dead_end_scope: main           # main | all (OQ-5)
  island_min_length_m: 0         # OQ-6
  test_run: {period_s: 10, duration_s: 3600, end_extra_s: 3600, seed: 42}   # OQ-7: a test load, not traffic data
  geo_tolerance_m: 1.0           # R4.6, OQ-16; a test tolerance
  geo_sample_junctions: 50       # OQ-16
```

- `aliases` exists because FS writes "Hulu Langat" in the text and "Ulu Langat" in its DOSM source line. The lookup accepts either and records which one matched.
- Matching ignores case, accents and repeated spaces. An `admin_level` written before the lookup narrows it to that level (OQ-15), which is how Ahmad settles a stop without typing an id.
- `check-region --write FILE` writes a copy with `osm_relation`, `osm_name`, `admin_level` and the extract pin filled in, creating the folder if needed. It is a YAML dump, so the original's comments are gone; this section documents the fields. In D9 that copy is a Kiro output, and task 14 commits it as is. `scenarios/regions/.gitattributes` keeps region files LF on every checkout, so the hash `build.json` records does not depend on the machine. After that the build uses the recorded ids, and stops if a new extract lacks them or renames them.
- The build refuses a region file whose extract pin or relation ids are null (R2.2, D2).
- Road classes are the OSM `highway` values. netconvert's OSM typemap turns them into edge types `highway.<value>`; a joined type such as `railway.tram|highway.primary` counts by its `highway.` part.
- The roads to import (OQ-3) are not in the region file: `--keep-edges.by-vclass` lives in the options file only, so there is one source for it (R3.1).

## 4. netconvert options (`netconvert.osm.cfg`; R3)

| Option | Value | Why | netconvert default |
| --- | --- | --- | --- |
| `--osm-files` | command line, not the file: the clipped extract as gzipped OSM XML (`osmium cat`), because SUMO's OSM import reads OSM XML; task 2 (a) also records whether this build reads PBF | input path (R3.1) | — |
| `--output-file` | command line, not the file: the work folder's network | output path (R3.1) | — |
| `--type-files` | `${SUMO_HOME}/data/typemap/osmNetconvert.typ.xml` | the standard OSM typemap, named so a change of default cannot slip in (OQ-10). SUMO expands `${VAR}` in configuration files; with `SUMO_HOME` set this is also netconvert's own default; an unexpanded path would stop netconvert with an error. Task 2 (e) confirms | that file, when `SUMO_HOME` is set |
| `--lefthand` | `true` | Malaysia drives on the left (D8). netconvert builds the network mirrored and mirrors it back, so lane 0 should be the kerb lane; task 2 (d) confirms | false |
| `--proj.utm` | `true` | metric coordinates with the projection written to `<location>` (R3.3). Registered only when SUMO is built with PROJ, so a wheel without PROJ fails loudly here | false (OSM import sets it itself when PROJ is present) |
| `--output.original-names` | `true` | OSM way ids on the lanes as `origId`, to anchor gates (D6) | false |
| `--output.street-names` | `true` | names in the network, for the gate-area review | false |
| `--keep-edges.by-vclass` | `passenger,motorcycle,truck,trailer,bus,delivery` | drop roads none of the project's vehicle classes may use (sumo.md › Vehicles; OQ-3). `delivery` keeps untagged service roads, which the default typemap opens only to `delivery`, bicycles and pedestrians (OQ-19) | all edges |
| `--geometry.remove` | `true` | merge geometry-only nodes; fewer, longer edges | false |
| `--roundabouts.guess` | `true` | right of way on roundabouts that OSM tags incompletely | true (listed only to pin it) |
| `--ramps.guess` | `true` | acceleration lanes on motorway ramps | false |
| `--junctions.join` | `true` | merge clustered intersections of dual carriageways; without it, tiny internal junctions cause teleports. FS › Pre-mortem names wrongly merged junctions as a failure, so the review checklist covers it | false |
| `--tls.join` | `true` | one program for signals that OSM splits across a cluster | false |
| `--tls.guess-signals`, `--tls.discard-simple` | not set (OQ-12) | | false |
| `--tls.default-type` | not set: `static` (OQ-12) | | static |

Deliberately not set:
- `--keep-edges.components` and `--remove-edges.isolated` (D4): both repair the network silently.
- `--osm.turn-lanes`, `--osm.lane-access` and `--osm.annotate-defaults` (OQ-18).

Header comment: netconvert writes a comment with the generation time and options at the top of the network file. `convert.py` removes that comment before the checks and the bundle, with the same rule as M2's `strip_header_comment` (`sim/tools/build_golden.py`). It streams the file and rewrites only its head, because a region network is too large to hold as one string. Nothing else in the file carries a date or a path, so the bundle's `net.net.xml.gz` is byte-identical across rebuilds on the same binary (R3.5). `build.json` keeps the options file and its hash, so nothing the comment said is lost.

netconvert and the test run's tools run through `convert.run_tool`: output in files, not pipes, and the tool's own peak memory read with `os.wait4`. A full pipe could block a tool that writes many warnings, and `Popen.wait()` would reap the process before `wait4` could read its usage. osmium and the review pack's crop run through `subprocess.run`, which reads both pipes to the end, because their memory is not reported.

## 5. Checks (R4)

The checks read the network as a plain edge graph (`checks/graph.py`), streamed once with `xml.etree.iterparse`, not through `sumolib.net.readNet`: a region network need not fit in sumolib's object model, and the build's memory stays near netconvert's. Internal edges are skipped. Each edge keeps its type, length (lane 0), lanes, OSM way ids (every `origId` on its lanes, split on spaces, `-` and `#n` dropped) and the target of every connection it has, turnarounds included (task 2 (f) prints the `dir` values the build writes: a left-hand network codes its turnaround `T`). The reverse of an edge is the same piece of road driven the other way: another edge from its end junction to its start junction that shares an OSM way id and is drawn over exactly the edge's points in reverse order. Each edge keeps the `shape` that netconvert wrote on it for this; an edge without one runs straight between its two junctions, so its points are their two positions. The points are compared as numbers, exactly. Another piece of the same way that runs back between the same two junctions over other points, as on a way that closes on itself or passes a junction twice, is not the reverse. When more than one edge fits, the one whose id is the edge's with the leading `-` added or removed is taken if it is among them, else the first by id. An edge with no such edge has no reverse.

`checks.json`:

```json
{"region": "klang-valley", "version": "v1", "all_passed": false,
 "checks": [
   {"name": "islands", "passed": false, "threshold": {"min_length_m": 0, "classes": ["motorway", "..."]},
    "measured": {"components": 41, "islands_with_main_roads": 1, "largest_share_of_length": 0.998,
                 "junctions": 90210, "largest_strongly_connected_junctions": 89877,
                 "strongly_connected_components": 212},
    "offenders": [{"component": 2, "edges": 4, "main_edges": 4, "length_m": 812.0, "osm_ways": ["123", "456"]}],
    "listed": [{"kind": "cut_off_by_the_clip", "component": 3, "...": "..."}]},
   {"name": "connections", "passed": true, "measured": {"edges_without_connections": 0}, "offenders": []},
   {"name": "dead_ends", "passed": true, "threshold": {"scope": "main"},
    "measured": {"main_inside": 0, "main_one_way_inside": 2, "other_inside": 37, "outside_polygon": 112},
    "offenders": [], "listed": [{"kind": "main_one_way_inside", "edge": "…", "osm_ways": ["…"]}]},
   {"name": "test_run", "passed": true, "threshold": {"teleports": 0, "inserted_at_least": 1},
    "measured": {"trips_generated": 360, "trips_unroutable": 3, "trips_run": 357, "inserted": 357, "teleports": 0,
                 "waiting_at_end": 0, "running_at_end": 0},
    "settings": {"period_s": 10, "duration_s": 3600, "end_extra_s": 3600, "seed": 42}},
   {"name": "geo", "passed": true, "threshold": {"tolerance_m": 1.0},
    "measured": {"proj": "+proj=utm +zone=47 …", "eligible": 18234, "sampled": 50, "compared": 50,
                 "max_error_m": 0.03},
    "settings": {"sample": 50, "seed": 42}}]}
```

Nothing in `checks.json` depends on the host or the clock, so two builds of the same inputs write the same bytes (R4.1); each tool's wall time and peak memory go to `build.json` instead (§7). `offenders` (what failed) and `listed` (counted, not failed) hold at most 50 items each per check, each with the OSM way ids, so a person can find them in netedit or on openstreetmap.org. The cap limits the file's size; the `measured` counts are always complete.

- **Islands (R4.2).** Union–find over every edge's from/to junctions gives the weakly connected components of the whole network; the longest is the network. Every other component that holds a main-class edge is either listed as cut off by the clip (it has a junction outside the polygon, D3), listed as below the minimum length, or failed. Lengths are summed over directed edges, so two-way roads count twice. An iterative Tarjan pass reports the strongly connected components, which show one-way traps; they are reported, not failed.
- **Connections (R4.3).** For each edge `e`, its successors are the edges leaving its end junction other than its own reverse. Fail when `e` has successors but no connection to any of them. Comparing targets, not direction codes, matters twice: the turnaround onto `e`'s own reverse never counts, and at the end of a dual carriageway (or round a hairpin between two ways) netconvert's only link from one carriageway onto the other is coded as a turnaround, yet it is a way on. A unit case covers the dual carriageway, which the fixtures lack. No junction type is exempt: a junction left with no connection at all is typed `dead_end` by netconvert, which is exactly what must not pass.
- **Dead ends (R4.4).** An edge leads to a dead end when it has no successors (as above). That covers a two-way road's end, which netconvert types `priority` with a turnaround, and a one-way road's end, typed `dead_end`. Fail when such an edge is two-way, of a main class (or any class with scope `all`), and its end junction's longitude and latitude (from `utm.py`) lie inside the region polygon. Outside the polygon: counted, never failed (D3). A one-way main-road edge ending at a dead end inside: counted and listed (OQ-5).
- **Test run (R4.5).** In the work folder:
  1. `python $SUMO_HOME/tools/randomTrips.py -n NET --seed S --period P --begin 0 --end D --no-validate --vclass passenger -o raw.trips.xml`. In 1.28 randomTrips validates by default and then draws replacements for the trips it drops, which would hide every drop, so validation is off here.
  2. `duarouter -n NET --route-files raw.trips.xml --write-trips true --ignore-errors true --seed S --no-step-log true -o trips.xml` keeps the routable trips. `trips_unroutable` is the difference.
  3. `sumo -n NET -r trips.xml --begin 0 --end D+E --statistic-output stats.xml --no-step-log true --seed S`, where `E` is `end_extra_s`, a cap, not a claim that every trip finishes.
  4. Read `teleports total` and `vehicles inserted/waiting/running` from `stats.xml`.

  Fail on any teleport, or if no vehicle was inserted. Everything else is reported; each tool's peak memory and wall time go to `build.json`. A missing `stats.xml` after SUMO exits 0 is an inconsistent output (exit 5), as AGENTS §9 says for any missing output file. `--time-to-teleport` stays at SUMO's default, as in every run (sumo.md). Only passenger cars run, so the run finds junctions a car cannot pass, not truck-only restrictions.
- **Geo (R4.6).** Read `<location projParameter>` and fail unless it is a `+proj=utm` WGS84 projection in metres (netconvert writes `+proj=utm +zone=N +ellps=WGS84 +datum=WGS84 +units=m +no_defs`; the zone comes from the first node converted, so 48 is possible, and `+south` never appears). Eligible junctions are those whose id is a plain OSM node id: netconvert keeps node ids for junctions it did not join, while joined clusters get `cluster_…` ids. Sort them, sample `geo_sample_junctions` with a fixed seed (all of them if fewer), and fail if none is eligible. Fetch the sampled nodes' coordinates from the clipped extract with `osmium getid` (a small file). Convert each junction's x/y with `utm.py`: subtract `netOffset`, then invert. Fail if the largest error exceeds `geo_tolerance_m`, or if a sampled node is missing from the extract.

## 6. Sites and gates (R6)

`scenarios/sites/<site>.yaml` (none exist until OQ-1 is answered; the fixture has one):

```yaml
site: fixture-site
region: fixture
gates:
  - id: west.a1                  # unique within the site: it names the detector (assemble.py)
    gate: west
    osm_ways: ["1001", "1002"]   # in driving order, ending at the gate
    direction: forward           # forward | backward along the first way's node order
    detector_length_m: 200       # site plan; a review item, not traffic data
    lane_index: null             # optional; null = the kerb-side lane
    end_node: null               # optional; the gate's OSM node when it is not the last way's end node
```

The build takes site files with `--site FILE` (repeatable), and refuses a site of another region or a site given twice (R6.5). The file name must equal the `site` value.

Resolution (`sites.py`), given the listed ways' nodes (ids and coordinates, from `osmium getid --add-referenced` on the clipped extract) converted to network x/y:
1. **Direction.** For each edge carrying the first way, project its start and end junctions onto the way's polyline. The edge runs forward if its end lies further along the way. This holds for edges netconvert joined from several ways, whose id and sign come from the first of them. Start at the edge furthest back in the stated direction.
2. **Walk.** Follow successors (never the reverse) while the next edge carries the current or a later listed way. Stop at `end_node` if one is given. Stop if two edges qualify: the walk is ambiguous.
3. **Gate.** The gate node is `end_node`, or else the last way's end node in the driving direction. The walk must end exactly there. A gate node that `--geometry.remove` merged away or `--junctions.join` joined is not a junction, so the build stops instead of moving the detector without a word. A gate in the middle of a way needs `end_node`, and the node must be a junction (a site road that netconvert kept meets the way there).
4. **Lanes.** Take `lane_index`, else the kerb-side lane: lane 0, which task 2 (d) confirms is the kerb lane in a left-hand network. Walk back from the gate, lane by lane, until `detector_length_m` is covered. Each lane must connect to the next one (`<connection fromLane toLane>`), because SUMO's lane-area detector needs connected lanes.

The output is a continuous lane sequence for `laneAreaDetector lanes=`, with `pos` on the first lane and `end_pos` (the last lane's length) on the last (M2 design §4.3). Any failure names the site and approach (R6.3).

## 7. Bundle (R5)

```
inputs/net/<region>/<version>/
  manifest.json      M2's NetworkManifest, these seven fields and no others (it forbids extras):
                     {"region", "version", "net_file": "net.net.xml.gz", "netconvert_version",
                      "geo_referenced": true, "sites": [...], "sha256": {every file below except source/}}
  net.net.xml.gz     header comment removed (§4); gzip with mtime 0 and no file name, so the bytes depend only on the network
  sites/<site>/gates.json
  region.geojson     FeatureCollection: one Feature per district (district, osm_relation, osm_name, admin_level),
                     MultiPolygon geometry; the extract's SHA-256 (R1.4). Compact JSON: every run downloads it
  build.json         region file hash and districts; extract url, sha256, osm_timestamp (and its source); the clipped
                     extract's sha256; options file text + hash; the type file's expanded path + hash; netconvert
                     and osmium versions; arch, CPU model and the CPU's FMA/AVX flags; netconvert warnings (count + first 20), wall_time_s and
                     peak_rss_mib; each test-run tool's wall_time_s and peak_rss_mib; network size: edges, junctions,
                     signalised junctions, signal programs, km by edge type (R5.3)
  checks.json        §5
  ATTRIBUTION.txt    © OpenStreetMap contributors; ODbL 1.0
  source/region.osm.pbf   the clipped extract (OQ-13); hashed in build.json, not the manifest
```

- The build refuses an existing version at step 1, before any work. `bundle.py` checks again at step 7, writes to a temporary folder beside the target (so the rename never crosses a file system), and renames it into place.
- `manifest.json` is written last, and validated as M2's `NetworkManifest` before it is.
- The manifest leaves out `source/region.osm.pbf` because `bundles.fetch` downloads every file the manifest hashes, on every run (R5.1). The extract stays covered: its hash is in `build.json`, which the manifest hashes.
- On a failed check, `checks.json` and `build.json` stay in the work folder (`--work`, or a temporary folder whose path the build prints), and no bundle is written (R4.8).
- `build.json` differs between two builds of the same inputs (timings, host). The network file, gates, `region.geojson` and `checks.json` do not.

## 8. Gate-area review (R7)

`simkit net review-pack --bundle DIR --site S --radius-m R --out DIR` writes:
- `review.net.xml`: the bundle network cropped to a box of `R` metres around the junctions of the site's gate lanes (`netconvert -s … --keep-edges.in-boundary`, in network x/y). netconvert takes `lefthand` and `<location>` from the loaded network;
- `checklist.md`, prefilled with the site, network version and manifest hash, the gate lanes and detector positions, plus these items:
  - turn lanes on each approach;
  - one-way directions;
  - merged junctions (`--junctions.join`);
  - lane counts and widths;
  - signal positions and phases, including signals OSM tags on approach nodes (OQ-12);
  - junctions on the crop's edge, whose logic and signals netconvert recomputes: judge them in the bundle, not the crop;
  - the gate's connections into the site;
  - left-hand driving;
  - each gate detector's lanes and length.

You open `review.net.xml` in netedit, go through the checklist, and commit `scenarios/sites/<site>/review-<version>.md` yourself (R7.2). Agents never write that file (R7.3). `R` has no default (OQ-9).

## 9. Upload (Ahmad; R8.3)

`AWS_REGION=<stage region> sim/tools/upload_network.sh <stage> <store> <region> <version> <net-sha256>`. The header says agents never run it. The script:
1. Refuses unless the store's `net.net.xml.gz` has the SHA-256 given, the one in Kiro's manifest (D9); the manifest names this region and version; every file the manifest lists still has its listed hash; `source/region.osm.pbf` matches `build.json`; and the folder holds no other file. A rebuild that differs never reaches the bucket.
2. Finds the bucket from `sumo-sim-<stage>-data`'s `BucketName` output, as `infra/scripts/upload-golden-inputs.sh` does; nothing is hard-coded.
3. Checks `inputs/net/<region>/<version>/manifest.json` with `aws s3api head-object`. It goes on only when the error says 404 Not Found. A 403, a network error or any other failure stops it, because a denied check cannot prove the version is absent. An existing manifest stops it too. S3 answers 403 for a missing key when the caller lacks `s3:ListBucket`, so the role Ahmad uses needs it on the bucket; the header says so.
4. Uploads every file except `manifest.json` with `put-object --if-none-match '*'`. A key that already holds the same bytes (its ETag is the MD5 of a single-part upload) is skipped; a key with other bytes stops the script. So an interrupted upload is finished by running the script again with the same bundle.
5. Uploads `manifest.json` last, so a half-uploaded version has no manifest and M2 refuses it (exit 3).

## 10. Failure handling

| Failure | Where | Effect | Response |
| --- | --- | --- | --- |
| Version exists | step 1 (and 7) | exit 2, nothing written | pick the next version (D5) |
| Region file pins no extract, or records no relation | step 1 | exit 2 | run `check-region --write` (D9) |
| Extract hash differs from the region file | step 1 | exit 2, nothing written | a new extract means a new pinned region file in a PR (AGENTS §8) |
| District matches 0 or ≥2 relations; a recorded relation is gone or renamed | step 2 | exit 2, candidates listed | add an alias or an `admin_level` to the region file (R1.3, OQ-15) |
| A matched relation does not assemble into a polygon | step 2 | exit 2 | fix in OSM, or ask Ahmad |
| osmium, netconvert, randomTrips.py or duarouter exits non-zero | steps 2–5 | exit 4 (`tool_error`), last messages named | options or extract problem |
| netconvert, duarouter or sumo killed by a signal (SIGKILL: usually out of memory) | steps 4–5 | exit 4, the signal named. The wheel's `netconvert`, `sumo` and `duarouter` are Python wrappers that exit 256 − N for a binary killed by signal N (247 for SIGKILL); simkit maps that back | raise Docker's memory limit; a passing build's `build.json` shows the peak to plan for |
| SUMO exits non-zero in the test run | step 5 | exit 4 (`sumo_error`) | |
| Network not left-hand, or no header comment where one is expected | step 4 | exit 5 (`inconsistent_output`) | |
| A check fails | step 5 | exit 8; `checks.json` and `build.json` kept in the work folder; no bundle | report it (R10.1). Fix the cause in OSM handling or options in a reviewed change, never by loosening a threshold without your sign-off |
| Gate approach does not resolve | step 6 | exit 2, site and approach named | fix the site file (R6.3) |
| Store write fails | step 7 | exit 6; the temporary folder removed | |
| Upload interrupted | Ahmad's upload | no manifest in S3 | run the upload again; M2 refuses a bundle without a manifest |

Exit codes follow simkit's classes (M2 design §11, `sim/simkit/errors.py`). `ToolFailed` is a `SumoFailed` with its own class name, so a failed osmium is not reported as a SUMO error. 8 is new and used by the network build only; 7 is taken by M4's deadline.

## 11. Silent failures that apply here

| Silent failure | Guard |
| --- | --- |
| `--fcd-output.geo` on a non-geo-referenced network (AGENTS §9) | Geo check, with round-trip error against OSM coordinates (R4.6); manifest flag |
| Teleports (AGENTS §9) | Test run requires zero (R4.5) |
| Right-hand network for a left-hand country (new; P4) | `--lefthand true`; the build asserts `<net lefthand="true">` before checks run |
| Roads silently deleted by repair options | No repair options (D4) |
| Roads missing because of `keep-edges.by-vclass`, notably service roads under the default typemap | `delivery` in the list (OQ-19); kilometres by edge type in `build.json`, compared in review (R10.1) |
| Clip boundary producing fake dead ends or islands | Complete-ways clip; exemption outside the polygon (D3) |
| One district silently missing from the clip (osmium reads one GeoJSON feature; `osmium export` drops an area it cannot assemble) | One extract per district, merged; every matched relation must have exactly one polygon (D3) |
| Default typemap speeds treated as Malaysian | Recorded as uncalibrated (OQ-10) |
| A U-turn onto an edge's own reverse taken for a way on, a dual carriageway's end taken for a dead junction, or a two-way road's end not typed `dead_end` | Connections and dead ends defined by topology and connection targets, not codes (R4.3, R4.4) |
| Test trips dropped and silently replaced by randomTrips.py | Generated without validation; duarouter's drop counted (R4.5) |
| Gate detectors on the median-side lane, if lane 0 is not the kerb lane in a left-hand network | Task 2 (d) checks the numbering; the build stops if it differs (§6) |
| A gate node merged away or joined, moving the detector | The walk must end at the gate node (§6 step 3) |
| A one-way main road ending at a dead end: vehicles enter and can only teleport out | Counted and listed in `checks.json` (R4.4, OQ-5) |
| The test load mostly never entering the network | Unroutable trips and vehicles waiting or running at the end are reported (R4.5) |
| The source extract hashed in the manifest, so every run downloads it | Its hash lives in `build.json` (R5.1) |

## 12. Testing

| Level | Where | What |
| --- | --- | --- |
| Unit | CI host, no SUMO, no osmium | The check functions run on the committed `.net.xml` fixtures (built once in the image by task 3), with the district polygon and OSM node coordinates read from the OSM fixtures in pure Python (`netfix.py`). Also: region and site models and the district lookup (zero and several matches, aliases, `admin_level`); polygon and `utm.py` (WGS84's quarter meridian, central-meridian identities, round trips in zones 47 and 48); bundle writing, the manifest validating as M2's `NetworkManifest`, the existing-version refusal; and `upload_network.sh` against a stub `aws`. That test removes every `AWS_*` variable, points the AWS config and credentials files at an empty file, sets `HOME` to a temporary folder and asserts `command -v aws` is the stub, so nothing can reach AWS even if `PATH` were wrong. A wrong network hash, a tampered file, a changed extract, a stray file and a manifest of another version each stop it before any AWS call; an existing version and a 403 stop it before any upload; a rerun skips keys that hold the same bytes and stops on other bytes; a 404 uploads every file with the manifest last. It needs a POSIX bash, so on the Windows build host it runs in `sim/tools/host_checks.sh`'s container |
| Golden | In the image (`pytest -m golden`, which CI already runs) | `test_net_build.py`: the test run on the committed `clean` and `stuck` networks (zero teleports; at least one); `check-region --write` fills the fixture region; the clean fixture passes every check and writes a bundle whose `build.json` records the type file and the tools' timings; each broken fixture exits 8, fails exactly its check, writes no bundle, and keeps `checks.json` and `build.json`; two builds of the clean fixture give identical network, gates, `region.geojson` and `checks.json` bytes; the fixture site resolves to a kerb-lane sequence; the network says `lefthand="true"` and has no header comment; a region file with no pin and a wrong pin (R2.2), an unknown district and two relations of one name (R1.3), and an existing version (R5.4) each stop; a review pack holds exactly its network and checklist, the network reloads, and the checklist carries the manifest hash and every item of §8 |
| Real region | A Kiro worker task (tasks 9 and 10, D9), not in CI | The Klang Valley build, its checks, timings and sizes, in Kiro's evidence; then Claude Code records them in `docs/60-evidence/m3-network-build.md` (task 14) |
