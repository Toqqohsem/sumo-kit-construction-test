"""Site files and gate resolution (M3 design §6; R6; D6).

A site file `scenarios/sites/<site>.yaml` anchors each gate approach to OSM way ids, which stay stable
across rebuilds, unlike SUMO edge ids. Each network build resolves them to a continuous lane sequence and
writes `sites/<site>/gates.json` in M2's contract (`simkit.models.GateApproach`).
"""

from pathlib import Path
from typing import Annotated, Literal

import yaml
from pydantic import Field, ValidationError, model_validator

from simkit.errors import InvalidInput, MissingInput
from simkit.models import GateApproach, Name, Strict
from simkit.net.region import RegionName

OsmWayId = Annotated[str, Field(pattern=r"^[1-9][0-9]*$")]
OsmNodeId = Annotated[str, Field(pattern=r"^[1-9][0-9]*$")]


class GateSpec(Strict):
    id: Name
    gate: Name
    osm_ways: Annotated[list[OsmWayId], Field(min_length=1)]  # in driving order, ending at the gate
    direction: Literal["forward", "backward"]  # along the first way's node order
    detector_length_m: Annotated[float, Field(gt=0)]  # site plan; a review item, not traffic data
    lane_index: Annotated[int, Field(ge=0)] | None = None  # None: the kerb-side lane (§6 step 2)
    # The gate's OSM node, when the gate is not at the end of the last way. It must be a junction of the
    # network (netconvert keeps the node id of a junction it did not join), or the build stops.
    end_node: OsmNodeId | None = None


class SiteSpec(Strict):
    site: RegionName
    region: RegionName
    gates: Annotated[list[GateSpec], Field(min_length=1)]

    @model_validator(mode="after")
    def _unique_ids(self) -> "SiteSpec":
        ids = [g.id for g in self.gates]
        if len(ids) != len(set(ids)):
            raise ValueError(f"gate approach ids repeat: {ids}")
        return self


def load_site(path: Path) -> SiteSpec:
    try:
        data = yaml.safe_load(path.read_bytes())
    except FileNotFoundError as exc:
        raise MissingInput(f"site file {path} not found") from exc
    except yaml.YAMLError as exc:
        raise InvalidInput(f"site file {path} is not YAML: {exc}") from exc
    try:
        site = SiteSpec.model_validate(data)
    except ValidationError as exc:
        raise InvalidInput(f"site file {path} is invalid: {exc}") from exc
    if path.stem != site.site:
        raise InvalidInput(f"site file {path.name} declares site {site.site!r}; the file name must match")
    return site


# ---------------------------------------------------------------- resolution (R6.2, R6.3; design §6)

KERB_LANE_INDEX = 0  # SUMO's outermost lane; task 2 confirms it is the kerb lane in a left-hand network


def _along(poly: list[tuple[str, float, float]], p: tuple[float, float]) -> float:
    """Distance along the polyline to the point on it nearest `p` (all in network metres)."""
    best_d, best_s, s = float("inf"), 0.0, 0.0
    for (_, x1, y1), (_, x2, y2) in zip(poly, poly[1:], strict=False):
        dx, dy = x2 - x1, y2 - y1
        seg = (dx * dx + dy * dy) ** 0.5
        t = 0.0 if seg == 0 else max(0.0, min(1.0, ((p[0] - x1) * dx + (p[1] - y1) * dy) / (seg * seg)))
        qx, qy = x1 + t * dx, y1 + t * dy
        d = ((p[0] - qx) ** 2 + (p[1] - qy) ** 2) ** 0.5
        if d < best_d:
            best_d, best_s = d, s + t * seg
        s += seg
    return best_s


def _fail(site: str, approach: str, why: str) -> InvalidInput:
    return InvalidInput(f"site {site}, gate approach {approach}: {why} (R6.3)")


def _forward(g, poly, edge) -> bool | None:
    """Does `edge` run along the way's node order? None if its ends project to the same place."""
    a, b = g.junctions[edge.from_node], g.junctions[edge.to_node]
    sa, sb = _along(poly, (a.x, a.y)), _along(poly, (b.x, b.y))
    return None if sa == sb else sb > sa


def resolve_gate(g, site: str, spec: GateSpec, way_xy: dict[str, list[tuple[str, float, float]]],
                 lane_links: set[tuple[str, str]]) -> GateApproach:
    """One gate approach -> a continuous lane sequence ending at the gate (M2's GateApproach).

    `g` is a `simkit.net.checks.graph.Graph`; `way_xy` gives each OSM way's nodes as (node id, x, y) in network
    coordinates, in the way's node order; `lane_links` holds (from lane, to lane) for every connection between
    the edges involved. The gate is `end_node` if set, else the last way's end node in the driving direction;
    either must be a junction where the walk ends, or the build stops: a gate node that netconvert merged away
    (--geometry.remove) or joined (--junctions.join) would otherwise move the detector without a word.
    """
    ways = spec.osm_ways
    missing = [w for w in ways if w not in way_xy or not any(w in e.osm_ways for e in g.edges.values())]
    if missing:
        raise _fail(site, spec.id, f"OSM ways {missing} are not in the network")

    # 1. The first way's edges in the stated direction, ordered along the way.
    first = ways[0]
    poly = way_xy[first]
    starts = []
    for e in g.edges.values():
        if first not in e.osm_ways or _forward(g, poly, e) != (spec.direction == "forward"):
            continue
        a = g.junctions[e.from_node]
        sa = _along(poly, (a.x, a.y))
        starts.append((sa if spec.direction == "forward" else -sa, e.id))
    if not starts:
        raise _fail(site, spec.id, f"no edge runs {spec.direction} along way {first}")
    chain = [min(starts)[1]]

    # 2. Walk on in driving order while the next edge still carries the current or a later listed way.
    wanted = list(ways)
    pos = 0  # index in `ways` of the way the walk is on
    while True:
        cur = g.edges[chain[-1]]
        while pos < len(wanted) - 1 and wanted[pos] not in cur.osm_ways and wanted[pos + 1] in cur.osm_ways:
            pos += 1
        if spec.end_node is not None and cur.to_node == spec.end_node:
            break
        rev = g.reverse_of(cur)
        nxt = [x for x in g.out_edges.get(cur.to_node, []) if (rev is None or x != rev.id) and x not in chain
               and any(w in g.edges[x].osm_ways for w in wanted[pos:])]
        if not nxt:
            break
        if len(nxt) > 1:
            raise _fail(site, spec.id, f"the walk branches after edge {cur.id}: {sorted(nxt)}")
        chain.append(nxt[0])
    covered = set().union(*(g.edges[x].osm_ways for x in chain))
    gaps = [w for w in ways if w not in covered]
    if gaps:
        raise _fail(site, spec.id, f"the ways do not form one continuous road: {gaps} not reached from way {first}")
    if ways[-1] not in g.edges[chain[-1]].osm_ways:
        raise _fail(site, spec.id, f"the walk ends on edge {chain[-1]}, not on the last way {ways[-1]}")
    if spec.end_node is not None:
        gate_node = spec.end_node
    else:
        last_way = way_xy[ways[-1]]
        fwd = _forward(g, last_way, g.edges[chain[-1]])
        gate_node = last_way[-1][0] if fwd else last_way[0][0]
    if g.edges[chain[-1]].to_node != gate_node:
        what = f"end_node {gate_node}" if spec.end_node else f"the gate node {gate_node} (the end of way {ways[-1]})"
        raise _fail(site, spec.id, f"{what} is not a junction where the walk ends (merged, joined, or not on these "
                                   f"ways); the walk ends at junction {g.edges[chain[-1]].to_node}")

    # 3. Lanes, walking back from the gate until the detector length is covered.
    index = KERB_LANE_INDEX if spec.lane_index is None else spec.lane_index
    lanes: list[str] = []
    remaining = spec.detector_length_m
    for eid in reversed(chain):
        lane = f"{eid}_{index}"
        if lane not in g.lane_lengths:
            raise _fail(site, spec.id, f"edge {eid} has no lane index {index}")
        if lanes and (lane, lanes[0]) not in lane_links:
            raise _fail(site, spec.id, f"lane {lane} does not connect to lane {lanes[0]}: a gap in the sequence")
        lanes.insert(0, lane)
        length = g.lane_lengths[lane]
        if length >= remaining:
            first_pos = round(length - remaining, 2)
            return GateApproach(id=spec.id, gate=spec.gate, lanes=lanes, pos=first_pos,
                                end_pos=round(g.lane_lengths[lanes[-1]], 2))
        remaining -= length
    total = spec.detector_length_m - remaining
    raise _fail(site, spec.id, f"the lane sequence is {total:.1f} m, shorter than detector_length_m "
                               f"{spec.detector_length_m}")
