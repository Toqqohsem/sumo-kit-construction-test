"""Run record (task 15; R5.7, R6.3, R8.1, R8.6)."""

import hashlib
import json
from pathlib import Path

import pytest
from conftest import golden_variant, m5b_variants, make_golden_store, place_libraries

from simkit import cli, record
from simkit.models import RunRecord

CONFIGS = Path(__file__).resolve().parents[1] / "golden" / "configs"


@pytest.fixture(autouse=True)
def local_digest(monkeypatch):
    monkeypatch.delenv("ECS_CONTAINER_METADATA_URI_V4", raising=False)
    monkeypatch.setenv("SIMKIT_IMAGE_DIGEST", "local")


def run_once(tmp_path, name, fake_sumo, case="w1-xml", run_config=None):
    fake_sumo(case)
    v = golden_variant()
    root = make_golden_store(tmp_path / f"store-{name}", [v])
    code = cli.run_session(root.as_uri(), "golden", v["variant_id"], tmp_path / f"work-{name}", run_config)
    assert code == 0
    rec = json.loads((root / f"runs/study_id=golden/{v['variant_id']}.json").read_text())
    return root, v["variant_id"], rec


def test_two_runs_differ_only_in_timing(tmp_path, fake_sumo):
    root1, vid, a = run_once(tmp_path, "one", fake_sumo)
    root2, _, b = run_once(tmp_path, "two", fake_sumo)
    a.pop("timing"), b.pop("timing")
    assert a == b
    for table in ("tripinfo", "edgedata", "gate_queue", "stats"):
        key = f"results/{table}/study_id=golden/{vid}.parquet"
        assert (root1 / key).read_bytes() == (root2 / key).read_bytes(), table


def test_record_contents(tmp_path, fake_sumo):
    _, vid, rec = run_once(tmp_path, "c", fake_sumo)
    RunRecord.model_validate(rec)
    assert rec["build"] == {"sumo_version": "1.28.0", "image_digest": "local", "image_digest_source": "env",
                            "simkit_version": "0.1.0"}
    assert rec["sumo"]["run_config_source"] == "packaged" and rec["sumo"]["warmup_s"] == 0
    assert rec["sumo"]["options"]["--seed"] == "1" and rec["sumo"]["begin_s"] == 79200
    assert rec["inputs"]["cut"] == {"session_network": "identity", "cut": "identity"}
    assert rec["inputs"]["world"]["world_id"] == "golden-w1"
    assert rec["inputs"]["world"]["departures_before_begin"] == 0
    assert rec["sumo"]["ssm_results"] == "off"
    assert rec["sumo"]["e2_thresholds"]["speed_mps"] == 5 / 3.6
    assert rec["counts"]["inserted"] == 113 and rec["counts"]["running"] == 8
    assert set(rec["tables"]) == {"tripinfo", "edgedata", "gate_queue", "stats"}
    assert rec["tables"]["tripinfo"]["rows"] == 113
    statuses = {c["name"]: c["status"] for c in rec["quality_gate"]["checks"]}
    assert rec["quality_gate"]["valid"] and statuses["cut_boundary"] == "not_evaluated"
    assert rec["scenario"] is None  # no library, no closure: every M2 and M4 run (M5b design §10)


def test_record_is_one_json_object_on_one_line(tmp_path, fake_sumo):
    """M1's `runs` table reads records with the OpenX JSON SerDe: one object per line."""
    root, vid, rec = run_once(tmp_path, "line", fake_sumo)
    raw = (root / f"runs/study_id=golden/{vid}.json").read_bytes()
    assert raw.endswith(b"\n") and raw.count(b"\n") == 1 and b"\r" not in raw
    assert RunRecord.model_validate_json(raw) == RunRecord.model_validate(rec)
    # Line breaks inside string values (LF, CR and CRLF, all of which a Hadoop line reader splits on)
    # are escaped, so the record still takes one line.
    warnings = ["first\nsecond", "third\rfourth", "fifth\r\nsixth"]
    tricky = RunRecord.model_validate({**rec, "integrity_warnings": warnings})
    out = record.to_json(tricky)
    assert out.count(b"\n") == 1 and b"\r" not in out
    assert RunRecord.model_validate_json(out) == tricky


def test_override_config_is_marked(tmp_path, fake_sumo):
    _, _, rec = run_once(tmp_path, "o", fake_sumo, case="w1-ssm-xml", run_config=CONFIGS / "ssm.yaml")
    assert rec["sumo"]["run_config_source"] == "override"
    assert rec["sumo"]["ssm"]["device_probability"] == 1.0
    assert rec["sumo"]["ssm_results"] == "uncalibrated"  # sumo.md › Outputs, OQ-16
    assert "conflicts" in rec["tables"] and rec["tables"]["conflicts"]["rows"] > 0


def test_m5b_record_carries_the_scenario(tmp_path, fake_sumo, capsys):
    """M5b design §10: what the hooks generated and loaded, by SHA-256. SUMO's outputs are the replayed w1 ones; only
    the record's `scenario` is under test here (the image's golden test runs the real thing)."""
    fake_sumo("w1-xml")
    v = next(x for x in m5b_variants() if x["scenario"]["condition"] == "golden-storm-v0" and not x["baseline"])
    root = make_golden_store(tmp_path / "store", [v])
    files = place_libraries(root)
    assert cli.run_session(root.as_uri(), "golden", v["variant_id"], tmp_path / "work", None) == 0
    rec = json.loads((root / f"runs/study_id=golden/{v['variant_id']}.json").read_text())
    RunRecord.model_validate(rec)
    sc = rec["scenario"]
    assert sc["libraries"] == {k: hashlib.sha256(b).hexdigest() for k, b in files.items()}
    work = tmp_path / "work"
    assert sc["generated"] == {n: hashlib.sha256((work / n).read_bytes()).hexdigest()
                               for n in ("condition.add.xml", "deliveries.rou.xml", "personas.add.xml")}
    assert sc["calibrated"] is False and sc["condition_window_s"] == [79500, 79800]
    assert (sc["deliveries_planned"], sc["deliveries_due"]) == (3, 3)
    assert sc["closed_lanes"] == [] and sc["closed_edge_crossings"] is None and sc["fleet_mass_unknown"] == []
    assert sc["sublane_params_active"] is False  # lateral_resolution_m is null (OQ-16)
    # design §8: one `scenario` log line, before run_started, with what the hooks changed as counts
    events = [json.loads(line) for line in capsys.readouterr().out.splitlines() if line.startswith("{")]
    names = [e["event"] for e in events]
    assert names.index("scenario") < names.index("run_started")
    line = events[names.index("scenario")]
    assert {k: line[k] for k in ("condition_window_s", "speed_sign_groups", "lanes_slowed", "edges_closed",
                                 "kerb_lanes_closed", "deliveries_planned", "deliveries_due")} == {
        "condition_window_s": [79500, 79800], "speed_sign_groups": 1, "lanes_slowed": 12, "edges_closed": 0,
        "kerb_lanes_closed": 0, "deliveries_planned": 3, "deliveries_due": 3}


def test_an_m2_run_logs_no_scenario_line(tmp_path, fake_sumo, capsys):
    run_once(tmp_path, "m2", fake_sumo)
    assert '"event":"scenario"' not in capsys.readouterr().out
