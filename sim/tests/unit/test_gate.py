"""Quality gate on the recorded statistic output and its edited copies (task 14; R7; D1, D2)."""

from pathlib import Path

import pytest

from simkit import config, gate
from simkit.models import GateCheck
from simkit.outputs import xml_readers
from simkit.outputs.normalize import normalize
from simkit.outputs.schemas import TABLES

F = Path(__file__).resolve().parents[1] / "fixtures" / "sumo-1.28.0"
CFG = config.load().config.quality_gate


def stats(path: Path) -> dict:
    return normalize(TABLES["stats"], [xml_readers.statistics(path)], "fe241ffbd111", 2).to_pylist()[0]


def by_name(result):
    return {c.name: c for c in result.checks}


def test_clean_run_is_valid_with_cut_boundary_not_evaluated():
    r = gate.evaluate(stats(F / "w1-xml" / "stats.xml"), CFG, None)
    checks = by_name(r)
    assert r.valid and r.mode == "report-only"
    assert checks["teleport_share"].status == "passed" and checks["teleport_share"].value == 0
    assert checks["cut_boundary"].status == "not_evaluated"  # R7.5: never "passed"


def test_overload_run_is_invalid_on_teleports_and_backlog():
    checks = by_name(r := gate.evaluate(stats(F / "w1-overload-xml" / "stats.xml"), CFG, None))
    assert not r.valid
    assert checks["teleport_share"].status == "failed" and checks["teleport_share"].value == pytest.approx(4 / 128)
    assert checks["backlog_share"].status == "failed" and checks["backlog_share"].value == pytest.approx(594 / 722)


@pytest.mark.parametrize(
    "edited,check,status",
    [
        ("stats-teleports-2.xml", "teleport_share", "failed"),  # 2/113 = 1.8% > 1%
        ("stats-teleports-1.xml", "teleport_share", "passed"),  # 1/113 = 0.9%
        ("stats-waiting-10.xml", "backlog_share", "failed"),  # 10/(113+10) = 8.1% > 2% (D1)
        ("stats-collisions-1.xml", "collisions", "failed"),
        ("stats-inserted-0.xml", "inserted", "failed"),  # D2
    ],
)
def test_thresholds(edited, check, status):
    r = gate.evaluate(stats(F / "edited" / edited), CFG, None)
    assert by_name(r)[check].status == status
    assert r.valid == (status == "passed")


def test_zero_inserted_leaves_shares_not_evaluated():
    checks = by_name(gate.evaluate(stats(F / "edited" / "stats-inserted-0.xml"), CFG, None))
    assert checks["teleport_share"].status == "not_evaluated"


def test_installed_cut_boundary_result_is_used():
    failed = GateCheck(name="cut_boundary", status="failed", reason="queue reached boundary edge X")
    r = gate.evaluate(stats(F / "w1-xml" / "stats.xml"), CFG, failed)
    assert not r.valid and by_name(r)["cut_boundary"].reason.startswith("queue")
