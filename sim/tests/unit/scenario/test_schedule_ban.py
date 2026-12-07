"""M5b task 4: the schedule and the lorry-ban warning (R3.2, R3.3, R4.1, R4.2; design §6.1, §7). Host-only.

Every time, weight and fleet here is invented.
"""

import pytest

from simkit import study
from simkit.scenario import ban, schedule
from simkit.scenario.models import Fleet


def spec(region="klang-valley", window=("22:00", "23:00"), first="22:00", headway=10.0, count=3, fleet="mixer-v0"):
    return study.StudySpec.model_validate({
        "study_id": "s1",
        "scenario": {"region": region, "network_version": "v1", "population": "p1", "site": "site01",
                     "window": {"start": window[0], "end": window[1]}, "worlds": {"dry": "w1"}},
        "conditions": ["dry"],
        "deliveries": [{"fleet": fleet, "count": count, "origin": "yard", "gate": ["north", "south"],
                        "first_departure": first, "headway_min": headway}],
        "seeds": 1})


def fleet(gvw):
    n = {"value": 1.0, "source": "assumption"}
    return Fleet.model_validate({"id": "mixer-v0", "approval": {"by": "x", "date": "y"}, "vclass": "truck",
                                 "length_m": n, "width_m": n, "accel": n, "decel": n, "mass_kg": "unknown",
                                 "gvw_kg": gvw if gvw == "unknown" else {"value": gvw, "source": "assumption"}})


# ---------------------------------------------------------------- schedule


def test_departures_and_midnight():
    assert schedule.departures("22:00", 10, 3, "22:00", "23:00") == [79200, 79800, 80400]
    assert schedule.departures("00:30", 10, 2, "22:00", "04:00") == [88200, 88800]  # window crosses midnight
    assert schedule.departures("21:30", 10, 1, "22:00", "23:00") == [77400]  # not crossing: no shift
    assert schedule.departures("00:30", 10, 1, "00:00", "04:00") == [1800]  # starts at midnight: no shift


def test_fractional_headways_round_up_to_the_step():
    assert schedule.departures("22:00", 0.1, 3, "22:00", "23:00") == [79200, 79206, 79212]  # exactly 6 s
    assert schedule.departures("22:00", 6.33, 2, "22:00", "23:00") == [79200, 79580]  # 379.8 s rounds up
    assert schedule.departures("22:00", 1199.5 / 120, 3, "22:00", "23:00", step=0.5)[2] == 80399.5
    assert schedule.departures("22:00", 1199.5 / 120, 3, "22:00", "23:00")[2] == 80400


def test_due_keeps_begin_to_end_minus_step():
    assert schedule.due([79199, 79200, 80399, 80400], 79200, 80400) == [79200, 80399]
    assert schedule.due([80399.5], 79200, 80400, step=0.5) == [80399.5]
    assert schedule.run_window("22:00", "04:00") == (79200, 100800)


def test_not_due_warns_per_swept_combination():
    assert schedule.not_due(spec(window=("22:00", "23:00"), count=3, headway=10.0)) == []
    lines = schedule.not_due(spec(window=("22:00", "22:15"), count=3, headway=[5.0, 10.0]))
    assert len(lines) == 1 and "headway 10.0 min: 1 of 3 departures fall outside the run 22:00-22:15" in lines[0]


# ---------------------------------------------------------------- the ban


def test_ban_windows_on_both_days():
    assert ban.windows_s() == [(23400, 34200), (59400, 70200), (109800, 120600), (145800, 156600)]


@pytest.mark.parametrize(("gvw", "warns", "weight"), [
    (25000, True, "registered weight 25000 kg"),
    (7500, False, None),
    (7000, False, None),
    ("unknown", True, "not known: may be over 7.5 t"),
])
def test_ban_weights(gvw, warns, weight):
    out = ban.warnings(spec(window=("06:00", "10:00"), first="06:20", headway=10.0, count=3),
                       {"mixer-v0": fleet(gvw)})
    assert bool(out) is warns
    if warns:
        assert out[0].departures == ("06:30", "06:40") and weight in out[0].text()  # 06:20 is before it
        assert ban.NOT_CHECKED in out[0].text() and "gate north/south" in out[0].text()


def test_ban_boundaries_and_the_next_morning():
    f = {"mixer-v0": fleet(25000)}
    out = ban.warnings(spec(window=("06:00", "10:00"), first="06:30", headway=180.0, count=2), f)
    assert out[0].departures == ("06:30",)  # 06:30 is in; 09:30 is not: [start, end)
    out = ban.warnings(spec(window=("22:00", "08:00"), first="06:40", headway=10.0, count=1), f)
    assert out[0].departures == ("06:40",)  # a night window reaching into the next morning's ban
    assert ban.warnings(spec(window=("22:00", "23:00")), f) == []  # no departure in a ban window
    assert ban.warnings(spec(region="golden", window=("06:00", "10:00"), first="07:00"), f) == []  # not a ban region


def test_every_swept_combination_is_checked():
    out = ban.warnings(spec(window=("06:00", "18:00"), first=["06:00", "17:00"], headway=[1.0, 240.0], count=2),
                       {"mixer-v0": fleet(25000)})
    # 06:00 + 1 min and 06:00 + 240 min (10:00) both miss the ban; 17:00 is in it either way
    assert {(w.first_departure, w.headway_min) for w in out} == {("17:00", 1.0), ("17:00", 240.0)}
