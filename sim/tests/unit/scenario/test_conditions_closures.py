"""M5b task 7: conditions and closures in a session (R5.1-R5.6; design §8, §9). Host-only.

The networks are tiny hand-written network files (only what the streaming reader reads); every value is invented.
"""

import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

from simkit.errors import InvalidInput
from simkit.models import GateApproach
from simkit.scenario import check, closures, conditions, netread
from simkit.scenario.models import ClosureFile, Condition
from simkit.scenario.sumoxml import open_root

GOLDEN = (79200, 80100)  # 22:00-22:15


def _net(tmp_path: Path, edges: str, connections: str = "") -> Path:
    path = tmp_path / "n.net.xml"
    path.write_text(f'<net><edge id=":J_0" function="internal"><lane id=":J_0_0" index="0" speed="5"/></edge>'
                    f'{edges}{connections}</net>', encoding="utf-8")
    return path


def _lanes(eid: str, *speeds: float, allow: str = "") -> str:
    lanes = "".join(f'<lane id="{eid}_{i}" index="{i}" speed="{s}"{allow}/>' for i, s in enumerate(speeds))
    return f'<edge id="{eid}">{lanes}</edge>'


def _con(frm, to, fl, tl):
    return f'<connection from="{frm}" to="{to}" fromLane="{fl}" toLane="{tl}"/>'


def condition(*changes) -> Condition:
    return Condition.model_validate({"id": "c-v0", "approval": {"by": "x", "date": "y"}, "changes": list(changes)})


def n(v):
    return {"value": v, "source": "assumption"}


def win(a, b):
    return {"start": n(a), "end": n(b)}


# ---------------------------------------------------------------- windows and factors


def test_windows():
    ws = conditions.window_s
    assert ws("whole_run", *GOLDEN) == GOLDEN
    w = condition({"kind": "lane_speed_factor", "window": win("22:05", "22:10"), "factor": n(0.5)}).changes[0].window
    assert ws(w, *GOLDEN) == (79500, 79800)
    w = condition({"kind": "lane_speed_factor", "window": win("23:00", "01:00"), "factor": n(0.5)}).changes[0].window
    assert ws(w, 79200, 100800) == (82800, 90000)  # across midnight
    w = condition({"kind": "lane_speed_factor", "window": win("21:00", "22:05"), "factor": n(0.5)}).changes[0].window
    assert ws(w, *GOLDEN) == (79200, 79500)  # clipped to the run
    w = condition({"kind": "lane_speed_factor", "window": win("15:00", "17:00"), "factor": n(0.5)}).changes[0].window
    assert ws(w, *GOLDEN) is None  # an afternoon storm misses a night run


@pytest.mark.parametrize(("a", "b", "run", "want"), [
    # The window recurs daily; the run takes its first occurrence that overlaps [begin, end).
    # A study across midnight, 22:00-04:00 = [79200, 100800):
    ("21:00", "23:00", (79200, 100800), (79200, 82800)),  # began before the study start
    ("18:00", "06:00", (79200, 100800), (79200, 100800)),  # covers the whole run
    ("20:00", "02:00", (79200, 100800), (79200, 93600)),
    ("23:00", "01:00", (79200, 100800), (82800, 90000)),
    ("00:30", "02:00", (79200, 100800), (88200, 93600)),  # after midnight: the next day
    ("03:00", "05:00", (79200, 100800), (97200, 100800)),
    ("04:00", "05:00", (79200, 100800), None),  # starts as the study ends
    ("05:00", "07:00", (79200, 100800), None),
    ("03:00", "23:30", (79200, 100800), (79200, 84600)),  # two occurrences overlap: the first is used
    ("19:30", "20:30", (72000, 93600), (72000, 73800)),  # 20:00-02:00
    # Studies that do not cross midnight (review D1: a window from the evening before must still count):
    ("21:00", "23:00", (79200, 82800), (79200, 82800)),  # 22:00-23:00
    ("22:00", "07:00", (21600, 36000), (21600, 25200)),  # a flood from the night before, study 06:00-10:00
    ("22:00", "02:00", (1800, 10800), (1800, 7200)),  # study 00:30-03:00
    ("23:00", "01:00", (0, 21600), (0, 3600)),  # study 00:00-06:00
    ("15:00", "17:00", (21600, 36000), None),
])
def test_windows_around_midnight(a, b, run, want):
    w = condition({"kind": "lane_speed_factor", "window": win(a, b), "factor": n(0.5)}).changes[0].window
    assert conditions.window_s(w, *run) == want


def test_the_recorded_window_does_not_depend_on_the_order_of_changes(speeds_net, tmp_path):
    """Review D2: the timed change sets the window, whether the type factors come before or after it; a missed storm
    still records none."""
    factors = {"kind": "vtype_factors", "window": "whole_run", "factors": {"tau": n(1.1)}}
    storm = {"kind": "lane_speed_factor", "window": win("22:05", "22:10"), "factor": n(0.5)}
    missed = {"kind": "lane_speed_factor", "window": win("15:00", "16:00"), "factor": n(0.5)}
    for i, changes in enumerate(([factors, storm], [storm, factors])):
        res = conditions.write(condition(*changes), speeds_net, "v1", *GOLDEN, tmp_path / f"o{i}.add.xml")
        assert res.window_s == [79500, 79800] and res.sign_groups == 3
    res = conditions.write(condition(factors, missed), speeds_net, "v1", *GOLDEN, tmp_path / "m.add.xml")
    assert res.window_s is None and res.sign_groups == 0


def test_factors_multiply():
    c = condition({"kind": "vtype_factors", "window": "whole_run", "factors": {"tau": n(1.1), "accel": n(0.9)}},
                  {"kind": "vtype_factors", "window": "whole_run", "factors": {"tau": n(1.2)}})
    assert conditions.factors(c) == pytest.approx({"accel": 0.9, "tau": 1.32})
    assert conditions.factors(None) == {}


# ---------------------------------------------------------------- speed signs


@pytest.fixture
def speeds_net(tmp_path):
    return _net(tmp_path, _lanes("E", 10, 13.89, 20) + _lanes("F", 13.89))


def signs(path: Path):
    return {s.get("id"): (s.get("lanes"), [(st.get("time"), st.get("speed")) for st in s.iter("step")])
            for s in ET.parse(path).getroot().iter("variableSpeedSign")}


def test_one_sign_per_original_limit_with_explicit_restore(speeds_net, tmp_path):
    c = condition({"kind": "lane_speed_factor", "window": win("22:05", "22:10"), "factor": n(0.5)})
    res = conditions.write(c, speeds_net, "v1", *GOLDEN, tmp_path / "c.add.xml")
    assert signs(res.path) == {
        "cond.vss.0.0": ("E_0", [("79500", "5"), ("79800", "10")]),
        "cond.vss.0.1": ("E_1 F_0", [("79500", "6.945"), ("79800", "13.89")]),
        "cond.vss.0.2": ("E_2", [("79500", "10"), ("79800", "20")]),
    }
    assert res.window_s == [79500, 79800] and res.lanes_changed == 4 and res.sign_groups == 3
    assert 'xsi:noNamespaceSchemaLocation="http://sumo.dlr.de/xsd/additional_file.xsd"' in res.path.read_text()


def test_whole_run_has_no_restore_and_a_missed_window_changes_nothing(speeds_net, tmp_path):
    c = condition({"kind": "lane_speed_factor", "window": "whole_run", "factor": n(0.9)})
    res = conditions.write(c, speeds_net, "v1", *GOLDEN, tmp_path / "a.add.xml")
    assert all(len(steps) == 1 for _, steps in signs(res.path).values())
    c = condition({"kind": "lane_speed_factor", "window": win("15:00", "17:00"), "factor": n(0.9)})
    res = conditions.write(c, speeds_net, "v1", *GOLDEN, tmp_path / "b.add.xml")
    assert signs(res.path) == {} and res.window_s is None and res.lanes_changed == 0


def test_a_factors_only_condition_records_the_whole_run(speeds_net, tmp_path):
    """Review: vtype_factors change every type for the whole run, so the record must not say nothing changed."""
    c = condition({"kind": "vtype_factors", "window": "whole_run", "factors": {"tau": n(1.1)}})
    res = conditions.write(c, speeds_net, "v1", *GOLDEN, tmp_path / "f.add.xml")
    assert signs(res.path) == {} and res.window_s == list(GOLDEN)


# ---------------------------------------------------------------- closed edges

T4 = (_lanes("ZA", 13.89) + _lanes("AB", 13.89) + _lanes("WB", 13.89) + _lanes("BC", 13.89, 13.89)
      + _lanes("CD", 13.89), _con("ZA", "AB", 0, 0) + _con("AB", "BC", 0, 0) + _con("AB", "BC", 0, 1)
      + _con("WB", "BC", 0, 0) + _con("BC", "CD", 0, 0) + _con("BC", "CD", 1, 0))


def closed(version="v1", edges=("BC",)):
    return condition({"kind": "closed_edges", "window": win("22:05", "22:10"), "network_version": version,
                      "edges": {"value": list(edges), "source": "assumption"}})


def test_closed_edges_soft_closing_with_every_incoming_edge(tmp_path):
    net = _net(tmp_path, *T4)
    res = conditions.write(closed(), net, "v1", *GOLDEN, tmp_path / "c.add.xml")
    r = ET.parse(res.path).getroot().find("rerouter")
    assert r.get("edges") == "AB WB"  # every edge with a connection into the closed edge
    i = r.find("interval")
    assert (i.get("begin"), i.get("end")) == ("79500", "79800")
    assert [c.get("id") for c in i.iter("closingReroute")] == ["BC"]
    assert i.find("closingReroute").get("disallow") is None  # soft: no permission change (OQ-11)
    assert res.closed_edges == ["BC"] and res.closed_window_s == [79500, 79800]


def test_closed_edges_refusals(tmp_path):
    net = _net(tmp_path, *T4)
    with pytest.raises(InvalidInput, match="belong to network 'v0', not the run's 'v1'"):
        conditions.write(closed(version="v0"), net, "v1", *GOLDEN, tmp_path / "c.add.xml")
    with pytest.raises(InvalidInput, match=r"closed edges \['XX'\] are not in the session network"):
        conditions.write(closed(edges=("XX",)), net, "v1", *GOLDEN, tmp_path / "c.add.xml")
    missed = condition({"kind": "closed_edges", "window": win("15:00", "16:00"), "network_version": "v0",
                        "edges": {"value": ["BC"], "source": "assumption"}})
    with pytest.raises(InvalidInput, match="belong to network 'v0'"):  # checked even when the window misses the run
        conditions.write(missed, net, "v1", *GOLDEN, tmp_path / "c.add.xml")


def _routes(tmp_path: Path, body: str, name="r.rou.xml") -> Path:
    path = tmp_path / name
    path.write_text(open_root("routes", "routes_file.xsd") + body + "</routes>\n", encoding="utf-8")
    return path


def test_closed_edge_crossings_are_counted(tmp_path):
    r = _routes(tmp_path, '<route id="r1" edges="WB BC CD"/>'
                '<vehicle id="a" depart="79300"><route edges="ZA AB BC CD"/></vehicle>'
                '<vehicle id="b" depart="79400" route="r1"/>'
                '<vehicle id="c" depart="79900"><route edges="ZA AB BC CD"/></vehicle>'
                '<vehicle id="d" depart="79300"><route edges="ZA AB"/></vehicle>'
                '<flow id="f" begin="79500" end="80000" period="100"><route edges="WB BC CD"/></flow>')
    # a and b; c departs after; d never uses BC; the flow's 79500, 79600 and 79700 vehicles (review: flows count)
    assert check.closed_edges([r], ["BC"], until=79800) == 5
    p = _routes(tmp_path, '<flow id="p" begin="0" end="9" probability="0.5"><route edges="BC"/></flow>', "p.rou.xml")
    assert check.closed_edges([p], ["BC"], until=79800) is None  # a probability flow cannot be counted


# ---------------------------------------------------------------- lane closures

JUNCTION = (_lanes("WJ", 13.89, 13.89) + _lanes("JE", 13.89, 13.89) + _lanes("JN", 13.89) + _lanes("XW", 13.89)
            + _lanes("AW", 13.89),
            _con("WJ", "JE", 0, 0) + _con("WJ", "JE", 1, 1) + _con("WJ", "JN", 0, 0)  # left turn from the kerb lane
            + _con("XW", "WJ", 0, 0)  # a side road entering the kerb lane only
            + _con("AW", "WJ", 0, 0) + _con("AW", "WJ", 0, 1))
GATES = [GateApproach(id="west.a1", gate="west", lanes=["WJ_1"], pos=1.0, end_pos=200.0),
         GateApproach(id="north.a1", gate="north", lanes=["JN_0"], pos=1.0, end_pos=200.0)]


def closure_file(*closures_):
    return ClosureFile.model_validate({"id": "site", "approval": {"by": "x", "date": "y"},
                                       "closures": list(closures_)})


KERB = {"id": "kerb-west", "approaches": ["west.a1"], "source": "assumption"}


def test_kerb_lane_closure_keeps_the_fleets_classes(tmp_path):
    net = _net(tmp_path, *JUNCTION)
    res = closures.write(closure_file(KERB), ["kerb-west"], "site", GATES, ["truck"], net, *GOLDEN,
                         tmp_path / "c.add.xml")
    r = ET.parse(res.path).getroot().find("rerouter")
    assert r.get("id") == "closure.kerb-west" and r.get("edges") == "WJ"
    lane = r.find("interval").find("closingLaneReroute")
    assert (lane.get("id"), lane.get("allow")) == ("WJ_0", "truck")  # the kerb lane, whatever lane gates.json names
    assert res.closed_lanes == ["WJ_0"]
    res = closures.write(closure_file(KERB), ["kerb-west"], "site", GATES, [], net, *GOLDEN, tmp_path / "d.add.xml")
    lane = ET.parse(res.path).getroot().find("rerouter").find("interval").find("closingLaneReroute")
    assert "allow" not in lane.attrib  # no fleets: closed to every class; never an empty allow


def test_a_closure_that_would_shut_an_edge_to_a_class_is_refused(tmp_path):
    """Review: an edge whose only other lane is a bus lane is, for cars, a one-lane edge (D9)."""
    gates = [GateApproach(id="east.a1", gate="east", lanes=["WJB_1"], pos=1.0, end_pos=200.0)]
    kerb = {"id": "kerb-east", "approaches": ["east.a1"], "source": "assumption"}
    with pytest.raises(InvalidInput, match=r"no other lane of edge 'WJB' allows \['delivery', 'motorcycle', "
                                           r"'passenger', 'trailer'\]"):
        closures.write(closure_file(kerb), ["kerb-east"], "site", gates, ["bus", "truck"],
                       _net(tmp_path, *BUS_LANE), *GOLDEN, tmp_path / "c.add.xml")


@pytest.mark.parametrize(("file", "enabled", "message"), [
    (None, ["golden-gate-lane"], "closure golden-gate-lane is not defined for site site"),
    (closure_file(KERB), ["other"], "closure other is not defined for site site"),
    (closure_file({"id": "n", "approaches": ["north.a1"], "source": "assumption"}), ["n"], "has one lane"),
    (closure_file({"id": "x", "approaches": ["south.a1"], "source": "assumption"}), ["x"],
     "approach 'south.a1' is not in the site's gates.json"),
])
def test_closure_refusals(tmp_path, file, enabled, message):
    with pytest.raises(InvalidInput, match=message):
        closures.write(file, enabled, "site", GATES, ["truck"], _net(tmp_path, *JUNCTION), *GOLDEN,
                       tmp_path / "c.add.xml")


TYPES = '<vType id="car" vClass="passenger"/><vType id="lorry" vClass="truck"/>'


def lane_check(tmp_path, body, kept=("truck",), net_parts=JUNCTION):
    net = netread.read(_net(tmp_path, *net_parts), connections=True)
    check.closures([_routes(tmp_path, TYPES + body)], [], ["WJ_0"], net, kept)


@pytest.mark.parametrize(("body", "message"), [
    ('<vehicle id="side" depart="1"><route edges="XW WJ JE"/></vehicle>', "uses XW -> WJ"),
    ('<vehicle id="left" depart="1"><route edges="WJ JN"/></vehicle>', "uses WJ -> JN"),
    ('<route id="r" edges="WJ JN"/><vehicle id="left2" depart="1" route="r"/>', "uses WJ -> JN"),
    ('<vehicle id="kerb" depart="1" departLane="0"><route edges="WJ JE"/></vehicle>', "departs on the closed lane"),
    # trips and flows (review): a trip whose every route needs the closed lane, a flow with a fixed route
    ('<trip id="t" type="car" depart="3" from="XW" to="JE"/>', "trip t \\(passenger\\) has no route from XW to JE"),
    ('<flow id="f" type="car" begin="0" end="10" period="5"><route edges="XW WJ JE"/></flow>', "f .* uses XW -> WJ"),
    ('<flow id="g" type="car" begin="0" end="10" period="5" from="WJ" to="JN"/>', "trip g .* no route from WJ"),
])
def test_cut_connections_refused(tmp_path, body, message):
    with pytest.raises(InvalidInput, match=message):
        lane_check(tmp_path, body)


def test_uncut_routes_pass(tmp_path):
    lane_check(tmp_path, '<vehicle id="a" depart="1"><route edges="AW WJ JE"/></vehicle>'
               '<vehicle id="b" depart="2" departLane="1"><route edges="WJ JE"/></vehicle>'
               '<trip id="t" type="car" depart="3" from="AW" to="JE"/>')


def test_the_fleets_classes_keep_the_kerb_lane(tmp_path):
    """Trucks pass the closure (`allow`), so a truck may still turn off, enter or depart on the kerb lane."""
    lane_check(tmp_path, '<vehicle id="a" type="lorry" depart="1"><route edges="XW WJ JN"/></vehicle>'
               '<vehicle id="b" type="lorry" depart="2" departLane="0"><route edges="WJ JE"/></vehicle>'
               '<trip id="t" type="lorry" depart="3" from="XW" to="JN"/>')
    with pytest.raises(InvalidInput, match="uses WJ -> JN"):  # with no fleet, trucks lose it too
        lane_check(tmp_path, '<vehicle id="a" type="lorry" depart="1"><route edges="WJ JN"/></vehicle>', kept=())


BUS_LANE = (_lanes("WJ", 13.89) + '<edge id="WJB"><lane id="WJB_0" index="0" speed="13.89"/>'
            '<lane id="WJB_1" index="1" speed="13.89" allow="bus"/></edge>' + _lanes("JE", 13.89),
            _con("WJ", "WJB", 0, 0) + _con("WJ", "WJB", 0, 1) + _con("WJB", "JE", 0, 0) + _con("WJB", "JE", 1, 0))


def test_other_lanes_permissions_count(tmp_path):
    """Review: when the other lane is a bus lane, closing the kerb lane cuts the edge for cars."""
    net = netread.read(_net(tmp_path, *BUS_LANE), connections=True)
    r = _routes(tmp_path, TYPES + '<vehicle id="c" type="car" depart="1"><route edges="WJ WJB JE"/></vehicle>')
    with pytest.raises(InvalidInput, match="uses WJ -> WJB"):
        check.closures([r], [], ["WJB_0"], net, ("truck",))


def test_vehicle_classes_come_from_the_additional_files_too(tmp_path):
    net = netread.read(_net(tmp_path, *JUNCTION), connections=True)
    add = _routes(tmp_path, '<vType id="persona.truck" vClass="truck"/>', name="p.add.xml")
    r = _routes(tmp_path, '<vehicle id="a" type="persona.truck" depart="1"><route edges="WJ JN"/></vehicle>')
    check.closures([r], [add], ["WJ_0"], net, ("truck",))
