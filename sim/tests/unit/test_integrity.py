"""Integrity checks on recorded outputs and their edited copies (task 14; R5.5, R5.6, R5.8; D3)."""

import shutil
from pathlib import Path

import pytest

from simkit import integrity
from simkit.errors import InconsistentOutput
from simkit.outputs.collect import collect

F = Path(__file__).resolve().parents[1] / "fixtures" / "sumo-1.28.0"
E = F / "edited"
GATE = {"gate.east.a1": "east"}


def run_check(case="w1-xml", ext="xml", replace: dict | None = None, log: Path | None = None, ssm=False):
    d = F / case
    outputs = {"tripinfo": d / f"tripinfo.{ext}", "edgedata": d / f"edgedata.{ext}",
               "gate_queue": d / f"gate_queue.{ext}", "stats": d / "stats.xml"}
    if ssm:
        outputs["conflicts"] = d / "conflicts.xml"
    outputs.update(replace or {})
    tables = collect(outputs, ext, "fe241ffbd111", 2, GATE)
    return integrity.check(tables, outputs, ext, 79200, 80100, 300, 300, ["gate.east.a1"], True,
                           log or d / "sumo.log")


@pytest.mark.parametrize("case,ext,ssm", [("w1-xml", "xml", False), ("w1-ssm-xml", "xml", True),
                                          ("w1-overload-xml", "xml", False), ("w1-parquet", "parquet", False)])
def test_recorded_runs_pass(case, ext, ssm):
    report = run_check(case, ext, ssm=ssm)
    assert report.warnings == []


def test_overload_teleport_warnings_match_statistics():
    report = run_check("w1-overload-xml")
    assert report.teleport_warnings == 4 and report.sumo_warnings == 8


def test_tripinfo_row_missing_is_exit_5():
    with pytest.raises(InconsistentOutput, match="tripinfo has 112 rows") as exc:
        run_check(replace={"tripinfo": E / "tripinfo-one-row-removed.xml"})
    assert exc.value.exit_code == 5


def test_edge_missing_from_an_interval_is_exit_5():
    with pytest.raises(InconsistentOutput, match="same set of edges"):
        run_check(replace={"edgedata": E / "edgedata-one-edge-removed.xml"})


def test_detector_interval_missing_is_exit_5():
    with pytest.raises(InconsistentOutput, match="gate_queue"):
        run_check(replace={"gate_queue": E / "gate_queue-one-interval-removed.xml"})


def test_missing_output_file_is_exit_5(tmp_path):
    with pytest.raises(InconsistentOutput, match="missing"):
        run_check(replace={"edgedata": tmp_path / "edgedata.xml"})


def test_truncated_output_is_exit_5(tmp_path):
    cut = tmp_path / "tripinfo.xml"
    data = (F / "w1-xml" / "tripinfo.xml").read_bytes()
    cut.write_bytes(data[: len(data) // 2])
    with pytest.raises(InconsistentOutput, match="does not parse"):
        run_check(replace={"tripinfo": cut})


def test_parquet_format_warning_is_exit_5():  # R5.8, deviation 6
    with pytest.raises(InconsistentOutput, match="output format"):
        run_check("w1-parquet", "parquet", log=E / "sumo-parquet-format-warning.log")


def test_experimental_notice_alone_is_allowed():
    assert "experimental" in (F / "w1-parquet" / "sumo.log").read_text()
    run_check("w1-parquet", "parquet")


def test_teleport_warning_mismatch_is_recorded_not_fatal():
    report = run_check("w1-overload-xml", log=E / "sumo-teleport-warning-missing.log")
    assert report.warnings and "teleport" in report.warnings[0]


def test_interval_rule_with_a_partial_last_interval():
    assert integrity.expected_intervals(79200, 80050, 300) == [(79200.0, 79500.0), (79500.0, 79800.0),
                                                               (79800.0, 80050.0)]


def test_copy_of_fixture_dir_still_passes(tmp_path):
    copy = tmp_path / "w1"
    shutil.copytree(F / "w1-xml", copy)
    names = ("tripinfo", "edgedata", "gate_queue", "stats")
    run_check(replace={k: copy / f"{k}.xml" for k in names})
