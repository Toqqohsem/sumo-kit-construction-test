"""District polygons and home places (M5a OQ-7 option a; R2.7; design §3 › Polygons, §6 › Home places).

The polygons file is a FeatureCollection, one Feature per district, matched on its `district` property, each a
MultiPolygon in WGS84 [lon, lat]. It is pinned by SHA-256 in the settings and must hold exactly the settings'
districts.

Inside means inside a polygon's outer ring and outside that polygon's holes. A test touches only the edges of one
latitude band: edges are bucketed by band once per district, which matters for OSM boundaries with thousands of
vertices. `contains_plain` is the same ray cast over every edge, kept for the test that compares the two.
"""

import json
import math
import re
from dataclasses import dataclass, field
from pathlib import Path

from simkit.errors import InputAccessDenied, InputUnreadable, InvalidInput, MissingInput
from simkit.pop.sources import sha256_file

MAX_BANDS = 4096
EDGES_PER_BAND = 8
MAX_TRIES_PER_HOME = 1_000_000

Edge = tuple[float, float, float, float, int]  # x1, y1, x2, y2, ring number


@dataclass
class Area:
    district: str
    rings: list[list[tuple[float, float]]]  # every ring, closed
    ring_polygon: list[int]  # the polygon each ring belongs to
    ring_is_hole: list[bool]
    bbox: tuple[float, float, float, float]  # min lon, min lat, max lon, max lat
    vertices: int
    bands: list[list[Edge]] = field(default_factory=list)
    band_height: float = 0.0

    def _cross(self, edges, x: float, y: float) -> bool:
        parity = bytearray(len(self.rings))
        for x1, y1, x2, y2, k in edges:
            if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1):
                parity[k] ^= 1
        in_outer, in_hole = set(), set()
        for k, p in enumerate(self.ring_polygon):
            if parity[k]:
                (in_hole if self.ring_is_hole[k] else in_outer).add(p)
        return bool(in_outer - in_hole)

    def contains(self, x: float, y: float) -> bool:
        minx, miny, maxx, maxy = self.bbox
        if not (minx <= x <= maxx and miny <= y <= maxy):
            return False
        b = min(len(self.bands) - 1, max(0, math.floor((y - miny) / self.band_height)))
        return self._cross(self.bands[b], x, y)

    def contains_plain(self, x: float, y: float) -> bool:
        return self._cross(_edges(self.rings), x, y)


def _edges(rings) -> list[Edge]:
    out = []
    for k, ring in enumerate(rings):
        for (x1, y1), (x2, y2) in zip(ring, ring[1:], strict=False):
            if y1 != y2:  # a horizontal edge never crosses a horizontal ray by the half-open rule
                out.append((x1, y1, x2, y2, k))
    return out


def _area(district: str, geometry: dict) -> Area:
    if not isinstance(geometry, dict) or geometry.get("type") != "MultiPolygon":
        raise InvalidInput(f"polygons: district {district!r} is not a MultiPolygon")
    rings, ring_polygon, ring_is_hole = [], [], []
    for p, polygon in enumerate(geometry.get("coordinates") or []):
        if not polygon:
            raise InvalidInput(f"polygons: district {district!r} has an empty polygon")
        for r, ring in enumerate(polygon):
            pts = [(float(c[0]), float(c[1])) for c in ring]
            if len(pts) < 4 or pts[0] != pts[-1]:
                raise InvalidInput(f"polygons: district {district!r}: a ring is not closed or has under 3 vertices")
            rings.append(pts)
            ring_polygon.append(p)
            ring_is_hole.append(r > 0)
    if not rings:
        raise InvalidInput(f"polygons: district {district!r} has no polygon")
    xs = [x for ring in rings for x, _ in ring]
    ys = [y for ring in rings for _, y in ring]
    bbox = (min(xs), min(ys), max(xs), max(ys))
    if bbox[0] == bbox[2] or bbox[1] == bbox[3]:
        raise InvalidInput(f"polygons: district {district!r} has no area")
    vertices = sum(len(r) - 1 for r in rings)
    area = Area(district, rings, ring_polygon, ring_is_hole, bbox, vertices)
    nb = max(1, min(MAX_BANDS, vertices // EDGES_PER_BAND))
    area.band_height = (bbox[3] - bbox[1]) / nb
    area.bands = [[] for _ in range(nb)]
    for e in _edges(rings):
        lo = math.floor((min(e[1], e[3]) - bbox[1]) / area.band_height)
        hi = math.floor((max(e[1], e[3]) - bbox[1]) / area.band_height)
        for b in range(max(0, lo), min(nb - 1, hi) + 1):
            area.bands[b].append(e)
    return area


def load(path: Path, sha256: str | None, districts: list[str]) -> tuple[dict[str, Area], str | None]:
    """{district: Area} for exactly the settings' districts, and the file's `extract_sha256` (design §3)."""
    if sha256 is None:
        raise InvalidInput(f"polygons file {path.name}: the settings pin no sha256 (design §3)")
    if not path.is_file():
        raise MissingInput(f"polygons file {path} not found")
    try:
        got = sha256_file(path)
    except PermissionError as exc:
        raise InputAccessDenied(f"polygons file {path} cannot be read: {exc.strerror or exc}") from exc
    except OSError as exc:  # an I/O error, a file that went away after the `is_file()` check
        raise InputUnreadable(f"polygons file {path} cannot be read: {exc.strerror or exc}") from exc
    if got != sha256:
        raise InvalidInput(f"polygons file {path.name} has sha256 {got}, the settings pin {sha256}")
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except UnicodeDecodeError as exc:
        raise InvalidInput(f"polygons file {path.name} is not UTF-8 text: {exc}") from exc
    except json.JSONDecodeError as exc:
        raise InvalidInput(f"polygons file {path.name} is not JSON: {exc}") from exc
    if not isinstance(data, dict) or data.get("type") != "FeatureCollection":
        raise InvalidInput(f"polygons file {path.name} is not a FeatureCollection")
    found: dict[str, dict] = {}
    for f in data.get("features") or []:
        name = (f.get("properties") or {}).get("district")
        if not isinstance(name, str):
            raise InvalidInput(f"polygons file {path.name}: a feature has no district property")
        if name in found:
            raise InvalidInput(f"polygons file {path.name}: district {name!r} appears twice")
        found[name] = f.get("geometry")
    missing, extra = sorted(set(districts) - found.keys()), sorted(found.keys() - set(districts))
    if missing or extra:
        raise InvalidInput(f"polygons file {path.name} must hold exactly the settings' districts: "
                           f"missing {missing}, extra {extra}")
    extract = data.get("extract_sha256")
    if not (isinstance(extract, str) and re.fullmatch(r"[0-9a-f]{64}", extract)):
        # M3 writes it on every region.geojson; without it the lineage loses the OSM extract (design §3)
        raise InvalidInput(f"polygons file {path.name}: top-level extract_sha256 {extract!r} is not a SHA-256")
    return {d: _area(d, found[d]) for d in sorted(districts)}, extract


def point(areas: list[Area], rng) -> tuple[float, float, str, int]:
    """One place uniform over the areas together: a point uniform in their joint bounding box, rounded to 1e-6
    degrees, kept when it lies inside one of them (areas in the order given). Returns lon, lat, district, tries."""
    minx = min(a.bbox[0] for a in areas)
    miny = min(a.bbox[1] for a in areas)
    maxx = max(a.bbox[2] for a in areas)
    maxy = max(a.bbox[3] for a in areas)
    for attempt in range(1, MAX_TRIES_PER_HOME + 1):
        x = round(rng.uniform(minx, maxx), 6)
        y = round(rng.uniform(miny, maxy), 6)
        for a in areas:
            if a.contains(x, y):
                return x, y, a.district, attempt
    raise InvalidInput(f"no place found inside {[a.district for a in areas]} in {MAX_TRIES_PER_HOME:,} tries")


def homes(area: Area, n: int, rng) -> tuple[list[float], list[float], int]:
    """n home places: uniform in the bounding box, rounded to 1e-6 degrees, the first rounded point inside."""
    lons, lats, tries = [], [], 0
    for _ in range(n):
        x, y, _, attempts = point([area], rng)
        tries += attempts
        lons.append(x)
        lats.append(y)
    return lons, lats, tries
