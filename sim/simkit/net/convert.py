"""netconvert on the pinned options file (M3 design §4; R3.1-R3.6).

Every option comes from `netconvert.osm.cfg`; only the input and output paths come from the command line
(R3.1). netconvert's peak memory is read with `os.wait4` on its own process (R5.3), and its dated header
comment is removed so the bundle's network is byte-identical across rebuilds (R3.5).
"""

import hashlib
import os
import re
import signal
import subprocess
import time
from dataclasses import dataclass
from importlib.resources import as_file, files
from pathlib import Path

from simkit.errors import InconsistentOutput, InvalidInput, MissingInput, ToolFailed

OPTIONS_NAME = "netconvert.osm.cfg"
WARNINGS_KEPT = 20  # first warnings recorded in build.json; the count is always complete (R3.6)
_HEAD_LIMIT = 4 << 20  # the header comment holds netconvert's options: a few KiB, never MiB


def options_bytes() -> bytes:
    return files("simkit.net").joinpath(OPTIONS_NAME).read_bytes()


def options_sha256() -> str:
    return hashlib.sha256(options_bytes()).hexdigest()


def typemap() -> dict:
    """The type file the options file names, with `${SUMO_HOME}` expanded, and its SHA-256 (R5.3; OQ-10)."""
    m = re.search(rb'<type-files value="([^"]+)"', options_bytes())
    if not m:
        raise InvalidInput(f"{OPTIONS_NAME} names no type-files")
    path = Path(os.path.expandvars(m.group(1).decode()))
    if not path.exists():
        raise MissingInput(f"type file {path} not found (is SUMO_HOME set?)")
    return {"path": str(path), "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}


@dataclass(frozen=True)
class ConvertResult:
    net_path: Path
    wall_time_s: float
    peak_rss_mib: float
    warning_count: int
    first_warnings: list[str]


def tool_version(binary: str) -> str:
    """"Eclipse SUMO netconvert 1.28.0" -> "1.28.0"; "osmium version 1.18.0" -> "1.18.0"."""
    try:
        out = subprocess.run([binary, "--version"], capture_output=True, text=True, timeout=60)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise MissingInput(f"{binary} is not runnable: {exc}") from exc
    first = (out.stdout or out.stderr).splitlines()[0] if (out.stdout or out.stderr) else ""
    m = re.search(r"(\d+\.\d+\.\d+)", first)
    if out.returncode != 0 or not m:
        raise ToolFailed(f"cannot read a version from {binary} --version: {first!r}")
    return m.group(1)


SIGKILL = 9  # POSIX; named here because Windows' signal module has no SIGKILL


def _signal_text(number: int) -> str:
    try:
        name = signal.Signals(number).name
    except ValueError:
        name = "SIGKILL" if number == SIGKILL else f"signal {number}"
    hint = " (SIGKILL: usually out of memory; raise Docker's memory limit)" if number == SIGKILL else ""
    return f"{name}{hint}"


def _exit_text(status: int) -> tuple[int, str]:
    """The exit code and a reason that names a signal however it was reported.

    `netconvert`, `sumo` and `duarouter` on PATH are the eclipse-sumo wheel's Python wrappers, which end with
    `sys.exit(subprocess.call(...))`: a binary killed by signal N makes the wrapper exit 256 - N (247 for an
    out-of-memory SIGKILL). A shell reports the same as 128 + N.
    """
    code = os.waitstatus_to_exitcode(status)
    if code < 0:
        return code, f"killed by {_signal_text(-code)}"
    number = 256 - code if code >= 192 else code - 128 if code > 128 else 0
    if 0 < number < 65:
        return code, f"exit {code}, which reports {_signal_text(number)}"
    return code, f"exit {code}"


@dataclass(frozen=True)
class ToolRun:
    wall_time_s: float
    peak_rss_mib: float
    stdout: str
    stderr: str


def run_tool(cmd: list[str], log_dir: Path, name: str, error=ToolFailed, cwd: Path | None = None) -> ToolRun:
    """Run one tool with its output in files, and its own peak memory from `os.wait4` (R5.3).

    Output goes to files, never pipes: a tool that writes many warnings would block on a full pipe, and
    `Popen.wait()` would reap the process before `wait4` could read its resource usage.
    """
    log_dir.mkdir(parents=True, exist_ok=True)
    so_path, se_path = log_dir / f"{name}.stdout", log_dir / f"{name}.stderr"
    started = time.monotonic()
    with open(so_path, "wb") as so, open(se_path, "wb") as se:
        try:
            proc = subprocess.Popen(cmd, stdout=so, stderr=se, cwd=cwd)
        except OSError as exc:
            raise MissingInput(f"{name} is not runnable: {exc}") from exc
        _, status, usage = os.wait4(proc.pid, 0)
        proc.returncode = os.waitstatus_to_exitcode(status)  # reaped here; keep Popen consistent
    wall = time.monotonic() - started
    stdout = so_path.read_text(encoding="utf-8", errors="replace")
    stderr = se_path.read_text(encoding="utf-8", errors="replace")
    code, text = _exit_text(status)
    if code != 0:
        tail = " | ".join(stderr.strip().splitlines()[-5:])
        raise error(f"{name} {text}; last messages: {tail}")
    return ToolRun(round(wall, 3), round(usage.ru_maxrss / 1024, 1), stdout, stderr)  # ru_maxrss: KiB on Linux


def run_netconvert(osm_file: Path, out_net: Path, log_dir: Path) -> ConvertResult:
    """Convert `osm_file` with the packaged options; the network keeps netconvert's header (see strip_header)."""
    with as_file(files("simkit.net").joinpath(OPTIONS_NAME)) as cfg:
        cmd = ["netconvert", "-c", str(cfg), "--osm-files", str(osm_file), "--output-file", str(out_net)]
        run = run_tool(cmd, log_dir, "netconvert")
    if not out_net.exists():
        raise InconsistentOutput(f"netconvert exited 0 but wrote no {out_net.name}")
    text = run.stderr + "\n" + run.stdout
    warnings = [ln.strip() for ln in text.splitlines() if ln.startswith("Warning:")]
    return ConvertResult(
        net_path=out_net,
        wall_time_s=run.wall_time_s,
        peak_rss_mib=run.peak_rss_mib,
        warning_count=len(warnings),
        first_warnings=warnings[:WARNINGS_KEPT],
    )


# ---------------------------------------------------------------- header comment (R3.5)

_HEADER = re.compile(rb"\A(<\?xml[^>]*\?>\s*)<!--.*?-->\s*", re.S)


def strip_header(src: Path, dst: Path) -> None:
    """Copy `src` to `dst` without netconvert's leading generated-on comment.

    The same rule as M2's `strip_header_comment` (sim/tools/build_golden.py), applied to the file's head
    only and then streamed, because a region network is too large to hold as one string.
    """
    with open(src, "rb") as f:
        head = b""
        while b"-->" not in head:
            chunk = f.read(1 << 16)
            if not chunk:
                break
            head += chunk
            if len(head) > _HEAD_LIMIT:
                raise InconsistentOutput(f"{src.name}: no end of the header comment in the first {_HEAD_LIMIT} bytes")
        new_head, n = _HEADER.subn(rb"\1", head, count=1)
        if n != 1:
            raise InconsistentOutput(f"{src.name} does not start with an XML declaration and a comment")
        with open(dst, "wb") as out:
            out.write(new_head)
            while chunk := f.read(1 << 20):
                out.write(chunk)


_NET_TAG = re.compile(rb"<net\s[^>]*>", re.S)


def net_root_attributes(path: Path) -> dict[str, str]:
    """Attributes of the `<net>` element, read from the head of the file."""
    with open(path, "rb") as f:
        head = f.read(_HEAD_LIMIT)
    m = _NET_TAG.search(head)
    if not m:
        raise InconsistentOutput(f"{path.name} has no <net> element in its head")
    return {k.decode(): v.decode() for k, v in re.findall(rb'(\w[\w.:-]*)="([^"]*)"', m.group(0))}


def assert_lefthand(path: Path) -> None:
    """The build stops unless the network says lefthand="true" (M3 design §11; D8; P4)."""
    attrs = net_root_attributes(path)
    if attrs.get("lefthand") != "true":
        raise InconsistentOutput(f"{path.name} is not a left-hand network: <net lefthand={attrs.get('lefthand')!r}>")
