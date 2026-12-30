"""M5a fix (ticket #97): two refusals of the trip-model gate, each a gate reason and never an error.

"Quote it" (rule 2): YAML has value forms of its own. An unquoted date loads as a date, unquoted trip counts load
as whole numbers, and an unquoted time such as 18:00 loads as the base-60 whole number 1080. Each gets a reason
that says to quote it, and a time gets no "is not HH:MM" beside it. `true` is a whole number to Python only: it
keeps the reason it had.

A key value that names nothing (rule 4): a row of `trips_per_day`, `purposes` or `modes` whose `key` holds a value
that no person or household can have, such as `{sex: femal}`, gets a reason that lists the values the field has.

A failed gate is not an error: `simkit pop build` exits 0, writes no trips and records the reasons. Every case
loads the model as a person writes it in the file, and first checks what the loader gave.
"""

import datetime
import json
import os
import subprocess
import sys
from pathlib import Path

import popfix
import pytest

from simkit.pop import config

ENV = {config.SYNTHETIC_ENV: "1"}
OUT = ("inputs", "population", "synthland", "syn-2024-v1")

# ---- the fixture's own text, each piece there exactly once
DATE = 'date: "2026-12-07"'
DAY_START = 'day_start: "04:00"'
RETURN_HOME = "return_home: true"
COUNTS = 'distribution: {"0": 0.2, "1": 0.3, "2": 0.4, "3": 0.1}'
WORK_BINS = 'bins: [["06:00", "09:00", 1.0]]'
LEISURE_BIN = '["18:00", "23:59", 0.5]'
LEISURE_BINS = 'bins: [["18:00", "23:59", 0.5], ["00:00", "02:00", 0.5]]'
TRIPS_ROW = '  - {key: {}, distribution: {"0": 0.2, "1": 0.3, "2": 0.4, "3": 0.1}, source: assumption}\n'
PURPOSES_ROW = "  - {key: {}, shares: {leisure: 0.4, work: 0.6}, source: assumption}\n"
LAST_MODES_ROW = "  - {key: {owns_car: false, owns_motorcycle: false}, shares: {no_vehicle: 1.0}, source: assumption}\n"

UNQUOTED_DATE = (DATE, "date: 2026-12-20")
FEMAL_ROW = '  - {key: {sex: femal}, distribution: {"0": 1.0}, source: synth}\n'

# ---- the reasons, written out
DATE_REASON = 'approval.date: 2026-12-20 is a date to YAML, not text; quote it ("2026-12-20")'
DAY_START_REASON = ("day_start: 600 is a number where a time belongs; YAML reads an unquoted time such as 18:00 as a "
                    'number, so quote the time, as in "18:00"')
FEMAL_REASON = ("trips_per_day[1]: key sex is 'femal', which names nothing: no person or household has that value "
                "(sex is one of: female, male)")
ONE_OF = {
    "sex": "female, male",
    "owns_car": "false, true",
    "owns_motorcycle": "false, true",
    "labour_status": "employed, unemployed, outside, not_working_age",
    "age_band": "0-4, 5-9, 10-14, 15-19, 20-24, 25-29, 30-34, 35-39, 40-44, 45-49, 50-54, 55-59, 60-64, 65-69, "
                "70-74, 75-79, 80-84, 85+",
}


def _count_reason(row: int, count: int) -> str:
    return (f"trips_per_day[{row}].distribution: the trip count {count} is a number to YAML, not text; "
            f'quote it ("{count}")')


def _bin_reason(profile: int, index: int, ends: str) -> str:
    """`ends` is the bin's two ends as the loader gave them, as Python prints the list."""
    return (f"depart_profiles[{profile}].bins[{index}]: {ends} holds a number where a time belongs; YAML reads an "
            f'unquoted time such as 18:00 as a number, so quote each time, as in "18:00"')


def _key_reason(row: str, field: str, shown: str) -> str:
    """`shown` is the value as Python prints it: 'femal', 1, None, b'female'."""
    return (f"{row}: key {field} is {shown}, which names nothing: no person or household has that value "
            f"({field} is one of: {ONE_OF[field]})")


def _model(tmp_path: Path, *swaps: tuple[str, str]) -> tuple[Path, dict]:
    """The synthetic model's text with each old text swapped for its new one: the file, and what the loader gives."""
    fixture = (popfix.FIX / "trip-model-synthetic.yaml").read_text(encoding="utf-8")
    text = fixture
    for old, new in swaps:
        assert fixture.count(old) == 1, f"the fixture holds {old!r} {fixture.count(old)} times, not once"
        assert text.count(old) == 1, f"an earlier swap changed {old!r}"
        text = text.replace(old, new)
    path = tmp_path / "model.yaml"
    path.write_text(text, encoding="utf-8")
    raw = config.load_trip_model(path)
    assert type(raw) is dict
    return path, raw


def _added_after(row: str, new_row: str) -> tuple[str, str]:
    """The swap that puts `new_row` on a line of its own right after `row`, which stays."""
    return row, row + new_row


def _gate_gives(raw, expected: list[str]) -> list[str]:
    reasons = config.gate(raw, ENV)
    if reasons != expected:
        pytest.fail(f"the gate gave {str(reasons)[:240]}")
    return reasons


def _none_holds(reasons: list[str], words: str) -> None:
    if any(words in r for r in reasons):
        pytest.fail(f"a reason holds {words!r}: the gate gave {str(reasons)[:200]}")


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
    if written == "written" or entry.get("written") is not False or reason not in (entry.get("reasons") or []):
        pytest.fail(f"exit 0; trips.parquet {written}; trips reasons {str(entry.get('reasons'))[:200]}")
    report = json.loads((out / "checks.json").read_text(encoding="utf-8"))["checks"]
    measured = [c["measured"] for c in report if c["name"] == "trip_model_gate"]
    if len(measured) != 1 or measured[0].get("trips_written") is not False \
            or reason not in (measured[0].get("reasons") or []):
        pytest.fail(f"exit 0; the trip_model_gate entry of checks.json is {str(measured)[:200]}")


# ---------------------------------------------------------------- rule 2: quote it


@pytest.mark.parametrize(("more", "expected"), [
    pytest.param((), [DATE_REASON], id="alone"),
    pytest.param(((RETURN_HOME, "return_home: maybe"),), [DATE_REASON, "return_home must be true or false"],
                 id="beside-another"),
])
def test_an_unquoted_date(tmp_path, more, expected):
    _, raw = _model(tmp_path, UNQUOTED_DATE, *more)
    date = raw["approval"]["date"]
    assert type(date) is datetime.date
    assert date == datetime.date(2026, 12, 20)
    _gate_gives(raw, expected)


def test_unquoted_trip_counts(tmp_path):
    _, raw = _model(tmp_path, (COUNTS, "distribution: {0: 0.2, 1: 0.3, 2: 0.4, 3: 0.1}"))
    counts = list(raw["trips_per_day"][0]["distribution"])
    assert counts == [0, 1, 2, 3]
    assert all(type(k) is int for k in counts)
    _gate_gives(raw, [_count_reason(0, 0), _count_reason(0, 1), _count_reason(0, 2), _count_reason(0, 3)])


@pytest.mark.parametrize(("written", "loaded", "ends"), [
    pytest.param("[18:00, 23:59, 0.5]", [1080, 1439, 0.5], "[1080, 1439]", id="both"),
    pytest.param('[18:00, "23:59", 0.5]', [1080, "23:59", 0.5], "[1080, '23:59']", id="start"),
    pytest.param('["18:00", 23:59, 0.5]', ["18:00", 1439, 0.5], "['18:00', 1439]", id="end"),
])
def test_an_unquoted_bin(tmp_path, written, loaded, ends):
    _, raw = _model(tmp_path, (LEISURE_BIN, written))
    got = raw["depart_profiles"][1]["bins"][0]
    assert got == loaded
    assert [type(x) for x in got] == [type(x) for x in loaded]
    reasons = config.gate(raw, ENV)
    _none_holds(reasons, "is not HH:MM")
    _gate_gives(raw, [_bin_reason(1, 0, ends)])  # one reason for the bin, also when both ends are numbers


@pytest.mark.parametrize(("written", "loaded", "expected"), [
    pytest.param('["25:00", 18:00, 0.5]', ["25:00", 1080, 0.5],
                 ["depart_profiles[1].bins[0]: '25:00' is not HH:MM", _bin_reason(1, 0, "['25:00', 1080]")],
                 id="text-start"),
    pytest.param('[18:00, "25:00", 0.5]', [1080, "25:00", 0.5], [_bin_reason(1, 0, "[1080, '25:00']")],
                 id="text-end"),
])
def test_an_unquoted_time_beside_a_text_that_is_no_time(tmp_path, written, loaded, expected):
    """A text that is no time keeps its reason beside the bin's "quote" reason when it is the start, and gets none
    when it is the end after an unquoted start: the check ends at the first of start and end that is no time, as at
    the head."""
    _, raw = _model(tmp_path, (LEISURE_BIN, written))
    got = raw["depart_profiles"][1]["bins"][0]
    assert got == loaded
    assert [type(x) for x in got] == [type(x) for x in loaded]
    _gate_gives(raw, expected)


def test_an_unquoted_day_start(tmp_path):
    _, raw = _model(tmp_path, (DAY_START, "day_start: 10:00"))
    assert type(raw["day_start"]) is int
    assert raw["day_start"] == 600
    reasons = config.gate(raw, ENV)
    _none_holds(reasons, "is not HH:MM")
    _gate_gives(raw, [DAY_START_REASON])


def test_every_time_unquoted(tmp_path):
    _, raw = _model(tmp_path, (DAY_START, "day_start: 10:00"), (WORK_BINS, "bins: [[10:00, 12:00, 1.0]]"),
                    (LEISURE_BINS, "bins: [[18:00, 23:59, 0.5], [13:00, 17:00, 0.5]]"))
    assert type(raw["day_start"]) is int
    assert raw["day_start"] == 600
    assert raw["depart_profiles"][0]["bins"] == [[600, 720, 1.0]]
    assert raw["depart_profiles"][1]["bins"] == [[1080, 1439, 0.5], [780, 1020, 0.5]]
    # a reason for day_start and one for each bin: an unreadable day_start does not hide the bins
    _gate_gives(raw, [DAY_START_REASON, _bin_reason(0, 0, "[600, 720]"), _bin_reason(1, 0, "[1080, 1439]"),
                      _bin_reason(1, 1, "[780, 1020]")])


def _day_start(raw):
    return raw["day_start"]


def _leisure_bin(raw):
    return raw["depart_profiles"][1]["bins"][0]


@pytest.mark.parametrize(("swap", "where", "loaded", "expected"), [
    pytest.param((LEISURE_BIN, "[1080, 1439, 0.5]"), _leisure_bin, [1080, 1439, 0.5],
                 _bin_reason(1, 0, "[1080, 1439]"), id="bin"),
    pytest.param((DAY_START, "day_start: 600"), _day_start, 600, DAY_START_REASON, id="day_start"),
])
def test_a_plain_number_where_a_time_belongs(tmp_path, swap, where, loaded, expected):
    """The gate cannot tell a plain 1080 from an unquoted 18:00: both are the number 1080 once loaded."""
    _, raw = _model(tmp_path, swap)
    got = where(raw)
    assert type(got) is type(loaded)
    assert got == loaded
    _gate_gives(raw, [expected])


def _true_count(raw) -> bool:
    return any(k is True for k in raw["trips_per_day"][0]["distribution"])


def _true_day_start(raw) -> bool:
    return raw["day_start"] is True


def _true_bin_start(raw) -> bool:
    return raw["depart_profiles"][1]["bins"][0][0] is True


def _true_bin_end(raw) -> bool:
    return raw["depart_profiles"][1]["bins"][0][1] is True


@pytest.mark.parametrize(("swap", "loaded_true", "expected"), [
    # beside a quoted "1": the loader refuses `true` beside an unquoted 1 as a repeated key
    pytest.param((COUNTS, 'distribution: {true: 0.2, "1": 0.3, "2": 0.4, "3": 0.1}'), _true_count,
                 "trips_per_day[0].distribution: True is not a trip count", id="count"),
    pytest.param((DAY_START, "day_start: true"), _true_day_start, "day_start True is not HH:MM", id="day_start"),
    pytest.param((LEISURE_BIN, '[true, "23:59", 0.5]'), _true_bin_start,
                 "depart_profiles[1].bins[0]: 'True' is not HH:MM", id="bin"),
    pytest.param((LEISURE_BIN, '["18:00", true, 0.5]'), _true_bin_end,
                 "depart_profiles[1].bins[0]: 'True' is not HH:MM", id="bin-end"),
])
def test_true_is_not_a_whole_number(tmp_path, swap, loaded_true, expected):
    """To Python `true` is an int. It is no unquoted count or time: it keeps its reason and is not told to quote."""
    _, raw = _model(tmp_path, swap)
    assert loaded_true(raw)
    reasons = config.gate(raw, ENV)
    _none_holds(reasons, "quote")
    _gate_gives(raw, [expected])


def test_a_build_with_an_unquoted_date_writes_no_trips(tmp_path):
    path, raw = _model(tmp_path, UNQUOTED_DATE)
    assert type(raw["approval"]["date"]) is datetime.date
    settings = popfix.region(tmp_path / "region")
    r = _build(settings, tmp_path / "store", path)
    _no_trips(r, tmp_path / "store", DATE_REASON)


# ---------------------------------------------------------------- rule 4: a key value that names nothing


def _trips_row(key: str) -> str:
    """A second `trips_per_day` row. Its source is `synth`: `assumption` on a row that reads sex, age or labour
    status gets a reason of its own."""
    return f'  - {{key: {{{key}}}, distribution: {{"0": 1.0}}, source: synth}}\n'


@pytest.mark.parametrize(("after", "row", "at", "field", "loaded", "expected"), [
    pytest.param(TRIPS_ROW, FEMAL_ROW, ("trips_per_day", 1), "sex", "femal", FEMAL_REASON, id="femal"),
    pytest.param(TRIPS_ROW, _trips_row("sex: 1"), ("trips_per_day", 1), "sex", 1,
                 _key_reason("trips_per_day[1]", "sex", "1"), id="1"),
    pytest.param(TRIPS_ROW, _trips_row("sex: [female]"), ("trips_per_day", 1), "sex", ["female"],
                 _key_reason("trips_per_day[1]", "sex", "['female']"), id="list"),
    pytest.param(TRIPS_ROW, _trips_row("sex: null"), ("trips_per_day", 1), "sex", None,
                 _key_reason("trips_per_day[1]", "sex", "None"), id="null"),
    pytest.param(TRIPS_ROW, _trips_row("sex: {a: 1}"), ("trips_per_day", 1), "sex", {"a": 1},
                 _key_reason("trips_per_day[1]", "sex", "{'a': 1}"), id="mapping"),
    pytest.param(TRIPS_ROW, _trips_row("sex: 5"), ("trips_per_day", 1), "sex", 5,
                 _key_reason("trips_per_day[1]", "sex", "5"), id="5"),
    pytest.param(TRIPS_ROW, _trips_row("sex: 1.5"), ("trips_per_day", 1), "sex", 1.5,
                 _key_reason("trips_per_day[1]", "sex", "1.5"), id="1.5"),
    pytest.param(TRIPS_ROW, _trips_row("age_band: 85"), ("trips_per_day", 1), "age_band", 85,
                 "trips_per_day[1]: key age_band is 85, which names nothing: no person or household has that value "
                 "(age_band is one of: 0-4, 5-9, 10-14, 15-19, 20-24, 25-29, 30-34, 35-39, 40-44, 45-49, 50-54, "
                 "55-59, 60-64, 65-69, 70-74, 75-79, 80-84, 85+)", id="age-85"),
    pytest.param(PURPOSES_ROW, "  - {key: {labour_status: employd}, shares: {work: 1.0}, source: synth}\n",
                 ("purposes", 1), "labour_status", "employd",
                 "purposes[1]: key labour_status is 'employd', which names nothing: no person or household has that "
                 "value (labour_status is one of: employed, unemployed, outside, not_working_age)", id="purposes"),
    pytest.param(LAST_MODES_ROW, '  - {key: {owns_car: "true"}, shares: {no_vehicle: 1.0}, source: assumption}\n',
                 ("modes", 4), "owns_car", "true",
                 "modes[4]: key owns_car is 'true', which names nothing: no person or household has that value "
                 "(owns_car is one of: false, true)", id="modes"),
])
def test_a_key_value_that_names_nothing(tmp_path, after, row, at, field, loaded, expected):
    _, raw = _model(tmp_path, _added_after(after, row))
    block, index = at
    assert len(raw[block]) == index + 1
    key = raw[block][index]["key"]
    assert list(key) == [field]
    assert type(key[field]) is type(loaded)
    assert key[field] == loaded
    _gate_gives(raw, [expected])


def test_a_key_value_that_names_nothing_where_no_row_covers(tmp_path):
    only_row = '  - {key: {sex: femal}, distribution: {"0": 0.2, "1": 0.3, "2": 0.4, "3": 0.1}, source: synth}\n'
    _, raw = _model(tmp_path, (TRIPS_ROW, only_row))
    assert len(raw["trips_per_day"]) == 1
    assert raw["trips_per_day"][0]["key"] == {"sex": "femal"}
    assert raw["trips_per_day"][0]["source"] == "synth"
    reasons = config.gate(raw, ENV)
    named = _key_reason("trips_per_day[0]", "sex", "'femal'")
    uncovered = [r for r in reasons if r.startswith("trips_per_day: no row matches")]
    if named not in reasons or not uncovered:
        pytest.fail(f"the gate gave {str(reasons)[:240]}")


def test_a_binary_key_value_names_nothing(tmp_path):
    _, raw = _model(tmp_path, _added_after(TRIPS_ROW, _trips_row("sex: !!binary ZmVtYWxl")))
    assert len(raw["trips_per_day"]) == 2
    value = raw["trips_per_day"][1]["key"]["sex"]
    assert type(value) is bytes
    assert value == b"female"
    _gate_gives(raw, [_key_reason("trips_per_day[1]", "sex", "b'female'")])


def test_a_build_with_a_key_value_that_names_nothing_writes_no_trips(tmp_path):
    path, raw = _model(tmp_path, _added_after(TRIPS_ROW, FEMAL_ROW))
    assert raw["trips_per_day"][1]["key"] == {"sex": "femal"}
    settings = popfix.region(tmp_path / "region")
    r = _build(settings, tmp_path / "store", path)
    _no_trips(r, tmp_path / "store", FEMAL_REASON)
