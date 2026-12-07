"""Connections and dead ends (M3 R4.3, R4.4; design §5; D3; OQ-5)."""

from collections.abc import Callable

from simkit.net.checks.graph import Edge, Graph
from simkit.net.checks.report import CheckResult


def _ways(e: Edge) -> list[str]:
    return sorted(e.osm_ways, key=int)


def check_connections(g: Graph) -> CheckResult:
    """Fail when an edge has ways on at its end junction but no connection to any of them (R4.3).

    "Ways on" are edges leaving the end junction other than this edge's own reverse. A connection counts
    when it leads to one of them, whatever its direction code: the turnaround to the edge's own reverse,
    which netconvert adds by default and OSM turn restrictions leave in place, does not count; the
    turnaround netconvert writes onto the other carriageway at the end of a dual carriageway does. No
    junction type is exempt; a junction left with no connection at all is typed `dead_end` by netconvert.
    Applies to every road class.
    """
    offenders = []
    for e in sorted(g.edges.values(), key=lambda x: x.id):
        successors = g.successors(e)
        if successors and not (set(successors) & e.outgoing):
            offenders.append({"edge": e.id, "junction": e.to_node, "osm_ways": _ways(e),
                              "successors": sorted(successors)[:10]})
    return CheckResult(
        name="connections",
        passed=not offenders,
        measured={"edges_without_connections": len(offenders)},
        offenders=offenders,
    )


def check_dead_ends(
    g: Graph,
    main_classes: list[str],
    scope: str,
    inside: Callable[[float, float], bool],
) -> CheckResult:
    """Fail when a two-way edge in scope leads to a dead end inside the region polygon (R4.4).

    A dead end is defined by topology, not junction type: nothing leaves the edge's end junction except the
    edge's own reverse. netconvert types the end of a two-way road `priority`, with a turnaround, and keeps
    `dead_end` for where a one-way road ends. `inside(x, y)` takes network coordinates. Dead ends outside the
    polygon are where clipped ways end (D3): counted, never failed. One-way main-road edges that end in a dead
    end inside are counted and listed (OQ-5). Other roads' dead ends inside are listed, and fail only when the
    scope is "all" and the road is two-way.
    """
    classes = set(main_classes)
    counts = {"main_inside": 0, "main_one_way_inside": 0, "other_inside": 0, "outside_polygon": 0}
    offenders, listed = [], []
    for e in sorted(g.edges.values(), key=lambda x: x.id):
        if g.successors(e):
            continue
        j = g.junctions[e.to_node]
        if not inside(j.x, j.y):
            counts["outside_polygon"] += 1
            continue
        is_main = e.main_type in classes
        two_way = g.reverse_of(e) is not None
        item = {"edge": e.id, "junction": j.id, "junction_type": j.type, "type": e.type, "osm_ways": _ways(e)}
        if is_main and two_way:
            counts["main_inside"] += 1
            offenders.append(item)
        elif is_main:
            counts["main_one_way_inside"] += 1
            listed.append({"kind": "main_one_way_inside", **item})
        else:
            counts["other_inside"] += 1
            if scope == "all" and two_way:
                offenders.append(item)
            else:
                listed.append({"kind": "other_inside", **item})
    return CheckResult(
        name="dead_ends",
        passed=not offenders,
        threshold={"scope": scope, "classes": sorted(classes)},
        measured=counts,
        offenders=offenders,
        listed=listed,
    )
