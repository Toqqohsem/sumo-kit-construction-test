"""`simkit expand --spec FILE [--out FILE]` (M4 design §2; R2.4, R10.1)."""

import json
from pathlib import Path

import pytest
import yaml

from simkit import cli, study

ROOT = Path(__file__).resolve().parents[3]
EXAMPLE = ROOT / "scenarios" / "studies" / "example-site01-night.yaml"


def example_text() -> str:
    if not EXAMPLE.is_file():
        pytest.skip("scenarios/ is not in this checkout (inside the image)")
    return EXAMPLE.read_text(encoding="utf-8")


def test_expand_prints_variants_jsonl(capsys):
    example_text()
    assert cli.main(["expand", "--spec", str(EXAMPLE)]) == 0
    out = capsys.readouterr().out
    spec = study.StudySpec.model_validate(yaml.safe_load(example_text()))
    assert out == study.to_jsonl(study.expand(spec))
    assert len(out.splitlines()) == 520


def test_expand_writes_out_file_with_lf_endings(tmp_path):
    example_text()
    out = tmp_path / "variants.jsonl"
    assert cli.main(["expand", "--spec", str(EXAMPLE), "--out", str(out)]) == 0
    data = out.read_bytes()
    assert b"\r\n" not in data and data.count(b"\n") == 520


def write_spec(tmp_path: Path, **changes) -> Path:
    data = yaml.safe_load(example_text())
    data.update(changes)
    p = tmp_path / "spec.yaml"
    p.write_text(yaml.safe_dump(data), encoding="utf-8")
    return p


def failure(capsys) -> dict:
    return json.loads(capsys.readouterr().err.strip().splitlines()[-1])


def test_invalid_field_exits_2_naming_the_field(tmp_path, capsys):
    assert cli.main(["expand", "--spec", str(write_spec(tmp_path, seeds="ten"))]) == 2
    line = failure(capsys)
    assert line["exit_code"] == 2 and "seeds" in line["reason"]


def test_missing_world_exits_2(tmp_path, capsys):
    p = write_spec(tmp_path, conditions=["dry", "flash-flood-closure", "storm"])
    assert cli.main(["expand", "--spec", str(p)]) == 2
    assert "one world per condition" in failure(capsys)["reason"]


def test_over_the_cap_exits_2_naming_the_count(tmp_path, capsys):
    assert cli.main(["expand", "--spec", str(write_spec(tmp_path, seeds=100))]) == 2
    assert "5200 runs" in failure(capsys)["reason"]


def test_not_yaml_exits_2_and_missing_file_exits_3(tmp_path, capsys):
    bad = tmp_path / "bad.yaml"
    bad.write_text("study_id: [unclosed", encoding="utf-8")
    assert cli.main(["expand", "--spec", str(bad)]) == 2
    assert cli.main(["expand", "--spec", str(tmp_path / "none.yaml")]) == 3
