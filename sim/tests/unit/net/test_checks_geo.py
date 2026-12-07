"""Geo-referencing check on the committed fixtures (M3 R4.6, R5.2; D10; OQ-16; task 5)."""

import copy

from netfix import net, osm_coords

from simkit.net.checks import geo
from simkit.net.checks.graph import Graph, Junction


def test_clean_inverts_to_its_osm_nodes_within_tolerance():
    g = net("clean")
    r = geo.check(g, 1.0, 50, osm_coords("clean"))
    assert r.passed, r.measured
    assert r.measured["proj"].startswith("+proj=utm +zone=47")
    assert r.measured["sampled"] == r.measured["compared"] == r.measured["eligible"]  # fewer than 50 here
    assert r.measured["max_error_m"] < 1.0


def test_a_network_without_a_projection_fails():
    g = copy.copy(net("clean"))
    g.location = {**g.location, "projParameter": "!"}
    r = geo.check(g, 1.0, 50, osm_coords("clean"))
    assert not r.passed and r.measured["reason"] == "no UTM WGS84 projection"


def test_a_network_with_no_osm_node_junction_fails():
    g = copy.copy(net("clean"))
    g.junctions = {f"cluster_{k}": Junction(f"cluster_{k}", j.type, j.x, j.y) for k, j in g.junctions.items()}
    r = geo.check(g, 1.0, 50, osm_coords("clean"))
    assert not r.passed and r.measured["eligible"] == 0


def test_a_shifted_network_fails():
    g = copy.copy(net("clean"))
    g.junctions = {k: Junction(j.id, j.type, j.x + 5.0, j.y) for k, j in g.junctions.items()}
    r = geo.check(g, 1.0, 50, osm_coords("clean"))
    assert not r.passed and 4.0 < r.measured["max_error_m"] < 6.0


def test_a_junction_missing_from_the_extract_fails():
    g = net("clean")
    r = geo.check(g, 1.0, 50, lambda ids: {})
    assert not r.passed and r.measured["compared"] == 0


def test_sampling_is_seeded():
    g = Graph({}, {str(i): Junction(str(i), "priority", 0.0, 0.0) for i in range(1, 500)}, {}, True, {}, {}, {}, {})
    assert geo.sample(g, 50) == geo.sample(g, 50)
    assert len(geo.sample(g, 50)) == 50 and len(geo.sample(g, 600)) == 499
