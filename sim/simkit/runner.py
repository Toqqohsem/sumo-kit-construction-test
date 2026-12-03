"""Start SUMO for one run (design §1 step 5; R8.5, R9.1).

SUMO's console output goes to sumo.log in the run directory and is never streamed. A non-zero SUMO
exit raises SumoFailed (exit 4) carrying at most log_tail_lines lines of that log. SIGTERM (for
example a Fargate Spot interruption) stops SUMO and raises Terminated (exit 143).
"""

import resource
import signal
import subprocess
import time
from dataclasses import dataclass
from pathlib import Path

from simkit.errors import SumoFailed, Terminated


@dataclass(frozen=True)
class SumoResult:
    log_path: Path
    wall_s: float
    peak_rss_mb: float | None


def log_tail(log_path: Path, lines: int) -> list[str]:
    if lines <= 0 or not log_path.is_file():
        return []
    return log_path.read_text(encoding="utf-8", errors="replace").splitlines()[-lines:]


def run_sumo(workdir: Path, config_name: str, log_tail_lines: int, binary: str = "sumo") -> SumoResult:
    log_path = workdir / "sumo.log"
    terminated = {"flag": False}
    proc: subprocess.Popen | None = None

    def on_term(signum, frame):
        terminated["flag"] = True
        if proc is not None and proc.poll() is None:
            proc.terminate()

    previous = signal.signal(signal.SIGTERM, on_term)
    start = time.monotonic()
    try:
        with open(log_path, "wb") as log:
            try:
                proc = subprocess.Popen([binary, "-c", config_name], cwd=workdir, stdout=log, stderr=subprocess.STDOUT)
            except OSError as exc:
                raise SumoFailed(f"cannot start {binary}: {exc}") from exc
            try:
                code = proc.wait()
            except BaseException:
                proc.kill()
                proc.wait()
                raise
    finally:
        signal.signal(signal.SIGTERM, previous)
    wall = time.monotonic() - start
    if terminated["flag"]:
        raise Terminated("SIGTERM received; SUMO stopped, nothing further written")
    if code != 0:
        tail = log_tail(log_path, log_tail_lines)
        err = SumoFailed(f"SUMO exited {code}")
        err.log_tail = tail  # type: ignore[attr-defined]
        raise err
    peak_kb = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss  # kilobytes on Linux
    return SumoResult(log_path, wall, round(peak_kb / 1024, 1) if peak_kb else None)
