# M3 Network build: evidence (stage 60)
Real output of every verification in `.kiro/specs/m3-network-build/tasks.md` that this build PR covers (tasks 1–8 and 11–13), run on 7 Dec 2026 on Ahmad's Windows laptop with Docker Desktop, on the final tree (after the final review's fixes; docs/50). Each block starts with the exact command, echoed with `printf %q`, and ends with its exit code. pip's "new release" notices are left out; nothing else is edited. Tasks 9, 10 and 14 (the real Klang Valley extract) follow in a Kiro worker task and a later PR (docs/50).

## Task 1: region and site models, polygon, UTM, schemas

Verification run through `sim/tools/host_checks.sh` (CI's host step in `python:3.12-slim`): it installs simkit, runs `ruff check sim`, then the task's tests. The schemas were regenerated earlier with `simkit schema --out scenarios/schema` in the same container; `test_schema_export.py` checks the committed files equal a fresh export.

```
$ bash sim/tools/host_checks.sh sim/tests/unit/net/test_region.py sim/tests/unit/net/test_polygon.py sim/tests/unit/net/test_utm.py sim/tests/unit/test_schema_export.py

All checks passed!
.........................................                                [100%]
41 passed in 0.96s
[exit 0]
```

## Task 2: the fixture generator reproduces the committed OSM files

The first part of task 2's verification, with a `git diff` added so the evidence shows the committed `.osm` files are exactly what the generator writes.

```
$ bash -c python\ sim/tools/make_net_fixtures.py\ \&\&\ git\ diff\ --exit-code\ --stat\ --\ sim/tests/golden/net_build/osm\ \&\&\ echo\ \"the\ generator\ reproduces\ the\ committed\ OSM\ fixtures\"
F:\Testing-construction\sumo-sim-kit\sim\tests\golden\net_build\osm\clean.osm
F:\Testing-construction\sumo-sim-kit\sim\tests\golden\net_build\osm\island.osm
F:\Testing-construction\sumo-sim-kit\sim\tests\golden\net_build\osm\dead_end.osm
F:\Testing-construction\sumo-sim-kit\sim\tests\golden\net_build\osm\no_connection.osm
F:\Testing-construction\sumo-sim-kit\sim\tests\golden\net_build\osm\stuck.osm
the generator reproduces the committed OSM fixtures
[exit 0]
```

## Task 2: osmium in the image, every option confirmed

`docker build -q -t simkit:dev sim` built the image (osmium-tool added) before this run.

```
$ docker run --rm --network none -v F:/Testing-construction/sumo-sim-kit/sim/tools:/t:ro simkit:dev sh /t/check_net_options.sh
== versions
Eclipse SUMO netconvert 1.28.0
 Build features: Linux-6.17.0-1022-azure x86_64 GNU 14.2.1 Release FMI Proj GUI Intl SWIG Parquet Eigen GDAL GL2PS JuPedSim
 Copyright (C) 2001-2026 German Aerospace Center (DLR) and others; https://sumo.dlr.de
Eclipse SUMO sumo 1.28.0
osmium version 1.18.0
SUMO_HOME=/usr/local/lib/python3.12/site-packages/sumo
== netconvert options (design §4, the review pack, the build's paths)
PASS netconvert --osm-files
PASS netconvert --output-file
PASS netconvert --type-files
PASS netconvert --lefthand
PASS netconvert --proj.utm
PASS netconvert --output.original-names
PASS netconvert --output.street-names
PASS netconvert --keep-edges.by-vclass
PASS netconvert --geometry.remove
PASS netconvert --roundabouts.guess
PASS netconvert --ramps.guess
PASS netconvert --junctions.join
PASS netconvert --tls.join
PASS netconvert --sumo-net-file
PASS netconvert --keep-edges.in-boundary
PASS netconvert --save-template
== sumo options (the test run)
PASS sumo --net-file
PASS sumo --route-files
PASS sumo --begin
PASS sumo --end
PASS sumo --statistic-output
PASS sumo --no-step-log
PASS sumo --seed
PASS sumo --time-to-teleport
== randomTrips.py options (the test run)
PASS randomTrips.py --net-file
PASS randomTrips.py --seed
PASS randomTrips.py --period
PASS randomTrips.py --begin
PASS randomTrips.py --end
PASS randomTrips.py --no-validate
PASS randomTrips.py --vclass
PASS randomTrips.py --output-trip-file
== duarouter options (the test run's route check)
PASS duarouter --net-file
PASS duarouter --route-files
PASS duarouter --write-trips
PASS duarouter --ignore-errors
PASS duarouter --seed
PASS duarouter --no-step-log
PASS duarouter --output-file
== osmium sub-commands and options (osm.py)
PASS osmium fileinfo --get
PASS osmium fileinfo --extended
PASS osmium tags-filter --output
PASS osmium tags-filter --overwrite
PASS osmium tags-filter --no-progress
PASS osmium cat --object-type
PASS osmium cat --output-format
PASS osmium cat --output
PASS osmium cat --overwrite
PASS osmium cat --no-progress
PASS osmium export --geometry-types
PASS osmium export --add-unique-id
PASS osmium export --attributes
PASS osmium export --output-format
PASS osmium export --output
PASS osmium export --overwrite
PASS osmium export --no-progress
PASS osmium extract --config
PASS osmium extract --polygon
PASS osmium extract --strategy
PASS osmium extract --set-bounds
PASS osmium extract --overwrite
PASS osmium extract --no-progress
PASS osmium getid --id-file
PASS osmium getid --add-referenced
PASS osmium getid --output-format
PASS osmium getid --output
PASS osmium getid --overwrite
PASS osmium getid --no-progress
PASS osmium merge --output
PASS osmium merge --overwrite
PASS osmium merge --no-progress
== defaults (design §4 table)
default lefthand = false
default proj.utm = false
default output.original-names = false
default output.street-names = false
default geometry.remove = false
default roundabouts.guess = true
default ramps.guess = false
default junctions.join = false
default tls.join = false
default tls.guess-signals = false
default tls.default-type = static
ANSWER (a) netconvert reads .osm.pbf directly: no (Quitting (on error).)
PASS ANSWER (a) netconvert reads the gzipped OSM XML the build gives it
ANSWER (b) without --proj.utm: projParameter="+proj=utm +zone=47 +ellps=WGS84 +datum=WGS84 +units=m +no_defs"
ANSWER (b) with the options file: projParameter="+proj=utm +zone=47 +ellps=WGS84 +datum=WGS84 +units=m +no_defs"
PASS this build writes a UTM projection (PROJ is in the wheel)
ANSWER (c) default of --roundabouts.guess: true
PASS the network says lefthand="true"
edge 1002: mean y by lane index {0: 336.99, 1: 333.78999999999996}
ANSWER (d) the kerb-side lane of an eastbound edge has index 0
PASS lane 0 is the kerb lane
PASS ANSWER (e) netconvert expands ${SUMO_HOME} in the options file: Error: Could not open types-file '/usr/local/lib/python3.12/site-packages/sumo/data/typemap/no-such-typemap.typ.xml'.
ANSWER (f) origId on lanes (lane id, value): [('-1001_0', '1001'), ('-1001_1', '1001'), ('-1002_0', '1002'), ('-1002_1', '1002'), ('-1003_0', '1003'), ('-1003_1', '1003'), ('-1004_0', '1004'), ('-1004_1', '1004')] of 47 ; on edges: 0
ANSWER (f) junction types: ['internal', 'priority', 'traffic_light']
ANSWER (f) junction 201 (west end of road A, a two-way road's end outside the district): ['priority']
ANSWER (f) edge types: ['highway.primary', 'highway.residential', 'highway.secondary', 'highway.service', 'highway.tertiary']
ANSWER (f) connection dir values: ['T', 'l', 'r', 's']
PASS turnarounds are written as ['T']
== result: PASS
[exit 0]
```

## Task 3: the committed network fixtures equal a fresh build

The fixtures were written with the same command and `--write`, then checked without it.

```
$ docker run --rm --network none -v F:/Testing-construction/sumo-sim-kit/sim/tests:/t:ro -v F:/Testing-construction/sumo-sim-kit/sim/tools:/tools:ro simkit:dev python /tools/check_net_fixtures.py /t
PASS clean: committed fixture equals a fresh build (96999 bytes, lefthand="true")
PASS dead_end: committed fixture equals a fresh build (104665 bytes, lefthand="true")
PASS island: committed fixture equals a fresh build (101683 bytes, lefthand="true")
PASS no_connection: committed fixture equals a fresh build (114265 bytes, lefthand="true")
PASS stuck: committed fixture equals a fresh build (96991 bytes, lefthand="true")
result: PASS
[exit 0]
```

## Task 4: edge graph and the geo check

```
$ bash sim/tools/host_checks.sh sim/tests/unit/net/test_checks_geo.py

All checks passed!
......                                                                   [100%]
6 passed in 0.50s
[exit 0]
```

## Task 5: islands, connections and dead ends

```
$ bash sim/tools/host_checks.sh sim/tests/unit/net/test_checks_graph.py

All checks passed!
................                                                         [100%]
16 passed in 0.60s
[exit 0]
```

## Task 6: the test run

The image was rebuilt first (`docker build -q -t simkit:dev sim`).

```
$ docker run --rm --network none simkit:dev pytest -m golden -k testrun -q
..                                                                       [100%]
2 passed, 414 deselected in 2.17s
[exit 0]
```

## Task 6, figures: the test run on both fixtures

Not a verification: the measured values behind task 6's assertions, for the record.

```
$ docker run --rm --network none simkit:dev python -c $'\nimport json, tempfile, pathlib\nfrom simkit.net.checks import testrun\nfor name in (\'clean\', \'stuck\'):\n    with tempfile.TemporaryDirectory() as t:\n        r = testrun.check(pathlib.Path(\'/opt/simkit/tests/fixtures/net\')/f\'{name}.net.xml\', pathlib.Path(t), 10, 3600, 3600, 42)\n        print(name, \'passed\' if r.passed else \'FAILED\', json.dumps(r.measured))\n'
clean passed {"trips_generated": 360, "trips_unroutable": 0, "trips_run": 360, "trips_expected": 360, "inserted": 360, "waiting_at_end": 0, "running_at_end": 0, "teleports": 0}
stuck FAILED {"trips_generated": 360, "trips_unroutable": 0, "trips_run": 360, "trips_expected": 360, "inserted": 360, "waiting_at_end": 0, "running_at_end": 0, "teleports": 28}
[exit 0]
```

## Task 7: gate resolution

The run after the fix in docs/50, deviation 2.

```
$ bash sim/tools/host_checks.sh sim/tests/unit/net/test_sites.py

All checks passed!
...........                                                              [100%]
11 passed in 0.59s
[exit 0]
```

## Task 8: bundle writing (host)

```
$ bash sim/tools/host_checks.sh sim/tests/unit/net/test_bundle.py

All checks passed!
..........                                                               [100%]
10 passed in 0.48s
[exit 0]
```

## Task 8: the whole build on the fixtures (image)

The image was rebuilt first (`docker build -q -t simkit:dev sim`).

```
$ docker run --rm --network none simkit:dev pytest -m golden -k net_build\ and\ not\ review -q
................                                                         [100%]
16 passed, 400 deselected in 17.65s
[exit 0]
```

## Task 11: the review pack

```
$ docker run --rm --network none simkit:dev pytest -m golden -k review -q
.                                                                        [100%]
1 passed, 415 deselected in 3.48s
[exit 0]
```

## Task 12: the upload script against a stub `aws`

`host_checks.sh` runs in `python:3.12-slim`, which has no AWS CLI and no credentials. The test also removes every `AWS_*` variable, points the AWS config files at an empty file and asserts `aws` is the stub.

```
$ bash -c bash\ -n\ sim/tools/upload_network.sh\ \&\&\ bash\ sim/tools/host_checks.sh\ sim/tests/unit/net/test_upload_network.py\ -v

All checks passed!
============================= test session starts ==============================
platform linux -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0
rootdir: /w/sim
configfile: pyproject.toml
collected 11 items

sim/tests/unit/net/test_upload_network.py ...........                    [100%]

============================== 11 passed in 1.29s ==============================
[exit 0]
```

## Task 13: CI's simkit lint and unit tests

`host_checks.sh` with no arguments runs exactly CI's three host steps: `pip install -e "sim[dev]"`, `ruff check sim`, `pytest sim/tests -m "not golden"`.

```
$ bash sim/tools/host_checks.sh

All checks passed!
........................................................................ [ 18%]
........................................................................ [ 36%]
........................................................................ [ 55%]
........................................................................ [ 73%]
........................................................................ [ 92%]
..............................                                           [100%]
390 passed, 26 deselected in 36.33s
[exit 0]
```

## Task 13: CI's golden step in the image

```
$ bash -c docker\ build\ -q\ -t\ simkit:ci\ sim\ \&\&\ docker\ run\ --rm\ simkit:ci\ pytest\ -m\ golden
sha256:64ee03b97e1e4d9f88529ea2cbfe47c7e036073a1d02cd9b928cdcdac835e6c5
============================= test session starts ==============================
platform linux -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0
rootdir: /opt/simkit
configfile: pyproject.toml
testpaths: tests
collected 416 items / 390 deselected / 26 selected

tests/golden/net_build/test_net_build.py .................               [ 65%]
tests/golden/test_golden.py ..
[golden 3] XML vs Parquet: 4 differing values [('edgedata', 'distance', 2436.09, 2436.08), ('gate_queue', 'max_jam_length_in_meters', 49.5, 49.51), ('gate_queue', 'jam_length_in_meters_sum', 9563.45, 9563.46), ('gate_queue', 'max_jam_length_in_meters', 50.8, 50.81)]
.......                                    [100%]

===================== 26 passed, 390 deselected in 25.24s ======================
[exit 0]
```

## Task 13: CI's Lambda and CLI tests

```
$ bash lambdas/checks.sh lambdas/expand lambdas/summary cli

== lambdas/expand

...................                                                      [100%]
19 passed in 0.53s
== lambdas/summary

..................................................                       [100%]
50 passed in 0.65s
== cli

..............................                                           [100%]
30 passed in 0.71s
[exit 0]
```

## Task 13: CI's CDK assertion tests and synth

`infra/scripts/ci-local.sh` runs `npm test` and `cdk synth` in a Node 24 container with `--network none` and no credentials (M1 task 15).

```
$ bash infra/scripts/ci-local.sh
$ docker pull -q node:24-bookworm-slim
docker.io/library/node:24-bookworm-slim
image digest: node@sha256:f3690d9da7fcdea20facb2f14f08cbd0f6e442164d8b4bae44f11e850597b48f
$ docker run --rm -v F:\Testing-construction\sumo-sim-kit:/src:ro -v sumo-sim-ci-local-1738:/w node:24-bookworm-slim sh -ec 
  cd /src
  tar --exclude=./.git --exclude=./infra/node_modules --exclude=./infra/cdk.out -cf - . | (cd /w && tar -xf -)
  cd /w/infra
  npm ci --no-audit --no-fund
npm warn deprecated glob@10.5.0: Old versions of glob are not supported, and contain widely publicized security vulnerabilities, which have been fixed in the current version. Please update. Support for old versions may be purchased (at exorbitant rates) by contacting i@izs.me

added 313 packages in 12s
npm warn install-scripts 1 package has install scripts not yet covered by allowScripts:
npm warn install-scripts   @parcel/watcher@2.6.0 (install: node scripts/build-from-source.js)
npm warn install-scripts
npm warn install-scripts Run `npm install-scripts ls` to review, or `npm install-scripts approve <pkg>` to allow.
npm notice
npm notice New major version of npm available! 11.21.3 -> 12.2.3
npm notice Changelog: https://github.com/npm/cli/releases/tag/v12.2.3
npm notice To update run: npm install -g npm@12.2.3
npm notice
$ docker run --rm --network none -e CDK_DISABLE_CLI_TELEMETRY=true -e NO_COLOR=1 -v sumo-sim-ci-local-1738:/w -w /w/infra node:24-bookworm-slim sh -exc 
  node --version
  npm --version
  env | grep -c "^AWS_" || true
  ls -d ~/.aws || true
  npm test
  npx cdk synth --quiet -c stage=dev
  node scripts/synth-summary.js cdk.out
+ node --version
v24.23.0
+ npm --version
11.21.3
+ env
+ grep -c ^AWS_
0
+ true
+ ls -d /root/.aws
ls: cannot access '/root/.aws': No such file or directory
+ true
+ npm test

> sumo-sim-infra@0.1.0 test
> jest

PASS test/config.test.ts
  stage config
    ✓ the fixture validates (5 ms)
    ✓ the committed dev config validates and carries the answers from the spec review (2 ms)
    ✓ budget.region defaults to the stage Region, and may not be us-east-1 (OQ-10, AGENTS §1) (1 ms)
    ✓ Region defaults to ap-southeast-5 when omitted (R1.2) (1 ms)
    ✓ us-east-1 is refused (R1.6)
    ✓ account: a wrong or missing value fails with the field named (case 0)
    ✓ account: a wrong or missing value fails with the field named (case 1) (1 ms)
    ✓ availabilityZones: a wrong or missing value fails with the field named (case 2)
    ✓ availabilityZones[1]: a wrong or missing value fails with the field named (case 3)
    ✓ vpcCidr: a wrong or missing value fails with the field named (case 4)
    ✓ vpcCidr: a wrong or missing value fails with the field named (case 5) (1 ms)
    ✓ vpcCidr: a wrong or missing value fails with the field named (case 6)
    ✓ network.s3PrefixListId: a wrong or missing value fails with the field named (case 7)
    ✓ cdkQualifier: a wrong or missing value fails with the field named (case 8)
    ✓ tags.owner: a wrong or missing value fails with the field named (case 9) (1 ms)
    ✓ github.oidcProvider: a wrong or missing value fails with the field named (case 10)
    ✓ github.oidcProvider: a wrong or missing value fails with the field named (case 11)
    ✓ fargateSpot: a wrong or missing value fails with the field named (case 12)
    ✓ tasks.architecture: a wrong or missing value fails with the field named (case 13) (1 ms)
    ✓ tasks.session: a wrong or missing value fails with the field named (case 14)
    ✓ tasks.session.cpu: a wrong or missing value fails with the field named (case 15)
    ✓ tasks.world: a wrong or missing value fails with the field named (case 16) (1 ms)
    ✓ tasks.smoke: a wrong or missing value fails with the field named (case 17)
    ✓ quotas.fargateSpotVcpu: a wrong or missing value fails with the field named (case 18) (1 ms)
    ✓ logs.retentionDays: a wrong or missing value fails with the field named (case 19)
    ✓ athena.bytesScannedCutoffGb: a wrong or missing value fails with the field named (case 20) (1 ms)
    ✓ athena.resultsExpiryDays: a wrong or missing value fails with the field named (case 21)
    ✓ budget.limitsUsd: a wrong or missing value fails with the field named (case 22)
    ✓ budget.email: a wrong or missing value fails with the field named (case 23)
    ✓ smoke.egressPort: a wrong or missing value fails with the field named (case 24)
    ✓ an unknown field: a wrong or missing value fails with the field named (case 25) (1 ms)
    ✓ an unknown nested field: a wrong or missing value fails with the field named (case 26) (1 ms)
    ✓ a missing S3 prefix-list id fails and names the README §5 lookup command (OQ-17) (1 ms)
    ✓ null is allowed for account, world size, budget email and Athena expiry
    ✓ every valid Fargate size used by the spec is accepted, including the 32 vCPU sizes (1 ms)
    ✓ every problem is reported at once, not only the first
    ✓ loadConfig refuses a file whose stage field differs from its name (23 ms)
  the study runner config (M4 design §8)
    ✓ dev carries the workflow defaults and no separate alert address (2 ms)
    ✓ childTimeoutSeconds 119 is refused; 120 accepts a margin of 60 (1 ms)
    ✓ refuses a margin under 60 s
    ✓ refuses a margin over half the timeout (1 ms)
    ✓ refuses a tolerance over 100
    ✓ refuses six Spot retries (1 ms)
    ✓ refuses a retention CloudWatch lacks
    ✓ refuses a zero cap (1 ms)
    ✓ refuses an unknown workflow field (1 ms)
    ✓ refuses no workflow block
    ✓ refuses a bad alert address (1 ms)
    ✓ alerts.email and budget.email both null are refused: no one would get the alerts
    ✓ MaxConcurrency: the smaller quota while Spot is on, the on-demand quota while off, ÷ task vCPU, capped (R5.2) (1 ms)

PASS test/jsonata.test.ts
  the Spot path (P12)
    ✓ Catch output: StopCode SpotInterruption (8 ms)
    ✓ Catch output: stopCode SpotInterruption (1 ms)
    ✓ Catch output: EssentialContainerExited (exit 7) (1 ms)
    ✓ Catch output: States.Timeout (2 ms)
    ✓ Catch output: AmazonECS.Unknown with no Cause (1 ms)
    ✓ Catch output: a Cause that is not JSON (3 ms)
    ✓ the Catch keeps spot_attempt from the input (1 ms)
    ✓ AfterSpotFailure sends work back to Spot until SpotRetries (2) (2 ms)
    ✓ WaitBeforeSpot gives whole seconds in [1, 0] (473 ms)
    ✓ WaitBeforeSpot gives whole seconds in [1, 1] (500 ms)
    ✓ WaitBeforeSpot raises spot_attempt by one (4 ms)
    ✓ under repeated interruptions a child goes Spot, Spot, then on-demand (1 ms)
    ✓ the first child state follows SpotEnabled (1 ms)
  Mode (D8, R1.3, R7.7)
    ✓ start (1 ms)
    ✓ rerun -a2 (6 ms)
    ✓ rerun -a12 (3 ms)
    ✓ publish -a3 (1 ms)
    ✓ publish -a10 (1 ms)
    ✓ id ending in -a with no digits (2 ms)
    ✓ 64-character id (4 ms)
    ✓ missing id
    ✓ null id
    ✓ numeric id
    ✓ id ending in -a2 (1 ms)
    ✓ id with a quote
    ✓ upper-case id
    ✓ 65-character id
    ✓ another name (1 ms)
    ✓ name <id>-a
    ✓ name <id>-a2x (1 ms)
    ✓ name of a longer id (1 ms)
    ✓ name shorter than the id
    ✓ name <id>-a0
    ✓ name <id>-a1 (1 ms)
    ✓ name <id>-a01 (1 ms)
    ✓ publish_only "true" (1 ms)
    ✓ publish_only false (1 ms)
    ✓ publish_only with variants_key (1 ms)
    ✓ bare name with variants_key (1 ms)
    ✓ bare name with publish_only (1 ms)
    ✓ -a7 with a start input (1 ms)
    ✓ -a2 with the -a3 list (1 ms)
    ✓ -a2 with the full list (1 ms)
    ✓ -a2 with another study's list (1 ms)
    ✓ -a2 with a null variants_key (1 ms)
    ✓ -a2 with a numeric variants_key (1 ms)
  KpiQuery, the partitions and the events
    ✓ ExecutionParameters are N quoted copies of the study id, taken from the execution context (2 ms)
    ✓ the map reads the execution study id and writes its results under studies/<id>/map-results
    ✓ a partition takes the table's storage descriptor with Location + study_id=<id>/ (D4)
    ✓ PartitionErrors?: no Errors (1 ms)
    ✓ PartitionErrors?: empty Errors
    ✓ PartitionErrors?: AlreadyExists only (1 ms)
    ✓ PartitionErrors?: another code
    ✓ PartitionErrors?: both
    ✓ Announce turns $summary into the event detail with numeric counts and the right status (2 ms)
    ✓ AnnounceRefused turns $audit into the same detail with status refused and no late runs

PASS test/compute.test.ts
  compute stack
    ✓ every guardrail passes: the task role writes only under its four prefixes (R9.1) (2 ms)
    ✓ one cluster named sumo-sim-<stage>-cluster with Container Insights off (R5.1) (2 ms)
    ✓ the task log group keeps 14 days (R5.1)
    ✓ only this account’s ECS tasks may assume the task and execution roles (1 ms)
    ✓ the task role has exactly the three statements of design §7, and nothing else (R6.1) (1 ms)
    ✓ the execution role can only pull this qualifier’s asset images and write the task log group (R6.2) (1 ms)
    ✓ no other IAM policy is attached anywhere in the stack (no construct added its own grant)
    ✓ the smoke task definition: smallest size, x86_64, both roles, logs to the task log group, its settings in env (R5.7, R5.8) (1 ms)
    ✓ session and world are absent while sim/Dockerfile does not exist (D5) (225 ms)
    ✓ with sim/Dockerfile, the session task runs the sim image at the session size, with no command (R5.4, R5.6) (1 ms)
    ✓ the world task is absent while tasks.world is null (R5.5, OQ-9) (6 ms)
    ✓ with a world size, the world task exists, is tagged launch=on-demand and uses that size (R5.5) (367 ms)
    ✓ ARM64 in config makes every task definition ARM64 (R5.8) (174 ms)
    ✓ M4: the session container's SIMKIT_DEADLINE_S is childTimeoutSeconds - deadlineMarginSeconds; the world's has none (R3.5) (174 ms)
    ✓ outputs give the cluster, log group and task definitions (3 ms)

  console.log
    lambdas/expand/Dockerfile: 86 files, 417053 bytes staged

      at Object.<anonymous> (test/workflow.test.ts:292:17)

  console.log
    lambdas/summary/Dockerfile: 86 files, 417053 bytes staged

      at Object.<anonymous> (test/workflow.test.ts:292:17)

PASS test/workflow.test.ts
  the workflow stack
    ✓ DefinitionSubstitutions supply exactly the template placeholders (4 ms)
    ✓ child timeout, Spot settings, tolerance and KpiParameterCount come from config and kpi.sql (1 ms)
    ✓ the values design §6 takes from config follow config, away from their defaults (340 ms)
    ✓ MaxConcurrency follows R5.2: the smaller quota while Spot is on, the on-demand quota off, ÷ task vCPU, capped (1080 ms)
    ✓ names start with the project prefix (R8.6)
    ✓ log groups: the state machine at ERROR without execution data; each Lambda its own (R8.3, R8.6, OQ-21) (1 ms)
    ✓ the state machine role holds exactly the statements of design §8 (R8.4, P13) (4 ms)
    ✓ every state machine role statement has exactly the actions and resources of design §8 (14 ms)
    ✓ every Lambda role statement has exactly the actions and resources of design §8 (R8.5) (15 ms)
    ✓ each rule targets the alerts topic, and the topic policy names exactly those three rules
    ✓ the Lambda roles reach only the keys their Lambdas read and write (R8.5) (1 ms)
    ✓ the three rules: failed executions of this state machine, zero valid runs with none late, late runs (R9)
    ✓ the topic emails the alert address, and only the three rules may publish to it (1 ms)
    ✓ M1's guardrails pass on the workflow stack, and every resource carries the project tags (4 ms)
    ✓ each Lambda image asset stages only the paths the root .dockerignore keeps (design §5, task 11) (300 ms)
    ✓ the outputs the sim command reads

  console.log
    schema_version: bigint
    status: string
    variant_id: string
    seed: bigint
    variant: struct<study_id:string,variant_id:string,seed:bigint,baseline:boolean,scenario:struct<region:string,network_version:string,population:string,site:string,window:struct<start:string,end:string>,world_id:string,condition:string>,personas:string,deliveries:array<struct<fleet:string,count:bigint,origin:string,gate:string,first_departure:string,headway_min:double>>,closures:array<struct<id:string,enabled:boolean>>,render:boolean>
    inputs: struct<network:struct<region:string,version:string,site:string,geo_referenced:boolean,sha256:map<string,string>>,world:struct<world_id:string,population_version:string,condition:string,depart_range_s:array<double>,sha256:map<string,string>,departures_before_begin:bigint>,cut:struct<session_network:string,cut:string>>
    build: struct<sumo_version:string,image_digest:string,image_digest_source:string,simkit_version:string>
    sumo: struct<model:string,sumocfg_sha256:string,run_config_sha256:string,run_config_source:string,options:map<string,string>,lateral_resolution_m:double,warmup_s:bigint,begin_s:bigint,end_s:bigint,output_path:string,e2_thresholds:struct<time_s:double,speed_mps:double,jam_m:double>,ssm:struct<device_probability:double,measures:array<string>,thresholds:map<string,double>>,ssm_results:string>
    counts: struct<loaded:bigint,inserted:bigint,running:bigint,waiting:bigint,teleports:bigint,collisions:bigint,sumo_warnings:bigint,teleport_warnings:bigint>
    tables: map<string,struct<key:string,rows:bigint,sha256:string,row_hash:string>>
    quality_gate: struct<mode:string,valid:boolean,checks:array<struct<name:string,status:string,value:double,threshold:double,reason:string>>>
    integrity_warnings: array<string>
    timing: struct<started_at_utc:string,finished_at_utc:string,sumo_wall_s:double,total_wall_s:double,real_time_factor:double,peak_rss_mb:double>

      at Object.<anonymous> (test/glue-table.test.ts:162:13)

PASS test/glue-table.test.ts
  Glue tables from schema files
    ✓ the fixture schema becomes a Parquet table partitioned by study_id, with every type mapped (R4.5) (1114 ms)
    ✓ an unknown type fails synthesis with the file and the column named (8 ms)
    ✓ a table file must be partitioned by study_id only, and may not carry study_id as a column (2 ms)
    ✓ no schema files and no run-record schema → no tables (47 ms)
    ✓ the runs table reads JSON run records under runs/ with the OpenX JSON SerDe (OQ-6) (20 ms)
    ✓ a schema construct with no obvious Glue type fails with its path named: two non-null alternatives (2 ms)
    ✓ a schema construct with no obvious Glue type fails with its path named: a free-form object (1 ms)
    ✓ a schema construct with no obvious Glue type fails with its path named: a tuple of mixed types
    ✓ a schema construct with no obvious Glue type fails with its path named: an array without items (1 ms)
    ✓ a schema construct with no obvious Glue type fails with its path named: a missing $ref (1 ms)
    ✓ a schema construct with no obvious Glue type fails with its path named: allOf
    ✓ a schema construct with no obvious Glue type fails with its path named: null alone (1 ms)
    ✓ a recursive $ref fails instead of looping
    ✓ the repository's own schemas give the five Parquet tables plus runs, generated from M2's files (3 ms)
    ✓ every runs column type in the real run record, printed for review (12 ms)

PASS test/asl.test.ts
  the study-runner template
    ✓ every placeholder has a test value, and the substituted file parses with QueryLanguage JSONata (2 ms)
    ✓ AGENTS §7: every Task has TimeoutSeconds and a full-jitter Retry; every Map has MaxConcurrency (3 ms)
    ✓ the Distributed Map: tolerated failures, results to S3, STANDARD children, no Retry (R5.1) (1 ms)
    ✓ only two states have a Catch: the Spot task (States.ALL) and batchCreatePartition (AlreadyExists only) (2 ms)
    ✓ Mode: seven BadInput rules first, then publish to Audit, a variants_key to RunVariants, else Expand (D8, R7.7) (1 ms)
    ✓ no top-level state after Mode reads $states.input.study_id
    ✓ Refused? sends $audit.refused to AnnounceRefused and then a Fail; anything else to RegisterPartitions (1 ms)
    ✓ both Announce states write the counts the alert rules read (R6.6)
    ✓ KpiQuery binds ${KpiParameterCount} copies of the quoted study id, in the database context (R6.8)
    ✓ both RunTask states propagate tags, pass only the two ids, and never retry States.TaskFailed
    ✓ the only way back to Spot tests spot_interrupted and spot_attempt, through WaitBeforeSpot (P12) (1 ms)
    ✓ the child holds no variable, so a redrive has nothing to restore beyond state data
    ✓ the file holds no account id, Region or account-bearing ARN

PASS test/network.test.ts
  network stack
    ✓ every guardrail passes; the task group has no ingress and no default allow-all egress (R9.1) (15 ms)
    ✓ no NAT gateway, internet gateway, gateway attachment or egress-only gateway (R3.2) (1 ms)
    ✓ one VPC with the configured CIDR and two isolated subnets in the configured zones (R3.1) (18 ms)
    ✓ no route anywhere, so nothing reaches 0.0.0.0/0 or ::/0 (R3.2)
    ✓ the S3 gateway endpoint is on every route table (R3.3) (1 ms)
    ✓ three interface endpoints with private DNS: ecr.api, ecr.dkr and logs (R3.3) (1 ms)
    ✓ the task security group has no ingress and exactly two egress rules: 443 to the endpoints and to S3 (R3.4) (5 ms)
    ✓ the endpoint security group allows only 443 from the task security group (R3.5)
    ✓ the default security group loses its rules (restrictDefaultSecurityGroup) (1 ms)
    ✓ outputs give the subnet ids and the task security group for RunTask (4 ms)
    ✓ nothing in the stack needs a context lookup (R1.5) (73 ms)

PASS test/guardrails.test.ts
  guardrails
    ✓ every template of the dev app passes every guard (with the bootstrap stack too) (1856 ms)
    ✓ a NAT gateway is caught (1 ms)
    ✓ an internet gateway, its attachment and an egress-only gateway are caught (1 ms)
    ✓ a public subnet is caught
    ✓ a default route, IPv4 or IPv6, is caught
    ✓ a bucket with a Block Public Access flag off, a public ACL, or an open Allow is caught (1 ms)
    ✓ a bucket whose policy does not deny non-TLS requests is caught
    ✓ a task role that can write to inputs/* is caught, and so is s3:* or a write on the whole bucket (2 ms)
    ✓ ingress into the task security group is caught, inline or as its own resource
    ✓ endpoint ingress other than 443 from a security group is caught
    ✓ a security group with no inline egress (AWS default allow-all stays) is caught
    ✓ egress to 0.0.0.0/0 or ::/0 is caught
    ✓ a Glue crawler is caught
    ✓ checkTemplate runs every guard and labels each violation

PASS test/data.test.ts
  data stack
    ✓ every guardrail passes: no public bucket, TLS enforced, no crawler (R9.1) (21 ms)
    ✓ the bucket is named sumo-sim-<account>-<region> (R4.1) (2 ms)
    ✓ with no account in config, the bucket name takes the deploying account (73 ms)
    ✓ versioning on, all four public access blocks on, SSE-S3, owner-enforced objects (R4.1) (1 ms)
    ✓ the bucket policy denies every request that is not TLS (R4.1) (1 ms)
    ✓ noncurrent versions expire after 30 days, and no other expiry unless configured (R4.1, OQ-5) (62 ms)
    ✓ the bucket is kept when the stack is deleted, and nothing empties it (R4.2, D3)
    ✓ the Glue database is sumo_sim, and there is no crawler (R4.3) (5 ms)
    ✓ the Athena workgroup enforces its settings, writes results under athena-results/, and cuts off at 10 GB (R4.4)
    ✓ outputs name the bucket, database and workgroup (1 ms)

PASS test/bootstrap.test.ts
  bootstrap stack
    ✓ "create" makes the GitHub OIDC provider for sts.amazonaws.com, with no thumbprint (R6.6, OQ-3) (679 ms)
    ✓ "import" creates no provider and trusts the one in the deploying account, with no ARN in config (OQ-3) (17 ms)
    ✓ the deploy role trusts exactly aud = sts.amazonaws.com and sub = repo:<owner>/<repo>:environment:dev (R6.3) (20 ms)
    ✓ the deploy role may only assume this qualifier’s CDK roles in this account (R6.4) (9 ms)
    ✓ the stack holds only the provider and the role, and outputs the role ARN (10 ms)

PASS test/app.test.ts (5.929 s)
  the dev app
    ✓ every stack synthesizes without the bootstrap context: network, data, compute, capacity, cost (R9.2) (238 ms)
    ✓ with -c bootstrap=true the bootstrap stack is added, and only then (R6.5, R9.2) (1 ms)
    ✓ every stack passes every guardrail (R9.1) (2 ms)
    ✓ no stack needs a context lookup (R1.5) (5 ms)
    ✓ every stack uses the project qualifier sumosim (OQ-2) (1 ms)
    ✓ every stack is in the stage Region except the cost stack, which is in budget.region; none in us-east-1 (R1.6, OQ-10) (2 ms)
    ✓ every taggable resource carries project, stage and owner, raw CfnResources included (R2.2) (21 ms)
    ✓ every stack name, and every physical name M1 sets, starts with the sumo-sim prefix (R2.1) (1 ms)
    ✓ the prefix allowance accepts exactly the Step Functions log group path, and nothing else new (OQ-21, P8)
    ✓ the Glue tables are the five Parquet result tables plus runs, inside the sumo_sim database (1 ms)
    ✓ no account id, ARN or Region literal in lib/ or bin/ (R1.3) (6 ms)
    ✓ bin/sumo-sim.ts synthesizes the dev app as cdk synth runs it, and a bad stage fails with the file named (R1.4) (3288 ms)

PASS test/cost.test.ts
  cost stack
    ✓ the cost stack deploys to budget.region, the nearest Region that has AWS::Budgets::Budget (OQ-10) (9 ms)
    ✓ one monthly COST budget named sumo-sim-<stage>-monthly, limit = the largest configured amount (R7.1) (2 ms)
    ✓ the budget is filtered on the project tag (R7.1)
    ✓ two ACTUAL notifications, at USD 100 and 200, to the configured email (R7.1) (6 ms)
    ✓ the budget is the only resource in its stack (R7.2, D4)
    ✓ no cost stack is wanted when the email is null or the budget is disabled (design §9) (10 ms)

PASS test/naming.test.ts
  names and tags
    ✓ prefixes follow sumo-sim-<stage> (2 ms)
    ✓ a name part with upper case, spaces or underscores is refused (6 ms)
    ✓ the Glue database uses an underscore, because Glue forbids hyphens (1 ms)
    ✓ the bucket name is sumo-sim-<account>-<region>
    ✓ project tags carry project, stage and owner from config (2 ms)
    ✓ applyTags reaches a resource deep in the tree (729 ms)

PASS test/capacity.test.ts
  capacity stack
    ✓ fargateSpot: true associates FARGATE and FARGATE_SPOT (R5.2) (884 ms)
    ✓ fargateSpot: false associates FARGATE only (R5.2, OQ-14) (101 ms)
    ✓ the default strategy is empty, so every RunTask must name its capacity (design §8) (77 ms)
    ✓ the association is the only resource in its stack, so a Spot failure rolls back nothing else (R5.3, D4) (75 ms)

Test Suites: 14 passed, 14 total
Tests:       233 passed, 233 total
Snapshots:   0 total
Time:        8.882 s
Ran all test suites.
+ npx cdk synth --quiet -c stage=dev
WARNING No cross-stack-reference strength configured, defaulting to "strong". We recommend you set feature flag "@aws-cdk/core:defaultCrossStackReferences" to "both", then deploy everywhere, then set it to "weak". Alternatively, set it to "strong" explicitly to lock in the current producer-protecting behavior. (See: https://github.com/aws/aws-cdk/blob/main/packages/aws-cdk-lib/README.md#reference-strength) (Construct Annotations)
   Compute
   Acknowledge with 'Annotation::@aws-cdk/core:crossStackReferencesDefaultStrong'
Successfully synthesized to /w/infra/cdk.out
Supply a stack id (Network, Data, Compute, Capacity, Workflow, Cost) to display its template.
86 feature flags are not configured. Run 'cdk flags --unstable=flags' to learn more.
+ node scripts/synth-summary.js cdk.out
sumo-sim-dev-network     aws://614817374855/ap-southeast-5     17 resources
    EC2::VPC x1, EC2::Subnet x2, EC2::RouteTable x2, EC2::SubnetRouteTableAssociation x2, Custom::VpcRestrictDefaultSG x1, EC2::VPCEndpoint x4, IAM::Role x1, Lambda::Function x1, EC2::SecurityGroup x2, EC2::SecurityGroupIngress x1
sumo-sim-dev-data        aws://614817374855/ap-southeast-5     10 resources
    S3::Bucket x1, S3::BucketPolicy x1, Glue::Database x1, Athena::WorkGroup x1, Glue::Table x6
sumo-sim-dev-compute     aws://614817374855/ap-southeast-5      6 resources
    ECS::Cluster x1, Logs::LogGroup x1, IAM::Role x2, ECS::TaskDefinition x2
sumo-sim-dev-capacity    aws://614817374855/ap-southeast-5      1 resources
    ECS::ClusterCapacityProviderAssociations x1
sumo-sim-dev-workflow    aws://614817374855/ap-southeast-5     15 resources
    Logs::LogGroup x3, IAM::Role x3, Lambda::Function x2, StepFunctions::StateMachine x1, SNS::Topic x1, SNS::Subscription x1, SNS::TopicPolicy x1, Events::Rule x3
sumo-sim-dev-cost        aws://614817374855/ap-southeast-1      2 resources
    Budgets::Budget x1, CDK::Metadata x1
[exit 0]
```

## Ticket #36: the upload script refuses a symlink, a special file and a wrong file count

Run on 9 Dec 2026 on the agent host (Linux x86_64), in the worktree of `aiops/m3-fix` at `a3617e0`, with ticket #36's changes uncommitted in `sim/tools/upload_network.sh` and `sim/tests/unit/net/test_upload_network.py`. The SHA-256 lines in the two state blocks tie each run to the content it ran on. docs/50 describes the change, under "Follow-up after M5a".

- **How the output was taken.** kiro-orchestrator ran each command with its output sent to a file and `[exit $?]` appended. Each block below is one of those files: it starts with `$ ` and the command, and ends with the exit code. pip's two `[notice]` lines are removed and nothing else is edited, as at the top of this file.
- **kiro-verifier's report.** kiro-verifier reported that it ran the same commands on its own, on the same file hashes, and got the same exit codes and the same results: `9 failed, 11 passed` with every failure on `assert 0 == 1`; `20 passed`; `831 passed, 49 deselected`; with only pytest's durations differing. That is its report: no output of that run is recorded in this file.
- **No AWS.** `sim/tools/upload_network.sh` ran only as a test case of `sim/tests/unit/net/test_upload_network.py`, in `host_checks.sh`'s `python:3.12-slim` container.
  - The script reaches AWS only through the `aws` program. The test puts its stub first on `PATH` and asserts before each run that `aws` resolves to it. It also removes every `AWS_*` variable, points the AWS config and credentials files at an empty file, and sets `AWS_EC2_METADATA_DISABLED=true` and a temporary `HOME` (test file, lines 89 to 94). Every case below that runs the script ran it under that seal.
  - Read from the files, not measured: `sim/pyproject.toml` installs no AWS CLI into the container (lines 12 to 18 and 21 to 24), and `host_checks.sh` line 13 passes it no credential. The container keeps network access, because `pip install` needs it.

### Before: the nine new cases fail on the script as committed

kiro-orchestrator put the committed script back for this run, with no git write:
1. `cp sim/tools/upload_network.sh /tmp/aiops-36/upload_network.fixed.sh` kept the fixed script outside the worktree;
2. `git show origin/main:sim/tools/upload_network.sh > sim/tools/upload_network.sh` wrote main's content over the file;
3. the two commands below ran;
4. `cp /tmp/aiops-36/upload_network.fixed.sh sim/tools/upload_network.sh` put the fixed script back.

The state of the two files during the run. The script's SHA-256 is `f6f5f9e4...575c`, and `git status` lists only the test file: the script is byte for byte the one committed at `a3617e0`.

```
$ sha256sum sim/tools/upload_network.sh sim/tests/unit/net/test_upload_network.py
f6f5f9e4d4d628074d5352bc4773d16001b02f0545dc97985704feef6242575c  sim/tools/upload_network.sh
be97c3d666353f9b1e6188b50953274e5786cfa30e98e5cb0d745c392a908c45  sim/tests/unit/net/test_upload_network.py
[exit 0]
$ git status --short --untracked-files=all
 M sim/tests/unit/net/test_upload_network.py
[exit 0]
```

The ticket's test command on that script: `9 failed, 11 passed`, exit 1.
- The 11 cases that existed before the ticket pass.
- The 9 new cases fail, each on `assert 0 == 1`: the script exits 0, its stderr is empty, and its stdout ends in `uploaded .../manifest.json (last)`.
- pytest prints each failure in full, with the test's source, so the block is long. It shortens the captured stdout in the middle. What it keeps shows the last upload before the manifest: `...es/s1/gates.json` in `source-extract-is-a-symlink` and `folder-is-a-symlink`, where `source/region.osm.pbf` sorts last and was left out, and `...e/region.osm.pbf` in the other seven.
- In the last case stdout begins with the bundle folder: under `CDPATH`, the script's own `cd "$dir"` prints it (docs/50, "Reported, not fixed").

```
$ bash sim/tools/host_checks.sh sim/tests/unit/net/test_upload_network.py -v

All checks passed!
============================= test session starts ==============================
platform linux -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0
rootdir: /w/sim
configfile: pyproject.toml
collected 20 items

sim/tests/unit/net/test_upload_network.py ...........FFFFFFFFF           [100%]

=================================== FAILURES ===================================
_ test_an_entry_that_is_not_a_plain_file_or_folder_stops_before_any_aws_call[listed-file-is-a-symlink] _

tmp_path = PosixPath('/tmp/pytest-of-root/pytest-0/test_an_entry_that_is_not_a_pl0')
store = (PosixPath('/tmp/pytest-of-root/pytest-0/test_an_entry_that_is_not_a_pl0/store'), PosixPath('/tmp/pytest-of-root/pytest-0/test_an_entry_that_is_not_a_pl0/store/inputs/net/fixture/v1'))
change = <function <lambda> at 0x7d24bdb9ed40>, odd = 'net.net.xml.gz'

    @pytest.mark.parametrize(
        ("change", "odd"),
        [
            pytest.param(lambda d, aside: _replace_with_symlink(d, aside, "net.net.xml.gz"), "net.net.xml.gz",
                         id="listed-file-is-a-symlink"),
            pytest.param(lambda d, aside: _replace_with_symlink(d, aside, "sites/s1/gates.json"), "sites/s1/gates.json",
                         id="listed-nested-file-is-a-symlink"),
            pytest.param(lambda d, aside: _replace_with_symlink(d, aside, "source/region.osm.pbf"),
                         "source/region.osm.pbf", id="source-extract-is-a-symlink"),
            pytest.param(_unlisted_symlink_to_a_file, "extra.txt", id="unlisted-symlink-to-a-file"),
            pytest.param(lambda d, aside: (d / "dangling.txt").symlink_to(aside / "nothing-here"), "dangling.txt",
                         id="unlisted-dangling-symlink"),
            pytest.param(lambda d, aside: _replace_with_symlink(d, aside, "source"), "source", id="folder-is-a-symlink"),
            pytest.param(lambda d, aside: os.mkfifo(d / "pipe"), "pipe", id="fifo"),
        ],
    )
    def test_an_entry_that_is_not_a_plain_file_or_folder_stops_before_any_aws_call(tmp_path, store, change, odd):
        # In all seven every hash check passes (a symlink that stands in for a bundle file or folder leads to the right
        # bytes); only one entry's type is wrong. Before the fix the upload's `find . -type f` skipped such an entry
        # without a word: for the first three and the folder it left a bundle file out and still wrote the manifest; for
        # the two unlisted symlinks and the FIFO it uploaded the bundle and ignored the entry.
        root, d = store
        aside = tmp_path / "aside"  # outside the bundle folder and outside the store
        aside.mkdir()
        change(d, aside)
        out, calls = run(tmp_path, root, _sha(d / "net.net.xml.gz"))
>       assert out.returncode == 1, (out.stdout, out.stderr)
E       AssertionError: ('uploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/net/fixture/v1/ATTRIBUTION.txt
E         uploaded s3://sumo-sim-123...e/region.osm.pbf
E         uploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/net/fixture/v1/manifest.json (last)
E         ', '')
E       assert 0 == 1
E        +  where 0 = CompletedProcess(args=['bash', '/w/sim/tools/upload_network.sh', 'dev', '/tmp/pytest-of-root/pytest-0/test_an_entry_th...n.osm.pbf\nuploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/net/fixture/v1/manifest.json (last)\n', stderr='').returncode

sim/tests/unit/net/test_upload_network.py:217: AssertionError
_ test_an_entry_that_is_not_a_plain_file_or_folder_stops_before_any_aws_call[listed-nested-file-is-a-symlink] _

tmp_path = PosixPath('/tmp/pytest-of-root/pytest-0/test_an_entry_that_is_not_a_pl1')
store = (PosixPath('/tmp/pytest-of-root/pytest-0/test_an_entry_that_is_not_a_pl1/store'), PosixPath('/tmp/pytest-of-root/pytest-0/test_an_entry_that_is_not_a_pl1/store/inputs/net/fixture/v1'))
change = <function <lambda> at 0x7d24bdb9ede0>, odd = 'sites/s1/gates.json'

    @pytest.mark.parametrize(
        ("change", "odd"),
        [
            pytest.param(lambda d, aside: _replace_with_symlink(d, aside, "net.net.xml.gz"), "net.net.xml.gz",
                         id="listed-file-is-a-symlink"),
            pytest.param(lambda d, aside: _replace_with_symlink(d, aside, "sites/s1/gates.json"), "sites/s1/gates.json",
                         id="listed-nested-file-is-a-symlink"),
            pytest.param(lambda d, aside: _replace_with_symlink(d, aside, "source/region.osm.pbf"),
                         "source/region.osm.pbf", id="source-extract-is-a-symlink"),
            pytest.param(_unlisted_symlink_to_a_file, "extra.txt", id="unlisted-symlink-to-a-file"),
            pytest.param(lambda d, aside: (d / "dangling.txt").symlink_to(aside / "nothing-here"), "dangling.txt",
                         id="unlisted-dangling-symlink"),
            pytest.param(lambda d, aside: _replace_with_symlink(d, aside, "source"), "source", id="folder-is-a-symlink"),
            pytest.param(lambda d, aside: os.mkfifo(d / "pipe"), "pipe", id="fifo"),
        ],
    )
    def test_an_entry_that_is_not_a_plain_file_or_folder_stops_before_any_aws_call(tmp_path, store, change, odd):
        # In all seven every hash check passes (a symlink that stands in for a bundle file or folder leads to the right
        # bytes); only one entry's type is wrong. Before the fix the upload's `find . -type f` skipped such an entry
        # without a word: for the first three and the folder it left a bundle file out and still wrote the manifest; for
        # the two unlisted symlinks and the FIFO it uploaded the bundle and ignored the entry.
        root, d = store
        aside = tmp_path / "aside"  # outside the bundle folder and outside the store
        aside.mkdir()
        change(d, aside)
        out, calls = run(tmp_path, root, _sha(d / "net.net.xml.gz"))
>       assert out.returncode == 1, (out.stdout, out.stderr)
E       AssertionError: ('uploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/net/fixture/v1/ATTRIBUTION.txt
E         uploaded s3://sumo-sim-123...e/region.osm.pbf
E         uploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/net/fixture/v1/manifest.json (last)
E         ', '')
E       assert 0 == 1
E        +  where 0 = CompletedProcess(args=['bash', '/w/sim/tools/upload_network.sh', 'dev', '/tmp/pytest-of-root/pytest-0/test_an_entry_th...n.osm.pbf\nuploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/net/fixture/v1/manifest.json (last)\n', stderr='').returncode

sim/tests/unit/net/test_upload_network.py:217: AssertionError
_ test_an_entry_that_is_not_a_plain_file_or_folder_stops_before_any_aws_call[source-extract-is-a-symlink] _

tmp_path = PosixPath('/tmp/pytest-of-root/pytest-0/test_an_entry_that_is_not_a_pl2')
store = (PosixPath('/tmp/pytest-of-root/pytest-0/test_an_entry_that_is_not_a_pl2/store'), PosixPath('/tmp/pytest-of-root/pytest-0/test_an_entry_that_is_not_a_pl2/store/inputs/net/fixture/v1'))
change = <function <lambda> at 0x7d24bdb9ee80>, odd = 'source/region.osm.pbf'

    @pytest.mark.parametrize(
        ("change", "odd"),
        [
            pytest.param(lambda d, aside: _replace_with_symlink(d, aside, "net.net.xml.gz"), "net.net.xml.gz",
                         id="listed-file-is-a-symlink"),
            pytest.param(lambda d, aside: _replace_with_symlink(d, aside, "sites/s1/gates.json"), "sites/s1/gates.json",
                         id="listed-nested-file-is-a-symlink"),
            pytest.param(lambda d, aside: _replace_with_symlink(d, aside, "source/region.osm.pbf"),
                         "source/region.osm.pbf", id="source-extract-is-a-symlink"),
            pytest.param(_unlisted_symlink_to_a_file, "extra.txt", id="unlisted-symlink-to-a-file"),
            pytest.param(lambda d, aside: (d / "dangling.txt").symlink_to(aside / "nothing-here"), "dangling.txt",
                         id="unlisted-dangling-symlink"),
            pytest.param(lambda d, aside: _replace_with_symlink(d, aside, "source"), "source", id="folder-is-a-symlink"),
            pytest.param(lambda d, aside: os.mkfifo(d / "pipe"), "pipe", id="fifo"),
        ],
    )
    def test_an_entry_that_is_not_a_plain_file_or_folder_stops_before_any_aws_call(tmp_path, store, change, odd):
        # In all seven every hash check passes (a symlink that stands in for a bundle file or folder leads to the right
        # bytes); only one entry's type is wrong. Before the fix the upload's `find . -type f` skipped such an entry
        # without a word: for the first three and the folder it left a bundle file out and still wrote the manifest; for
        # the two unlisted symlinks and the FIFO it uploaded the bundle and ignored the entry.
        root, d = store
        aside = tmp_path / "aside"  # outside the bundle folder and outside the store
        aside.mkdir()
        change(d, aside)
        out, calls = run(tmp_path, root, _sha(d / "net.net.xml.gz"))
>       assert out.returncode == 1, (out.stdout, out.stderr)
E       AssertionError: ('uploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/net/fixture/v1/ATTRIBUTION.txt
E         uploaded s3://sumo-sim-123...es/s1/gates.json
E         uploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/net/fixture/v1/manifest.json (last)
E         ', '')
E       assert 0 == 1
E        +  where 0 = CompletedProcess(args=['bash', '/w/sim/tools/upload_network.sh', 'dev', '/tmp/pytest-of-root/pytest-0/test_an_entry_th...ates.json\nuploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/net/fixture/v1/manifest.json (last)\n', stderr='').returncode

sim/tests/unit/net/test_upload_network.py:217: AssertionError
_ test_an_entry_that_is_not_a_plain_file_or_folder_stops_before_any_aws_call[unlisted-symlink-to-a-file] _

tmp_path = PosixPath('/tmp/pytest-of-root/pytest-0/test_an_entry_that_is_not_a_pl3')
store = (PosixPath('/tmp/pytest-of-root/pytest-0/test_an_entry_that_is_not_a_pl3/store'), PosixPath('/tmp/pytest-of-root/pytest-0/test_an_entry_that_is_not_a_pl3/store/inputs/net/fixture/v1'))
change = <function _unlisted_symlink_to_a_file at 0x7d24bdb9eca0>
odd = 'extra.txt'

    @pytest.mark.parametrize(
        ("change", "odd"),
        [
            pytest.param(lambda d, aside: _replace_with_symlink(d, aside, "net.net.xml.gz"), "net.net.xml.gz",
                         id="listed-file-is-a-symlink"),
            pytest.param(lambda d, aside: _replace_with_symlink(d, aside, "sites/s1/gates.json"), "sites/s1/gates.json",
                         id="listed-nested-file-is-a-symlink"),
            pytest.param(lambda d, aside: _replace_with_symlink(d, aside, "source/region.osm.pbf"),
                         "source/region.osm.pbf", id="source-extract-is-a-symlink"),
            pytest.param(_unlisted_symlink_to_a_file, "extra.txt", id="unlisted-symlink-to-a-file"),
            pytest.param(lambda d, aside: (d / "dangling.txt").symlink_to(aside / "nothing-here"), "dangling.txt",
                         id="unlisted-dangling-symlink"),
            pytest.param(lambda d, aside: _replace_with_symlink(d, aside, "source"), "source", id="folder-is-a-symlink"),
            pytest.param(lambda d, aside: os.mkfifo(d / "pipe"), "pipe", id="fifo"),
        ],
    )
    def test_an_entry_that_is_not_a_plain_file_or_folder_stops_before_any_aws_call(tmp_path, store, change, odd):
        # In all seven every hash check passes (a symlink that stands in for a bundle file or folder leads to the right
        # bytes); only one entry's type is wrong. Before the fix the upload's `find . -type f` skipped such an entry
        # without a word: for the first three and the folder it left a bundle file out and still wrote the manifest; for
        # the two unlisted symlinks and the FIFO it uploaded the bundle and ignored the entry.
        root, d = store
        aside = tmp_path / "aside"  # outside the bundle folder and outside the store
        aside.mkdir()
        change(d, aside)
        out, calls = run(tmp_path, root, _sha(d / "net.net.xml.gz"))
>       assert out.returncode == 1, (out.stdout, out.stderr)
E       AssertionError: ('uploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/net/fixture/v1/ATTRIBUTION.txt
E         uploaded s3://sumo-sim-123...e/region.osm.pbf
E         uploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/net/fixture/v1/manifest.json (last)
E         ', '')
E       assert 0 == 1
E        +  where 0 = CompletedProcess(args=['bash', '/w/sim/tools/upload_network.sh', 'dev', '/tmp/pytest-of-root/pytest-0/test_an_entry_th...n.osm.pbf\nuploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/net/fixture/v1/manifest.json (last)\n', stderr='').returncode

sim/tests/unit/net/test_upload_network.py:217: AssertionError
_ test_an_entry_that_is_not_a_plain_file_or_folder_stops_before_any_aws_call[unlisted-dangling-symlink] _

tmp_path = PosixPath('/tmp/pytest-of-root/pytest-0/test_an_entry_that_is_not_a_pl4')
store = (PosixPath('/tmp/pytest-of-root/pytest-0/test_an_entry_that_is_not_a_pl4/store'), PosixPath('/tmp/pytest-of-root/pytest-0/test_an_entry_that_is_not_a_pl4/store/inputs/net/fixture/v1'))
change = <function <lambda> at 0x7d24bdb9ef20>, odd = 'dangling.txt'

    @pytest.mark.parametrize(
        ("change", "odd"),
        [
            pytest.param(lambda d, aside: _replace_with_symlink(d, aside, "net.net.xml.gz"), "net.net.xml.gz",
                         id="listed-file-is-a-symlink"),
            pytest.param(lambda d, aside: _replace_with_symlink(d, aside, "sites/s1/gates.json"), "sites/s1/gates.json",
                         id="listed-nested-file-is-a-symlink"),
            pytest.param(lambda d, aside: _replace_with_symlink(d, aside, "source/region.osm.pbf"),
                         "source/region.osm.pbf", id="source-extract-is-a-symlink"),
            pytest.param(_unlisted_symlink_to_a_file, "extra.txt", id="unlisted-symlink-to-a-file"),
            pytest.param(lambda d, aside: (d / "dangling.txt").symlink_to(aside / "nothing-here"), "dangling.txt",
                         id="unlisted-dangling-symlink"),
            pytest.param(lambda d, aside: _replace_with_symlink(d, aside, "source"), "source", id="folder-is-a-symlink"),
            pytest.param(lambda d, aside: os.mkfifo(d / "pipe"), "pipe", id="fifo"),
        ],
    )
    def test_an_entry_that_is_not_a_plain_file_or_folder_stops_before_any_aws_call(tmp_path, store, change, odd):
        # In all seven every hash check passes (a symlink that stands in for a bundle file or folder leads to the right
        # bytes); only one entry's type is wrong. Before the fix the upload's `find . -type f` skipped such an entry
        # without a word: for the first three and the folder it left a bundle file out and still wrote the manifest; for
        # the two unlisted symlinks and the FIFO it uploaded the bundle and ignored the entry.
        root, d = store
        aside = tmp_path / "aside"  # outside the bundle folder and outside the store
        aside.mkdir()
        change(d, aside)
        out, calls = run(tmp_path, root, _sha(d / "net.net.xml.gz"))
>       assert out.returncode == 1, (out.stdout, out.stderr)
E       AssertionError: ('uploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/net/fixture/v1/ATTRIBUTION.txt
E         uploaded s3://sumo-sim-123...e/region.osm.pbf
E         uploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/net/fixture/v1/manifest.json (last)
E         ', '')
E       assert 0 == 1
E        +  where 0 = CompletedProcess(args=['bash', '/w/sim/tools/upload_network.sh', 'dev', '/tmp/pytest-of-root/pytest-0/test_an_entry_th...n.osm.pbf\nuploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/net/fixture/v1/manifest.json (last)\n', stderr='').returncode

sim/tests/unit/net/test_upload_network.py:217: AssertionError
_ test_an_entry_that_is_not_a_plain_file_or_folder_stops_before_any_aws_call[folder-is-a-symlink] _

tmp_path = PosixPath('/tmp/pytest-of-root/pytest-0/test_an_entry_that_is_not_a_pl5')
store = (PosixPath('/tmp/pytest-of-root/pytest-0/test_an_entry_that_is_not_a_pl5/store'), PosixPath('/tmp/pytest-of-root/pytest-0/test_an_entry_that_is_not_a_pl5/store/inputs/net/fixture/v1'))
change = <function <lambda> at 0x7d24bdb9efc0>, odd = 'source'

    @pytest.mark.parametrize(
        ("change", "odd"),
        [
            pytest.param(lambda d, aside: _replace_with_symlink(d, aside, "net.net.xml.gz"), "net.net.xml.gz",
                         id="listed-file-is-a-symlink"),
            pytest.param(lambda d, aside: _replace_with_symlink(d, aside, "sites/s1/gates.json"), "sites/s1/gates.json",
                         id="listed-nested-file-is-a-symlink"),
            pytest.param(lambda d, aside: _replace_with_symlink(d, aside, "source/region.osm.pbf"),
                         "source/region.osm.pbf", id="source-extract-is-a-symlink"),
            pytest.param(_unlisted_symlink_to_a_file, "extra.txt", id="unlisted-symlink-to-a-file"),
            pytest.param(lambda d, aside: (d / "dangling.txt").symlink_to(aside / "nothing-here"), "dangling.txt",
                         id="unlisted-dangling-symlink"),
            pytest.param(lambda d, aside: _replace_with_symlink(d, aside, "source"), "source", id="folder-is-a-symlink"),
            pytest.param(lambda d, aside: os.mkfifo(d / "pipe"), "pipe", id="fifo"),
        ],
    )
    def test_an_entry_that_is_not_a_plain_file_or_folder_stops_before_any_aws_call(tmp_path, store, change, odd):
        # In all seven every hash check passes (a symlink that stands in for a bundle file or folder leads to the right
        # bytes); only one entry's type is wrong. Before the fix the upload's `find . -type f` skipped such an entry
        # without a word: for the first three and the folder it left a bundle file out and still wrote the manifest; for
        # the two unlisted symlinks and the FIFO it uploaded the bundle and ignored the entry.
        root, d = store
        aside = tmp_path / "aside"  # outside the bundle folder and outside the store
        aside.mkdir()
        change(d, aside)
        out, calls = run(tmp_path, root, _sha(d / "net.net.xml.gz"))
>       assert out.returncode == 1, (out.stdout, out.stderr)
E       AssertionError: ('uploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/net/fixture/v1/ATTRIBUTION.txt
E         uploaded s3://sumo-sim-123...es/s1/gates.json
E         uploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/net/fixture/v1/manifest.json (last)
E         ', '')
E       assert 0 == 1
E        +  where 0 = CompletedProcess(args=['bash', '/w/sim/tools/upload_network.sh', 'dev', '/tmp/pytest-of-root/pytest-0/test_an_entry_th...ates.json\nuploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/net/fixture/v1/manifest.json (last)\n', stderr='').returncode

sim/tests/unit/net/test_upload_network.py:217: AssertionError
_ test_an_entry_that_is_not_a_plain_file_or_folder_stops_before_any_aws_call[fifo] _

tmp_path = PosixPath('/tmp/pytest-of-root/pytest-0/test_an_entry_that_is_not_a_pl6')
store = (PosixPath('/tmp/pytest-of-root/pytest-0/test_an_entry_that_is_not_a_pl6/store'), PosixPath('/tmp/pytest-of-root/pytest-0/test_an_entry_that_is_not_a_pl6/store/inputs/net/fixture/v1'))
change = <function <lambda> at 0x7d24bdb9f060>, odd = 'pipe'

    @pytest.mark.parametrize(
        ("change", "odd"),
        [
            pytest.param(lambda d, aside: _replace_with_symlink(d, aside, "net.net.xml.gz"), "net.net.xml.gz",
                         id="listed-file-is-a-symlink"),
            pytest.param(lambda d, aside: _replace_with_symlink(d, aside, "sites/s1/gates.json"), "sites/s1/gates.json",
                         id="listed-nested-file-is-a-symlink"),
            pytest.param(lambda d, aside: _replace_with_symlink(d, aside, "source/region.osm.pbf"),
                         "source/region.osm.pbf", id="source-extract-is-a-symlink"),
            pytest.param(_unlisted_symlink_to_a_file, "extra.txt", id="unlisted-symlink-to-a-file"),
            pytest.param(lambda d, aside: (d / "dangling.txt").symlink_to(aside / "nothing-here"), "dangling.txt",
                         id="unlisted-dangling-symlink"),
            pytest.param(lambda d, aside: _replace_with_symlink(d, aside, "source"), "source", id="folder-is-a-symlink"),
            pytest.param(lambda d, aside: os.mkfifo(d / "pipe"), "pipe", id="fifo"),
        ],
    )
    def test_an_entry_that_is_not_a_plain_file_or_folder_stops_before_any_aws_call(tmp_path, store, change, odd):
        # In all seven every hash check passes (a symlink that stands in for a bundle file or folder leads to the right
        # bytes); only one entry's type is wrong. Before the fix the upload's `find . -type f` skipped such an entry
        # without a word: for the first three and the folder it left a bundle file out and still wrote the manifest; for
        # the two unlisted symlinks and the FIFO it uploaded the bundle and ignored the entry.
        root, d = store
        aside = tmp_path / "aside"  # outside the bundle folder and outside the store
        aside.mkdir()
        change(d, aside)
        out, calls = run(tmp_path, root, _sha(d / "net.net.xml.gz"))
>       assert out.returncode == 1, (out.stdout, out.stderr)
E       AssertionError: ('uploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/net/fixture/v1/ATTRIBUTION.txt
E         uploaded s3://sumo-sim-123...e/region.osm.pbf
E         uploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/net/fixture/v1/manifest.json (last)
E         ', '')
E       assert 0 == 1
E        +  where 0 = CompletedProcess(args=['bash', '/w/sim/tools/upload_network.sh', 'dev', '/tmp/pytest-of-root/pytest-0/test_an_entry_th...n.osm.pbf\nuploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/net/fixture/v1/manifest.json (last)\n', stderr='').returncode

sim/tests/unit/net/test_upload_network.py:217: AssertionError
__ test_a_listed_file_that_the_folder_does_not_hold_stops_before_any_aws_call __

tmp_path = PosixPath('/tmp/pytest-of-root/pytest-0/test_a_listed_file_that_the_fo0')
store = (PosixPath('/tmp/pytest-of-root/pytest-0/test_a_listed_file_that_the_fo0/store'), PosixPath('/tmp/pytest-of-root/pytest-0/test_a_listed_file_that_the_fo0/store/inputs/net/fixture/v1'))

    def test_a_listed_file_that_the_folder_does_not_hold_stops_before_any_aws_call(tmp_path, store):
        # The manifest lists a file that exists with the right hash, but beside the bundle folder: no upload would carry it.
        root, d = store
        (d.parent / "outside.txt").write_text("outside\n", encoding="utf-8")
        manifest = json.loads((d / "manifest.json").read_text(encoding="utf-8"))
        manifest["sha256"]["../outside.txt"] = _sha(d.parent / "outside.txt")
        (d / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        out, calls = run(tmp_path, root, _sha(d / "net.net.xml.gz"))
>       assert out.returncode == 1, (out.stdout, out.stderr)
E       AssertionError: ('uploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/net/fixture/v1/ATTRIBUTION.txt
E         uploaded s3://sumo-sim-123...e/region.osm.pbf
E         uploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/net/fixture/v1/manifest.json (last)
E         ', '')
E       assert 0 == 1
E        +  where 0 = CompletedProcess(args=['bash', '/w/sim/tools/upload_network.sh', 'dev', '/tmp/pytest-of-root/pytest-0/test_a_listed_fi...n.osm.pbf\nuploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/net/fixture/v1/manifest.json (last)\n', stderr='').returncode

sim/tests/unit/net/test_upload_network.py:230: AssertionError
____ test_an_exported_cdpath_and_a_relative_store_do_not_change_the_refusal ____

tmp_path = PosixPath('/tmp/pytest-of-root/pytest-0/test_an_exported_cdpath_and_a_0')
store = (PosixPath('/tmp/pytest-of-root/pytest-0/test_an_exported_cdpath_and_a_0/store'), PosixPath('/tmp/pytest-of-root/pytest-0/test_an_exported_cdpath_and_a_0/store/inputs/net/fixture/v1'))
monkeypatch = <_pytest.monkeypatch.MonkeyPatch object at 0x7d24bdbb35c0>

    def test_an_exported_cdpath_and_a_relative_store_do_not_change_the_refusal(tmp_path, store, monkeypatch):
        # With CDPATH exported and a relative <store>, bash's `cd` prints the folder it resolved. A check that runs `cd`
        # inside a command substitution captures that line: it then refuses a valid bundle too, and on a bundle like this
        # one its message begins with the bundle folder, not with the entry.
        _, d = store
        aside = tmp_path / "aside"
        aside.mkdir()
        _replace_with_symlink(d, aside, "net.net.xml.gz")
        monkeypatch.chdir(tmp_path)
        monkeypatch.setenv("CDPATH", ".")
        out, calls = run(tmp_path, Path("store"), _sha(d / "net.net.xml.gz"))
>       assert out.returncode == 1, (out.stdout, out.stderr)
E       AssertionError: ('/tmp/pytest-of-root/pytest-0/test_an_exported_cdpath_and_a_0/store/inputs/net/fixture/v1
E         uploaded s3://sumo-sim-123...e/region.osm.pbf
E         uploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/net/fixture/v1/manifest.json (last)
E         ', '')
E       assert 0 == 1
E        +  where 0 = CompletedProcess(args=['bash', '/w/sim/tools/upload_network.sh', 'dev', 'store', 'fixture', 'v1', 'cc74ad5652ab9bd655f...n.osm.pbf\nuploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/net/fixture/v1/manifest.json (last)\n', stderr='').returncode

/w/sim/tests/unit/net/test_upload_network.py:248: AssertionError
=========================== short test summary info ============================
FAILED sim/tests/unit/net/test_upload_network.py::test_an_entry_that_is_not_a_plain_file_or_folder_stops_before_any_aws_call[listed-file-is-a-symlink]
FAILED sim/tests/unit/net/test_upload_network.py::test_an_entry_that_is_not_a_plain_file_or_folder_stops_before_any_aws_call[listed-nested-file-is-a-symlink]
FAILED sim/tests/unit/net/test_upload_network.py::test_an_entry_that_is_not_a_plain_file_or_folder_stops_before_any_aws_call[source-extract-is-a-symlink]
FAILED sim/tests/unit/net/test_upload_network.py::test_an_entry_that_is_not_a_plain_file_or_folder_stops_before_any_aws_call[unlisted-symlink-to-a-file]
FAILED sim/tests/unit/net/test_upload_network.py::test_an_entry_that_is_not_a_plain_file_or_folder_stops_before_any_aws_call[unlisted-dangling-symlink]
FAILED sim/tests/unit/net/test_upload_network.py::test_an_entry_that_is_not_a_plain_file_or_folder_stops_before_any_aws_call[folder-is-a-symlink]
FAILED sim/tests/unit/net/test_upload_network.py::test_an_entry_that_is_not_a_plain_file_or_folder_stops_before_any_aws_call[fifo]
FAILED sim/tests/unit/net/test_upload_network.py::test_a_listed_file_that_the_folder_does_not_hold_stops_before_any_aws_call
FAILED sim/tests/unit/net/test_upload_network.py::test_an_exported_cdpath_and_a_relative_store_do_not_change_the_refusal
========================= 9 failed, 11 passed in 1.10s =========================
[exit 1]
```

### After: the fixed script (verification 1)

The fixed script is back. Its SHA-256 is `affadb54...c821`, the test file's is the same as in the run before, and `bash -n` accepts the script.

```
$ sha256sum sim/tools/upload_network.sh sim/tests/unit/net/test_upload_network.py
affadb549211d5cfc08600eb54b8c545bae25d22ad4ef595268ed39bbf31c821  sim/tools/upload_network.sh
be97c3d666353f9b1e6188b50953274e5786cfa30e98e5cb0d745c392a908c45  sim/tests/unit/net/test_upload_network.py
[exit 0]
$ bash -n sim/tools/upload_network.sh
[exit 0]
```

Verification 1, the ticket's test command: `20 passed`, exit 0. `host_checks.sh` passes `-q` to pytest (line 14), so `-v` only cancels it and the cases print as dots.

```
$ bash sim/tools/host_checks.sh sim/tests/unit/net/test_upload_network.py -v

All checks passed!
============================= test session starts ==============================
platform linux -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0
rootdir: /w/sim
configfile: pyproject.toml
collected 20 items

sim/tests/unit/net/test_upload_network.py ....................           [100%]

============================== 20 passed in 0.52s ==============================
[exit 0]
```

The same command with `-vv`, to name each case: one `PASSED` line for each of the 20. The first 11 are the cases that existed before the ticket; the last 9 are new. None is skipped or deselected.

```
$ bash sim/tools/host_checks.sh sim/tests/unit/net/test_upload_network.py -vv

All checks passed!
============================= test session starts ==============================
platform linux -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0 -- /usr/local/bin/python3.12
cachedir: .pytest_cache
rootdir: /w/sim
configfile: pyproject.toml
collecting ... collected 20 items

sim/tests/unit/net/test_upload_network.py::test_uploads_every_file_with_the_manifest_last PASSED [  5%]
sim/tests/unit/net/test_upload_network.py::test_a_rerun_skips_keys_that_hold_the_same_bytes PASSED [ 10%]
sim/tests/unit/net/test_upload_network.py::test_a_key_with_other_bytes_stops_the_upload PASSED [ 15%]
sim/tests/unit/net/test_upload_network.py::test_a_different_net_hash_stops_before_any_aws_call PASSED [ 20%]
sim/tests/unit/net/test_upload_network.py::test_a_bundle_that_is_not_intact_stops_before_any_aws_call[<lambda>-checks.json does not match] PASSED [ 25%]
sim/tests/unit/net/test_upload_network.py::test_a_bundle_that_is_not_intact_stops_before_any_aws_call[<lambda>-does not match build.json] PASSED [ 30%]
sim/tests/unit/net/test_upload_network.py::test_a_bundle_that_is_not_intact_stops_before_any_aws_call[<lambda>-stray.txt is in the bundle folder] PASSED [ 35%]
sim/tests/unit/net/test_upload_network.py::test_a_bundle_that_is_not_intact_stops_before_any_aws_call[<lambda>-another version] PASSED [ 40%]
sim/tests/unit/net/test_upload_network.py::test_an_existing_version_stops_before_any_upload PASSED [ 45%]
sim/tests/unit/net/test_upload_network.py::test_a_403_is_not_taken_as_absent PASSED [ 50%]
sim/tests/unit/net/test_upload_network.py::test_header_says_agents_never_run_it PASSED [ 55%]
sim/tests/unit/net/test_upload_network.py::test_an_entry_that_is_not_a_plain_file_or_folder_stops_before_any_aws_call[listed-file-is-a-symlink] PASSED [ 60%]
sim/tests/unit/net/test_upload_network.py::test_an_entry_that_is_not_a_plain_file_or_folder_stops_before_any_aws_call[listed-nested-file-is-a-symlink] PASSED [ 65%]
sim/tests/unit/net/test_upload_network.py::test_an_entry_that_is_not_a_plain_file_or_folder_stops_before_any_aws_call[source-extract-is-a-symlink] PASSED [ 70%]
sim/tests/unit/net/test_upload_network.py::test_an_entry_that_is_not_a_plain_file_or_folder_stops_before_any_aws_call[unlisted-symlink-to-a-file] PASSED [ 75%]
sim/tests/unit/net/test_upload_network.py::test_an_entry_that_is_not_a_plain_file_or_folder_stops_before_any_aws_call[unlisted-dangling-symlink] PASSED [ 80%]
sim/tests/unit/net/test_upload_network.py::test_an_entry_that_is_not_a_plain_file_or_folder_stops_before_any_aws_call[folder-is-a-symlink] PASSED [ 85%]
sim/tests/unit/net/test_upload_network.py::test_an_entry_that_is_not_a_plain_file_or_folder_stops_before_any_aws_call[fifo] PASSED [ 90%]
sim/tests/unit/net/test_upload_network.py::test_a_listed_file_that_the_folder_does_not_hold_stops_before_any_aws_call PASSED [ 95%]
sim/tests/unit/net/test_upload_network.py::test_an_exported_cdpath_and_a_relative_store_do_not_change_the_refusal PASSED [100%]

============================== 20 passed in 0.53s ==============================
[exit 0]
```

### CI's host step (verification 2)

`host_checks.sh` with no arguments runs CI's host steps: `ruff check sim` ("All checks passed!"), then `pytest sim/tests -m "not golden"`. The result is `831 passed, 49 deselected`, exit 0. The 49 are the tests marked `golden`, which CI runs in the image (`docker run --rm simkit:ci pytest -m golden` in `ci.yml`). None of them is in `test_upload_network.py`: verification 1 collects 20 cases and passes 20.

```
$ bash sim/tools/host_checks.sh

All checks passed!
........................................................................ [  8%]
........................................................................ [ 17%]
........................................................................ [ 25%]
........................................................................ [ 34%]
........................................................................ [ 43%]
........................................................................ [ 51%]
........................................................................ [ 60%]
........................................................................ [ 69%]
........................................................................ [ 77%]
........................................................................ [ 86%]
........................................................................ [ 95%]
.......................................                                  [100%]
831 passed, 49 deselected in 48.91s
[exit 0]
```

### The working tree (verifications 3 and 4)

Verification 3: `git status --short --untracked-files=all`, run after both reports were written. It lists every file the ticket leaves changed or new.

```
$ git status --short --untracked-files=all
 M docs/50-implementations/m3-network-build.md
 M docs/60-evidence/m3-network-build.md
 M sim/tests/unit/net/test_upload_network.py
 M sim/tools/upload_network.sh
[exit 0]
```

Verification 4: `git diff --stat`, run last. Its output counts the lines of this evidence file too, this block included, so it was filled in last, and the command was run once more to confirm that the pasted output still holds.

```
$ git diff --stat
 docs/50-implementations/m3-network-build.md |  67 ++++
 docs/60-evidence/m3-network-build.md        | 566 ++++++++++++++++++++++++++++
 sim/tests/unit/net/test_upload_network.py   |  78 ++++
 sim/tools/upload_network.sh                 |  21 +-
 4 files changed, 729 insertions(+), 3 deletions(-)
[exit 0]
```

### Supporting measurements: `cd` inside a command substitution under `CDPATH`

Shell behaviour only; neither the upload script nor any other script of the repository is run. The block shows the probe script, then its output in `python:3.12-slim` at the digest `sim/Dockerfile` pins, which is the image `host_checks.sh` runs the tests in. The probe ran with `--network none`. With `CDPATH=.` exported and a relative folder:
- the first version's line, `$(cd "$dir" && find . ...)`, gives a non-empty result on a folder of plain files, so the script would have refused a valid bundle. With a symlink in the folder, its result begins with the folder, on a line of its own, before the entry's name;
- the final line, `$(find -H "$dir" ...)`, gives an empty result on the folder of plain files, and names the entry alone;
- the construct that other scripts use to find their own folder, `$(cd "$(dirname "$0")/../.." && pwd)`, gives the folder twice, on two lines (`root=[/t` then `/t]`), when the script is named by a relative path. The probe gives `dirname` the name `sim/tools/x.sh` in place of `$0` (docs/50, "Reported, not fixed").

```
$ cat /tmp/aiops-36/cdpath-probe.sh
# Shell behaviour only, in the image the tests run in. First the two forms of the entry-type check, on a folder
# of plain files and then on the same folder with a symlink in it. Then the construct other scripts use to find
# their own folder. upload_network.sh itself is not run.
set -euo pipefail
mkdir -p /t/store/inputs/net/r/v1 /t/sim/tools
: > /t/store/inputs/net/r/v1/manifest.json
cd /t
dir=store/inputs/net/r/v1
export CDPATH=.
echo "bash $BASH_VERSION; $(find --version | sed -n 1p); CDPATH=$CDPATH exported; dir=$dir (relative)"
echo "== a folder of plain files"
odd="$(cd "$dir" && find . ! -type f ! -type d -print -quit)"
echo "first version (cd inside the substitution): odd=[$odd]"
odd="$(find -H "$dir" ! -type f ! -type d -print -quit)"
echo "final version (find -H, no cd):             odd=[$odd]"
echo "== the same folder with a symlink in it"
ln -s manifest.json "$dir/link.json"
odd="$(cd "$dir" && find . ! -type f ! -type d -print -quit)"
echo "first version: the message would name [${odd#./}]"
odd="$(find -H "$dir" ! -type f ! -type d -print -quit)"
echo "final version: the message names [${odd#"$dir"/}]"
echo "== root=\$(cd \"\$(dirname \"\$0\")/../..\" && pwd), for a script named sim/tools/x.sh"
root="$(cd "$(dirname sim/tools/x.sh)/../.." && pwd)"
echo "root=[$root]"
[exit 0]
$ docker run --rm --network none -v /tmp/aiops-36/cdpath-probe.sh:/probe.sh:ro python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016 bash /probe.sh
bash 5.2.37(1)-release; find (GNU findutils) 4.10.0; CDPATH=. exported; dir=store/inputs/net/r/v1 (relative)
== a folder of plain files
first version (cd inside the substitution): odd=[/t/store/inputs/net/r/v1]
final version (find -H, no cd):             odd=[]
== the same folder with a symlink in it
first version: the message would name [/t/store/inputs/net/r/v1
./link.json]
final version: the message names [link.json]
== root=$(cd "$(dirname "$0")/../.." && pwd), for a script named sim/tools/x.sh
root=[/t
/t]
[exit 0]
```

### Round 2: the review findings F1 to F7

Run on 9 Dec 2026 on the agent host (Linux x86_64), in the worktree of `aiops/m3-fix` at `a3617e0`, with ticket #36's changes uncommitted in the four files. Two reviews of round 1 raised seven findings, F1 to F7; docs/50 lists them under "Round 2". This block holds the measurements and the runs that answer them. kiro-fix-lead took them, all but the last sub-block: kiro-orchestrator took "The final state (round 2)" afterwards, and that sub-block shows its own time. The time below was taken after the last of kiro-fix-lead's runs that this block shows.

```
$ date -u
Wed Dec  9 13:21:54 UTC 2026
[exit 0]
```

- **What round 1's text describes.** The blocks above, from "Before" to "Supporting measurements", describe the files as round 1 left them: their `20 passed` and `831 passed`, their hashes, their `git status` and their `git diff --stat` are round 1's. The three points of this section's introduction, "How the output was taken", "kiro-verifier's report" and "No AWS", are about round 1's runs too. Its "No AWS" point gives the cases of the test file, in `host_checks.sh`'s container, as the only runs of the script; round 2 also ran it as cases of a probe file, in containers that another `docker run` started. For round 2's runs, "How the output was taken" and "How the script ran" below are what holds. The final state of the four files is the last block of this section, titled "The final state (round 2)".
- **How the output was taken.** This point is about everything before "The final state (round 2)", which says for itself how it was taken. Each command shown there ran with its output sent to a file, and `[exit $?]` was written after it: to the same file, or, for the six runs of `host_checks.sh` and the two runs of the probe file, to a file of its own. That part of the block is built from the files under `/tmp/m3-36-r2/out/`. A file there is what its command or commands wrote, or an unchanged copy of that, or a join of such files with nothing changed. The three repository checks of the last take are copies: they ran into `/tmp/m3-36-r2/fix3-c1.now.txt`, `fix3-c2.now.txt` and `fix3-c3.now.txt` and were copied into `out/`. The two runs of the probe file are joins: `s.run.txt` and `ffroot.run.txt` each hold the command line, then that run's output file and its exit file. A script, `/tmp/m3-36-r2/build_round2.py`, puts those files and this text together, so no output is retyped. pip's two `[notice]` lines are removed where pip printed them, and nothing else is edited.
- **Runs that are not shown.** The runs were repeated while the cases, the probes and the script's comment at lines 74 to 75 were being worded. The output shown before "The final state (round 2)" is that of the last run of each, on the files as shown; the output of the earlier runs is not in this file. For example, T2's probe gained its `-quit` lines after its first run, one label in the probe file was reworded after its first run as uid 1000, and every run that runs the script, or a copy in its place, was taken again after the comment at lines 74 to 75 got its final wording, and with those runs the hashes and the diffs shown beside them, and the time. The three repository checks were taken again as well, because one of them, the search for `(cd `, reads the worktree's script. The tool probes T1 to T5, the listing of the probe file and the hashes of the round 1 files were not taken again: none of them reads or runs the worktree's script. kiro-verifier and kiro-reviewer also ran the suite during the reviews of round 2, and no output of theirs is recorded in this file. kiro-orchestrator ran it too, and the output of its last run is in "The final state (round 2)". Every one of those runs that ran the script, or a copy in its place, was a run of pytest, in which the script runs only under the test module's stub `aws`.
- **What is measured and what is read.** A statement that an output block follows is measured. What M2 would do with a bucket is read from its code and was not run; docs/50 gives the citations.
- **How the script ran.** `sim/tools/upload_network.sh`, or a broken copy in its place, ran only as pytest cases under the test module's stub `aws` and its seal (test file, lines 79 to 98).
  - The suite's cases ran in `host_checks.sh`'s container, as root.
  - The cases of a probe file, `/tmp/m3-36-r2/probes/test_probe.py`, ran in the same image as uid 1000, and one of them once more as root, with the worktree mounted read-only. The probe file is outside the repository and is not part of the suite. It imports the test module and uses its `store` fixture, its `_sha` and its `run`. It asserts nothing about what the script should do; it prints what the script did.
  - Both kinds of container had network access, because `pip install` needs it. Whether a container on this host can reach AWS was not checked.
  - The tool probes T1 to T5 ran with `--network none`. They run no script of the repository.
- **The files during these runs.** The outputs below show the SHA-256 of the script (`fc943fee...3d73`, except while a broken copy stood in its place) and of the test file (`358d3555...0fb8`) as each run saw them.

#### The round 1 files, kept

Round 1's four files are kept in `/tmp/m3-36-r1/`. The two docs hashes are those of this file and of docs/50 as round 1 left them.

```
$ sha256sum /tmp/m3-36-r1/docs50-m3-network-build.md /tmp/m3-36-r1/docs60-m3-network-build.md /tmp/m3-36-r1/test_upload_network.py /tmp/m3-36-r1/upload_network.sh
794c00e5f2276748ba7513632f4786648c7620230b68ee11163409db2e368429  /tmp/m3-36-r1/docs50-m3-network-build.md
1bb9e7703c06ffddee12caf504aa871ee59bdadb1cf0f51b1bf5cb4225c50b90  /tmp/m3-36-r1/docs60-m3-network-build.md
be97c3d666353f9b1e6188b50953274e5786cfa30e98e5cb0d745c392a908c45  /tmp/m3-36-r1/test_upload_network.py
affadb549211d5cfc08600eb54b8c545bae25d22ad4ef595268ed39bbf31c821  /tmp/m3-36-r1/upload_network.sh
[exit 0]
```

#### T1: the user and the tools

The image is `python:3.12-slim` at the digest `sim/Dockerfile` pins, which `host_checks.sh` runs the suite in. `host_checks.sh` line 13 names no user, so the suite runs as the image's default user.
- The default user is root.
- bash is 5.2.37(1)-release, `find` is GNU findutils 4.10.0, and `sha256sum`, `md5sum` and `cp` are GNU coreutils 9.7.
- `sha256sum` and `md5sum` exist, so lines 28 and 29 of the script take their first halves there. `openssl` exists and `shasum` does not. The `shasum` and `openssl` halves never ran.

```
$ cat /tmp/m3-36-r2/probes/t1-tools.sh
# T1. The user and the tools in the image the suite runs in. No script of the repository is run.
echo "== the image's default user (host_checks.sh line 13 names no --user)"
id
echo "== the system"
sed -n 's/^PRETTY_NAME=//p' /etc/os-release
echo "== versions"
echo "bash $BASH_VERSION"
find --version | sed -n 1p
sha256sum --version | sed -n 1p
md5sum --version | sed -n 1p
cp --version | sed -n 1p
echo "== which of the four hash tools of lines 28 and 29 exist (command -v)"
for tool in sha256sum md5sum shasum openssl; do
  if path="$(command -v "$tool")"; then echo "$tool: $path"; else echo "$tool: not found"; fi
done
[exit 0]
$ docker run --rm --network none -v /tmp/m3-36-r2/probes/t1-tools.sh:/probe.sh:ro python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016 bash /probe.sh
== the image's default user (host_checks.sh line 13 names no --user)
uid=0(root) gid=0(root) groups=0(root)
== the system
"Debian GNU/Linux 13 (trixie)"
== versions
bash 5.2.37(1)-release
find (GNU findutils) 4.10.0
sha256sum (GNU coreutils) 9.7
md5sum (GNU coreutils) 9.7
cp (GNU coreutils) 9.7
== which of the four hash tools of lines 28 and 29 exist (command -v)
sha256sum: /usr/bin/sha256sum
md5sum: /usr/bin/md5sum
shasum: not found
openssl: /usr/bin/openssl
[exit 0]
```

#### T2 to T5: tool behaviour

Shell and tool behaviour only, in the same image; no script of the repository is run. Each block shows the probe script, then its output.

**T2: `find -H`, and `-quit`.** `real` is a folder with a plain file, a symlink to that file and a symlink to another folder; `link` is a symlink to `real`.
- Started from `link` without `-H`, `find` reports `link` itself and does not go in.
- With `-H` it goes in. It reports the two symlinks inside and does not follow them: `other/beyond.txt`, behind `link-to-folder`, is not visited.
- With `-quit`, the form of the script's line 44, it prints one of the two entries that match and exits 0.

```
$ cat /tmp/m3-36-r2/probes/t2-find-H.sh
# T2. What -H changes for find when its starting point is a symlink to a folder, and what it does not change for
# symlinks inside that folder. No script of the repository is run.
mkdir -p /t/real /t/other
: > /t/real/plain.txt
: > /t/other/beyond.txt
ln -s plain.txt /t/real/link-to-file
ln -s /t/other /t/real/link-to-folder
ln -s real /t/link
cd /t
find --version | sed -n 1p
echo "== the layout: type, path, link target (real is a folder; link is a symlink to it)"
find real link other -printf '%y %p %l\n' | LC_ALL=C sort
echo "== find link ! -type f ! -type d -print        (the starting point is the symlink, no -H)"
find link ! -type f ! -type d -print | LC_ALL=C sort
echo "== find -H link ! -type f ! -type d -print"
find -H link ! -type f ! -type d -print | LC_ALL=C sort
echo "== find -H link -print                         (everything find -H visits)"
find -H link -print | LC_ALL=C sort
echo "== find real ! -type f ! -type d -print        (the real folder as starting point, no -H)"
find real ! -type f ! -type d -print | LC_ALL=C sort
echo "== find -H link ! -type f ! -type d -print -quit   (the script's line 44: two entries match, -quit prints one)"
find -H link ! -type f ! -type d -print -quit
echo "[find exit $?]"
[exit 0]
$ docker run --rm --network none -v /tmp/m3-36-r2/probes/t2-find-H.sh:/probe.sh:ro python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016 bash /probe.sh
find (GNU findutils) 4.10.0
== the layout: type, path, link target (real is a folder; link is a symlink to it)
d other 
d real 
f other/beyond.txt 
f real/plain.txt 
l link real
l real/link-to-file plain.txt
l real/link-to-folder /t/other
== find link ! -type f ! -type d -print        (the starting point is the symlink, no -H)
link
== find -H link ! -type f ! -type d -print
link/link-to-file
link/link-to-folder
== find -H link -print                         (everything find -H visits)
link
link/link-to-file
link/link-to-folder
link/plain.txt
== find real ! -type f ! -type d -print        (the real folder as starting point, no -H)
real/link-to-file
real/link-to-folder
== find -H link ! -type f ! -type d -print -quit   (the script's line 44: two entries match, -quit prints one)
link/link-to-file
[find exit 0]
[exit 0]
```

**T3: a hash of a FIFO.** `sha256sum` on a FIFO that nothing writes to had not returned after 5 seconds, when `timeout` ended it: exit 124. With a writer it returned at once (`after 0 s`). No longer wait than 5 seconds was measured here; in the run on copy B below, the case on the script of `origin/main` ended by the test's 60-second timeout.

```
$ cat /tmp/m3-36-r2/probes/t3-fifo-hash.sh
# T3. sha256sum on a FIFO that nothing writes to, under a 5 second limit. No script of the repository is run.
mkdir -p /t
mkfifo /t/fifo
sha256sum --version | sed -n 1p
timeout --version | sed -n 1p
echo "== timeout 5 sha256sum /t/fifo, with no writer"
SECONDS=0
timeout 5 sha256sum /t/fifo
echo "[exit $? after $SECONDS s; timeout exits 124 when it had to end the command]"
echo "== the same with a writer, for comparison"
( echo "some bytes" > /t/fifo ) &
SECONDS=0
timeout 5 sha256sum /t/fifo
echo "[exit $? after $SECONDS s]"
wait
[exit 0]
$ docker run --rm --network none -v /tmp/m3-36-r2/probes/t3-fifo-hash.sh:/probe.sh:ro python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016 bash /probe.sh
sha256sum (GNU coreutils) 9.7
timeout (GNU coreutils) 9.7
== timeout 5 sha256sum /t/fifo, with no writer
[exit 124 after 5 s; timeout exits 124 when it had to end the command]
== the same with a writer, for comparison
0c169d5251a72b0c10c2a2957d0eacf02c1c5f43d80bc589abcb724df71b3a76  /t/fifo
[exit 0 after 0 s]
[exit 0]
```

**T4: `cp -r` and symlinks.** The `cp` of GNU coreutils 9.7 copies a symlink as a symlink under `-r`: one to a file, one to a folder and a dangling one. A list built with `find -type f` on the copy then holds the two plain files only. When the folder named on the command line is itself a symlink, this `cp` copies the symlink and not the folder. No other `cp` was measured: not macOS's and not Git Bash's.

```
$ cat /tmp/m3-36-r2/probes/t4-cp-r.sh
# T4. What cp -r does with symlinks, for the cp in this image. No script of the repository is run.
mkdir -p /t/src/sub /t/outside/dir
echo target > /t/outside/target.txt
echo inner > /t/outside/dir/inner.txt
echo plain > /t/src/plain.txt
echo deep > /t/src/sub/deep.txt
ln -s /t/outside/target.txt /t/src/link-to-file
ln -s /t/outside/dir /t/src/sub/link-to-folder
ln -s /t/outside/nothing /t/src/dangling
ln -s /t/src /t/src-link
cd /t
cp --version | sed -n 1p
echo "== the source: type, path, link target"
find src -printf '%y %p %l\n' | LC_ALL=C sort
echo "== cp -r /t/src /t/dst   (the form of golden_store.sh lines 20 and 21), then the copy"
cp -r /t/src /t/dst
echo "[cp exit $?]"
find dst -printf '%y %p %l\n' | LC_ALL=C sort
echo "== find dst -type f      (what a list built with find -type f holds)"
find dst -type f | LC_ALL=C sort
echo "== cp -r /t/src-link /t/dst2   (the folder named on the command line is itself a symlink), then the copy"
cp -r /t/src-link /t/dst2
echo "[cp exit $?]"
find dst2 -printf '%y %p %l\n' | LC_ALL=C sort
[exit 0]
$ docker run --rm --network none -v /tmp/m3-36-r2/probes/t4-cp-r.sh:/probe.sh:ro python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016 bash /probe.sh
cp (GNU coreutils) 9.7
== the source: type, path, link target
d src 
d src/sub 
f src/plain.txt 
f src/sub/deep.txt 
l src/dangling /t/outside/nothing
l src/link-to-file /t/outside/target.txt
l src/sub/link-to-folder /t/outside/dir
== cp -r /t/src /t/dst   (the form of golden_store.sh lines 20 and 21), then the copy
[cp exit 0]
d dst 
d dst/sub 
f dst/plain.txt 
f dst/sub/deep.txt 
l dst/dangling /t/outside/nothing
l dst/link-to-file /t/outside/target.txt
l dst/sub/link-to-folder /t/outside/dir
== find dst -type f      (what a list built with find -type f holds)
dst/plain.txt
dst/sub/deep.txt
== cp -r /t/src-link /t/dst2   (the folder named on the command line is itself a symlink), then the copy
[cp exit 0]
l dst2 /t/src
[exit 0]
```

**T5: `cd` under `CDPATH`, with a path that begins with `/`.** `CDPATH=/t/decoy` is exported and the current folder is `/t/work`.
- A relative path: `cd sub` goes to the decoy `/t/decoy/sub` and prints it, so `$(cd sub && pwd)` holds two lines.
- A path that begins with `/`: `cd` goes to that path and prints nothing, so the substitution holds one line, although `/t/decoy/t/work/sub` exists.

```
$ cat /tmp/m3-36-r2/probes/t5-cd-abs.sh
# T5. cd inside a command substitution under an exported CDPATH: a relative path, and a path that begins with /.
# No script of the repository is run.
mkdir -p /t/work/sub /t/decoy/sub /t/decoy/t/work/sub
cd /t/work
export CDPATH=/t/decoy
echo "bash $BASH_VERSION; CDPATH=$CDPATH exported; current folder $(pwd)"
echo "decoys: /t/decoy/sub (CDPATH's folder, then the relative path sub)"
echo "        /t/decoy/t/work/sub (CDPATH's folder, then the path /t/work/sub)"
got="$(cd sub && pwd)"
echo "== relative: \$(cd sub && pwd)"
echo "[$got]"
got="$(cd /t/work/sub && pwd)"
echo "== begins with /: \$(cd /t/work/sub && pwd)"
echo "[$got]"
got="$(cd /t/work/sub/../.. && pwd)"
echo "== begins with / and ends with /../..: \$(cd /t/work/sub/../.. && pwd)"
echo "[$got]"
[exit 0]
$ docker run --rm --network none -v /tmp/m3-36-r2/probes/t5-cd-abs.sh:/probe.sh:ro python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016 bash /probe.sh
bash 5.2.37(1)-release; CDPATH=/t/decoy exported; current folder /t/work
decoys: /t/decoy/sub (CDPATH's folder, then the relative path sub)
        /t/decoy/t/work/sub (CDPATH's folder, then the path /t/work/sub)
== relative: $(cd sub && pwd)
[/t/decoy/sub
/t/decoy/sub]
== begins with /: $(cd /t/work/sub && pwd)
[/t/work/sub]
== begins with / and ends with /../..: $(cd /t/work/sub/../.. && pwd)
[/t]
[exit 0]
```

#### S2 to S5, CD1, CD2 and FF: the script under the stub

Each case builds a bundle with the suite's `store` fixture, changes it, runs the script through the test module's `run`, and prints: the exit code, stdout and stderr, the keys of the stub's put calls in order, the names the manifest lists, the files the bundle folder holds, and what follows from those lists. In a run that was refused nothing was put, so its last three lines name every file.

- **S2 control** is the suite's case: the manifest also lists `../outside.txt`. Exit 1, `the folder holds 8 files, but ... make 9`, no call.
- **S2** adds one unlisted plain file named ` build.json`, with a leading blank. Exit 0 and 9 puts. `build.json` is put twice. `../outside.txt`, which the manifest lists, and ` build.json`, which the folder holds, are never put.
- **S3**: the manifest lists `[b]uild.json`, a plain file the folder holds, with its hash. Exit 0 and 9 puts. `build.json` is put twice and `[b]uild.json` never.
- **S4**: the manifest has the key ` build.json`, with a leading blank, in place of `build.json`. Exit 0 and 8 puts. The manifest lists ` build.json`, which is never put.
- **S5**: the manifest also lists `a"b.txt`, a file the folder does not hold. Exit 0 and 8 puts. The manifest lists `a"b.txt`, which is never put.
- **CD1 (i)**: a valid bundle at `store/...`, a decoy at `decoy/store/...` with other bytes in `checks.json`, the current folder above both, `CDPATH` set to the `decoy` folder and the relative store `store`. Exit 0 and 8 puts. The first line of stdout is the decoy folder, which `cd` printed.
- **CD1 (ii)**: the decoy also holds `only-in-decoy.txt`. Exit 1; the refusal names that file, which the bundle does not hold.
- **CD1 (iii)**: the decoy's `net.net.xml.gz` is a symlink. Exit 1, `the folder holds 7 files, but ... make 8`.
- **CD2 (i)**: the real current folder is `<tmp>/work`, entered through the symlink `<tmp>/b/work`, with `PWD` naming the symlink; the store is `../store`, and a decoy is at `<tmp>/b/store/...`. A bash started there prints the symlinked folder for `pwd` and the real one for `pwd -P`. Exit 0 and 8 puts.
- **CD2 (ii)**: the decoy also holds `only-in-decoy.txt`. Exit 1; the refusal names that file.
- **FF**: a valid bundle whose `sites/s1` folder has mode 000, as uid 1000. Exit 1. stderr holds `find`'s `Permission denied` for that folder and no `refusing:` line. No call.

In the runs that exit 0 the script prints no count. That nine words stand against nine expected names in S2 and S3, and eight against eight in S4 and S5, follows from the lists printed.

The probe file:

```
$ cat /tmp/m3-36-r2/probes/test_probe.py
"""Ticket #36, round 2: what sim/tools/upload_network.sh does on bundles the suite does not cover.

This file is not part of the suite and lies outside the repository. It imports the suite's test module and uses
its `store` fixture, its `_sha` and its `run`, exactly as the suite's cases do: `run` writes the stub `aws`, puts
it first on PATH, removes every AWS_* variable, seals the AWS files and asserts that `aws` resolves to the stub.
It asserts nothing about what the script should do. Each case prints what the script did: its exit code, stdout
and stderr, the stub's put calls in order, the names the manifest lists, and what follows from them.
"""

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, "/w/sim/tests/unit/net")
import test_upload_network as t  # noqa: E402
from test_upload_network import store  # noqa: E402, F401  (the suite's fixture)

PREFIX = t.PREFIX


def _put_keys(calls):
    """The key of each put call, in order. A key ends where ` --body ` begins, so a blank in it would show."""
    return [c.split("--key ", 1)[1].split(" --body ", 1)[0] for c in calls if c.startswith("s3api put-object")]


def _listed(d):
    return list(json.loads((d / "manifest.json").read_text(encoding="utf-8"))["sha256"])


def _folder(d):
    return sorted(p.relative_to(d).as_posix() for p in d.rglob("*") if p.is_symlink() or not p.is_dir())


def _add_to_manifest(d, name, sha):
    manifest = json.loads((d / "manifest.json").read_text(encoding="utf-8"))
    manifest["sha256"][name] = sha
    (d / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")


def report(label, d, out, calls, notes=()):
    keys = _put_keys(calls)
    listed = _listed(d)
    folder = _folder(d)
    print(f"\n===== {label}")
    for note in notes:
        print(f"note: {note}")
    print(f"exit code: {out.returncode}")
    print("stdout:")
    for line in out.stdout.splitlines():
        print(f"  | {line}")
    print("stderr:")
    for line in out.stderr.splitlines():
        print(f"  | {line}")
    print(f"aws calls recorded by the stub: {len(calls)}; put calls: {len(keys)}")
    print("put keys, in order:")
    for k in keys:
        print(f"  {k!r}")
    print("the manifest lists:")
    for name in listed:
        print(f"  {name!r}")
    print("the bundle folder holds (files and symlinks):")
    for name in folder:
        print(f"  {name!r}")
    print(f"listed, never put: {[n for n in listed if f'{PREFIX}/{n}' not in keys]!r}")
    print(f"in the folder, never put: {[n for n in folder if f'{PREFIX}/{n}' not in keys]!r}")
    print(f"put more than once: {sorted({k for k in keys if keys.count(k) > 1})!r}")
    print(f"===== end of {label}")


def test_00_the_user_and_the_script():
    print(f"\n===== the user and the script\nos.getuid() = {os.getuid()}, os.geteuid() = {os.geteuid()}")
    print(f"the script run: {t.SCRIPT}")
    print(f"its sha256: {t._sha(t.SCRIPT)}")
    print(f"the test module imported: {t.__file__}")
    print(f"its sha256: {t._sha(Path(t.__file__))}")


def test_s2_control_the_dotdot_entry_alone(tmp_path, store):
    # The suite's case: the manifest also lists ../outside.txt, a real file beside the bundle folder.
    root, d = store
    (d.parent / "outside.txt").write_text("outside\n", encoding="utf-8")
    _add_to_manifest(d, "../outside.txt", t._sha(d.parent / "outside.txt"))
    out, calls = t.run(tmp_path, root, t._sha(d / "net.net.xml.gz"))
    report("S2 control: the manifest also lists ../outside.txt (the suite's case)", d, out, calls)


def test_s2_the_dotdot_entry_and_an_unlisted_file_named_blank_build_json(tmp_path, store):
    root, d = store
    (d.parent / "outside.txt").write_text("outside\n", encoding="utf-8")
    _add_to_manifest(d, "../outside.txt", t._sha(d.parent / "outside.txt"))
    (d / " build.json").write_text("unlisted\n", encoding="utf-8")
    out, calls = t.run(tmp_path, root, t._sha(d / "net.net.xml.gz"))
    report("S2: as the control, plus an unlisted plain file named ' build.json' (a leading blank)", d, out, calls)


def test_s3_a_listed_file_named_with_a_glob_character(tmp_path, store):
    root, d = store
    (d / "[b]uild.json").write_text("glob\n", encoding="utf-8")
    _add_to_manifest(d, "[b]uild.json", t._sha(d / "[b]uild.json"))
    out, calls = t.run(tmp_path, root, t._sha(d / "net.net.xml.gz"))
    report("S3: the manifest lists '[b]uild.json', a plain file the folder holds, with its hash", d, out, calls)


def test_s4_a_manifest_key_with_a_leading_blank(tmp_path, store):
    root, d = store
    manifest = json.loads((d / "manifest.json").read_text(encoding="utf-8"))
    manifest["sha256"] = {(" build.json" if k == "build.json" else k): v for k, v in manifest["sha256"].items()}
    (d / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    out, calls = t.run(tmp_path, root, t._sha(d / "net.net.xml.gz"))
    report("S4: the manifest has the key ' build.json' (a leading blank) in place of 'build.json'", d, out, calls)


def test_s5_a_manifest_entry_that_line_57_does_not_match(tmp_path, store):
    root, d = store
    _add_to_manifest(d, 'a"b.txt', "0" * 64)  # no such file in the folder; any 64 hex characters do
    line = [ln for ln in (d / "manifest.json").read_text(encoding="utf-8").splitlines() if "b.txt" in ln]
    out, calls = t.run(tmp_path, root, t._sha(d / "net.net.xml.gz"))
    report("S5: the manifest also lists 'a\"b.txt' (a quote in the name), a file the folder does not hold", d, out,
           calls, notes=[f"the manifest's line for it, as json.dumps wrote it: {line!r}"])


def _decoy(d, where):
    """A second folder with the bundle's file names; its checks.json holds other bytes."""
    decoy = where / PREFIX
    shutil.copytree(d, decoy)
    (decoy / "checks.json").write_text('{"decoy": true}\n', encoding="utf-8")
    return decoy


def _cd1(tmp_path, store, monkeypatch, label, change=None):
    _, d = store
    decoy = _decoy(d, tmp_path / "decoy" / "store")
    if change:
        change(d, decoy)
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("CDPATH", str(tmp_path / "decoy"))
    out, calls = t.run(tmp_path, Path("store"), t._sha(d / "net.net.xml.gz"))
    report(label, d, out, calls, notes=[
        f"current folder: {os.getcwd()}; CDPATH={os.environ['CDPATH']} exported; <store> argument: 'store'",
        f"the bundle the hashes were checked in: {d}",
        f"the decoy: {decoy}",
        f"sha256 of checks.json: bundle {t._sha(d / 'checks.json')}, decoy {t._sha(decoy / 'checks.json')}",
        f"the decoy holds (files and symlinks): {_folder(decoy)!r}",
        f"first line of stdout: {(out.stdout.splitlines() or [''])[0]!r}",
    ])


def test_cd1_i_cdpath_leads_the_scripts_cd_to_a_decoy(tmp_path, store, monkeypatch):
    _cd1(tmp_path, store, monkeypatch, "CD1 (i): a valid bundle; CDPATH leads `cd` to a decoy with other bytes")


def test_cd1_ii_the_decoy_also_holds_a_stray_file(tmp_path, store, monkeypatch):
    _cd1(tmp_path, store, monkeypatch, "CD1 (ii): as (i), and the decoy also holds only-in-decoy.txt",
         change=lambda d, decoy: (decoy / "only-in-decoy.txt").write_text("x", encoding="utf-8"))


def test_cd1_iii_the_decoys_net_file_is_a_symlink(tmp_path, store, monkeypatch):
    def change(d, decoy):
        (decoy / "net.net.xml.gz").unlink()
        (decoy / "net.net.xml.gz").symlink_to(d / "net.net.xml.gz")

    _cd1(tmp_path, store, monkeypatch, "CD1 (iii): as (i), and the decoy's net.net.xml.gz is a symlink",
         change=change)


def _cd2(tmp_path, store, monkeypatch, label, change=None):
    # The real current folder is <tmp>/work, so ../store is the suite's bundle. It is entered through the symlink
    # <tmp>/b/work, so by the path's text ../store is <tmp>/b/store: the decoy.
    _, d = store
    (tmp_path / "work").mkdir()
    (tmp_path / "b").mkdir()
    (tmp_path / "b" / "work").symlink_to(tmp_path / "work", target_is_directory=True)
    decoy = _decoy(d, tmp_path / "b" / "store")
    if change:
        change(d, decoy)
    monkeypatch.chdir(tmp_path / "b" / "work")
    monkeypatch.setenv("PWD", str(tmp_path / "b" / "work"))
    seen = subprocess.run(["bash", "-c", "pwd; pwd -P"], capture_output=True, text=True).stdout.split()
    out, calls = t.run(tmp_path, Path("../store"), t._sha(d / "net.net.xml.gz"))
    report(label, d, out, calls, notes=[
        f"os.getcwd(): {os.getcwd()}; PWD={os.environ['PWD']}; CDPATH set: {'CDPATH' in os.environ}",
        f"a bash started here prints, for `pwd; pwd -P`: {seen!r}",
        "<store> argument: '../store'",
        f"the bundle the hashes were checked in: {d}",
        f"the decoy: {decoy}",
        f"sha256 of checks.json: bundle {t._sha(d / 'checks.json')}, decoy {t._sha(decoy / 'checks.json')}",
        f"the decoy holds (files and symlinks): {_folder(decoy)!r}",
    ])


def test_cd2_i_dotdot_after_a_symlinked_current_folder(tmp_path, store, monkeypatch):
    _cd2(tmp_path, store, monkeypatch,
         "CD2 (i): a valid bundle at ../store; the current folder was entered through a symlink")


def test_cd2_ii_the_decoy_also_holds_a_stray_file(tmp_path, store, monkeypatch):
    _cd2(tmp_path, store, monkeypatch, "CD2 (ii): as (i), and the decoy also holds only-in-decoy.txt",
         change=lambda d, decoy: (decoy / "only-in-decoy.txt").write_text("x", encoding="utf-8"))


def test_ff_find_itself_fails(tmp_path, store):
    root, d = store
    net_sha = t._sha(d / "net.net.xml.gz")
    s1 = d / "sites" / "s1"
    s1.chmod(0)
    try:
        mode = oct(s1.stat().st_mode & 0o777)
        out, calls = t.run(tmp_path, root, net_sha)
    finally:
        s1.chmod(0o755)
    report("FF: a valid bundle whose sites/s1 folder has mode 000", d, out, calls,
           notes=[f"os.getuid() = {os.getuid()}; mode of sites/s1 during the run: {mode}; restored afterwards"])
[exit 0]
```

Its run as uid 1000. The first case prints the user, and the hashes of the script and of the test module as the container saw them.

```
$ docker run --rm --user 1000:1000 -e HOME=/tmp/home -e PYTHONDONTWRITEBYTECODE=1 -v /home/ubuntu/.aiops/worktrees/m3-fix:/w:ro -v /tmp/m3-36-r2/probes:/probes:ro -w /tmp python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016 sh -c 'pip install -q --no-cache-dir --disable-pip-version-check --no-warn-script-location pytest==9.2.0 && python -m pytest -p no:cacheprovider -s -vv /probes/test_probe.py'
============================= test session starts ==============================
platform linux -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0 -- /usr/local/bin/python
rootdir: /probes
collecting ... collected 12 items

../probes/test_probe.py::test_00_the_user_and_the_script 
===== the user and the script
os.getuid() = 1000, os.geteuid() = 1000
the script run: /w/sim/tools/upload_network.sh
its sha256: fc943fee6766b8d334a8e360376a857d7d7e3a0244b68b3e07033d098ef23d73
the test module imported: /w/sim/tests/unit/net/test_upload_network.py
its sha256: 358d3555d79c38bde916d1e9c53cb2e745c19c234ae9ecea1f0c47a0226d0fb8
PASSED
../probes/test_probe.py::test_s2_control_the_dotdot_entry_alone 
===== S2 control: the manifest also lists ../outside.txt (the suite's case)
exit code: 1
stdout:
stderr:
  | refusing: the folder holds 8 files, but manifest.json, the files it lists and source/region.osm.pbf make 9
aws calls recorded by the stub: 0; put calls: 0
put keys, in order:
the manifest lists:
  'net.net.xml.gz'
  'sites/s1/gates.json'
  'region.geojson'
  'build.json'
  'checks.json'
  'ATTRIBUTION.txt'
  '../outside.txt'
the bundle folder holds (files and symlinks):
  'ATTRIBUTION.txt'
  'build.json'
  'checks.json'
  'manifest.json'
  'net.net.xml.gz'
  'region.geojson'
  'sites/s1/gates.json'
  'source/region.osm.pbf'
listed, never put: ['net.net.xml.gz', 'sites/s1/gates.json', 'region.geojson', 'build.json', 'checks.json', 'ATTRIBUTION.txt', '../outside.txt']
in the folder, never put: ['ATTRIBUTION.txt', 'build.json', 'checks.json', 'manifest.json', 'net.net.xml.gz', 'region.geojson', 'sites/s1/gates.json', 'source/region.osm.pbf']
put more than once: []
===== end of S2 control: the manifest also lists ../outside.txt (the suite's case)
PASSED
../probes/test_probe.py::test_s2_the_dotdot_entry_and_an_unlisted_file_named_blank_build_json 
===== S2: as the control, plus an unlisted plain file named ' build.json' (a leading blank)
exit code: 0
stdout:
  | uploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/net/fixture/v1/build.json
  | uploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/net/fixture/v1/ATTRIBUTION.txt
  | uploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/net/fixture/v1/build.json
  | uploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/net/fixture/v1/checks.json
  | uploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/net/fixture/v1/net.net.xml.gz
  | uploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/net/fixture/v1/region.geojson
  | uploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/net/fixture/v1/sites/s1/gates.json
  | uploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/net/fixture/v1/source/region.osm.pbf
  | uploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/net/fixture/v1/manifest.json (last)
stderr:
aws calls recorded by the stub: 19; put calls: 9
put keys, in order:
  'inputs/net/fixture/v1/build.json'
  'inputs/net/fixture/v1/ATTRIBUTION.txt'
  'inputs/net/fixture/v1/build.json'
  'inputs/net/fixture/v1/checks.json'
  'inputs/net/fixture/v1/net.net.xml.gz'
  'inputs/net/fixture/v1/region.geojson'
  'inputs/net/fixture/v1/sites/s1/gates.json'
  'inputs/net/fixture/v1/source/region.osm.pbf'
  'inputs/net/fixture/v1/manifest.json'
the manifest lists:
  'net.net.xml.gz'
  'sites/s1/gates.json'
  'region.geojson'
  'build.json'
  'checks.json'
  'ATTRIBUTION.txt'
  '../outside.txt'
the bundle folder holds (files and symlinks):
  ' build.json'
  'ATTRIBUTION.txt'
  'build.json'
  'checks.json'
  'manifest.json'
  'net.net.xml.gz'
  'region.geojson'
  'sites/s1/gates.json'
  'source/region.osm.pbf'
listed, never put: ['../outside.txt']
in the folder, never put: [' build.json']
put more than once: ['inputs/net/fixture/v1/build.json']
===== end of S2: as the control, plus an unlisted plain file named ' build.json' (a leading blank)
PASSED
../probes/test_probe.py::test_s3_a_listed_file_named_with_a_glob_character 
===== S3: the manifest lists '[b]uild.json', a plain file the folder holds, with its hash
exit code: 0
stdout:
  | uploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/net/fixture/v1/ATTRIBUTION.txt
  | uploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/net/fixture/v1/build.json
  | uploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/net/fixture/v1/build.json
  | uploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/net/fixture/v1/checks.json
  | uploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/net/fixture/v1/net.net.xml.gz
  | uploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/net/fixture/v1/region.geojson
  | uploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/net/fixture/v1/sites/s1/gates.json
  | uploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/net/fixture/v1/source/region.osm.pbf
  | uploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/net/fixture/v1/manifest.json (last)
stderr:
aws calls recorded by the stub: 19; put calls: 9
put keys, in order:
  'inputs/net/fixture/v1/ATTRIBUTION.txt'
  'inputs/net/fixture/v1/build.json'
  'inputs/net/fixture/v1/build.json'
  'inputs/net/fixture/v1/checks.json'
  'inputs/net/fixture/v1/net.net.xml.gz'
  'inputs/net/fixture/v1/region.geojson'
  'inputs/net/fixture/v1/sites/s1/gates.json'
  'inputs/net/fixture/v1/source/region.osm.pbf'
  'inputs/net/fixture/v1/manifest.json'
the manifest lists:
  'net.net.xml.gz'
  'sites/s1/gates.json'
  'region.geojson'
  'build.json'
  'checks.json'
  'ATTRIBUTION.txt'
  '[b]uild.json'
the bundle folder holds (files and symlinks):
  'ATTRIBUTION.txt'
  '[b]uild.json'
  'build.json'
  'checks.json'
  'manifest.json'
  'net.net.xml.gz'
  'region.geojson'
  'sites/s1/gates.json'
  'source/region.osm.pbf'
listed, never put: ['[b]uild.json']
in the folder, never put: ['[b]uild.json']
put more than once: ['inputs/net/fixture/v1/build.json']
===== end of S3: the manifest lists '[b]uild.json', a plain file the folder holds, with its hash
PASSED
../probes/test_probe.py::test_s4_a_manifest_key_with_a_leading_blank 
===== S4: the manifest has the key ' build.json' (a leading blank) in place of 'build.json'
exit code: 0
stdout:
  | uploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/net/fixture/v1/ATTRIBUTION.txt
  | uploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/net/fixture/v1/build.json
  | uploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/net/fixture/v1/checks.json
  | uploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/net/fixture/v1/net.net.xml.gz
  | uploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/net/fixture/v1/region.geojson
  | uploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/net/fixture/v1/sites/s1/gates.json
  | uploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/net/fixture/v1/source/region.osm.pbf
  | uploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/net/fixture/v1/manifest.json (last)
stderr:
aws calls recorded by the stub: 17; put calls: 8
put keys, in order:
  'inputs/net/fixture/v1/ATTRIBUTION.txt'
  'inputs/net/fixture/v1/build.json'
  'inputs/net/fixture/v1/checks.json'
  'inputs/net/fixture/v1/net.net.xml.gz'
  'inputs/net/fixture/v1/region.geojson'
  'inputs/net/fixture/v1/sites/s1/gates.json'
  'inputs/net/fixture/v1/source/region.osm.pbf'
  'inputs/net/fixture/v1/manifest.json'
the manifest lists:
  'net.net.xml.gz'
  'sites/s1/gates.json'
  'region.geojson'
  ' build.json'
  'checks.json'
  'ATTRIBUTION.txt'
the bundle folder holds (files and symlinks):
  'ATTRIBUTION.txt'
  'build.json'
  'checks.json'
  'manifest.json'
  'net.net.xml.gz'
  'region.geojson'
  'sites/s1/gates.json'
  'source/region.osm.pbf'
listed, never put: [' build.json']
in the folder, never put: []
put more than once: []
===== end of S4: the manifest has the key ' build.json' (a leading blank) in place of 'build.json'
PASSED
../probes/test_probe.py::test_s5_a_manifest_entry_that_line_57_does_not_match 
===== S5: the manifest also lists 'a"b.txt' (a quote in the name), a file the folder does not hold
note: the manifest's line for it, as json.dumps wrote it: ['    "a\\"b.txt": "0000000000000000000000000000000000000000000000000000000000000000"']
exit code: 0
stdout:
  | uploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/net/fixture/v1/ATTRIBUTION.txt
  | uploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/net/fixture/v1/build.json
  | uploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/net/fixture/v1/checks.json
  | uploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/net/fixture/v1/net.net.xml.gz
  | uploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/net/fixture/v1/region.geojson
  | uploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/net/fixture/v1/sites/s1/gates.json
  | uploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/net/fixture/v1/source/region.osm.pbf
  | uploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/net/fixture/v1/manifest.json (last)
stderr:
aws calls recorded by the stub: 17; put calls: 8
put keys, in order:
  'inputs/net/fixture/v1/ATTRIBUTION.txt'
  'inputs/net/fixture/v1/build.json'
  'inputs/net/fixture/v1/checks.json'
  'inputs/net/fixture/v1/net.net.xml.gz'
  'inputs/net/fixture/v1/region.geojson'
  'inputs/net/fixture/v1/sites/s1/gates.json'
  'inputs/net/fixture/v1/source/region.osm.pbf'
  'inputs/net/fixture/v1/manifest.json'
the manifest lists:
  'net.net.xml.gz'
  'sites/s1/gates.json'
  'region.geojson'
  'build.json'
  'checks.json'
  'ATTRIBUTION.txt'
  'a"b.txt'
the bundle folder holds (files and symlinks):
  'ATTRIBUTION.txt'
  'build.json'
  'checks.json'
  'manifest.json'
  'net.net.xml.gz'
  'region.geojson'
  'sites/s1/gates.json'
  'source/region.osm.pbf'
listed, never put: ['a"b.txt']
in the folder, never put: []
put more than once: []
===== end of S5: the manifest also lists 'a"b.txt' (a quote in the name), a file the folder does not hold
PASSED
../probes/test_probe.py::test_cd1_i_cdpath_leads_the_scripts_cd_to_a_decoy 
===== CD1 (i): a valid bundle; CDPATH leads `cd` to a decoy with other bytes
note: current folder: /tmp/pytest-of-unknown/pytest-0/test_cd1_i_cdpath_leads_the_sc0; CDPATH=/tmp/pytest-of-unknown/pytest-0/test_cd1_i_cdpath_leads_the_sc0/decoy exported; <store> argument: 'store'
note: the bundle the hashes were checked in: /tmp/pytest-of-unknown/pytest-0/test_cd1_i_cdpath_leads_the_sc0/store/inputs/net/fixture/v1
note: the decoy: /tmp/pytest-of-unknown/pytest-0/test_cd1_i_cdpath_leads_the_sc0/decoy/store/inputs/net/fixture/v1
note: sha256 of checks.json: bundle ca3d163bab055381827226140568f3bef7eaac187cebd76878e0b63e9e442356, decoy 30b09b665190cc6bc11f7c75b53e43592a8b3818102fe46351719ecb162dcfbc
note: the decoy holds (files and symlinks): ['ATTRIBUTION.txt', 'build.json', 'checks.json', 'manifest.json', 'net.net.xml.gz', 'region.geojson', 'sites/s1/gates.json', 'source/region.osm.pbf']
note: first line of stdout: '/tmp/pytest-of-unknown/pytest-0/test_cd1_i_cdpath_leads_the_sc0/decoy/store/inputs/net/fixture/v1'
exit code: 0
stdout:
  | /tmp/pytest-of-unknown/pytest-0/test_cd1_i_cdpath_leads_the_sc0/decoy/store/inputs/net/fixture/v1
  | uploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/net/fixture/v1/ATTRIBUTION.txt
  | uploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/net/fixture/v1/build.json
  | uploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/net/fixture/v1/checks.json
  | uploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/net/fixture/v1/net.net.xml.gz
  | uploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/net/fixture/v1/region.geojson
  | uploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/net/fixture/v1/sites/s1/gates.json
  | uploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/net/fixture/v1/source/region.osm.pbf
  | uploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/net/fixture/v1/manifest.json (last)
stderr:
aws calls recorded by the stub: 17; put calls: 8
put keys, in order:
  'inputs/net/fixture/v1/ATTRIBUTION.txt'
  'inputs/net/fixture/v1/build.json'
  'inputs/net/fixture/v1/checks.json'
  'inputs/net/fixture/v1/net.net.xml.gz'
  'inputs/net/fixture/v1/region.geojson'
  'inputs/net/fixture/v1/sites/s1/gates.json'
  'inputs/net/fixture/v1/source/region.osm.pbf'
  'inputs/net/fixture/v1/manifest.json'
the manifest lists:
  'net.net.xml.gz'
  'sites/s1/gates.json'
  'region.geojson'
  'build.json'
  'checks.json'
  'ATTRIBUTION.txt'
the bundle folder holds (files and symlinks):
  'ATTRIBUTION.txt'
  'build.json'
  'checks.json'
  'manifest.json'
  'net.net.xml.gz'
  'region.geojson'
  'sites/s1/gates.json'
  'source/region.osm.pbf'
listed, never put: []
in the folder, never put: []
put more than once: []
===== end of CD1 (i): a valid bundle; CDPATH leads `cd` to a decoy with other bytes
PASSED
../probes/test_probe.py::test_cd1_ii_the_decoy_also_holds_a_stray_file 
===== CD1 (ii): as (i), and the decoy also holds only-in-decoy.txt
note: current folder: /tmp/pytest-of-unknown/pytest-0/test_cd1_ii_the_decoy_also_hol0; CDPATH=/tmp/pytest-of-unknown/pytest-0/test_cd1_ii_the_decoy_also_hol0/decoy exported; <store> argument: 'store'
note: the bundle the hashes were checked in: /tmp/pytest-of-unknown/pytest-0/test_cd1_ii_the_decoy_also_hol0/store/inputs/net/fixture/v1
note: the decoy: /tmp/pytest-of-unknown/pytest-0/test_cd1_ii_the_decoy_also_hol0/decoy/store/inputs/net/fixture/v1
note: sha256 of checks.json: bundle ca3d163bab055381827226140568f3bef7eaac187cebd76878e0b63e9e442356, decoy 30b09b665190cc6bc11f7c75b53e43592a8b3818102fe46351719ecb162dcfbc
note: the decoy holds (files and symlinks): ['ATTRIBUTION.txt', 'build.json', 'checks.json', 'manifest.json', 'net.net.xml.gz', 'only-in-decoy.txt', 'region.geojson', 'sites/s1/gates.json', 'source/region.osm.pbf']
note: first line of stdout: '/tmp/pytest-of-unknown/pytest-0/test_cd1_ii_the_decoy_also_hol0/decoy/store/inputs/net/fixture/v1'
exit code: 1
stdout:
  | /tmp/pytest-of-unknown/pytest-0/test_cd1_ii_the_decoy_also_hol0/decoy/store/inputs/net/fixture/v1
stderr:
  | refusing: only-in-decoy.txt is in the bundle folder but neither the manifest nor build.json lists it
aws calls recorded by the stub: 0; put calls: 0
put keys, in order:
the manifest lists:
  'net.net.xml.gz'
  'sites/s1/gates.json'
  'region.geojson'
  'build.json'
  'checks.json'
  'ATTRIBUTION.txt'
the bundle folder holds (files and symlinks):
  'ATTRIBUTION.txt'
  'build.json'
  'checks.json'
  'manifest.json'
  'net.net.xml.gz'
  'region.geojson'
  'sites/s1/gates.json'
  'source/region.osm.pbf'
listed, never put: ['net.net.xml.gz', 'sites/s1/gates.json', 'region.geojson', 'build.json', 'checks.json', 'ATTRIBUTION.txt']
in the folder, never put: ['ATTRIBUTION.txt', 'build.json', 'checks.json', 'manifest.json', 'net.net.xml.gz', 'region.geojson', 'sites/s1/gates.json', 'source/region.osm.pbf']
put more than once: []
===== end of CD1 (ii): as (i), and the decoy also holds only-in-decoy.txt
PASSED
../probes/test_probe.py::test_cd1_iii_the_decoys_net_file_is_a_symlink 
===== CD1 (iii): as (i), and the decoy's net.net.xml.gz is a symlink
note: current folder: /tmp/pytest-of-unknown/pytest-0/test_cd1_iii_the_decoys_net_fi0; CDPATH=/tmp/pytest-of-unknown/pytest-0/test_cd1_iii_the_decoys_net_fi0/decoy exported; <store> argument: 'store'
note: the bundle the hashes were checked in: /tmp/pytest-of-unknown/pytest-0/test_cd1_iii_the_decoys_net_fi0/store/inputs/net/fixture/v1
note: the decoy: /tmp/pytest-of-unknown/pytest-0/test_cd1_iii_the_decoys_net_fi0/decoy/store/inputs/net/fixture/v1
note: sha256 of checks.json: bundle ca3d163bab055381827226140568f3bef7eaac187cebd76878e0b63e9e442356, decoy 30b09b665190cc6bc11f7c75b53e43592a8b3818102fe46351719ecb162dcfbc
note: the decoy holds (files and symlinks): ['ATTRIBUTION.txt', 'build.json', 'checks.json', 'manifest.json', 'net.net.xml.gz', 'region.geojson', 'sites/s1/gates.json', 'source/region.osm.pbf']
note: first line of stdout: '/tmp/pytest-of-unknown/pytest-0/test_cd1_iii_the_decoys_net_fi0/decoy/store/inputs/net/fixture/v1'
exit code: 1
stdout:
  | /tmp/pytest-of-unknown/pytest-0/test_cd1_iii_the_decoys_net_fi0/decoy/store/inputs/net/fixture/v1
stderr:
  | refusing: the folder holds 7 files, but manifest.json, the files it lists and source/region.osm.pbf make 8
aws calls recorded by the stub: 0; put calls: 0
put keys, in order:
the manifest lists:
  'net.net.xml.gz'
  'sites/s1/gates.json'
  'region.geojson'
  'build.json'
  'checks.json'
  'ATTRIBUTION.txt'
the bundle folder holds (files and symlinks):
  'ATTRIBUTION.txt'
  'build.json'
  'checks.json'
  'manifest.json'
  'net.net.xml.gz'
  'region.geojson'
  'sites/s1/gates.json'
  'source/region.osm.pbf'
listed, never put: ['net.net.xml.gz', 'sites/s1/gates.json', 'region.geojson', 'build.json', 'checks.json', 'ATTRIBUTION.txt']
in the folder, never put: ['ATTRIBUTION.txt', 'build.json', 'checks.json', 'manifest.json', 'net.net.xml.gz', 'region.geojson', 'sites/s1/gates.json', 'source/region.osm.pbf']
put more than once: []
===== end of CD1 (iii): as (i), and the decoy's net.net.xml.gz is a symlink
PASSED
../probes/test_probe.py::test_cd2_i_dotdot_after_a_symlinked_current_folder 
===== CD2 (i): a valid bundle at ../store; the current folder was entered through a symlink
note: os.getcwd(): /tmp/pytest-of-unknown/pytest-0/test_cd2_i_dotdot_after_a_syml0/work; PWD=/tmp/pytest-of-unknown/pytest-0/test_cd2_i_dotdot_after_a_syml0/b/work; CDPATH set: False
note: a bash started here prints, for `pwd; pwd -P`: ['/tmp/pytest-of-unknown/pytest-0/test_cd2_i_dotdot_after_a_syml0/b/work', '/tmp/pytest-of-unknown/pytest-0/test_cd2_i_dotdot_after_a_syml0/work']
note: <store> argument: '../store'
note: the bundle the hashes were checked in: /tmp/pytest-of-unknown/pytest-0/test_cd2_i_dotdot_after_a_syml0/store/inputs/net/fixture/v1
note: the decoy: /tmp/pytest-of-unknown/pytest-0/test_cd2_i_dotdot_after_a_syml0/b/store/inputs/net/fixture/v1
note: sha256 of checks.json: bundle ca3d163bab055381827226140568f3bef7eaac187cebd76878e0b63e9e442356, decoy 30b09b665190cc6bc11f7c75b53e43592a8b3818102fe46351719ecb162dcfbc
note: the decoy holds (files and symlinks): ['ATTRIBUTION.txt', 'build.json', 'checks.json', 'manifest.json', 'net.net.xml.gz', 'region.geojson', 'sites/s1/gates.json', 'source/region.osm.pbf']
exit code: 0
stdout:
  | uploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/net/fixture/v1/ATTRIBUTION.txt
  | uploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/net/fixture/v1/build.json
  | uploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/net/fixture/v1/checks.json
  | uploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/net/fixture/v1/net.net.xml.gz
  | uploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/net/fixture/v1/region.geojson
  | uploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/net/fixture/v1/sites/s1/gates.json
  | uploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/net/fixture/v1/source/region.osm.pbf
  | uploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/net/fixture/v1/manifest.json (last)
stderr:
aws calls recorded by the stub: 17; put calls: 8
put keys, in order:
  'inputs/net/fixture/v1/ATTRIBUTION.txt'
  'inputs/net/fixture/v1/build.json'
  'inputs/net/fixture/v1/checks.json'
  'inputs/net/fixture/v1/net.net.xml.gz'
  'inputs/net/fixture/v1/region.geojson'
  'inputs/net/fixture/v1/sites/s1/gates.json'
  'inputs/net/fixture/v1/source/region.osm.pbf'
  'inputs/net/fixture/v1/manifest.json'
the manifest lists:
  'net.net.xml.gz'
  'sites/s1/gates.json'
  'region.geojson'
  'build.json'
  'checks.json'
  'ATTRIBUTION.txt'
the bundle folder holds (files and symlinks):
  'ATTRIBUTION.txt'
  'build.json'
  'checks.json'
  'manifest.json'
  'net.net.xml.gz'
  'region.geojson'
  'sites/s1/gates.json'
  'source/region.osm.pbf'
listed, never put: []
in the folder, never put: []
put more than once: []
===== end of CD2 (i): a valid bundle at ../store; the current folder was entered through a symlink
PASSED
../probes/test_probe.py::test_cd2_ii_the_decoy_also_holds_a_stray_file 
===== CD2 (ii): as (i), and the decoy also holds only-in-decoy.txt
note: os.getcwd(): /tmp/pytest-of-unknown/pytest-0/test_cd2_ii_the_decoy_also_hol0/work; PWD=/tmp/pytest-of-unknown/pytest-0/test_cd2_ii_the_decoy_also_hol0/b/work; CDPATH set: False
note: a bash started here prints, for `pwd; pwd -P`: ['/tmp/pytest-of-unknown/pytest-0/test_cd2_ii_the_decoy_also_hol0/b/work', '/tmp/pytest-of-unknown/pytest-0/test_cd2_ii_the_decoy_also_hol0/work']
note: <store> argument: '../store'
note: the bundle the hashes were checked in: /tmp/pytest-of-unknown/pytest-0/test_cd2_ii_the_decoy_also_hol0/store/inputs/net/fixture/v1
note: the decoy: /tmp/pytest-of-unknown/pytest-0/test_cd2_ii_the_decoy_also_hol0/b/store/inputs/net/fixture/v1
note: sha256 of checks.json: bundle ca3d163bab055381827226140568f3bef7eaac187cebd76878e0b63e9e442356, decoy 30b09b665190cc6bc11f7c75b53e43592a8b3818102fe46351719ecb162dcfbc
note: the decoy holds (files and symlinks): ['ATTRIBUTION.txt', 'build.json', 'checks.json', 'manifest.json', 'net.net.xml.gz', 'only-in-decoy.txt', 'region.geojson', 'sites/s1/gates.json', 'source/region.osm.pbf']
exit code: 1
stdout:
stderr:
  | refusing: only-in-decoy.txt is in the bundle folder but neither the manifest nor build.json lists it
aws calls recorded by the stub: 0; put calls: 0
put keys, in order:
the manifest lists:
  'net.net.xml.gz'
  'sites/s1/gates.json'
  'region.geojson'
  'build.json'
  'checks.json'
  'ATTRIBUTION.txt'
the bundle folder holds (files and symlinks):
  'ATTRIBUTION.txt'
  'build.json'
  'checks.json'
  'manifest.json'
  'net.net.xml.gz'
  'region.geojson'
  'sites/s1/gates.json'
  'source/region.osm.pbf'
listed, never put: ['net.net.xml.gz', 'sites/s1/gates.json', 'region.geojson', 'build.json', 'checks.json', 'ATTRIBUTION.txt']
in the folder, never put: ['ATTRIBUTION.txt', 'build.json', 'checks.json', 'manifest.json', 'net.net.xml.gz', 'region.geojson', 'sites/s1/gates.json', 'source/region.osm.pbf']
put more than once: []
===== end of CD2 (ii): as (i), and the decoy also holds only-in-decoy.txt
PASSED
../probes/test_probe.py::test_ff_find_itself_fails 
===== FF: a valid bundle whose sites/s1 folder has mode 000
note: os.getuid() = 1000; mode of sites/s1 during the run: 0o0; restored afterwards
exit code: 1
stdout:
stderr:
  | find: ‘/tmp/pytest-of-unknown/pytest-0/test_ff_find_itself_fails0/store/inputs/net/fixture/v1/sites/s1’: Permission denied
aws calls recorded by the stub: 0; put calls: 0
put keys, in order:
the manifest lists:
  'net.net.xml.gz'
  'sites/s1/gates.json'
  'region.geojson'
  'build.json'
  'checks.json'
  'ATTRIBUTION.txt'
the bundle folder holds (files and symlinks):
  'ATTRIBUTION.txt'
  'build.json'
  'checks.json'
  'manifest.json'
  'net.net.xml.gz'
  'region.geojson'
  'sites/s1/gates.json'
  'source/region.osm.pbf'
listed, never put: ['net.net.xml.gz', 'sites/s1/gates.json', 'region.geojson', 'build.json', 'checks.json', 'ATTRIBUTION.txt']
in the folder, never put: ['ATTRIBUTION.txt', 'build.json', 'checks.json', 'manifest.json', 'net.net.xml.gz', 'region.geojson', 'sites/s1/gates.json', 'source/region.osm.pbf']
put more than once: []
===== end of FF: a valid bundle whose sites/s1 folder has mode 000
PASSED

============================== 12 passed in 0.63s ==============================
[exit 0]
```

**FF as root.** The FF case again, as the image's default user. Root reads the folder whatever its mode, `find` does not fail, and the script uploads the bundle: exit 0 and 8 puts. The suite runs as root, so no case of the suite can take the path that FF takes as uid 1000.

```
$ docker run --rm -e PYTHONDONTWRITEBYTECODE=1 -v /home/ubuntu/.aiops/worktrees/m3-fix:/w:ro -v /tmp/m3-36-r2/probes:/probes:ro -w /tmp python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016 sh -c 'pip install -q --no-cache-dir --disable-pip-version-check --root-user-action=ignore pytest==9.2.0 && python -m pytest -p no:cacheprovider -s -vv /probes/test_probe.py::test_00_the_user_and_the_script /probes/test_probe.py::test_ff_find_itself_fails'
============================= test session starts ==============================
platform linux -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0 -- /usr/local/bin/python
rootdir: /probes
collecting ... collected 2 items

../probes/test_probe.py::test_00_the_user_and_the_script 
===== the user and the script
os.getuid() = 0, os.geteuid() = 0
the script run: /w/sim/tools/upload_network.sh
its sha256: fc943fee6766b8d334a8e360376a857d7d7e3a0244b68b3e07033d098ef23d73
the test module imported: /w/sim/tests/unit/net/test_upload_network.py
its sha256: 358d3555d79c38bde916d1e9c53cb2e745c19c234ae9ecea1f0c47a0226d0fb8
PASSED
../probes/test_probe.py::test_ff_find_itself_fails 
===== FF: a valid bundle whose sites/s1 folder has mode 000
note: os.getuid() = 0; mode of sites/s1 during the run: 0o0; restored afterwards
exit code: 0
stdout:
  | uploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/net/fixture/v1/ATTRIBUTION.txt
  | uploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/net/fixture/v1/build.json
  | uploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/net/fixture/v1/checks.json
  | uploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/net/fixture/v1/net.net.xml.gz
  | uploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/net/fixture/v1/region.geojson
  | uploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/net/fixture/v1/sites/s1/gates.json
  | uploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/net/fixture/v1/source/region.osm.pbf
  | uploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/net/fixture/v1/manifest.json (last)
stderr:
aws calls recorded by the stub: 17; put calls: 8
put keys, in order:
  'inputs/net/fixture/v1/ATTRIBUTION.txt'
  'inputs/net/fixture/v1/build.json'
  'inputs/net/fixture/v1/checks.json'
  'inputs/net/fixture/v1/net.net.xml.gz'
  'inputs/net/fixture/v1/region.geojson'
  'inputs/net/fixture/v1/sites/s1/gates.json'
  'inputs/net/fixture/v1/source/region.osm.pbf'
  'inputs/net/fixture/v1/manifest.json'
the manifest lists:
  'net.net.xml.gz'
  'sites/s1/gates.json'
  'region.geojson'
  'build.json'
  'checks.json'
  'ATTRIBUTION.txt'
the bundle folder holds (files and symlinks):
  'ATTRIBUTION.txt'
  'build.json'
  'checks.json'
  'manifest.json'
  'net.net.xml.gz'
  'region.geojson'
  'sites/s1/gates.json'
  'source/region.osm.pbf'
listed, never put: []
in the folder, never put: []
put more than once: []
===== end of FF: a valid bundle whose sites/s1 folder has mode 000
PASSED

============================== 2 passed in 0.09s ===============================
[exit 0]
```

#### Three repository checks

All three were taken in the worktree at `a3617e0`, with ticket #36's four files changed and no other.

Every tracked entry under `sim/tests/golden` has mode 100644: 34 entries, none with another mode.

```
$ git ls-files -s sim/tests/golden | cut -c1-6 | sort | uniq -c
     34 100644
[exit 0]
```

The search for `(cd ` in the worktree's files, without `.git`, `node_modules`, `docs` and Markdown files: 13 lines. Ten are captures, `$(cd ... && pwd)`; three are plain subshells (`record_fixtures.sh` lines 22 and 37, `ci-local.sh` line 28).

```
$ grep -rn -F '(cd ' --exclude-dir=.git --exclude-dir=node_modules --exclude-dir=docs --exclude='*.md' .
./ops/aiops/test_unit_path.sh:5:repo="$(cd "$(dirname "$0")/../.." && pwd)"
./ops/aiops/lib.sh:6:AIOPS_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
./ops/aiops/lib.sh:9:[ -n "$AIOPS_REPO" ] || AIOPS_REPO="$(cd "$AIOPS_DIR/../.." && pwd)"
./ops/aiops/test_aws_files.sh:6:repo="$(cd "$(dirname "$0")/../.." && pwd)"
./ops/aiops/test_jobs.sh:7:SRC="$(cd "$(dirname "$0")/../.." && pwd)"
./sim/tools/record_fixtures.sh:22:  (cd "$work" && sumo -c run.sumocfg >sumo.log 2>&1)
./sim/tools/record_fixtures.sh:37:  (cd "$work" && sumo -c world.sumocfg >sumo.log 2>&1)
./sim/tools/host_checks.sh:7:root="$(cd "$(dirname "$0")/../.." && pwd)"
./sim/tools/check_golden_m4.sh:8:root="$(cd "$(dirname "$0")/../.." && pwd)"
./sim/tools/probe_image.sh:11:here="$(cd "$(dirname "$0")" && pwd)"
./sim/tools/golden_store.sh:9:golden="$(cd "$(dirname "$0")/../tests/golden" && pwd)"
./infra/scripts/ci-local.sh:28:  tar --exclude=./.git --exclude=./infra/node_modules --exclude=./infra/cdk.out -cf - . | (cd /w && tar -xf -)
./lambdas/checks.sh:7:root="$(cd "$(dirname "$0")/.." && pwd)"
[exit 0]
```

No tracked name under `sim/tests/golden` holds a character other than letters, digits, `.`, `_`, `/` and `-`: `grep -c` counts 0 such names, and exits 1 because it matched nothing.

```
$ git ls-files sim/tests/golden | grep -c '[^A-Za-z0-9._/-]'
0
[exit 1]
```

#### Each new case on its broken copy, and the final script restored

Round 2 added four test functions, six cases. Each was run alone, by its node id, on a copy of the script that is broken in one way, and fails there. `/tmp/m3-36-r2/make_broken.py` writes copies A, C and D from the final script; copy B is the script of `origin/main`. For each copy: `cp` put it in the script's place, the one case ran, and `cp` put the final script back. No git write was made, and nothing else ran while a copy was in place. These runs were made more than once ("Runs that are not shown", above). The blocks below are the last run on each copy, with copies A, C and D written from the final script as it is now.

The copies' hashes, and the hash of `origin/main`'s script, which is copy B's:

```
$ sha256sum /tmp/m3-36-r2/final/upload_network.sh /tmp/m3-36-r2/broken/A-line44-without-H.sh /tmp/m3-36-r2/broken/B-origin-main.sh /tmp/m3-36-r2/broken/C-line44-first-form.sh /tmp/m3-36-r2/broken/D-without-line64.sh
fc943fee6766b8d334a8e360376a857d7d7e3a0244b68b3e07033d098ef23d73  /tmp/m3-36-r2/final/upload_network.sh
9003385b6d7a0f153a85fbb78276804b8e24a4ebbc02396bc9baa8c684566723  /tmp/m3-36-r2/broken/A-line44-without-H.sh
f6f5f9e4d4d628074d5352bc4773d16001b02f0545dc97985704feef6242575c  /tmp/m3-36-r2/broken/B-origin-main.sh
ce914ab839e03da3fd2ac37fbe7181e94d567cd8ee64ada518df7cc16fd168cd  /tmp/m3-36-r2/broken/C-line44-first-form.sh
f91622544493dbf400c7db26106dd188c09afdf1d0d493ccfbf8a43410b0b7dd  /tmp/m3-36-r2/broken/D-without-line64.sh
[exit 0]
$ git show origin/main:sim/tools/upload_network.sh | sha256sum
f6f5f9e4d4d628074d5352bc4773d16001b02f0545dc97985704feef6242575c  -
[exit 0]
```

Copies A, C and D differ from the final script in one line each:

```
$ diff /tmp/m3-36-r2/final/upload_network.sh /tmp/m3-36-r2/broken/A-line44-without-H.sh
44c44
< odd="$(find -H "$dir" ! -type f ! -type d -print -quit)"
---
> odd="$(find "$dir" ! -type f ! -type d -print -quit)"
[exit 1]
$ diff /tmp/m3-36-r2/final/upload_network.sh /tmp/m3-36-r2/broken/C-line44-first-form.sh
44c44
< odd="$(find -H "$dir" ! -type f ! -type d -print -quit)"
---
> odd="$(cd "$dir" && find . ! -type f ! -type d -print -quit)"
[exit 1]
$ diff /tmp/m3-36-r2/final/upload_network.sh /tmp/m3-36-r2/broken/D-without-line64.sh
64d63
< expected+=("$source_rel")
[exit 1]
```

**Copy A, line 44 without `-H`**, against the case whose version folder is a symlink to a valid bundle. `1 failed`: the script refuses the bundle and names the version folder.

```
$ cp /tmp/m3-36-r2/broken/A-line44-without-H.sh sim/tools/upload_network.sh
[exit 0]
$ sha256sum sim/tools/upload_network.sh sim/tests/unit/net/test_upload_network.py
9003385b6d7a0f153a85fbb78276804b8e24a4ebbc02396bc9baa8c684566723  sim/tools/upload_network.sh
358d3555d79c38bde916d1e9c53cb2e745c19c234ae9ecea1f0c47a0226d0fb8  sim/tests/unit/net/test_upload_network.py
[exit 0]
$ bash sim/tools/host_checks.sh "sim/tests/unit/net/test_upload_network.py::test_a_version_folder_that_is_a_symlink_to_a_real_bundle_is_uploaded" -vv

All checks passed!
============================= test session starts ==============================
platform linux -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0 -- /usr/local/bin/python3.12
cachedir: .pytest_cache
rootdir: /w/sim
configfile: pyproject.toml
collecting ... collected 1 item

sim/tests/unit/net/test_upload_network.py::test_a_version_folder_that_is_a_symlink_to_a_real_bundle_is_uploaded FAILED [100%]

=================================== FAILURES ===================================
_____ test_a_version_folder_that_is_a_symlink_to_a_real_bundle_is_uploaded _____

tmp_path = PosixPath('/tmp/pytest-of-root/pytest-0/test_a_version_folder_that_is_0')
store = (PosixPath('/tmp/pytest-of-root/pytest-0/test_a_version_folder_that_is_0/store'), PosixPath('/tmp/pytest-of-root/pytest-0/test_a_version_folder_that_is_0/store/inputs/net/fixture/v1'))

    def test_a_version_folder_that_is_a_symlink_to_a_real_bundle_is_uploaded(tmp_path, store):
        # <store>/inputs/net/fixture/v1 is itself a symlink to a real folder, outside the store, that holds a valid
        # bundle. The file-type check follows that one link (find -H) and none inside it. Without -H, find reports the
        # version folder itself as a symlink and a valid bundle is refused.
        root, d = store
        real = tmp_path / "elsewhere" / "v1"
        real.parent.mkdir()
        d.rename(real)
        d.symlink_to(real, target_is_directory=True)
        assert d.is_symlink() and (d / "manifest.json").is_file()
        out, calls = run(tmp_path, root, _sha(d / "net.net.xml.gz"))
>       _assert_uploaded_whole(out, calls, [*HASHED, "source/region.osm.pbf"])

sim/tests/unit/net/test_upload_network.py:277: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

out = CompletedProcess(args=['bash', '/w/sim/tools/upload_network.sh', 'dev', '/tmp/pytest-of-root/pytest-0/test_a_version_f...r_that_is_0/store/inputs/net/fixture/v1 is a symlink or a special file; a bundle holds plain files and folders only\n')
calls = []
rels = ['net.net.xml.gz', 'sites/s1/gates.json', 'region.geojson', 'build.json', 'checks.json', 'ATTRIBUTION.txt', ...]

    def _assert_uploaded_whole(out, calls, rels):
        """Exit 0, and one conditional put per file in `rels`, in any order, then the manifest's, last."""
>       assert out.returncode == 0, (out.stdout, out.stderr)
E       AssertionError: ('', 'refusing: /tmp/pytest-of-root/pytest-0/test_a_version_folder_that_is_0/store/inputs/net/fixture/v1 is a symlink or a special file; a bundle holds plain files and folders only
E         ')
E       assert 1 == 0
E        +  where 1 = CompletedProcess(args=['bash', '/w/sim/tools/upload_network.sh', 'dev', '/tmp/pytest-of-root/pytest-0/test_a_version_folder_that_is_0/store', 'fixture', 'v1', 'cc74ad5652ab9bd655f048daf2754d067c6f07472cbdf0a58827cbb5799db949'], returncode=1, stdout='', stderr='refusing: /tmp/pytest-of-root/pytest-0/test_a_version_folder_that_is_0/store/inputs/net/fixture/v1 is a symlink or a special file; a bundle holds plain files and folders only\n').returncode

sim/tests/unit/net/test_upload_network.py:259: AssertionError
=========================== short test summary info ============================
FAILED sim/tests/unit/net/test_upload_network.py::test_a_version_folder_that_is_a_symlink_to_a_real_bundle_is_uploaded
============================== 1 failed in 0.04s ===============================
[exit 1]
$ cp /tmp/m3-36-r2/final/upload_network.sh sim/tools/upload_network.sh
[exit 0]
$ sha256sum sim/tools/upload_network.sh
fc943fee6766b8d334a8e360376a857d7d7e3a0244b68b3e07033d098ef23d73  sim/tools/upload_network.sh
[exit 0]
```

**Copy B, the script of `origin/main`**, against the case with a FIFO in place of the net file. The script does not answer. Where it stands is read from the script, not shown by the output: its line 41 hashes the net file with no file-type test, and it is the first line that opens that file. The case ends by the 60-second timeout of the test's `run`, with `subprocess.TimeoutExpired`: `1 failed in 60.11s`. It does not hang.

```
$ cp /tmp/m3-36-r2/broken/B-origin-main.sh sim/tools/upload_network.sh
[exit 0]
$ sha256sum sim/tools/upload_network.sh sim/tests/unit/net/test_upload_network.py
f6f5f9e4d4d628074d5352bc4773d16001b02f0545dc97985704feef6242575c  sim/tools/upload_network.sh
358d3555d79c38bde916d1e9c53cb2e745c19c234ae9ecea1f0c47a0226d0fb8  sim/tests/unit/net/test_upload_network.py
[exit 0]
$ bash sim/tools/host_checks.sh "sim/tests/unit/net/test_upload_network.py::test_a_fifo_in_place_of_the_net_file_is_refused_before_it_is_read" -vv

All checks passed!
============================= test session starts ==============================
platform linux -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0 -- /usr/local/bin/python3.12
cachedir: .pytest_cache
rootdir: /w/sim
configfile: pyproject.toml
collecting ... collected 1 item

sim/tests/unit/net/test_upload_network.py::test_a_fifo_in_place_of_the_net_file_is_refused_before_it_is_read FAILED [100%]

=================================== FAILURES ===================================
______ test_a_fifo_in_place_of_the_net_file_is_refused_before_it_is_read _______

tmp_path = PosixPath('/tmp/pytest-of-root/pytest-0/test_a_fifo_in_place_of_the_ne0')
store = (PosixPath('/tmp/pytest-of-root/pytest-0/test_a_fifo_in_place_of_the_ne0/store'), PosixPath('/tmp/pytest-of-root/pytest-0/test_a_fifo_in_place_of_the_ne0/store/inputs/net/fixture/v1'))

    def test_a_fifo_in_place_of_the_net_file_is_refused_before_it_is_read(tmp_path, store):
        # The file-type check has to come before the net file is hashed: that hash is the script's first read with no
        # file-type test of its own, and reading a FIFO that nothing writes to blocks. A script that hashes first does
        # not answer, and this case then ends by run()'s timeout. The hash is taken before the swap: hashing the FIFO
        # here would block the test as well.
        root, d = store
        net_sha = _sha(d / "net.net.xml.gz")
        (d / "net.net.xml.gz").unlink()
        os.mkfifo(d / "net.net.xml.gz")
>       out, calls = run(tmp_path, root, net_sha)
                     ^^^^^^^^^^^^^^^^^^^^^^^^^^^^

sim/tests/unit/net/test_upload_network.py:289: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
sim/tests/unit/net/test_upload_network.py:95: in run
    out = subprocess.run(["bash", str(SCRIPT), "dev", str(store_root), "fixture", "v1", net_sha],
/usr/local/lib/python3.12/subprocess.py:550: in run
    stdout, stderr = process.communicate(input, timeout=timeout)
                     ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.12/subprocess.py:1209: in communicate
    stdout, stderr = self._communicate(input, endtime, timeout)
                     ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
/usr/local/lib/python3.12/subprocess.py:2116: in _communicate
    self._check_timeout(endtime, orig_timeout, stdout, stderr)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <Popen: returncode: -9 args: ['bash', '/w/sim/tools/upload_network.sh', 'dev...>
endtime = 644164.168355326, orig_timeout = 60, stdout_seq = [], stderr_seq = []
skip_check_and_raise = False

    def _check_timeout(self, endtime, orig_timeout, stdout_seq, stderr_seq,
                       skip_check_and_raise=False):
        """Convenience for checking if a timeout has expired."""
        if endtime is None:
            return
        if skip_check_and_raise or _time() > endtime:
>           raise TimeoutExpired(
                    self.args, orig_timeout,
                    output=b''.join(stdout_seq) if stdout_seq else None,
                    stderr=b''.join(stderr_seq) if stderr_seq else None)
E           subprocess.TimeoutExpired: Command '['bash', '/w/sim/tools/upload_network.sh', 'dev', '/tmp/pytest-of-root/pytest-0/test_a_fifo_in_place_of_the_ne0/store', 'fixture', 'v1', 'cc74ad5652ab9bd655f048daf2754d067c6f07472cbdf0a58827cbb5799db949']' timed out after 60 seconds

/usr/local/lib/python3.12/subprocess.py:1253: TimeoutExpired
=========================== short test summary info ============================
FAILED sim/tests/unit/net/test_upload_network.py::test_a_fifo_in_place_of_the_net_file_is_refused_before_it_is_read
========================= 1 failed in 60.11s (0:01:00) =========================
[exit 1]
$ cp /tmp/m3-36-r2/final/upload_network.sh sim/tools/upload_network.sh
[exit 0]
$ sha256sum sim/tools/upload_network.sh
fc943fee6766b8d334a8e360376a857d7d7e3a0244b68b3e07033d098ef23d73  sim/tools/upload_network.sh
[exit 0]
```

**Copy C, line 44 in its first form** (`cd` inside the substitution), against the valid bundle under an exported `CDPATH`. `1 failed`: the script refuses the bundle and names the bundle folder.

```
$ cp /tmp/m3-36-r2/broken/C-line44-first-form.sh sim/tools/upload_network.sh
[exit 0]
$ sha256sum sim/tools/upload_network.sh sim/tests/unit/net/test_upload_network.py
ce914ab839e03da3fd2ac37fbe7181e94d567cd8ee64ada518df7cc16fd168cd  sim/tools/upload_network.sh
358d3555d79c38bde916d1e9c53cb2e745c19c234ae9ecea1f0c47a0226d0fb8  sim/tests/unit/net/test_upload_network.py
[exit 0]
$ bash sim/tools/host_checks.sh "sim/tests/unit/net/test_upload_network.py::test_an_exported_cdpath_and_a_relative_store_do_not_stop_a_valid_bundle" -vv

All checks passed!
============================= test session starts ==============================
platform linux -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0 -- /usr/local/bin/python3.12
cachedir: .pytest_cache
rootdir: /w/sim
configfile: pyproject.toml
collecting ... collected 1 item

sim/tests/unit/net/test_upload_network.py::test_an_exported_cdpath_and_a_relative_store_do_not_stop_a_valid_bundle FAILED [100%]

=================================== FAILURES ===================================
___ test_an_exported_cdpath_and_a_relative_store_do_not_stop_a_valid_bundle ____

tmp_path = PosixPath('/tmp/pytest-of-root/pytest-0/test_an_exported_cdpath_and_a_0')
store = (PosixPath('/tmp/pytest-of-root/pytest-0/test_an_exported_cdpath_and_a_0/store'), PosixPath('/tmp/pytest-of-root/pytest-0/test_an_exported_cdpath_and_a_0/store/inputs/net/fixture/v1'))
monkeypatch = <_pytest.monkeypatch.MonkeyPatch object at 0x7a40850d4230>

    def test_an_exported_cdpath_and_a_relative_store_do_not_stop_a_valid_bundle(tmp_path, store, monkeypatch):
        # The refusal under CDPATH (test_an_exported_cdpath_and_a_relative_store_do_not_change_the_refusal) ends at the
        # file-type check, before the script's only `cd`. Here the bundle is valid, so the whole script runs with CDPATH
        # exported and a relative <store>: a check that captured the folder `cd` prints would refuse this bundle.
        _, d = store
        monkeypatch.chdir(tmp_path)
        monkeypatch.setenv("CDPATH", ".")
        out, calls = run(tmp_path, Path("store"), _sha(d / "net.net.xml.gz"))
>       _assert_uploaded_whole(out, calls, [*HASHED, "source/region.osm.pbf"])

/w/sim/tests/unit/net/test_upload_network.py:304: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

out = CompletedProcess(args=['bash', '/w/sim/tools/upload_network.sh', 'dev', 'store', 'fixture', 'v1', 'cc74ad5652ab9bd655f...ath_and_a_0/store/inputs/net/fixture/v1 is a symlink or a special file; a bundle holds plain files and folders only\n')
calls = []
rels = ['net.net.xml.gz', 'sites/s1/gates.json', 'region.geojson', 'build.json', 'checks.json', 'ATTRIBUTION.txt', ...]

    def _assert_uploaded_whole(out, calls, rels):
        """Exit 0, and one conditional put per file in `rels`, in any order, then the manifest's, last."""
>       assert out.returncode == 0, (out.stdout, out.stderr)
E       AssertionError: ('', 'refusing: /tmp/pytest-of-root/pytest-0/test_an_exported_cdpath_and_a_0/store/inputs/net/fixture/v1 is a symlink or a special file; a bundle holds plain files and folders only
E         ')
E       assert 1 == 0
E        +  where 1 = CompletedProcess(args=['bash', '/w/sim/tools/upload_network.sh', 'dev', 'store', 'fixture', 'v1', 'cc74ad5652ab9bd655f048daf2754d067c6f07472cbdf0a58827cbb5799db949'], returncode=1, stdout='', stderr='refusing: /tmp/pytest-of-root/pytest-0/test_an_exported_cdpath_and_a_0/store/inputs/net/fixture/v1 is a symlink or a special file; a bundle holds plain files and folders only\n').returncode

/w/sim/tests/unit/net/test_upload_network.py:259: AssertionError
=========================== short test summary info ============================
FAILED sim/tests/unit/net/test_upload_network.py::test_an_exported_cdpath_and_a_relative_store_do_not_stop_a_valid_bundle
============================== 1 failed in 0.04s ===============================
[exit 1]
$ cp /tmp/m3-36-r2/final/upload_network.sh sim/tools/upload_network.sh
[exit 0]
$ sha256sum sim/tools/upload_network.sh
fc943fee6766b8d334a8e360376a857d7d7e3a0244b68b3e07033d098ef23d73  sim/tools/upload_network.sh
[exit 0]
```

**Copy D, the script without line 64** (`expected+=("$source_rel")`), against the case on bundles that `write_bundle` wrote. The review finding named no copy for this case. This one was chosen because it is one line that makes the script wrong for exactly what the case builds: a bundle whose extract the manifest does not list. `3 failed`, each with `source/region.osm.pbf is in the bundle folder but neither the manifest nor build.json lists it`. Line 64 is older than the ticket, and that refusal comes from the older check at line 71: copy D shows that the case can fail, not that it needs this ticket's fix.

```
$ cp /tmp/m3-36-r2/broken/D-without-line64.sh sim/tools/upload_network.sh
[exit 0]
$ sha256sum sim/tools/upload_network.sh sim/tests/unit/net/test_upload_network.py
f91622544493dbf400c7db26106dd188c09afdf1d0d493ccfbf8a43410b0b7dd  sim/tools/upload_network.sh
358d3555d79c38bde916d1e9c53cb2e745c19c234ae9ecea1f0c47a0226d0fb8  sim/tests/unit/net/test_upload_network.py
[exit 0]
$ bash sim/tools/host_checks.sh "sim/tests/unit/net/test_upload_network.py::test_a_bundle_that_write_bundle_wrote_is_uploaded_whole" -vv

All checks passed!
============================= test session starts ==============================
platform linux -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0 -- /usr/local/bin/python3.12
cachedir: .pytest_cache
rootdir: /w/sim
configfile: pyproject.toml
collecting ... collected 3 items

sim/tests/unit/net/test_upload_network.py::test_a_bundle_that_write_bundle_wrote_is_uploaded_whole[no-site] FAILED [ 33%]
sim/tests/unit/net/test_upload_network.py::test_a_bundle_that_write_bundle_wrote_is_uploaded_whole[one-site] FAILED [ 66%]
sim/tests/unit/net/test_upload_network.py::test_a_bundle_that_write_bundle_wrote_is_uploaded_whole[three-sites] FAILED [100%]

=================================== FAILURES ===================================
_______ test_a_bundle_that_write_bundle_wrote_is_uploaded_whole[no-site] _______

tmp_path = PosixPath('/tmp/pytest-of-root/pytest-0/test_a_bundle_that_write_bundl0')
sites = []

    @pytest.mark.parametrize(
        "sites",
        [
            pytest.param([], id="no-site"),
            pytest.param(["site01"], id="one-site"),
            pytest.param(["site01", "site02", "site03"], id="three-sites"),
        ],
    )
    def test_a_bundle_that_write_bundle_wrote_is_uploaded_whole(tmp_path, sites):
        # Every case above builds its bundle by hand, with one site. This one runs the script on what simkit's
        # write_bundle writes (a stand-in network file; no SUMO): the manifest hashes one gates.json per site and never
        # the source extract. The script adds source/region.osm.pbf to its expected names itself and reads only its hash
        # from build.json. A count that left the extract out, or took a fixed number of sites, would refuse a real bundle.
        from simkit.models import GateApproach
        from simkit.net import bundle
    
        net = tmp_path / "net.net.xml"
        net.write_text('<?xml version="1.0" encoding="UTF-8"?>\n<net lefthand="true"/>\n', encoding="utf-8")
        src = tmp_path / "region.osm.pbf"
        src.write_bytes(b"clipped extract")
        approach = GateApproach(id="west.a1", gate="west", lanes=["a_0", "b_0"], pos=10.0, end_pos=90.0)
        root = tmp_path / "store"
        d = bundle.write_bundle(root, bundle.BundleInputs(
            region="fixture", version="v1", net_plain=net, netconvert_version="1.28.0", geo_referenced=True,
            gates={s: [approach] for s in sites}, build={"region": "fixture"}, checks={"all_passed": True},
            region_geojson={"type": "FeatureCollection", "features": []}, source_extract=src,
        ))
        assert d == root / PREFIX
        out, calls = run(tmp_path, root, _sha(d / "net.net.xml.gz"))
>       _assert_uploaded_whole(out, calls, ["net.net.xml.gz", *(f"sites/{s}/gates.json" for s in sites), "region.geojson",
                                            "build.json", "checks.json", "ATTRIBUTION.txt", "source/region.osm.pbf"])

sim/tests/unit/net/test_upload_network.py:336: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

out = CompletedProcess(args=['bash', '/w/sim/tools/upload_network.sh', 'dev', '/tmp/pytest-of-root/pytest-0/test_a_bundle_th...', stderr='refusing: source/region.osm.pbf is in the bundle folder but neither the manifest nor build.json lists it\n')
calls = []
rels = ['net.net.xml.gz', 'region.geojson', 'build.json', 'checks.json', 'ATTRIBUTION.txt', 'source/region.osm.pbf']

    def _assert_uploaded_whole(out, calls, rels):
        """Exit 0, and one conditional put per file in `rels`, in any order, then the manifest's, last."""
>       assert out.returncode == 0, (out.stdout, out.stderr)
E       AssertionError: ('', 'refusing: source/region.osm.pbf is in the bundle folder but neither the manifest nor build.json lists it
E         ')
E       assert 1 == 0
E        +  where 1 = CompletedProcess(args=['bash', '/w/sim/tools/upload_network.sh', 'dev', '/tmp/pytest-of-root/pytest-0/test_a_bundle_that_write_bundl0/store', 'fixture', 'v1', '7c78c01edb825c4293e2b0d71101b0492b531a8331e738bf2cad7b16cbf990da'], returncode=1, stdout='', stderr='refusing: source/region.osm.pbf is in the bundle folder but neither the manifest nor build.json lists it\n').returncode

sim/tests/unit/net/test_upload_network.py:259: AssertionError
______ test_a_bundle_that_write_bundle_wrote_is_uploaded_whole[one-site] _______

tmp_path = PosixPath('/tmp/pytest-of-root/pytest-0/test_a_bundle_that_write_bundl1')
sites = ['site01']

    @pytest.mark.parametrize(
        "sites",
        [
            pytest.param([], id="no-site"),
            pytest.param(["site01"], id="one-site"),
            pytest.param(["site01", "site02", "site03"], id="three-sites"),
        ],
    )
    def test_a_bundle_that_write_bundle_wrote_is_uploaded_whole(tmp_path, sites):
        # Every case above builds its bundle by hand, with one site. This one runs the script on what simkit's
        # write_bundle writes (a stand-in network file; no SUMO): the manifest hashes one gates.json per site and never
        # the source extract. The script adds source/region.osm.pbf to its expected names itself and reads only its hash
        # from build.json. A count that left the extract out, or took a fixed number of sites, would refuse a real bundle.
        from simkit.models import GateApproach
        from simkit.net import bundle
    
        net = tmp_path / "net.net.xml"
        net.write_text('<?xml version="1.0" encoding="UTF-8"?>\n<net lefthand="true"/>\n', encoding="utf-8")
        src = tmp_path / "region.osm.pbf"
        src.write_bytes(b"clipped extract")
        approach = GateApproach(id="west.a1", gate="west", lanes=["a_0", "b_0"], pos=10.0, end_pos=90.0)
        root = tmp_path / "store"
        d = bundle.write_bundle(root, bundle.BundleInputs(
            region="fixture", version="v1", net_plain=net, netconvert_version="1.28.0", geo_referenced=True,
            gates={s: [approach] for s in sites}, build={"region": "fixture"}, checks={"all_passed": True},
            region_geojson={"type": "FeatureCollection", "features": []}, source_extract=src,
        ))
        assert d == root / PREFIX
        out, calls = run(tmp_path, root, _sha(d / "net.net.xml.gz"))
>       _assert_uploaded_whole(out, calls, ["net.net.xml.gz", *(f"sites/{s}/gates.json" for s in sites), "region.geojson",
                                            "build.json", "checks.json", "ATTRIBUTION.txt", "source/region.osm.pbf"])

sim/tests/unit/net/test_upload_network.py:336: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

out = CompletedProcess(args=['bash', '/w/sim/tools/upload_network.sh', 'dev', '/tmp/pytest-of-root/pytest-0/test_a_bundle_th...', stderr='refusing: source/region.osm.pbf is in the bundle folder but neither the manifest nor build.json lists it\n')
calls = []
rels = ['net.net.xml.gz', 'sites/site01/gates.json', 'region.geojson', 'build.json', 'checks.json', 'ATTRIBUTION.txt', ...]

    def _assert_uploaded_whole(out, calls, rels):
        """Exit 0, and one conditional put per file in `rels`, in any order, then the manifest's, last."""
>       assert out.returncode == 0, (out.stdout, out.stderr)
E       AssertionError: ('', 'refusing: source/region.osm.pbf is in the bundle folder but neither the manifest nor build.json lists it
E         ')
E       assert 1 == 0
E        +  where 1 = CompletedProcess(args=['bash', '/w/sim/tools/upload_network.sh', 'dev', '/tmp/pytest-of-root/pytest-0/test_a_bundle_that_write_bundl1/store', 'fixture', 'v1', '7c78c01edb825c4293e2b0d71101b0492b531a8331e738bf2cad7b16cbf990da'], returncode=1, stdout='', stderr='refusing: source/region.osm.pbf is in the bundle folder but neither the manifest nor build.json lists it\n').returncode

sim/tests/unit/net/test_upload_network.py:259: AssertionError
_____ test_a_bundle_that_write_bundle_wrote_is_uploaded_whole[three-sites] _____

tmp_path = PosixPath('/tmp/pytest-of-root/pytest-0/test_a_bundle_that_write_bundl2')
sites = ['site01', 'site02', 'site03']

    @pytest.mark.parametrize(
        "sites",
        [
            pytest.param([], id="no-site"),
            pytest.param(["site01"], id="one-site"),
            pytest.param(["site01", "site02", "site03"], id="three-sites"),
        ],
    )
    def test_a_bundle_that_write_bundle_wrote_is_uploaded_whole(tmp_path, sites):
        # Every case above builds its bundle by hand, with one site. This one runs the script on what simkit's
        # write_bundle writes (a stand-in network file; no SUMO): the manifest hashes one gates.json per site and never
        # the source extract. The script adds source/region.osm.pbf to its expected names itself and reads only its hash
        # from build.json. A count that left the extract out, or took a fixed number of sites, would refuse a real bundle.
        from simkit.models import GateApproach
        from simkit.net import bundle
    
        net = tmp_path / "net.net.xml"
        net.write_text('<?xml version="1.0" encoding="UTF-8"?>\n<net lefthand="true"/>\n', encoding="utf-8")
        src = tmp_path / "region.osm.pbf"
        src.write_bytes(b"clipped extract")
        approach = GateApproach(id="west.a1", gate="west", lanes=["a_0", "b_0"], pos=10.0, end_pos=90.0)
        root = tmp_path / "store"
        d = bundle.write_bundle(root, bundle.BundleInputs(
            region="fixture", version="v1", net_plain=net, netconvert_version="1.28.0", geo_referenced=True,
            gates={s: [approach] for s in sites}, build={"region": "fixture"}, checks={"all_passed": True},
            region_geojson={"type": "FeatureCollection", "features": []}, source_extract=src,
        ))
        assert d == root / PREFIX
        out, calls = run(tmp_path, root, _sha(d / "net.net.xml.gz"))
>       _assert_uploaded_whole(out, calls, ["net.net.xml.gz", *(f"sites/{s}/gates.json" for s in sites), "region.geojson",
                                            "build.json", "checks.json", "ATTRIBUTION.txt", "source/region.osm.pbf"])

sim/tests/unit/net/test_upload_network.py:336: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

out = CompletedProcess(args=['bash', '/w/sim/tools/upload_network.sh', 'dev', '/tmp/pytest-of-root/pytest-0/test_a_bundle_th...', stderr='refusing: source/region.osm.pbf is in the bundle folder but neither the manifest nor build.json lists it\n')
calls = []
rels = ['net.net.xml.gz', 'sites/site01/gates.json', 'sites/site02/gates.json', 'sites/site03/gates.json', 'region.geojson', 'build.json', ...]

    def _assert_uploaded_whole(out, calls, rels):
        """Exit 0, and one conditional put per file in `rels`, in any order, then the manifest's, last."""
>       assert out.returncode == 0, (out.stdout, out.stderr)
E       AssertionError: ('', 'refusing: source/region.osm.pbf is in the bundle folder but neither the manifest nor build.json lists it
E         ')
E       assert 1 == 0
E        +  where 1 = CompletedProcess(args=['bash', '/w/sim/tools/upload_network.sh', 'dev', '/tmp/pytest-of-root/pytest-0/test_a_bundle_that_write_bundl2/store', 'fixture', 'v1', '7c78c01edb825c4293e2b0d71101b0492b531a8331e738bf2cad7b16cbf990da'], returncode=1, stdout='', stderr='refusing: source/region.osm.pbf is in the bundle folder but neither the manifest nor build.json lists it\n').returncode

sim/tests/unit/net/test_upload_network.py:259: AssertionError
=========================== short test summary info ============================
FAILED sim/tests/unit/net/test_upload_network.py::test_a_bundle_that_write_bundle_wrote_is_uploaded_whole[no-site]
FAILED sim/tests/unit/net/test_upload_network.py::test_a_bundle_that_write_bundle_wrote_is_uploaded_whole[one-site]
FAILED sim/tests/unit/net/test_upload_network.py::test_a_bundle_that_write_bundle_wrote_is_uploaded_whole[three-sites]
============================== 3 failed in 0.16s ===============================
[exit 1]
$ cp /tmp/m3-36-r2/final/upload_network.sh sim/tools/upload_network.sh
[exit 0]
$ sha256sum sim/tools/upload_network.sh
fc943fee6766b8d334a8e360376a857d7d7e3a0244b68b3e07033d098ef23d73  sim/tools/upload_network.sh
[exit 0]
```

**The final script, restored.** After each copy the script's SHA-256 is `fc943fee...3d73` again, as the four blocks above show. On it, all 26 cases of the test file pass: the 11 from before the ticket, round 1's 9 and round 2's 6.

```
$ sha256sum sim/tools/upload_network.sh sim/tests/unit/net/test_upload_network.py
fc943fee6766b8d334a8e360376a857d7d7e3a0244b68b3e07033d098ef23d73  sim/tools/upload_network.sh
358d3555d79c38bde916d1e9c53cb2e745c19c234ae9ecea1f0c47a0226d0fb8  sim/tests/unit/net/test_upload_network.py
[exit 0]
$ bash sim/tools/host_checks.sh sim/tests/unit/net/test_upload_network.py -vv

All checks passed!
============================= test session starts ==============================
platform linux -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0 -- /usr/local/bin/python3.12
cachedir: .pytest_cache
rootdir: /w/sim
configfile: pyproject.toml
collecting ... collected 26 items

sim/tests/unit/net/test_upload_network.py::test_uploads_every_file_with_the_manifest_last PASSED [  3%]
sim/tests/unit/net/test_upload_network.py::test_a_rerun_skips_keys_that_hold_the_same_bytes PASSED [  7%]
sim/tests/unit/net/test_upload_network.py::test_a_key_with_other_bytes_stops_the_upload PASSED [ 11%]
sim/tests/unit/net/test_upload_network.py::test_a_different_net_hash_stops_before_any_aws_call PASSED [ 15%]
sim/tests/unit/net/test_upload_network.py::test_a_bundle_that_is_not_intact_stops_before_any_aws_call[<lambda>-checks.json does not match] PASSED [ 19%]
sim/tests/unit/net/test_upload_network.py::test_a_bundle_that_is_not_intact_stops_before_any_aws_call[<lambda>-does not match build.json] PASSED [ 23%]
sim/tests/unit/net/test_upload_network.py::test_a_bundle_that_is_not_intact_stops_before_any_aws_call[<lambda>-stray.txt is in the bundle folder] PASSED [ 26%]
sim/tests/unit/net/test_upload_network.py::test_a_bundle_that_is_not_intact_stops_before_any_aws_call[<lambda>-another version] PASSED [ 30%]
sim/tests/unit/net/test_upload_network.py::test_an_existing_version_stops_before_any_upload PASSED [ 34%]
sim/tests/unit/net/test_upload_network.py::test_a_403_is_not_taken_as_absent PASSED [ 38%]
sim/tests/unit/net/test_upload_network.py::test_header_says_agents_never_run_it PASSED [ 42%]
sim/tests/unit/net/test_upload_network.py::test_an_entry_that_is_not_a_plain_file_or_folder_stops_before_any_aws_call[listed-file-is-a-symlink] PASSED [ 46%]
sim/tests/unit/net/test_upload_network.py::test_an_entry_that_is_not_a_plain_file_or_folder_stops_before_any_aws_call[listed-nested-file-is-a-symlink] PASSED [ 50%]
sim/tests/unit/net/test_upload_network.py::test_an_entry_that_is_not_a_plain_file_or_folder_stops_before_any_aws_call[source-extract-is-a-symlink] PASSED [ 53%]
sim/tests/unit/net/test_upload_network.py::test_an_entry_that_is_not_a_plain_file_or_folder_stops_before_any_aws_call[unlisted-symlink-to-a-file] PASSED [ 57%]
sim/tests/unit/net/test_upload_network.py::test_an_entry_that_is_not_a_plain_file_or_folder_stops_before_any_aws_call[unlisted-dangling-symlink] PASSED [ 61%]
sim/tests/unit/net/test_upload_network.py::test_an_entry_that_is_not_a_plain_file_or_folder_stops_before_any_aws_call[folder-is-a-symlink] PASSED [ 65%]
sim/tests/unit/net/test_upload_network.py::test_an_entry_that_is_not_a_plain_file_or_folder_stops_before_any_aws_call[fifo] PASSED [ 69%]
sim/tests/unit/net/test_upload_network.py::test_a_listed_file_that_the_folder_does_not_hold_stops_before_any_aws_call PASSED [ 73%]
sim/tests/unit/net/test_upload_network.py::test_an_exported_cdpath_and_a_relative_store_do_not_change_the_refusal PASSED [ 76%]
sim/tests/unit/net/test_upload_network.py::test_a_version_folder_that_is_a_symlink_to_a_real_bundle_is_uploaded PASSED [ 80%]
sim/tests/unit/net/test_upload_network.py::test_a_fifo_in_place_of_the_net_file_is_refused_before_it_is_read PASSED [ 84%]
sim/tests/unit/net/test_upload_network.py::test_an_exported_cdpath_and_a_relative_store_do_not_stop_a_valid_bundle PASSED [ 88%]
sim/tests/unit/net/test_upload_network.py::test_a_bundle_that_write_bundle_wrote_is_uploaded_whole[no-site] PASSED [ 92%]
sim/tests/unit/net/test_upload_network.py::test_a_bundle_that_write_bundle_wrote_is_uploaded_whole[one-site] PASSED [ 96%]
sim/tests/unit/net/test_upload_network.py::test_a_bundle_that_write_bundle_wrote_is_uploaded_whole[three-sites] PASSED [100%]

============================== 26 passed in 0.90s ==============================
[exit 0]
```

CI's host step on the same two files, as kiro-fix-lead ran it: `837 passed, 49 deselected`. Round 1 gave 831; the six more are round 2's cases.

```
$ bash sim/tools/host_checks.sh

All checks passed!
........................................................................ [  8%]
........................................................................ [ 17%]
........................................................................ [ 25%]
........................................................................ [ 34%]
........................................................................ [ 43%]
........................................................................ [ 51%]
........................................................................ [ 60%]
........................................................................ [ 68%]
........................................................................ [ 77%]
........................................................................ [ 86%]
........................................................................ [ 94%]
.............................................                            [100%]
837 passed, 49 deselected in 48.86s
[exit 0]
```

#### The final state (round 2)

kiro-orchestrator took this sub-block last, on the four files as they are left for the commit. Each command shown here ran from the worktree's root with its output sent to a file under `/tmp/m3-36-r2/fs/`, and `[exit $?]` was written after it: to the same file, or, for the two `head` commands, whose output is the file that each names, to a file of its own. A script, `/tmp/m3-36-r2/assemble_final.py`, puts those files and this text together, so no output is retyped. pip's two `[notice]` lines are removed where pip printed them, and nothing else is edited.

```
$ git rev-parse HEAD
a3617e0278987f3e59c5957a15f1d83e162f94bf
[exit 0]
$ date -u
Wed Dec  9 13:52:24 UTC 2026
[exit 0]
```

The script and the test file before the runs below. Verification 6 gives the same two hashes after them.

```
$ sha256sum sim/tools/upload_network.sh sim/tests/unit/net/test_upload_network.py
fc943fee6766b8d334a8e360376a857d7d7e3a0244b68b3e07033d098ef23d73  sim/tools/upload_network.sh
358d3555d79c38bde916d1e9c53cb2e745c19c234ae9ecea1f0c47a0226d0fb8  sim/tests/unit/net/test_upload_network.py
[exit 0]
```

**Against round 1's files.** `/tmp/m3-36-r1/` holds them (sub-block "The round 1 files, kept"). In the script three lines differ, and each begins with `#`: line 18 of the header, and the comment at lines 74 and 75. `diff` reports no other line, so lines 19 to 73 and 76 to 112 are round 1's.

```
$ diff /tmp/m3-36-r1/upload_network.sh sim/tools/upload_network.sh
18c18
< # Needs bash, the AWS CLI v2, and sha256sum and md5sum (or shasum and openssl).
---
> # Needs bash, the AWS CLI v2, a find with -H and -quit, and sha256sum and md5sum (or shasum and openssl).
74,75c74,75
< # Every file found is an expected one; the same number means every expected file was found, so the upload leaves
< # none out.
---
> # Every word of $files is an expected name, so the same number means none is missing and the upload leaves none out, but
> # only for names with no whitespace or glob character, as the build writes. Header point 1 has this limit and line 57's.
[exit 1]
```

The first 251 lines of the test file are round 1's, byte for byte: the last `diff` prints nothing.

```
$ head -n 251 /tmp/m3-36-r1/test_upload_network.py > /tmp/m3-36-r2/fs/head251.round1.py
[exit 0]
$ head -n 251 sim/tests/unit/net/test_upload_network.py > /tmp/m3-36-r2/fs/head251.final.py
[exit 0]
$ diff /tmp/m3-36-r2/fs/head251.round1.py /tmp/m3-36-r2/fs/head251.final.py
[exit 0]
```

**Verification 1.** `bash -n` accepts the script: no output, exit 0.

```
$ bash -n sim/tools/upload_network.sh
[exit 0]
```

**Verification 2.** The test file, with each case named: `26 passed`, exit 0. Ruff's `All checks passed!` comes first, because `host_checks.sh` runs `ruff check sim` before pytest. The first 20 cases are those of round 1; the last 6 are round 2's. 26 are collected and 26 pass: none is skipped or deselected.

```
$ bash sim/tools/host_checks.sh sim/tests/unit/net/test_upload_network.py -vv

All checks passed!
============================= test session starts ==============================
platform linux -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0 -- /usr/local/bin/python3.12
cachedir: .pytest_cache
rootdir: /w/sim
configfile: pyproject.toml
collecting ... collected 26 items

sim/tests/unit/net/test_upload_network.py::test_uploads_every_file_with_the_manifest_last PASSED [  3%]
sim/tests/unit/net/test_upload_network.py::test_a_rerun_skips_keys_that_hold_the_same_bytes PASSED [  7%]
sim/tests/unit/net/test_upload_network.py::test_a_key_with_other_bytes_stops_the_upload PASSED [ 11%]
sim/tests/unit/net/test_upload_network.py::test_a_different_net_hash_stops_before_any_aws_call PASSED [ 15%]
sim/tests/unit/net/test_upload_network.py::test_a_bundle_that_is_not_intact_stops_before_any_aws_call[<lambda>-checks.json does not match] PASSED [ 19%]
sim/tests/unit/net/test_upload_network.py::test_a_bundle_that_is_not_intact_stops_before_any_aws_call[<lambda>-does not match build.json] PASSED [ 23%]
sim/tests/unit/net/test_upload_network.py::test_a_bundle_that_is_not_intact_stops_before_any_aws_call[<lambda>-stray.txt is in the bundle folder] PASSED [ 26%]
sim/tests/unit/net/test_upload_network.py::test_a_bundle_that_is_not_intact_stops_before_any_aws_call[<lambda>-another version] PASSED [ 30%]
sim/tests/unit/net/test_upload_network.py::test_an_existing_version_stops_before_any_upload PASSED [ 34%]
sim/tests/unit/net/test_upload_network.py::test_a_403_is_not_taken_as_absent PASSED [ 38%]
sim/tests/unit/net/test_upload_network.py::test_header_says_agents_never_run_it PASSED [ 42%]
sim/tests/unit/net/test_upload_network.py::test_an_entry_that_is_not_a_plain_file_or_folder_stops_before_any_aws_call[listed-file-is-a-symlink] PASSED [ 46%]
sim/tests/unit/net/test_upload_network.py::test_an_entry_that_is_not_a_plain_file_or_folder_stops_before_any_aws_call[listed-nested-file-is-a-symlink] PASSED [ 50%]
sim/tests/unit/net/test_upload_network.py::test_an_entry_that_is_not_a_plain_file_or_folder_stops_before_any_aws_call[source-extract-is-a-symlink] PASSED [ 53%]
sim/tests/unit/net/test_upload_network.py::test_an_entry_that_is_not_a_plain_file_or_folder_stops_before_any_aws_call[unlisted-symlink-to-a-file] PASSED [ 57%]
sim/tests/unit/net/test_upload_network.py::test_an_entry_that_is_not_a_plain_file_or_folder_stops_before_any_aws_call[unlisted-dangling-symlink] PASSED [ 61%]
sim/tests/unit/net/test_upload_network.py::test_an_entry_that_is_not_a_plain_file_or_folder_stops_before_any_aws_call[folder-is-a-symlink] PASSED [ 65%]
sim/tests/unit/net/test_upload_network.py::test_an_entry_that_is_not_a_plain_file_or_folder_stops_before_any_aws_call[fifo] PASSED [ 69%]
sim/tests/unit/net/test_upload_network.py::test_a_listed_file_that_the_folder_does_not_hold_stops_before_any_aws_call PASSED [ 73%]
sim/tests/unit/net/test_upload_network.py::test_an_exported_cdpath_and_a_relative_store_do_not_change_the_refusal PASSED [ 76%]
sim/tests/unit/net/test_upload_network.py::test_a_version_folder_that_is_a_symlink_to_a_real_bundle_is_uploaded PASSED [ 80%]
sim/tests/unit/net/test_upload_network.py::test_a_fifo_in_place_of_the_net_file_is_refused_before_it_is_read PASSED [ 84%]
sim/tests/unit/net/test_upload_network.py::test_an_exported_cdpath_and_a_relative_store_do_not_stop_a_valid_bundle PASSED [ 88%]
sim/tests/unit/net/test_upload_network.py::test_a_bundle_that_write_bundle_wrote_is_uploaded_whole[no-site] PASSED [ 92%]
sim/tests/unit/net/test_upload_network.py::test_a_bundle_that_write_bundle_wrote_is_uploaded_whole[one-site] PASSED [ 96%]
sim/tests/unit/net/test_upload_network.py::test_a_bundle_that_write_bundle_wrote_is_uploaded_whole[three-sites] PASSED [100%]

============================== 26 passed in 1.08s ==============================
[exit 0]
```

**Verification 3.** CI's host step: `837 passed, 49 deselected`, exit 0. The 49 are the tests marked `golden`, which this step leaves out, as in round 1.

```
$ bash sim/tools/host_checks.sh

All checks passed!
........................................................................ [  8%]
........................................................................ [ 17%]
........................................................................ [ 25%]
........................................................................ [ 34%]
........................................................................ [ 43%]
........................................................................ [ 51%]
........................................................................ [ 60%]
........................................................................ [ 68%]
........................................................................ [ 77%]
........................................................................ [ 86%]
........................................................................ [ 94%]
.............................................                            [100%]
837 passed, 49 deselected in 52.18s
[exit 0]
```

**Verification 4.** The working tree: the same four files as after round 1, and no other.

```
$ git status --short --untracked-files=all
 M docs/50-implementations/m3-network-build.md
 M docs/60-evidence/m3-network-build.md
 M sim/tests/unit/net/test_upload_network.py
 M sim/tools/upload_network.sh
[exit 0]
```

**Verification 5.** `git diff --stat`. Its output counts this file's lines, this sub-block included. It was taken and pasted when the sub-block already had its final number of lines, and the command was run once more after verification 6 was pasted, to confirm that the pasted output holds. That last run is not shown.

```
$ git diff --stat
 docs/50-implementations/m3-network-build.md |  117 ++
 docs/60-evidence/m3-network-build.md        | 2335 +++++++++++++++++++++++++++
 sim/tests/unit/net/test_upload_network.py   |  164 ++
 sim/tools/upload_network.sh                 |   23 +-
 4 files changed, 2635 insertions(+), 4 deletions(-)
[exit 0]
```

**Verification 6.** The hashes of the four files. The first three lines are the final hashes of the script, the test file and docs/50. The fourth line cannot be this file's own final hash, because pasting the line changes the file. It is the hash of this file as it stood when the command ran: complete, with sixty-four zeros where the fourth line's sixty-four digits now stand. The zeros, and above them the three hashes from a run of the same command just before, which is not shown, were put in first; then the command ran, and its output is what is shown. The hash of this file as it is left for the commit is in the job's report.

```
$ sha256sum sim/tools/upload_network.sh sim/tests/unit/net/test_upload_network.py docs/50-implementations/m3-network-build.md docs/60-evidence/m3-network-build.md
fc943fee6766b8d334a8e360376a857d7d7e3a0244b68b3e07033d098ef23d73  sim/tools/upload_network.sh
358d3555d79c38bde916d1e9c53cb2e745c19c234ae9ecea1f0c47a0226d0fb8  sim/tests/unit/net/test_upload_network.py
966ecf32fc88e0e5674c917146c9718a7cc0eb71433796c82e832a0a441ee221  docs/50-implementations/m3-network-build.md
b8635e2cd94d4ad4f615f3854f207a5c1bb42184c21523ab14e669b5362f6ad7  docs/60-evidence/m3-network-build.md
[exit 0]
```
