"""Helpers for M3's host tests: the committed network fixtures and their synthetic OSM sources, read in pure
Python so the tests run on the CI host without SUMO or osmium (M3 R9.1)."""

import functools
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

from simkit.net import polygon
from simkit.net.checks.graph import load

TESTS = Path(__file__).resolve().parents[2]
NET_FIXTURES = TESTS / "fixtures" / "net"
OSM_FIXTURES = TESTS / "golden" / "net_build" / "osm"
DISTRICT_WAY = "9001"  # the boundary way of "Fixture District" in every OSM fixture


def osm_xml(name: str) -> tuple[dict[str, tuple[float, float]], dict[str, list[str]]]:
    """({node id: (lon, lat)}, {way id: [node ids]}) of an OSM fixture."""
    root = ET.parse(OSM_FIXTURES / f"{name}.osm").getroot()
    nodes = {n.get("id"): (float(n.get("lon")), float(n.get("lat"))) for n in root.iter("node")}
    ways = {w.get("id"): [nd.get("ref") for nd in w.iter("nd")] for w in root.iter("way")}
    return nodes, ways


def district_polygon(name: str = "clean") -> polygon.MultiPolygon:
    nodes, ways = osm_xml(name)
    ring = [nodes[n] for n in ways[DISTRICT_WAY]]
    return polygon.from_geojson({"type": "Polygon", "coordinates": [ring]})


def osm_coords(name: str):
    nodes, _ = osm_xml(name)
    return lambda ids: {i: nodes[i] for i in ids if i in nodes}


def way_lonlat(name: str, way_ids) -> dict[str, list[tuple[str, float, float]]]:
    nodes, ways = osm_xml(name)
    return {w: [(n, *nodes[n]) for n in ways[w]] for w in way_ids if w in ways}


@functools.cache
def _net(name: str):
    return load(NET_FIXTURES / f"{name}.net.xml")


def net(name: str):
    """The committed network fixture as a Graph (built in the image by M3 task 3)."""
    if not (NET_FIXTURES / f"{name}.net.xml").exists():  # committed in task 3: missing is a failure, not a skip
        pytest.fail(f"sim/tests/fixtures/net/{name}.net.xml is missing: build it with check_net_fixtures.py --write")
    return _net(name)


# A small network written by hand in the form netconvert writes, with invented ids and coordinates. It is not
# built by netconvert (the fixtures in sim/tests/fixtures/net/ are). It holds what those lack: ways whose pieces
# join the same two junctions without being each other's reverse. Three separate pieces of road:
#   way 40  a one-way ring cut in two pieces, 401 -> 402 -> 401;
#   way 45  a plain two-way road 451 - 452 - 453, bent between 451 and 452, straight (no `shape`) after 452;
#   way 50  a one-way way that leaves junction 501, comes back to it round a loop and ends at the gate 503.
# Every lane has its own `shape`: the edge's points moved 1.60 m to one side, and to the other side for the
# opposite direction, as netconvert draws a lane beside the edge's line. A lane's shape is never the edge's.
# A tag too long for a line is wrapped inside the tag. netconvert does not do that; a parser reads both the same.
HAND_NET = """\
<?xml version="1.0" encoding="UTF-8"?>

<net version="1.20" junctionCornerDetail="5" lefthand="true" limitTurnSpeed="5.50">

    <location netOffset="0.00,0.00" convBoundary="0.00,-30.00,200.00,230.00"
              origBoundary="0.00,-30.00,200.00,230.00" projParameter="!"/>

    <edge id="-45#0" from="452" to="451" priority="12" type="highway.primary"
          shape="100.00,100.00 40.00,130.00 0.00,100.00">
        <lane id="-45#0_0" index="0" speed="27.78" length="117.08" shape="100.00,98.40 40.00,128.40 0.00,98.40">
            <param key="origId" value="45"/>
        </lane>
    </edge>
    <edge id="-45#1" from="453" to="452" priority="12" type="highway.primary">
        <lane id="-45#1_0" index="0" speed="27.78" length="111.80" shape="200.00,148.40 100.00,98.40">
            <param key="origId" value="45"/>
        </lane>
    </edge>
    <edge id="40#0" from="401" to="402" priority="12" type="highway.primary"
          shape="0.00,0.00 50.00,30.00 100.00,0.00">
        <lane id="40#0_0" index="0" speed="27.78" length="116.62" shape="0.00,1.60 50.00,31.60 100.00,1.60">
            <param key="origId" value="40"/>
        </lane>
    </edge>
    <edge id="40#1" from="402" to="401" priority="12" type="highway.primary"
          shape="100.00,0.00 50.00,-30.00 0.00,0.00">
        <lane id="40#1_0" index="0" speed="27.78" length="116.62" shape="100.00,-1.60 50.00,-31.60 0.00,-1.60">
            <param key="origId" value="40"/>
        </lane>
    </edge>
    <edge id="45#0" from="451" to="452" priority="12" type="highway.primary"
          shape="0.00,100.00 40.00,130.00 100.00,100.00">
        <lane id="45#0_0" index="0" speed="27.78" length="117.08" shape="0.00,101.60 40.00,131.60 100.00,101.60">
            <param key="origId" value="45"/>
        </lane>
    </edge>
    <edge id="45#1" from="452" to="453" priority="12" type="highway.primary">
        <lane id="45#1_0" index="0" speed="27.78" length="111.80" shape="100.00,101.60 200.00,151.60">
            <param key="origId" value="45"/>
        </lane>
    </edge>
    <edge id="50#0" from="501" to="502" priority="12" type="highway.primary"
          shape="100.00,200.00 150.00,230.00 200.00,200.00">
        <lane id="50#0_0" index="0" speed="27.78" length="116.62" shape="100.00,201.60 150.00,231.60 200.00,201.60">
            <param key="origId" value="50"/>
        </lane>
    </edge>
    <edge id="50#1" from="502" to="501" priority="12" type="highway.primary"
          shape="200.00,200.00 150.00,170.00 100.00,200.00">
        <lane id="50#1_0" index="0" speed="27.78" length="116.62" shape="200.00,198.40 150.00,168.40 100.00,198.40">
            <param key="origId" value="50"/>
        </lane>
    </edge>
    <edge id="50#2" from="501" to="503" priority="12" type="highway.primary">
        <lane id="50#2_0" index="0" speed="27.78" length="100.00" shape="100.00,198.40 0.00,198.40">
            <param key="origId" value="50"/>
        </lane>
    </edge>

    <junction id="401" type="priority" x="0.00" y="0.00" incLanes="40#1_0" intLanes=""
              shape="0.00,1.60 0.00,-1.60"/>
    <junction id="402" type="priority" x="100.00" y="0.00" incLanes="40#0_0" intLanes=""
              shape="100.00,1.60 100.00,-1.60"/>
    <junction id="451" type="priority" x="0.00" y="100.00" incLanes="-45#0_0" intLanes=""
              shape="0.00,101.60 0.00,98.40"/>
    <junction id="452" type="priority" x="100.00" y="100.00" incLanes="-45#1_0 45#0_0" intLanes=""
              shape="100.00,101.60 100.00,98.40"/>
    <junction id="453" type="priority" x="200.00" y="150.00" incLanes="45#1_0" intLanes=""
              shape="200.00,151.60 200.00,148.40"/>
    <junction id="501" type="priority" x="100.00" y="200.00" incLanes="50#1_0" intLanes=""
              shape="100.00,201.60 100.00,198.40"/>
    <junction id="502" type="priority" x="200.00" y="200.00" incLanes="50#0_0" intLanes=""
              shape="200.00,201.60 200.00,198.40"/>
    <junction id="503" type="dead_end" x="0.00" y="200.00" incLanes="50#2_0" intLanes=""
              shape="0.00,201.60 0.00,198.40"/>

    <connection from="-45#0" to="45#0" fromLane="0" toLane="0" dir="T" state="M"/>
    <connection from="-45#1" to="-45#0" fromLane="0" toLane="0" dir="s" state="M"/>
    <connection from="40#0" to="40#1" fromLane="0" toLane="0" dir="s" state="M"/>
    <connection from="40#1" to="40#0" fromLane="0" toLane="0" dir="s" state="M"/>
    <connection from="45#0" to="45#1" fromLane="0" toLane="0" dir="s" state="M"/>
    <connection from="45#1" to="-45#1" fromLane="0" toLane="0" dir="T" state="M"/>
    <connection from="50#0" to="50#1" fromLane="0" toLane="0" dir="s" state="M"/>
    <connection from="50#1" to="50#0" fromLane="0" toLane="0" dir="s" state="M"/>
    <connection from="50#1" to="50#2" fromLane="0" toLane="0" dir="s" state="M"/>

</net>
"""

# The nodes of way 50 in its node order, as (node id, x, y) in network coordinates, for the gate walk. Nodes 511
# and 512 are bends of the loop, not junctions, and node 501 comes twice.
HAND_WAY_50 = [("501", 100.0, 200.0), ("511", 150.0, 230.0), ("502", 200.0, 200.0), ("512", 150.0, 170.0),
               ("501", 100.0, 200.0), ("503", 0.0, 200.0)]


def hand_net(tmp_path: Path) -> Path:
    """HAND_NET written to `tmp_path` (LF, UTF-8), for the tests that go through the loader."""
    path = tmp_path / "hand.net.xml"
    path.write_text(HAND_NET, encoding="utf-8", newline="\n")
    return path
