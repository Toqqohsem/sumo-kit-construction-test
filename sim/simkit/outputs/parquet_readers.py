"""Read SUMO's direct Parquet output (written with --output.column-header full) into the same row
dicts as xml_readers.py (design §6.1, §7; D9).

With full headers SUMO names each column by its element path and attribute, joined by "_":
tripinfo_depart, interval_begin, interval_edge_id, interval_edge_sampledSeconds, interval_nVehSeen.
"""

from collections.abc import Iterator
from pathlib import Path

import pyarrow.parquet as pq

Row = dict[str, object]


def _rows(path: Path) -> list[dict[str, object]]:
    from simkit.errors import InconsistentOutput

    try:
        return pq.read_table(path).to_pylist()
    except Exception as exc:  # pyarrow raises several types for a damaged file
        raise InconsistentOutput(f"{path.name} does not read as Parquet: {exc}") from exc


def tripinfo(path: Path) -> Iterator[Row]:
    for r in _rows(path):
        yield {k.removeprefix("tripinfo_"): v for k, v in r.items() if v is not None}


def edgedata(path: Path) -> Iterator[Row]:
    for r in _rows(path):
        row: Row = {}
        for k, v in r.items():
            if v is None:
                continue
            if k in ("interval_id", "interval_begin", "interval_end"):
                row["interval." + k.removeprefix("interval_")] = v
            elif k == "interval_edge_id":
                row["edge.id"] = v
            else:
                row[k.removeprefix("interval_edge_")] = v
        yield row


def lane_area(path: Path) -> Iterator[Row]:
    for r in _rows(path):
        row: Row = {}
        for k, v in r.items():
            if v is None:
                continue
            name = k.removeprefix("interval_")
            row[f"interval.{name}" if name in ("id", "begin", "end") else name] = v
        yield row


def columns(path: Path) -> list[str]:
    return pq.read_schema(path).names
