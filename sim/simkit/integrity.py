"""Integrity checks: damaged output is a hard failure (exit 5, no run record) (design §10.1; R5.5, R5.6, R5.8; D3).

These check that SUMO's output is complete and self-consistent. Bad traffic is the quality gate's job.
Row-count rules were confirmed against 1.28.0 in task 6:
- with write-unfinished, tripinfo rows = vehicleTripStatistics.count = vehicles.inserted;
  without it, rows = vehicleTripStatistics.count = inserted - running;
- every edgeData interval holds the same edges; intervals start at begin + k * period and the
  last one is cut at end, so there are ceil((end - begin) / period) of them; E2 detectors likewise.
"""

import math
import re
from dataclasses import dataclass, field
from pathlib import Path

import pyarrow as pa

from simkit.errors import InconsistentOutput
from simkit.outputs import xml_readers

# SUMO writes this on every direct-Parquet run (task 1); any other format warning fails the run (deviation 6).
ALLOWED_FORMAT_NOTICE = (
    "Warning: Column based formats are still experimental. Autodetection only works for homogeneous output."
)
FORMAT_WARNING = re.compile(r"Warning:.*\b(column|format|parquet|csv)\b", re.IGNORECASE)
TELEPORT_WARNING = re.compile(r"^Warning: Teleporting vehicle ")
# SUMO skips a vehicle that is out of departure order and only warns: that is lost input, so it fails the run.
SKIPPED_VEHICLE = re.compile(r"^Warning: Route file should be sorted by departure time")


@dataclass
class IntegrityReport:
    sumo_warnings: int = 0
    teleport_warnings: int = 0
    warnings: list[str] = field(default_factory=list)


def expected_intervals(begin: int, end: int, period: int) -> list[tuple[float, float]]:
    n = math.ceil((end - begin) / period)
    return [(float(begin + k * period), float(min(begin + (k + 1) * period, end))) for k in range(n)]


def _intervals(table: pa.Table, key: str) -> dict[tuple[float, float], set[str]]:
    out: dict[tuple[float, float], set[str]] = {}
    for b, e, k in zip(table["interval_begin"].to_pylist(), table["interval_end"].to_pylist(),
                       table[key].to_pylist(), strict=True):
        out.setdefault((b, e), set()).add(k)
    return out


def check(
    tables: dict[str, pa.Table],
    outputs: dict[str, Path],
    output_path: str,
    begin: int,
    end: int,
    edgedata_period_s: int,
    gate_period_s: int,
    detectors: list[str],
    write_unfinished: bool,
    sumo_log: Path,
) -> IntegrityReport:
    report = IntegrityReport()
    stats = tables["stats"].to_pylist()[0]

    # tripinfo rows against the statistic output (R5.6)
    rows = tables["tripinfo"].num_rows
    inserted, running = stats["vehicles_inserted"], stats["vehicles_running"]
    expected = inserted if write_unfinished else inserted - running
    if rows != expected or (stats["trip_count"] is not None and rows != stats["trip_count"]):
        raise InconsistentOutput(f"tripinfo has {rows} rows; the statistic output implies {expected} "
                                 f"(vehicleTripStatistics.count {stats['trip_count']})")

    # edgedata shape
    want = expected_intervals(begin, end, edgedata_period_s)
    got = _intervals(tables["edgedata"], "edge_id")
    if sorted(got) != want:
        raise InconsistentOutput(f"edgedata intervals {sorted(got)} differ from the expected {want}")
    edge_sets = {frozenset(v) for v in got.values()}
    if len(edge_sets) != 1:
        raise InconsistentOutput("edgedata intervals do not all hold the same set of edges")
    if tables["edgedata"].num_rows != len(want) * len(next(iter(edge_sets))):
        raise InconsistentOutput("edgedata holds a duplicated edge within an interval")

    # gate_queue shape: one row per detector per interval
    want_g = expected_intervals(begin, end, gate_period_s)
    got_g = _intervals(tables["gate_queue"], "detector_id")
    if sorted(got_g) != want_g or any(v != set(detectors) for v in got_g.values()) \
            or tables["gate_queue"].num_rows != len(want_g) * len(detectors):
        raise InconsistentOutput(f"gate_queue is not one row per detector {sorted(detectors)} per interval {want_g}")

    # conflicts rows against the SSM output
    if "conflicts" in tables:
        n = xml_readers.count_elements(outputs["conflicts"], "conflict")
        if tables["conflicts"].num_rows != n:
            raise InconsistentOutput(f"conflicts has {tables['conflicts'].num_rows} rows; the SSM output has {n}")

    # SUMO's log: format warnings (Parquet path) and the teleport cross-check
    lines = sumo_log.read_text(encoding="utf-8", errors="replace").splitlines() if sumo_log.is_file() else []
    report.sumo_warnings = sum(1 for ln in lines if ln.startswith("Warning:"))
    report.teleport_warnings = sum(1 for ln in lines if TELEPORT_WARNING.match(ln))
    skipped = [ln for ln in lines if SKIPPED_VEHICLE.match(ln)]
    if skipped:
        raise InconsistentOutput(f"SUMO skipped {len(skipped)} vehicle(s) out of departure order: {skipped[0][:160]}")
    if output_path == "parquet":
        bad = [ln for ln in lines if FORMAT_WARNING.search(ln) and ln.strip() != ALLOWED_FORMAT_NOTICE]
        if bad:
            raise InconsistentOutput(f"SUMO warned about the output format on the Parquet path: {bad[0][:200]}")
    if report.teleport_warnings != stats["teleports_total"]:
        report.warnings.append(f"sumo.log has {report.teleport_warnings} teleport warnings; the statistic output "
                               f"counts {stats['teleports_total']} teleports")
    return report
