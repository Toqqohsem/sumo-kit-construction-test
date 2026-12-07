"""The empty-network test run (M3 R4.5; design §5; D7; OQ-7).

A light synthetic test load from SUMO's randomTrips.py, seeded, then one SUMO run that must show no
teleport. This is a test of the network, not traffic data. `--time-to-teleport` stays at SUMO's default,
as in every run (sumo.md).
"""

import math
import os
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

from simkit.errors import InconsistentOutput, MissingInput, SumoFailed
from simkit.net.checks.report import CheckResult
from simkit.net.convert import run_tool


def _random_trips() -> Path:
    home = os.environ.get("SUMO_HOME")
    if not home:
        raise MissingInput("SUMO_HOME is not set: randomTrips.py cannot be found")
    path = Path(home) / "tools" / "randomTrips.py"
    if not path.exists():
        raise MissingInput(f"{path} not found")
    return path


def _count_trips(path: Path) -> int:
    n = 0
    for _, el in ET.iterparse(path, events=("end",)):
        if el.tag in ("trip", "vehicle"):
            n += 1
        el.clear()
    return n


def read_statistics(path: Path) -> dict[str, int]:
    """teleports total and vehicles inserted/waiting/running from SUMO's --statistic-output."""
    root = ET.parse(path).getroot()
    veh = root.find("vehicles")
    tel = root.find("teleports")
    if veh is None or tel is None:
        raise SumoFailed(f"{path.name} has no <vehicles> or <teleports> element")
    return {
        "inserted": int(veh.get("inserted", "0")),
        "waiting_at_end": int(veh.get("waiting", "0")),
        "running_at_end": int(veh.get("running", "0")),
        "teleports": int(tel.get("total", "0")),
    }


def check(net: Path, work: Path, period_s: float, duration_s: float, end_extra_s: float, seed: int) -> CheckResult:
    """`end_extra_s` caps the run after the last departure; it is not a claim that every trip finishes.

    randomTrips.py validates by default and then draws replacements for the trips it drops, which would hide
    every drop. So it generates without validation, and duarouter keeps the routable trips: the difference is
    the count of test trips the network could not route (R4.5).
    """
    work.mkdir(parents=True, exist_ok=True)
    raw = work / "testrun.raw.trips.xml"
    trips = work / "testrun.trips.xml"
    stats = work / "testrun.stats.xml"
    logs = work / "logs"
    gen = run_tool([sys.executable, str(_random_trips()), "-n", str(net), "--seed", str(seed), "--period",
                    str(period_s), "--begin", "0", "--end", str(duration_s), "--no-validate", "--vclass", "passenger",
                    "-o", str(raw)], logs, "randomTrips", cwd=work)
    route = run_tool(["duarouter", "-n", str(net), "--route-files", str(raw), "--write-trips", "true",
                      "--ignore-errors", "true", "--seed", str(seed), "--no-step-log", "true", "-o", str(trips)],
                     logs, "duarouter", cwd=work)
    generated = _count_trips(raw)
    kept = _count_trips(trips)
    end_s = int(duration_s + end_extra_s)
    run = run_tool(["sumo", "-n", str(net), "-r", str(trips), "--begin", "0", "--end", str(end_s),
                    "--statistic-output", str(stats), "--no-step-log", "true", "--seed", str(seed)],
                   logs, "sumo", error=SumoFailed, cwd=work)
    if not stats.exists():
        raise InconsistentOutput(f"sumo exited 0 but wrote no {stats.name} (AGENTS §9: a missing output file)")
    measured = {"trips_generated": generated, "trips_unroutable": generated - kept, "trips_run": kept,
                "trips_expected": math.ceil(duration_s / period_s), **read_statistics(stats)}
    passed = measured["teleports"] == 0 and measured["inserted"] > 0
    return CheckResult(
        name="test_run",
        passed=passed,
        threshold={"teleports": 0, "inserted_at_least": 1},
        measured=measured,
        settings={"period_s": period_s, "duration_s": duration_s, "seed": seed, "vclass": "passenger",
                  "end_extra_s": end_extra_s, "end_s": end_s, "time_to_teleport": "SUMO default"},
        # Timings and memory differ on every run, so they go to build.json, not checks.json (R3.5, R5.3).
        host_metrics={tool: {"wall_time_s": r.wall_time_s, "peak_rss_mib": r.peak_rss_mib}
                      for tool, r in (("randomTrips", gen), ("duarouter", route), ("sumo", run))},
    )
