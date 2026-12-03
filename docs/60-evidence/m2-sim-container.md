# M2 Simulation container: evidence (stage 60)

Real output of every task verification, in task order. Commands ran from the repository root on the build host described in docs/50 (Windows 11, Docker Desktop, Git Bash). Host-side Python checks ran in `python:3.12-slim` (same digest as the image base).

## Task 1: probe both base candidates

Command: `bash sim/tools/probe_image.sh a && bash sim/tools/probe_image.sh b`. Each candidate ran separately; registry pull progress lines are omitted.

### Candidate A (official image)

```
== candidate a
sumo_version: Eclipse SUMO sumo 1.28.0
python: Python 3.10.12
SUMO_HOME: /usr/share/sumo
netgenerate: ok
missing_libs: 0
trips: randomTrips.py
micro_xml: exit 0, warnings 2
          1 Warning: Ignoring argument 'length' for ENDetector 'eN' since argument 'lanes' was given.
          1 Warning: Missing argument 'endPos' for ENDetector 'eN'. Assuming detector end == lane end of lane 'ANAN_N'.
micro_parquet: exit 0, warnings 5
          3 Warning: Column based formats are still experimental. Autodetection only works for homogeneous output.
          1 Warning: Ignoring argument 'length' for ENDetector 'eN' since argument 'lanes' was given.
          1 Warning: Missing argument 'endPos' for ENDetector 'eN'. Assuming detector end == lane end of lane 'ANAN_N'.
meso: exit 0, warnings 0
== row counts (xml vs parquet)
tripinfo: xml=60 parquet=60 -> equal
  parquet columns=21 float types=['float']
  first columns: ['tripinfo_id', 'tripinfo_depart', 'tripinfo_departLane', 'tripinfo_departPos', 'tripinfo_departSpeed', 'tripinfo_departDelay']
edgedata: xml=48 parquet=48 -> equal
  parquet columns=25 float types=['float']
  first columns: ['interval_begin', 'interval_end', 'interval_id', 'interval_edge_id', 'interval_edge_sampledSeconds', 'interval_edge_traveltime']
e2: xml=2 parquet=2 -> equal
  parquet columns=26 float types=['double', 'float']
  first columns: ['interval_begin', 'interval_end', 'interval_id', 'interval_sampledSeconds', 'interval_nVehEntered', 'interval_nVehLeft']
stats_xml: inserted=60 loaded=60 waiting=0 teleports=0
== meso
vehroutes: vehicles=60 with one exit time per edge=60
stats_meso: inserted=60 teleports=0
compressed_size_bytes: 1606616859

real	13m55.583s
user	0m39.066s
sys	0m12.793s

```

### Candidate B (wheel on python:3.12-slim)

```
== candidate b
sumo_version: Eclipse SUMO sumo 1.28.0
python: Python 3.12.16
SUMO_HOME: /usr/local/lib/python3.12/site-packages/sumo
netgenerate: ok
missing_libs: 0
trips: randomTrips.py
micro_xml: exit 0, warnings 2
          1 Warning: Ignoring argument 'length' for ENDetector 'eN' since argument 'lanes' was given.
          1 Warning: Missing argument 'endPos' for ENDetector 'eN'. Assuming detector end == lane end of lane 'ANAN_N'.
micro_parquet: exit 0, warnings 5
          3 Warning: Column based formats are still experimental. Autodetection only works for homogeneous output.
          1 Warning: Ignoring argument 'length' for ENDetector 'eN' since argument 'lanes' was given.
          1 Warning: Missing argument 'endPos' for ENDetector 'eN'. Assuming detector end == lane end of lane 'ANAN_N'.
meso: exit 0, warnings 0
== row counts (xml vs parquet)
tripinfo: xml=60 parquet=60 -> equal
  parquet columns=21 float types=['float']
  first columns: ['tripinfo_id', 'tripinfo_depart', 'tripinfo_departLane', 'tripinfo_departPos', 'tripinfo_departSpeed', 'tripinfo_departDelay']
edgedata: xml=48 parquet=48 -> equal
  parquet columns=25 float types=['float']
  first columns: ['interval_begin', 'interval_end', 'interval_id', 'interval_edge_id', 'interval_edge_sampledSeconds', 'interval_edge_traveltime']
e2: xml=2 parquet=2 -> equal
  parquet columns=26 float types=['double', 'float']
  first columns: ['interval_begin', 'interval_end', 'interval_id', 'interval_sampledSeconds', 'interval_nVehEntered', 'interval_nVehLeft']
stats_xml: inserted=60 loaded=60 waiting=0 teleports=0
== meso
vehroutes: vehicles=60 with one exit time per edge=60
stats_meso: inserted=60 teleports=0
compressed_size_bytes: 286492760

```

Runtime library versions in candidate B (`dpkg-query` inside `simkit-probe:b`): libatomic1 14.2.0-19, libexpat1 2.9.0-1~deb13u1, libgl1 1.7.0-1+b2, libx11-6 2:1.8.12-1, libxext6 2:1.3.4-1+b3, libxrender1 1:0.9.12-1; Debian 13.8; eclipse-sumo 1.28.0, sumo-data 1.28.0.

## Task 2: package skeleton

Command: `bash sim/tools/host_checks.sh` (CI host steps in python:3.12-slim). At this point the suite also held the task 7 and 8 tests, written early; their own verification is under tasks 7 and 8.

```

All checks passed!
................................s........................                [100%]
56 passed, 1 skipped in 0.83s
```

## Task 3: Dockerfile on the chosen base

Command: `docker build -q -t simkit:dev sim && docker run --rm --network none simkit:dev sh -c 'sumo --version | head -1 && test -n "$SUMO_HOME" && python -c "import simkit, sumolib, pyarrow, pydantic, yaml, pytest; print(simkit.__version__)" && simkit --help' && docker save simkit:dev | gzip -c | wc -c`

```
sha256:d4f3e29c0be51c6d0b9f09ff519a47ba72045543e526e6c55d26ad2fe72f5e96
Eclipse SUMO sumo 1.28.0
0.1.0
usage: simkit [-h] [--version] {schema,variant-id} ...

Command line: `simkit run | assemble | schema | variant-id | version` (design
§4.1).

positional arguments:
  {schema,variant-id}
    schema             regenerate scenarios/schema/
    variant-id         read one variant JSON on stdin and print its id

options:
  -h, --help           show this help message and exit
  --version            show program's version number and exit
351399394
```

## Task 4: contracts

Command: `bash sim/tools/host_checks.sh sim/tests/unit/test_models.py sim/tests/unit/test_ids.py sim/tests/unit/test_schema_export.py` (run again after task 6 fixed the column lists, and after `simkit schema --out scenarios/schema`).

```

All checks passed!
.............................                                            [100%]
29 passed in 0.55s
```

## Task 5: golden bundles

Command: `docker build -q -t simkit:dev sim && docker run --rm --network none -v "$PWD/sim/tools:/t:ro" -v "$PWD/sim/tests/golden:/g:ro" simkit:dev python /t/check_bundles.py /g` (final run, after the bundles were rebuilt with schema declarations in task 6).

```
net: 2 file hashes match
w1: 1 file hashes match
w1: begin 79200.0 end 80100.0; loaded 113 inserted 113 running 8 waiting 0; teleports 0; collisions 0; warnings 0
w1-overload: 1 file hashes match
w1-overload: begin 79200.0 end 80100.0; loaded 722 inserted 128 running 124 waiting 594; teleports 4; collisions 0; warnings 8
```

## Task 6: options and semantics

Command: `docker build -q -t simkit:dev sim && docker run --rm --network none -v "$PWD/sim/tools:/t:ro" -v "$PWD/sim/tests/golden:/g:ro" simkit:dev sh -c 'sh /t/check_options.sh && python /t/confirm_semantics.py /g'` (exit 0)

```
sumo: Eclipse SUMO sumo 1.28.0
ok       --net-file (default: '')
ok       --route-files (default: '')
ok       --additional-files (default: '')
ok       --begin (default: '0')
ok       --end (default: '-1')
ok       --seed (default: '23423')
ok       --tripinfo-output (default: '')
ok       --tripinfo-output.write-unfinished (default: 'false')
ok       --statistic-output (default: '')
ok       --no-step-log (default: 'false')
ok       --lateral-resolution (default: '-1')
ok       --output.column-header (default: 'auto')
ok       --device.ssm.probability (default: '-1')
ok       --device.ssm.measures (default: '')
ok       --device.ssm.thresholds (default: '')
ok       --device.ssm.file (default: '')
ok       --mesosim (default: 'false')
ok       --meso-junction-control (default: 'false')
ok       --vehroute-output (default: '')
ok       --vehroute-output.exit-times (default: 'false')
ok       --time-to-teleport (default: '300')
ok       --precision (default: '2')
ok       --xml-validation (default: 'local')
ok       --collision.check-junctions (default: 'false')
ok       --threads (default: '1')
ok       --step-length (default: '1')
default  --seed = '23423' as designed
default  --time-to-teleport = '300' as designed
default  --precision = '2' as designed
default  --xml-validation = 'local' as designed
default  --output.column-header = 'auto' as designed
default  --tripinfo-output.write-unfinished = 'false' as designed
default  --no-step-log = 'false' as designed
default  --mesosim = 'false' as designed
default  --meso-junction-control = 'false' as designed
default  --vehroute-output.exit-times = 'false' as designed
default  --collision.check-junctions = 'false' as designed
default  --device.ssm.probability = '-1' as designed
default  --step-length = '1' as designed
default  --threads = '1' as designed
missing: 0, defaults differing: 0
    w1 write-unfinished=false: tripinfo rows 105; inserted 113, running 8, waiting 0, arrived 105, vehicleTripStatistics.count 105
[INFO] (a) w1: without write-unfinished, rows 105 == arrived 105: True; vehicleTripStatistics.count 105
    w1 write-unfinished=true: tripinfo rows 113; inserted 113, running 8, waiting 0, arrived 105, vehicleTripStatistics.count 113
[PASS] (a) w1: with write-unfinished, rows == vehicleTripStatistics.count == inserted (113, 113, 113); never-inserted vehicles do not appear
[INFO] (d) unfinished trips: 8 rows; marked by arrival='-1.00', arrivalLane='', arrivalPos='-1.00', arrivalSpeed='-1.00'; vaporized among them: {'': 3, 'end': 5}; among finished: {'': 105}
[PASS] (d) unfinished rows 8 == running at end 8
[INFO] (e) tripinfo attributes holding -1: {'arrival': 8, 'arrivalPos': 8, 'arrivalSpeed': 8}
[INFO] (f) tripinfo attributes: ['arrival', 'arrivalLane', 'arrivalPos', 'arrivalSpeed', 'depart', 'departDelay', 'departLane', 'departPos', 'departSpeed', 'devices', 'duration', 'id', 'rerouteNo', 'routeLength', 'speedFactor', 'stopTime', 'timeLoss', 'vType', 'vaporized', 'waitingCount', 'waitingTime']
[INFO] (f) vType attribute name: vType
    w1-overload write-unfinished=false: tripinfo rows 4; inserted 128, running 124, waiting 594, arrived 4, vehicleTripStatistics.count 4
[INFO] (a) w1-overload: without write-unfinished, rows 4 == arrived 4: True; vehicleTripStatistics.count 4
    w1-overload write-unfinished=true: tripinfo rows 128; inserted 128, running 124, waiting 594, arrived 4, vehicleTripStatistics.count 128
[PASS] (a) w1-overload: with write-unfinished, rows == vehicleTripStatistics.count == inserted (128, 128, 128); never-inserted vehicles do not appear
[INFO] (f) edgeData edge attributes: ['arrived', 'density', 'departed', 'distance', 'entered', 'flow', 'id', 'laneChangedFrom', 'laneChangedTo', 'laneDensity', 'left', 'occupancy', 'overlapDensity', 'overlapTraveltime', 'sampledSeconds', 'speed', 'speedRelative', 'timeLoss', 'traveltime', 'waitingTime']
[INFO] (e) edgeData attributes holding -1: {}
[INFO] (f) vehicleTripStatistics attributes: ['count', 'departDelay', 'departDelayWaiting', 'duration', 'routeLength', 'speed', 'timeLoss', 'totalDepartDelay', 'totalTravelTime', 'waitingTime']
[INFO] (f) edgeData attributes added in a run with teleports: ['teleported']; teleported values ['1']
[INFO] (e) edgeData attributes holding -1 (teleport run): {}
[INFO] (e) E2 with no traffic (w1-overload): 3 intervals; attributes holding -1: ['meanSpeed', 'meanTimeLoss']; sample {'begin': '79200.00', 'end': '79500.00', 'id': 'gate.east.a1', 'sampledSeconds': '0.00', 'nVehEntered': '0', 'nVehLeft': '0', 'nVehSeen': '0', 'meanSpeed': '-1.00', 'meanTimeLoss': '-1.00', 'meanOccupancy': '0.00', 'maxOccupancy': '0.00', 'meanMaxJamLengthInVehicles': '0.00', 'meanMaxJamLengthInMeters': '0.00', 'maxJamLengthInVehicles': '0', 'maxJamLengthInMeters': '0.00', 'jamLengthInVehiclesSum': '0', 'jamLengthInMetersSum': '0.00', 'meanHaltingDuration': '0.00', 'maxHaltingDuration': '0.00', 'haltingDurationSum': '0.00', 'meanIntervalHaltingDuration': '0.00', 'maxIntervalHaltingDuration': '0.00', 'intervalHaltingDurationSum': '0.00', 'startedHalts': '0', 'meanVehicleNumber': '0.00', 'maxVehicleNumber': '0'}
[INFO] (f) E2 interval attributes: ['begin', 'end', 'haltingDurationSum', 'id', 'intervalHaltingDurationSum', 'jamLengthInMetersSum', 'jamLengthInVehiclesSum', 'maxHaltingDuration', 'maxIntervalHaltingDuration', 'maxJamLengthInMeters', 'maxJamLengthInVehicles', 'maxOccupancy', 'maxVehicleNumber', 'meanHaltingDuration', 'meanIntervalHaltingDuration', 'meanMaxJamLengthInMeters', 'meanMaxJamLengthInVehicles', 'meanOccupancy', 'meanSpeed', 'meanTimeLoss', 'meanVehicleNumber', 'nVehEntered', 'nVehLeft', 'nVehSeen', 'sampledSeconds', 'startedHalts']
[INFO] (e) E2 intervals with no vehicles: 0 of 3; attributes holding -1 there: []
[INFO] (e) E2 attributes holding -1 anywhere: {}
[INFO] (f) statistic-output: performance(clockBegin, clockEnd, clockDuration, traciDuration, realTimeFactor, vehicleUpdatesPerSecond, personUpdatesPerSecond, begin, end, duration); vehicles(loaded, inserted, running, waiting); teleports(total, jam, yield, wrongLane); safety(collisions, emergencyStops, emergencyBraking); persons(loaded, running, jammed); personTeleports(total, abortWait, wrongDest)
[INFO] (f) sumo --version first line: 'Eclipse SUMO sumo 1.28.0'
[PASS] (b) w1: loaded 113, inserted 113, waiting 0; departures due before end 113; inserted + waiting == due: True; loaded - due = 0 (read ahead)
[PASS] (b) w1 end 79800: loaded 79, inserted 77, waiting 0; departures due before end 77; inserted + waiting == due: True; loaded - due = 2 (read ahead)
[PASS] (b) w1-overload: loaded 722, inserted 128, waiting 594; departures due before end 722; inserted + waiting == due: True; loaded - due = 0 (read ahead)
[PASS] (c) end 80100: 3 intervals [(79200.0, 79500.0), (79500.0, 79800.0), (79800.0, 80100.0)]; every interval holds the same 12 edges: True
[INFO] (c) end 80100: E2 intervals [(79200.0, 79500.0), (79500.0, 79800.0), (79800.0, 80100.0)]
[PASS] (c) end 80050: 3 intervals [(79200.0, 79500.0), (79500.0, 79800.0), (79800.0, 80050.0)]; every interval holds the same 12 edges: True
[INFO] (c) end 80050: E2 intervals [(79200.0, 79500.0), (79500.0, 79800.0), (79800.0, 80050.0)]
[PASS] (g) misspelled attribute in a file with a schema declaration: exit 1; "Error: attribute 'excludeEmptyy' is not declared for element 'edgeData'"; SUMO_HOME=/usr/local/lib/python3.12/site-packages/sumo
[INFO] (g) misspelled attribute in a file without a schema declaration: exit 0; ''; SUMO_HOME=/usr/local/lib/python3.12/site-packages/sumo
[INFO] (h) default motorcycle vType: width 0.9 m, length 2.2 m, minGapLat 0.6 m; benchmark sublane points: 0.9 and 0.45
[INFO] (i) w1: 176 conflicts; elements {'minTTC': ['position', 'speed', 'time', 'type', 'value'], 'maxDRAC': ['position', 'speed', 'time', 'type', 'value'], 'PET': ['position', 'speed', 'time', 'type', 'value'], 'conflict': ['begin', 'ego', 'end', 'foe'], 'SSMLog': []}
[INFO] (i) w1: value forms per measure {'minTTC': {'number': 172, 'NA': 4}, 'maxDRAC': {'number': 176}, 'PET': {'NA': 176}}
[INFO] (i) w1-overload: 568 conflicts; elements {'minTTC': ['position', 'speed', 'time', 'type', 'value'], 'maxDRAC': ['position', 'speed', 'time', 'type', 'value'], 'PET': ['position', 'speed', 'time', 'type', 'value'], 'conflict': ['begin', 'ego', 'end', 'foe'], 'SSMLog': []}
[INFO] (i) w1-overload: value forms per measure {'minTTC': {'number': 568}, 'maxDRAC': {'number': 568}, 'PET': {'NA': 568}}
[PASS] (j) meso: 106 vehicles written, 106 arrived, routes with one exit time per edge 106; warnings 0
[PASS] (j) output header carries a generation timestamp: True
FAIL count 0; design-contradicting (a, b, c, g, j): []
```

## Task 7: time convention

Command: `bash sim/tools/host_checks.sh sim/tests/unit/test_timewin.py -v`

```

All checks passed!
============================= test session starts ==============================
platform linux -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0
rootdir: /w/sim
configfile: pyproject.toml
collected 18 items

sim/tests/unit/test_timewin.py ..................                        [100%]

============================== 18 passed in 0.25s ==============================
```

## Task 8: seeded RNG helper

Command: `bash sim/tools/host_checks.sh sim/tests/unit/test_rng.py -v`

```

All checks passed!
============================= test session starts ==============================
platform linux -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0
rootdir: /w/sim
configfile: pyproject.toml
collected 8 items

sim/tests/unit/test_rng.py ........                                      [100%]

============================== 8 passed in 0.36s ===============================
```

## Task 9: run config, store and bundles

Command: `bash sim/tools/host_checks.sh sim/tests/unit/test_config.py sim/tests/unit/test_store.py sim/tests/unit/test_bundles.py`

```

All checks passed!
..........................................                               [100%]
42 passed in 2.50s
```

## Task 10: hooks, assembly and simkit assemble

Command: `bash sim/tools/host_checks.sh sim/tests/unit/test_assemble.py sim/tests/unit/test_hooks.py -v`

```

All checks passed!
============================= test session starts ==============================
platform linux -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0
rootdir: /w/sim
configfile: pyproject.toml
collected 18 items

sim/tests/unit/test_assemble.py .............                            [ 72%]
sim/tests/unit/test_hooks.py .....                                       [100%]

============================== 18 passed in 2.00s ==============================
```

### Task 10: reviewed expected files

The expected files were generated once (`SIMKIT_REGEN_EXPECTED=1`) and reviewed by hand. `sim/tests/unit/expected/session-xml/run.sumocfg`:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<sumoConfiguration xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:noNamespaceSchemaLocation="http://sumo.dlr.de/xsd/sumoConfiguration.xsd">
    <input>
        <net-file value="inputs/net/net.net.xml.gz"/>
        <route-files value="inputs/world/routes.rou.xml.gz"/>
        <additional-files value="edgedata.add.xml,gates.add.xml"/>
    </input>
    <output>
        <tripinfo-output value="tripinfo.xml"/>
        <tripinfo-output.write-unfinished value="true"/>
        <statistic-output value="stats.xml"/>
    </output>
    <time>
        <begin value="79200"/>
        <end value="80100"/>
    </time>
    <report>
        <no-step-log value="true"/>
    </report>
    <random_number>
        <seed value="1"/>
    </random_number>
</sumoConfiguration>
```

`sim/tests/unit/expected/session-xml/gates.add.xml`:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<additional xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:noNamespaceSchemaLocation="http://sumo.dlr.de/xsd/additional_file.xsd">
    <laneAreaDetector id="gate.east.a1" lanes="CG_0" pos="315.60" endPos="435.60" period="300" file="gate_queue.xml"/>
</additional>
```

`sim/tests/unit/expected/world/world.sumocfg`:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<sumoConfiguration xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:noNamespaceSchemaLocation="http://sumo.dlr.de/xsd/sumoConfiguration.xsd">
    <input>
        <net-file value="inputs/net.net.xml.gz"/>
        <route-files value="inputs/routes.rou.xml.gz"/>
        <additional-files value="edgedata.add.xml"/>
    </input>
    <output>
        <tripinfo-output value="tripinfo.xml"/>
        <vehroute-output value="vehroutes.xml"/>
        <vehroute-output.exit-times value="true"/>
        <statistic-output value="stats.xml"/>
    </output>
    <time>
        <begin value="79200"/>
        <end value="80100"/>
    </time>
    <report>
        <no-step-log value="true"/>
    </report>
    <mesoscopic>
        <mesosim value="true"/>
        <meso-junction-control value="true"/>
    </mesoscopic>
    <random_number>
        <seed value="1"/>
    </random_number>
</sumoConfiguration>
```

## Task 11: fixtures from simkit-assembled configs

Command: `docker build -q -t simkit:dev sim && bash sim/tools/golden_store.sh <store> && docker run --rm --network none -v <store>:/data -v "$PWD/sim/tools:/t:ro" -v "$PWD/sim/tests/fixtures/sumo-1.28.0:/f:ro" simkit:dev python /t/check_fixtures.py /data /f` (final run, after the free-flow probe got `departSpeed="0"` and the fixtures were re-recorded; see docs/50 task 17).

```
OK  meso-w1: recorded a8ecf89fadb5977d, fresh a8ecf89fadb5977d, committed a8ecf89fadb5977d (packaged)
OK  w1-overload-xml: recorded 92634c6c3acaf7ea, fresh 92634c6c3acaf7ea, committed 92634c6c3acaf7ea (packaged)
OK  w1-parquet: recorded 9c472e401cd2a03b, fresh 9c472e401cd2a03b, committed 9c472e401cd2a03b (parquet.yaml)
OK  w1-ssm-xml: recorded d0a8bccd41fd253d, fresh d0a8bccd41fd253d, committed d0a8bccd41fd253d (ssm.yaml)
OK  w1-xml: recorded 92634c6c3acaf7ea, fresh 92634c6c3acaf7ea, committed 92634c6c3acaf7ea (packaged)
```

## Task 12: runner and provenance

Command: `bash sim/tools/host_checks.sh sim/tests/unit/test_runner.py sim/tests/unit/test_provenance.py -v`

```

All checks passed!
============================= test session starts ==============================
platform linux -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0
rootdir: /w/sim
configfile: pyproject.toml
collected 11 items

sim/tests/unit/test_runner.py ....                                       [ 36%]
sim/tests/unit/test_provenance.py .......                                [100%]

============================== 11 passed in 3.25s ==============================
```

## Task 13: output readers, normalisation, writer and row hash

Command: `bash sim/tools/host_checks.sh sim/tests/unit/test_outputs.py -v -s`

```

All checks passed!
============================= test session starts ==============================
platform linux -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0
rootdir: /w/sim
configfile: pyproject.toml
collected 11 items

sim/tests/unit/test_outputs.py ...xml vs parquet: 4 values differ by 0.01
........

============================== 11 passed in 1.08s ==============================
```

## Task 14: integrity checks and quality gate

Command: `bash sim/tools/host_checks.sh sim/tests/unit/test_integrity.py sim/tests/unit/test_gate.py -v`

```

All checks passed!
============================= test session starts ==============================
platform linux -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0
rootdir: /w/sim
configfile: pyproject.toml
collected 24 items

sim/tests/unit/test_integrity.py ...............                         [ 62%]
sim/tests/unit/test_gate.py .........                                    [100%]

============================== 24 passed in 1.59s ==============================
```

## Task 15: run record and logs

Command: `bash sim/tools/host_checks.sh sim/tests/unit/test_record.py sim/tests/unit/test_logs.py -v`

```

All checks passed!
============================= test session starts ==============================
platform linux -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0
rootdir: /w/sim
configfile: pyproject.toml
collected 6 items

sim/tests/unit/test_record.py ...                                        [ 50%]
sim/tests/unit/test_logs.py ...                                          [100%]

============================== 6 passed in 2.30s ===============================
```

## Task 16: simkit run end to end on the host

Command: `bash sim/tools/host_checks.sh sim/tests/unit/test_cli_run.py -v`

```

All checks passed!
============================= test session starts ==============================
platform linux -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0
rootdir: /w/sim
configfile: pyproject.toml
collected 16 items

sim/tests/unit/test_cli_run.py ................                          [100%]

============================== 16 passed in 6.94s ==============================
```

## Task 17: golden tests in the image

Command (CI's exact step): `docker build -t simkit:ci sim && docker run --rm simkit:ci pytest -m golden`. Build progress lines are omitted.

```
testpaths: tests
collected 192 items / 185 deselected / 7 selected

tests/golden/test_golden.py ..
[golden 3] XML vs Parquet: 4 differing values [('edgedata', 'distance', 2436.09, 2436.08), ('gate_queue', 'max_jam_length_in_meters', 49.5, 49.51), ('gate_queue', 'jam_length_in_meters_sum', 9563.45, 9563.46), ('gate_queue', 'max_jam_length_in_meters', 50.8, 50.81)]
.....                                      [100%]

=============================== warnings summary ===============================
../../usr/local/lib/python3.12/site-packages/_pytest/cacheprovider.py:487
  /usr/local/lib/python3.12/site-packages/_pytest/cacheprovider.py:487: PytestCacheWarning: could not create cache path /opt/simkit/.pytest_cache/v/cache/nodeids: [Errno 13] Permission denied: '/opt/simkit/pytest-cache-files-etfuo50q'
    config.cache.set("cache/nodeids", sorted(str(n) for n in self.cached_nodeids))

-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
================= 7 passed, 185 deselected, 1 warning in 7.54s =================
```

The pytest cache warning above came from the run before `PYTEST_ADDOPTS="-p no:cacheprovider"` was added to the image. The task 20 run shows the step without it.

## Task 18: local run with no network

Command: `docker build -q -t simkit:dev sim && bash sim/tools/golden_store.sh <store> && docker run --rm --network none --user "$(id -u):$(id -g)" -v <store>:/data -e SIMKIT_IMAGE_DIGEST=local simkit:dev simkit run --store file:///data --study-id golden --variant-id "$(cat <store>/golden-variant-id)"`

```
sha256:5d595c64f6d057d7071ac713ef01a2fbdaeba16ed4b2cc9deac97db6d9a6b459
golden store at C:/Users/hpvic/AppData/Local/Temp/claude/s/819874446526/scratchpad/simstore (main variant fe241ffbd111)
{"ts":"2026-12-03T07:24:19.291Z","level":"info","event":"run_started","study_id":"golden","variant_id":"fe241ffbd111","image_digest":"local","simkit_version":"0.1.0","sumo_version":"1.28.0","begin_s":79200,"end_s":80100,"run_config_source":"packaged","output_path":"xml"}
{"ts":"2026-12-03T07:24:20.226Z","level":"info","event":"run_completed","study_id":"golden","variant_id":"fe241ffbd111","image_digest":"local","valid":true,"failed_checks":[],"counts":{"loaded":113,"inserted":113,"running":8,"waiting":0,"teleports":0,"collisions":0,"sumo_warnings":0,"teleport_warnings":0},"rows":{"tripinfo":113,"edgedata":36,"gate_queue":3,"stats":1},"sumo_wall_s":0.741,"total_wall_s":1.643}
exit=0
```

Store contents afterwards: `results/{edgedata,gate_queue,stats,tripinfo}/study_id=golden/fe241ffbd111.parquet` and `runs/study_id=golden/fe241ffbd111.json` (valid: true, image digest "local", rows tripinfo 113, edgedata 36, gate_queue 3, stats 1).

## Task 19: measurements

Command: `docker build -q -t simkit:dev sim && docker run --rm --network none -v "$PWD/sim/bench:/bench:ro" simkit:dev sh -c 'sh /bench/build_bench.sh /tmp/bench && python /bench/run_bench.py /tmp/bench'`. Hardware: AMD Ryzen 5 8645HS (6 cores, 12 threads), 15.3 GB RAM; Docker Desktop VM with 12 CPUs and 7.4 GiB. Total wall time 23 min.

```
attempt 1: period 0.2 s, 18001 trips, peak running 2017
{"period_s": 0.2, "peak_running": 2017, "trips": 18001, "grid": "12x12, 250 m, 2 lanes, 13.89 m/s", "seed": 42}
benchmark: {'period_s': 0.2, 'peak_running': 2017, 'trips': 18001, 'grid': '12x12, 250 m, 2 lanes, 13.89 m/s', 'seed': 42}
  base run: inserted 17993, waiting 3, teleports 0
sublane off            wall/sim-hour    46.1 s  RTF   78.0  peak RSS   105.0 MB  runs [69.9, 44.0, 46.1]
sublane 0.9 m          wall/sim-hour    80.0 s  RTF   45.0  peak RSS   108.0 MB  runs [82.9, 80.0, 75.9]
sublane 0.45 m         wall/sim-hour    87.9 s  RTF   40.9  peak RSS   109.6 MB  runs [87.9, 87.9, 91.8]
SSM on every vehicle   wall/sim-hour   208.1 s  RTF   17.3  peak RSS   405.1 MB  runs [199.9, 214.3, 208.1]
overhead vs sublane off, sublane 0.9 m: 1.74x
overhead vs sublane off, sublane 0.45 m: 1.91x
overhead vs sublane off, SSM on every vehicle: 4.51x
XML-to-Parquet conversion (tripinfo, edgedata, stats), median of 3: 0.83 s
{"xml_to_parquet_s": 0.83, "sublane off": {"wall_s_per_sim_hour": 46.1, "real_time_factor": 78.0, "peak_rss_mb": 105.0, "runs_wall_s": [69.9, 44.0, 46.1]}, "sublane 0.9 m": {"wall_s_per_sim_hour": 80.0, "real_time_factor": 45.0, "peak_rss_mb": 108.0, "runs_wall_s": [82.9, 80.0, 75.9]}, "sublane 0.45 m": {"wall_s_per_sim_hour": 87.9, "real_time_factor": 40.9, "peak_rss_mb": 109.6, "runs_wall_s": [87.9, 87.9, 91.8]}, "SSM on every vehicle": {"wall_s_per_sim_hour": 208.1, "real_time_factor": 17.3, "peak_rss_mb": 405.1, "runs_wall_s": [199.9, 214.3, 208.1]}}
```

## Task 20: CI-equivalent run

CI's host steps (`pip install -e "sim[dev]" && ruff check sim && pytest sim/tests -m "not golden"`) through `bash sim/tools/host_checks.sh`, in python:3.12-slim:

```

All checks passed!
........................................................................ [ 38%]
........................................................................ [ 77%]
.........................................                                [100%]
185 passed, 7 deselected in 16.85s
```

CI's golden step (`docker build -t simkit:ci sim && docker run --rm simkit:ci pytest -m golden`), then the final compressed image size (`docker save simkit:ci | gzip -c | wc -c`):

```
View build details: docker-desktop://dashboard/build/desktop-linux/desktop-linux/dqtwpnc2cz75nnodi0sm136ns
testpaths: tests
collected 192 items / 185 deselected / 7 selected

tests/golden/test_golden.py ..
[golden 3] XML vs Parquet: 4 differing values [('edgedata', 'distance', 2436.09, 2436.08), ('gate_queue', 'max_jam_length_in_meters', 49.5, 49.51), ('gate_queue', 'jam_length_in_meters_sum', 9563.45, 9563.46), ('gate_queue', 'max_jam_length_in_meters', 50.8, 50.81)]
.....                                      [100%]

====================== 7 passed, 185 deselected in 10.66s ======================
compressed size: 351597079
```

## Review follow-up (Kiro review of PR #6)

Output for the claims the Kiro review marked UNSUPPORTED, and for the fixes made in response. All commands ran on the build host described in docs/50.

### SUMO's default departure speed (deviation 13)

`--default.departspeed` in the pinned binary, from `sh /t/check_options.sh` (full task 6 output below):

```
ok       --default.departspeed (default: 'avg')
default  --default.departspeed = 'avg' as designed
```

The same vehicle type on the golden network, once with no `departSpeed` and once with `departSpeed="0"` (tripinfo, departure attributes only):

```
<tripinfo id="no_attr" depart="0.00" departSpeed="13.89"
<tripinfo id="explicit0" depart="100.00" departSpeed="0.00"
```

### Free-flow probe: first recording and now

```
== probe_free now (fixture w1-xml):
<tripinfo id="probe_free" depart="79210.00" departPos="5.10" departSpeed="0.00" arrival="79248.00" duration="38.00"
== probe_free in the first recording (commit b2be731, before departSpeed="0"):
<tripinfo id="probe_free" depart="79210.00" departPos="5.10" departSpeed="13.89" arrival="79246.00" duration="36.00"
```

The derivation in `expected.yaml` (38 s) was written for the start from standstill; the observed value is 38.00.

### Overload world: demand alone, then the tuned world over five seeds (task 5)

The first `w1-overload` (four flows every 2 s and one blocking stop on WC, never committed), checked with `check_bundles.py`:

```
w1-overload: begin 79200.0 end 80100.0; loaded 1801 inserted 275 running 115 waiting 1526; teleports 2; collisions 0; warnings 4
```

2 / 275 = 0.7%, under the 1% threshold. The committed world (blocking stops on WC and SC, flows every 5 s), run with five seeds:

```
seed 1: inserted 128 waiting 594 teleports 4 share 3.12% backlog 82.3%
seed 2: inserted 128 waiting 594 teleports 4 share 3.12% backlog 82.3%
seed 3: inserted 128 waiting 594 teleports 4 share 3.12% backlog 82.3%
seed 7: inserted 128 waiting 594 teleports 4 share 3.12% backlog 82.3%
seed 42: inserted 128 waiting 594 teleports 4 share 3.12% backlog 82.3%
```

### Golden bundles rebuild byte-identically (task 5)

`build_golden.py` run twice, comparing the network's SHA-256 between the runs:

```
rebuild byte-identical
  "version": "v1",
  "netconvert_version": "1.28.0",
  "network_version": "v1",
  "population_version": "golden-synthetic",
  "sumo_version": "1.28.0",
```

### SUMO warnings in every recorded fixture (task 11)

Count of `Warning` lines in each fixture's `sumo.log`, with the distinct messages (ids and times masked):

```
w1-xml            warnings: 0 
w1-parquet        warnings: 3       3 Warning: Column based formats are still experimental. Autodetection only works for homogeneous output.;
w1-ssm-xml        warnings: 0 
w1-overload-xml   warnings: 8       4 Warning: Teleporting vehicle 'X'; waited too long (blocked), lane='X', time=N.;      4 Warning: Vehicle 'X' ends teleporting on edge 'X', time=N.;
meso-w1           warnings: 0 
```

The XML session configs and the MESO config run with no warnings. The Parquet case has only the three "experimental" notices, and the overload case only its four teleports (each logged twice).

### World routes loaded back as session routes, before the fix

SUMO's MESO vehroute output (fixture `meso-w1`, recorded before `--vehroute-output.sorted`) loaded as routes with `--begin 79300`:

```
exit 1
24
Error: The vehicle type 'lorry' for vehicle 'lorry_1' is not known.
Quitting (on error).
```

24 vehicles skipped with "Route file should be sorted by departure time", and an unknown vehicle type. Golden test 6b now proves the sorted output loads with nothing skipped.

### SUMO drops departures before `--begin` without a warning

Golden world `w1` run with `--begin 79500` (22:05):

```
exit 0; warnings: 0
stats: {'loaded': '71', 'inserted': '71', 'waiting': '0'}
departures at/after 79500: 71 | before 79500 (dropped?): 42
```

`bundles.departure_stats` now counts these: the unit test asserts 42 for the same window, and the run record and log carry the number.

### Named test results: time convention and RNG (tasks 7 and 8)

Command: `bash sim/tools/host_checks.sh sim/tests/unit/test_timewin.py sim/tests/unit/test_rng.py -vv`. This is the complete output, verbatim. An earlier version of this section had the `sim/tests/unit/` prefix and the session header removed, which the Kiro review of PR #7 rightly flagged.

```

[notice] A new release of pip is available: 25.0.1 -> 26.3
[notice] To update, run: pip install --upgrade pip
All checks passed!
============================= test session starts ==============================
platform linux -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0 -- /usr/local/bin/python3.12
cachedir: .pytest_cache
rootdir: /w/sim
configfile: pyproject.toml
collecting ... collected 26 items

sim/tests/unit/test_timewin.py::test_window_to_sumo[22:00-04:00-expected0] PASSED [  3%]
sim/tests/unit/test_timewin.py::test_window_to_sumo[00:00-06:00-expected1] PASSED [  7%]
sim/tests/unit/test_timewin.py::test_window_to_sumo[06:30-09:30-expected2] PASSED [ 11%]
sim/tests/unit/test_timewin.py::test_window_to_sumo[23:59-00:01-expected3] PASSED [ 15%]
sim/tests/unit/test_timewin.py::test_window_to_sumo[12:00-11:59-expected4] PASSED [ 19%]
sim/tests/unit/test_timewin.py::test_equal_start_and_end_is_invalid PASSED [ 23%]
sim/tests/unit/test_timewin.py::test_bad_times_rejected[24:00] PASSED    [ 26%]
sim/tests/unit/test_timewin.py::test_bad_times_rejected[7:00] PASSED     [ 30%]
sim/tests/unit/test_timewin.py::test_bad_times_rejected[07:60] PASSED    [ 34%]
sim/tests/unit/test_timewin.py::test_bad_times_rejected[0700] PASSED     [ 38%]
sim/tests/unit/test_timewin.py::test_bad_times_rejected[] PASSED         [ 42%]
sim/tests/unit/test_timewin.py::test_bad_times_rejected[07:00:00] PASSED [ 46%]
sim/tests/unit/test_timewin.py::test_post_midnight_seconds_map_to_next_local_day PASSED [ 50%]
sim/tests/unit/test_timewin.py::test_round_trip PASSED                   [ 53%]
sim/tests/unit/test_timewin.py::test_naive_datetime_rejected PASSED      [ 57%]
sim/tests/unit/test_timewin.py::test_results_do_not_depend_on_tz[Asia/Tokyo] PASSED [ 61%]
sim/tests/unit/test_timewin.py::test_results_do_not_depend_on_tz[America/New_York] PASSED [ 65%]
sim/tests/unit/test_timewin.py::test_results_do_not_depend_on_tz[UTC] PASSED [ 69%]
sim/tests/unit/test_rng.py::test_same_inputs_same_sequence PASSED        [ 73%]
sim/tests/unit/test_rng.py::test_different_purposes_differ PASSED        [ 76%]
sim/tests/unit/test_rng.py::test_different_seeds_differ PASSED           [ 80%]
sim/tests/unit/test_rng.py::test_purpose_required[] PASSED               [ 84%]
sim/tests/unit/test_rng.py::test_purpose_required[None] PASSED           [ 88%]
sim/tests/unit/test_rng.py::test_seed_must_be_int PASSED                 [ 92%]
sim/tests/unit/test_rng.py::test_stable_across_processes_and_hash_seeds PASSED [ 96%]
sim/tests/unit/test_rng.py::test_no_module_level_random_calls PASSED     [100%]

============================== 26 passed in 0.74s ==============================
```

### Golden tests under `--network none`, with names

Command: `docker build -t simkit:ci sim && docker run --rm --network none simkit:ci pytest -m golden -v`

```
configfile: pyproject.toml
testpaths: tests
collecting ... collected 199 items / 191 deselected / 8 selected

tests/golden/test_golden.py::test_same_seed_twice_is_identical PASSED    [ 12%]
tests/golden/test_golden.py::test_different_seed_changes_tripinfo PASSED [ 25%]
tests/golden/test_golden.py::test_xml_and_parquet_paths 
[golden 3] XML vs Parquet: 4 differing values [('edgedata', 'distance', 2436.09, 2436.08), ('gate_queue', 'max_jam_length_in_meters', 49.5, 49.51), ('gate_queue', 'jam_length_in_meters_sum', 9563.45, 9563.46), ('gate_queue', 'max_jam_length_in_meters', 50.8, 50.81)]
PASSED           [ 37%]
tests/golden/test_golden.py::test_probe_kpis PASSED                      [ 50%]
tests/golden/test_golden.py::test_overload_is_invalid_but_completes PASSED [ 62%]
tests/golden/test_golden.py::test_meso_runs_and_is_deterministic PASSED  [ 75%]
tests/golden/test_golden.py::test_meso_routes_load_as_session_routes PASSED [ 87%]
tests/golden/test_golden.py::test_ssm_conflicts_table PASSED             [100%]

====================== 8 passed, 191 deselected in 8.01s =======================
```

### Fixtures re-recorded after the world-config change (task 11 check)

```
OK  meso-w1: recorded 8721b10421112db6, fresh 8721b10421112db6, committed 8721b10421112db6 (packaged)
OK  w1-overload-xml: recorded 92634c6c3acaf7ea, fresh 92634c6c3acaf7ea, committed 92634c6c3acaf7ea (packaged)
OK  w1-parquet: recorded 9c472e401cd2a03b, fresh 9c472e401cd2a03b, committed 9c472e401cd2a03b (parquet.yaml)
OK  w1-ssm-xml: recorded d0a8bccd41fd253d, fresh d0a8bccd41fd253d, committed d0a8bccd41fd253d (ssm.yaml)
OK  w1-xml: recorded 92634c6c3acaf7ea, fresh 92634c6c3acaf7ea, committed 92634c6c3acaf7ea (packaged)
```

### Options and semantics re-checked (task 6, with the two new options)

```
sumo: Eclipse SUMO sumo 1.28.0
ok       --net-file (default: '')
ok       --route-files (default: '')
ok       --additional-files (default: '')
ok       --begin (default: '0')
ok       --end (default: '-1')
ok       --seed (default: '23423')
ok       --tripinfo-output (default: '')
ok       --tripinfo-output.write-unfinished (default: 'false')
ok       --statistic-output (default: '')
ok       --no-step-log (default: 'false')
ok       --lateral-resolution (default: '-1')
ok       --output.column-header (default: 'auto')
ok       --device.ssm.probability (default: '-1')
ok       --device.ssm.measures (default: '')
ok       --device.ssm.thresholds (default: '')
ok       --device.ssm.file (default: '')
ok       --mesosim (default: 'false')
ok       --meso-junction-control (default: 'false')
ok       --vehroute-output (default: '')
ok       --vehroute-output.exit-times (default: 'false')
ok       --vehroute-output.sorted (default: 'false')
ok       --default.departspeed (default: 'avg')
ok       --time-to-teleport (default: '300')
ok       --precision (default: '2')
ok       --xml-validation (default: 'local')
ok       --collision.check-junctions (default: 'false')
ok       --threads (default: '1')
ok       --step-length (default: '1')
default  --seed = '23423' as designed
default  --time-to-teleport = '300' as designed
default  --precision = '2' as designed
default  --xml-validation = 'local' as designed
default  --output.column-header = 'auto' as designed
default  --tripinfo-output.write-unfinished = 'false' as designed
default  --no-step-log = 'false' as designed
default  --mesosim = 'false' as designed
default  --meso-junction-control = 'false' as designed
default  --vehroute-output.exit-times = 'false' as designed
default  --vehroute-output.sorted = 'false' as designed
default  --default.departspeed = 'avg' as designed
default  --collision.check-junctions = 'false' as designed
default  --device.ssm.probability = '-1' as designed
default  --step-length = '1' as designed
default  --threads = '1' as designed
missing: 0, defaults differing: 0
    w1 write-unfinished=false: tripinfo rows 105; inserted 113, running 8, waiting 0, arrived 105, vehicleTripStatistics.count 105
[INFO] (a) w1: without write-unfinished, rows 105 == arrived 105: True; vehicleTripStatistics.count 105
    w1 write-unfinished=true: tripinfo rows 113; inserted 113, running 8, waiting 0, arrived 105, vehicleTripStatistics.count 113
[PASS] (a) w1: with write-unfinished, rows == vehicleTripStatistics.count == inserted (113, 113, 113); never-inserted vehicles do not appear
[INFO] (d) unfinished trips: 8 rows; marked by arrival='-1.00', arrivalLane='', arrivalPos='-1.00', arrivalSpeed='-1.00'; vaporized among them: {'': 3, 'end': 5}; among finished: {'': 105}
[PASS] (d) unfinished rows 8 == running at end 8
[INFO] (e) tripinfo attributes holding -1: {'arrival': 8, 'arrivalPos': 8, 'arrivalSpeed': 8}
[INFO] (f) tripinfo attributes: ['arrival', 'arrivalLane', 'arrivalPos', 'arrivalSpeed', 'depart', 'departDelay', 'departLane', 'departPos', 'departSpeed', 'devices', 'duration', 'id', 'rerouteNo', 'routeLength', 'speedFactor', 'stopTime', 'timeLoss', 'vType', 'vaporized', 'waitingCount', 'waitingTime']
[INFO] (f) vType attribute name: vType
    w1-overload write-unfinished=false: tripinfo rows 4; inserted 128, running 124, waiting 594, arrived 4, vehicleTripStatistics.count 4
[INFO] (a) w1-overload: without write-unfinished, rows 4 == arrived 4: True; vehicleTripStatistics.count 4
    w1-overload write-unfinished=true: tripinfo rows 128; inserted 128, running 124, waiting 594, arrived 4, vehicleTripStatistics.count 128
[PASS] (a) w1-overload: with write-unfinished, rows == vehicleTripStatistics.count == inserted (128, 128, 128); never-inserted vehicles do not appear
[INFO] (f) edgeData edge attributes: ['arrived', 'density', 'departed', 'distance', 'entered', 'flow', 'id', 'laneChangedFrom', 'laneChangedTo', 'laneDensity', 'left', 'occupancy', 'overlapDensity', 'overlapTraveltime', 'sampledSeconds', 'speed', 'speedRelative', 'timeLoss', 'traveltime', 'waitingTime']
[INFO] (e) edgeData attributes holding -1: {}
[INFO] (f) vehicleTripStatistics attributes: ['count', 'departDelay', 'departDelayWaiting', 'duration', 'routeLength', 'speed', 'timeLoss', 'totalDepartDelay', 'totalTravelTime', 'waitingTime']
[INFO] (f) edgeData attributes added in a run with teleports: ['teleported']; teleported values ['1']
[INFO] (e) edgeData attributes holding -1 (teleport run): {}
[INFO] (e) E2 with no traffic (w1-overload): 3 intervals; attributes holding -1: ['meanSpeed', 'meanTimeLoss']; sample {'begin': '79200.00', 'end': '79500.00', 'id': 'gate.east.a1', 'sampledSeconds': '0.00', 'nVehEntered': '0', 'nVehLeft': '0', 'nVehSeen': '0', 'meanSpeed': '-1.00', 'meanTimeLoss': '-1.00', 'meanOccupancy': '0.00', 'maxOccupancy': '0.00', 'meanMaxJamLengthInVehicles': '0.00', 'meanMaxJamLengthInMeters': '0.00', 'maxJamLengthInVehicles': '0', 'maxJamLengthInMeters': '0.00', 'jamLengthInVehiclesSum': '0', 'jamLengthInMetersSum': '0.00', 'meanHaltingDuration': '0.00', 'maxHaltingDuration': '0.00', 'haltingDurationSum': '0.00', 'meanIntervalHaltingDuration': '0.00', 'maxIntervalHaltingDuration': '0.00', 'intervalHaltingDurationSum': '0.00', 'startedHalts': '0', 'meanVehicleNumber': '0.00', 'maxVehicleNumber': '0'}
[INFO] (f) E2 interval attributes: ['begin', 'end', 'haltingDurationSum', 'id', 'intervalHaltingDurationSum', 'jamLengthInMetersSum', 'jamLengthInVehiclesSum', 'maxHaltingDuration', 'maxIntervalHaltingDuration', 'maxJamLengthInMeters', 'maxJamLengthInVehicles', 'maxOccupancy', 'maxVehicleNumber', 'meanHaltingDuration', 'meanIntervalHaltingDuration', 'meanMaxJamLengthInMeters', 'meanMaxJamLengthInVehicles', 'meanOccupancy', 'meanSpeed', 'meanTimeLoss', 'meanVehicleNumber', 'nVehEntered', 'nVehLeft', 'nVehSeen', 'sampledSeconds', 'startedHalts']
[INFO] (e) E2 intervals with no vehicles: 0 of 3; attributes holding -1 there: []
[INFO] (e) E2 attributes holding -1 anywhere: {}
[INFO] (f) statistic-output: performance(clockBegin, clockEnd, clockDuration, traciDuration, realTimeFactor, vehicleUpdatesPerSecond, personUpdatesPerSecond, begin, end, duration); vehicles(loaded, inserted, running, waiting); teleports(total, jam, yield, wrongLane); safety(collisions, emergencyStops, emergencyBraking); persons(loaded, running, jammed); personTeleports(total, abortWait, wrongDest)
[INFO] (f) sumo --version first line: 'Eclipse SUMO sumo 1.28.0'
[PASS] (b) w1: loaded 113, inserted 113, waiting 0; departures due before end 113; inserted + waiting == due: True; loaded - due = 0 (read ahead)
[PASS] (b) w1 end 79800: loaded 79, inserted 77, waiting 0; departures due before end 77; inserted + waiting == due: True; loaded - due = 2 (read ahead)
[PASS] (b) w1-overload: loaded 722, inserted 128, waiting 594; departures due before end 722; inserted + waiting == due: True; loaded - due = 0 (read ahead)
[PASS] (c) end 80100: 3 intervals [(79200.0, 79500.0), (79500.0, 79800.0), (79800.0, 80100.0)]; every interval holds the same 12 edges: True
[INFO] (c) end 80100: E2 intervals [(79200.0, 79500.0), (79500.0, 79800.0), (79800.0, 80100.0)]
[PASS] (c) end 80050: 3 intervals [(79200.0, 79500.0), (79500.0, 79800.0), (79800.0, 80050.0)]; every interval holds the same 12 edges: True
[INFO] (c) end 80050: E2 intervals [(79200.0, 79500.0), (79500.0, 79800.0), (79800.0, 80050.0)]
[PASS] (g) misspelled attribute in a file with a schema declaration: exit 1; "Error: attribute 'excludeEmptyy' is not declared for element 'edgeData'"; SUMO_HOME=/usr/local/lib/python3.12/site-packages/sumo
[INFO] (g) misspelled attribute in a file without a schema declaration: exit 0; ''; SUMO_HOME=/usr/local/lib/python3.12/site-packages/sumo
[INFO] (h) default motorcycle vType: width 0.9 m, length 2.2 m, minGapLat 0.6 m; benchmark sublane points: 0.9 and 0.45
[INFO] (i) w1: 176 conflicts; elements {'minTTC': ['position', 'speed', 'time', 'type', 'value'], 'maxDRAC': ['position', 'speed', 'time', 'type', 'value'], 'PET': ['position', 'speed', 'time', 'type', 'value'], 'conflict': ['begin', 'ego', 'end', 'foe'], 'SSMLog': []}
[INFO] (i) w1: value forms per measure {'minTTC': {'number': 172, 'NA': 4}, 'maxDRAC': {'number': 176}, 'PET': {'NA': 176}}
[INFO] (i) w1-overload: 568 conflicts; elements {'minTTC': ['position', 'speed', 'time', 'type', 'value'], 'maxDRAC': ['position', 'speed', 'time', 'type', 'value'], 'PET': ['position', 'speed', 'time', 'type', 'value'], 'conflict': ['begin', 'ego', 'end', 'foe'], 'SSMLog': []}
[INFO] (i) w1-overload: value forms per measure {'minTTC': {'number': 568}, 'maxDRAC': {'number': 568}, 'PET': {'NA': 568}}
[PASS] (j) meso: 106 vehicles written, 106 arrived, routes with one exit time per edge 106; warnings 0
[PASS] (j) output header carries a generation timestamp: True
FAIL count 0; design-contradicting (a, b, c, g, j): []
```

### Build environment

```
== environment
docker client 29.1.3, engine 29.1.3 (linux/amd64)
Docker VM: 12 CPUs, 7959953408 bytes memory
host Python 3.13.14
```

### Final runs after the PR #7 review fixes (complete output, verbatim)

CI's host steps (`pip install -e "sim[dev]" && ruff check sim && pytest sim/tests -m "not golden"`) through `bash sim/tools/host_checks.sh`. These cover the task 4, 9, 10, 12, 14, 15 and 16 tests again after the files they test changed:

```

[notice] A new release of pip is available: 25.0.1 -> 26.3
[notice] To update, run: pip install --upgrade pip
All checks passed!
........................................................................ [ 37%]
........................................................................ [ 74%]
.................................................                        [100%]
193 passed, 8 deselected in 21.78s
```

CI's golden step with no network: `docker build -t simkit:ci sim -q && docker run --rm --network none simkit:ci pytest -m golden -v`

```
sha256:da976478d92e0ac232ce7f00390d9ba1158202bdc238ac5b90ab7a559caa6d83
============================= test session starts ==============================
platform linux -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0 -- /usr/local/bin/python3.12
rootdir: /opt/simkit
configfile: pyproject.toml
testpaths: tests
collecting ... collected 201 items / 193 deselected / 8 selected

tests/golden/test_golden.py::test_same_seed_twice_is_identical PASSED    [ 12%]
tests/golden/test_golden.py::test_different_seed_changes_tripinfo PASSED [ 25%]
tests/golden/test_golden.py::test_xml_and_parquet_paths 
[golden 3] XML vs Parquet: 4 differing values [('edgedata', 'distance', 2436.09, 2436.08), ('gate_queue', 'max_jam_length_in_meters', 49.5, 49.51), ('gate_queue', 'jam_length_in_meters_sum', 9563.45, 9563.46), ('gate_queue', 'max_jam_length_in_meters', 50.8, 50.81)]
PASSED           [ 37%]
tests/golden/test_golden.py::test_probe_kpis PASSED                      [ 50%]
tests/golden/test_golden.py::test_overload_is_invalid_but_completes PASSED [ 62%]
tests/golden/test_golden.py::test_meso_runs_and_is_deterministic PASSED  [ 75%]
tests/golden/test_golden.py::test_meso_routes_load_as_session_routes PASSED [ 87%]
tests/golden/test_golden.py::test_ssm_conflicts_table PASSED             [100%]

====================== 8 passed, 193 deselected in 8.38s =======================
```
