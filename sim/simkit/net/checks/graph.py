"""The network as a plain edge graph, for the checks (M3 design §5; R4.7).

Read by streaming the network XML once, so a region network does not have to fit in sumolib's object
model; nothing here writes the network (R4.7). Internal edges (function="internal", ids starting with ":")
are skipped. OSM way ids come from the `origId` parameters that `--output.original-names` writes on each lane
(an edge that netconvert joined from several ways lists their ids separated by spaces). Each edge also keeps
the `shape` that netconvert wrote on it, the points it is drawn over, because `reverse_of` needs them.
"""

import gzip
import re
import xml.etree.ElementTree as ET
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path
from typing import IO

_WAY = re.compile(r"^-?(\d+)")


def _open(path: Path) -> IO[bytes]:
    return gzip.open(path, "rb") if path.suffix == ".gz" else open(path, "rb")


def way_ids(orig: str) -> set[str]:
    """OSM way ids in an origId value: "1001 1002", "-1001", "1102#1" -> {"1001", "1002"}, {"1001"}, {"1102"}."""
    out = set()
    for token in orig.replace(",", " ").split():
        m = _WAY.match(token)
        if m:
            out.add(m.group(1))
    return out


def _shape_points(shape: str) -> list[tuple[float, ...]]:
    """The points of a `shape` value: "0.00,0.00 50.00,40.00" -> [(0.0, 0.0), (50.0, 40.0)]. A point has as
    many coordinates as netconvert wrote (x,y or x,y,z)."""
    return [tuple(float(v) for v in point.split(",")) for point in shape.split()]


@dataclass
class Edge:
    id: str
    from_node: str
    to_node: str
    type: str
    length: float  # of lane 0; netconvert gives every lane of an edge the same length
    lanes: list[str]
    osm_ways: set[str]
    # Every edge this edge has a connection to, turnarounds included. A turnaround (dir "t", or "T" in a
    # left-hand network) usually leads to the edge's own reverse, which is no way on; but at the end of a
    # dual carriageway, or round a hairpin between two ways, netconvert writes the link onto the other
    # carriageway as a turnaround too, and that is a way on. So the checks compare targets with successors().
    outgoing: set[str] = field(default_factory=set)
    # The `shape` attribute of the <edge> as netconvert wrote it, or None when it wrote none (a straight edge).
    # Kept as text and read as points only when reverse_of() compares two edges.
    shape: str | None = None

    @property
    def main_type(self) -> str:
        """The OSM highway value: "highway.primary" -> "primary". netconvert may join types
        ("railway.tram|highway.primary"); the first `highway.` part counts."""
        for part in self.type.split("|"):
            if part.startswith("highway."):
                return part.removeprefix("highway.")
        return self.type


@dataclass
class Junction:
    id: str
    type: str
    x: float
    y: float


@dataclass
class Graph:
    edges: dict[str, Edge]
    junctions: dict[str, Junction]
    location: dict[str, str]
    lefthand: bool
    out_edges: dict[str, list[str]]  # junction -> edges starting there
    in_edges: dict[str, list[str]]  # junction -> edges ending there
    lane_lengths: dict[str, float]
    lane_ids_by_edge: dict[str, list[str]]
    tls_programs: int = 0  # <tlLogic> elements: signal programs, fewer than signalised junctions under --tls.join

    def successors(self, e: Edge) -> list[str]:
        """Edges leaving e's end junction, other than e's own reverse."""
        rev = self.reverse_of(e)
        return [x for x in self.out_edges.get(e.to_node, []) if rev is None or x != rev.id]

    def _points(self, e: Edge) -> list[tuple[float, ...]]:
        """The points e is drawn over, from its start to its end: its `shape`, or, without one, its start
        junction and its end junction, between which it runs straight."""
        if e.shape:
            return _shape_points(e.shape)
        a, b = self.junctions[e.from_node], self.junctions[e.to_node]
        return [(a.x, a.y), (b.x, b.y)]

    def reverse_of(self, e: Edge) -> Edge | None:
        """The same piece of road driven the other way (two-way roads), if any.

        That is another edge that leaves e's end junction, ends at e's start junction, shares an OSM way id
        with e and is drawn over exactly e's points in reverse order. Where a way closes on itself or passes
        a junction twice, netconvert cuts it into pieces that join the same two junctions: such a piece runs
        back along e's way, but over other points, and is not e's reverse. An edge without a `shape` is drawn
        straight from its start junction to its end junction. The points are compared as numbers, exactly.
        When more than one edge fits, the one whose id is e's with the leading "-" added or removed is taken
        if it is among them, else the first by id. The answer does not depend on the order of the file, and
        an edge is never its own reverse.
        """
        back = None  # e's points in reverse order, read once, and only when an edge passes the cheap tests
        fits = []
        for cid in self.out_edges.get(e.to_node, []):
            c = self.edges[cid]
            if cid == e.id or c.to_node != e.from_node or not (c.osm_ways & e.osm_ways):
                continue
            if back is None:
                back = self._points(e)[::-1]
            if self._points(c) == back:
                fits.append(cid)
        if not fits:
            return None
        # Two edges drawn over the same points between the same junctions both fit. netconvert names the two
        # directions of one piece X and -X, and on the Klang Valley network every edge that runs back with the
        # negated id has the reversed shape (measured for ticket #136: 720,054 such pairs, all with the reversed
        # shape; never more than one edge fits there). So the negated id is taken first. The order by id only
        # makes the answer the same whatever the order of the file.
        negated = e.id[1:] if e.id.startswith("-") else "-" + e.id
        return self.edges[negated if negated in fits else min(fits)]


def load(path: Path) -> Graph:
    edges: dict[str, Edge] = {}
    junctions: dict[str, Junction] = {}
    location: dict[str, str] = {}
    lefthand = False
    lane_lengths: dict[str, float] = {}
    lane_ids_by_edge: dict[str, list[str]] = {}
    tls_ids: set[str] = set()
    current: Edge | None = None
    root = None
    with _open(path) as f:
        for ev, el in ET.iterparse(f, events=("start", "end")):
            tag = el.tag
            if ev == "start":
                if root is None:
                    root = el
                if tag == "net":
                    lefthand = el.get("lefthand") == "true"
                elif tag == "edge":
                    if el.get("function", "normal") == "normal" and not el.get("id", "").startswith(":"):
                        current = Edge(el.get("id"), el.get("from"), el.get("to"), el.get("type", ""), 0.0, [], set(),
                                       shape=el.get("shape") or None)
                    else:
                        current = None
                elif tag == "lane":
                    if current is not None:
                        lid = el.get("id")
                        current.lanes.append(lid)
                        length = float(el.get("length", "0"))
                        lane_lengths[lid] = length
                        if el.get("index") == "0":
                            current.length = length
                elif tag == "param" and current is not None and el.get("key") == "origId":
                    current.osm_ways |= way_ids(el.get("value", ""))
                continue
            # end events
            if tag == "location":
                location = dict(el.attrib)
            elif tag == "edge":
                if current is not None:
                    edges[current.id] = current
                    lane_ids_by_edge[current.id] = list(current.lanes)
                current = None
                el.clear()
            elif tag == "junction":
                if el.get("type") != "internal":
                    junctions[el.get("id")] = Junction(el.get("id"), el.get("type", ""), float(el.get("x", "0")),
                                                       float(el.get("y", "0")))
                el.clear()
            elif tag == "connection":
                src, dst = el.get("from", ""), el.get("to", "")
                if src in edges and not dst.startswith(":"):
                    edges[src].outgoing.add(dst)
                el.clear()
            elif tag == "tlLogic":
                tls_ids.add(el.get("id", ""))
                el.clear()
            elif tag in ("type", "roundabout"):
                el.clear()
            if tag in ("edge", "junction", "connection", "tlLogic", "type", "roundabout") and root is not None:
                root.clear()  # drop finished top-level elements, so memory stays flat on a region network
    out_edges: dict[str, list[str]] = defaultdict(list)
    in_edges: dict[str, list[str]] = defaultdict(list)
    for e in edges.values():
        out_edges[e.from_node].append(e.id)
        in_edges[e.to_node].append(e.id)
    return Graph(edges, junctions, location, lefthand, dict(out_edges), dict(in_edges), lane_lengths, lane_ids_by_edge,
                 len(tls_ids))


def lane_links(path: Path, edges: set[str]) -> set[tuple[str, str]]:
    """(from lane, to lane) for every connection leaving one of `edges` (gate resolution, R6.3)."""
    links: set[tuple[str, str]] = set()
    with _open(path) as f:
        for _, el in ET.iterparse(f, events=("end",)):
            if el.tag == "connection" and el.get("from") in edges and not el.get("to", ":").startswith(":"):
                links.add((f"{el.get('from')}_{el.get('fromLane')}", f"{el.get('to')}_{el.get('toLane')}"))
            if el.tag in ("connection", "edge", "junction", "tlLogic"):
                el.clear()
    return links
