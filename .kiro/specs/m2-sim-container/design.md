# M2 Simulation container: design

Stage 40 (plan, part 1). This design implements the requirements (R1–R13), decisions (D1–D12) and open questions (OQ-1–OQ-17) in `requirements.md`.

Sources:
- Facts marked "read 3 Dec 2026" were checked that day against PyPI, the GitHub container registry's manifest and config for the official image, the SUMO documentation (Downloads, TabularOutputs, StatisticOutput, TripInfo, edgeData, lane-area detectors, Meso, SSM device, Randomness, ChangeLog) and the AWS ECS task-metadata v4 documentation.
- Task 6 confirms everything else about SUMO behaviour in the pinned image, before anything relies on it.

## 1. Overview

One container image runs one session variant per invocation:

```
simkit run --store file:///data --study-id <id> --variant-id <id>
  1. resolve      read the variant line; check its id; load the packaged run config; read SUMO version and image digest
  2. fetch        copy the network bundle and the world bundle into the run directory; check hashes, versions, time coverage, geo flag
  3. cut          session_network() and cut() hooks: identity in M2 (D11), M4b's sub-network and cutRoutes.py later
  4. assemble     window -> begin/end; hook files; edgedata.add.xml, gates.add.xml; SSM options if on; run.sumocfg
  5. simulate     sumo -c run.sumocfg (console output to sumo.log)
  6. collect      read outputs (XML by default; direct Parquet only where proven, D9) into fixed-schema Arrow tables
  7. check        integrity checks (hard failures), then the quality gate (report-only), including the cut-boundary hook
  8. write        results/<table>/study_id=<id>/<variant_id>.parquet for each table
  9. record       runs/study_id=<id>/<variant_id>.json, last
```

- Steps 1–4 never start SUMO when an input is wrong.
- Steps 6–7 never write a run record when an output is wrong.
- Step 9 runs only after every table is stored.

Separately, `simkit assemble --model meso` writes a world configuration (§6.3), which the golden test runs to prove MESO works in the image (R4, D12).

## 2. Decision 1: the image base (irreversible, task 1)

AGENTS §3 lets M2 choose between the official image and the `eclipse-sumo` wheel. Every later digest, fixture and measurement depends on the choice.

| | A: official image | B: wheel on `python:3.12-slim` |
| --- | --- | --- |
| Source (read 3 Dec 2026) | `ghcr.io/eclipse-sumo/sumo:1.28.0`, index digest `sha256:b1298d1fd18244022db4da6498a2e842295c8014147ec78102270eaeb24449cb`; amd64 manifest `sha256:e59ad7fbc8091dea8f7bacd730bf9965b4e7281caddf4cf6849fa901ce53ef48` | `eclipse-sumo==1.28.0`, the `manylinux_2_28_x86_64` wheel (148.5 MB), plus `sumo-data==1.28.0` (16.3 MB) |
| OS and Python | Ubuntu 22.04 (SUMO's Docker page). Its build installs packages with the system `pip3`, which is Python 3.10 on 22.04 | Debian slim; Python 3.12 |
| Parquet | Built against Apache Arrow and Parquet 23 (`libarrow2300`, `libparquet2300` in the image's build step) | SUMO's Downloads page says the manylinux_2_28 wheels "have full feature support (including GDAL, Parquet…)". Task 1 confirms. |
| GUI libraries | Included (OpenSceneGraph, FFmpeg) | None (Downloads page) |
| Size | 1.6 GB compressed for amd64 (sum of registry layer sizes) | Measured in task 1 |
| Pinning | Image by digest | Base image by digest; wheel file by hash |

Two pinning traps:
- `eclipse-sumo` 1.28.0 requires `sumo-data>=1.28.0`, which has no upper bound. The lock must pin `sumo-data==1.28.0` by hash.
- PyPI also carries a `manylinux2014` wheel for 1.28.0, and the Downloads page does not say that wheel supports Parquet. The lock pins only the hash of the `manylinux_2_28` file, so pip cannot pick the other one.

**Decision rule.** Task 1 records the evidence and the outcome in `docs/50-implementations/m2-sim-container.md`.

1. A candidate qualifies only if three things all hold under `docker run --network none`:
   - `sumo --version` reports 1.28.0;
   - a short microscopic probe runs;
   - a short `--mesosim` probe runs (R1.8).
2. If B qualifies, choose B. If B's direct Parquet output fails, B still qualifies, because XML is the default path anyway (D9). The cost is conversion time, which task 19 measures.
3. If only A qualifies, **stop and ask** (Needs attention). A needs Python 3.12 added to Ubuntu 22.04, which is a deviation from a plain pinned base.
4. If neither qualifies, stop and ask.

Why B is preferred:
- It meets the Python 3.12 pin with no extra installs.
- Every Fargate task pulls the image, so image size is start-up time.
- It carries no GUI libraries.

**Platform:** `linux/amd64` (OQ-11). The Dockerfile states it with `--platform`, so a build on an ARM laptop targets the same platform as CI. Image builds are not reproducible down to the digest, which is why each run records the digest it ran.

## 3. Files

```
sim/
  Dockerfile                  base pinned by digest; no ENTRYPOINT; WORKDIR /opt/simkit; SUMO_HOME set
  .dockerignore
  pyproject.toml              simkit package; Python ==3.12.*; console script; package data; ruff and pytest config
  requirements.lock           image-only pins with hashes: eclipse-sumo, sumo-data, simkit's deps, pytest
  simkit/
    __init__.py               __version__
    cli.py                    `simkit run | assemble | schema | variant-id | version`
    models.py                 RunInput, RunRecord, RunConfig, NetworkManifest, WorldManifest (pydantic v2)
    ids.py                    canonical JSON, variant_id()
    timewin.py                window <-> SUMO seconds (UTC+8)
    rng.py                    seeded Python RNGs per purpose
    config.py                 load the run config; hash
    run-config.yaml           the packaged run config (package data)
    store.py                  Store protocol; LocalStore (file://)
    bundles.py                fetch and verify the network and world bundles
    hooks.py                  session_network, cut, cut_boundary, personas, deliveries, closures, condition, render
    assemble.py               session config (micro) and world config (meso, §6.3)
    runner.py                 start SUMO, capture console, map exit codes, handle SIGTERM
    provenance.py             SUMO version; image digest
    outputs/
      schemas.py              the five table schemas: single source for scenarios/schema/tables/
      xml_readers.py          tripinfo, edgeData, E2, statistics, SSM XML -> Arrow
      parquet_readers.py      SUMO direct Parquet -> Arrow (column mapping)
      vehroute.py             vehroute XML -> rows, for the MESO proof's row hash
      normalize.py            fixed schema, types, sentinels, rounding, sort
      writer.py               deterministic Parquet writer
      rowhash.py              row hash
    integrity.py              missing outputs, row-count and format-warning checks
    gate.py                   quality gate
    record.py                 build and write the run record
    logs.py                   JSON-lines logger
    schema_export.py          writes scenarios/schema/*
  tests/
    conftest.py               fake `sumo` fixture for host tests
    unit/                     one test file per simkit module
    unit/expected/            expected generated files for test_assemble.py
    fixtures/sumo-1.28.0/     real outputs recorded in the image from simkit-assembled configs (task 11)
    fixtures/sumo-1.28.0/edited/   copies with values edited to cross thresholds (named for the edit)
    fixtures/ecs-task-metadata-v4.json
    golden/
      README.md               how the network was built; what each probe checks; all data synthetic
      net/                    network bundle: plain XML sources, net.net.xml.gz, manifest.json, sites/golden/gates.json
      worlds/w1/              synthetic world bundle: routes with exit times for the main scenario
      worlds/w1-overload/     overloaded world for the invalid-run test
      expected.yaml           expected KPI values, tolerances and derivations
      test_golden.py          @pytest.mark.golden
  tools/
    candidates/a/Dockerfile   task 1 probe candidates, kept so the probe can be re-run
    candidates/b/Dockerfile
    probe_image.sh            task 1 probe; reused by the weekly SUMO-bump task
    check_options.sh          every option in §6 against `sumo --help`
    confirm_semantics.py      task 6 checks of SUMO output semantics
    check_bundles.py          verifies bundle hashes and runs SUMO over a world's window (task 5)
    golden_store.sh           lays out the golden bundles as a local store
    check_fixtures.py         confirms recorded fixtures match simkit-assembled configs (task 11)
  bench/
    build_bench.sh            synthetic benchmark network and demand (never a study input)
    run_bench.py              runs the benchmark and prints measurements
scenarios/schema/
  run-input.schema.json, run-record.schema.json, run-config.schema.json
  network-manifest.schema.json, world-manifest.schema.json
  tables/{tripinfo,edgedata,gate_queue,stats,conflicts}.json
  variant-id-vectors.json     inputs and expected ids, for M4's expand Lambda tests
docs/50-implementations/m2-sim-container.md
docs/60-evidence/m2-sim-container.md
```

What lives where:
- **`eclipse-sumo` and `pytest` are image-only.** The image installs them from `requirements.lock`. The `simkit` package does not depend on them, so the CI host can run `pip install -e "sim[dev]"` and the unit tests without SUMO.
- **`scenarios/schema/` is outside the Docker build context** (`docker build sim`), so nothing in the image reads it. At run time simkit uses its Python models and `outputs/schemas.py`. The files in `scenarios/schema/` are exports for other modules: M1 builds the Glue tables from `tables/` (M1 design §6). A host-only unit test checks the files match the models.
- **`pyproject.toml`** declares the console script (`simkit = "simkit.cli:main"`) and `run-config.yaml` as package data.

## 4. Interfaces

### 4.1 Command line

| Command | Purpose |
| --- | --- |
| `simkit run --store URI --study-id ID --variant-id ID [--workdir DIR]` | One session run. `--workdir` defaults to `/tmp/simkit/<variant_id>`. |
| `simkit run … --run-config PATH` | For tests and local experiments only (D4). The record gets `run_config_source: "override"`, and M4 should refuse to publish it. |
| `simkit assemble --store URI --study-id ID --variant-id ID --workdir DIR` | Steps 1–4 only. Leaves `run.sumocfg` and its inputs in `DIR`. Used to record fixtures (task 11) and for debugging. |
| `simkit assemble --model meso --network DIR --routes FILE --begin S --end S --seed N --workdir DIR` | Writes a world configuration (§6.3). Used by the MESO golden test. M4b builds its world runner on it. |
| `simkit schema --out DIR` | Regenerate `scenarios/schema/`. |
| `simkit variant-id` | Read one variant JSON on stdin and print its id. |
| `simkit version` | Print the simkit and SUMO versions. |

The image has **no ENTRYPOINT**. CI runs `docker run --rm simkit:ci pytest -m golden`, and an ENTRYPOINT would turn that into `simkit pytest -m golden`. The ECS task definition (M1) leaves the command to M4, which sets it per run. The default `CMD` is `simkit --help`.

Local run (R13). The image's user is non-root, so pass your own uid for a writable bind mount:

```
docker run --rm --network none --user "$(id -u):$(id -g)" -v "$PWD/data:/data" \
  -e SIMKIT_IMAGE_DIGEST=local simkit:dev \
  simkit run --store file:///data --study-id golden --variant-id <id>
```

### 4.2 Store

The store root mirrors the bucket layout in FS › Architecture › Storage layout, so a local folder and the bucket hold the same keys:

```
<root>/inputs/net/<region>/<version>/...
<root>/worlds/<world_id>/...
<root>/studies/<study_id>/variants.jsonl
<root>/results/<table>/study_id=<study_id>/<variant_id>.parquet
<root>/runs/study_id=<study_id>/<variant_id>.json
```

```python
class Store(Protocol):
    def exists(self, key: str) -> bool: ...
    def read_bytes(self, key: str) -> bytes: ...
    def download(self, key: str, dest: Path) -> None: ...
    def put_file(self, key: str, src: Path) -> None: ...   # atomic per key
    def put_bytes(self, key: str, data: bytes) -> None: ...
```

- `LocalStore` (`file://`) writes to a temporary name and then calls `os.replace`, so a reader never sees half a file.
- Every `put_*` checks that the key starts with `results/` or `runs/`, and raises otherwise (R2.6). M7 adds `viewer-data/`; M4b's world runner adds `worlds/`. This mirrors the task role (FS › Security and guardrails; M1 design §7).
- The `s3://` store is out of scope (OQ-3). `simkit run` rejects any scheme other than `file` with exit 2.

### 4.3 Input bundles

These are the proposed contracts: M3 for networks (OQ-9), M4b for worlds (OQ-17), and the time base for both (OQ-15).

```
inputs/net/<region>/<version>/
  manifest.json      {"region", "version", "net_file": "net.net.xml.gz",
                      "netconvert_version": "1.28.0", "geo_referenced": true|false,
                      "sites": ["site01"],
                      "sha256": {"net.net.xml.gz": "...", "sites/site01/gates.json": "..."}}
  net.net.xml.gz
  sites/<site>/gates.json   [{"id": "north.a1", "gate": "north",
                              "lanes": ["e12_0", "e13_0"], "pos": 0.0, "end_pos": 120.0}]

worlds/<world_id>/
  manifest.json      {"world_id", "region", "network_version", "population_version", "condition", "seed",
                      "sumo_version", "time_base": "seconds-since-0000-MYT",
                      "depart_range_s": [72000, 108000],
                      "routes_file": "routes.rou.xml.gz", "sha256": {"routes.rou.xml.gz": "..."}}
  routes.rou.xml.gz  SUMO vehroute output with exit times (M4b); a hand-written route file in the golden worlds
```

**Network bundle.**
- `sites/<site>/gates.json` holds one entry per gate approach of that site. Gates name lanes, and lane ids belong to one network version, so the gates sit inside the network bundle.
- `lanes` is a continuous lane sequence ending at the gate, as SUMO's `laneAreaDetector lanes=` requires. `pos` is on the first lane, `end_pos` on the last. simkit writes the detectors itself (§6.2), so output file names and the period stay under simkit's control.
- simkit checks every file's SHA-256 against the manifest, and exits 2 on a mismatch: inputs are immutable once versioned (AGENTS §8).
- simkit compares `geo_referenced` with the network file (`sumolib` reads its `<location>` projection), and exits 2 if they disagree (R2.8). M7 relies on the flag before it uses `--fcd-output.geo`.
- simkit exits 2 if the variant's site is not in `sites`.

**World bundle** (R2.4, R2.7, R2.9):
- simkit refuses a world whose `network_version` or `population_version` differs from the variant's. Routes built for another network lose vehicles or fail in ways that are easy to miss.
- It refuses a `time_base` other than the one in §5.
- It refuses a routes file whose actual departures fall outside `depart_range_s`. Departures here means vehicles, trips, and flow `begin`/`end`, read by streaming the file.
- It refuses a run whose interval `[begin, end)` is not inside `depart_range_s`. This catches post-midnight traffic written as 0 to 14,400 s, which SUMO would drop without a word.
- simkit does not recompute `world_id`. M4b computes it from the inputs FS › Scale names, and the record carries it.

### 4.4 Run input (one line of `variants.jsonl`)

```python
class Window(BaseModel):            # Malaysia local time, "HH:MM"
    start: str
    end: str

class Scenario(BaseModel):
    region: str                     # e.g. "klang-valley"
    network_version: str            # inputs/net/<region>/<version>
    population: str                 # population version (M5a); must equal the world's
    site: str                       # a site listed in the network manifest
    window: Window
    world_id: str                   # resolved by M4's expand step (FS › Scale)
    condition: str = "dry"          # D10

class DeliveryRun(BaseModel):       # resolved scalars; M5b implements
    fleet: str
    count: int
    origin: str
    gate: str
    first_departure: str            # "HH:MM", Malaysia local time
    headway_min: float

class ClosureRun(BaseModel):
    id: str
    enabled: bool

class RunInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    study_id: str                   # D6
    variant_id: str                 # 12 lowercase hex characters
    seed: int                       # 0 .. 2**31 - 1
    baseline: bool = False
    scenario: Scenario
    personas: str | None = None
    deliveries: list[DeliveryRun] = []
    closures: list[ClosureRun] = []
    render: bool = False
```

**`variant_id`** (R2.2, D5):
- `params = model.model_dump(mode="json", exclude={"study_id", "variant_id", "render"}, exclude_defaults=True)`
- `canonical = json.dumps(params, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")`
- `variant_id = sha1(canonical).hexdigest()[:12]`

`scenarios/schema/variant-id-vectors.json` pins at least ten input/id pairs, which M4's expand Lambda must reproduce even if it does not import simkit. The vectors include:
- non-ASCII text;
- floats such as `6.0`;
- a baseline variant;
- a field set explicitly to its default (`condition: "dry"`);
- a `render: true` twin of another vector, with the same id.

### 4.5 Hooks

```python
class RunContext:  # workdir, network bundle, world bundle, site gates, sim begin/end, rng factory, run config
    ...

def session_network(run: RunInput, ctx: RunContext) -> Path        # M2: the bundle network (D11); M4b: the sub-network
def cut(run: RunInput, ctx: RunContext, net: Path) -> list[Path]    # M2: the world routes file as-is; M4b: cutRoutes.py
def cut_boundary(run: RunInput, ctx: RunContext, tables) -> GateCheck | None  # M2: None -> "not_evaluated"; M4b
def personas(run: RunInput, ctx: RunContext) -> list[Path]          # vTypes; M5b
def deliveries(run: RunInput, ctx: RunContext) -> list[Path]        # route files; M5b
def closures(run: RunInput, ctx: RunContext) -> list[Path]          # additional files; M3/M5b
def condition(run: RunInput, ctx: RunContext) -> list[Path]         # M2: [] for "dry" (D10); M5b
def render(run: RunInput, ctx: RunContext) -> RenderSpec            # FCD settings; M7
```

In M2:
- `personas`, `deliveries`, `closures` and `render` return nothing when the variant does not ask for them, and raise `Unsupported` (exit 2) when it does (R3.8).
- `condition` returns nothing for `dry` and raises `Unsupported` for anything else.
- Later modules replace the bodies. The call sites in `assemble.py` and `gate.py` stay.

### 4.6 Run config (`sim/simkit/run-config.yaml`, packaged in the image; D4)

```yaml
edgedata_period_s: 300            # FS workload brief: 72 intervals over a 6-hour window
gate_detector_period_s: 300       # OQ-13: aligned with edgeData until answered
lateral_resolution_m: null        # null = SUMO default; OQ-6
sumo_output_format: xml           # D9; parquet only if task 17 proves equal tables
output_round_decimals: 2          # D9; SUMO's default --precision
tripinfo_write_unfinished: true   # OQ-5
ssm:
  device_probability: null        # null = off; OQ-16 (golden test sets 1.0 through --run-config)
  measures: [TTC, DRAC, PET]      # FS › Driver personas › What is recorded per vehicle
  thresholds: null                # null = SUMO defaults (sumo.md › Outputs)
quality_gate:
  mode: report-only
  max_teleport_share: 0.01        # FS quality gate
  max_backlog_share: 0.02         # FS quality gate (D1)
  max_collisions: 0               # FS quality gate; OQ-4
log_tail_lines: 20
```

The run record carries the SHA-256 of the canonical JSON of the config used, and whether that config was the packaged one (R8.6).

## 5. Time convention (R3.3; OQ-15)

- SUMO time `t` (seconds) = seconds since 00:00 Malaysia time (UTC+8) on the study's notional day.
- `begin` = `hh*3600 + mm*60` of `window.start`. `end` is computed the same way from `window.end`, plus 86,400 when `end <= start` (the window crosses midnight). Equal start and end is invalid input (exit 2).
- Example: 22:00 to 04:00 gives begin 79,200 and end 100,800.
- World routes use the same base (§4.3), so post-midnight departures run from 86,400 upward. This binds M4b's exit times and M5a's `depart_time`.
- Tables keep SUMO seconds. For wall-clock time: local time = 00:00 +08:00 + `t`, and UTC = local time minus 8 hours. `timewin.py` provides both directions for M5a, M5b and M6.
- No conversion reads the container's time zone. The image sets `TZ=UTC`, and a unit test repeats the conversions under other `TZ` values to prove they make no difference.
- Warm-up: none until OQ-1 is answered (`warmup_s: 0` in the run record).

## 6. SUMO configuration

### 6.1 Session options simkit sets (R3.10)

Defaults below come from SUMO's option reference (read 3 Dec 2026). Task 6 confirms each against `sumo --help` in the pinned image.

| Option | Value | Why | SUMO default |
| --- | --- | --- | --- |
| `--net-file` | the network from `session_network()` | input | — |
| `--route-files` | `cut()` files, then hook files, in a fixed order | input | — |
| `--additional-files` | `edgedata.add.xml`, `gates.add.xml`, then hook files | outputs (§6.2) | — |
| `--begin`, `--end` | from the window (§5) | R3.3 | 0, -1 |
| `--seed` | variant seed | R3.2 | 23423 |
| `--tripinfo-output` | `tripinfo.xml` (or `.parquet`, D9) | trip records | off |
| `--tripinfo-output.write-unfinished` | `true` (OQ-5) | vehicles still travelling at the end stay visible (AGENTS §9, insertion backlog) | false |
| `--statistic-output` | `stats.xml` (always XML) | teleports; loaded, inserted and waiting vehicles; collisions | off |
| `--no-step-log` | `true` | the per-step progress log is console noise and CloudWatch cost (FS › Cost drivers) | false |
| `--lateral-resolution` | only when `lateral_resolution_m` is set | R3.5 | off |
| `--output.column-header` | `full`, only on the direct-Parquet path | unambiguous column names; SUMO 1.28.0 changed the meaning of the default `auto` (TabularOutputs page) | `auto` |
| `--device.ssm.probability` | `ssm.device_probability`, only when set | R3.7 | 0 (off) |
| `--device.ssm.measures` | `"TTC DRAC PET"`, only when SSM is on | R3.7 | SUMO's default set |
| `--device.ssm.thresholds` | only when `ssm.thresholds` is set | OQ-16 | SUMO defaults |
| `--device.ssm.file` | `conflicts.xml`, only when SSM is on | R3.7 | — |

Deliberately not set:
- `--time-to-teleport` (default 300 s), `--step-length`, `--threads`, `--random`.
- `--precision` (default 2). At this default, SUMO's Parquet floats are 32-bit (TabularOutputs page); see D9.
- `--collision.*` (OQ-4), `--human-readable-time`, `--route-steps`.
- `--xml-validation`. The option reference gives the default as `local`, which validates against the schemas installed with SUMO, found through `SUMO_HOME`; so the Dockerfile sets `SUMO_HOME` (R1.7). Task 6 proves validation is active offline: a deliberately misspelled attribute must fail the run under `--network none`.

The SSM option names above are written from the SUMO documentation. Task 6 confirms them, and also the device's output element and attribute names (sumo.md › Outputs).

`run.sumocfg` uses paths relative to the run directory, so its hash does not depend on where the run directory is.

### 6.2 Generated additional files

```xml
<!-- edgedata.add.xml -->
<additional>
    <edgeData id="edges" file="edgedata.xml" period="300"/>
</additional>

<!-- gates.add.xml: one detector per gates.json entry of the variant's site, sorted by id -->
<additional>
    <laneAreaDetector id="gate.north.a1" lanes="e12_0 e13_0" pos="0.00" endPos="120.00"
                      period="300" file="gate_queue.xml"/>
</additional>
```

- On the direct-Parquet path, the `file` attributes end in `.parquet`.
- Detector thresholds (`timeThreshold`, `speedThreshold`, `jamThreshold`) stay at SUMO's defaults: 1 s, 5/3.6 m/s and 10 m. The run record lists them.
- `excludeEmpty` stays at its default (`false`), so edges without traffic are still written.
- Generated XML uses a fixed attribute order and fixed float formatting (`f"{x:.2f}"`), with no comments or timestamps.

### 6.3 World configuration (MESO proof; R4, D12)

`simkit assemble --model meso` writes `world.sumocfg` with:

| Option | Value | Why | SUMO default |
| --- | --- | --- | --- |
| `--mesosim` | `true` | worlds run MESO (FS › Scale; sumo.md › Worlds) | false |
| `--meso-junction-control` | `true` | urban networks; junction control is off by default and suited mainly to motorways (FS › Scale › MESO settings and limits) | false |
| `--vehroute-output` | `vehroutes.xml` | routes for `cutRoutes.py` (FS › Scale › The cut step, step 1) | off |
| `--vehroute-output.exit-times` | `true` | session departure times come from exit times | false |
| `--tripinfo-output`, `--statistic-output`, edgeData | as §6.1 and §6.2 | world travel times and counters | off |
| `--net-file`, `--route-files`, `--begin`, `--end`, `--seed`, `--no-step-log` | as §6.1 | | |

A world configuration has no `gates.add.xml`, no `--lateral-resolution` and no SSM options (R4.2): MESO has no lane-area detectors and no sublane model. `simkit run` refuses `model: meso` with exit 2 (R4.4). The world runner, its S3 keys and its cache are M4b's.

**Proof** (golden test 6, §13.1). The test runs SUMO on the golden network's `world.sumocfg` twice, with the same seed, under `--network none`, and asserts:
- both runs exit 0;
- `vehroute.py` parses each `vehroutes.xml` into rows (vehicle id, depart, route edges, exit times), and the two row hashes are equal. The rows are hashed, not the files, because SUMO writes a header comment with the generation date into every output file;
- every vehicle that arrived has one exit time per route edge;
- the configuration contains no `laneAreaDetector`, `lateral-resolution` or `device.ssm` entry.

## 7. Tables (data contracts; R5)

General rules:
- The partition key `study_id` comes from the key path and is **not** a column. Athena's `CREATE TABLE` rejects a partition column that repeats a table column's name.
- Every table has a `variant_id` column.
- Column names are the SUMO attribute in snake_case. An Athena reserved word gets a `_veh` suffix: today only `left` becomes `left_veh`. Each schema file maps every column to its SUMO attribute and unit.
- **Missing attributes.** An attribute SUMO did not write becomes null, or 0 where SUMO documents absence as zero (edgeData writes `teleported` and `vaporized` "only when #veh > 0").
- **Sentinels (D7).** A value SUMO writes as -1 to mean "no value" becomes null, in the columns task 6 lists. Each such column is marked `"sentinel": -1` in its schema file.
- **Rounding (D9).** Every float64 is rounded to `output_round_decimals` on both paths, so XML and Parquet normalise to the same values. With the default 1-second step, rounding to 2 decimals never changes a time.
- Times are SUMO seconds under §5, and units are SUMO's.
- Types use the names in M1's contract (M1 design §6): `string`, `int64`, `int32`, `float64`, `float32`, `bool`.
- The column lists below come from the SUMO 1.28 documentation (read 3 Dec 2026). Task 6 fixes the final lists from real 1.28.0 output and records every difference.

**`tripinfo`**: one row per vehicle; sort key `vehicle_id`.

| Column | Type | Unit | SUMO attribute |
| --- | --- | --- | --- |
| variant_id | string | — | — |
| vehicle_id | string | — | id |
| vtype | string | — | `vType` or `vtype`: the docs table and the output disagree in places; task 6 settles it |
| depart, depart_delay, arrival, duration, waiting_time, stop_time, time_loss | float64 | s | depart, departDelay, arrival, duration, waitingTime, stopTime, timeLoss |
| depart_pos, arrival_pos, route_length | float64 | m | departPos, arrivalPos, routeLength |
| depart_speed, arrival_speed | float64 | m/s | departSpeed, arrivalSpeed |
| depart_lane, arrival_lane | string | — | departLane, arrivalLane |
| waiting_count, reroute_no | int64 | count | waitingCount, rerouteNo |
| devices | string | — | devices |
| speed_factor | float64 | ratio | speedFactor |
| vaporized | string | — | vaporized |
| finished | bool | — | derived: the vehicle arrived before the end (D7; task 6 confirms how SUMO marks unfinished trips) |

**`edgedata`**: one row per edge per interval; sort key `(interval_begin, edge_id)`.

| Column | Type | Unit | SUMO attribute |
| --- | --- | --- | --- |
| variant_id, interval_id, edge_id | string | — | —, interval id, edge id |
| interval_begin, interval_end | float64 | s | interval begin, end |
| sampled_seconds, traveltime, waiting_time | float64 | s | sampledSeconds, traveltime, waitingTime |
| density | float64 | veh/km | density |
| occupancy | float64 | % | occupancy |
| speed | float64 | m/s | speed |
| flow | float64 | veh/h | flow |
| distance | float64 | m | distance |
| departed, arrived, entered, left_veh, lane_changed_from, lane_changed_to | int64 | count | departed, arrived, entered, left, laneChangedFrom, laneChangedTo |
| teleported, vaporized | int64 | count (0 when absent) | teleported, vaporized |

Known 1.28.0 bug (ChangeLog #18524, fixed after 1.28.0): vehicles that teleport across an edge still count as `entered`/`left` in edgeData. In runs with teleports these two columns over-count. The weekly SUMO-bump task will pick up the fix. Until then, M4 and M6 should not build KPIs on `entered`/`left_veh`.

**`gate_queue`**: one row per detector per interval; sort key `(detector_id, interval_begin)`.

| Column | Type | Unit | SUMO attribute |
| --- | --- | --- | --- |
| variant_id, detector_id, gate | string | — | —, interval id, from `gates.json` |
| interval_begin, interval_end | float64 | s | interval begin, end |
| sampled_seconds, mean_time_loss, mean_halting_duration, max_halting_duration, halting_duration_sum | float64 | s | sampledSeconds, meanTimeLoss, meanHaltingDuration, maxHaltingDuration, haltingDurationSum |
| mean_speed | float64 | m/s | meanSpeed |
| mean_occupancy, max_occupancy | float64 | % | meanOccupancy, maxOccupancy |
| max_jam_length_in_meters, mean_max_jam_length_in_meters, jam_length_in_meters_sum | float64 | m | maxJamLengthInMeters, meanMaxJamLengthInMeters, jamLengthInMetersSum |
| max_jam_length_in_vehicles, jam_length_in_vehicles_sum | int64 | vehicles | maxJamLengthInVehicles, jamLengthInVehiclesSum |
| mean_max_jam_length_in_vehicles, mean_vehicle_number | float64 | vehicles | meanMaxJamLengthInVehicles, meanVehicleNumber |
| n_veh_entered, n_veh_left, n_veh_seen, started_halts, max_vehicle_number | int64 | count | nVehEntered, nVehLeft, nVehSeen, startedHalts, maxVehicleNumber |

Night windows will have many detector intervals with no vehicles. Task 6 records which columns SUMO fills with -1 there; they become null (D7).

**`stats`**: one row per run, from the statistic output.

| Column | Type | Unit | SUMO element.attribute |
| --- | --- | --- | --- |
| variant_id | string | — | — |
| vehicles_loaded, vehicles_inserted, vehicles_running, vehicles_waiting | int64 | count | vehicles.loaded, .inserted, .running, .waiting |
| teleports_total, teleports_jam, teleports_yield, teleports_wrong_lane | int64 | count | teleports.total, .jam, .yield, .wrongLane |
| collisions, emergency_stops | int64 | count | safety.collisions, .emergencyStops |
| trip_count | int64 | count | vehicleTripStatistics.count |
| trip_route_length | float64 | m | vehicleTripStatistics.routeLength |
| trip_speed | float64 | m/s | vehicleTripStatistics.speed |
| trip_duration, trip_waiting_time, trip_time_loss, trip_depart_delay, trip_depart_delay_waiting, trip_total_travel_time, trip_total_depart_delay | float64 | s | vehicleTripStatistics.duration, .waitingTime, .timeLoss, .departDelay, .departDelayWaiting, .totalTravelTime, .totalDepartDelay |
| sim_begin, sim_end | float64 | s | performance.begin, .end |

- With `write-unfinished` on (OQ-5), SUMO's `vehicleTripStatistics` count all inserted vehicles, so the `trip_*` averages include truncated trips. The schema `doc` says so.
- The statistic output's wall-clock values (`clockBegin`, `clockEnd`, `clockDuration`, `realTimeFactor`, `vehicleUpdatesPerSecond`) go to the run record's `timing` block, never to the table (R6.3).

**`conflicts`**: one row per SSM conflict; sort key `(begin, ego_id, foe_id)`. Written only when SSM is on (R3.7). Element and attribute names come from the SUMO SSM documentation, and task 6 confirms them.

| Column | Type | Unit | SUMO element.attribute |
| --- | --- | --- | --- |
| variant_id, ego_id, foe_id | string | — | —, conflict.ego, conflict.foe |
| begin, end | float64 | s | conflict.begin, .end |
| min_ttc_s, min_ttc_time | float64 | s | minTTC.value, minTTC.time |
| max_drac_mps2 | float64 | m/s² | maxDRAC.value |
| max_drac_time | float64 | s | maxDRAC.time |
| pet_s, pet_time | float64 | s | PET.value, PET.time |

A measure SUMO did not compute for a conflict (written as `NA`, or left out) becomes null; task 6 records the exact form. The golden test asserts the schema and the row count only, never values (R10.7, OQ-16).

**Schema files.** `scenarios/schema/tables/<table>.json` uses M1's contract (`table`, `columns[].name`, `columns[].type`, `partition_keys`), plus fields M1 ignores:

```json
{"table": "tripinfo", "schema_version": 1,
 "partition_keys": [{"name": "study_id", "type": "string"}],
 "sort_key": ["vehicle_id"],
 "columns": [{"name": "depart", "type": "float64", "unit": "s", "sumo": "depart",
              "nullable": false, "sentinel": null,
              "doc": "Departure time, SUMO seconds since 00:00 MYT"}]}
```

Columns may be added later. Existing columns are never renamed or retyped; that would need a new table.

## 8. Run record (`runs/study_id=<id>/<variant_id>.json`; R8)

```json
{
  "schema_version": 1,
  "status": "completed",
  "study_id": "klv-site01-night-v1",
  "variant_id": "3f2a9c0d41be",
  "seed": 7,
  "variant": {"...": "the RunInput as read"},
  "inputs": {
    "network": {"region": "klang-valley", "version": "v1", "site": "site01", "geo_referenced": true,
                "sha256": {"net.net.xml.gz": "..."}},
    "world": {"world_id": "...", "population_version": "klv-2024-v1", "condition": "dry",
              "depart_range_s": [72000, 108000], "sha256": {"routes.rou.xml.gz": "..."}},
    "cut": {"session_network": "identity", "cut": "identity"}
  },
  "build": {"sumo_version": "1.28.0", "image_digest": "sha256:...", "image_digest_source": "ecs-metadata",
            "simkit_version": "0.1.0"},
  "sumo": {"model": "micro", "sumocfg_sha256": "...", "run_config_sha256": "...", "run_config_source": "packaged",
           "options": {"--seed": "7"}, "lateral_resolution_m": null, "warmup_s": 0,
           "begin_s": 79200, "end_s": 100800, "output_path": "xml",
           "e2_thresholds": {"time_s": 1, "speed_mps": 1.39, "jam_m": 10},
           "ssm": {"device_probability": null, "measures": ["TTC", "DRAC", "PET"], "thresholds": null}},
  "counts": {"loaded": 0, "inserted": 0, "running": 0, "waiting": 0,
             "teleports": 0, "collisions": 0, "sumo_warnings": 0, "teleport_warnings": 0},
  "tables": {"tripinfo": {"key": "results/tripinfo/study_id=.../<variant_id>.parquet",
                          "rows": 0, "sha256": "...", "row_hash": "..."}},
  "quality_gate": {"mode": "report-only", "valid": true,
                   "checks": [{"name": "teleport_share", "value": 0.0, "threshold": 0.01, "passed": true},
                              {"name": "cut_boundary", "status": "not_evaluated"}]},
  "integrity_warnings": [],
  "timing": {"started_at_utc": "...", "finished_at_utc": "...", "sumo_wall_s": 0.0,
             "total_wall_s": 0.0, "real_time_factor": 0.0, "peak_rss_mb": 0}
}
```

- Everything outside `timing` is a pure function of the run's inputs (R6; P1).
- `build.sumo_version` comes from `sumo --version` at run time, never from a constant.
- **`build.image_digest` (D8):**
  - When `ECS_CONTAINER_METADATA_URI_V4` is set, the digest comes from the container's `ImageID` in the task metadata endpoint. AWS documents that field as "the SHA-256 digest of the image manifest" (read 3 Dec 2026). A `SIMKIT_IMAGE_DIGEST` value is ignored there, with a warning. If the endpoint cannot be read, simkit exits 3.
  - Off ECS, the digest comes from `SIMKIT_IMAGE_DIGEST`, or is `unknown` with a warning.
  - M1's post-merge smoke test records `ImageID`. Comparing it with the pushed digest shows whether it is the platform manifest or the index for the way CDK pushes images.
- The record is validated with the pydantic `RunRecord` model before it is written, so no JSON-Schema library is needed.

## 9. Determinism (R6)

- **Seeds.** The seed goes to `--seed`. Every Python RNG comes from `rng.for_purpose(seed, purpose)`, which returns `random.Random(f"{seed}:{purpose}")`. String seeding uses SHA-512 of the string, so it is stable across processes. The global `random` module is never used. In M2 nothing draws random numbers; the helper exists for M4b and M5b.
- **Environment.** The image sets `TZ=UTC`, `LC_ALL=C.UTF-8` and `PYTHONHASHSEED=0`. The code also sorts explicitly wherever order reaches an output, so correctness never rests on the hash seed.
- **Writing.** Tables are sorted by their sort key and rounded (§7). The writer passes every parameter explicitly, so a change in a library default cannot shift the bytes: `compression="snappy"`, `use_dictionary=True`, `write_statistics=True`, `data_page_version="1.0"`, `version="2.6"`, and one row group per file up to a fixed maximum. A unit test writes the same table twice and compares the bytes, which catches anything time-dependent in the metadata.
- **Row hash.** SHA-256 over the rows in sort-key order, one line per row: `json.dumps([values in schema column order], separators=(",", ":"), ensure_ascii=True, allow_nan=False)`, with lines joined by `\n`. Floats serialise through Python's shortest round-trip `repr`, and NaN is stored as null.
- **Golden checks.** The golden test asserts both row hashes and file SHA-256s (R6.1, R6.2). It also asserts that a different seed gives a different `tripinfo` row hash (R6.4). That last check proves the seed reaches SUMO; without it, a constant seed would pass the identity check too.

## 10. Checks

### 10.1 Integrity (hard failures: exit 5, no run record; R5.5, R5.6, R5.8, D3)

| Check | Rule |
| --- | --- |
| Outputs exist | Every configured output file exists and parses. A table with zero rows is allowed only where the counts below expect zero. |
| tripinfo rows | Equal to the statistic-output figure that task 6 shows matches tripinfo in 1.28.0. With `write-unfinished` on, the documented figure is `vehicleTripStatistics.count`, which then counts every inserted vehicle. Task 6 also checks whether vehicles that never entered appear. |
| edgedata shape | Every interval holds the same set of edges, and the number of intervals equals what `begin`, `end` and `edgedata_period_s` give, with the rule for a partial last interval confirmed in task 6. Not compared with an edge count from the network, because real networks have crossings and walking areas whose treatment the golden network cannot show. |
| gate_queue shape | One row per detector of the variant's site per interval, with the same interval rule. |
| conflicts rows | Equal to the number of `conflict` elements in the SSM output (when SSM is on). |
| Parquet-path warnings | On the direct-Parquet path, any SUMO warning about the output format fails the run (R5.8). |
| Teleport warnings | The count of SUMO "teleporting" warnings in `sumo.log` should agree with `teleports.total`. A mismatch is recorded in `integrity_warnings` and does not fail the run, because log wording is not a contract. |

### 10.2 Quality gate (report-only; R7)

| Check | Value | Invalid when |
| --- | --- | --- |
| `inserted` | `vehicles_inserted` | equal to 0 (D2) |
| `teleport_share` | `teleports_total / vehicles_inserted` (OQ-7) | above `max_teleport_share` |
| `backlog_share` | `vehicles_waiting / (vehicles_inserted + vehicles_waiting)` (D1) | above `max_backlog_share` |
| `collisions` | `collisions` | above `max_collisions` |
| `cut_boundary` | from the `cut_boundary` hook (M4b) | the hook's verdict; `not_evaluated` while no hook is installed (R7.5) |

- `vehicles_loaded` is recorded beside these values. Task 6 shows how `loaded`, `inserted` and `waiting` relate in 1.28.0, including vehicles read ahead of the end.
- A failed check sets `valid: false` with reasons. The run still writes every table and its record, and exits 0 (R7.7).
- `not_evaluated` never counts as passed. M4's summary can tell a session that had no boundary check from one that passed it.

## 11. Errors, exit codes and logs

| Exit | Class | Examples | Retry helps? (for M4) |
| --- | --- | --- | --- |
| 0 | Completed | valid or invalid run | — |
| 1 | Bug | unexpected exception | no |
| 2 | Invalid input | schema error; id mismatch; hash mismatch; version mismatch; world coverage; geo flag; unknown site; unsupported feature or condition; `model: meso`; non-`file` store | no |
| 3 | Missing input | variant line, bundle file or world not found; image digest unreadable on ECS | no |
| 4 | SUMO error | SUMO exited non-zero | rarely |
| 5 | Inconsistent output | missing file; row-count mismatch; Parquet-path format warning | no |
| 6 | Store write failed | disk full; permission denied | yes |
| 143 | Terminated | SIGTERM (for example a Fargate Spot interruption): simkit stops SUMO, writes nothing further and exits 143 | yes |

**Logs** (R8.4, R8.5). JSON lines go to stdout. Every line carries `ts`, `level`, `event`, `study_id`, `variant_id` and `image_digest`. The events:
- `run_started`: simkit and SUMO versions, begin and end.
- `run_completed`: the one summary line, with `valid`, failed checks, counts, rows per table and wall times.
- `run_failed`: exit code, class and a one-line reason. For exit 4 only, it also carries at most `log_tail_lines` lines of SUMO's console output.

SUMO's console output goes to `sumo.log` in the run directory. It is never streamed and never uploaded, because no allowed prefix holds logs. No log line contains XML or table rows. A failed run leaves no S3 record (OQ-14).

## 12. Silent failures and where M2 meets them

| Silent failure | Applies to M2? | Guard |
| --- | --- | --- |
| Teleports (AGENTS §9) | Yes | Statistic output read every run; teleport-share gate; warning cross-check; golden invalid-run test (R10.5) |
| Insertion backlog (AGENTS §9) | Yes | Backlog gate on SUMO's documented `waiting` figure (D1); `write-unfinished` (OQ-5); tripinfo row-count check; world coverage check (R2.7) |
| Experimental Parquet output (AGENTS §9) | Yes | XML by default; Parquet only after the golden equality test; row-count checks; format warnings fail the run |
| `--fcd-output.geo` on a non-geo-referenced network (AGENTS §9) | Prepared for M7 | `geo_referenced` checked against the network file (R2.8) and recorded |
| Unregistered Athena partition (AGENTS §9) | No (M4) | Fixed keys and fixed schemas make registration predictable |
| Best-effort Step Functions logs (AGENTS §9) | Partly | Completed runs leave a record, written last; failed runs leave none (OQ-14) |
| Post-midnight departures dropped | Yes | Time base and coverage checks (§4.3, §5) |
| Routes from another network or population | Yes | World manifest versions checked against the variant (R2.9) |
| Cut boundary "passing" with no check | Yes | `not_evaluated`, never passed (R7.5) |
| Validation silently off | Yes | `SUMO_HOME` set; task 6 proves a misspelled attribute fails offline |
| -1 sentinels averaged as values | Yes | Sentinels become null (D7); `finished` flag in tripinfo |
| Schema drift between runs | Yes | Fixed schemas (§7): edgeData omits `teleported` and `vaporized` when zero |
| SUMO default shifts | Yes | `--output.column-header` set explicitly on the Parquet path; every option listed (§6) |
| edgeData `entered`/`left` over-count in 1.28.0 (#18524) | Yes | Documented in §7 for M4 and M6; fixed by a later SUMO bump |
| MESO output compared byte for byte | Yes | Vehroute rows hashed, not files (§6.3) |

## 13. Testing strategy

| Level | Where it runs | What |
| --- | --- | --- |
| Unit | CI host, no SUMO (`pytest sim/tests -m "not golden"`) | Every simkit module, end to end through a `fake_sumo` fixture (below) |
| Recorded fixtures | Made once in the image (task 11) | Real 1.28.0 outputs of the golden bundles, in XML and (where supported) Parquet, plus SSM output from the SSM variant. They come from configs produced by `simkit assemble`, so detector ids and file names are the ones simkit really generates. Committed with the exact commands. |
| Schema | CI host | `simkit schema` regenerated into a temporary directory equals the committed `scenarios/schema/`, and the variant-id vectors recompute |
| Golden | Inside the image (`pytest -m golden`) | §13.1 |
| Lint | CI host | `ruff check sim` |

The `fake_sumo` fixture puts a Python script named `sumo` on `PATH`. That script:
- answers `--version` with the first line recorded from the real binary in task 6;
- reads `-c run.sumocfg` and copies the recorded fixtures to the configured output paths;
- can be told to exit non-zero, drop a file, truncate one, or emit a format warning.

So `simkit run` is tested end to end on the host.

Rules for every test module (R12.2):
- It imports without SUMO, reads no files at import time, and never reaches outside `sim/`.
- The image runs `pytest -m golden`, which still imports every module under `tests/`.
- The schema test compares with `../scenarios/schema/`, so it reads those files inside the test function and is host-only.

### 13.1 Golden scenario (`sim/tests/golden/`)

The network and worlds are synthetic test fixtures, labelled as such, and are never study inputs.

- **Network bundle.** Hand-written plain XML (nodes and edges) for one signalised four-arm junction, with the gate of site `golden` on one arm, 400 to 600 m from the junction, and under 3 km of road in total. The generated network is committed, and `README.md` records the `netconvert` command and version. The bundle follows §4.3 (`inputs/net/golden/v1/`, with `sites/golden/gates.json`), so the golden runs take the same `simkit run` path as a study.
- **World `w1`.** A hand-written route file in the world bundle's shape, with:
  - background vehicles that use SUMO's default per-vehicle randomness, so the seed matters;
  - two to four lorries to the gate;
  - two probes:
    - **Free-flow probe:** one vehicle of a test vType with `sigma="0"` and `speedDev="0"`, alone on its edge, starting from standstill. Its expected travel time comes from the vType's acceleration and the lane speed. `expected.yaml` records the derivation and the discretisation error of the 1-second step.
    - **Queue probe:** a lorry that stops at the gate for a fixed time, with K test vehicles behind it, inside the detector. Expected `max_jam_length_in_vehicles` and `max_jam_length_in_meters` come from the vehicle lengths and `minGap`.
- **World `w1-overload`.** The same network loaded far beyond what the junction can pass, so vehicles queue past `--time-to-teleport` (default 300 s) and teleport inside the window. No SUMO option changes.
- **Window:** 15 simulated minutes, well under a minute of wall time per run.
- **`expected.yaml`:** for each KPI, the value, tolerance and derivation, plus a `checked_by` field that Ahmad fills in during the build PR review.
- **Tests** (`@pytest.mark.golden`):
  1. Same seed twice on `w1`: equal row hashes and file SHA-256s for all four session tables (R6.1, R6.2, R10.1).
  2. Different seed: different `tripinfo` row hash (R6.4).
  3. Where Parquet is available, the XML path and the Parquet path give equal row hashes after normalisation (R10.4, D9). If they differ, the run config stays on XML and the difference goes in the completion report. This is not a test to loosen.
  4. Probe KPIs within tolerance; every session table non-empty; at least one gate queue (R10.2, R10.3).
  5. `w1-overload`: `valid: false` with a failed `teleport_share` check, exit 0, tables and record written. `cut_boundary` reads `not_evaluated` (R10.5, R7.5).
  6. MESO proof on the golden network with `w1`'s routes (§6.3; R4.3, R10.6).
  7. SSM on (`--run-config` with `device_probability: 1.0`): the `conflicts` table matches its schema, and its row count equals the SSM output's conflict count (R10.7).

## 14. Measurements (R11, task 19)

- **Benchmark network.** `sim/bench/build_bench.sh` runs inside the image. It generates a grid network with `netgenerate`, and demand with SUMO's `randomTrips.py` (found through `SUMO_HOME`) at a fixed seed. The trip period is tuned until the peak number of running vehicles falls between 1,000 and 5,000, the session range in FS › Workload brief. The benchmark is labelled synthetic and never versioned as an input.
- **Measured:**
  - wall time per simulated hour, real-time factor and peak memory, each the median of three runs;
  - XML-to-Parquet conversion time per run;
  - the compressed size of the chosen image (from task 3).
- **Peak memory per run.** Each run is launched from its own fresh Python process, which reports `resource.getrusage(RUSAGE_CHILDREN).ru_maxrss`. One configuration's peak therefore cannot leak into the next.
- **Sublane settings.** First off, then `--lateral-resolution` equal to the width of SUMO's default motorcycle vType, then half of it, with both widths read from the image (task 6). These are measurement points, not a chosen value (OQ-6). SUMO's sublane page says the resolution should be low enough for the narrowest traffic member, and that smaller values cost run time.
- **SSM cost.** Sublane off, SSM off versus `--device.ssm.probability 1` (R11.3). This is an input to OQ-16.
- **Hardware** is stated in the evidence. A laptop or CI runner is not a 1-vCPU Fargate task; the Fargate figure comes from M4's first study. World (MESO) run time and memory on the Klang Valley are M4b's measurement.
