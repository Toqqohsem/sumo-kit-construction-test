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
