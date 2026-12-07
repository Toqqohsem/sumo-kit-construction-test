"""The four automated checks (M3 R4; design §5): islands, connections and dead ends, test run, geo.

`run_all` reads the network, never writes it (R4.7), and returns `checks.json`'s content with the host
metrics (timings, memory) that belong in `build.json`. The check modules are imported inside `run_all`, so
each one can be imported and tested on its own.
"""

from collections.abc import Callable
from pathlib import Path


def run_all(
    net: Path,
    region: str,
    version: str,
    settings,
    region_polygon,
    osm_coords: Callable[[list[str]], dict[str, tuple[float, float]]],
    work: Path,
    graph=None,
) -> tuple[dict, dict]:
    """(checks.json content, host metrics). `settings` is a region file's CheckSettings."""
    from simkit.net import polygon
    from simkit.net.checks import connections, geo, islands, testrun
    from simkit.net.checks.graph import load
    from simkit.net.checks.report import host_metrics, report

    g = graph or load(net)
    to_lonlat = geo.net_to_lonlat(g)
    prepared = polygon.prepare(region_polygon)
    cache: dict[tuple[float, float], bool] = {}

    def inside(x: float, y: float) -> bool:
        # Without a projection nothing can be placed; the geo check fails, and every dead end counts inside.
        if to_lonlat is None:
            return True
        if (x, y) not in cache:  # many edges end at the same junction
            cache[(x, y)] = polygon.contains_prepared(prepared, *to_lonlat(x, y))
        return cache[(x, y)]

    t = settings.test_run
    results = [
        islands.check(g, settings.main_road_classes, settings.island_min_length_m, inside),
        connections.check_connections(g),
        connections.check_dead_ends(g, settings.main_road_classes, settings.dead_end_scope, inside),
        testrun.check(net, work / "testrun", t.period_s, t.duration_s, t.end_extra_s, t.seed),
        geo.check(g, settings.geo_tolerance_m, settings.geo_sample_junctions, osm_coords),
    ]
    return report(region, version, results), host_metrics(results)
