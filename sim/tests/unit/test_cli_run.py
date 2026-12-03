"""`simkit run` end to end on the host, through the fake sumo (task 16; design §1, §11)."""

import json
import os
import shutil
import signal
import subprocess
import sys
import time
from pathlib import Path

import pytest
from conftest import FIXTURES, golden_variant, make_golden_store, rehash

from simkit import cli
from simkit.store import LocalStore

CONFIGS = Path(__file__).resolve().parents[1] / "golden" / "configs"


@pytest.fixture(autouse=True)
def local_digest(monkeypatch):
    monkeypatch.delenv("ECS_CONTAINER_METADATA_URI_V4", raising=False)
    monkeypatch.setenv("SIMKIT_IMAGE_DIGEST", "local")


def run(tmp_path, variants=None, vid=None, run_config=None):
    variants = variants or [golden_variant()]
    root = make_golden_store(tmp_path / "s", variants)
    vid = vid or variants[0]["variant_id"]
    code = cli.run_session(root.as_uri(), "golden", vid, tmp_path / "w", run_config)
    return code, root, vid


def record(root: Path, vid: str) -> dict | None:
    p = root / f"runs/study_id=golden/{vid}.json"
    return json.loads(p.read_text()) if p.exists() else None


def failure(capsys) -> dict:
    out = [json.loads(ln) for ln in capsys.readouterr().out.splitlines() if ln.strip()]
    return next(e for e in out if e["event"] == "run_failed")


def test_valid_run(tmp_path, fake_sumo):
    code, root, vid = run(tmp_path)
    assert code == 0 and record(root, vid)["quality_gate"]["valid"] is True


def test_invalid_run_still_completes(tmp_path, fake_sumo):
    fake_sumo("w1-overload-xml")
    code, root, vid = run(tmp_path, [golden_variant(world="w1-overload")])
    rec = record(root, vid)
    failed = {c["name"] for c in rec["quality_gate"]["checks"] if c["status"] == "failed"}
    assert code == 0 and rec["quality_gate"]["valid"] is False and {"teleport_share", "backlog_share"} <= failed
    for table in ("tripinfo", "edgedata", "gate_queue", "stats"):
        assert (root / f"results/{table}/study_id=golden/{vid}.parquet").is_file()


def test_record_is_written_last(tmp_path, fake_sumo, monkeypatch):
    order = []
    original = LocalStore._atomic_write

    def spy(self, key, write):
        order.append(key)
        return original(self, key, write)

    monkeypatch.setattr(LocalStore, "_atomic_write", spy)
    code, _, vid = run(tmp_path)
    assert code == 0
    assert order[-1] == f"runs/study_id=golden/{vid}.json"
    assert all(k.startswith("results/") for k in order[:-1]) and len(order) == 5


def test_missing_variant_exit_3(tmp_path, fake_sumo):
    code, root, _ = run(tmp_path, vid="ffffffffffff")
    assert code == 3


def test_id_mismatch_exit_2(tmp_path, fake_sumo):
    v = golden_variant()
    code, root, _ = run(tmp_path, [{**v, "seed": 5}], vid=v["variant_id"])
    assert code == 2 and record(root, v["variant_id"]) is None


def test_bundle_hash_mismatch_exit_2(tmp_path, fake_sumo):
    v = golden_variant()
    root = make_golden_store(tmp_path / "s", [v])
    routes = root / "worlds/golden-w1/routes.rou.xml.gz"
    routes.write_bytes(routes.read_bytes() + b"\0")
    assert cli.run_session(root.as_uri(), "golden", v["variant_id"], tmp_path / "w") == 2


def test_world_network_mismatch_exit_2(tmp_path, fake_sumo):
    v = golden_variant()
    root = make_golden_store(tmp_path / "s", [v])
    m = root / "worlds/golden-w1/manifest.json"
    m.write_text(m.read_text().replace('"network_version": "v1"', '"network_version": "v9"'))
    rehash(root / "worlds/golden-w1")
    assert cli.run_session(root.as_uri(), "golden", v["variant_id"], tmp_path / "w") == 2


def test_world_not_covering_window_exit_2(tmp_path, fake_sumo):
    code, _, _ = run(tmp_path, [golden_variant(window={"start": "21:00", "end": "22:15"})])
    assert code == 2


def test_unknown_site_exit_2(tmp_path, fake_sumo):
    code, _, _ = run(tmp_path, [golden_variant(site="nowhere")])
    assert code == 2


def test_sumo_error_exit_4_with_bounded_tail(tmp_path, fake_sumo, capsys):
    fake_sumo(exit=1, lines=200)
    code, root, vid = run(tmp_path)
    f = failure(capsys)
    assert code == 4 and f["class"] == "sumo_error" and 0 < len(f["sumo_log_tail"]) <= 20
    assert record(root, vid) is None


def test_missing_output_exit_5(tmp_path, fake_sumo):
    fake_sumo(drop="tripinfo.xml")
    code, root, vid = run(tmp_path)
    assert code == 5 and record(root, vid) is None


def test_row_count_mismatch_exit_5(tmp_path, fake_sumo):
    case = tmp_path / "case"
    shutil.copytree(FIXTURES / "w1-xml", case)
    shutil.copyfile(FIXTURES / "edited" / "tripinfo-one-row-removed.xml", case / "tripinfo.xml")
    fake_sumo(str(case))
    code, root, vid = run(tmp_path)
    assert code == 5 and record(root, vid) is None


def test_parquet_format_warning_exit_5(tmp_path, fake_sumo):
    fake_sumo("w1-parquet", warn="Warning: Parquet output: column 'speed' has mixed types.")
    code, root, vid = run(tmp_path, run_config=CONFIGS / "parquet.yaml")
    assert code == 5 and record(root, vid) is None


def test_parquet_path_without_bad_warning_completes(tmp_path, fake_sumo):
    fake_sumo("w1-parquet")
    code, root, vid = run(tmp_path, run_config=CONFIGS / "parquet.yaml")
    assert code == 0 and record(root, vid)["sumo"]["output_path"] == "parquet"


def test_non_file_store_exit_2(tmp_path):
    assert cli.run_session("s3://bucket/prefix", "golden", "0" * 12, tmp_path / "w") == 2


def test_sigterm_exit_143(tmp_path, fake_sumo):
    fake_sumo(sleep=30)
    v = golden_variant()
    root = make_golden_store(tmp_path / "s", [v])
    cmd = [sys.executable, "-m", "simkit.cli", "run", "--store", root.as_uri(), "--study-id", "golden",
           "--variant-id", v["variant_id"], "--workdir", str(tmp_path / "w")]
    proc = subprocess.Popen(cmd, env=os.environ.copy(), stdout=subprocess.PIPE, text=True)
    time.sleep(3)
    proc.send_signal(signal.SIGTERM)
    out, _ = proc.communicate(timeout=30)
    assert proc.returncode == 143
    assert json.loads(out.strip().splitlines()[-1])["event"] == "run_failed"
    assert record(root, v["variant_id"]) is None


def test_default_workdirs_are_distinct_removed_and_leave_the_record_unchanged(tmp_path, fake_sumo, monkeypatch):
    """Two runs of the same variant with the default workdir: each gets its own folder (a fixed name would give
    both the same one), each folder is removed after success, and the folder's random name reaches no record field
    (the record and the tables are identical apart from timing)."""
    import tempfile

    from simkit import bundles

    monkeypatch.setattr(tempfile, "tempdir", str(tmp_path / "tmp"))
    (tmp_path / "tmp").mkdir()
    used: list[Path] = []
    real_fetch = bundles.fetch

    def fetch_and_note(store, run_input, work):
        used.append(Path(work))
        return real_fetch(store, run_input, work)

    monkeypatch.setattr(bundles, "fetch", fetch_and_note)
    v = golden_variant()
    root = make_golden_store(tmp_path / "s", [v])
    records = []
    for _ in range(2):
        assert cli.run_session(root.as_uri(), "golden", v["variant_id"]) == 0
        rec = record(root, v["variant_id"])
        rec.pop("timing")
        records.append(rec)
    assert len(used) == 2 and used[0] != used[1], f"two default runs shared a folder: {used}"
    assert all(u.parent == tmp_path / "tmp" for u in used)
    assert not any(u.exists() for u in used), "each run's own temporary folder is removed"
    assert records[0] == records[1]
    assert "simkit-golden-" not in json.dumps(records[0]), "a workdir name reached the run record"


def test_bug_failure_keeps_and_names_its_workdir(tmp_path, fake_sumo, monkeypatch, capsys):
    import tempfile

    from simkit import gate

    monkeypatch.setattr(tempfile, "tempdir", str(tmp_path / "tmp"))
    (tmp_path / "tmp").mkdir()

    def broken(*args, **kwargs):
        raise RuntimeError("a bug after SUMO ran")

    monkeypatch.setattr(gate, "evaluate", broken)
    v = golden_variant()
    root = make_golden_store(tmp_path / "s", [v])
    assert cli.run_session(root.as_uri(), "golden", v["variant_id"]) == 1
    failed = failure(capsys)
    assert failed["class"] == "bug" and failed["exit_code"] == 1
    assert Path(failed["workdir"]).is_dir() and (Path(failed["workdir"]) / "sumo.log").is_file()
    assert record(root, v["variant_id"]) is None


def test_failed_run_keeps_and_names_its_workdir(tmp_path, fake_sumo, monkeypatch, capsys):
    import tempfile

    monkeypatch.setattr(tempfile, "tempdir", str(tmp_path / "tmp"))
    (tmp_path / "tmp").mkdir()
    fake_sumo(exit=1)
    v = golden_variant()
    root = make_golden_store(tmp_path / "s", [v])
    assert cli.run_session(root.as_uri(), "golden", v["variant_id"]) == 4
    failed = failure(capsys)
    assert Path(failed["workdir"]).is_dir() and (Path(failed["workdir"]) / "sumo.log").is_file()


def test_vehicle_skipped_out_of_order_is_exit_5(tmp_path, fake_sumo):
    fake_sumo(warn="Warning: Route file should be sorted by departure time, ignoring 'v.7'!")
    code, root, vid = run(tmp_path)
    assert code == 5 and record(root, vid) is None


def test_pre_begin_departures_are_logged_and_recorded(tmp_path, fake_sumo, capsys):
    v = golden_variant(window={"start": "22:05", "end": "22:15"})
    fake_sumo("w1-xml")
    root = make_golden_store(tmp_path / "s", [v])
    cli.run_session(root.as_uri(), "golden", v["variant_id"], tmp_path / "w")
    out = [json.loads(ln) for ln in capsys.readouterr().out.splitlines() if ln.strip()]
    assert any(e.get("departures_before_begin") == 42 for e in out if e["event"] == "warning")
