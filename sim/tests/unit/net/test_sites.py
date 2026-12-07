"""Site files and gate resolution on the committed clean fixture (M3 R6.1-R6.4; design §6; task 7)."""

import re
from pathlib import Path

import pytest
from netfix import net, way_lonlat

from simkit.errors import InvalidInput
from simkit.models import GateApproach
from simkit.net.checks import geo
from simkit.net.checks.graph import lane_links
from simkit.net.sites import GateSpec, SiteSpec, load_site, resolve_gate

SITE_FILE = Path(__file__).resolve().parents[2] / "golden" / "net_build" / "sites" / "fixture-site.yaml"
NET = Path(__file__).resolve().parents[2] / "fixtures" / "net" / "clean.net.xml"


def resolve(**spec):
    g = net("clean")
    gs = GateSpec.model_validate({"id": "west.a1", "gate": "west", "osm_ways": ["1001", "1002"],
                                  "direction": "forward", "detector_length_m": 200, **spec})
    to_net = geo.lonlat_to_net(g)
    way_xy = {w: [(n, *to_net(lon, lat)) for n, lon, lat in pts] for w, pts in way_lonlat("clean", gs.osm_ways).items()}
    edges = {e.id for e in g.edges.values() if e.osm_ways & set(way_xy)}
    return g, resolve_gate(g, "fixture-site", gs, way_xy, lane_links(NET, edges))


def test_fixture_site_file_loads():
    site = load_site(SITE_FILE)
    assert site.site == "fixture-site" and site.gates[0].osm_ways == ["1001", "1002"]


def test_the_gate_resolves_to_a_kerb_lane_sequence_ending_at_the_gate():
    g, a = resolve()
    assert isinstance(a, GateApproach)
    assert len(a.lanes) == 2, "200 m is longer than way 1002, so the sequence spans two edges"
    assert all(lane.endswith("_0") for lane in a.lanes)  # the kerb lane (task 2 (d))
    last = g.edges[a.lanes[-1].rsplit("_", 1)[0]]
    assert last.to_node == "202", "the sequence ends at the gate node"
    assert a.end_pos == pytest.approx(g.lane_lengths[a.lanes[-1]], abs=0.01)
    covered = (g.lane_lengths[a.lanes[0]] - a.pos) + a.end_pos
    assert covered == pytest.approx(200, abs=0.02)


def test_lane_index_overrides_the_kerb_lane():
    _, a = resolve(lane_index=1)
    assert all(lane.endswith("_1") for lane in a.lanes)


def test_end_node_must_be_on_the_walk():
    with pytest.raises(InvalidInput, match="end_node 203 is not a junction where the walk ends"):
        resolve(end_node="203")
    _, a = resolve(end_node="202")  # the same gate, named explicitly
    assert a.lanes == resolve()[1].lanes


def test_a_gate_node_merged_away_stops_the_build():
    # Node 402 is a bend inside the one-way way 4001 (107 -> 402 -> 403), and --geometry.remove merged it away:
    # the network has no junction 402 (task 2 (f)). A gate placed there would move without a word.
    g = net("clean")
    assert "402" not in g.junctions
    with pytest.raises(InvalidInput, match="end_node 402 is not a junction where the walk ends"):
        resolve(osm_ways=["4001"], detector_length_m=30, end_node="402")


@pytest.mark.parametrize(
    ("spec", "message"),
    [
        ({"osm_ways": ["1001", "9999"]}, r"OSM ways \['9999'\] are not in the network"),
        ({"osm_ways": ["1001", "1003"]}, "do not form one continuous road"),
        ({"detector_length_m": 5000}, "shorter than detector_length_m"),
        ({"lane_index": 5}, "has no lane index 5"),
        ({"osm_ways": ["1101"], "direction": "forward", "detector_length_m": 50}, None),  # resolves: a control
    ],
)
def test_bad_approaches_fail_naming_site_and_approach(spec, message):
    if message is None:
        resolve(**spec)
        return
    with pytest.raises(InvalidInput) as exc:
        resolve(**spec)
    assert "site fixture-site, gate approach west.a1" in str(exc.value)
    assert re.search(message, str(exc.value))


def test_site_model_rules():
    with pytest.raises(ValueError, match="repeat"):
        SiteSpec.model_validate({"site": "s", "region": "r", "gates": [
            {"id": "a", "gate": "g", "osm_ways": ["1"], "direction": "forward", "detector_length_m": 10},
            {"id": "a", "gate": "g", "osm_ways": ["2"], "direction": "forward", "detector_length_m": 10}]})
    with pytest.raises(ValueError):
        GateSpec.model_validate({"id": "a", "gate": "g", "osm_ways": ["w1"], "direction": "forward",
                                 "detector_length_m": 10})
