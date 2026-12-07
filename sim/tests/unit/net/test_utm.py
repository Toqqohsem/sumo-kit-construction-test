"""Inverse UTM for the geo check (M3 D10; R4.6). Host-only, no SUMO, no pyproj.

Reference values: WGS84's quarter meridian is 10,001,965.729 m, and on the central meridian UTM's
northing is 0.9996 times the meridian distance. Points projected by netconvert itself (PROJ inside
SUMO 1.28.0) are checked in the golden test, where the clean fixture's junctions must invert to their
OSM node coordinates.
"""

import random

import pytest

from simkit.net import utm

Z47 = utm.Zone(47, south=False)


def test_quarter_meridian_is_wgs84s():
    assert utm.quarter_meridian() == pytest.approx(10001965.7293, abs=1e-3)


def test_central_meridian_identities():
    assert utm.to_lonlat(Z47, 500000.0, 0.0) == pytest.approx((99.0, 0.0), abs=1e-12)
    lon, lat = utm.to_lonlat(Z47, 500000.0, utm.K0 * utm.quarter_meridian())
    assert (lon, lat) == pytest.approx((99.0, 90.0), abs=1e-9)
    south = utm.Zone(47, south=True)
    assert utm.from_lonlat(south, 99.0, 0.0) == pytest.approx((500000.0, 10000000.0), abs=1e-6)


@pytest.mark.parametrize("zone", [Z47, utm.Zone(48, False), utm.Zone(48, True)])
def test_round_trip_within_a_zone_to_a_micrometre(zone):
    rnd = random.Random(7)
    lat_range = (-80.0, 0.0) if zone.south else (0.0, 84.0)
    for _ in range(2000):
        lon = zone.central_meridian + rnd.uniform(-3.5, 3.5)
        lat = rnd.uniform(*lat_range)
        e, n = utm.from_lonlat(zone, lon, lat)
        lon2, lat2 = utm.to_lonlat(zone, e, n)
        assert utm.distance_m(lon, lat, lon2, lat2) < 1e-6


def test_klang_valley_is_in_zone_47_with_eastings_near_its_edge():
    e, n = utm.from_lonlat(Z47, 101.6869, 3.1390)  # central Kuala Lumpur, about 2.7 degrees east of 99E
    assert 790000 < e < 810000 and 340000 < n < 355000


@pytest.mark.parametrize(
    ("proj", "zone"),
    [
        ("+proj=utm +zone=47 +ellps=WGS84 +datum=WGS84 +units=m +no_defs", utm.Zone(47, False)),
        ("+proj=utm +zone=48 +south +datum=WGS84 +units=m", utm.Zone(48, True)),
        ("!", None),
        ("", None),
        ("+proj=tmerc +ellps=WGS84", None),
        ("+proj=utm +zone=47 +ellps=GRS80", None),
        ("+proj=utm +zone=61 +ellps=WGS84", None),
        ("+proj=utm +zone=47 +ellps=WGS84 +units=ft", None),
    ],
)
def test_parse_proj(proj, zone):
    assert utm.parse_proj(proj) == zone


def test_distance_m():
    assert utm.distance_m(101.0, 3.0, 101.0, 3.0) == 0.0
    assert utm.distance_m(0.0, 0.0, 0.0, 1.0) == pytest.approx(111195, rel=1e-4)  # one degree on the mean sphere
