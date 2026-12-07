"""Write M3's synthetic OSM fixtures (M3 task 2; design §2). Run: python sim/tools/make_net_fixtures.py

Everything here is synthetic: invented ids, names and roads, placed near Kuala Lumpur only so the UTM zone
(47N) matches the real build. No fixture is a real place. Each broken fixture is `clean` plus exactly the
one defect its name says, so each must fail exactly one check (R9.2):

  clean          a 1.1 km square district; a ring road (tertiary), a two-way primary crossing it east-west,
                 a two-way secondary crossing it north-south, a signal where they meet, a one-way residential
                 street, a site's service road, and a primary way wholly outside the district (clipped away)
  island         + a two-way primary loop connected to nothing                       -> fails islands
  dead_end       + a two-way secondary spur that ends inside the district            -> fails dead ends
  no_connection  + a two-way residential street whose two turn restrictions leave its
                   southbound edge only the turnaround at its end                    -> fails connections
  stuck          + a primary way tagged maxspeed=0.2 (a mis-tagged speed): vehicles
                   crawl below 0.1 m/s, count as waiting, and teleport               -> fails the test run
"""

import sys
from pathlib import Path
from xml.sax.saxutils import quoteattr

OUT = Path(__file__).resolve().parents[1] / "tests" / "golden" / "net_build" / "osm"
STAMP = 'version="1" timestamp="2026-12-01T00:00:00Z"'

# node id -> (lon, lat). 9xxxxx: district boundary; 1xx ring; 2xx main road A; 3xx site; 4xx one-way street.
NODES = {
    900001: (101.700, 3.100), 900002: (101.710, 3.100), 900003: (101.710, 3.110), 900004: (101.700, 3.110),
    101: (101.702, 3.102), 102: (101.705, 3.102), 103: (101.708, 3.102), 104: (101.708, 3.105),
    105: (101.708, 3.108), 106: (101.705, 3.108), 107: (101.703, 3.108), 108: (101.702, 3.108),
    109: (101.702, 3.105),
    201: (101.695, 3.105), 202: (101.7035, 3.105), 203: (101.705, 3.105), 204: (101.715, 3.105),
    205: (101.720, 3.105),
    301: (101.7035, 3.1035),
    402: (101.703, 3.106), 403: (101.705, 3.106),
}

# way id -> (node ids, tags)
WAYS = {
    9001: ([900001, 900002, 900003, 900004, 900001], {"boundary": "administrative", "admin_level": "6"}),
    # ring road, two-way, one lane each way
    2001: ([101, 102, 103], {"highway": "tertiary", "lanes": "2", "name": "Fixture Ring South"}),
    2002: ([103, 104, 105], {"highway": "tertiary", "lanes": "2", "name": "Fixture Ring East"}),
    2003: ([105, 106, 107, 108], {"highway": "tertiary", "lanes": "2", "name": "Fixture Ring North"}),
    2004: ([108, 109, 101], {"highway": "tertiary", "lanes": "2", "name": "Fixture Ring West"}),
    # main road A, two-way primary, two lanes each way; 1001-1002 are the site's gate approach (eastbound)
    1001: ([201, 109], {"highway": "primary", "lanes": "4", "maxspeed": "60", "name": "Fixture Road A"}),
    1002: ([109, 202], {"highway": "primary", "lanes": "4", "maxspeed": "60", "name": "Fixture Road A"}),
    1003: ([202, 203], {"highway": "primary", "lanes": "4", "maxspeed": "60", "name": "Fixture Road A"}),
    1004: ([203, 104], {"highway": "primary", "lanes": "4", "maxspeed": "60", "name": "Fixture Road A"}),
    1005: ([104, 204], {"highway": "primary", "lanes": "4", "maxspeed": "60", "name": "Fixture Road A"}),
    1006: ([204, 205], {"highway": "primary", "lanes": "4", "maxspeed": "60", "name": "Fixture Road A"}),  # outside
    # main road B, two-way secondary
    1101: ([102, 203], {"highway": "secondary", "lanes": "2", "name": "Fixture Road B"}),
    1102: ([203, 403, 106], {"highway": "secondary", "lanes": "2", "name": "Fixture Road B"}),
    # one-way residential street
    4001: ([107, 402, 403], {"highway": "residential", "oneway": "yes", "name": "Fixture Lane"}),
    # the site's service road: leaves road A at the gate node 202 and ends at the site
    3001: ([202, 301], {"highway": "service", "name": "Fixture Site Access"}),
}
NODE_TAGS = {203: {"highway": "traffic_signals"}}
RELATIONS = {
    90001: (
        [("way", 9001, "outer")],
        {"type": "boundary", "boundary": "administrative", "admin_level": "6", "name": "Fixture District"},
    ),
}


def island(nodes, ways, node_tags, relations):
    nodes.update({501: (101.7065, 3.1065), 502: (101.7075, 3.1065), 503: (101.7075, 3.1075), 504: (101.7065, 3.1075)})
    ways[5001] = ([501, 502, 503], {"highway": "primary", "lanes": "2", "name": "Fixture Island Loop"})
    ways[5002] = ([503, 504, 501], {"highway": "primary", "lanes": "2", "name": "Fixture Island Loop"})


def dead_end(nodes, ways, node_tags, relations):
    nodes[601] = (101.7065, 3.1035)
    ways[6001] = ([102, 601], {"highway": "secondary", "lanes": "2", "name": "Fixture Spur"})


def no_connection(nodes, ways, node_tags, relations):
    # A street from road A (new node 702) south to the ring (new node 703). The ring's south way is
    # split at 703 so each restriction's "to" way starts there, as OSM requires.
    nodes.update({702: (101.7065, 3.105), 703: (101.7065, 3.102)})
    ways[1004] = ([203, 702, 104], ways[1004][1])
    ways[2001] = ([101, 102, 703], ways[2001][1])
    ways[2005] = ([703, 103], dict(ways[2001][1]))
    # Two-way, so the southbound edge keeps netconvert's turnaround: the check must not count a U-turn as a
    # way on (R4.3). The restrictions apply from 7001 into the via node 703, so southbound only.
    ways[7001] = ([702, 703], {"highway": "residential", "name": "Fixture Closed Lane"})
    relations[70001] = ([("way", 7001, "from"), ("node", 703, "via"), ("way", 2001, "to")],
                        {"type": "restriction", "restriction": "no_right_turn"})
    relations[70002] = ([("way", 7001, "from"), ("node", 703, "via"), ("way", 2005, "to")],
                        {"type": "restriction", "restriction": "no_left_turn"})


def stuck(nodes, ways, node_tags, relations):
    ids, tags = ways[1005]
    ways[1005] = (ids, {**tags, "maxspeed": "0.2"})


VARIANTS = {"clean": None, "island": island, "dead_end": dead_end, "no_connection": no_connection, "stuck": stuck}


def _tags(tags: dict) -> str:
    return "".join(f"    <tag k={quoteattr(k)} v={quoteattr(v)}/>\n" for k, v in sorted(tags.items()))


def render(nodes, ways, node_tags, relations) -> str:
    out = ['<?xml version="1.0" encoding="UTF-8"?>\n',
           '<osm version="0.6" generator="simkit make_net_fixtures.py (synthetic)">\n',
           '  <bounds minlat="3.095" minlon="101.690" maxlat="3.115" maxlon="101.725"/>\n']
    for nid in sorted(nodes):
        lon, lat = nodes[nid]
        tags = node_tags.get(nid)
        attrs = f'id="{nid}" {STAMP} lat="{lat:.7f}" lon="{lon:.7f}"'
        out.append(f"  <node {attrs}>\n{_tags(tags)}  </node>\n" if tags else f"  <node {attrs}/>\n")
    for wid in sorted(ways):
        ids, tags = ways[wid]
        nds = "".join(f'    <nd ref="{n}"/>\n' for n in ids)
        out.append(f'  <way id="{wid}" {STAMP}>\n{nds}{_tags(tags)}  </way>\n')
    for rid in sorted(relations):
        members, tags = relations[rid]
        mem = "".join(f'    <member type="{t}" ref="{r}" role="{role}"/>\n' for t, r, role in members)
        out.append(f'  <relation id="{rid}" {STAMP}>\n{mem}{_tags(tags)}  </relation>\n')
    out.append("</osm>\n")
    return "".join(out)


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    for name, change in VARIANTS.items():
        nodes, node_tags = dict(NODES), {k: dict(v) for k, v in NODE_TAGS.items()}
        ways = {k: (list(v[0]), dict(v[1])) for k, v in WAYS.items()}
        relations = {k: (list(v[0]), dict(v[1])) for k, v in RELATIONS.items()}
        if change:
            change(nodes, ways, node_tags, relations)
        (OUT / f"{name}.osm").write_text(render(nodes, ways, node_tags, relations), encoding="utf-8", newline="\n")
        print(OUT / f"{name}.osm")
    return 0


if __name__ == "__main__":
    sys.exit(main())
