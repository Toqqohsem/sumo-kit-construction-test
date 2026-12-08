"""Streaming reads of a SUMO network file (M5b design §6.2, §8, §9). Standard library only.

A region network can be far too large for sumolib's object model in a 4 GB task (M3 `checks/graph.py`), so these
functions stream `net.net.xml[.gz]` once with iterparse, keep only what they are asked for, and clear the tree.
Internal edges (junction interiors) are skipped.
"""

import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from pathlib import Path

from simkit.scenario.sumoxml import open_text


@dataclass(frozen=True)
class Lane:
    id: str
    edge: str
    index: int
    speed: float
    allow: tuple[str, ...] | None  # None: the attribute is absent
    disallow: tuple[str, ...] | None
    length: float | None = None  # metres; None when the file gives none (hand-written test networks)

    def allows(self, vclass: str) -> bool:
        if self.allow is not None:
            return "all" in self.allow or vclass in self.allow
        if self.disallow is not None:
            return not ("all" in self.disallow or vclass in self.disallow)
        return True


@dataclass
class Net:
    lanes: dict[str, Lane] = field(default_factory=dict)  # lane id -> Lane
    edges: dict[str, list[str]] = field(default_factory=dict)  # edge id -> its lane ids, by index
    connections: list[tuple[str, str, int, int]] = field(default_factory=list)  # from, to, fromLane, toLane


def _classes(value: str | None) -> tuple[str, ...] | None:
    return None if value is None else tuple(value.split())


def read(path: Path, edges: set[str] | None = None, connections: bool = False) -> Net:
    """Lanes of every non-internal edge (or only `edges`), and, if asked, every connection between them."""
    net = Net()
    with open_text(path) as f:
        for _, el in ET.iterparse(f, events=("end",)):
            tag = el.tag
            if tag == "edge":
                eid = el.get("id")
                if el.get("function") != "internal" and (edges is None or eid in edges):
                    for lane in el.iter("lane"):
                        length = lane.get("length")
                        ln = Lane(lane.get("id"), eid, int(lane.get("index")), float(lane.get("speed")),
                                  _classes(lane.get("allow")), _classes(lane.get("disallow")),
                                  float(length) if length is not None else None)
                        net.lanes[ln.id] = ln
                        net.edges.setdefault(eid, []).append(ln.id)
                el.clear()
            elif tag == "connection" and connections:
                frm, to = el.get("from"), el.get("to")
                if not frm.startswith(":") and not to.startswith(":"):
                    net.connections.append((frm, to, int(el.get("fromLane")), int(el.get("toLane"))))
                el.clear()
            elif tag in ("junction", "tlLogic", "roundabout", "request"):
                el.clear()
    for eid in net.edges:
        net.edges[eid].sort(key=lambda lid: net.lanes[lid].index)
    return net
