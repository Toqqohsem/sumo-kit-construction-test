"""The delivery scheduler's route file (M5b R3; design §6).

Each delivery is a fleet of `count` trips from its origin edge, along its gate approach's edges, to the approach's
end. Only the departures due in the run are written (R3.3); the planned and due counts go to the run record. The
fleet's vehicle class must be allowed on some lane of the origin edge and on every lane of the approach's lane
sequence, or the run exits 2 naming the edge (R3.4). Without any path at all, SUMO's own error ends the run
("has no valid route", measured in task 1), which M2 maps.
"""

from dataclasses import dataclass, field
from pathlib import Path

from simkit.errors import InvalidInput
from simkit.models import GateApproach, RunInput
from simkit.scenario import netread, schedule
from simkit.scenario.models import Fleet, Number, OriginFile
from simkit.scenario.sumoxml import fmt, open_root

TYPE_PREFIX = "delivery."
FACTOR_PARAMS = ("accel", "decel", "minGap", "tau")


@dataclass
class DeliveryResult:
    path: Path
    planned: int = 0
    due: int = 0
    fleet_mass_unknown: list[str] = field(default_factory=list)


def type_id(fleet: str) -> str:
    return f"{TYPE_PREFIX}{fleet}"


def vehicle_id(fleet: str, i: int, n: int) -> str:
    """`delivery.<fleet>.<i>-<n>`: i the delivery's index in the run, n from 1 over its planned departures (D5)."""
    return f"{TYPE_PREFIX}{fleet}.{i}-{n}"


def _edge(lane_id: str) -> str:
    return lane_id.rsplit("_", 1)[0]


def _approach(gates: list[GateApproach], gate: str) -> GateApproach:
    found = [g for g in gates if g.gate == gate]
    if not found:
        raise InvalidInput(f"gate {gate!r} is not in the site's gates.json")
    if len(found) > 1:
        raise InvalidInput(f"gate {gate!r} has {len(found)} approaches; a delivery cannot choose one yet (OQ-18)")
    return found[0]


def _vtype(fleet: Fleet, defaults: dict, factors: dict[str, float]) -> tuple[str, bool]:
    d = defaults["classes"][fleet.vclass]
    vals = {"length": fleet.length_m.value, "width": fleet.width_m.value, "accel": fleet.accel.value,
            "decel": fleet.decel.value, "tau": d["tau"], "minGap": d["minGap"]}
    for p in FACTOR_PARAMS:
        vals[p] = vals[p] * float(factors.get(p, 1.0))
    attrs = " ".join(f'{k}="{fmt(vals[k])}"' for k in ("length", "width", "accel", "decel", "tau", "minGap"))
    known = isinstance(fleet.mass_kg, Number)
    mass = f' mass="{fmt(fleet.mass_kg.value)}"' if known else ""
    return f'    <vType id="{type_id(fleet.id)}" vClass="{fleet.vclass}" {attrs}{mass}/>\n', known


def write(run: RunInput, fleets: dict[str, Fleet], origins: OriginFile, gates: list[GateApproach], session_net: Path,
          defaults: dict, factors: dict[str, float], begin: int, end: int, path: Path) -> DeliveryResult:
    result = DeliveryResult(Path(path))
    network = run.scenario.network_version
    if origins.network_version != network:
        raise InvalidInput(f"origins {origins.id} name edges of network {origins.network_version!r}, not the run's "
                           f"{network!r} (D10)")
    by_origin = {o.id: o for o in origins.origins}
    plans = []
    for i, d in enumerate(run.deliveries):
        if d.fleet not in fleets:
            raise InvalidInput(f"fleet {d.fleet!r} is not among the study's libraries")
        if d.origin not in by_origin:
            raise InvalidInput(f"origin {d.origin!r} is not in origins {origins.id}")
        plans.append((i, d, fleets[d.fleet], by_origin[d.origin], _approach(gates, d.gate)))

    wanted = {o.edge for _, _, _, o, _ in plans} | {_edge(lane) for *_, a in plans for lane in a.lanes}
    net = netread.read(session_net, edges=wanted)
    for _, d, fleet, origin, approach in plans:
        lanes = net.edges.get(origin.edge)
        if not lanes:
            raise InvalidInput(f"origin {origin.id}: edge {origin.edge!r} is not in the session network")
        if not any(net.lanes[lane].allows(fleet.vclass) for lane in lanes):
            raise InvalidInput(f"origin {origin.id}: no lane of edge {origin.edge!r} allows class {fleet.vclass!r} "
                               f"(fleet {fleet.id}; OQ-7)")
        length = net.lanes[lanes[0]].length
        if length is not None and origin.pos_m.value > length:
            # SUMO would insert at the edge's end with only a warning, and shorten every origin-to-gate time
            raise InvalidInput(f"origin {origin.id}: pos_m {origin.pos_m.value} is past the end of edge "
                               f"{origin.edge!r} ({length} m)")
        for lane in approach.lanes:
            if lane not in net.lanes:
                raise InvalidInput(f"gate {d.gate}: lane {lane!r} is not in the session network")
            if not net.lanes[lane].allows(fleet.vclass):
                raise InvalidInput(f"gate {d.gate}: lane {lane!r} does not allow class {fleet.vclass!r} "
                                   f"(fleet {fleet.id}; OQ-7)")

    types: dict[str, str] = {}
    trips = []
    w = run.scenario.window
    for i, d, fleet, origin, approach in plans:
        if fleet.id not in types:
            types[fleet.id], known = _vtype(fleet, defaults, factors)
            if not known:
                result.fleet_mass_unknown.append(fleet.id)
        edges = [_edge(lane) for lane in approach.lanes]
        if origin.edge in edges:  # an origin on the approach: only the edges after it lie ahead
            edges = edges[edges.index(origin.edge):]
            if len(edges) == 1 and origin.pos_m.value >= approach.end_pos:
                # from == to with departPos past arrivalPos: SUMO drives a loop round the network, silently
                raise InvalidInput(f"origin {origin.id}: pos_m {origin.pos_m.value} on edge {origin.edge!r} is at "
                                   f"or past gate {d.gate}'s end ({approach.end_pos} m)")
        via = edges[1:-1] if edges[0] == origin.edge else edges[:-1]
        planned = schedule.departures(d.first_departure, d.headway_min, d.count, w.start, w.end)
        result.planned += len(planned)
        for n, t in enumerate(planned, start=1):
            if not begin <= t <= end - schedule.STEP_S:
                continue
            result.due += 1
            via_attr = f' via="{" ".join(via)}"' if via else ""
            trips.append((t, vehicle_id(fleet.id, i, n),
                          f'    <trip id="{vehicle_id(fleet.id, i, n)}" type="{type_id(fleet.id)}" depart="{fmt(t)}" '
                          f'from="{origin.edge}" to="{edges[-1]}"{via_attr} departLane="best" departSpeed="0" '
                          f'departPos="{fmt(origin.pos_m.value)}" arrivalPos="{fmt(approach.end_pos)}"/>\n'))
    trips.sort(key=lambda x: (x[0], x[1]))
    text = (open_root("routes", "routes_file.xsd") + "".join(types[k] for k in sorted(types))
            + "".join(line for *_, line in trips) + "</routes>\n")
    Path(path).write_text(text, encoding="utf-8", newline="\n")
    result.fleet_mass_unknown.sort()
    return result
