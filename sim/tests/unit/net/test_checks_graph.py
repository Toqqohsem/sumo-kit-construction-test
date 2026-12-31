"""Edge graph, islands, connections and dead ends on the committed fixtures (M3 R4.2-R4.4, R4.7; task 4).

Each broken fixture is the clean one plus one defect, and must fail exactly its own check (R9.2).
"""

import hashlib
from typing import NamedTuple

import pytest
from netfix import NET_FIXTURES, district_polygon, hand_net, net

from simkit.net import polygon
from simkit.net.checks import connections, geo, islands
from simkit.net.checks.graph import Edge, Graph, Junction, load, way_ids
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


def _graph(edges: list[tuple[str, str, str, str, set[str]]], shapes: dict[str, str] | None = None,
           xy: dict[str, tuple[float, float]] | None = None) -> Graph:
    """(id, from, to, OSM way, connection targets) -> a Graph, for topology cases the fixtures lack."""
    # `shapes` gives an edge its `shape` attribute as netconvert writes it (edge id -> "x,y x,y ..."); `xy` gives
    # a junction its position (junction id -> (x, y)). A junction not named lies at (0.0, 0.0).
    es = {i: Edge(i, a, b, "highway.primary", 100.0, [f"{i}_0"], {w}, set(out)) for i, a, b, w, out in edges}
    for i, s in (shapes or {}).items():
        es[i].shape = s  # set after the edge is built, so that this helper also builds on an Edge with no such field
    js = {n: Junction(n, "priority", *(xy or {}).get(n, (0.0, 0.0))) for _, a, b, _, _ in edges for n in (a, b)}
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


# The reverse of an edge is the same piece of road driven the other way. Where a way closes on itself or passes a
# junction twice, netconvert cuts it into pieces that join the same two junctions, and only the points an edge
# is drawn over tell its reverse from another piece of its way. The cases below are invented. Their ids follow
# netconvert's naming: the pieces of way 20 are 20#0 and 20#1, their opposites -20#0 and -20#1.


class _Case(NamedTuple):
    edges: list[tuple[str, str, str, str, set[str]]]  # as _graph takes them, in the order of the file
    shapes: dict[str, str]
    xy: dict[str, tuple[float, float]]
    reverse: dict[str, str | None]  # the reverse of every edge
    successors: dict[str, list[str]]  # the successors of every edge, sorted


# A two-way way (20) that closes on itself, with two junctions on it: four edges between the same two junctions.
# Each edge connects to the next piece of the ring only, as netconvert writes it there: no turnaround.
RING = _Case(
    edges=[("20#0", "P", "Q", "20", {"20#1"}), ("20#1", "Q", "P", "20", {"20#0"}),
           ("-20#0", "Q", "P", "20", {"-20#1"}), ("-20#1", "P", "Q", "20", {"-20#0"})],
    shapes={"20#0": "0.00,0.00 50.00,40.00 100.00,0.00", "20#1": "100.00,0.00 50.00,-40.00 0.00,0.00",
            "-20#0": "100.00,0.00 50.00,40.00 0.00,0.00", "-20#1": "0.00,0.00 50.00,-40.00 100.00,0.00"},
    xy={"P": (0.0, 0.0), "Q": (100.0, 0.0)},
    reverse={"20#0": "-20#0", "-20#0": "20#0", "20#1": "-20#1", "-20#1": "20#1"},
    successors={"20#0": ["20#1"], "20#1": ["20#0"], "-20#0": ["-20#1"], "-20#1": ["-20#0"]},
)

# A two-way way (30) that holds junction J twice: a stem S - J, then a loop from J through M back to J.
STEM_AND_LOOP = _Case(
    edges=[("30#0", "S", "J", "30", {"30#1", "-30#2"}), ("30#1", "J", "M", "30", {"30#2"}),
           ("30#2", "M", "J", "30", {"-30#0"}), ("-30#0", "J", "S", "30", {"30#0"}),
           ("-30#1", "M", "J", "30", {"-30#0"}), ("-30#2", "J", "M", "30", {"-30#1"})],
    shapes={"30#1": "100.00,0.00 150.00,50.00 200.00,0.00", "30#2": "200.00,0.00 150.00,-50.00 100.00,0.00",
            "-30#1": "200.00,0.00 150.00,50.00 100.00,0.00", "-30#2": "100.00,0.00 150.00,-50.00 200.00,0.00"},
    xy={"S": (0.0, 0.0), "J": (100.0, 0.0), "M": (200.0, 0.0)},
    reverse={"30#0": "-30#0", "-30#0": "30#0", "30#1": "-30#1", "-30#1": "30#1", "30#2": "-30#2", "-30#2": "30#2"},
    successors={"30#0": ["-30#2", "30#1"], "30#1": ["30#2"], "30#2": ["-30#0", "30#1"], "-30#0": [],
                "-30#1": ["-30#0", "-30#2"], "-30#2": ["-30#1"]},
)

# A one-way way (40) cut in two pieces, the second running back to the junction where the first starts.
ONE_WAY_RING = _Case(
    edges=[("40#0", "A", "M", "40", {"40#1"}), ("40#1", "M", "A", "40", {"40#0"})],
    shapes={"40#0": "0.00,0.00 50.00,30.00 100.00,0.00", "40#1": "100.00,0.00 50.00,-30.00 0.00,0.00"},
    xy={"A": (0.0, 0.0), "M": (100.0, 0.0)},
    reverse={"40#0": None, "40#1": None},
    successors={"40#0": ["40#1"], "40#1": ["40#0"]},
)

# A plain two-way road over three ways: 5 with a bend, 6 straight (no shape), 7 with a bend. 7#0 and -7#1 are a
# joined pair: netconvert joined two pieces and each direction kept the id of its own first piece, so the ids are
# not each other's with a "-" in front. They are each other's reverse all the same.
PLAIN_ROAD = _Case(
    edges=[("5", "X", "Y", "5", {"6"}), ("-5", "Y", "X", "5", {"5"}), ("6", "Y", "Z", "6", {"7#0"}),
           ("-6", "Z", "Y", "6", {"-5"}), ("7#0", "Z", "W", "7", {"-7#1"}), ("-7#1", "W", "Z", "7", {"-6"})],
    shapes={"5": "0.00,0.00 40.00,30.00 100.00,0.00", "-5": "100.00,0.00 40.00,30.00 0.00,0.00",
            "7#0": "200.00,50.00 250.00,80.00 300.00,50.00", "-7#1": "300.00,50.00 250.00,80.00 200.00,50.00"},
    xy={"X": (0.0, 0.0), "Y": (100.0, 0.0), "Z": (200.0, 50.0), "W": (300.0, 50.0)},
    reverse={"5": "-5", "-5": "5", "6": "-6", "-6": "6", "7#0": "-7#1", "-7#1": "7#0"},
    successors={"5": ["6"], "-5": [], "6": ["7#0"], "-6": ["-5"], "7#0": [], "-7#1": ["-6"]},
)

# No answer may depend on the order of the edges in the file: every case runs as written and the other way round.
both_orders = pytest.mark.parametrize("flip", [False, True], ids=["file-order", "reversed"])
ring_cases = pytest.mark.parametrize("case", [RING, STEM_AND_LOOP, ONE_WAY_RING],
                                     ids=["ring", "stem-and-loop", "one-way-ring"])


def _ordered(edges: list, flip: bool) -> list:
    return edges[::-1] if flip else edges


def _build(case: _Case, flip: bool) -> Graph:
    return _graph(_ordered(case.edges, flip), case.shapes, case.xy)


def _reverses(g: Graph) -> dict[str, str | None]:
    """The reverse of every edge, by id."""
    found = ((e.id, g.reverse_of(e)) for e in g.edges.values())
    return {i: None if r is None else r.id for i, r in found}


def _successors(g: Graph) -> dict[str, list[str]]:
    """The successors of every edge, sorted."""
    return {e.id: sorted(g.successors(e)) for e in g.edges.values()}


def _anywhere(x: float, y: float) -> bool:
    """Every junction is inside the region."""
    return True


@both_orders
@ring_cases
def test_the_reverse_is_the_same_piece_driven_the_other_way(case, flip):
    # Not another piece of the same way between the same two junctions, whichever comes first in the file; and a
    # one-way ring has no reverse at all.
    assert _reverses(_build(case, flip)) == case.reverse


@both_orders
@ring_cases
def test_successors_leave_out_only_the_true_reverse(case, flip):
    assert _successors(_build(case, flip)) == case.successors


@both_orders
@pytest.mark.parametrize("case", [RING, STEM_AND_LOOP], ids=["ring", "stem-and-loop"])
def test_connections_pass_where_each_piece_of_a_ring_leads_to_the_next(case, flip):
    # The next piece is a way on, and the edge connects to it. Taken for the reverse, it would leave the true
    # reverse as the only way on, and the edge has no connection to that.
    r = connections.check_connections(_build(case, flip))
    assert [o["edge"] for o in r.offenders] == []
    assert r.passed


@both_orders
def test_a_ring_edge_that_can_only_turn_back_is_flagged(flip):
    # 20#0 and -20#0 may each only turn back onto the other, its true reverse, while the other piece of the ring
    # leaves the junction: two junctions that cannot be passed. Whoever takes the other piece for the reverse lets
    # one of the two pass, which one depending on the file's order, and flags an edge that does lead on.
    turn_back = {"20#0": {"-20#0"}, "-20#0": {"20#0"}}
    edges = [(i, a, b, w, turn_back.get(i, out)) for i, a, b, w, out in RING.edges]
    r = connections.check_connections(_graph(_ordered(edges, flip), RING.shapes, RING.xy))
    assert [o["edge"] for o in r.offenders] == ["-20#0", "20#0"]
    assert not r.passed


@both_orders
def test_a_one_way_ring_is_no_two_way_dead_end(flip):
    # Each piece leads on to the other, so the ring has no dead end, two-way or one-way. This one test stands for
    # both places where the dead-end check asks for the reverse, the successors and `two_way`. Once an edge has
    # no successors, `two_way` is true exactly when some edge leaves its end junction, whatever the rule for the
    # reverse: no network makes the old answer and the new one differ at `two_way` alone.
    r = connections.check_dead_ends(_build(ONE_WAY_RING, flip), MAIN, "main", _anywhere)
    assert [o["edge"] for o in r.offenders] == []
    assert r.listed == []
    assert r.measured["main_inside"] == 0
    assert r.passed


@both_orders
def test_the_stem_of_a_loop_still_ends_in_a_two_way_dead_end(flip):
    # The loop does not hide the stem's far end: -30#0 can only turn back onto 30#0.
    r = connections.check_dead_ends(_build(STEM_AND_LOOP, flip), MAIN, "main", _anywhere)
    assert [o["edge"] for o in r.offenders] == ["-30#0"]
    assert r.measured["main_inside"] == 1
    assert not r.passed


@both_orders
def test_a_plain_two_way_road_keeps_its_answers(flip):
    g = _build(PLAIN_ROAD, flip)
    assert _reverses(g) == PLAIN_ROAD.reverse
    assert _successors(g) == PLAIN_ROAD.successors


@both_orders
def test_of_two_edges_over_the_same_points_the_negated_id_is_the_reverse(flip):
    # Way 60 runs out and back over the same nodes. For each edge, two edges run back over its two points and
    # share its way: the one whose id is its own with the "-" added or removed is its reverse.
    edges = [("60#0", "A", "B", "60", set()), ("60#1", "B", "A", "60", set()), ("-60#0", "B", "A", "60", set()),
             ("-60#1", "A", "B", "60", set())]
    g = _graph(_ordered(edges, flip), xy={"A": (0.0, 0.0), "B": (100.0, 0.0)})
    assert _reverses(g) == {"60#0": "-60#0", "-60#0": "60#0", "60#1": "-60#1", "-60#1": "60#1"}


@both_orders
def test_without_a_negated_id_the_first_by_id_is_the_reverse(flip):
    # Two edges each way over the same two points, and no id is another's with a "-" in front: the first by id is
    # taken. The answer need not answer back here (70#3 takes 70#1, which takes 70#0). The order by id only makes
    # the answer the same whatever the order of the file.
    edges = [("70#0", "A", "B", "70", set()), ("70#3", "A", "B", "70", set()), ("70#2", "B", "A", "70", set()),
             ("70#1", "B", "A", "70", set())]
    g = _graph(_ordered(edges, flip), xy={"A": (0.0, 0.0), "B": (100.0, 0.0)})
    assert _reverses(g) == {"70#0": "70#1", "70#3": "70#1", "70#1": "70#0", "70#2": "70#0"}


@pytest.mark.parametrize("shape", [None, ""], ids=["no-shape", "empty-shape"])
def test_an_edge_without_a_shape_runs_straight_between_its_junctions(shape):
    # Edge 80 has no points of its own, and -80 names the straight line back, written as netconvert writes
    # numbers: "100.00,0.00" is the junction at (100.0, 0.0).
    shapes = {"-80": "100.00,0.00 0.00,0.00"}
    if shape is not None:
        shapes["80"] = shape
    g = _graph([("80", "A", "B", "80", set()), ("-80", "B", "A", "80", set())], shapes,
               {"A": (0.0, 0.0), "B": (100.0, 0.0)})
    assert _reverses(g) == {"80": "-80", "-80": "80"}


def test_a_detour_back_is_not_the_reverse_of_a_straight_edge():
    # Same two junctions, same way, but -80 runs back through a point that the straight edge 80 does not pass.
    g = _graph([("80", "A", "B", "80", set()), ("-80", "B", "A", "80", set())],
               {"-80": "100.00,0.00 50.00,20.00 0.00,0.00"}, {"A": (0.0, 0.0), "B": (100.0, 0.0)})
    assert _reverses(g) == {"80": None, "-80": None}


def test_an_edge_is_never_its_own_reverse():
    # A lone edge that ends where it starts, drawn over points that read the same backwards.
    g = _graph([("90", "J", "J", "90", set())], {"90": "0.00,0.00 10.00,10.00 0.00,0.00"})
    assert _reverses(g) == {"90": None}


@both_orders
def test_two_edges_round_one_loop_are_each_others_reverse_not_their_own(flip):
    # Both start and end at the one junction, so each edge is itself among the edges that run back from its end
    # to its start. Its reverse is the other one, drawn over its points in reverse order.
    edges = [("90", "J", "J", "90", set()), ("-90", "J", "J", "90", set())]
    shapes = {"90": "0.00,0.00 10.00,10.00 20.00,0.00 0.00,0.00", "-90": "0.00,0.00 20.00,0.00 10.00,10.00 0.00,0.00"}
    assert _reverses(_graph(_ordered(edges, flip), shapes)) == {"90": "-90", "-90": "90"}


def test_the_loader_keeps_what_the_reverse_needs(tmp_path):
    # The hand-written network through the loader. A loader that did not keep an edge's `shape` would draw both
    # pieces of the ring 40 (and 50#0 and 50#1) straight between their junctions and take them for each other's
    # reverse; no id there is another's with a "-" in front, so the choice by id could not put that right. One
    # that took the lane's shape for the edge's would part 45#1 from -45#1, which have no `shape` of their own.
    g = load(hand_net(tmp_path))
    assert _reverses(g) == {"40#0": None, "40#1": None, "45#0": "-45#0", "-45#0": "45#0", "45#1": "-45#1",
                            "-45#1": "45#1", "50#0": None, "50#1": None, "50#2": None}
    assert _successors(g) == {"40#0": ["40#1"], "40#1": ["40#0"], "45#0": ["45#1"], "-45#0": [], "45#1": [],
                              "-45#1": ["-45#0"], "50#0": ["50#1"], "50#1": ["50#0", "50#2"], "50#2": []}
    assert connections.check_connections(g).passed
    r = connections.check_dead_ends(g, MAIN, "main", _anywhere)
    assert [o["edge"] for o in r.offenders] == ["-45#0", "45#1"]  # the two ends of the two-way road 45
    assert r.measured == {"main_inside": 2, "main_one_way_inside": 1, "other_inside": 0, "outside_polygon": 0}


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
