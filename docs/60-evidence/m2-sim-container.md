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

