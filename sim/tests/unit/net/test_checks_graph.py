"""Edge graph, islands, connections and dead ends on the committed fixtures (M3 R4.2-R4.4, R4.7; task 4).

Each broken fixture is the clean one plus one defect, and must fail exactly its own check (R9.2).
"""

import hashlib

import pytest
from netfix import NET_FIXTURES, district_polygon, net

from simkit.net import polygon
from simkit.net.checks import connections, geo, islands
from simkit.net.checks.graph import Edge, Graph, Junction, way_ids
from simkit.net.checks.report import LIST_CAP, CheckResult

MAIN = ["motorway", "motorway_link", "trunk", "trunk_link", "primary", "primary_link", "secondary",
        "secondary_link", "tertiary", "tertiary_link"]


def run_three(g) -> dict[str, CheckResult]:
    mp = district_polygon()
    to_lonlat = geo.net_to_lonlat(g)
    assert to_lonlat is not None

    def inside(x, y):
        return polygon.contains(mp, *to_lonlat(x, y))

    return {
        "islands": islands.check(g, MAIN, 0.0, inside),
        "connections": connections.check_connections(g),
        "dead_ends": connections.check_dead_ends(g, MAIN, "main", inside),
    }


def test_way_ids_parse_origid_forms():
    assert way_ids("1001 1002") == {"1001", "1002"}
    assert way_ids("-1001") == {"1001"}
    assert way_ids("1102#1") == {"1102"}
    assert way_ids("") == set()


def test_the_graph_reads_the_network_without_internal_edges():
    g = net("clean")
    assert g.lefthand
    assert g.edges and not any(e.startswith(":") for e in g.edges)
    assert all(e.osm_ways for e in g.edges.values()), "every edge carries its OSM way ids (--output.original-names)"
    assert "1006" not in {w for e in g.edges.values() for w in e.osm_ways}, "the way outside the district is clipped"
    assert g.junctions["203"].type == "traffic_light"


@pytest.mark.parametrize(
    ("fixture", "failing"),
    [("clean", set()), ("island", {"islands"}), ("dead_end", {"dead_ends"}), ("no_connection", {"connections"}),
     ("stuck", set())],  # stuck fails only the test run, which needs SUMO (golden test)
)
def test_each_fixture_fails_exactly_its_check(fixture, failing):
    results = run_three(net(fixture))
    assert {name for name, r in results.items() if not r.passed} == failing


def test_island_offender_names_its_osm_ways():
    r = run_three(net("island"))["islands"]
    assert r.measured["islands_with_main_roads"] == 1
    assert r.offenders[0]["osm_ways"] == ["5001", "5002"]


def test_dead_ends_outside_the_district_are_exempt_and_counted():
    r = run_three(net("clean"))["dead_ends"]
    assert r.passed
    assert r.measured["outside_polygon"] >= 2  # both ends of road A, where the clip cut it (D3)
    assert r.measured["main_inside"] == 0
    kinds = {item["kind"] for item in r.listed}
    assert "other_inside" in kinds  # the site's service road ends at the site: listed, not failed


def test_the_dead_end_offender_is_the_spur():
    r = run_three(net("dead_end"))["dead_ends"]
    assert r.measured["main_inside"] == 1
    assert r.offenders[0]["osm_ways"] == ["6001"]


def test_the_connection_offender_is_the_restricted_street():
    r = run_three(net("no_connection"))["connections"]
    assert [o["osm_ways"] for o in r.offenders] == [["7001"]]


def _graph(edges: list[tuple[str, str, str, str, set[str]]]) -> Graph:
    """(id, from, to, OSM way, connection targets) -> a Graph, for topology cases the fixtures lack."""
    es = {i: Edge(i, a, b, "highway.primary", 100.0, [f"{i}_0"], {w}, set(out)) for i, a, b, w, out in edges}
    js = {n: Junction(n, "priority", 0.0, 0.0) for _, a, b, _, _ in edges for n in (a, b)}
    out_edges, in_edges = {}, {}
    for e in es.values():
        out_edges.setdefault(e.from_node, []).append(e.id)
        in_edges.setdefault(e.to_node, []).append(e.id)
    return Graph(es, js, {}, True, out_edges, in_edges, {}, {})


def test_a_dual_carriageway_end_passes_on_its_turnaround():
    # Two-way way 11 (5-6), then one-way carriageways 12 (6->7) and 13 (7->6) meeting at node 7. netconvert's
    # only link from 12 is onto 13, written as a turnaround (dir "T"): that is a way on, not a dead end.
    g = _graph([("11", "5", "6", "11", {"12"}), ("-11", "6", "5", "11", set()), ("12", "6", "7", "12", {"13"}),
                ("13", "7", "6", "13", {"-11"})])
    assert connections.check_connections(g).passed
    assert g.successors(g.edges["12"]) == ["13"]


def test_a_turnaround_onto_its_own_reverse_is_no_way_on():
    # Edge 11 may only turn back onto -11, while edge 12 leaves its end junction: a junction it cannot pass.
    g = _graph([("11", "5", "6", "11", {"-11"}), ("-11", "6", "5", "11", set()), ("12", "6", "7", "12", set())])
    r = connections.check_connections(g)
    assert not r.passed and [o["edge"] for o in r.offenders] == ["11"]


def test_scope_all_fails_other_two_way_dead_ends():
    g = net("clean")
    to_lonlat = geo.net_to_lonlat(g)
    mp = district_polygon()
    r = connections.check_dead_ends(g, MAIN, "all", lambda x, y: polygon.contains(mp, *to_lonlat(x, y)))
    assert not r.passed and r.offenders[0]["osm_ways"] == ["3001"]


def test_lists_are_capped_but_counts_are_not():
    r = CheckResult("x", False, offenders=[{"n": i} for i in range(LIST_CAP + 7)])
    assert len(r.as_dict()["offenders"]) == LIST_CAP


def test_checks_never_modify_the_network():
    path = NET_FIXTURES / "clean.net.xml"
    before = hashlib.sha256(path.read_bytes()).hexdigest()
    run_three(net("clean"))
    assert hashlib.sha256(path.read_bytes()).hexdigest() == before  # R4.7
