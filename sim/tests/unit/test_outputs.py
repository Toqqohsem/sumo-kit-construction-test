"""Readers, normalisation, writer and row hash on real recorded SUMO 1.28.0 outputs (task 13)."""

import hashlib
import json
from pathlib import Path

import pyarrow as pa
import pytest

from simkit import config
from simkit.outputs import vehroute, xml_readers
from simkit.outputs.collect import collect
from simkit.outputs.rowhash import row_hash
from simkit.outputs.schemas import TABLES
from simkit.outputs.writer import write_table

F = Path(__file__).resolve().parents[1] / "fixtures" / "sumo-1.28.0"
GATE = {"gate.east.a1": "east"}
VID = "fe241ffbd111"


def outputs(case: str, ext: str = "xml", ssm: bool = False) -> dict[str, Path]:
    d = F / case
    o = {"tripinfo": d / f"tripinfo.{ext}", "edgedata": d / f"edgedata.{ext}",
         "gate_queue": d / f"gate_queue.{ext}", "stats": d / "stats.xml"}
    if ssm:
        o["conflicts"] = d / "conflicts.xml"
    return o


def tables(case: str, ext: str = "xml", ssm: bool = False):
    return collect(outputs(case, ext, ssm), ext, VID, 2, GATE)


@pytest.mark.parametrize("case,ssm", [("w1-xml", False), ("w1-ssm-xml", True), ("w1-overload-xml", False)])
def test_no_rows_lost(case, ssm):
    t = tables(case, ssm=ssm)
    d = F / case
    assert t["tripinfo"].num_rows == xml_readers.count_elements(d / "tripinfo.xml", "tripinfo")
    assert t["edgedata"].num_rows == xml_readers.count_elements(d / "edgedata.xml", "edge")
    assert t["gate_queue"].num_rows == xml_readers.count_elements(d / "gate_queue.xml", "interval")
    assert t["stats"].num_rows == 1
    if ssm:
        assert t["conflicts"].num_rows == xml_readers.count_elements(d / "conflicts.xml", "conflict") > 0
    for name, table in t.items():
        assert table.column_names == TABLES[name].names


def test_xml_and_parquet_paths(capsys):
    """D9: equal row counts; tripinfo and stats identical; other tables differ at most in the last digit.

    Where any value differs, the packaged run config must stay on XML (the D9 rule; docs/50 task 13).
    """
    x, p = tables("w1-xml"), tables("w1-parquet", "parquet")
    differing = 0
    for name in x:
        assert x[name].num_rows == p[name].num_rows, name
        xa, pa_ = x[name].to_pylist(), p[name].to_pylist()
        for a, b in zip(xa, pa_, strict=True):
            for k in a:
                if a[k] != b[k]:
                    differing += 1
                    assert isinstance(a[k], float) and abs(a[k] - b[k]) <= 0.010001, (name, k, a[k], b[k])
    assert row_hash(x["tripinfo"]) == row_hash(p["tripinfo"])
    assert row_hash(x["stats"]) == row_hash(p["stats"])
    print(f"xml vs parquet: {differing} values differ by 0.01")
    if differing:
        assert config.load().config.sumo_output_format == "xml"


def test_same_table_writes_identical_bytes(tmp_path):
    a, b = tables("w1-xml"), tables("w1-xml")
    for name in a:
        write_table(a[name], tmp_path / f"{name}-1.parquet")
        write_table(b[name], tmp_path / f"{name}-2.parquet")
        one = (tmp_path / f"{name}-1.parquet").read_bytes()
        two = (tmp_path / f"{name}-2.parquet").read_bytes()
        assert one == two, name


def test_unfinished_trips_and_sentinels():
    rows = tables("w1-xml")["tripinfo"].to_pylist()
    unfinished = [r for r in rows if not r["finished"]]
    assert len(unfinished) == 8  # vehicles still running at 80100 s (task 6, check d)
    assert all(r["arrival"] is None and r["arrival_pos"] is None and r["arrival_speed"] is None for r in unfinished)
    assert all(r["arrival"] is not None for r in rows if r["finished"])


def test_empty_detector_intervals_are_null():
    rows = tables("w1-overload-xml")["gate_queue"].to_pylist()  # no traffic on the gate arm
    assert rows and all(r["mean_speed"] is None and r["mean_time_loss"] is None for r in rows)
    assert all(r["max_jam_length_in_vehicles"] == 0 for r in rows)
    assert {r["gate"] for r in rows} == {"east"}


def test_edges_without_traffic_and_teleports():
    clean = tables("w1-xml")["edgedata"].to_pylist()
    empty = [r for r in clean if r["sampled_seconds"] == 0]
    assert empty and all(r["speed"] is None and r["traveltime"] is None for r in empty)
    assert all(r["teleported"] == 0 for r in clean)
    over = tables("w1-overload-xml")["edgedata"].to_pylist()
    assert sum(r["teleported"] for r in over) > 0


def test_ssm_na_becomes_null():
    rows = tables("w1-ssm-xml", ssm=True)["conflicts"].to_pylist()
    assert all(r["pet_s"] is None for r in rows)  # PET is NA in every golden conflict (task 6, check i)
    assert any(r["min_ttc_s"] is not None for r in rows)


def test_row_hash_matches_documented_formula():
    t = pa.table({"variant_id": ["a", "b"], "x": [1.5, None], "n": [1, 2]})
    lines = [json.dumps(["a", 1.5, 1], separators=(",", ":")), json.dumps(["b", None, 2], separators=(",", ":"))]
    assert row_hash(t) == hashlib.sha256("\n".join(lines).encode()).hexdigest()


def test_vehroute_rows_have_exit_times():
    path = F / "meso-w1" / "vehroutes.xml"
    arrived, complete = vehroute.complete_exit_times(path)
    assert arrived > 0 and complete == arrived
    assert vehroute.rows_hash(path) == vehroute.rows_hash(path)
