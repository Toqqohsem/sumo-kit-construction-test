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
    assert ws("whole_run", "22:00", "22:15", *GOLDEN) == GOLDEN
    w = condition({"kind": "lane_speed_factor", "window": win("22:05", "22:10"), "factor": n(0.5)}).changes[0].window
    assert ws(w, "22:00", "22:15", *GOLDEN) == (79500, 79800)
    w = condition({"kind": "lane_speed_factor", "window": win("23:00", "01:00"), "factor": n(0.5)}).changes[0].window
    assert ws(w, "22:00", "04:00", 79200, 100800) == (82800, 90000)  # across midnight
    w = condition({"kind": "lane_speed_factor", "window": win("21:00", "22:05"), "factor": n(0.5)}).changes[0].window
    assert ws(w, "22:00", "22:15", *GOLDEN) == (79200, 79500)  # clipped to the run
    w = condition({"kind": "lane_speed_factor", "window": win("15:00", "17:00"), "factor": n(0.5)}).changes[0].window
    assert ws(w, "22:00", "22:15", *GOLDEN) is None  # an afternoon storm misses a night run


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
    res = conditions.write(c, speeds_net, "v1", "22:00", "22:15", *GOLDEN, tmp_path / "c.add.xml")
    assert signs(res.path) == {
        "cond.vss.0.0": ("E_0", [("79500", "5"), ("79800", "10")]),
        "cond.vss.0.1": ("E_1 F_0", [("79500", "6.945"), ("79800", "13.89")]),
        "cond.vss.0.2": ("E_2", [("79500", "10"), ("79800", "20")]),
    }
    assert res.window_s == [79500, 79800] and res.lanes_changed == 4
    assert 'xsi:noNamespaceSchemaLocation="http://sumo.dlr.de/xsd/additional_file.xsd"' in res.path.read_text()


def test_whole_run_has_no_restore_and_a_missed_window_changes_nothing(speeds_net, tmp_path):
    c = condition({"kind": "lane_speed_factor", "window": "whole_run", "factor": n(0.9)})
    res = conditions.write(c, speeds_net, "v1", "22:00", "22:15", *GOLDEN, tmp_path / "a.add.xml")
    assert all(len(steps) == 1 for _, steps in signs(res.path).values())
    c = condition({"kind": "lane_speed_factor", "window": win("15:00", "17:00"), "factor": n(0.9)})
    res = conditions.write(c, speeds_net, "v1", "22:00", "22:15", *GOLDEN, tmp_path / "b.add.xml")
    assert signs(res.path) == {} and res.window_s is None and res.lanes_changed == 0


# ---------------------------------------------------------------- closed edges

T4 = (_lanes("ZA", 13.89) + _lanes("AB", 13.89) + _lanes("WB", 13.89) + _lanes("BC", 13.89, 13.89)
      + _lanes("CD", 13.89), _con("ZA", "AB", 0, 0) + _con("AB", "BC", 0, 0) + _con("AB", "BC", 0, 1)
      + _con("WB", "BC", 0, 0) + _con("BC", "CD", 0, 0) + _con("BC", "CD", 1, 0))


def closed(version="v1", edges=("BC",)):
    return condition({"kind": "closed_edges", "window": win("22:05", "22:10"), "network_version": version,
                      "edges": {"value": list(edges), "source": "assumption"}})


def test_closed_edges_soft_closing_with_every_incoming_edge(tmp_path):
    net = _net(tmp_path, *T4)
    res = conditions.write(closed(), net, "v1", "22:00", "22:15", *GOLDEN, tmp_path / "c.add.xml")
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
        conditions.write(closed(version="v0"), net, "v1", "22:00", "22:15", *GOLDEN, tmp_path / "c.add.xml")
    with pytest.raises(InvalidInput, match=r"closed edges \['XX'\] are not in the session network"):
        conditions.write(closed(edges=("XX",)), net, "v1", "22:00", "22:15", *GOLDEN, tmp_path / "c.add.xml")


def _routes(tmp_path: Path, body: str, name="r.rou.xml") -> Path:
    path = tmp_path / name
    path.write_text(open_root("routes", "routes_file.xsd") + body + "</routes>\n", encoding="utf-8")
    return path


def test_closed_edge_crossings_are_counted(tmp_path):
    r = _routes(tmp_path, '<route id="r1" edges="WB BC CD"/>'
                '<vehicle id="a" depart="79300"><route edges="ZA AB BC CD"/></vehicle>'
                '<vehicle id="b" depart="79400" route="r1"/>'
                '<vehicle id="c" depart="79900"><route edges="ZA AB BC CD"/></vehicle>'
                '<vehicle id="d" depart="79300"><route edges="ZA AB"/></vehicle>')
    assert check.closed_edges([r], ["BC"], until=79800) == 2  # a and b; c departs after; d never uses BC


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


@pytest.mark.parametrize(("body", "message"), [
    ('<vehicle id="side" depart="1"><route edges="XW WJ JE"/></vehicle>', "uses XW -> WJ"),
    ('<vehicle id="left" depart="1"><route edges="WJ JN"/></vehicle>', "uses WJ -> JN"),
    ('<route id="r" edges="WJ JN"/><vehicle id="left2" depart="1" route="r"/>', "uses WJ -> JN"),
    ('<vehicle id="kerb" depart="1" departLane="0"><route edges="WJ JE"/></vehicle>', "departs on the closed lane"),
])
def test_cut_connections_refused(tmp_path, body, message):
    net = netread.read(_net(tmp_path, *JUNCTION), connections=True)
    with pytest.raises(InvalidInput, match=message):
        check.closures([_routes(tmp_path, body)], ["WJ_0"], net.connections)


def test_uncut_routes_pass(tmp_path):
    net = netread.read(_net(tmp_path, *JUNCTION), connections=True)
    ok = _routes(tmp_path, '<vehicle id="a" depart="1"><route edges="AW WJ JE"/></vehicle>'
                 '<vehicle id="b" depart="2" departLane="1"><route edges="WJ JE"/></vehicle>'
                 '<trip id="t" depart="3" from="XW" to="JE"/>')
    check.closures([ok], ["WJ_0"], net.connections)
