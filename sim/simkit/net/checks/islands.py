"""Islands on the main road classes (M3 R4.2; design §5; OQ-4, OQ-6).

Components are taken over the whole imported network, not the main classes alone: a tertiary road that
joins the rest only through residential streets is connected, not an island. A main-class road is on an
island when it lies outside the network's largest component. A component with a junction outside the region
polygon is where the clip cut a road off from what lies beyond (D3): listed, not failed.
"""

from collections.abc import Callable

from simkit.net.checks.graph import Graph
from simkit.net.checks.report import CheckResult


class _UnionFind:
    def __init__(self):
        self.parent: dict[str, str] = {}

    def find(self, x: str) -> str:
        self.parent.setdefault(x, x)
        root = x
        while self.parent[root] != root:
            root = self.parent[root]
        while self.parent[x] != root:
            self.parent[x], x = root, self.parent[x]
        return root

    def union(self, a: str, b: str) -> None:
        ra, rb = self.find(a), self.find(b)
        if ra != rb:
            self.parent[max(ra, rb)] = min(ra, rb)


def _largest_scc_size(g: Graph) -> tuple[int, int]:
    """(junctions in the largest strongly connected component, number of such components); iterative Tarjan."""
    adj: dict[str, list[str]] = {j: [] for j in g.junctions}
    for e in g.edges.values():
        adj.setdefault(e.from_node, []).append(e.to_node)
        adj.setdefault(e.to_node, [])
    index: dict[str, int] = {}
    low: dict[str, int] = {}
    on_stack: set[str] = set()
    stack: list[str] = []
    counter = 0
    largest, count = 0, 0
    for root in sorted(adj):
        if root in index:
            continue
        work = [(root, 0)]
        while work:
            v, i = work.pop()
            if i == 0:
                index[v] = low[v] = counter
                counter += 1
                stack.append(v)
                on_stack.add(v)
            recurse = False
            for k in range(i, len(adj[v])):
                w = adj[v][k]
                if w not in index:
                    work.append((v, k + 1))
                    work.append((w, 0))
                    recurse = True
                    break
                if w in on_stack:
                    low[v] = min(low[v], index[w])
            if recurse:
                continue
            if low[v] == index[v]:
                size = 0
                while True:
                    w = stack.pop()
                    on_stack.discard(w)
                    size += 1
                    if w == v:
                        break
                largest = max(largest, size)
                count += 1
            if work:
                parent = work[-1][0]
                low[parent] = min(low[parent], low[v])
    return largest, count


def check(g: Graph, main_classes: list[str], min_length_m: float,
          inside: Callable[[float, float], bool]) -> CheckResult:
    """Fail when a component other than the largest holds a main-class edge, lies wholly inside the polygon,
    and is longer than the minimum (lengths summed over directed edges, so two-way roads count twice)."""
    classes = set(main_classes)
    uf = _UnionFind()
    for e in g.edges.values():
        uf.union(e.from_node, e.to_node)
    comps: dict[str, list] = {}
    for e in g.edges.values():
        comps.setdefault(uf.find(e.from_node), []).append(e)
    sized = sorted(comps.values(), key=lambda es: (-sum(e.length for e in es), min(e.id for e in es)))
    offenders, listed = [], []
    for n, es in enumerate(sized[1:], start=2):
        main = [e for e in es if e.main_type in classes]
        if not main:
            continue
        length = sum(e.length for e in es)
        nodes = {e.from_node for e in es} | {e.to_node for e in es}
        item = {"component": n, "edges": len(es), "main_edges": len(main), "length_m": round(length, 1),
                "osm_ways": sorted({w for e in main for w in e.osm_ways}, key=int)[:20],
                "edge_ids": sorted(e.id for e in main)[:20]}
        if any(not inside(g.junctions[j].x, g.junctions[j].y) for j in nodes):
            listed.append({"kind": "cut_off_by_the_clip", **item})
        elif length > min_length_m:
            offenders.append(item)
        else:
            listed.append({"kind": "below_min_length", **item})
    total = sum(e.length for e in g.edges.values())
    largest = sum(e.length for e in sized[0]) if sized else 0.0
    scc_largest, scc_count = _largest_scc_size(g)
    return CheckResult(
        name="islands",
        passed=not offenders,
        threshold={"min_length_m": min_length_m, "classes": sorted(classes)},
        measured={"components": len(sized), "islands_with_main_roads": len(offenders),
                  "largest_share_of_length": round(largest / total, 6) if total else None,
                  "junctions": len(g.junctions), "largest_strongly_connected_junctions": scc_largest,
                  "strongly_connected_components": scc_count},
        offenders=offenders,
        listed=listed,
    )
