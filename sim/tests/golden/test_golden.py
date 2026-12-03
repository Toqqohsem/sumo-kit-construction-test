"""Golden tests: real SUMO 1.28.0 inside the image (design §13.1; R4.3, R6, R10).

CI runs them with `docker run --rm simkit:ci pytest -m golden`. They take the same `simkit run`
path a study takes, on the synthetic golden store. The module imports without SUMO, and reads
no files at import time (R12.2).
"""

import json
import subprocess
from pathlib import Path

import pyarrow.parquet as pq
import pytest
import yaml
from conftest import golden_variant, make_golden_store

from simkit import assemble, cli, config
from simkit.outputs import vehroute, xml_readers
from simkit.outputs.schemas import SESSION_TABLES, TABLES

pytestmark = pytest.mark.golden
HERE = Path(__file__).resolve().parent
CONFIGS = HERE / "configs"


@pytest.fixture(autouse=True)
def digest(monkeypatch):
    monkeypatch.delenv("ECS_CONTAINER_METADATA_URI_V4", raising=False)
    monkeypatch.setenv("SIMKIT_IMAGE_DIGEST", "golden-test")


@pytest.fixture(scope="module")
def expected():
    return yaml.safe_load((HERE / "expected.yaml").read_text(encoding="utf-8"))


def run(tmp_path: Path, name: str, variant: dict, run_config: Path | None = None):
    root = make_golden_store(tmp_path / f"store-{name}", [variant])
    work = tmp_path / f"work-{name}"
    code = cli.run_session(root.as_uri(), "golden", variant["variant_id"], work, run_config)
    path = root / f"runs/study_id=golden/{variant['variant_id']}.json"
    rec = json.loads(path.read_text()) if path.exists() else None
    return code, root, rec, work


def table(root: Path, name: str, vid: str):
    return pq.read_table(root / f"results/{name}/study_id=golden/{vid}.parquet")


# 1. Same seed twice: identical row hashes and identical Parquet bytes (R6.1, R6.2, R10.1)
def test_same_seed_twice_is_identical(tmp_path):
    v = golden_variant()
    code_a, root_a, a, _ = run(tmp_path, "a", v)
    code_b, root_b, b, _ = run(tmp_path, "b", v)
    assert code_a == code_b == 0
    for name in SESSION_TABLES:
        assert a["tables"][name]["row_hash"] == b["tables"][name]["row_hash"], name
        assert a["tables"][name]["sha256"] == b["tables"][name]["sha256"], name
        key = a["tables"][name]["key"]
        assert (root_a / key).read_bytes() == (root_b / key).read_bytes(), name
    a.pop("timing"), b.pop("timing")
    assert a == b


# 2. A different seed reaches SUMO: the tripinfo row hash changes (R6.4)
def test_different_seed_changes_tripinfo(tmp_path):
    _, _, one, _ = run(tmp_path, "s1", golden_variant(seed=1))
    _, _, two, _ = run(tmp_path, "s2", golden_variant(seed=2))
    assert one["tables"]["tripinfo"]["row_hash"] != two["tables"]["tripinfo"]["row_hash"]


# 3. XML vs direct Parquet (R10.4, D9): equal tables, or the packaged config must stay on XML
def test_xml_and_parquet_paths(tmp_path, capsys):
    v = golden_variant()
    _, root_x, _, _ = run(tmp_path, "xml", v)
    code, root_p, rec_p, _ = run(tmp_path, "parquet", v, CONFIGS / "parquet.yaml")
    assert code == 0 and rec_p["sumo"]["output_path"] == "parquet"
    differing = []
    for name in SESSION_TABLES:
        x, p = table(root_x, name, v["variant_id"]).to_pylist(), table(root_p, name, v["variant_id"]).to_pylist()
        assert len(x) == len(p), name
        differing += [(name, k, a[k], b[k]) for a, b in zip(x, p, strict=True) for k in a if a[k] != b[k]]
    with capsys.disabled():
        print(f"\n[golden 3] XML vs Parquet: {len(differing)} differing values {differing[:6]}")
    if differing:
        assert config.load().config.sumo_output_format == "xml", "D9: Parquet differs, so XML must stay the default"


# 4. Probe KPIs within tolerance; every session table has rows; at least one gate queue (R10.2, R10.3)
def test_probe_kpis(tmp_path, expected):
    v = golden_variant()
    code, root, rec, _ = run(tmp_path, "probes", v)
    assert code == 0 and rec["quality_gate"]["valid"]
    for name in SESSION_TABLES:
        assert rec["tables"][name]["rows"] > 0, name
    trips = {r["vehicle_id"]: r for r in table(root, "tripinfo", v["variant_id"]).to_pylist()}
    gate = table(root, "gate_queue", v["variant_id"]).to_pylist()

    e = expected["free_flow_duration_s"]
    assert abs(trips[e["vehicle"]]["duration"] - e["value"]) <= e["tolerance"]

    e = expected["queue_max_jam_vehicles"]
    assert abs(max(r["max_jam_length_in_vehicles"] for r in gate) - e["value"]) <= e["tolerance"]

    e = expected["queue_max_jam_meters"]
    assert e["min"] <= max(r["max_jam_length_in_meters"] for r in gate) <= e["max"]

    e = expected["deliveries_finished"]
    assert all(trips[vid]["finished"] is e["value"] for vid in e["vehicles"])


# 5. Overloaded world: invalid by the gate, still exit 0 with tables and record (R10.5, R7.5)
def test_overload_is_invalid_but_completes(tmp_path):
    v = golden_variant(world="w1-overload")
    code, root, rec, _ = run(tmp_path, "overload", v)
    checks = {c["name"]: c for c in rec["quality_gate"]["checks"]}
    assert code == 0 and rec["quality_gate"]["valid"] is False
    assert checks["teleport_share"]["status"] == "failed"
    assert checks["cut_boundary"]["status"] == "not_evaluated"
    for name in SESSION_TABLES:
        assert (root / rec["tables"][name]["key"]).is_file()


# 6. MESO proof on the golden network (R4.3, R10.6; design §6.3)
def test_meso_runs_and_is_deterministic(tmp_path):
    cfg = config.load().config
    net, routes = HERE / "net" / "net.net.xml.gz", HERE / "worlds" / "w1" / "routes.rou.xml.gz"
    hashes = []
    for name in ("m1", "m2"):
        work = tmp_path / name
        path = assemble.assemble_world(net, routes, 79200, 80100, 1, cfg, work)
        text = path.read_text()
        for forbidden in ("laneAreaDetector", "lateral-resolution", "device.ssm"):
            assert forbidden not in text
        res = subprocess.run(["sumo", "-c", path.name], cwd=work, capture_output=True, text=True)
        assert res.returncode == 0, res.stdout[-1000:] + res.stderr[-1000:]
        arrived, complete = vehroute.complete_exit_times(work / "vehroutes.xml")
        assert arrived > 0 and complete == arrived
        hashes.append(vehroute.rows_hash(work / "vehroutes.xml"))
    assert hashes[0] == hashes[1]


# 6b. The world's routes load back as session routes (the identity cut): sorted, nothing skipped
def test_meso_routes_load_as_session_routes(tmp_path):
    import gzip
    import re

    cfg = config.load().config
    work = tmp_path / "world"
    path = assemble.assemble_world(HERE / "net" / "net.net.xml.gz", HERE / "worlds" / "w1" / "routes.rou.xml.gz",
                                   79200, 80100, 1, cfg, work)
    assert subprocess.run(["sumo", "-c", path.name], cwd=work, capture_output=True).returncode == 0
    world = xml_readers.statistics(work / "stats.xml")
    arrived = int(world["vehicles.inserted"]) - int(world["vehicles.running"])
    assert len(vehroute.rows(work / "vehroutes.xml")) == arrived  # sorted output holds back nothing at the end
    # vehroute output names vehicle types but defines none; in production they come from M5b's persona files.
    src = gzip.decompress((HERE / "worlds" / "w1" / "routes.rou.xml.gz").read_bytes()).decode()
    types = re.findall(r"<vType [^>]*/>", src)
    (work / "types.add.xml").write_text("<additional>" + "".join(types) + "</additional>")
    res = subprocess.run(["sumo", "-n", str(HERE / "net" / "net.net.xml.gz"), "-a", "types.add.xml",
                          "-r", "vehroutes.xml", "--begin", "79200", "--end", "80100", "--no-step-log", "true",
                          "--statistic-output", "session-stats.xml"], cwd=work, capture_output=True, text=True)
    log = res.stdout + res.stderr
    assert res.returncode == 0, log[-1500:]
    assert "should be sorted" not in log
    loaded = int(xml_readers.statistics(work / "session-stats.xml")["vehicles.loaded"])
    assert loaded == len(vehroute.rows(work / "vehroutes.xml"))


# 6c. A hook-added route file out of departure order: real SUMO skips the vehicle with only a warning, and the
#     run fails with exit 5 instead of completing without it (deviation 20)
def test_vehicle_skipped_by_real_sumo_is_exit_5(tmp_path, monkeypatch, capsys):
    import gzip

    from simkit import hooks, integrity

    def unsorted_cut(run_input, ctx, net):
        text = gzip.decompress(ctx.inputs.routes_path.read_bytes()).decode()
        assert 'depart="79850"' in text
        path = ctx.workdir / "unsorted.rou.xml"  # lorry_3 at 79600, after lorry_2 at 79800
        path.write_text(text.replace('depart="79850"', 'depart="79600"'), encoding="utf-8")
        return [path]

    monkeypatch.setattr(hooks, "cut", unsorted_cut)
    v = golden_variant()
    code, _, rec, work = run(tmp_path, "unsorted", v)
    skipped = [ln for ln in (work / "sumo.log").read_text().splitlines() if integrity.SKIPPED_VEHICLE.match(ln)]
    events = [json.loads(ln) for ln in capsys.readouterr().out.splitlines() if ln.startswith("{")]
    print("\n".join(skipped))  # SUMO 1.28.0's own line, shown by pytest -rP
    assert skipped and "'lorry_3'" in skipped[0]
    assert code == 5 and rec is None
    failed = next(e for e in events if e["event"] == "run_failed")
    assert failed["exit_code"] == 5 and "out of departure order" in failed["reason"]


# 7. SSM on: the conflicts table matches its schema and the SSM output's conflict count (R10.7)
def test_ssm_conflicts_table(tmp_path):
    v = golden_variant()
    code, root, rec, work = run(tmp_path, "ssm", v, CONFIGS / "ssm.yaml")
    assert code == 0 and "conflicts" in rec["tables"]
    conflicts = table(root, "conflicts", v["variant_id"])
    assert conflicts.column_names == TABLES["conflicts"].names
    assert conflicts.num_rows == xml_readers.count_elements(work / "conflicts.xml", "conflict")
