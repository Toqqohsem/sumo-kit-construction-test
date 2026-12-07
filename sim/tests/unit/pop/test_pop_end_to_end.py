"""M5a task 8: `simkit pop build` end to end on the invented synthetic region (R4.4, R5.1, R5.4, R6.3, R6.4).

Each build runs as its own process, as the image runs it; the two determinism builds use different PYTHONHASHSEED.
"""

import json
import os
import subprocess
import sys
from pathlib import Path

import popfix
import pyarrow.parquet as pq
import pytest

from simkit.pop import config, sources

TEMPLATE = Path(__file__).resolve().parents[4] / "scenarios" / "population" / "trip-model.yaml"
OUT = ("inputs", "population", "synthland")


def _build(settings: Path, version: str, store: Path, trip_model: Path | None, hashseed: str, synthetic: bool):
    env = {k: v for k, v in os.environ.items() if k != config.SYNTHETIC_ENV}
    env["PYTHONHASHSEED"] = hashseed
    if synthetic:
        env[config.SYNTHETIC_ENV] = "1"
    cmd = [sys.executable, "-m", "simkit.cli", "pop", "build", "--settings", str(settings), "--version", version,
           "--out", str(store), "--work", str(store.parent / f"work-{store.name}-{version}")]
    if trip_model is not None:
        cmd += ["--trip-model", str(trip_model)]
    return subprocess.run(cmd, capture_output=True, text=True, env=env, timeout=600)


def _bundle(store: Path, version: str) -> Path:
    return store.joinpath(*OUT, version)


def test_two_builds_in_separate_processes_are_identical(tmp_path):
    settings = popfix.region(tmp_path / "region")
    model = popfix.trip_model(tmp_path)
    a = _build(settings, "syn-2024-v1", tmp_path / "a", model, "1", synthetic=True)
    b = _build(settings, "syn-2024-v1", tmp_path / "b", model, "4242", synthetic=True)
    assert a.returncode == 0, a.stderr
    assert b.returncode == 0, b.stderr
    ma = (_bundle(tmp_path / "a", "syn-2024-v1") / "manifest.json").read_bytes()
    mb = (_bundle(tmp_path / "b", "syn-2024-v1") / "manifest.json").read_bytes()
    assert ma == mb
    man = json.loads(ma)
    assert set(man["row_hashes"]) == {"households", "persons", "trips"} and man["trips"]["written"] is True
    for name in ("households.parquet", "persons.parquet", "trips.parquet", "checks.json", "lineage.json"):
        assert (_bundle(tmp_path / "a", "syn-2024-v1") / name).read_bytes() == \
               (_bundle(tmp_path / "b", "syn-2024-v1") / name).read_bytes(), name
    summary = json.loads(a.stdout.splitlines()[-1])
    assert summary["event"] == "build_completed"
    assert summary["manifest_sha256"] == sources.sha256_file(_bundle(tmp_path / "a", "syn-2024-v1") / "manifest.json")

    out = _bundle(tmp_path / "a", "syn-2024-v1")
    trips = pq.read_table(out / "trips.parquet").to_pydict()
    assert any(t > 86_400 for t in trips["depart_time"])  # a leisure trip after midnight, on the next morning
    assert all(tid == f"{p}-{n}" for tid, p, n in zip(trips["trip_id"], trips["person_id"], trips["trip_no"],
                                                       strict=True))
    for table in ("households", "persons", "trips"):
        names = pq.read_schema(out / f"{table}.parquet").names
        assert not [c for c in names if sources.is_forbidden(c)], table

    rep = json.loads((out / "checks.json").read_text(encoding="utf-8"))
    assert rep["all_passed"] is True
    totals = [c for c in rep["checks"] if c["name"] == "match_totals"][0]["measured"]
    for d in ("Alpha Vale", "Beta Ridge"):  # the fixture's cells sum exactly to its published totals
        assert totals[d]["generated"] == totals[d]["published"]
    cells = [c for c in rep["checks"] if c["name"] == "match_cells"][0]
    assert cells["passed"] is True and cells["measured"]["cells"] == 72 and cells["measured"]["cells_off"] == 0
    fd = [c for c in rep["checks"] if c["name"] == "feasibility_diversity"][0]["measured"]
    assert fd["feasibility"] == 1.0 and fd["diversity"] == 1.0


@pytest.mark.skipif(not TEMPLATE.is_file(), reason="scenarios/ is not in this checkout (inside the image)")
def test_the_template_trip_model_gives_no_trips(tmp_path):
    settings = popfix.region(tmp_path / "region")
    r = _build(settings, "syn-2024-v1", tmp_path / "s", TEMPLATE, "0", synthetic=False)
    assert r.returncode == 0, r.stderr
    out = _bundle(tmp_path / "s", "syn-2024-v1")
    man = json.loads((out / "manifest.json").read_text(encoding="utf-8"))
    assert not (out / "trips.parquet").exists() and man["trips"]["written"] is False
    assert "approval missing: approval.by and approval.date must be set" in man["trips"]["reasons"]
    assert "TODO(calibration) at day_start" in man["trips"]["reasons"]


def test_the_synthetic_model_outside_tests_gives_no_trips(tmp_path):
    settings = popfix.region(tmp_path / "region")
    r = _build(settings, "syn-2024-v1", tmp_path / "s", popfix.trip_model(tmp_path), "0", synthetic=False)
    assert r.returncode == 0, r.stderr
    man = json.loads((_bundle(tmp_path / "s", "syn-2024-v1") / "manifest.json").read_text(encoding="utf-8"))
    assert man["trips"]["written"] is False and any("synthetic fixture" in x for x in man["trips"]["reasons"])


def test_a_total_raised_by_5000_fails_and_by_1000_builds(tmp_path):
    high = popfix.region(tmp_path / "high", raise_total={"W.P. Beta Ridge": "5.0"})
    r = _build(high, "syn-2024-v1", tmp_path / "s", None, "0", synthetic=False)
    assert r.returncode == 9, r.stderr
    err = json.loads(r.stderr.splitlines()[-1])
    assert err["command"] == "pop build" and err["class"] == "population_checks_failed"
    work = tmp_path / "work-s-syn-2024-v1"
    rep = json.loads((work / "checks.json").read_text(encoding="utf-8"))
    total = [c for c in rep["checks"] if c["name"] == "match_totals"][0]
    assert total["passed"] is False and total["measured"]["failed_districts"] == ["Beta Ridge"]
    assert not _bundle(tmp_path / "s", "syn-2024-v1").exists()

    low = popfix.region(tmp_path / "low", raise_total={"W.P. Beta Ridge": "1.0"})
    r = _build(low, "syn-2024-v1", tmp_path / "t", None, "0", synthetic=False)
    assert r.returncode == 0, r.stderr
    rep = json.loads((_bundle(tmp_path / "t", "syn-2024-v1") / "checks.json").read_text(encoding="utf-8"))
    total = [c for c in rep["checks"] if c["name"] == "match_totals"][0]["measured"]["Beta Ridge"]
    assert total["published"] - total["generated"] == 1000 and total["bound"] == 1868
