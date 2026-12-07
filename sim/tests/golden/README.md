# Golden scenario (synthetic test data)

Everything in this folder is a **synthetic test fixture**. It is not a real place, not traffic data, and never a study input (design §13.1). It exists so the golden test can check SUMO semantics, row hashes and the quality gate against values a person can derive by hand.

## Network (`net/`, bundle `inputs/net/golden/v1/`)

- One signalised four-arm junction `C`, with arms to `N`, `S` and `W` (500 m each), and an east arm to `G` (450 m) and on to `E` (50 m).
- The site gate is at `G`. The site access road `GS` (100 m) leaves `G` to `SITE`.
- Every road is two-way, one lane each way, 13.89 m/s (50 km/h). Road length is 2,100 m in one direction.
- Left-hand traffic (`--lefthand true`), as in Malaysia.
- Built from `src/nodes.nod.xml` and `src/edges.edg.xml` with SUMO 1.28.0:

  ```
  netconvert --node-files nodes.nod.xml --edge-files edges.edg.xml --lefthand true --output-file net.net.xml
  ```

  `sim/tools/build_golden.py` runs this inside the image. It strips netconvert's dated header comment and gzips with mtime 0, so a rebuild gives byte-identical files with the same SHA-256s.
- The network is not geo-referenced (`geo_referenced: false`).
- Gate approach `east.a1` of site `golden`: lane `CG_0` (435.60 m long after netconvert), detector from 315.60 m to 435.60 m, the last 120 m before the gate.

## Worlds (`worlds/`)

Every world covers 22:00–22:15 Malaysia time, which is SUMO 79,200–80,100 s (design §5). Each has `depart_range_s` `[79200, 80100]`.

- **`w1`**, sources in `src/w1.rou.xml`:
  - **Background flows** use SUMO's default passenger type, so the seed matters: S→N every 40 s, S→W every 30 s, W→N every 45 s, W→S every 30 s. None uses `NC` or `CG`/`GE`/`GS`.
  - **Free-flow probe** `probe_free`: a `probe_car` (sigma 0, speedDev 0, accel 2.6 m/s², length 5 m) alone on `NC`, from standstill, departing at 79,210 s.
  - **Queue probe**: `q_lorry` (a `probe_lorry`, 12 m, sigma 0) departs at 79,230 s and stops 5 m before the end of `CG_0` for 300 s. `q_car1`–`q_car5` (`probe_car`) depart every 2 s behind it and queue inside the gate detector.
  - **Deliveries**: `lorry_1`–`lorry_3` go W→C→G→site at 79,750, 79,800 and 79,850 s, after the queue probe has cleared.
- **`w1-overload`**, sources in `src/w1-overload.rou.xml`: lorries stop at the ends of `WC` and `SC` for the whole window, while four flows arrive every 5 s behind them. Measured with seeds 1, 2, 3, 7 and 42: 128 inserted, 594 waiting, 4 teleports (3.1%), backlog 82.3%. The quality gate must mark it invalid on both teleports and backlog.

- **`w2-dry`** and **`w2-storm`** (M5b design §11), sources in `src/w2.rou.xml`:
  - `w1`'s four background flows, unchanged, typed `persona.passenger.mix`: the distribution generated from the invented persona library `golden-mix-v0` (`sim/tests/fixtures/scenario/personas/`). `w1`'s inline types are removed, and with them the probes and `w1`'s lorries: M5b's deliveries come from the fleet library.
  - `build_golden.py` runs SUMO 1.28.0 over this demand (seed 1, from 79,200 s until every vehicle arrives) with the persona file `personas.write` makes from `golden-mix-v0`. The world keeps the vehroute output, with exit times and speed factors, sorted by departure and stripped of its header comment. So each vehicle carries its drawn member type and speed factor (R2.5): 103 vehicles, departing 79,200–80,080 s.
  - The two worlds hold byte-identical routes. Their manifests differ only in `condition`: `dry` and `golden-storm-v0`.
  - A session loads them next to its own persona file, which defines the member types: the routes define no type.

## Tools

- `sim/tools/build_golden.py`: rebuilds `net/` and `worlds/` from `src/` (and, for the w2 worlds, the persona fixture):

  ```
  docker run --rm --network none -v "$PWD/sim/tests:/s" -v "$PWD/sim/tools:/t:ro" simkit:dev python /t/build_golden.py /s/golden
  ```
- `sim/tools/check_bundles.py`: checks every manifest hash and runs SUMO over each world (task 5), with the golden persona file for the w2 worlds. The w2 worlds need the scenario fixtures, so mount `sim/tests`:

  ```
  docker run --rm --network none -v "$PWD/sim/tests:/s:ro" -v "$PWD/sim/tools:/t:ro" simkit:dev python /t/check_bundles.py /s/golden
  ```

  M2's task 5 command, which mounts only this folder, still checks every hash and skips the w2 worlds' SUMO run with a SKIP line.
- `src/w2.personas.sha256`: the SHA-256 of the persona fixture the w2 worlds were drawn from, written by `build_golden.py`. A host test fails if the fixture changes without a rebuild.
- `expected.yaml`: expected probe KPIs, with tolerances and derivations (task 17).
