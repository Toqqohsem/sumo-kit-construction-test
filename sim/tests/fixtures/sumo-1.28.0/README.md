# Recorded SUMO 1.28.0 outputs (test fixtures)

These are real outputs of the pinned SUMO 1.28.0 (`simkit:dev`, task 11). They come from configs that `simkit assemble` generated on the golden store, so detector ids, file names and options are the ones simkit really writes. The unit tests normalise them, and the `fake_sumo` fixture replays them, so `simkit run` is tested end to end on a host without SUMO.

All inputs are synthetic (see `sim/tests/golden/README.md`).

## How they were made

```
bash sim/tools/golden_store.sh <store>
docker run --rm --network none -v <store>:/data -v "$PWD/sim/tests/fixtures/sumo-1.28.0:/out" \
  -v "$PWD/sim/tools:/t:ro" simkit:dev bash /t/record_fixtures.sh /data /out
```

`fixtures.json` records each case's variant, run config and config SHA-256. `sim/tools/check_fixtures.py` re-assembles every case and confirms the hashes (task 11 verification).

| Case | Variant | Run config | Contents |
| --- | --- | --- | --- |
| `w1-xml` | `fe241ffbd111` (w1, seed 1) | packaged | XML tripinfo, edgedata, gate_queue; stats |
| `w1-parquet` | `fe241ffbd111` | `golden/configs/parquet.yaml` | direct-Parquet tripinfo, edgedata, gate_queue; stats (XML) |
| `w1-ssm-xml` | `fe241ffbd111` | `golden/configs/ssm.yaml` | as `w1-xml`, plus `conflicts.xml` (SSM on every vehicle) |
| `w1-overload-xml` | `3b91b6f5487d` (w1-overload, seed 1) | packaged | outputs of the run with teleports and backlog |
| `meso-w1` | — (world config) | packaged | `--mesosim` run on the golden network with w1's routes: `vehroutes.xml` with exit times |

`sumo.log` is SUMO's console output for each case. SUMO's own output files keep their generated header comments, so these fixtures are compared by rows, never by bytes.

## Edited copies (`edited/`)

Copies of the files above with values edited to cross a threshold or break a shape rule, for the integrity and gate tests (task 14). Each file is named for its edit. These are not SUMO output.
