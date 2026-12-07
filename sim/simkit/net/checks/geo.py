"""Geo-referencing (M3 R4.6; design §5; D10; OQ-16).

The network must carry a UTM projection, and its junctions must invert to the OSM nodes they came from.
Eligible junctions have a plain OSM node id: netconvert keeps the node id for a junction it did not join.
"""

import random
from collections.abc import Callable

from simkit.net import utm
from simkit.net.checks.graph import Graph
from simkit.net.checks.report import CheckResult

SAMPLE_SEED = 42  # fixed, so the sample is the same every build; recorded in checks.json


def net_to_lonlat(g: Graph) -> Callable[[float, float], tuple[float, float]] | None:
    """x/y in the network -> (lon, lat), or None when the network has no UTM WGS84 projection."""
    zone = utm.parse_proj(g.location.get("projParameter", ""))
    if zone is None:
        return None
    try:
        ox, oy = (float(v) for v in g.location.get("netOffset", "0,0").split(","))
    except ValueError:
        return None

    def convert(x: float, y: float) -> tuple[float, float]:
        return utm.to_lonlat(zone, x - ox, y - oy)

    return convert


def eligible_junctions(g: Graph) -> list[str]:
    return sorted((j for j in g.junctions if j.isdigit()), key=int)


def sample(g: Graph, size: int) -> list[str]:
    ids = eligible_junctions(g)
    if len(ids) <= size:
        return ids
    return sorted(random.Random(SAMPLE_SEED).sample(ids, size), key=int)


def check(
    g: Graph,
    tolerance_m: float,
    sample_size: int,
    osm_coords: Callable[[list[str]], dict[str, tuple[float, float]]],
) -> CheckResult:
    """`osm_coords(ids)` returns the OSM nodes' (lon, lat) from the clipped extract."""
    proj = g.location.get("projParameter", "")
    threshold = {"tolerance_m": tolerance_m}
    settings = {"sample": sample_size, "seed": SAMPLE_SEED}
    convert = net_to_lonlat(g)
    if convert is None:
        return CheckResult("geo", False, threshold, {"proj": proj, "reason": "no UTM WGS84 projection"},
                           settings=settings)
    picked = sample(g, sample_size)
    if not picked:
        return CheckResult("geo", False, threshold, {"proj": proj, "eligible": 0,
                                                      "reason": "no junction has an OSM node id"}, settings=settings)
    coords = osm_coords(picked)
    errors, offenders = [], []
    missing = [j for j in picked if j not in coords]
    for jid in picked:
        if jid not in coords:
            continue
        j = g.junctions[jid]
        lon, lat = convert(j.x, j.y)
        olon, olat = coords[jid]
        err = utm.distance_m(lon, lat, olon, olat)
        errors.append(err)
        if err > tolerance_m:
            offenders.append({"junction": jid, "error_m": round(err, 3), "net_lonlat": [round(lon, 7), round(lat, 7)],
                              "osm_lonlat": [olon, olat]})
    measured = {"proj": proj, "eligible": len(eligible_junctions(g)), "sampled": len(picked),
                "compared": len(errors), "missing_in_extract": missing[:20],
                "max_error_m": round(max(errors), 4) if errors else None}
    passed = bool(errors) and not offenders and not missing
    return CheckResult("geo", passed, threshold, measured, offenders, settings=settings)


def lonlat_to_net(g: Graph) -> Callable[[float, float], tuple[float, float]] | None:
    """(lon, lat) -> x/y in the network, or None when the network has no UTM WGS84 projection."""
    zone = utm.parse_proj(g.location.get("projParameter", ""))
    if zone is None:
        return None
    ox, oy = (float(v) for v in g.location.get("netOffset", "0,0").split(","))

    def convert(lon: float, lat: float) -> tuple[float, float]:
        e, n = utm.from_lonlat(zone, lon, lat)
        return e + ox, n + oy

    return convert
