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

