import os
import signal
import subprocess
import sys
import textwrap
import time
from pathlib import Path

import pytest

from simkit.errors import SumoFailed
from simkit.runner import run_sumo

FIXTURES = Path(__file__).resolve().parents[1] / "fixtures" / "sumo-1.28.0"


def workdir_with_config(tmp_path: Path, case: str = "w1-xml") -> Path:
    work = tmp_path / "work"
    work.mkdir()
    for name in ("run.sumocfg", "edgedata.add.xml", "gates.add.xml"):
        (work / name).write_bytes((FIXTURES / case / name).read_bytes())
    return work


def test_success_writes_outputs_and_log(tmp_path, fake_sumo):
    work = workdir_with_config(tmp_path)
    result = run_sumo(work, "run.sumocfg", log_tail_lines=20)
    for name in ("tripinfo.xml", "edgedata.xml", "gate_queue.xml", "stats.xml"):
        assert (work / name).is_file(), name
    assert result.log_path == work / "sumo.log" and result.log_path.read_text().startswith("Loading")
    assert result.wall_s >= 0


def test_sumo_error_maps_to_exit_4_with_bounded_tail(tmp_path, fake_sumo):
    fake_sumo(exit=1, lines=100)
    work = workdir_with_config(tmp_path)
    with pytest.raises(SumoFailed) as exc:
        run_sumo(work, "run.sumocfg", log_tail_lines=20)
    assert exc.value.exit_code == 4
    assert len(exc.value.log_tail) == 20
    assert exc.value.log_tail[-1] == "Error: fake SUMO failure"


def test_missing_binary_is_a_sumo_error(tmp_path):
    work = workdir_with_config(tmp_path)
    with pytest.raises(SumoFailed):
        run_sumo(work, "run.sumocfg", log_tail_lines=5, binary="no-such-sumo-binary")


def test_sigterm_stops_sumo_and_exits_143(tmp_path, fake_sumo):
    fake_sumo(sleep=30)
    work = workdir_with_config(tmp_path)
    code = textwrap.dedent(f"""
        import sys
        from pathlib import Path
        from simkit.errors import Terminated
        from simkit.runner import run_sumo
        try:
            run_sumo(Path({str(work)!r}), "run.sumocfg", 5)
        except Terminated:
            sys.exit(143)
        sys.exit(0)
    """)
    proc = subprocess.Popen([sys.executable, "-c", code], env=os.environ.copy())
    time.sleep(1.5)
    proc.send_signal(signal.SIGTERM)
    start = time.monotonic()
    assert proc.wait(timeout=20) == 143
    assert time.monotonic() - start < 10, "SUMO was not stopped promptly"
