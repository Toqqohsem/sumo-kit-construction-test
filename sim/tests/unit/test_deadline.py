"""The run deadline and the bounded stop of SUMO (M4 design §4.1; R3.5, R3.6), through the fake sumo."""

import os
import signal
import subprocess
import sys
import textwrap
import time
from pathlib import Path

import pytest
from conftest import FIXTURES, golden_variant, make_golden_store

from simkit import cli, runner
from simkit.errors import DeadlineReached, InvalidInput

TABLES = ("tripinfo", "edgedata", "gate_queue", "stats")


@pytest.fixture(autouse=True)
def local_digest(monkeypatch):
    monkeypatch.delenv("ECS_CONTAINER_METADATA_URI_V4", raising=False)
    monkeypatch.delenv(cli.DEADLINE_ENV, raising=False)
    monkeypatch.setenv("SIMKIT_IMAGE_DIGEST", "local")


def workdir_with_config(tmp_path: Path) -> Path:
    work = tmp_path / "work"
    work.mkdir()
    for name in ("run.sumocfg", "edgedata.add.xml", "gates.add.xml"):
        (work / name).write_bytes((FIXTURES / "w1-xml" / name).read_bytes())
    return work


def store_with_one_run(tmp_path: Path) -> tuple[Path, str]:
    v = golden_variant()
    return make_golden_store(tmp_path / "s", [v]), v["variant_id"]


def outputs(root: Path, vid: str) -> dict[str, bool]:
    found = {t: (root / f"results/{t}/study_id=golden/{vid}.parquet").is_file() for t in TABLES}
    found["record"] = (root / f"runs/study_id=golden/{vid}.json").is_file()
    return found


def failed_line(capsys) -> dict:
    import json

    lines = [json.loads(line) for line in capsys.readouterr().out.splitlines() if line.startswith("{")]
    return next(line for line in lines if line.get("event") == "run_failed")


# ---------------------------------------------------------------- where N comes from


def test_flag_then_environment_then_none():
    assert cli.resolve_deadline(5.0, {cli.DEADLINE_ENV: "9"}) == 5.0
    assert cli.resolve_deadline(None, {cli.DEADLINE_ENV: "6900"}) == 6900.0
    assert cli.resolve_deadline(None, {}) is None
    assert cli.resolve_deadline(None, {cli.DEADLINE_ENV: "  "}) is None


@pytest.mark.parametrize("flag, env", [(0.0, None), (-1.0, None), (None, "abc"), (None, "0")])
def test_a_bad_deadline_is_invalid_input(flag, env):
    with pytest.raises(InvalidInput):
        cli.resolve_deadline(flag, {cli.DEADLINE_ENV: env} if env else {})


# ---------------------------------------------------------------- whole runs (exit codes and what is written)


def test_deadline_flag_stops_a_slow_sumo_writes_nothing_and_exits_7(tmp_path, fake_sumo, capsys):
    fake_sumo(sleep=30)
    root, vid = store_with_one_run(tmp_path)
    start = time.monotonic()
    code = cli.main(["run", "--store", root.as_uri(), "--study-id", "golden", "--variant-id", vid,
                     "--workdir", str(tmp_path / "w"), "--deadline-s", "2"])
    assert code == 7
    assert time.monotonic() - start < 15
    assert not any(outputs(root, vid).values())
    line = failed_line(capsys)
    assert line["exit_code"] == 7 and line["class"] == "deadline"


def test_environment_deadline_does_the_same_without_the_flag(tmp_path, fake_sumo, monkeypatch):
    fake_sumo(sleep=30)
    monkeypatch.setenv(cli.DEADLINE_ENV, "2")
    root, vid = store_with_one_run(tmp_path)
    code = cli.main(["run", "--store", root.as_uri(), "--study-id", "golden", "--variant-id", vid,
                     "--workdir", str(tmp_path / "w")])
    assert code == 7
    assert not any(outputs(root, vid).values())


def test_a_deadline_already_passed_exits_7_without_starting_sumo(tmp_path, fake_sumo, monkeypatch):
    marker = tmp_path / "sumo-started"
    script = fake_sumo()
    script.write_text(
        '#!/bin/sh\nif [ "$1" = "--version" ]; then echo "Eclipse SUMO sumo 1.28.0"; exit 0; fi\n'
        f"touch {marker}\nexit 0\n",
        encoding="utf-8",
    )
    root, vid = store_with_one_run(tmp_path)
    assert cli.run_session(root.as_uri(), "golden", vid, tmp_path / "w", deadline_s=1e-9) == 7
    assert not marker.exists()
    assert not any(outputs(root, vid).values())


def test_a_deadline_that_passes_after_sumo_exited_still_uploads_everything(tmp_path, fake_sumo, monkeypatch):
    fake_sumo()
    root, vid = store_with_one_run(tmp_path)
    real = runner.run_sumo

    def slow_after_exit(*args, **kwargs):
        result = real(*args, **kwargs)
        time.sleep(3.5)  # the deadline passes here, after SUMO has exited
        return result

    monkeypatch.setattr(runner, "run_sumo", slow_after_exit)
    assert cli.run_session(root.as_uri(), "golden", vid, tmp_path / "w", deadline_s=3.0) == 0
    assert all(outputs(root, vid).values())


def test_with_neither_flag_nor_variable_the_run_completes(tmp_path, fake_sumo):
    fake_sumo(sleep=1)
    root, vid = store_with_one_run(tmp_path)
    assert cli.main(["run", "--store", root.as_uri(), "--study-id", "golden", "--variant-id", vid,
                     "--workdir", str(tmp_path / "w")]) == 0
    assert all(outputs(root, vid).values())


# ---------------------------------------------------------------- the bounded stop (R3.6)


def test_a_sumo_that_ignores_sigterm_is_killed_after_the_grace_period(tmp_path, fake_sumo, monkeypatch):
    fake_sumo(sleep=60, ignore_term=1)
    monkeypatch.setattr(runner, "GRACE_S", 1.0)
    work = workdir_with_config(tmp_path)
    start = time.monotonic()
    with pytest.raises(DeadlineReached):
        runner.run_sumo(work, "run.sumocfg", 5, deadline_at=time.monotonic() + 1.0)
    elapsed = time.monotonic() - start
    assert 1.5 < elapsed < 10, elapsed  # deadline 1 s + grace 1 s, then SIGKILL


def test_sigterm_with_a_stubborn_sumo_is_bounded_too(tmp_path, fake_sumo):
    fake_sumo(sleep=60, ignore_term=1)
    work = workdir_with_config(tmp_path)
    code = textwrap.dedent(f"""
        import sys
        from pathlib import Path
        from simkit import runner
        from simkit.errors import Terminated
        runner.GRACE_S = 1.0
        try:
            runner.run_sumo(Path({str(work)!r}), "run.sumocfg", 5)
        except Terminated:
            sys.exit(143)
        sys.exit(0)
    """)
    proc = subprocess.Popen([sys.executable, "-c", code], env=os.environ.copy())
    time.sleep(1.5)
    proc.send_signal(signal.SIGTERM)
    start = time.monotonic()
    assert proc.wait(timeout=20) == 143
    assert time.monotonic() - start < 8, "SUMO was not killed after the grace period"
