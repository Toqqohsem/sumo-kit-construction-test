"""Region multipolygon and point-in-polygon (M3 R1.4, R4.4). Host-only, no SUMO."""

import json

import pytest

from simkit.errors import InvalidInput
from simkit.net import polygon

SQUARE = [[0, 0], [10, 0], [10, 10], [0, 10], [0, 0]]
HOLE = [[4, 4], [6, 4], [6, 6], [4, 6], [4, 4]]
FAR = [[20, 0], [30, 0], [30, 10], [20, 10], [20, 0]]


def test_polygon_with_hole():
    mp = polygon.from_geojson({"type": "Polygon", "coordinates": [SQUARE, HOLE]})
    assert polygon.contains(mp, 1, 1)
    assert not polygon.contains(mp, 5, 5)  # in the hole
    assert polygon.contains(mp, 3.9, 5)
    assert not polygon.contains(mp, -1, 5)
    assert not polygon.contains(mp, 11, 5)


def test_multipolygon_and_union():
    a = polygon.from_geojson({"type": "Polygon", "coordinates": [SQUARE]})
    b = polygon.from_geojson({"type": "MultiPolygon", "coordinates": [[FAR]]})
    mp = polygon.union([a, b])
    assert polygon.contains(mp, 25, 5) and polygon.contains(mp, 5, 5)
    assert not polygon.contains(mp, 15, 5)
    assert polygon.bbox(mp) == (0, 0, 30, 10)


def test_concave_ring():
    # A "U": the notch between the arms is outside.
    u = [[0, 0], [9, 0], [9, 9], [6, 9], [6, 3], [3, 3], [3, 9], [0, 9]]
    mp = polygon.from_geojson({"type": "Polygon", "coordinates": [u]})
    assert polygon.contains(mp, 1, 8) and polygon.contains(mp, 8, 8) and polygon.contains(mp, 4.5, 1)
    assert not polygon.contains(mp, 4.5, 6)


def test_geojson_round_trip_closes_rings(tmp_path):
    mp = polygon.from_geojson({"type": "Polygon", "coordinates": [SQUARE[:-1]]})  # open ring accepted
    g = polygon.to_geojson(mp)
    assert g["coordinates"][0][0][0] == g["coordinates"][0][0][-1]
    path = tmp_path / "region.geojson"
    polygon.write_geojson(mp, path)
    feature = json.loads(path.read_text(encoding="utf-8"))
    assert feature["type"] == "Feature" and polygon.from_geojson(feature["geometry"]) == mp


@pytest.mark.parametrize(
    "geometry",
    [
        {"type": "Point", "coordinates": [0, 0]},
        {"type": "Polygon", "coordinates": [[[0, 0], [1, 1], [0, 0]]]},
        {"type": "MultiPolygon", "coordinates": []},
    ],
)
def test_bad_geometry_is_refused(geometry):
    with pytest.raises(InvalidInput):
        polygon.from_geojson(geometry)
