# M3 Network build: completion report (stage 50)

Built by Claude Code from `.kiro/specs/m3-network-build/tasks.md` on 7 Dec 2026: tasks 1–8 and 11–13, the synthetic half of M3. Every verification's real output is in `docs/60-evidence/m3-network-build.md`. Nothing here called AWS. Network access was used only to install software: `docker build` (Debian and PyPI packages for the image), `pip install` in `sim/tools/host_checks.sh` and `lambdas/checks.sh`, and `npm ci` and the Node image pull in `infra/scripts/ci-local.sh`. Every run of the network build itself used `--network none`.

## Start condition and what is still to come

- M2 is merged (PRs #6, #7, #8, #10), and so is M3's spec (PR #4).
- **The spec revision this build relies on.** The build branch sits on `spec/m3-before-build`, a revision of the M3 spec that is not merged yet. It came from checking the merged spec against M2's and M4's code, Kiro's review of PR #4, and three independent Claude reviews. Merge that spec PR before this build PR.
- **Tasks 9, 10 and 14 are not in this PR** (tasks.md › Two deliveries; D9). They need the real Klang Valley extract:
  - after this PR merges and Ahmad answers OQ-2 (which extract), Claude Code writes one Kiro worker task for tasks 9 and 10;
  - task 14 then commits the pinned region file and the Klang Valley figures.

  So M3's done-when ("the golden region passes the automated checks") is not met by this PR. The gate-area half waits for OQ-1, the golden site.

## What was built, by task

| Task | What | Files |
| --- | --- | --- |
| 1 | Region and site models, the district lookup (aliases; `admin_level` narrowing; accents, case and spaces ignored), polygons, UTM both ways, the Klang Valley region file, the region and site schemas | `sim/simkit/net/{__init__,region,sites,polygon,utm}.py`, `sim/simkit/schema_export.py`, `scenarios/regions/klang-valley.yaml`, `scenarios/regions/.gitattributes`, `scenarios/schema/{region,site}.schema.json`, `sim/tests/unit/net/test_{region,polygon,utm}.py` |
| 2 | osmium-tool in the image; the options file; the five synthetic OSM fixtures; every option confirmed and questions (a)–(f) answered | `sim/Dockerfile`, `sim/pyproject.toml`, `sim/simkit/net/{netconvert.osm.cfg,attribution.txt}`, `sim/tools/make_net_fixtures.py`, `sim/tests/golden/net_build/{osm,regions,sites}/*`, `sim/tools/check_net_options.sh` |
| 3 | The build's first steps (boundaries, per-district clip and merge, OSM XML, netconvert with its own peak memory, header strip, left-hand assertion); the committed network fixtures | `sim/simkit/net/{osm,convert}.py`, `sim/simkit/errors.py` (`ToolFailed`), `sim/tools/check_net_fixtures.py`, `sim/tests/fixtures/net/*`, `sim/tests/unit/net/test_convert.py` |
| 4 | The edge graph (streamed XML), the checks report, the geo check | `sim/simkit/net/checks/{__init__,graph,report,geo}.py`, `sim/tests/unit/net/{netfix,test_checks_geo}.py` |
| 5 | Islands, connections, dead ends | `sim/simkit/net/checks/{islands,connections}.py`, `sim/tests/unit/net/test_checks_graph.py` |
| 6 | The empty-network test run | `sim/simkit/net/checks/testrun.py`, `sim/tests/golden/net_build/test_net_build.py` |
| 7 | Gate resolution | `sim/simkit/net/sites.py`, `sim/tests/unit/net/test_sites.py` |
| 8 | Bundle, `simkit net fetch | check-region | build | check`, exit 8 | `sim/simkit/net/{bundle,cli,review}.py`, `sim/simkit/cli.py`, `sim/simkit/errors.py` (`NetworkChecksFailed`), `sim/tests/unit/net/{test_bundle,test_fetch}.py`, `test_net_build.py` |
| 11 | The review pack and its checklist | `sim/simkit/net/review.py`, `test_net_build.py` |
| 12 | Ahmad's upload script, tested against a stub `aws` | `sim/tools/upload_network.sh`, `sim/tests/unit/net/test_upload_network.py` |
| 13 | CI-equivalent run, this report, the evidence | `docs/50-implementations/m3-network-build.md`, `docs/60-evidence/m3-network-build.md` |

M2's files this module touches, all listed in the spec: `sim/Dockerfile` (osmium-tool), `sim/pyproject.toml` (package data), `sim/simkit/cli.py` (registers `simkit net`), `sim/simkit/errors.py` (`ToolFailed`, exit 8) and `sim/simkit/schema_export.py` (two schemas). Regenerating `scenarios/schema/` changed no existing schema's content; on this Windows checkout the working copies only went from CRLF to LF.

## Task 2's answers (the build image, 7 Dec 2026)

- **Versions:** netconvert and sumo 1.28.0, built with PROJ, Parquet and GDAL; osmium 1.18.0 from Debian 13.
- **(a)** netconvert does not read `.osm.pbf` ("Quitting (on error)"). It reads the gzipped OSM XML the build gives it, as design §4 planned.
- **(b)** The OSM import writes `+proj=utm +zone=47 +ellps=WGS84 +datum=WGS84 +units=m +no_defs` with and without `--proj.utm`. The option stays, so a SUMO without PROJ fails loudly.
- **(c)** `--roundabouts.guess` defaults to true. The other defaults match design §4's table.
- **(d)** Lane 0 is the kerb-side lane in a left-hand network: on eastbound road A, lane 0 lies north of lane 1.
- **(e)** netconvert expands `${SUMO_HOME}` in the options file. A missing type file is an error that names the expanded path, not a silent fallback.
- **(f)** The checks rest on four facts:
  - `origId` is written on the lanes only (47 lanes, no edges);
  - the end of a two-way road is a `priority` junction;
  - the junction types are `priority`, `traffic_light` and `internal`;
  - the turnaround of a left-hand network is written `dir="T"`. The connections check therefore judges a connection by where it leads, not by its code (see "Changed after the final independent review").

  `highway.service` edges are kept, because the options file lists `delivery` (OQ-19).

## Deviations from the plan, with reasons

0. **Order of work.** tasks.md says to run each task's verification before starting the next. Docker Desktop was off while the code was written, so every task's code existed before any verification ran. The verifications then ran in task order, and two found faults that were fixed before going on (deviations 1 and 2). After the final review (below), every verification ran again, in order, on the final tree: docs/60 holds that second run.

1. **Task 1: four ruff findings fixed before going on.** Two lines over 120 characters, an unused import, and a missing blank line. CI's lint step runs inside `host_checks.sh`, so task 1's verification found them first.
2. **Task 7: the merged-gate test uses another node.** The first version expected netconvert to merge corner node 103, where ways 2001 and 2002 meet. netconvert kept it: `--geometry.remove` does not join edges whose street names differ, and the two ring ways carry different names. The test now uses node 402, a bend inside way 4001 that netconvert did merge away. It asserts the node is not a junction, then that a gate there stops the build. The rule under test is unchanged.
3. **Fixtures are generated, not hand-written.** The first draft of task 3 said "hand-write". `make_net_fixtures.py` writes all five, so the "one defect each" rule is visible in one place. Everything stays synthetic and labelled. The spec revision records this.
4. **`stuck.osm` replaces `broken_junction.osm`.** No junction geometry reliably holds a vehicle still for 300 s under a light load. A primary way tagged `maxspeed=0.2` does: in task 6, 360 of 360 test trips ran on `clean` with 0 teleports, and on `stuck` with 28. A mis-tagged `maxspeed` is a real OSM error class. The spec revision records this too.

## Changed after the final independent review

A fourth Claude review read the built code and probed the image. Its must-fix findings changed both the code and the unmerged spec revision, so none of them is a deviation from the spec this PR builds:

- **Connections (R4.3).** At the end of a dual carriageway, netconvert's only link from one carriageway onto the other is coded as a turnaround. The first version dropped every turnaround, so it would have failed every such end in the Klang Valley. The check now compares connection targets with the ways on, so only a U-turn onto the edge's own reverse fails to count. A unit case builds a dual-carriageway end, which the fixtures lack.
- **Out-of-memory exits.** `netconvert`, `sumo` and `duarouter` on the image's `PATH` are the SUMO wheel's Python wrappers, which turn a binary killed by signal N into exit 256 − N. An out-of-memory SIGKILL therefore showed as "exit 247". simkit now names the signal and the memory hint.
- **`fetch`.** It refuses a download shorter than its `Content-Length`, never replaces an extract already in the folder, and leaves no `.part` file behind. New tests use `file://` URLs.
- **Smaller fixes:**
  - only the matched districts' polygons are read;
  - with no site, the network is not read a second time;
  - a reused `--work` folder is cleared of old records;
  - the build refuses a region file with no extract URL;
  - `build.json` records the CPU's FMA/AVX flags;
  - four error paths that ended in a traceback now exit with their designed codes;
  - the review-pack test checks every checklist item;
  - task 2's evidence shows the fixture generator reproducing the committed OSM files.

## For Ahmad

- **Memory for the real build.** The final review ran the test run in this image on a generated grid of 160,000 edges and 40,000 junctions. randomTrips peaked at 1.3 GiB, duarouter at 3.1 GiB and `sumo` at 8.5 GiB (244 s). This laptop's Docker VM has 9.7 GiB, and the Klang Valley will be larger. Tasks 9 and 10 record `docker info` first and stop on an out-of-memory kill. The machine is your choice.
- **The first real build will probably fail a check.** Genuine dead ends on secondary and tertiary roads (rural Hulu Langat and Kuala Langat, jetties, roads that continue as tracks) fail R4.4 under OQ-5's default. Kiro reports what it finds; OQ-5 decides what follows.

- **Open questions that block M3's second half:** OQ-2, the extract source, is needed before the Kiro task is written. OQ-17 (a site added means a new network version, so worlds go stale) and OQ-19 (how lorries use service roads) need an answer before the golden site and M5b.
- **Defaults shipped until answered:** OQ-3 to OQ-19, as the spec's "Until answered" column says (OQ-17: a site change means a new network version; OQ-19: service roads kept, nothing else changed). Every threshold is a test setting in the region file, recorded in `checks.json`.
- **Proposed rule changes:** P1–P5 (requirements.md). Apply none until you approve them.
- **Never run by an agent:** `sim/tools/upload_network.sh`. It ran only against a stub `aws`, in a container with no AWS CLI and no credentials.

## SUMO and tool options this module uses

- **netconvert, from the options file:**
  - `--type-files ${SUMO_HOME}/data/typemap/osmNetconvert.typ.xml`, `--lefthand true`, `--proj.utm true`;
  - `--output.original-names true`, `--output.street-names true`;
  - `--keep-edges.by-vclass passenger,motorcycle,truck,trailer,bus,delivery`;
  - `--geometry.remove true`, `--roundabouts.guess true`, `--ramps.guess true`, `--junctions.join true`, `--tls.join true`.
- **netconvert, on the command line:** `--osm-files` and `--output-file` (paths only). The review pack uses `-s` (`--sumo-net-file`) and `--keep-edges.in-boundary`.
- **Test run:**
  - `randomTrips.py -n --seed --period --begin --end --no-validate --vclass passenger -o`;
  - `duarouter -n --route-files --write-trips true --ignore-errors true --seed --no-step-log true -o`;
  - `sumo -n -r --begin 0 --end --statistic-output --no-step-log true --seed`. `--time-to-teleport` stays at SUMO's default.
- **osmium:** `fileinfo -g` (and `-e -g`); `tags-filter`; `cat -t relation -f osm`; `export --geometry-types=polygon -f geojsonseq --attributes=type,id --add-unique-id=type_id`; `extract --config --strategy complete_ways`; `merge`; `getid --id-file` (with `--add-referenced` for gate ways). All of them use `-o`, `-O` and `--no-progress`.
- **Deliberately not set:** `--keep-edges.components` and `--remove-edges.isolated` (D4); `--tls.guess-signals`, `--tls.discard-simple`, `--tls.guess` and `--tls.default-type` (OQ-12); `--osm.turn-lanes`, `--osm.lane-access` and `--osm.annotate-defaults` (OQ-18).
