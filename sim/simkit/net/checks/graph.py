"""The network as a plain edge graph, for the checks (M3 design §5; R4.7).

Read by streaming the network XML once, so a region network does not have to fit in sumolib's object
model; nothing here writes the network (R4.7). Internal edges (function="internal", ids starting with ":")
are skipped. OSM way ids come from the `origId` parameters that `--output.original-names` writes on each lane
(an edge that netconvert joined from several ways lists their ids separated by spaces).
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

    def reverse_of(self, e: Edge) -> Edge | None:
        """The edge running the other way along the same OSM way (two-way roads), if any."""
        for rid in self.out_edges.get(e.to_node, []):
            r = self.edges[rid]
            if r.to_node == e.from_node and r.osm_ways & e.osm_ways:
                return r
        return None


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
                        current = Edge(el.get("id"), el.get("from"), el.get("to"), el.get("type", ""), 0.0, [], set())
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
