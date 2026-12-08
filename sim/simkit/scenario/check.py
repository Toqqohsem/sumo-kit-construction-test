"""Checks on the files a run loads, before SUMO starts (M5b R2.6, R5.4; design §5.4, §8, §9).

SUMO exits 1 on a type defined twice or not at all (measured, task 1); these checks name the types first, with exit 2,
and add the rules SUMO cannot know: no distribution in a session (R2.5), and the reach of a condition's vehicle-type
factors (R5.4). The route-file checks for closures and closed edges are in the same module.
"""

import xml.etree.ElementTree as ET
from dataclasses import dataclass
from pathlib import Path

from simkit.errors import InvalidInput
from simkit.scenario.sumoxml import open_text

BUILTIN = {"DEFAULT_VEHTYPE", "DEFAULT_PEDTYPE", "DEFAULT_BIKETYPE", "DEFAULT_TAXITYPE", "DEFAULT_RAILTYPE",
           "DEFAULT_CONTAINERTYPE"}
VEHICLES = ("vehicle", "trip", "flow")
PERSONA = "persona."
REACHED = (PERSONA, "delivery.")
SHOW = 20


def _scan(path: Path, defined: dict[str, int], distributions: set[str], used: set[str],
          speed_dev: dict[str, float], unpinned: dict[str, str]) -> None:
    with open_text(path) as f:
        for _, el in ET.iterparse(f, events=("end",)):
            if el.tag == "vType":
                defined[el.get("id")] = defined.get(el.get("id"), 0) + 1
                speed_dev[el.get("id")] = float(el.get("speedDev", "0.1"))  # SUMO's default when absent
            elif el.tag == "vTypeDistribution":
                defined[el.get("id")] = defined.get(el.get("id"), 0) + 1
                distributions.add(el.get("id"))
            elif el.tag in VEHICLES:
                vtype = el.get("type") or "DEFAULT_VEHTYPE"
                used.add(vtype)
                if (vtype.startswith(PERSONA) and el.get("speedFactor") is None and speed_dev.get(vtype, 0) > 0
                        and len(unpinned) < SHOW):  # the persona file is scanned first, so its speedDev is known
                    unpinned[el.get("id")] = vtype
                el.clear()


def types(route_files: list[Path], additional_files: list[Path], factors_active: bool) -> None:
    """Exit 2 if a type is defined twice, a vehicle names an undefined type or a distribution, a route-file vehicle of
    a persona type with a speed deviation carries no speedFactor (R2.5), or, when the condition has vehicle-type
    factors, a vehicle's type is not a persona or delivery type."""
    defined: dict[str, int] = {}
    distributions: set[str] = set()
    used: set[str] = set()
    speed_dev: dict[str, float] = {}
    unpinned: dict[str, str] = {}  # vehicle id -> its persona type, for vehicles with no speedFactor
    for path in additional_files:
        _scan(path, defined, distributions, used, speed_dev, {})
    for path in route_files:
        _scan(path, defined, distributions, used, speed_dev, unpinned)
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
    redrawn = sorted(unpinned)
    if redrawn:
        reasons.append("background vehicles of persona types with no speedFactor would draw a new one from the run's "
                       f"random stream, which every added trip shifts; the world must record it (R2.5, "
                       f"--vehroute-output.speedfactor): {redrawn[:SHOW]}")
    if factors_active:
        out = sorted(t for t in used if not t.startswith(REACHED))
        if out:
            reasons.append(f"the condition's vehicle-type factors cannot reach these types, so their vehicles would "
                           f"run dry (R5.4): {out[:SHOW]}")
    if reasons:
        raise InvalidInput("; ".join(reasons))


DEFAULT_VCLASS = "passenger"  # SUMO's vClass for a vType that names none, and for DEFAULT_VEHTYPE


@dataclass(frozen=True)
class Mover:
    """A vehicle, trip or flow of a route file, as the closure checks need it."""

    id: str
    vtype: str
    depart_lane: str | None
    edges: list[str]  # a fixed route; for a trip (or a flow without a route): from, via..., to
    fixed: bool
    departs: list[float] | None  # each vehicle's departure; None for a probability flow (not countable)


def _movers(route_files: list[Path]):
    """Every vehicle, trip and flow of the route files (the closure checks; R5.5, OQ-11, OQ-12)."""
    from simkit.bundles import flow_times

    named: dict[str, list[str]] = {}  # routes defined with an id and referenced by `route="<id>"`
    for path in route_files:
        with open_text(path) as f:
            for _, el in ET.iterparse(f, events=("end",)):
                if el.tag == "route" and el.get("id"):
                    named[el.get("id")] = el.get("edges", "").split()
                if el.tag not in VEHICLES:
                    continue
                route = el.find("route")
                if route is None and el.find("routeDistribution") is not None:
                    dist = el.find("routeDistribution").findall("route")
                    route = dist[int(el.find("routeDistribution").get("last", "-1"))] if dist else None
                if route is not None:
                    edges, fixed = route.get("edges", "").split(), True
                elif el.get("route"):
                    edges, fixed = named.get(el.get("route"), []), True
                else:
                    edges = [el.get("from"), *(el.get("via") or "").split(), el.get("to")]
                    edges, fixed = [e for e in edges if e], False
                if el.tag == "flow":
                    departs = flow_times(el, path.name)
                else:
                    departs = [float(el.get("depart", "0"))]
                yield Mover(el.get("id"), el.get("type") or "DEFAULT_VEHTYPE", el.get("departLane"), edges, fixed,
                            departs)
                el.clear()


def _type_classes(files: list[Path]) -> dict[str, str]:
    out = {"DEFAULT_VEHTYPE": DEFAULT_VCLASS}
    for path in files:
        with open_text(path) as f:
            for _, el in ET.iterparse(f, events=("end",)):
                if el.tag == "vType":
                    out[el.get("id")] = el.get("vClass") or DEFAULT_VCLASS
                elif el.tag in VEHICLES:
                    el.clear()
    return out


def closures(route_files: list[Path], additional_files: list[Path], closed_lanes: list[str], net,
             kept_classes: tuple[str, ...] | list[str]) -> None:
    """Exit 2 if closing the kerb lanes (to every class but `kept_classes`) would fail the run: SUMO fails it when a
    route-file vehicle's fixed route uses a movement that only the closed lane served for its class, when a trip of
    that class has no route left, or when a vehicle departs on the closed lane (measured; OQ-12). Lane permissions
    count: a movement whose other lanes do not allow the vehicle's class is cut too. `net` is a `netread.Net` read
    with its connections."""
    closed = {lane.rsplit("_", 1)[0]: int(lane.rsplit("_", 1)[1]) for lane in closed_lanes}
    kept = set(kept_classes)
    classes = _type_classes([*additional_files, *route_files])
    pairs: dict[tuple[str, str], list[tuple[int, int]]] = {}
    succ: dict[str, set[str]] = {}
    for frm, to, fl, tl in net.connections:
        pairs.setdefault((frm, to), []).append((fl, tl))
        succ.setdefault(frm, set()).add(to)

    def lane_open(edge: str, index: int, vclass: str, after: bool) -> bool:
        lane = net.lanes.get(f"{edge}_{index}")
        if lane is None or not lane.allows(vclass):
            return False
        return not (after and closed.get(edge) == index and vclass not in kept)

    def usable(frm: str, to: str, vclass: str, after: bool) -> bool:
        return any(lane_open(frm, fl, vclass, after) and lane_open(to, tl, vclass, after)
                   for fl, tl in pairs.get((frm, to), []))

    reach_cache: dict[tuple[str, str, str, bool], bool] = {}

    def reaches(src: str, dst: str, vclass: str, after: bool) -> bool:
        """Whether `dst` can be reached from `src` (stops as soon as it is), cached per pair."""
        key = (src, dst, vclass, after)
        if key not in reach_cache:
            seen, todo, found = {src}, [src], False
            while todo and not found:
                e = todo.pop()
                for to in succ.get(e, ()):
                    if to not in seen and usable(e, to, vclass, after):
                        if to == dst:
                            found = True
                            break
                        seen.add(to)
                        todo.append(to)
            reach_cache[key] = found
        return reach_cache[key]

    reasons = []
    for m in _movers(route_files):
        vclass = classes.get(m.vtype, DEFAULT_VCLASS)
        if vclass in kept:  # the closure lets the fleets' classes through: nothing changes for them
            continue
        if m.fixed:
            steps = [(a, b) for a, b in zip(m.edges, m.edges[1:], strict=False) if a in closed or b in closed]
            cut = [(a, b) for a, b in steps if usable(a, b, vclass, False) and not usable(a, b, vclass, True)]
            if cut:
                reasons.append(f"{m.id} ({vclass}) uses {cut[0][0]} -> {cut[0][1]}, a connection only through a "
                               "closed lane")
        else:  # SUMO routes a trip at insertion, after the closure: it fails only if no route is left
            for a, b in zip(m.edges, m.edges[1:], strict=False):
                if a != b and reaches(a, b, vclass, False) and not reaches(a, b, vclass, True):
                    reasons.append(f"trip {m.id} ({vclass}) has no route from {a} to {b} once the lane closes")
                    break
        if m.edges and m.edges[0] in closed and m.depart_lane == str(closed[m.edges[0]]):
            reasons.append(f"{m.id} departs on the closed lane {m.edges[0]}_{closed[m.edges[0]]}")
        if len(reasons) >= SHOW:
            break
    if reasons:
        raise InvalidInput("a lane closure would fail the run (OQ-12): " + "; ".join(reasons))


def closed_edges(route_files: list[Path], edges: list[str], until: float) -> int | None:
    """How many route-file vehicles have a closed edge on their fixed route and depart before the closure ends; flows
    count each vehicle. None when a probability flow crosses one (its vehicles cannot be counted)."""
    closed = set(edges)
    n = 0
    for m in _movers(route_files):
        if not (m.fixed and closed & set(m.edges)):
            continue
        if m.departs is None:
            return None
        n += sum(1 for t in m.departs if t < until)
    return n
