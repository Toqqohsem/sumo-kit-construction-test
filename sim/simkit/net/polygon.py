"""Region multipolygon and point-in-polygon, in pure Python (M3 design §2; R1.4, R4.4).

A multipolygon is a list of polygons; a polygon is a list of rings, the outer ring first and holes after;
a ring is a list of (lon, lat) points, closed or not. This is GeoJSON's MultiPolygon layout, which is what
`osmium export` writes for a boundary relation, so the region polygon needs no new dependency.
"""

import json
from collections.abc import Iterable, Sequence
from pathlib import Path

from simkit.errors import InvalidInput

Point = tuple[float, float]
Ring = list[Point]
Polygon = list[Ring]
MultiPolygon = list[Polygon]


def _ring(raw: Sequence[Sequence[float]], where: str) -> Ring:
    pts = [(float(p[0]), float(p[1])) for p in raw]
    if len(pts) >= 2 and pts[0] == pts[-1]:
        pts = pts[:-1]
    if len(pts) < 3:
        raise InvalidInput(f"{where}: a ring needs at least 3 distinct points, has {len(pts)}")
    return pts


def from_geojson(geometry: dict, where: str = "geometry") -> MultiPolygon:
    """A GeoJSON Polygon or MultiPolygon geometry as a MultiPolygon."""
    kind = geometry.get("type")
    coords = geometry.get("coordinates")
    if kind == "Polygon":
        polys = [coords]
    elif kind == "MultiPolygon":
        polys = coords
    else:
        raise InvalidInput(f"{where}: expected a Polygon or MultiPolygon, got {kind!r}")
    if not polys:
        raise InvalidInput(f"{where}: empty {kind}")
    return [[_ring(r, where) for r in poly] for poly in polys]


def union(parts: Iterable[MultiPolygon]) -> MultiPolygon:
    """All polygons of all parts. Not a geometric union: shared borders stay, which is harmless for
    containment tests and for `osmium extract`, and keeps every district's outline as OSM drew it."""
    out: MultiPolygon = []
    for mp in parts:
        out.extend(mp)
    return out


def to_geojson(mp: MultiPolygon) -> dict:
    """A GeoJSON MultiPolygon geometry, rings closed, in the order given."""
    return {
        "type": "MultiPolygon",
        "coordinates": [[[[x, y] for x, y in (*ring, ring[0])] for ring in poly] for poly in mp],
    }


def write_geojson(mp: MultiPolygon, path: Path) -> None:
    """One Feature, the form `osmium extract --polygon` reads."""
    feature = {"type": "Feature", "properties": {}, "geometry": to_geojson(mp)}
    path.write_text(json.dumps(feature), encoding="utf-8")


def _in_ring(ring: Ring, x: float, y: float) -> bool:
    """Even-odd ray casting. A point exactly on an edge may fall either way."""
    inside = False
    n = len(ring)
    j = n - 1
    for i in range(n):
        xi, yi = ring[i]
        xj, yj = ring[j]
        if (yi > y) != (yj > y):
            x_cross = xi + (y - yi) * (xj - xi) / (yj - yi)
            if x < x_cross:
                inside = not inside
        j = i
    return inside


def contains(mp: MultiPolygon, lon: float, lat: float) -> bool:
    """True when (lon, lat) is inside an outer ring and outside that polygon's holes."""
    for poly in mp:
        if _in_ring(poly[0], lon, lat) and not any(_in_ring(hole, lon, lat) for hole in poly[1:]):
            return True
    return False


Prepared = list[tuple[tuple[float, float, float, float], Polygon]]


def prepare(mp: MultiPolygon) -> Prepared:
    """Each polygon with its outer ring's bounding box, so most points skip the ray casting."""
    out: Prepared = []
    for poly in mp:
        xs = [x for x, _ in poly[0]]
        ys = [y for _, y in poly[0]]
        out.append(((min(xs), min(ys), max(xs), max(ys)), poly))
    return out


def contains_prepared(prepared: Prepared, lon: float, lat: float) -> bool:
    """`contains`, testing only the polygons whose bounding box holds the point."""
    for (x0, y0, x1, y1), poly in prepared:
        if x0 <= lon <= x1 and y0 <= lat <= y1 and _in_ring(poly[0], lon, lat) \
                and not any(_in_ring(hole, lon, lat) for hole in poly[1:]):
            return True
    return False


def bbox(mp: MultiPolygon) -> tuple[float, float, float, float]:
    """(min_lon, min_lat, max_lon, max_lat) over every outer ring."""
    xs = [x for poly in mp for x, _ in poly[0]]
    ys = [y for poly in mp for _, y in poly[0]]
    return min(xs), min(ys), max(xs), max(ys)
