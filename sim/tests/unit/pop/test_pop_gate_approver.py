"""M5a fix (ticket #67): the test fixture's approver written as YAML `!!binary` does not pass the trip-model gate.

A `!!binary` value loads as bytes, and the typed model takes bytes that are UTF-8 as that text. So the approver
`synthetic fixture`, written that way, is refused outside tests with the reason its text form gets, word for word:
at the gate, and through `simkit pop build` as its own process without the variable (no trips, exit 0). With the
variable set to 1 it is accepted, as the text form is. Every case loads the line as a person writes it in the file.
"""

import json
import os
import subprocess
import sys
from pathlib import Path

import popfix
import pytest

from simkit.pop import config, trips

ALLOWED = {config.SYNTHETIC_ENV: "1"}
OUT = ("inputs", "population", "synthland", "syn-2024-v1")
REASON = "approved by 'synthetic fixture': a test fixture, refused outside tests"
AS_TEXT = 'approval: {by: "synthetic fixture", date: "2026-12-07"}'
AS_BINARY = 'approval: {by: !!binary c3ludGhldGljIGZpeHR1cmU=, date: "2026-12-07"}'


def _binary_model(tmp_path: Path) -> tuple[Path, dict]:
    """The synthetic model with its approver written as `!!binary`: the file, and the model as the loader gives it.

    The loaded approver is bytes, not text: that is the route past a gate that compares it with text."""
    model = (popfix.FIX / "trip-model-synthetic.yaml").read_text(encoding="utf-8")
    assert model.count(AS_TEXT) == 1
    path = tmp_path / "model.yaml"
    path.write_text(model.replace(AS_TEXT, AS_BINARY), encoding="utf-8")
    raw = config.load_trip_model(path)
    by = raw["approval"]["by"]
    assert type(by) is bytes
    assert by == config.SYNTHETIC_APPROVER.encode("utf-8")
    return path, raw


def _build_without_the_variable(settings: Path, store: Path, trip_model: Path):
    env = {k: v for k, v in os.environ.items() if k != config.SYNTHETIC_ENV}
    cmd = [sys.executable, "-m", "simkit.cli", "pop", "build", "--settings", str(settings), "--version", "syn-2024-v1",
           "--out", str(store), "--work", str(store.parent / f"work-{store.name}"), "--trip-model", str(trip_model)]
    return subprocess.run(cmd, capture_output=True, text=True, env=env, timeout=600)


def _last_line(text: str) -> str:
    return (text.strip().splitlines() or [""])[-1]


def test_a_binary_approver_is_refused_at_the_gate(tmp_path):
    path, raw = _binary_model(tmp_path)
    reasons = config.gate(raw, {})
    if reasons != [REASON]:
        pytest.fail(f"the gate gave {str(reasons)[:300]} with the variable not set")
    model, reasons = trips.approved(path, {})
    if model is not None or reasons != [REASON]:
        got = "no model" if model is None else f"a model approved by {str(model.approval.by)[:100]!r}"
        pytest.fail(f"trips.approved returned {got} and reasons {str(reasons)[:300]} with the variable not set")


def test_a_build_with_a_binary_approver_writes_no_trips_without_the_variable(tmp_path):
    path, _ = _binary_model(tmp_path)
    settings = popfix.region(tmp_path / "region")
    r = _build_without_the_variable(settings, tmp_path / "store", path)
    if r.returncode != 0:
        pytest.fail(f"exit {r.returncode}; stderr ends: {_last_line(r.stderr)[:200]}")
    out = (tmp_path / "store").joinpath(*OUT)
    if not out.is_dir():
        pytest.fail("exit 0, but no bundle folder")
    entry = json.loads((out / "manifest.json").read_text(encoding="utf-8"))["trips"]
    written = "written" if (out / "trips.parquet").exists() else "not written"
    if written == "written" or entry.get("written") is not False or entry.get("reasons") != [REASON]:
        pytest.fail(f"exit 0; trips.parquet {written}; trips reasons {str(entry.get('reasons'))[:300]}; "
                    f"the manifest's trips.written is {str(entry.get('written'))[:50]}")
    report = json.loads((out / "checks.json").read_text(encoding="utf-8"))["checks"]
    measured = [c["measured"] for c in report if c["name"] == "trip_model_gate"]
    if len(measured) != 1 or measured[0].get("trips_written") is not False \
            or REASON not in (measured[0].get("reasons") or []):
        pytest.fail(f"exit 0; the trip_model_gate entry of checks.json is {str(measured)[:300]}")


def test_a_binary_approver_is_accepted_with_the_variable_set_to_1(tmp_path):
    path, raw = _binary_model(tmp_path)
    reasons = config.gate(raw, ALLOWED)
    if reasons != []:
        pytest.fail(f"the gate gave {str(reasons)[:300]} with the variable set to 1")
    model, reasons = trips.approved(path, ALLOWED)
    if model is None or reasons != []:
        got = "no model" if model is None else "a model"
        pytest.fail(f"trips.approved returned {got} and reasons {str(reasons)[:300]} with the variable set to 1")
    by = model.approval.by
    if type(by) is not str or by != "synthetic fixture":
        pytest.fail(f"trips.approved returned a model approved by {str(by)[:100]!r}, a {type(by).__name__}")
