"""M5a fix (ticket #65): the numbers the trip-model gate reads, and two of its outcomes.

A share that is NaN or an integer beyond the float range is a gate reason like any other: no trips, exit 0, never a
traceback and never a model that passes. A trip model that is not a mapping fails the gate; one that meets every
gate rule but not the model's shape is invalid input (design §13, exit 2).
"""

import json
import os
import subprocess
import sys
from pathlib import Path

import popfix
import pytest
import yaml

from simkit.errors import InvalidInput
from simkit.pop import config, trips

ENV = {config.SYNTHETIC_ENV: "1"}
SYNTH = popfix.FIX / "trip-model-synthetic.yaml"
OUT = ("inputs", "population", "synthland", "syn-2024-v1")
LEISURE = "purposes[0].shares.leisure"
NAN = f"{LEISURE}: NaN is not a share"
BEYOND = f"{LEISURE}: an integer beyond the float range is not a share"
NOT_A_MAPPING = "the trip model is not a mapping"


def _raw():
    return yaml.safe_load(SYNTH.read_text(encoding="utf-8"))


def _text_with_share(text: str) -> str:
    """The synthetic model's text with the leisure share of its one purposes row written as `text`."""
    old = "shares: {leisure: 0.4, work: 0.6}"
    model = SYNTH.read_text(encoding="utf-8")
    assert model.count(old) == 1
    return model.replace(old, f"shares: {{leisure: {text}, work: 0.6}}")


def _written(tmp_path: Path, text: str) -> Path:
    path = tmp_path / "model.yaml"
    path.write_text(text, encoding="utf-8")
    return path


def _gate_gives(raw, expected: list[str]) -> None:
    reasons = config.gate(raw, ENV)
    if reasons != expected:
        pytest.fail(f"gate gave {str(reasons)[:300]}")


def _build(settings: Path, store: Path, trip_model: Path):
    env = dict(os.environ)
    env[config.SYNTHETIC_ENV] = "1"
    cmd = [sys.executable, "-m", "simkit.cli", "pop", "build", "--settings", str(settings), "--version", "syn-2024-v1",
           "--out", str(store), "--work", str(store.parent / f"work-{store.name}"), "--trip-model", str(trip_model)]
    return subprocess.run(cmd, capture_output=True, text=True, env=env, timeout=600)


def _last_line(text: str) -> str:
    return (text.strip().splitlines() or [""])[-1]


def _no_trips(r, store: Path, reason: str) -> None:
    """The build completed without trips, and its manifest and its checks report both give the reason."""
    if r.returncode != 0:
        pytest.fail(f"exit {r.returncode}; stderr ends: {_last_line(r.stderr)[:200]}")
    out = store.joinpath(*OUT)
    if not out.is_dir():
        pytest.fail("exit 0, but no bundle folder")
    entry = json.loads((out / "manifest.json").read_text(encoding="utf-8"))["trips"]
    written = "written" if (out / "trips.parquet").exists() else "not written"
    if written == "written" or entry.get("written") is not False or reason not in entry.get("reasons", []):
        pytest.fail(f"exit 0; trips.parquet {written}; trips reasons {str(entry.get('reasons'))[:300]}")
    report = json.loads((out / "checks.json").read_text(encoding="utf-8"))["checks"]
    measured = [c["measured"] for c in report if c["name"] == "trip_model_gate"]
    if len(measured) != 1 or measured[0].get("trips_written") is not False or reason not in measured[0]["reasons"]:
        pytest.fail(f"exit 0; the trip_model_gate entry of checks.json is {str(measured)[:300]}")


# ---------------------------------------------------------------- NaN (criterion 2)


def _nan_in_trips_per_day(raw):
    raw["trips_per_day"][0]["distribution"]["0"] = float("nan")


def _nan_in_purposes(raw):
    raw["purposes"][0]["shares"]["leisure"] = float("nan")


def _nan_in_modes(raw):
    raw["modes"][0]["shares"]["car_driver"] = float("nan")


def _nan_in_a_depart_bin(raw):
    raw["depart_profiles"][0]["bins"][0][2] = float("nan")


@pytest.mark.parametrize(("plant", "reason"), [
    pytest.param(_nan_in_trips_per_day, "trips_per_day[0].distribution.0: NaN is not a share", id="trips_per_day"),
    pytest.param(_nan_in_purposes, NAN, id="purposes"),
    pytest.param(_nan_in_modes, "modes[0].shares.car_driver: NaN is not a share", id="modes"),
    pytest.param(_nan_in_a_depart_bin, "depart_profiles[0].bins.0: NaN is not a share", id="depart-bin"),
])
def test_a_nan_share_is_a_gate_reason(plant, reason):
    raw = _raw()
    plant(raw)
    _gate_gives(raw, [reason])  # and no "shares sum to nan" beside it


def test_a_nan_share_written_in_yaml_is_a_gate_reason(tmp_path):
    raw = config.load_trip_model(_written(tmp_path, _text_with_share(".nan")))
    _gate_gives(raw, [NAN])


def test_a_build_with_a_nan_share_writes_no_trips(tmp_path):
    settings = popfix.region(tmp_path / "region")
    r = _build(settings, tmp_path / "store", _written(tmp_path, _text_with_share(".nan")))
    _no_trips(r, tmp_path / "store", NAN)


def test_infinity_alone_is_still_refused_through_the_sum():
    raw = _raw()
    raw["purposes"][0]["shares"]["leisure"] = float("inf")
    _gate_gives(raw, ["purposes[0].shares: shares sum to inf, not 1"])


def test_infinity_beside_minus_infinity_is_still_refused_as_negative():
    raw = _raw()
    raw["purposes"][0]["shares"] = {"leisure": float("inf"), "work": float("-inf")}  # their sum is NaN
    _gate_gives(raw, ["purposes[0].shares.work: negative"])


# ---------------------------------------------------------------- integers (criterion 3)


@pytest.mark.parametrize(("value", "expected"), [
    pytest.param(10**309, [BEYOND], id="positive"),
    pytest.param(-10**309, [BEYOND, f"{LEISURE}: negative"], id="negative"),
])
def test_an_integer_beyond_the_float_range_is_a_gate_reason(value, expected):
    raw = _raw()
    raw["purposes"][0]["shares"]["leisure"] = value
    reasons = config.gate(raw, ENV)
    if any("0000000000" in r for r in reasons):
        pytest.fail(f"a gate reason prints the integer's digits: {str(reasons)[:150]}")
    if reasons != expected:
        pytest.fail(f"gate gave {str(reasons)[:300]}")


def test_an_integer_beyond_the_float_range_written_in_yaml_is_a_gate_reason(tmp_path):
    raw = config.load_trip_model(_written(tmp_path, _text_with_share(str(10**309))))
    _gate_gives(raw, [BEYOND])


def test_a_build_with_an_integer_beyond_the_float_range_writes_no_trips(tmp_path):
    settings = popfix.region(tmp_path / "region")
    r = _build(settings, tmp_path / "store", _written(tmp_path, _text_with_share(str(10**309))))
    _no_trips(r, tmp_path / "store", BEYOND)


def test_an_integer_a_float_can_hold_is_refused_through_the_sum(tmp_path):
    raw = config.load_trip_model(_written(tmp_path, _text_with_share(str(10**308))))
    assert raw["purposes"][0]["shares"]["leisure"] == 10**308
    _gate_gives(raw, ["purposes[0].shares: shares sum to 1e+308, not 1"])


def test_1_0e309_loads_as_infinity_and_is_refused_through_the_sum(tmp_path):
    raw = config.load_trip_model(_written(tmp_path, _text_with_share("1.0e+309")))
    assert raw["purposes"][0]["shares"]["leisure"] == float("inf")
    _gate_gives(raw, ["purposes[0].shares: shares sum to inf, not 1"])


def test_1e309_loads_as_text_and_is_refused_as_not_a_number(tmp_path):
    raw = config.load_trip_model(_written(tmp_path, _text_with_share("1e309")))  # no dot: YAML 1.1 reads it as text
    assert raw["purposes"][0]["shares"]["leisure"] == "1e309"
    _gate_gives(raw, [f"{LEISURE}: '1e309' is not a number"])


# ---------------------------------------------------------------- two outcomes of the trip model (criterion 5)


@pytest.mark.parametrize("text", [
    pytest.param("- 1\n", id="list"),
    pytest.param("5\n", id="number"),
    pytest.param("text\n", id="text"),
    pytest.param("", id="empty"),
])
def test_a_trip_model_that_is_not_a_mapping_fails_the_gate(tmp_path, text):
    path = _written(tmp_path, text)
    _gate_gives(config.load_trip_model(path), [NOT_A_MAPPING])
    assert trips.approved(path, ENV) == (None, [NOT_A_MAPPING])


@pytest.mark.parametrize("text", [
    pytest.param("- 1\n", id="list"),
    pytest.param("", id="empty"),
])
def test_a_build_with_a_trip_model_that_is_not_a_mapping_writes_no_trips(tmp_path, text):
    settings = popfix.region(tmp_path / "region")
    r = _build(settings, tmp_path / "store", _written(tmp_path, text))
    _no_trips(r, tmp_path / "store", NOT_A_MAPPING)


def test_a_model_that_meets_every_gate_rule_but_not_the_shape_is_invalid_input(tmp_path):
    raw = _raw()
    raw["who_travels"] = {"source": "assumption"}  # no rule: the gate has no rule about it, the typed model does
    reasons = config.gate(raw, ENV)
    if len(reasons) != 1 or not reasons[0].startswith(config.SHAPE_REASON):
        pytest.fail(f"gate gave {len(reasons)} reasons; the first starts: {str(reasons[:1])[:150].splitlines()[0]}")
    unknown = config._unknown_keys(raw)
    if unknown != []:
        pytest.fail(f"an unknown key, not the typed model, refused it: {str(unknown)[:150]}")
    path = popfix.trip_model(tmp_path, {"who_travels": {"source": "assumption"}})
    try:
        trips.approved(path, ENV)
    except InvalidInput as exc:
        assert exc.exit_code == 2
    except Exception as exc:  # pydantic's own error has a message of many lines
        pytest.fail(f"{type(exc).__name__} instead of InvalidInput")
    else:
        pytest.fail("no refusal: the model was approved or only failed the gate")


def test_a_build_with_a_model_that_misses_the_shape_exits_2(tmp_path):
    settings = popfix.region(tmp_path / "region")
    r = _build(settings, tmp_path / "store", popfix.trip_model(tmp_path, {"who_travels": {"source": "assumption"}}))
    last = _last_line(r.stderr)
    if r.returncode != 2:
        pytest.fail(f"exit {r.returncode}, not 2; stderr ends: {last[:200]}")
    try:
        line = json.loads(last)
    except ValueError:
        pytest.fail(f"exit 2; the last stderr line is not JSON: {last[:200]}")
    if not isinstance(line, dict) or (line.get("event"), line.get("exit_code"), line.get("class")) != \
            ("command_failed", 2, "invalid_input"):
        pytest.fail(f"exit 2; not the command_failed line of class invalid_input: {last[:200]}")
    if "Traceback" in r.stderr:
        pytest.fail("exit 2 with a traceback on stderr")
    if (tmp_path / "store").exists():
        pytest.fail("exit 2, but the output folder was written")
