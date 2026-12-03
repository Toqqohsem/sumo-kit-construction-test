# M3 Network build: design

Stage 40 (plan, part 1). This design implements the requirements (R…), decisions (D1–D8) and open questions (OQ-1–OQ-15) in `requirements.md`.

Option names and behaviours below were written from the SUMO and osmium documentation, not run. Task 2 confirms each against `--help` in the pinned image before anything relies on it (sumo.md).

## 1. Overview

```
simkit net fetch   --region klang-valley --url URL --out DIR          (network access; the only step that needs it)
simkit net build   --region klang-valley --extract FILE --version v1 --out STORE   (runs under --network none)
  1. region       load scenarios/regions/klang-valley.yaml; verify the extract's SHA-256 (R2.2)
  2. boundary     find each district's boundary relation in the extract (or use the recorded ids); export polygons (R1)
  3. clip         osmium extract, complete-ways strategy, to the region multipolygon (R2.3)
  4. convert      netconvert -c netconvert.osm.cfg (R3)
  5. check        islands, connections and dead ends, test run, geo (R4) -> checks.json
  6. sites        resolve each scenarios/sites/<site>.yaml to sites/<site>/gates.json (R6)
  7. bundle       write inputs/net/<region>/<version>/ with manifest, build.json, ATTRIBUTION.txt (R5)
simkit net check-region --region FILE --extract FILE   steps 1–2 only: verify the hash, match the districts, print them
simkit net check   --net FILE --region ...        step 5 only, for a network built elsewhere (debugging)
simkit net review-pack --bundle DIR --site S --radius-m R --out DIR   (R7)
```

- Steps 1–4 stop before writing anything if an input is wrong.
- Step 5 never changes the network (R4.7).
- Step 7 runs only when every check passed (R4.8). It never overwrites an existing version (R5.4).
- `STORE` is a local folder laid out like the bucket. Ahmad uploads it (§9).

## 2. Files

```
sim/simkit/net/
  __init__.py
  cli.py                 `simkit net fetch | check-region | build | check | review-pack` (registered under `simkit`)
  region.py              Region model (pydantic), load/validate, district lookup in the extract
  osm.py                 osmium wrappers: fileinfo (timestamp), getid/export (boundaries), extract (clip)
  polygon.py             region multipolygon; point-in-polygon (pure Python, no new dependency)
  convert.py             run netconvert with the options file; capture warnings; strip header for hashing
  netconvert.osm.cfg     the pinned options (package data; §4)
  checks/
    __init__.py          run_all() -> ChecksReport
    graph.py             edge graph from the network via sumolib (types, from/to, reverse edges, connections)
    islands.py           R4.2
    connections.py       R4.3, R4.4
    testrun.py           R4.5 (randomTrips.py + sumo, statistic output)
    geo.py               R4.6
  sites.py               SiteSpec model; resolve OSM way ids -> lane sequences -> gates.json (R6)
  bundle.py              write the bundle, manifest and hashes; refuse an existing version
  review.py              review pack: cropped network + checklist (R7)
  attribution.txt        "© OpenStreetMap contributors", ODbL 1.0 notice and link (package data)
sim/tests/unit/net/      host tests (no SUMO): region, polygon, graph, islands, connections, geo, sites, bundle
sim/tests/fixtures/net/  small committed .net.xml fixtures (built once in the image, task 3), one per check outcome
sim/tests/golden/net_build/
  osm/clean.osm          synthetic OSM XML: a small grid with a two-way main road, one-ways, a signal,
                         a district boundary relation, and a test site's gate way
  osm/island.osm         clean + a disconnected main-road segment            -> fails islands only
  osm/dead_end.osm       clean + a two-way main road ending inside the polygon -> fails dead ends only
  osm/no_connection.osm  clean + a junction whose turn restrictions remove every connection -> fails connections only
  osm/broken_junction.osm clean + geometry that makes vehicles stuck         -> fails the test run only
  regions/fixture.yaml   region file for the fixtures
  sites/fixture-site.yaml
  test_net_build.py      @pytest.mark.golden
sim/tools/upload_network.sh   Ahmad only; agents never run it (R8.3)
scenarios/regions/klang-valley.yaml
scenarios/schema/region.schema.json, site.schema.json   (exported by `simkit schema`, as M2 does)
docs/50-implementations/m3-network-build.md
docs/60-evidence/m3-network-build.md
```

The image needs `osmium-tool`. M3 adds it to `sim/Dockerfile` as a pinned Debian package, so this module touches M2's Dockerfile; the build PR lists that change. Every fixture is synthetic, written by hand, and labelled as such. No real OSM data is committed apart from what the Klang Valley build records in `docs/60`.

Geometry for the geo check: the synthetic OSM nodes carry real-looking latitude and longitude near Kuala Lumpur, so the UTM zone matches the real build. They are not real places.

## 3. Region file (`scenarios/regions/klang-valley.yaml`)

```yaml
region: klang-valley
source: "FS › Scale › The first world"
districts:                       # names exactly as FS gives them; ids filled by task 9 from the extract (D2)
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
import:
  keep_vclasses: [passenger, motorcycle, truck, delivery, bus]          # OQ-3
checks:
  main_road_classes: [motorway, motorway_link, trunk, trunk_link, primary, primary_link,
                      secondary, secondary_link, tertiary, tertiary_link]   # OQ-4
  dead_end_scope: main           # main | all (OQ-5)
  island_min_length_m: 0         # OQ-6
  test_run: {period_s: 10, duration_s: 3600, seed: 42}   # OQ-7: a test load, not traffic data
  geo_tolerance_m: 1.0           # R4.6; a test tolerance
  geo_sample_junctions: 50
```

- `aliases` exists because FS writes "Hulu Langat" in the text and "Ulu Langat" in its DOSM source line. The lookup accepts either and records which one matched.
- Road classes are the OSM `highway` values. netconvert's OSM typemap turns them into edge types `highway.<value>`, which `checks/graph.py` reads.
- A district lookup (task 9) fills `osm_relation`, `osm_name` and `admin_level` from the extract. After that the build uses the recorded ids, and fails if they are missing from a new extract.

## 4. netconvert options (`netconvert.osm.cfg`; R3)

| Option | Value | Why | netconvert default |
| --- | --- | --- | --- |
| `--osm-files` | clipped extract (`.osm.pbf` if netconvert reads it; otherwise osmium converts to `.osm.gz` first, task 2) | input | — |
| `--type-files` | `$SUMO_HOME/data/typemap/osmNetconvert.typ.xml` | the standard OSM typemap, set explicitly so a change of default cannot slip in (OQ-10) | that file, for OSM input |
| `--lefthand` | `true` | Malaysia drives on the left (D8) | false |
| `--proj.utm` | `true` | metric coordinates with the projection written to `<location>` (R3.3) | false (task 2 checks what OSM import does without it) |
| `--output.original-names` | `true` | OSM way ids on edges, to anchor gates (D6) | false |
| `--output.street-names` | `true` | names in the network, for the gate-area review | false |
| `--keep-edges.by-vclass` | `passenger,motorcycle,truck,delivery,bus` | drop ways no road vehicle may use (OQ-3) | all edges |
| `--geometry.remove` | `true` | merge geometry-only nodes; fewer, longer edges | false |
| `--roundabouts.guess` | `true` | right of way on roundabouts that OSM tags incompletely | true (task 2 confirms; then listed only to pin it) |
| `--ramps.guess` | `true` | acceleration lanes on motorway ramps | false |
| `--junctions.join` | `true` | merge clustered intersections of dual carriageways; without it, tiny internal junctions cause teleports. FS › Pre-mortem names wrongly merged junctions as a failure, so the review checklist covers it | false |
| `--tls.join` | `true` | one program for signals that OSM splits across a cluster | false |
| `--tls.guess-signals` | not set (OQ-12) | | false |
| `--tls.default-type` | not set: `static` (OQ-12) | | static |

Deliberately not set (D4): `--keep-edges.components`, `--remove-edges.isolated`. Both repair the network silently.

Header comment: netconvert writes a comment with the generation time and options at the top of the network file. `convert.py` strips everything before `<net ` when hashing for the determinism check (R3.5). The bundle keeps the file as written.

## 5. Checks (R4)

All four read the network through `sumolib.net.readNet(…, withInternal=False, withPrograms=True)`. `checks.json`:

```json
{"region": "klang-valley", "version": "v1", "all_passed": false,
 "checks": [
   {"name": "islands", "passed": false, "threshold": {"min_length_m": 0, "classes": ["motorway", "..."]},
    "measured": {"components": 3, "largest_share_of_length": 0.998},
    "offenders": [{"component": 2, "edges": 4, "length_m": 812.0, "osm_ways": ["123", "456"]}]},
   {"name": "connections", "passed": true, "measured": {"edges_without_connections": 0}, "offenders": []},
   {"name": "dead_ends", "passed": true, "threshold": {"scope": "main"},
    "measured": {"main_inside": 0, "other_inside": 37, "outside_polygon": 112}, "offenders": []},
   {"name": "test_run", "passed": true, "threshold": {"teleports": 0},
    "measured": {"inserted": 360, "teleports": 0, "waiting": 0}, "settings": {"period_s": 10, "duration_s": 3600, "seed": 42}},
   {"name": "geo", "passed": true, "threshold": {"tolerance_m": 1.0},
    "measured": {"proj": "+proj=utm +zone=…", "sampled": 50, "max_error_m": 0.03}}]}
```

`offenders` lists at most 50 items per check, each with the OSM way ids, so a person can find them in netedit or on openstreetmap.org.

- **Islands (R4.2).** Take every non-internal edge whose type is `highway.<c>` for `c` in `main_road_classes`. Build an undirected graph on their from/to junctions and find the connected components (union–find). Fail if more than one component has a total length above `island_min_length_m`. Report every component's edge count, length and OSM way ids.
- **Connections (R4.3).** For each non-internal edge `e` whose end junction has at least one outgoing edge other than `e`'s own reverse, require at least one `<connection from="e">`. A junction of type `dead_end` is exempt. A vehicle reaching `e` there cannot go anywhere, so a missing connection is a hard fail on every road class.
- **Dead ends (R4.4).** An edge `e` is two-way if the network also has an edge from `e.to` to `e.from` with the same OSM way id. Fail when such an edge in scope ends at a `dead_end` junction whose longitude and latitude lie inside the region polygon. Junctions outside the polygon are where clipped ways end (D3), and are counted separately.
- **Test run (R4.5).** In a temporary directory:
  1. `randomTrips.py -n NET --seed S --period P --end D --validate --vclass passenger -o trips.rou.xml`.
  2. `sumo -n NET -r trips.rou.xml --begin 0 --end D+3600 --statistic-output stats.xml --no-step-log true --seed S`. The extra hour lets every inserted vehicle finish.
  3. Read `teleports.total`, `vehicles.inserted` and `vehicles.waiting` from `stats.xml`.

  Fail on any teleport. `waiting > 0` is reported, and fails only if no vehicle was inserted. `--time-to-teleport` stays at SUMO's default, as in every run (sumo.md).
- **Geo (R4.6).** Read `<location projParameter>` and fail if it is `!` or empty. Take `geo_sample_junctions` junctions whose ids map back to OSM nodes (netconvert keeps node ids for unjoined junctions), sampled with a fixed seed. Convert their x/y to longitude and latitude with `net.convertXY2LonLat`, and compare with the OSM node coordinates from the clipped extract. Fail if the largest error exceeds `geo_tolerance_m`.

## 6. Sites and gates (R6)

`scenarios/sites/<site>.yaml` (none exist until OQ-1 is answered; the fixture has one):

```yaml
site: fixture-site
region: fixture
gates:
  - id: north.a1
    gate: north
    osm_ways: ["1001", "1002"]     # in driving order, ending at the gate
    direction: forward             # forward | backward along the first way's node order
    detector_length_m: 120         # site plan; a review item, not traffic data
    lane_index: null               # optional; null = kerb-side lane (index 0 in SUMO)
```

Resolution (`sites.py`):
1. Find the edges whose `origId` contains each OSM way id, in order and in the stated direction.
2. Pick the lane given by `lane_index`, if the site file sets one. Otherwise pick the kerb-side lane: SUMO numbers lanes from the outer edge, so in a left-hand network index 0 is the leftmost lane, nearest the kerb. Task 7 confirms the numbering against the fixture. A gate across oncoming traffic needs `lane_index` set explicitly.
3. Walk backwards from the gate end until `detector_length_m` is covered.

The output is a continuous lane sequence for `laneAreaDetector lanes=`, with `pos` on the first lane and `end_pos` on the last (M2 design §4.3). Any gap, a missing way, or a sequence too short fails the build with the site and approach named (R6.3).

## 7. Bundle (R5)

```
inputs/net/<region>/<version>/
  manifest.json      M2 contract: {"region", "version", "net_file": "net.net.xml.gz", "netconvert_version",
                     "geo_referenced": true, "sites": [...], "sha256": {every file below}}
  net.net.xml.gz     gzip with mtime 0 and no file name, so the bytes depend only on the network
  sites/<site>/gates.json
  build.json         region file hash; extract url, sha256, osm_timestamp; options file + hash;
                     netconvert and osmium versions; arch; netconvert warnings (count + first 20); wall time; peak RSS
  checks.json        §5
  ATTRIBUTION.txt    © OpenStreetMap contributors; ODbL 1.0
  source/region.osm.pbf   the clipped extract (OQ-13)
```

- `bundle.py` writes to a temporary folder and renames it into place. It refuses if `inputs/net/<region>/<version>/` exists (R5.4).
- `manifest.json` is written last.
- Peak memory comes from `resource.getrusage(RUSAGE_CHILDREN)` after netconvert, which runs in its own process.

## 8. Gate-area review (R7)

`simkit net review-pack --bundle DIR --site S --radius-m R --out DIR` writes:
- `review.net.xml`: the bundle network cropped to a box of `R` metres around the site's gates (`netconvert --keep-edges.in-boundary`, using the gates' x/y);
- `checklist.md`, prefilled with the site, network version and manifest hash, plus these items:
  - turn lanes on each approach;
  - one-way directions;
  - merged junctions (`--junctions.join`);
  - lane counts and widths;
  - signal positions and phases;
  - the gate's connections into the site;
  - left-hand driving;
  - each gate detector's lanes and length.

You open `review.net.xml` in netedit, go through the checklist, and commit `scenarios/sites/<site>/review-<version>.md` yourself (R7.2). Agents never write that file (R7.3). `R` has no default (OQ-9).

## 9. Upload (Ahmad; R8.3)

`sim/tools/upload_network.sh <store> <region> <version>`. The header says agents never run it. The script:
1. Refuses if `s3://sumo-sim-<account>-<region>/inputs/net/<region>/<version>/manifest.json` exists (`aws s3api head-object`).
2. Uploads every file except `manifest.json`.
3. Uploads `manifest.json` last, so a half-uploaded version has no manifest and M2 refuses it (exit 3).

The bucket name comes from M1's stack output; nothing is hard-coded.

## 10. Failure handling

| Failure | Where | Effect | Response |
| --- | --- | --- | --- |
| Extract hash differs from the region file | step 1 | stop, nothing written | new extract means updating the region file in a PR (AGENTS §8) |
| District matches 0 or ≥2 relations | step 2 | stop | fix names or aliases in the region file (R1.3, OQ-15) |
| netconvert exits non-zero | step 4 | stop | options or extract problem; warnings in the log tail |
| A check fails | step 5 | `checks.json` written beside the work dir; no bundle; exit non-zero | report it (R10.1). Fix the cause in OSM handling or options in a reviewed change, never by loosening a threshold without your sign-off |
| Gate approach does not resolve | step 6 | no bundle | fix the site file (R6.3) |
| Version exists | step 7 | refuse | pick the next version (D5) |
| Upload interrupted | Ahmad's upload | no manifest in S3 | re-run the upload; M2 refuses a bundle without a manifest |

Exit codes follow simkit's classes (M2 design §11): 2 invalid input, 3 missing input, 4 tool error (netconvert, osmium, sumo), 7 checks failed (new, network build only).

## 11. Silent failures that apply here

| Silent failure | Guard |
| --- | --- |
| `--fcd-output.geo` on a non-geo-referenced network (AGENTS §9) | Geo check, with round-trip error against OSM coordinates (R4.6); manifest flag |
| Teleports (AGENTS §9) | Test run requires zero (R4.5) |
| Right-hand network for a left-hand country (new; P4) | `--lefthand true`; the build asserts `<net lefthand="true">` before checks run |
| Roads silently deleted by repair options | No repair options (D4) |
| Roads missing because of `keep-edges.by-vclass` | Kilometres by road class in `build.json`, compared in review (R10.1) |
| Clip boundary producing fake dead ends | Complete-ways clip; exemption outside the polygon (D3) |
| Default typemap speeds treated as Malaysian | Recorded as uncalibrated (OQ-10) |

## 12. Testing

| Level | Where | What |
| --- | --- | --- |
| Unit | CI host, no SUMO | `sumolib` is a pure-Python package, so the check functions run on the committed `.net.xml` fixtures (built once in the image by task 3). Also region and site models, polygon tests, bundle writing and the existing-version refusal, and `upload_network.sh` syntax (`bash -n`) |
| Golden | In the image (`pytest -m golden`, which CI already runs) | `test_net_build.py`: (1) the clean fixture passes every check and writes a bundle; (2) each broken fixture fails exactly its check and writes no bundle; (3) two builds of the clean fixture are identical after the header strip; (4) the fixture site resolves to the expected lane sequence; (5) the network says `lefthand="true"`; (6) a review pack is produced |
| Real region | Locally, by the build agent (task 10), not in CI | The Klang Valley build, its checks, timings and sizes into `docs/60` |
