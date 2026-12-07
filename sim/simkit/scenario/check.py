"""Checks on the files a run loads, before SUMO starts (M5b R2.6, R5.4; design §5.4, §8, §9).

SUMO exits 1 on a type defined twice or not at all (measured, task 1); these checks name the types first, with exit 2,
and add the rules SUMO cannot know: no distribution in a session (R2.5), and the reach of a condition's vehicle-type
factors (R5.4). The route-file checks for closures and closed edges are in the same module.
"""

import xml.etree.ElementTree as ET
from pathlib import Path

from simkit.errors import InvalidInput
from simkit.scenario.sumoxml import open_text

BUILTIN = {"DEFAULT_VEHTYPE", "DEFAULT_PEDTYPE", "DEFAULT_BIKETYPE", "DEFAULT_TAXITYPE", "DEFAULT_RAILTYPE",
           "DEFAULT_CONTAINERTYPE"}
VEHICLES = ("vehicle", "trip", "flow")
REACHED = ("persona.", "delivery.")
SHOW = 20


def _scan(path: Path, defined: dict[str, int], distributions: set[str], used: set[str]) -> None:
    with open_text(path) as f:
        for _, el in ET.iterparse(f, events=("end",)):
            if el.tag == "vType":
                defined[el.get("id")] = defined.get(el.get("id"), 0) + 1
            elif el.tag == "vTypeDistribution":
                defined[el.get("id")] = defined.get(el.get("id"), 0) + 1
                distributions.add(el.get("id"))
            elif el.tag in VEHICLES:
                used.add(el.get("type") or "DEFAULT_VEHTYPE")
                el.clear()


def types(route_files: list[Path], additional_files: list[Path], factors_active: bool) -> None:
    """Exit 2 if a type is defined twice, a vehicle names an undefined type or a distribution, or, when the condition
    has vehicle-type factors, a vehicle's type is not a persona or delivery type."""
    defined: dict[str, int] = {}
    distributions: set[str] = set()
    used: set[str] = set()
    for path in [*additional_files, *route_files]:
        _scan(path, defined, distributions, used)
    reasons = []
    twice = sorted(t for t, n in defined.items() if n > 1)
    if twice:
        reasons.append(f"vehicle types defined more than once: {twice[:SHOW]}")
    missing = sorted(t for t in used if t not in defined and t not in BUILTIN)
    if missing:
        reasons.append(f"vehicle types named but not defined: {missing[:SHOW]}")
    dist = sorted(used & distributions)
    if dist:
        reasons.append(f"a session must load drawn member types, not distributions (R2.5): {dist[:SHOW]}")
    if factors_active:
        out = sorted(t for t in used if not t.startswith(REACHED))
        if out:
            reasons.append(f"the condition's vehicle-type factors cannot reach these types, so their vehicles would "
                           f"run dry (R5.4): {out[:SHOW]}")
    if reasons:
        raise InvalidInput("; ".join(reasons))


def _vehicle_routes(route_files: list[Path]):
    """(id, depart, departLane, route edges) for every vehicle with an explicit route; trips have none."""
    named: dict[str, list[str]] = {}  # routes defined with an id and referenced by `route="<id>"`
    for path in route_files:
        with open_text(path) as f:
            for _, el in ET.iterparse(f, events=("end",)):
                if el.tag == "route" and el.get("id"):
                    named[el.get("id")] = el.get("edges", "").split()
                elif el.tag == "vehicle":
                    route = el.find("route")
                    if route is None and el.find("routeDistribution") is not None:
                        dist = el.find("routeDistribution").findall("route")
                        route = dist[-1] if dist else None
                    if route is not None:
                        edges = route.get("edges", "").split()
                    else:
                        edges = named.get(el.get("route") or "", [])
                    yield el.get("id"), float(el.get("depart", "0")), el.get("departLane"), edges
                    el.clear()


def closures(route_files: list[Path], closed_lanes: list[str], connections: list[tuple[str, str, int, int]]) -> None:
    """Exit 2 if a closed kerb lane would cut a connection on a route-file vehicle's route (a side road entering only
    lane 0, or a turn leaving only from it), or if a vehicle departs on the closed lane (measured: SUMO fails the run
    on either; OQ-12)."""
    closed = {lane.rsplit("_", 1)[0]: int(lane.rsplit("_", 1)[1]) for lane in closed_lanes}
    into: dict[tuple[str, str], set[int]] = {}
    out_of: dict[tuple[str, str], set[int]] = {}
    for frm, to, from_lane, to_lane in connections:
        into.setdefault((frm, to), set()).add(to_lane)
        out_of.setdefault((frm, to), set()).add(from_lane)
    cut = {pair for pair, lanes in into.items() if pair[1] in closed and lanes == {closed[pair[1]]}}
    cut |= {pair for pair, lanes in out_of.items() if pair[0] in closed and lanes == {closed[pair[0]]}}
    reasons = []
    for vid, _, depart_lane, edges in _vehicle_routes(route_files):
        pairs = [p for p in zip(edges, edges[1:], strict=False) if p in cut]
        if pairs:
            reasons.append(f"vehicle {vid} uses {pairs[0][0]} -> {pairs[0][1]}, a connection only through a closed "
                           f"lane")
        if edges and edges[0] in closed and depart_lane == str(closed[edges[0]]):
            reasons.append(f"vehicle {vid} departs on the closed lane {edges[0]}_{closed[edges[0]]}")
        if len(reasons) >= SHOW:
            break
    if reasons:
        raise InvalidInput("a lane closure would fail the run (OQ-12): " + "; ".join(reasons))


def closed_edges(route_files: list[Path], edges: list[str], until: float) -> int:
    """How many route-file vehicles have a closed edge on their route and depart before the closure ends."""
    closed = set(edges)
    return sum(1 for _, depart, _, route in _vehicle_routes(route_files) if depart < until and closed & set(route))
