"""M5b task 1: the SUMO 1.28 behaviours M5b's design relies on (its *(measured)* marks), as committed checks.

Each test builds a tiny invented network with netconvert and runs sumo in the image. Nothing here is a real road or
a real figure. If one of these fails, the M5b design is built on a wrong assumption: stop and ask (tasks.md, task 1).
"""

import os
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

pytestmark = pytest.mark.golden

ROUTES = ('<routes xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
          'xsi:noNamespaceSchemaLocation="http://sumo.dlr.de/xsd/routes_file.xsd">')
ADD = ('<additional xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
       'xsi:noNamespaceSchemaLocation="http://sumo.dlr.de/xsd/additional_file.xsd">')

# ---------------------------------------------------------------- helpers


def _write(path: Path, text: str) -> Path:
    path.write_text(text, encoding="utf-8")
    return path


def net(tmp: Path, nodes: str, edges: str, connections: str | None = None) -> Path:
    _write(tmp / "n.nod.xml", f"<nodes>{nodes}</nodes>")
    _write(tmp / "n.edg.xml", f"<edges>{edges}</edges>")
    cmd = ["netconvert", "-n", "n.nod.xml", "-e", "n.edg.xml", "-o", "net.net.xml", "--lefthand", "true",
           "--no-turnarounds", "true"]
    if connections:
        _write(tmp / "n.con.xml", f"<connections>{connections}</connections>")
        cmd += ["-x", "n.con.xml"]
    subprocess.run(cmd, cwd=tmp, check=True, capture_output=True, text=True)
    return tmp / "net.net.xml"


def sumo(tmp: Path, adds=(), routes=(), extra=(), seed=1):
    cmd = ["sumo", "-n", "net.net.xml", "--no-step-log", "true", "--seed", str(seed)]
    if adds:
        cmd += ["-a", ",".join(adds)]
    if routes:
        cmd += ["-r", ",".join(routes)]
    return subprocess.run(cmd + list(extra), cwd=tmp, capture_output=True, text=True, timeout=120)


def tripinfo(path: Path) -> dict[str, dict]:
    return {e.get("id"): dict(e.attrib) for e in ET.parse(path).getroot().iter("tripinfo")}


def vehroutes(path: Path) -> dict[str, dict]:
    """Each vehicle's final route. A rerouted vehicle's record holds a routeDistribution (its route history), whose
    `last` attribute indexes the route it finished on."""
    out = {}
    for v in ET.parse(path).getroot().iter("vehicle"):
        route = v.find("route")
        dist = v.find("routeDistribution")
        if route is None and dist is not None:
            route = dist.findall("route")[int(dist.get("last", "-1"))]
        out[v.get("id")] = {**v.attrib, "edges": route.get("edges") if route is not None else None}
    return out


LINE_NODES = '<node id="A" x="0" y="0"/><node id="B" x="300" y="0"/><node id="C" x="600" y="0"/>'
LINE_EDGES = ('<edge id="AB" from="A" to="B" numLanes="1" speed="13.89"/>'
              '<edge id="BC" from="B" to="C" numLanes="1" speed="13.89"/>')
PERSONAS = (ADD + '<vType id="persona.passenger.careful" vClass="passenger" tau="1.2" minGap="3.0"/>'
            '<vType id="persona.passenger.risky" vClass="passenger" tau="1.0" speedFactor="1.1"/>'
            '<vTypeDistribution id="persona.passenger.mix" vTypes="persona.passenger.careful persona.passenger.risky" '
            'probabilities="0.5 0.5"/></additional>')


def _background(n=40):
    return ROUTES + "".join(f'<trip id="p{k}" type="persona.passenger.mix" depart="{k * 3}" from="AB" to="BC"/>'
                            for k in range(n)) + "</routes>"


# ---------------------------------------------------------------- 1. persona types


def test_m5b_sumo_distribution_members_seed_and_shared_stream(tmp_path):
    net(tmp_path, LINE_NODES, LINE_EDGES)
    _write(tmp_path / "personas.add.xml", PERSONAS)
    _write(tmp_path / "bg.rou.xml", _background())
    _write(tmp_path / "deliv.rou.xml", ROUTES + '<vType id="delivery.t" vClass="truck"/>'
           '<trip id="delivery.t.0-1" type="delivery.t" depart="1" from="AB" to="BC"/>'
           '<trip id="delivery.t.0-2" type="delivery.t" depart="2" from="AB" to="BC"/></routes>')

    def run(name, routes, seed=42):
        out = ["--tripinfo-output", f"{name}.trip.xml", "--vehroute-output", f"{name}.veh.xml",
               "--vehroute-output.speedfactor", "true"]
        p = sumo(tmp_path, ["personas.add.xml"], routes, out, seed)
        assert p.returncode == 0, p.stderr
        return tripinfo(tmp_path / f"{name}.trip.xml"), vehroutes(tmp_path / f"{name}.veh.xml")

    a, va = run("a", ["bg.rou.xml"])
    members = {"persona.passenger.careful", "persona.passenger.risky"}
    assert {t["vType"] for t in a.values()} == members  # tripinfo holds the member, not the distribution
    assert {v["type"] for v in va.values()} == members  # so does the vehroute output
    b, _ = run("b", ["bg.rou.xml"])
    assert {k: v["vType"] for k, v in a.items()} == {k: v["vType"] for k, v in b.items()}  # same seed, same draw
    c, _ = run("c", ["bg.rou.xml", "deliv.rou.xml"])
    bg = [k for k in a if k.startswith("p")]
    assert any(a[k]["vType"] != c[k]["vType"] for k in bg)  # two added trips change the background's members
    assert any(a[k]["speedFactor"] != c[k]["speedFactor"] for k in bg)  # and its speed factors (R2.5)

    # The world's record keeps both: a route file of drawn members and speed factors is stable under added trips.
    rows = sorted(va.values(), key=lambda v: float(v["depart"]))
    assert all("speedFactor" in v for v in rows)
    _write(tmp_path / "world.rou.xml", ROUTES + "".join(
        f'<vehicle id="{v["id"]}" type="{v["type"]}" depart="{v["depart"]}" speedFactor="{v["speedFactor"]}">'
        f'<route edges="{v["edges"]}"/></vehicle>' for v in rows) + "</routes>")
    d, _ = run("d", ["world.rou.xml"])
    e, _ = run("e", ["world.rou.xml", "deliv.rou.xml"])
    for k in bg:
        assert d[k]["vType"] == e[k]["vType"] == a[k]["vType"]
        assert d[k]["speedFactor"] == e[k]["speedFactor"] == a[k]["speedFactor"]


def test_m5b_sumo_types_defined_twice_or_not_at_all_exit_1(tmp_path):
    net(tmp_path, LINE_NODES, LINE_EDGES)
    _write(tmp_path / "personas.add.xml", PERSONAS)
    _write(tmp_path / "twice.rou.xml", ROUTES + '<vType id="persona.passenger.careful" vClass="passenger"/>'
           '<trip id="x" type="persona.passenger.careful" depart="0" from="AB" to="BC"/></routes>')
    _write(tmp_path / "unknown.rou.xml", ROUTES + '<trip id="x" type="persona.passenger.angry" depart="0" '
           'from="AB" to="BC"/></routes>')
    p = sumo(tmp_path, ["personas.add.xml"], ["twice.rou.xml"])
    assert p.returncode == 1 and "Another vehicle type (or distribution)" in p.stderr
    p = sumo(tmp_path, ["personas.add.xml"], ["unknown.rou.xml"])
    assert p.returncode == 1 and "is not known" in p.stderr


# ---------------------------------------------------------------- 2. fractional departures


def test_m5b_sumo_fractional_departures_and_run_edges(tmp_path):
    net(tmp_path, LINE_NODES, LINE_EDGES)
    _write(tmp_path / "r.rou.xml", ROUTES + "".join(
        f'<trip id="d{t}" depart="{t}" from="AB" to="BC"/>' for t in ("9.5", "10.0", "20.5", "98.5", "99.5"))
        + "</routes>")
    p = sumo(tmp_path, routes=["r.rou.xml"], extra=["--begin", "10", "--end", "100", "--tripinfo-output", "t.xml",
                                                    "--tripinfo-output.write-unfinished", "true"])
    assert p.returncode == 0, p.stderr
    t = tripinfo(tmp_path / "t.xml")
    assert "d9.5" not in t  # before begin: dropped without a warning
    assert (float(t["d10.0"]["depart"]), float(t["d10.0"]["departDelay"])) == (10.0, 0.0)
    assert (float(t["d20.5"]["depart"]), float(t["d20.5"]["departDelay"])) == (21.0, 0.5)  # next step; fraction
    assert float(t["d98.5"]["depart"]) == 99.0
    assert "d99.5" not in t  # after end - step: never inserted


# ---------------------------------------------------------------- 3. variable speed signs


def _traci():
    sys.path.append(os.path.join(os.environ["SUMO_HOME"], "tools"))
    import traci  # noqa: PLC0415  (SUMO's own TraCI, from its tools folder; design §3.2)

    return traci


VSS_EDGES = ('<edge id="E" from="A" to="B" numLanes="3" speed="13.89">'
             '<lane index="0" speed="10"/><lane index="1" speed="13.89"/><lane index="2" speed="20"/></edge>'
             '<edge id="F" from="B" to="C" numLanes="1" speed="13.89"/>')


def _speeds_at(tmp_path, add, times, begin=0):
    traci = _traci()
    traci.start(["sumo", "-n", str(tmp_path / "net.net.xml"), "-a", str(tmp_path / add), "--begin", str(begin),
                 "--end", "200", "--no-step-log", "true"], label=add)
    try:
        out = {}
        for t in times:
            traci.simulationStep(t)
            out[t] = {lane: traci.lane.getMaxSpeed(lane) for lane in ("E_0", "E_1", "E_2", "F_0")}
        return out
    finally:
        traci.close()


def test_m5b_sumo_variable_speed_signs(tmp_path):
    net(tmp_path, LINE_NODES, VSS_EDGES)
    lanes = "E_0 E_1 E_2 F_0"
    _write(tmp_path / "reset.add.xml", ADD + f'<variableSpeedSign id="v" lanes="{lanes}"><step time="20" speed="5"/>'
           '<step time="40" speed="-1"/></variableSpeedSign></additional>')
    s = _speeds_at(tmp_path, "reset.add.xml", [10, 30, 50])
    assert s[10] == {"E_0": 10.0, "E_1": 13.89, "E_2": 20.0, "F_0": 13.89}
    assert set(s[30].values()) == {5.0}  # one speed for every lane of the sign
    assert set(s[50].values()) == {10.0}  # -1 resets every lane to the FIRST lane's limit
    groups = "".join(f'<variableSpeedSign id="g{k}" lanes="{ls}"><step time="20" speed="{v * 0.5}"/>'
                     f'<step time="40" speed="{v}"/></variableSpeedSign>'
                     for k, (ls, v) in enumerate((("E_0", 10.0), ("E_1 F_0", 13.89), ("E_2", 20.0))))
    _write(tmp_path / "groups.add.xml", ADD + groups + "</additional>")
    s = _speeds_at(tmp_path, "groups.add.xml", [30, 50])
    assert s[30] == {"E_0": 5.0, "E_1": 6.945, "E_2": 10.0, "F_0": 6.945}  # one sign per original limit
    assert s[50] == {"E_0": 10.0, "E_1": 13.89, "E_2": 20.0, "F_0": 13.89}  # explicit restore
    _write(tmp_path / "early.add.xml", ADD + f'<variableSpeedSign id="v" lanes="{lanes}"><step time="50" speed="5"/>'
           '</variableSpeedSign></additional>')
    s = _speeds_at(tmp_path, "early.add.xml", [100], begin=100)
    assert set(s[100].values()) == {5.0}  # a step before begin applies from begin


# ---------------------------------------------------------------- 4. closings

T4_NODES = ('<node id="Z" x="-500" y="0"/><node id="A" x="0" y="0"/><node id="B" x="500" y="0"/>'
            '<node id="C" x="1000" y="0"/><node id="D" x="1500" y="0"/><node id="E" x="2000" y="0"/>'
            '<node id="X" x="1000" y="600"/><node id="W" x="500" y="-500"/>')
T4_EDGES = ('<edge id="ZA" from="Z" to="A" numLanes="1" speed="13.89"/>'
            '<edge id="AB" from="A" to="B" numLanes="1" speed="13.89"/>'
            '<edge id="WB" from="W" to="B" numLanes="1" speed="13.89"/>'
            '<edge id="BC" from="B" to="C" numLanes="2" speed="13.89"/>'
            '<edge id="CD" from="C" to="D" numLanes="1" speed="13.89"/>'
            '<edge id="DE" from="D" to="E" numLanes="1" speed="13.89"/>'
            '<edge id="BX" from="B" to="X" numLanes="1" speed="13.89"/>'
            '<edge id="XD" from="X" to="D" numLanes="1" speed="13.89"/>')
T4_CONS = ('<connection from="AB" to="BC" fromLane="0" toLane="0"/><connection from="AB" to="BC" fromLane="0" '
           'toLane="1"/><connection from="AB" to="BX" fromLane="0" toLane="0"/>'
           '<connection from="WB" to="BC" fromLane="0" toLane="0"/>'  # the side road enters lane 0 only
           '<connection from="ZA" to="AB" fromLane="0" toLane="0"/><connection from="BC" to="CD" fromLane="0" '
           'toLane="0"/><connection from="BC" to="CD" fromLane="1" toLane="0"/>'
           '<connection from="CD" to="DE" fromLane="0" toLane="0"/><connection from="BX" to="XD" fromLane="0" '
           'toLane="0"/><connection from="XD" to="DE" fromLane="0" toLane="0"/>')


def test_m5b_sumo_rerouter_needs_edges_and_soft_closing(tmp_path):
    net(tmp_path, T4_NODES, T4_EDGES, T4_CONS)
    _write(tmp_path / "noedges.add.xml", ADD + '<rerouter id="r"><interval begin="0" end="100">'
           '<closingReroute id="BC"/></interval></rerouter></additional>')
    _write(tmp_path / "soft.add.xml", ADD + '<rerouter id="r" edges="AB"><interval begin="0" end="100">'
           '<closingReroute id="BC"/></interval></rerouter></additional>')
    _write(tmp_path / "r.rou.xml", ROUTES + '<trip id="z0" depart="0" from="ZA" to="DE"/>'
           '<trip id="w2" depart="2" from="WB" to="DE"/><trip id="z150" depart="150" from="ZA" to="DE"/></routes>')
    p = sumo(tmp_path, ["noedges.add.xml"], ["r.rou.xml"])
    assert p.returncode == 1 and "Attribute 'edges' is missing" in p.stderr
    p = sumo(tmp_path, ["soft.add.xml"], ["r.rou.xml"], ["--vehroute-output", "v.xml"])
    assert p.returncode == 0, p.stderr
    v = vehroutes(tmp_path / "v.xml")
    assert "BX" in v["z0"]["edges"].split()  # passed the rerouter edge in the interval: rerouted
    assert "BC" in v["w2"]["edges"].split()  # never passed a rerouter edge: drove through the soft closing
    assert "BC" in v["z150"]["edges"].split()  # after the interval: open again


def test_m5b_sumo_lane_closings(tmp_path):
    net(tmp_path, T4_NODES, T4_EDGES, T4_CONS)

    def closure(name, attr):
        _write(tmp_path / name, ADD + f'<rerouter id="c" edges="BC"><interval begin="0" end="1000">'
               f'<closingLaneReroute id="BC_0"{attr}/></interval></rerouter></additional>')

    closure("truck.add.xml", ' allow="truck"')
    closure("none.add.xml", "")
    closure("empty.add.xml", ' allow=""')
    _write(tmp_path / "lorry0.rou.xml", ROUTES + '<vType id="t" vClass="truck"/><vehicle id="lorry" type="t" '
           'depart="5" departLane="0"><route edges="BC CD"/></vehicle></routes>')
    _write(tmp_path / "car0.rou.xml", ROUTES + '<vehicle id="car" depart="5" departLane="0">'
           '<route edges="BC CD"/></vehicle></routes>')
    _write(tmp_path / "side.rou.xml", ROUTES + '<vehicle id="side" depart="5"><route edges="WB BC CD"/></vehicle>'
           '</routes>')
    assert sumo(tmp_path, ["truck.add.xml"], ["lorry0.rou.xml"]).returncode == 0  # allow="truck": trucks pass
    p = sumo(tmp_path, ["none.add.xml"], ["lorry0.rou.xml"])
    assert p.returncode == 1  # no attribute: nothing passes; departing on the closed lane fails the run
    assert sumo(tmp_path, ["empty.add.xml"], ["car0.rou.xml"]).returncode == 0  # allow="": the lane stays open
    p = sumo(tmp_path, ["truck.add.xml"], ["car0.rou.xml"])
    assert p.returncode == 1  # a car departing on a lane closed to it fails the run
    p = sumo(tmp_path, ["truck.add.xml"], ["side.rou.xml"])
    assert p.returncode == 1 and "no valid route" in p.stderr  # a side road entering only the closed lane


def test_m5b_sumo_lane_closing_cuts_a_kerb_lane_turn(tmp_path):
    nodes = ('<node id="W" x="-300" y="0" type="dead_end"/><node id="J" x="0" y="0" type="priority"/>'
             '<node id="E" x="300" y="0" type="dead_end"/><node id="N" x="0" y="300" type="dead_end"/>')
    edges = ('<edge id="WJ" from="W" to="J" numLanes="2" speed="13.89"/>'
             '<edge id="JE" from="J" to="E" numLanes="2" speed="13.89"/>'
             '<edge id="JN" from="J" to="N" numLanes="1" speed="13.89"/>')
    cons = ('<connection from="WJ" to="JE" fromLane="1" toLane="1"/>'
            '<connection from="WJ" to="JE" fromLane="0" toLane="0"/>'
            '<connection from="WJ" to="JN" fromLane="0" toLane="0"/>')  # the left turn leaves from the kerb lane
    net(tmp_path, nodes, edges, cons)
    _write(tmp_path / "c.add.xml", ADD + '<rerouter id="c" edges="WJ"><interval begin="0" end="1000">'
           '<closingLaneReroute id="WJ_0" allow="truck"/></interval></rerouter></additional>')
    _write(tmp_path / "left.rou.xml", ROUTES + '<vehicle id="left" depart="5"><route edges="WJ JN"/></vehicle>'
           '</routes>')
    _write(tmp_path / "straight.rou.xml", ROUTES + '<vehicle id="st" depart="5"><route edges="WJ JE"/></vehicle>'
           '</routes>')
    p = sumo(tmp_path, ["c.add.xml"], ["left.rou.xml"])
    assert p.returncode == 1 and "no valid route" in p.stderr
    assert sumo(tmp_path, ["c.add.xml"], ["straight.rou.xml"]).returncode == 0


# ---------------------------------------------------------------- 5. delivery trips

D_NODES = ('<node id="O" x="-300" y="0"/><node id="A" x="0" y="0"/><node id="B" x="300" y="0"/>'
           '<node id="C" x="600" y="0"/>')


def _d_edges(ab_allow="", oa_allow=""):
    def e(i, f, t, lanes, allow):
        return (f'<edge id="{i}" from="{f}" to="{t}" numLanes="{lanes}" speed="13.89"'
                + (f' allow="{allow}"' if allow else "") + "/>")
    return e("OA", "O", "A", 1, oa_allow) + e("AB", "A", "B", 1, ab_allow) + e("BC", "B", "C", 2, "")


def _delivery(vclass, via=True):
    via_attr = ' via="AB"' if via else ""
    return (ROUTES + f'<vType id="delivery.mixer" vClass="{vclass}"/><trip id="delivery.mixer.0-1" '
            f'type="delivery.mixer" from="OA" to="BC"{via_attr} depart="0" departLane="best" departSpeed="0" '
            'departPos="10" arrivalPos="250"/></routes>')


def test_m5b_sumo_delivery_trips(tmp_path):
    net(tmp_path, D_NODES, _d_edges())
    _write(tmp_path / "d.rou.xml", _delivery("truck"))
    p = sumo(tmp_path, routes=["d.rou.xml"], extra=["--tripinfo-output", "t.xml"])
    assert p.returncode == 0, p.stderr
    t = tripinfo(tmp_path / "t.xml")["delivery.mixer.0-1"]  # dots and hyphens are valid in ids
    assert t["vType"] == "delivery.mixer" and float(t["arrivalPos"]) == 250.0


@pytest.mark.parametrize(("ab", "oa", "vclass", "via", "code", "message"), [
    ("delivery pedestrian bicycle", "", "truck", True, 1, "is not allowed on any lane of via edge"),
    ("delivery pedestrian bicycle", "", "truck", False, 1, "has no valid route"),
    ("delivery pedestrian bicycle", "", "delivery", True, 0, ""),
    ("", "delivery pedestrian bicycle", "truck", False, 1, "is not allowed to depart"),
])
def test_m5b_sumo_delivery_on_service_roads(tmp_path, ab, oa, vclass, via, code, message):
    net(tmp_path, D_NODES, _d_edges(ab, oa))
    _write(tmp_path / "d.rou.xml", _delivery(vclass, via))
    p = sumo(tmp_path, routes=["d.rou.xml"])
    assert p.returncode == code, p.stderr
    assert message in p.stderr


# ---------------------------------------------------------------- 6. TraCI from SUMO's tools


def test_m5b_sumo_traci_from_sumo_tools(tmp_path):
    net(tmp_path, LINE_NODES, LINE_EDGES)
    code = ("import os, sys; sys.path.append(os.path.join(os.environ['SUMO_HOME'], 'tools')); import traci; "
            "traci.start(['sumo', '-n', 'net.net.xml', '--end', '1']); print(traci.getVersion()[1]); traci.close()")
    p = subprocess.run([sys.executable, "-c", code], cwd=tmp_path, capture_output=True, text=True, timeout=60)
    assert p.returncode == 0, p.stderr
    assert "SUMO 1.28.0" in p.stdout
