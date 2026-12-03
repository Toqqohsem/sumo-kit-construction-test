# M3 Network build: tasks

Stage 40 (plan, part 2). Execute in order, and run each task's verification before starting the next (AGENTS §6). Paste every verification's real output into `docs/60-evidence/m3-network-build.md`. Record deviations, with reasons, in `docs/50-implementations/m3-network-build.md`.

Conventions:
- **Start condition.** M2's build PR has merged (`sim/Dockerfile` and the `simkit` package exist), because M3 runs in the simkit image (D1). If it has not, stop and ask.
- Commands run from the repository root in a POSIX shell. A verification is one command line; `&&` chains are allowed.
- Image-based verifications rebuild first (`docker build -q -t simkit:dev sim`).
- No task calls AWS.
- Only task 9 needs network access. Every other image run uses `--network none`.
- **Flagged** tasks are the ones this plan is least sure of. Stop and ask whenever reality departs from `design.md`.
- Before task 1, read the merged spec PR's review comments. Answers to OQ-2–OQ-7 and OQ-12 change the region file and the options file.

---

- [ ] 1. **Region and site models, region file** (the boundary definition is hard to change once networks exist)
  - Action:
    - `region.py` and `sites.py` hold pydantic models for the region file and site files (design §3, §6).
    - `polygon.py` provides the multipolygon and a pure-Python point-in-polygon.
    - Write `scenarios/regions/klang-valley.yaml` exactly as design §3: the eight districts from FS › Scale › The first world, with ids still `null`.
    - Extend `simkit schema` to export `region.schema.json` and `site.schema.json`.
  - Files: `sim/simkit/net/__init__.py`, `sim/simkit/net/region.py`, `sim/simkit/net/sites.py`, `sim/simkit/net/polygon.py`, `sim/simkit/schema_export.py`, `scenarios/regions/klang-valley.yaml`, `scenarios/schema/region.schema.json`, `scenarios/schema/site.schema.json`, `sim/tests/unit/net/test_region.py`, `sim/tests/unit/net/test_polygon.py`
  - Depends on: M2 build merged
  - Verify: `pytest sim/tests/unit/net/test_region.py sim/tests/unit/net/test_polygon.py sim/tests/unit/test_schema_export.py -q`
  - Requirements: R1.1, R1.2, R1.4, R6.1, R4.9

- [ ] 2. **osmium in the image; confirm every option** — *flagged*
  - Action:
    - Add `osmium-tool` to `sim/Dockerfile` as a pinned Debian package.
    - Write `netconvert.osm.cfg` with the options in design §4.
    - Write `sim/tools/check_net_options.sh`. It checks every option in design §4 against `netconvert --help`, and the osmium sub-commands used in `osm.py` against `osmium --help`. It also answers, and prints:
      - (a) whether netconvert reads `.osm.pbf` directly;
      - (b) whether OSM import writes a UTM projection without `--proj.utm`;
      - (c) the default of `--roundabouts.guess`;
      - (d) the lane-index convention in a `--lefthand` network.
  - Files: `sim/Dockerfile`, `sim/simkit/net/netconvert.osm.cfg`, `sim/tools/check_net_options.sh`
  - Depends on: 1
  - Verify: `docker build -q -t simkit:dev sim && docker run --rm --network none -v "$PWD/sim/tools:/t:ro" simkit:dev sh /t/check_net_options.sh`
  - Stop and ask: if an option is missing or behaves differently from design §4, or if lanes are not numbered from the kerb in a left-hand network.
  - Requirements: R3.1, R3.2, R3.3, R3.4

- [ ] 3. **Synthetic OSM fixtures and the committed network fixtures**
  - Action:
    - Hand-write the five OSM fixtures and the fixture region and site files (design §2). Each broken fixture differs from `clean.osm` by the one defect its name says.
    - Build each with netconvert in the image using `netconvert.osm.cfg`, and commit the resulting `.net.xml` files under `sim/tests/fixtures/net/` for the host tests.
    - Add a README that lists every fixture, its defect and the build command, and says everything is synthetic.
  - Files: `sim/tests/golden/net_build/osm/*.osm`, `sim/tests/golden/net_build/regions/fixture.yaml`, `sim/tests/golden/net_build/sites/fixture-site.yaml`, `sim/tests/fixtures/net/*.net.xml`, `sim/tests/fixtures/net/README.md`
  - Depends on: 2
  - Verify: `docker build -q -t simkit:dev sim && docker run --rm --network none -v "$PWD/sim/tests:/t:ro" simkit:dev sh -c 'for f in /t/golden/net_build/osm/*.osm; do netconvert -c /opt/simkit/simkit/net/netconvert.osm.cfg --osm-files "$f" -o /tmp/$(basename "$f" .osm).net.xml || exit 1; done && echo built'`
  - Requirements: R9.1, R9.2

- [ ] 4. **Edge graph, islands, connections and dead ends**
  - Action: Implement `checks/graph.py`, `checks/islands.py` and `checks/connections.py` per design §5, plus the `checks.json` report model. Tests on the host fixtures:
    - `clean` passes all three;
    - `island` fails only islands;
    - `dead_end` fails only dead ends;
    - `no_connection` fails only connections;
    - dead ends outside the polygon are exempt and counted;
    - `offenders` carry OSM way ids and are capped at 50.
  - Files: `sim/simkit/net/checks/__init__.py`, `sim/simkit/net/checks/graph.py`, `sim/simkit/net/checks/islands.py`, `sim/simkit/net/checks/connections.py`, `sim/tests/unit/net/test_checks_graph.py`
  - Depends on: 3
  - Verify: `pytest sim/tests/unit/net/test_checks_graph.py -q`
  - Requirements: R4.1, R4.2, R4.3, R4.4, R4.7, R4.9

- [ ] 5. **Geo check**
  - Action: Implement `checks/geo.py` per design §5. Host tests:
    - `clean` passes with an error under tolerance;
    - a copy of the clean fixture with its `<location>` projection removed fails;
    - junction sampling is seeded, so it is the same every run.
  - Files: `sim/simkit/net/checks/geo.py`, `sim/tests/unit/net/test_checks_geo.py`, `sim/tests/fixtures/net/clean_noproj.net.xml`
  - Depends on: 3
  - Verify: `pytest sim/tests/unit/net/test_checks_geo.py -q`
  - Requirements: R4.6, R5.2

- [ ] 6. **Test-run check** — *flagged*
  - Action: Implement `checks/testrun.py` per design §5 (`randomTrips.py` then `sumo`, reading the statistic output). Add a golden test: `clean` gives zero teleports; `broken_junction` gives at least one.
  - Files: `sim/simkit/net/checks/testrun.py`, `sim/tests/golden/net_build/test_net_build.py`
  - Depends on: 4, 5
  - Verify: `docker build -q -t simkit:dev sim && docker run --rm --network none simkit:dev pytest -m golden -k testrun -q`
  - Flag: making `broken_junction.osm` teleport reliably may take a few tries. Change the fixture's geometry, never the check or the test-run settings.
  - Requirements: R4.5

- [ ] 7. **Gate resolution**
  - Action: Implement gate resolution in `sites.py` per design §6. Tests on the fixture site:
    - the expected lane sequence, `pos` and `end_pos`;
    - a missing way, a gap, or a too-short sequence each fail with the site and approach named;
    - `lane_index` overrides the kerb lane.
  - Files: `sim/simkit/net/sites.py`, `sim/tests/unit/net/test_sites.py`
  - Depends on: 2, 3
  - Verify: `pytest sim/tests/unit/net/test_sites.py -q`
  - Requirements: R6.2, R6.3, R6.4

- [ ] 8. **Build pipeline, bundle and `simkit net` commands**
  - Action:
    - Implement `osm.py`, `convert.py`, `bundle.py` and `cli.py` (`fetch`, `check-region`, `build`, `check`) per design §1, §4 and §7: header strip for hashing; gzip with mtime 0; manifest written last; refusal of an existing version; `build.json`; `ATTRIBUTION.txt`.
    - Add golden tests 1–5 from design §12 to `test_net_build.py`.
    - Add host tests for `bundle.py`.
  - Files: `sim/simkit/net/osm.py`, `sim/simkit/net/convert.py`, `sim/simkit/net/bundle.py`, `sim/simkit/net/cli.py`, `sim/simkit/net/attribution.txt`, `sim/simkit/cli.py`, `sim/tests/unit/net/test_bundle.py`, `sim/tests/golden/net_build/test_net_build.py`
  - Depends on: 4, 5, 6, 7
  - Verify: `pytest sim/tests/unit/net/test_bundle.py -q && docker build -q -t simkit:dev sim && docker run --rm --network none simkit:dev pytest -m golden -k net_build -q`
  - Requirements: R2.1–R2.4, R3.5, R3.6, R4.8, R5.1–R5.4, R8.1, R8.2, R9.2, R9.3

- [ ] 9. **Fetch the Klang Valley extract and match the districts** — *flagged: needs network access*
  - Action:
    - With the source Ahmad chose (OQ-2), run `simkit net fetch` outside `--network none`. If your environment requires approval before downloading, ask first and say the file name, source and size.
    - Record the URL, SHA-256 and OSM timestamp in the region file.
    - Run the district lookup, and record each relation id, `name` and `admin_level` (D2).
  - Files: `scenarios/regions/klang-valley.yaml`
  - Depends on: 8
  - Verify: `docker run --rm --network none -v "$PWD/scenarios:/s:ro" -v "$HOME/osm:/osm:ro" simkit:dev simkit net check-region --region /s/regions/klang-valley.yaml --extract /osm/klang-valley-source.osm.pbf` (prints eight matched districts and the verified hash)
  - Stop and ask: if a district matches zero relations or several (R1.3, OQ-15). Never type a relation id from memory.
  - Requirements: R1.2, R1.3, R2.1, R2.2

- [ ] 10. **Build Klang Valley v1 and run the checks** — *flagged*
  - Action:
    - Run `simkit net build --region klang-valley --version v1` under `--network none`, into a local store.
    - Record in the evidence: netconvert wall time and peak memory; edges, junctions, kilometres by road class and signal count; bundle size; the full `checks.json`.
    - If a check fails, record what it found and **stop and ask**. Do not change options, thresholds or the region to make it pass.
  - Files: `docs/60-evidence/m3-network-build.md`, `docs/50-implementations/m3-network-build.md`
  - Depends on: 9
  - Verify: `docker run --rm --network none -v "$PWD/scenarios:/s:ro" -v "$HOME/osm:/osm:ro" -v "$HOME/simstore:/store" --user "$(id -u):$(id -g)" simkit:dev simkit net build --region /s/regions/klang-valley.yaml --extract /osm/klang-valley-source.osm.pbf --version v1 --out /store`
  - Flag: the real OSM network may fail islands or dead ends on its first build. That is a finding for you, not a failure of the task.
  - Requirements: R4.1–R4.9, R5.1–R5.3, R10.1

- [ ] 11. **Review pack**
  - Action: Implement `review.py` and `simkit net review-pack` per design §8. Golden test 6: a pack for the fixture site, with a cropped network that netconvert reloads, and a prefilled checklist. Do not generate a Klang Valley pack: no site is named yet (OQ-1).
  - Files: `sim/simkit/net/review.py`, `sim/simkit/net/cli.py`, `sim/tests/golden/net_build/test_net_build.py`
  - Depends on: 8
  - Verify: `docker build -q -t simkit:dev sim && docker run --rm --network none simkit:dev pytest -m golden -k review -q`
  - Requirements: R7.1, R7.3. (R7.2, the review record, is yours to write after OQ-1; no task writes it.)

- [ ] 12. **Upload script for Ahmad** — *flagged: never run it*
  - Action: Write `sim/tools/upload_network.sh` per design §9. It refuses an existing version and uploads the manifest last. The header says agents never run it. It uses `set -euo pipefail`, and takes the bucket from M1's stack output.
  - Files: `sim/tools/upload_network.sh`
  - Depends on: 8
  - Verify: `bash -n sim/tools/upload_network.sh`
  - Requirements: R8.3

- [ ] 13. **CI-equivalent run, completion report, evidence, build PR**
  - Action:
    - Run the CI commands.
    - Finish docs/50: deviations; option confirmations from task 2; the Dockerfile change; the netconvert `.pbf` answer.
    - Finish docs/60 with every verification's real output and the Klang Valley figures.
    - Open the build PR. List every netconvert option from design §4 as a SUMO option change, and list P1–P4. State plainly that the gate-area half of done-when waits for OQ-1.
  - Files: `docs/50-implementations/m3-network-build.md`, `docs/60-evidence/m3-network-build.md`
  - Depends on: 1–12
  - Verify: `ruff check sim && pytest sim/tests -m "not golden" && docker build -t simkit:ci sim && docker run --rm simkit:ci pytest -m golden`
  - Requirements: all; AGENTS §12
