"""Start SUMO for one run (design §1 step 5; R8.5, R9.1).

SUMO's console output goes to sumo.log in the run directory and is never streamed. A non-zero SUMO
exit raises SumoFailed (exit 4) carrying at most log_tail_lines lines of that log. SIGTERM (for
example a Fargate Spot interruption) stops SUMO and raises Terminated (exit 143). A run deadline
(M4 R3.5) that passes before SUMO exits stops SUMO and raises DeadlineReached (exit 7).

Stopping SUMO is bounded (M4 R3.6): SIGTERM, then SIGKILL if SUMO has not exited within GRACE_S.
GRACE_S stays under ECS's default container stop timeout of 30 s, after which ECS kills the task.
"""

import resource
import signal
import subprocess
import time
from dataclasses import dataclass
from pathlib import Path

from simkit.errors import DeadlineReached, SumoFailed, Terminated

GRACE_S = 20.0  # SIGTERM to SIGKILL when simkit stops SUMO: a process-stop setting, not traffic data (OQ-23 (a))
POLL_S = 0.2  # how often the wait loop looks at SIGTERM and the deadline


@dataclass(frozen=True)
class SumoResult:
    log_path: Path
    wall_s: float
    peak_rss_mb: float | None


def log_tail(log_path: Path, lines: int) -> list[str]:
    if lines <= 0 or not log_path.is_file():
        return []
    return log_path.read_text(encoding="utf-8", errors="replace").splitlines()[-lines:]


def stop_sumo(proc: subprocess.Popen) -> None:
    """SIGTERM, then SIGKILL after GRACE_S (M4 R3.6)."""
    if proc.poll() is not None:
        return
    proc.terminate()
    try:
        proc.wait(timeout=GRACE_S)
    except subprocess.TimeoutExpired:
        proc.kill()
        proc.wait()


def run_sumo(workdir: Path, config_name: str, log_tail_lines: int, binary: str = "sumo",
             deadline_at: float | None = None) -> SumoResult:
    """Run SUMO to its end. `deadline_at` is a time.monotonic() value; past it, SUMO is stopped (exit 7)."""
    log_path = workdir / "sumo.log"
    terminated = {"flag": False}
    proc: subprocess.Popen | None = None

    def on_term(signum, frame):
        terminated["flag"] = True  # the wait loop below stops SUMO, bounded

    if deadline_at is not None and time.monotonic() >= deadline_at:
        raise DeadlineReached("the run's deadline passed before SUMO started; SUMO was not started")
    previous = signal.signal(signal.SIGTERM, on_term)
    start = time.monotonic()
    deadline_hit = False
    try:
        with open(log_path, "wb") as log:
            try:
                proc = subprocess.Popen([binary, "-c", config_name], cwd=workdir, stdout=log, stderr=subprocess.STDOUT)
            except OSError as exc:
                raise SumoFailed(f"cannot start {binary}: {exc}") from exc
            try:
                while True:
                    try:
                        code = proc.wait(timeout=POLL_S)
                        break
                    except subprocess.TimeoutExpired:
                        pass
                    if terminated["flag"]:
                        stop_sumo(proc)
                        break
                    if deadline_at is not None and time.monotonic() >= deadline_at:
                        deadline_hit = True
                        stop_sumo(proc)
                        break
            except BaseException:
                proc.kill()
                proc.wait()
                raise
    finally:
        signal.signal(signal.SIGTERM, previous)
    wall = time.monotonic() - start
    if terminated["flag"]:
        raise Terminated("SIGTERM received; SUMO stopped, nothing further written")
    if deadline_hit:
        raise DeadlineReached(f"the run's deadline passed after {wall:.1f} s of SUMO; SUMO stopped, "
                              "no table or record written")
    if code != 0:
        tail = log_tail(log_path, log_tail_lines)
        err = SumoFailed(f"SUMO exited {code}")
        err.log_tail = tail  # type: ignore[attr-defined]
        raise err
    peak_kb = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss  # kilobytes on Linux
    return SumoResult(log_path, wall, round(peak_kb / 1024, 1) if peak_kb else None)
