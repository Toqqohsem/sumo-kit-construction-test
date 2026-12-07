# M3 Network build: tasks

Stage 40 (plan, part 2). Execute in order, and run each task's verification before starting the next (AGENTS §6). Each verification uses only what this task and earlier ones built. Paste every verification's real output into `docs/60-evidence/m3-network-build.md`. Record deviations, with reasons, in `docs/50-implementations/m3-network-build.md`.

Conventions:
- **Start condition.** M2's build PR has merged (`sim/Dockerfile` and the `simkit` package exist), because M3 runs in the simkit image (D1). Met: PR #6, with follow-ups #7, #8 and #10. This amendment's spec PR also merges before the build PR opens.
- Commands run from the repository root in a POSIX shell. A verification is one command line; `&&` chains are allowed. On Windows Git Bash, set `MSYS_NO_PATHCONV=1` and give `docker -v` a Windows path (`$(pwd -W)`), as M2's deviation 3 records. Host tests that need a POSIX bash run in `sim/tools/host_checks.sh`'s container there.
- Image-based verifications rebuild first (`docker build -q -t simkit:dev sim`).
- No task calls AWS.
- Only task 9 needs network access, and it is Kiro's (D9). Every other image run uses `--network none`.
- **Flagged** tasks are the ones this plan is least sure of. Stop and ask whenever reality departs from `design.md`.
- The spec PR's review comments (Kiro's review of PR #4) were read before the build and led to the 7 Dec amendment, with three independent Claude reviews. No open question had an answer then, so each "Until answered" default ships. Answers to OQ-2–OQ-7, OQ-12, OQ-16, OQ-18 and OQ-19 change the region file and the options file.
- **Two deliveries.** The build PR carries tasks 1–8 and 11–13, proven on the synthetic fixtures. Tasks 9 and 10 run on the real Klang Valley extract as one Kiro worker task, after the build PR merges and OQ-2 is answered (D9). Task 14 (Claude Code) then records the results. AGENTS §12 expects every task done in the build PR, so the build PR says this split plainly.

---

- [ ] 1. **Region and site models, region file, polygon and UTM** (the boundary definition is hard to change once networks exist)
  - Action:
    - `region.py` and `sites.py` hold pydantic models for the region file and site files (design §3, §6), including the district lookup with aliases and `admin_level` narrowing.
    - `polygon.py` provides district multipolygons and a pure-Python point-in-polygon; `utm.py` converts UTM WGS84 both ways (D10).
    - Write `scenarios/regions/klang-valley.yaml` exactly as design §3: the eight districts from FS › Scale › The first world, with ids still `null`. Add `scenarios/regions/.gitattributes`.
    - Extend `simkit schema` to export `region.schema.json` and `site.schema.json`.
  - Files: `sim/simkit/net/__init__.py`, `sim/simkit/net/region.py`, `sim/simkit/net/sites.py`, `sim/simkit/net/polygon.py`, `sim/simkit/net/utm.py`, `sim/simkit/schema_export.py`, `scenarios/regions/klang-valley.yaml`, `scenarios/regions/.gitattributes`, `scenarios/schema/region.schema.json`, `scenarios/schema/site.schema.json`, `sim/tests/unit/net/test_region.py`, `sim/tests/unit/net/test_polygon.py`, `sim/tests/unit/net/test_utm.py`
  - Depends on: M2 build merged
  - Verify: `pytest sim/tests/unit/net/test_region.py sim/tests/unit/net/test_polygon.py sim/tests/unit/net/test_utm.py sim/tests/unit/test_schema_export.py -q`
  - Requirements: R1.1, R1.2, R1.3, R1.4, R6.1, R4.9

- [ ] 2. **osmium in the image, the synthetic OSM fixtures, and every option confirmed** — *flagged*
  - Action:
    - Add `osmium-tool` to the `apt-get install` line in `sim/Dockerfile`, unpinned like M2's libraries (design §2).
    - Write `netconvert.osm.cfg` with the options in design §4. It holds no input or output path (R3.1). Add it and `attribution.txt` to the package data in `sim/pyproject.toml`: the image installs simkit non-editable.
    - Write `make_net_fixtures.py` and run it: the five OSM fixtures (design §2), each broken one differing from `clean.osm` by the one defect its name says; and the fixture region and site files. The image copies them in with `sim/tests`.
    - Write `sim/tools/check_net_options.sh`. It checks every option the build uses against the tool's own `--help`: netconvert (design §4, the review pack's `--sumo-net-file` and `--keep-edges.in-boundary`), sumo, duarouter and `randomTrips.py` (the test run), and each osmium sub-command in `osm.py` with the output options it is given. It prints netconvert's defaults from `--save-template`, and answers, on `clean.osm`:
      - (a) whether netconvert reads `.osm.pbf` directly, and that it reads the gzipped OSM XML the build gives it;
      - (b) whether OSM import writes a UTM projection without `--proj.utm`, and that this build writes one with it (the wheel must carry PROJ);
      - (c) the default of `--roundabouts.guess`;
      - (d) that lane 0 is the kerb-side lane in a `--lefthand` network;
      - (e) that netconvert expands `${SUMO_HOME}` in the options file;
      - (f) that `origId` sits on the lanes; the junction types and the type at a two-way road's end; the edge types; and the connection `dir` values, with the turnaround written as `t` or `T`.
    - It exits non-zero when an option is missing or an answer contradicts design §4, §5 or §6.
  - Files: `sim/Dockerfile`, `sim/pyproject.toml`, `sim/simkit/net/netconvert.osm.cfg`, `sim/simkit/net/attribution.txt`, `sim/tools/make_net_fixtures.py`, `sim/tests/golden/net_build/osm/*.osm`, `sim/tests/golden/net_build/regions/fixture.yaml`, `sim/tests/golden/net_build/sites/fixture-site.yaml`, `sim/tools/check_net_options.sh`
  - Depends on: 1
  - Verify: `python sim/tools/make_net_fixtures.py && docker build -q -t simkit:dev sim && docker run --rm --network none -v "$PWD/sim/tools:/t:ro" simkit:dev sh /t/check_net_options.sh`
  - Stop and ask: if an option is missing or behaves differently from design §4, if this build cannot write a UTM projection, if lanes are not numbered from the kerb in a left-hand network, or if the turnaround is written other than `t` or `T`.
  - Requirements: R3.1, R3.2, R3.3, R3.4

- [ ] 3. **The build's first steps, and the committed network fixtures**
  - Action:
    - In `osm.py`: the boundary lookup and polygons, the per-district clip and merge, and OSM XML for netconvert. In `convert.py`: `run_tool` (output in files, peak memory from `os.wait4`), `run_netconvert`, the header strip and the left-hand assertion. Add the `ToolFailed` class to `sim/simkit/errors.py`.
    - Write `check_net_fixtures.py`, which builds each OSM fixture through these steps. Run it with `--write` in the image and commit the resulting `.net.xml` files under `sim/tests/fixtures/net/` for the host tests.
    - Add a README that lists every fixture, its defect and the build commands, and says everything is synthetic.
  - Files: `sim/simkit/net/osm.py`, `sim/simkit/net/convert.py`, `sim/simkit/errors.py`, `sim/tools/check_net_fixtures.py`, `sim/tests/fixtures/net/*.net.xml`, `sim/tests/fixtures/net/README.md`
  - Depends on: 2
  - Verify: `docker build -q -t simkit:dev sim && docker run --rm --network none -v "$PWD/sim/tests:/t:ro" -v "$PWD/sim/tools:/tools:ro" simkit:dev python /tools/check_net_fixtures.py /t` (rebuilds every fixture from its OSM file and fails unless each equals the committed `.net.xml`)
  - Requirements: R2.3, R3.5, R9.1, R9.2

- [ ] 4. **Edge graph and the geo check**
  - Action: Implement `checks/graph.py`, `checks/report.py`, `checks/geo.py` (with the network-to-longitude/latitude conversions) and the `checks` package, whose `run_all` imports the check modules only when called. Host tests on the clean fixture, with OSM node coordinates parsed in pure Python (`netfix.py`):
    - `clean` passes with an error under tolerance;
    - the same network with its `<location>` projection removed fails;
    - a network with no eligible junction fails;
    - a network shifted by 5 m fails, with an error near 5 m;
    - a sampled node missing from the extract fails;
    - junction sampling is seeded, so it is the same every run.
  - Files: `sim/simkit/net/checks/__init__.py`, `sim/simkit/net/checks/graph.py`, `sim/simkit/net/checks/report.py`, `sim/simkit/net/checks/geo.py`, `sim/tests/unit/net/netfix.py`, `sim/tests/unit/net/test_checks_geo.py`
  - Depends on: 1, 3
  - Verify: `pytest sim/tests/unit/net/test_checks_geo.py -q`
  - Requirements: R4.6, R4.7, R5.2

- [ ] 5. **Islands, connections and dead ends**
  - Action: Implement `checks/islands.py` and `checks/connections.py` per design §5. Tests on the host fixtures, with the district polygon read from the OSM fixture in pure Python:
    - `clean` passes all three;
    - `island` fails only islands;
    - `dead_end` fails only dead ends;
    - `no_connection` fails only connections, although its street keeps a turnaround;
    - dead ends outside the polygon are exempt and counted;
    - `offenders` carry OSM way ids and are capped at 50;
    - the checks leave the network file unchanged.
  - Files: `sim/simkit/net/checks/islands.py`, `sim/simkit/net/checks/connections.py`, `sim/tests/unit/net/test_checks_graph.py`
  - Depends on: 4
  - Verify: `pytest sim/tests/unit/net/test_checks_graph.py -q`
  - Requirements: R4.1, R4.2, R4.3, R4.4, R4.7, R4.9

- [ ] 6. **Test-run check** — *flagged*
  - Action: Implement `checks/testrun.py` per design §5 (`randomTrips.py` without validation, duarouter, `sumo`, the statistic output), with each tool's timings kept out of `checks.json`. Golden test on the committed fixtures: `clean` gives zero teleports; `stuck` gives at least one.
  - Files: `sim/simkit/net/checks/testrun.py`, `sim/tests/golden/net_build/test_net_build.py`
  - Depends on: 3, 4
  - Verify: `docker build -q -t simkit:dev sim && docker run --rm --network none simkit:dev pytest -m golden -k testrun -q`
  - Flag: if `stuck.osm` does not teleport reliably, change the fixture, never the check or the test-run settings.
  - Requirements: R4.5

- [ ] 7. **Gate resolution**
  - Action: Implement gate resolution in `sites.py` per design §6. Tests on the clean fixture:
    - the expected kerb-lane sequence, ending at the gate node, with `pos` and `end_pos` covering the detector length;
    - `lane_index` overrides the kerb lane;
    - `end_node` names the same gate, and a node off the walk fails;
    - a gate node merged away by `--geometry.remove` fails;
    - a missing way, a gap, or a too-short sequence each fail with the site and approach named.
  - Files: `sim/simkit/net/sites.py`, `sim/tests/unit/net/test_sites.py`
  - Depends on: 3, 4
  - Verify: `pytest sim/tests/unit/net/test_sites.py -q`
  - Requirements: R6.2, R6.3, R6.4, R6.5

- [ ] 8. **Build pipeline, bundle and `simkit net` commands**
  - Action:
    - Implement `bundle.py` and `cli.py` (`fetch`, `check-region`, `build`, `check`) per design §1 and §7, and register `simkit net` in `sim/simkit/cli.py`:
      - the existing version refused at step 1; a store that is not a local folder refused; work-folder and store errors as exit 6;
      - `check-region --write` creating its folder;
      - `region.geojson`; the source extract hashed in `build.json`, not the manifest;
      - the manifest validated as M2's `NetworkManifest` before it is written, and written last;
      - `build.json` with the type file, every tool's timings and the network's size, kept with `checks.json` in the work folder on a failed check;
      - `ATTRIBUTION.txt`; exit 8 for failed checks (`NetworkChecksFailed` in `sim/simkit/errors.py`).
    - `review.py` is created here with its `review-pack` command registered, because `cli.py` registers it; task 11 completes and tests it.
    - Add the golden tests of design §12 to `test_net_build.py`, and host tests for `bundle.py`.
  - Files: `sim/simkit/net/bundle.py`, `sim/simkit/net/cli.py`, `sim/simkit/net/review.py`, `sim/simkit/cli.py`, `sim/simkit/errors.py`, `sim/tests/unit/net/test_bundle.py`, `sim/tests/golden/net_build/test_net_build.py`
  - Depends on: 5, 6, 7
  - Verify: `pytest sim/tests/unit/net/test_bundle.py -q && docker build -q -t simkit:dev sim && docker run --rm --network none simkit:dev pytest -m golden -k "net_build and not review" -q`
  - Requirements: R2.1–R2.4, R3.5, R3.6, R4.8, R5.1–R5.4, R8.1, R8.2, R9.2, R9.3

- [ ] 9. **Fetch the Klang Valley extract and match the districts** — *flagged: Kiro worker task, needs network access* (D9)
  - Action: after the build PR merges and Ahmad answers OQ-2, Claude Code writes one Kiro worker task issue from the template, covering tasks 9 and 10, with the URL Ahmad chose. Kiro runs exactly these, in order, from the repository root, recording each command and its output:
    1. `docker info` (the first record: Docker runs, with its memory limit);
    2. `mkdir -p kiro-runs/<issue> "$HOME/osm" "$HOME/simstore" "$HOME/simwork"`;
    3. `docker build -t simkit:dev sim`;
    4. `docker run --rm --user "$(id -u):$(id -g)" -v "$HOME/osm:/osm" simkit:dev simkit net fetch --url <URL> --out /osm` (network access), which writes `/osm/<file>` and `/osm/<file>.fetch.json`;
    5. the verification below, which writes the pinned copy of the region file to `kiro-runs/<issue>/klang-valley.yaml`.

    Kiro reports the URL, SHA-256, size, OSM timestamp, and each district's relation id, `name` and `admin_level` (D2).
  - Files (Kiro's PR): `kiro-runs/<issue>/klang-valley.yaml`, `kiro-runs/<issue>/region-lookup.txt`, `docs/60-evidence/kiro-<issue>.md`. The extract itself is not committed (the template's 50 MB rule).
  - Depends on: the build PR merged; OQ-2 answered
  - Verify: `docker run --rm --network none --user "$(id -u):$(id -g)" -v "$PWD:/w" -v "$HOME/osm:/osm:ro" -w /w simkit:dev simkit net check-region --region scenarios/regions/klang-valley.yaml --extract /osm/<file> --url <URL> --write kiro-runs/<issue>/klang-valley.yaml` (exits 0 only when all eight districts match one relation each; prints them and the hash)
  - Stop and report: if a district matches zero relations or several (R1.3, OQ-15), with the candidates the command lists. Never type a relation id from memory.
  - Requirements: R1.2, R1.3, R2.1

- [ ] 10. **Build Klang Valley v1 and run the checks** — *flagged: same Kiro worker task* (D9)
  - Action (Kiro):
    - Run the verification below: the build under `--network none`, with the pinned copy from task 9, into a local store, with its work folder kept.
    - Run the same build a second time into a second store (`$HOME/simstore2`, work folder `/work/klang-valley-v1-b`), and report both `net.net.xml.gz` SHA-256s. They must be equal (R3.5): this separates a run-to-run difference from the cross-machine comparison of D9.
    - Memory: in the build image, the test run's `sumo` peaked at 8.5 GiB on a generated 160,000-edge grid (the final review's probe), and the Klang Valley will be larger. If a tool is killed for memory (exit 4, "SIGKILL: usually out of memory"), report `docker info`'s memory limit and the work folder's `build.json`, and stop; Ahmad picks a larger machine.
    - Report netconvert wall time and peak memory; edges, junctions, kilometres by edge type, signalised junctions and signal programs; bundle size; the full `checks.json` and `build.json`; `manifest.json` and the SHA-256 of `net.net.xml.gz`.
    - If a check fails (exit 8), report `checks.json` and `build.json` from the work folder and **stop**. Kiro changes no option, threshold or region to make it pass.
  - Files (Kiro's PR): `kiro-runs/<issue>/{checks.json,build.json,manifest.json,region.geojson,figures.txt}`, `docs/60-evidence/kiro-<issue>.md`. `region.geojson` is the bundle's, copied as is; its size is reported, and over 50 MB it is reported instead of committed.
  - Depends on: 9
  - Verify: `docker run --rm --network none --user "$(id -u):$(id -g)" -v "$PWD:/w:ro" -v "$HOME/osm:/osm:ro" -v "$HOME/simstore:/store" -v "$HOME/simwork:/work" -w /w simkit:dev simkit net build --region kiro-runs/<issue>/klang-valley.yaml --extract /osm/<file> --version v1 --out /store --work /work/klang-valley-v1`
  - Flag: the real OSM network may fail a check on its first build. That is a finding for Ahmad, not a failure of the task.
  - Requirements: R4.1–R4.9, R5.1–R5.3, R10.1

- [ ] 11. **Review pack**
  - Action: Complete `review.py` and `simkit net review-pack` per design §8. Golden test: a pack for the fixture site holds exactly its cropped network and checklist; the network reloads in netconvert and is still left-hand; the checklist carries the manifest hash and every item of design §8. Do not generate a Klang Valley pack: no site is named yet (OQ-1).
  - Files: `sim/simkit/net/review.py`, `sim/tests/golden/net_build/test_net_build.py`
  - Depends on: 8
  - Verify: `docker build -q -t simkit:dev sim && docker run --rm --network none simkit:dev pytest -m golden -k review -q`
  - Requirements: R7.1, R7.3. (R7.2, the review record, is yours to write after OQ-1; no task writes it.)

- [ ] 12. **Upload script for Ahmad** — *flagged: never run it against AWS*
  - Action:
    - Write `sim/tools/upload_network.sh` per design §9. The header says agents never run it. It uses `set -euo pipefail`, and takes the bucket from M1's stack output for the stage given.
    - Host test with a stub `aws` first on `PATH`, sealed as design §12 says. The script runs only against the stub, in a container with no AWS CLI and no credentials, which keeps CLAUDE.md's rule. Cases as design §12.
  - Files: `sim/tools/upload_network.sh`, `sim/tests/unit/net/test_upload_network.py`
  - Depends on: 8
  - Verify: `bash -n sim/tools/upload_network.sh && bash sim/tools/host_checks.sh sim/tests/unit/net/test_upload_network.py`
  - Requirements: R8.3

- [ ] 13. **CI-equivalent run, completion report, evidence, build PR**
  - Action:
    - Run the CI commands.
    - Finish docs/50: deviations; option confirmations from task 2; the Dockerfile change; the netconvert input answer.
    - Finish docs/60 with every verification's real output.
    - Open the build PR. List every netconvert, SUMO, duarouter, `randomTrips.py` and osmium option the build uses as a SUMO option change, and list P1–P5. State plainly that tasks 9 and 10 follow as a Kiro worker task and task 14 as a Claude Code PR, and that the gate-area half of done-when waits for OQ-1.
  - Files: `docs/50-implementations/m3-network-build.md`, `docs/60-evidence/m3-network-build.md`
  - Depends on: 1–8, 11, 12
  - Verify: `ruff check sim && pytest sim/tests -m "not golden" && docker build -t simkit:ci sim && docker run --rm simkit:ci pytest -m golden`
  - Requirements: all but R10.1; AGENTS §12

- [ ] 14. **Record the Klang Valley run** (Claude Code, after reviewing Kiro's PR for tasks 9 and 10)
  - Action:
    - Review Kiro's PR, checking the matched admin levels: one level for the six Selangor districts and one for Kuala Lumpur and Putrajaya, so no mukim of the same name was taken for a district (OQ-15). A mismatch goes to Ahmad.
    - Commit Kiro's `kiro-runs/<issue>/klang-valley.yaml` as `scenarios/regions/klang-valley.yaml`, byte for byte, so Ahmad's rebuild uses the file Kiro built from.
    - Commit Kiro's `kiro-runs/<issue>/region.geojson` as `scenarios/regions/klang-valley.geojson`, with a line in `scenarios/regions/README.md` giving its ODbL attribution and the network version and extract SHA-256 it came from. M5a reads the district polygons from it (M5a design §1).
    - Change the region test so it asserts the Klang Valley file is pinned, with all eight relations recorded.
    - Add the Klang Valley figures, `checks.json` and the `net.net.xml.gz` SHA-256 (the upload script's argument) to docs/60, and any finding to docs/50.
    - If a check failed, the region file still records the lookup, and the finding goes to Ahmad (task 10's flag). Nothing is tuned.
  - Files: `scenarios/regions/klang-valley.yaml`, `scenarios/regions/klang-valley.geojson`, `scenarios/regions/README.md`, `sim/tests/unit/net/test_region.py`, `docs/50-implementations/m3-network-build.md`, `docs/60-evidence/m3-network-build.md`
  - Depends on: 10
  - Verify: `pytest sim/tests/unit/net/test_region.py -q`
  - Requirements: R1.2, R2.1, R10.1
