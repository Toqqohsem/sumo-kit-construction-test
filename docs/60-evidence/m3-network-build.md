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
