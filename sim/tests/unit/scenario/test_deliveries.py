"""M5b task 6: the delivery scheduler's route file (R3.1-R3.5; design §6). Host-only.

On M2's golden network with the invented golden fixtures, and on tiny hand-written networks for permissions.
"""

import json
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

from simkit import study
from simkit.errors import InvalidInput
from simkit.models import GateApproach
from simkit.scenario import defaults, deliveries, library
from simkit.scenario.models import Fleet, OriginFile

TESTS = Path(__file__).resolve().parents[2]  # sim/tests in the repository, /opt/simkit/tests in the image
FIX = TESTS / "fixtures" / "scenario"
GOLDEN = TESTS / "golden" / "net"
NET = GOLDEN / "net.net.xml.gz"
BEGIN, END = 79200, 80100  # the golden window 22:00-22:15


@pytest.fixture(scope="module")
def gates() -> list[GateApproach]:
    """Read in a fixture, never at import time: the image collects this module too (M2 R12.2)."""
    return [GateApproach.model_validate(g)
            for g in json.loads((GOLDEN / "sites" / "golden" / "gates.json").read_text(encoding="utf-8"))]


def run(count=3, headway=2.0, first="22:01", gate="east", origin="golden-yard", fleet="golden-mixer-v0",
        network="v1", extra=()):
    base = study.expand(study.StudySpec.model_validate({
        "study_id": "g", "scenario": {"region": "golden", "network_version": network, "population": "p",
                                      "site": "golden", "window": {"start": "22:00", "end": "22:15"},
                                      "worlds": {"dry": "golden-w1"}},
        "conditions": ["dry"], "seeds": 1,
        "deliveries": [{"fleet": fleet, "count": count, "origin": origin, "gate": gate, "first_departure": first,
                        "headway_min": headway}, *extra]}))
    return next(r for r in base if r.deliveries)


@pytest.fixture(scope="module")
def libs():
    return ({"golden-mixer-v0": library.load("fleets", "golden-mixer-v0", FIX, "golden", {})},
            library.load("origins", "golden", FIX, "golden", {}), defaults.load())


def trips(path: Path):
    root = ET.parse(path).getroot()
    return {e.get("id"): dict(e.attrib) for e in root.iter("vType")}, [dict(e.attrib) for e in root.iter("trip")]


def test_the_golden_delivery_file(libs, gates, tmp_path):
    fleets, origins, d = libs
    res = deliveries.write(run(), fleets, origins, gates, NET, d, {}, BEGIN, END, tmp_path / "d.rou.xml")
    assert (res.planned, res.due, res.fleet_mass_unknown) == (3, 3, [])
    text = res.path.read_text(encoding="utf-8")
    assert 'xsi:noNamespaceSchemaLocation="http://sumo.dlr.de/xsd/routes_file.xsd"' in text
    types, ts = trips(res.path)
    assert types == {"delivery.golden-mixer-v0": {"id": "delivery.golden-mixer-v0", "vClass": "truck",
                                                  "length": "8", "width": "2.5", "accel": "1", "decel": "4",
                                                  "tau": "1", "minGap": "2.5", "mass": "20000"}}
    assert [t["id"] for t in ts] == ["delivery.golden-mixer-v0.0-1", "delivery.golden-mixer-v0.0-2",
                                     "delivery.golden-mixer-v0.0-3"]
    assert [t["depart"] for t in ts] == ["79260", "79380", "79500"]
    want = {"from": "WC", "to": "CG", "departLane": "best", "departSpeed": "0", "departPos": "10",
            "arrivalPos": "435.6", "type": "delivery.golden-mixer-v0"}
    assert {k: ts[0][k] for k in want} == want
    assert "via" not in ts[0] and "arrivalLane" not in ts[0]  # one approach edge; no arrival lane (D17)


def test_only_due_departures_are_written(libs, gates, tmp_path):
    fleets, origins, d = libs
    res = deliveries.write(run(count=3, headway=10.0, first="22:00"), fleets, origins, gates, NET, d, {}, BEGIN, END,
                           tmp_path / "d.rou.xml")
    _, ts = trips(res.path)
    assert (res.planned, res.due) == (3, 2) and [t["depart"] for t in ts] == ["79200", "79800"]
    assert ts[-1]["id"].endswith("-2")  # ids keep the planned index


def test_factors_identical_bytes_and_unknown_mass(libs, gates, tmp_path):
    fleets, origins, d = libs
    a = deliveries.write(run(), fleets, origins, gates, NET, d, {"tau": 1.1, "accel": 0.9}, BEGIN, END,
                         tmp_path / "a.rou.xml")
    b = deliveries.write(run(), fleets, origins, gates, NET, d, {"tau": 1.1, "accel": 0.9}, BEGIN, END,
                         tmp_path / "b.rou.xml")
    assert a.path.read_bytes() == b.path.read_bytes()
    types, _ = trips(a.path)
    assert (types["delivery.golden-mixer-v0"]["tau"], types["delivery.golden-mixer-v0"]["accel"]) == ("1.1", "0.9")
    unknown = {"golden-mixer-v0": fleets["golden-mixer-v0"].model_copy(update={"mass_kg": "unknown"})}
    res = deliveries.write(run(), unknown, origins, gates, NET, d, {}, BEGIN, END, tmp_path / "u.rou.xml")
    types, _ = trips(res.path)
    assert "mass" not in types["delivery.golden-mixer-v0"] and res.fleet_mass_unknown == ["golden-mixer-v0"]


def test_trips_sorted_across_deliveries(libs, gates, tmp_path):
    fleets, origins, d = libs
    second = {"fleet": "golden-mixer-v0", "count": 2, "origin": "golden-yard", "gate": "east",
              "first_departure": "22:00", "headway_min": 3.0}
    res = deliveries.write(run(extra=[second]), fleets, origins, gates, NET, d, {}, BEGIN, END, tmp_path / "d.rou.xml")
    _, ts = trips(res.path)
    assert [(t["depart"], t["id"].rsplit(".", 1)[1]) for t in ts] == [
        ("79200", "1-1"), ("79260", "0-1"), ("79380", "0-2"), ("79380", "1-2"), ("79500", "0-3")]


@pytest.mark.parametrize(("kwargs", "message"), [
    ({"network": "v2"}, "name edges of network 'v1', not the run's 'v2'"),
    ({"gate": "north"}, "gate 'north' is not in the site's gates.json"),
    ({"origin": "elsewhere"}, "origin 'elsewhere' is not in origins golden"),
    ({"fleet": "other-v0"}, "fleet 'other-v0' is not among the study's libraries"),
])
def test_refusals(libs, gates, tmp_path, kwargs, message):
    fleets, origins, d = libs
    with pytest.raises(InvalidInput, match=message.replace("(", r"\(").replace(")", r"\)")):
        deliveries.write(run(**kwargs), fleets, origins, gates, NET, d, {}, BEGIN, END, tmp_path / "d.rou.xml")


def test_a_gate_with_two_approaches(libs, gates, tmp_path):
    fleets, origins, d = libs
    two = gates + [gates[0].model_copy(update={"id": "east.a2"})]
    with pytest.raises(InvalidInput, match="has 2 approaches.*OQ-18"):
        deliveries.write(run(), fleets, origins, two, NET, d, {}, BEGIN, END, tmp_path / "d.rou.xml")


# ---------------------------------------------------------------- permissions on a hand-written network


def _net(tmp_path: Path, oa: str, ab0: str, ab1: str) -> Path:
    path = tmp_path / "n.net.xml"
    path.write_text(f"""<net>
  <edge id=":J_0" function="internal"><lane id=":J_0_0" index="0" speed="5"/></edge>
  <edge id="OA" from="O" to="A"><lane id="OA_0" index="0" speed="13.89"{oa}/></edge>
  <edge id="AB" from="A" to="B"><lane id="AB_0" index="0" speed="13.89"{ab0}/>
    <lane id="AB_1" index="1" speed="13.89"{ab1}/></edge>
</net>""", encoding="utf-8")
    return path


def _perm_case(tmp_path, oa="", ab0="", ab1="", lanes=("AB_0",)):
    n = {"value": 1.0, "source": "assumption"}
    fleet = Fleet.model_validate({"id": "f-v0", "approval": {"by": "x", "date": "y"}, "vclass": "truck",
                                  "length_m": n, "width_m": n, "accel": n, "decel": n, "mass_kg": n, "gvw_kg": n})
    origins = OriginFile.model_validate({"id": "r", "approval": {"by": "x", "date": "y"}, "network_version": "v1",
                                         "origins": [{"id": "golden-yard", "edge": "OA", "pos_m": n}]})
    gates = [GateApproach(id="east.a1", gate="east", lanes=list(lanes), pos=1.0, end_pos=50.0)]
    return deliveries.write(run(fleet="f-v0"), {"f-v0": fleet}, origins, gates, _net(tmp_path, oa, ab0, ab1),
                            defaults.load(), {}, BEGIN, END, tmp_path / "d.rou.xml")


def test_permissions(tmp_path):
    assert _perm_case(tmp_path).due == 3
    _perm_case(tmp_path, ab1=' allow="delivery"')  # another lane of the approach edge (a bus lane) does not matter
    with pytest.raises(InvalidInput, match="no lane of edge 'OA' allows class 'truck'"):
        _perm_case(tmp_path, oa=' allow="delivery pedestrian bicycle"')
    with pytest.raises(InvalidInput, match="lane 'AB_0' does not allow class 'truck'"):
        _perm_case(tmp_path, ab0=' disallow="truck trailer"')
    with pytest.raises(InvalidInput, match="lane 'XY_0' is not in the session network"):
        _perm_case(tmp_path, lanes=("XY_0",))


# ---------------------------------------------------------------- M3's fixture network (task 6; design §14)

M3_NET = TESTS / "fixtures" / "net" / "clean.net.xml"  # M3's synthetic network: two-lane primaries, service road 3001
M3_GATES = [GateApproach(id="west.a1", gate="west", lanes=["1001_0", "1002_0"], pos=10.0, end_pos=154.96)]


def _m3_case(tmp_path, edge, pos=10.0, vclass="truck", gates=M3_GATES):
    n = {"value": 2.5, "source": "assumption"}
    fleet = Fleet.model_validate({"id": "f-v0", "approval": {"by": "x", "date": "y"}, "vclass": vclass,
                                  "length_m": n, "width_m": n, "accel": n, "decel": n, "mass_kg": n, "gvw_kg": n})
    origins = OriginFile.model_validate({"id": "r", "approval": {"by": "x", "date": "y"}, "network_version": "v1",
                                         "origins": [{"id": "golden-yard", "edge": edge,
                                                      "pos_m": {"value": pos, "source": "assumption"}}]})
    res = deliveries.write(run(fleet="f-v0", gate="west"), {"f-v0": fleet}, origins, gates, M3_NET, defaults.load(),
                           {}, BEGIN, END, tmp_path / "d.rou.xml")
    return trips(res.path)[1][0]


def test_m3_a_two_edge_approach_goes_via_its_first_edge(tmp_path):
    t = _m3_case(tmp_path, "-1001")  # upstream of the approach: via every approach edge but the last
    assert (t["from"], t.get("via"), t["to"], t["arrivalPos"]) == ("-1001", "1001", "1002", "154.96")


@pytest.mark.parametrize(("edge", "via"), [("1001", None), ("1002", None)])
def test_m3_an_origin_on_the_approach_only_looks_ahead(tmp_path, edge, via):
    """Review: an origin on a later approach edge must not route back over the edges before it."""
    t = _m3_case(tmp_path, edge)
    assert (t["from"], t.get("via"), t["to"]) == (edge, via, "1002")


def test_m3_service_road_is_closed_to_trucks_open_to_delivery(tmp_path):
    with pytest.raises(InvalidInput, match="no lane of edge '3001' allows class 'truck'.*OQ-7"):
        _m3_case(tmp_path, "3001")
    assert _m3_case(tmp_path, "3001", vclass="delivery")["from"] == "3001"


def test_m3_an_origin_past_the_gate_on_its_last_edge_is_refused(tmp_path):
    """Review D4: SUMO would drive a loop round the network to come back to the gate."""
    with pytest.raises(InvalidInput, match=r"pos_m 154.96 on edge '1002' is at or past gate west's end"):
        _m3_case(tmp_path, "1002", pos=154.96)
    assert _m3_case(tmp_path, "1002", pos=10.0)["to"] == "1002"


def test_m3_an_origin_past_the_end_of_its_edge_is_refused(tmp_path):
    """Review: SUMO would insert at the edge's end with only a warning, shortening every trip."""
    with pytest.raises(InvalidInput, match=r"pos_m 800.0 is past the end of edge '-1001' \(771.45 m\)"):
        _m3_case(tmp_path, "-1001", pos=800.0)
