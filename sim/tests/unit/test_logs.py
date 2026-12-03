"""JSON-lines logs (task 15; R8.4)."""

import io
import json
import re

import pytest
from conftest import golden_variant, make_golden_store

from simkit import cli
from simkit.logs import JsonLogger


@pytest.fixture(autouse=True)
def local_digest(monkeypatch):
    monkeypatch.delenv("ECS_CONTAINER_METADATA_URI_V4", raising=False)
    monkeypatch.setenv("SIMKIT_IMAGE_DIGEST", "local")


def lines(text: str) -> list[dict]:
    return [json.loads(ln) for ln in text.splitlines() if ln.strip()]


def test_completed_run_logs(tmp_path, fake_sumo, capsys):
    v = golden_variant()
    root = make_golden_store(tmp_path / "s", [v])
    assert cli.run_session(root.as_uri(), "golden", v["variant_id"], tmp_path / "w") == 0
    out = lines(capsys.readouterr().out)
    assert out and all({"ts", "level", "event", "study_id", "variant_id", "image_digest"} <= set(e) for e in out)
    assert all(e["study_id"] == "golden" and e["variant_id"] == v["variant_id"] for e in out)
    assert [e["event"] for e in out].count("run_completed") == 1
    assert next(e for e in out if e["event"] == "run_completed")["image_digest"] == "local"
    assert not re.search(r"<[A-Za-z]", "\n".join(json.dumps(e) for e in out))


def test_failed_run_logs_one_failure_line(tmp_path, fake_sumo, capsys):
    root = make_golden_store(tmp_path / "s")
    assert cli.run_session(root.as_uri(), "golden", "ffffffffffff", tmp_path / "w") == 3
    out = lines(capsys.readouterr().out)
    failed = [e for e in out if e["event"] == "run_failed"]
    assert len(failed) == 1 and failed[0]["exit_code"] == 3 and failed[0]["class"] == "missing_input"
    assert not any(e["event"] == "run_completed" for e in out)


def test_logger_refuses_markup_and_multiline():
    buf = io.StringIO()
    JsonLogger("s", "v", "d", stream=buf).event("x", reason="<edge id='a'/>\nsecond line")
    line = buf.getvalue()
    assert line.count("\n") == 1 and not re.search(r"<[A-Za-z]", line)
