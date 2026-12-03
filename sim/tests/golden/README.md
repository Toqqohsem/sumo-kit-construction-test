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

Both worlds cover 22:00–22:15 Malaysia time, which is SUMO 79,200–80,100 s (design §5). Each has `depart_range_s` `[79200, 80100]`.

- **`w1`**, sources in `src/w1.rou.xml`:
  - **Background flows** use SUMO's default passenger type, so the seed matters: S→N every 40 s, S→W every 30 s, W→N every 45 s, W→S every 30 s. None uses `NC` or `CG`/`GE`/`GS`.
  - **Free-flow probe** `probe_free`: a `probe_car` (sigma 0, speedDev 0, accel 2.6 m/s², length 5 m) alone on `NC`, from standstill, departing at 79,210 s.
  - **Queue probe**: `q_lorry` (a `probe_lorry`, 12 m, sigma 0) departs at 79,230 s and stops 5 m before the end of `CG_0` for 300 s. `q_car1`–`q_car5` (`probe_car`) depart every 2 s behind it and queue inside the gate detector.
  - **Deliveries**: `lorry_1`–`lorry_3` go W→C→G→site at 79,750, 79,800 and 79,850 s, after the queue probe has cleared.
- **`w1-overload`**, sources in `src/w1-overload.rou.xml`: lorries stop at the ends of `WC` and `SC` for the whole window, while four flows arrive every 5 s behind them. Measured with seeds 1, 2, 3, 7 and 42: 128 inserted, 594 waiting, 4 teleports (3.1%), backlog 82.3%. The quality gate must mark it invalid on both teleports and backlog.

## Tools

- `sim/tools/build_golden.py`: rebuilds `net/` and `worlds/` from `src/`.
- `sim/tools/check_bundles.py`: checks every manifest hash and runs SUMO over each world (task 5).
- `expected.yaml`: expected probe KPIs, with tolerances and derivations (task 17).
