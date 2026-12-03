import os
import time
from datetime import UTC, date, datetime

import pytest

from simkit import timewin

DAY = date(2026, 12, 3)

CASES = [
    ("22:00", "04:00", (79_200, 100_800)),
    ("00:00", "06:00", (0, 21_600)),
    ("06:30", "09:30", (23_400, 34_200)),
    ("23:59", "00:01", (86_340, 86_460)),
    ("12:00", "11:59", (43_200, 129_540)),
]


def run_all_cases():
    out = []
    for start, end, _ in CASES:
        b, e = timewin.window_to_sumo(start, end)
        out.append((b, e, timewin.sumo_to_local(e, DAY).isoformat(), timewin.sumo_to_utc(e, DAY).isoformat()))
    return out


@pytest.mark.parametrize("start,end,expected", CASES)
def test_window_to_sumo(start, end, expected):
    assert timewin.window_to_sumo(start, end) == expected


def test_equal_start_and_end_is_invalid():
    with pytest.raises(ValueError):
        timewin.window_to_sumo("22:00", "22:00")


@pytest.mark.parametrize("bad", ["24:00", "7:00", "07:60", "0700", "", "07:00:00"])
def test_bad_times_rejected(bad):
    with pytest.raises(ValueError):
        timewin.hhmm_to_seconds(bad)


def test_post_midnight_seconds_map_to_next_local_day():
    local = timewin.sumo_to_local(100_800, DAY)  # 04:00 the next morning
    assert local.isoformat() == "2026-12-04T04:00:00+08:00"
    assert timewin.sumo_to_utc(100_800, DAY) == datetime(2026, 12, 3, 20, 0, tzinfo=UTC)


def test_round_trip():
    for t in (0, 79_200, 86_399, 86_400, 100_800):
        assert timewin.local_to_sumo(timewin.sumo_to_local(t, DAY), DAY) == t


def test_naive_datetime_rejected():
    with pytest.raises(ValueError):
        timewin.local_to_sumo(datetime(2026, 12, 3, 22, 0), DAY)


@pytest.mark.skipif(not hasattr(time, "tzset"), reason="time.tzset is POSIX-only")
@pytest.mark.parametrize("tz", ["Asia/Tokyo", "America/New_York", "UTC"])
def test_results_do_not_depend_on_tz(tz, monkeypatch):
    baseline = run_all_cases()
    monkeypatch.setenv("TZ", tz)
    time.tzset()
    try:
        assert run_all_cases() == baseline
    finally:
        monkeypatch.delenv("TZ", raising=False)
        os.environ.pop("TZ", None)
        time.tzset()
