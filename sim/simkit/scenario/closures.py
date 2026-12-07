"""Lane closures in a session (M5b R5.5, R5.6; design §9; D9).

An enabled closure closes, on every edge of each named gate approach, the kerb lane (`<edge>_0`, M3's
`KERB_LANE_INDEX`), for the whole run, with SUMO's `closingLaneReroute`. The study's fleets' classes stay allowed,
study-wide, so a baseline closes exactly what its variants close. Without fleets the lane closes to every class: an
empty `allow` would leave it open with no warning (measured, task 1). A closure on a one-lane edge, or on an edge
whose other lanes do not allow a class the kerb lane carries (bus lanes, for example), or an enabled id the site's
file does not define, exits 2 (R5.6: M4's redrive check relies on the last).
"""

from dataclasses import dataclass, field
from pathlib import Path

from simkit.errors import InvalidInput
from simkit.models import GateApproach
from simkit.scenario import netread
from simkit.scenario.models import FLEET_CLASSES, OTHER_CLASSES, ClosureFile
from simkit.scenario.sumoxml import fmt, open_root

KERB = 0
ROAD_CLASSES = tuple(sorted({"passenger", *OTHER_CLASSES, *FLEET_CLASSES}))  # the classes personas and fleets use


@dataclass
class ClosureResult:
    path: Path
    closed_lanes: list[str] = field(default_factory=list)


def _edge(lane_id: str) -> str:
    return lane_id.rsplit("_", 1)[0]


def write(closure_file: ClosureFile | None, enabled: list[str], site: str, gates: list[GateApproach],
          fleet_classes: list[str], session_net: Path, begin: int, end: int, path: Path) -> ClosureResult:
    result = ClosureResult(Path(path))
    defined = {c.id: c for c in (closure_file.closures if closure_file else [])}
    approaches = {g.id: g for g in gates}
    plans = []
    for cid in enabled:
        if cid not in defined:
            raise InvalidInput(f"closure {cid} is not defined for site {site} (R5.6)")
        edges = []
        for aid in defined[cid].approaches:
            if aid not in approaches:
                raise InvalidInput(f"closure {cid}: approach {aid!r} is not in the site's gates.json")
            edges += [_edge(lane) for lane in approaches[aid].lanes]
        plans.append((cid, sorted(dict.fromkeys(edges))))
    net = netread.read(session_net, edges={e for _, es in plans for e in es})
    classes = " ".join(sorted(set(fleet_classes)))
    allow = f' allow="{classes}"' if classes else ""
    body = []
    for cid, edges in plans:
        closings = []
        for e in edges:
            lanes = net.edges.get(e)
            if not lanes:
                raise InvalidInput(f"closure {cid}: edge {e!r} is not in the session network")
            if len(lanes) == 1:
                raise InvalidInput(f"closure {cid}: edge {e!r} has one lane; closing it would close the road (D9)")
            kerb, others = net.lanes[lanes[KERB]], [net.lanes[lane] for lane in lanes[1:]]
            shut = [c for c in ROAD_CLASSES if c not in fleet_classes and kerb.allows(c)
                    and not any(o.allows(c) for o in others)]
            if shut:  # D9's reason for one-lane edges, with the other lanes' permissions counted
                raise InvalidInput(f"closure {cid}: no other lane of edge {e!r} allows {shut}; closing its kerb lane "
                                   "would close the road to them (D9)")
            closings.append(f'<closingLaneReroute id="{e}_{KERB}"{allow}/>')
            result.closed_lanes.append(f"{e}_{KERB}")
        body.append(f'    <rerouter id="closure.{cid}" edges="{" ".join(edges)}"><interval begin="{fmt(begin)}" '
                    f'end="{fmt(end)}">{"".join(closings)}</interval></rerouter>\n')
    Path(path).write_text(open_root("additional", "additional_file.xsd") + "".join(body) + "</additional>\n",
                          encoding="utf-8", newline="\n")
    result.closed_lanes.sort()
    return result
