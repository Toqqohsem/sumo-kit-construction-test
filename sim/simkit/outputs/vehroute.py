"""Parse SUMO vehroute output into rows for the MESO proof (design §6.3; R4.3).

SUMO writes a dated header comment into every output file, so two identical runs never have the
same file bytes. The proof therefore hashes parsed rows: (vehicle id, depart, route edges, exit times).
"""

import hashlib
import json
import xml.etree.ElementTree as ET
from pathlib import Path


def rows(path: Path) -> list[dict[str, object]]:
    out = []
    for _, el in ET.iterparse(path):
        if el.tag == "vehicle":
            route = el.find("route")
            edges = route.get("edges", "").split() if route is not None else []
            exits = route.get("exitTimes", "").split() if route is not None else []
            out.append({"id": el.get("id"), "depart": el.get("depart"), "edges": edges, "exit_times": exits,
                        "arrival": el.get("arrival")})
            el.clear()
    return sorted(out, key=lambda r: str(r["id"]))


def rows_hash(path: Path) -> str:
    text = "\n".join(json.dumps(r, sort_keys=True, separators=(",", ":")) for r in rows(path))
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def complete_exit_times(path: Path) -> tuple[int, int]:
    """(vehicles that arrived, of which with one exit time per route edge)."""
    arrived = [r for r in rows(path) if r["arrival"] is not None]
    return len(arrived), sum(1 for r in arrived if len(r["exit_times"]) == len(r["edges"]) > 0)
