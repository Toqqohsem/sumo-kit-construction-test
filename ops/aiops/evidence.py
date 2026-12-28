"""Writes and checks the entries of an evidence file (docs/60-evidence/). evidence.sh calls it; standard library only.

An entry is made from its record: `E<n>.json` and `E<n>.log` in ~/.aiops/evidence/<worktree>/<file>/. The same record
always gives the same entry, so `check` finds any entry that was edited by hand. It is a guardrail, not a wall: the logs
belong to the same Linux user as the agents.
"""

import collections
import fcntl
import hashlib
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

WHOLE = 20        # output of up to this many lines is shown whole
TAIL_OK = 20      # else the last lines: test runners put their summary there
TAIL_FAILED = 60  # a failure needs more
WIDTH = 400       # a longer line is cut
NOT_CODE = ("docs/", "kiro-runs/")  # what a job writes about its runs is not the code they ran on
ENTRY = re.compile(r"^<!-- evidence (E[1-9][0-9]*) -->\n.*?^<!-- /evidence \1 -->$", re.MULTILINE | re.DOTALL)
MARKER = re.compile(r"^<!-- /?evidence ", re.MULTILINE)
ANSI = re.compile(r"\x1b\[[0-?]*[ -/]*[@-~]")

HEADER = """# {title}: evidence (stage 60)

`ops/aiops/evidence.sh` ran every command below and wrote its entry. Do not edit an entry: `jobs.sh commit` compares each one with its log.

- **Exit code:** the command's own. A pipeline's is that of the last part that failed.
- **Code:** a fingerprint of every file outside `docs/` and `kiro-runs/`, with uncommitted changes. Two entries with the same one ran on the same code.
- **Output:** whole up to {whole} lines, else the last {ok} ({failed} after a failure). Colour codes and blanks at line ends are left out, and a line over {width} characters is cut. The SHA-256 is of the full log, kept on the host that ran it.
"""


def git(root: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-C", str(root), *args], capture_output=True, check=False)


def code_id(root: Path) -> str:
    """A fingerprint of the worktree's tracked and new files outside NOT_CODE: their paths and contents."""
    listed = git(root, "ls-files", "-z", "--cached", "--others", "--exclude-standard", "--deduplicate")
    if listed.returncode != 0:
        sys.exit("evidence: git ls-files failed: " + listed.stderr.decode(errors="replace").strip())
    total = hashlib.sha256()
    for name in sorted(n for n in listed.stdout.decode(errors="surrogateescape").split("\0") if n):
        path = root / name
        if name.startswith(NOT_CODE) or not (path.is_symlink() or path.is_file()):
            continue
        content = str(path.readlink()).encode() if path.is_symlink() else path.read_bytes()
        total.update(name.encode(errors="surrogateescape") + b"\0" + hashlib.sha256(content).digest())
    return total.hexdigest()[:12]


def read(path: Path) -> str:
    return path.read_bytes().decode("utf-8", errors="replace")  # read_text would turn a carriage return into a new line


def store_of(root: Path, doc: str) -> Path:
    return Path.home() / ".aiops" / "evidence" / root.name / Path(doc).stem


def number(entry: str) -> int:
    return int(entry[1:])


def render(record: dict, log: Path) -> str:
    """The entry of one record, from its log as it is on disk."""
    digest, count = hashlib.sha256(), 0
    keep = TAIL_OK if record["exit"] == 0 else TAIL_FAILED
    last: collections.deque[str] = collections.deque(maxlen=max(WHOLE, keep))
    with log.open("rb") as f:
        for raw in f:
            digest.update(raw)
            count += 1
            line = ANSI.sub("", raw.decode("utf-8", errors="replace")).rstrip().replace("\0", "")
            line = line.rsplit("\r", 1)[-1].rstrip()  # a progress bar redraws its line: keep the last state
            last.append(line if len(line) <= WIDTH else line[:WIDTH] + " [line cut]")
    shown = list(last) if count <= WHOLE else list(last)[-keep:]
    body = [f"$ {record['command']}", *shown]
    body = [" " + line if MARKER.match(line) else line for text in body for line in text.split("\n")]
    fence = "`" * max([3] + [len(m) + 1 for line in body for m in re.findall(r"`{3,}", line)])
    what = "no output" if count == 0 else f"{count} line{'s' if count != 1 else ''}"
    what += "" if count == len(shown) else f", the last {len(shown)} shown"
    when = record["started"].replace("T", " ").replace("Z", " UTC")
    return "\n".join([
        f"<!-- evidence {record['id']} -->",
        (f"**{record['id']}: exit {record['exit']}** · {when} · {record['seconds']} s · commit `{record['commit'][:12]}` "
         f"· code `{record['code']}` · {what} · SHA-256 `{digest.hexdigest()}`"),
        "",
        fence,
        *body,
        fence,
        f"<!-- /evidence {record['id']} -->",
    ])


def add(root: Path, doc: str, log: str, rc: str, started: str, seconds: str, code: str, command: str) -> int:
    store = store_of(root, doc)
    store.mkdir(parents=True, exist_ok=True)
    with (store / "lock").open("w") as lock:  # verifiers may run side by side
        fcntl.flock(lock, fcntl.LOCK_EX)
        path = root / doc
        text = read(path) if path.is_file() else HEADER.format(
            title=path.stem, whole=WHOLE, ok=TAIL_OK, failed=TAIL_FAILED, width=WIDTH)
        used = [number(m) for m in ENTRY.findall(text)] + [number(p.stem) for p in store.glob("E*.json")]
        record = {"id": f"E{max(used, default=0) + 1}", "command": command, "exit": int(rc), "started": started,
                  "seconds": int(seconds), "commit": git(root, "rev-parse", "HEAD").stdout.decode().strip(), "code": code}
        kept = store / f"{record['id']}.log"
        shutil.copyfile(log, kept)
        entry = render(record, kept)
        (store / f"{record['id']}.json").write_text(json.dumps(record, indent=1) + "\n", encoding="utf-8")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text.rstrip("\n") + "\n\n" + entry + "\n", encoding="utf-8", newline="\n")
    print(entry)
    print(f"evidence: {record['id']} added to {doc}; full log {kept}")
    return 0


def check(file: str) -> int:
    path = Path(file).resolve()
    top = git(path.parent, "rev-parse", "--show-toplevel")
    if top.returncode != 0 or not path.is_file():
        print(f"evidence check: no such file in a git worktree: {file}")
        return 1
    root = Path(top.stdout.decode().strip()).resolve()
    doc = path.relative_to(root).as_posix()
    store, text = store_of(root, doc), read(path)
    # Entries of earlier batches, or of the other side of a merge, need no log here: a commit already holds them.
    committed = "".join(git(root, "show", f"{ref}:{doc}").stdout.decode("utf-8", errors="replace")
                        for ref in ("HEAD", "MERGE_HEAD"))
    now, problems, seen, same = code_id(root), [], [], 0
    for m in ENTRY.finditer(text):
        name, entry = m.group(1), m.group(0)
        record_file, log = store / f"{name}.json", store / f"{name}.log"
        seen.append(name)
        has_log = record_file.is_file() and log.is_file()
        if has_log and entry == render(json.loads(read(record_file)), log):
            how = "matches its log"
        elif entry in committed:
            how = "as committed"
        else:
            how = "EDITED, or its log changed" if has_log else "NO LOG on this host, and in no commit"
            problems.append(f"{name}: {how}")
        first = entry.split("\n", 2)[1]
        current = f"code `{now}`" in first
        same += current
        exit_code = re.match(r"\*\*E[0-9]+: (exit [0-9]+)\*\*", first)
        print(f"{name}\t{exit_code.group(1) if exit_code else '?'}\t{'code as now' if current else 'other code'}\t{how}")
    if len(MARKER.findall(text)) != 2 * len(seen):
        problems.append("an entry's first or last line is missing or changed")
    left_out = sorted((p for p in store.glob("E*.json") if p.stem not in seen), key=lambda p: number(p.stem))
    for p in left_out:
        record = json.loads(read(p))
        print(f"{p.stem}\texit {record['exit']}\tNOT IN THE FILE\t{record['command'][:120]!r}")
    for line in problems:
        print(f"problem: {line}")
    print(f"evidence check: {doc}: {len(seen)} entries, {same} on the code as it is now, {len(left_out)} recorded run(s) "
          f"not in the file, {len(problems)} problem(s)")
    return 1 if problems else 0


def main(argv: list[str]) -> int:
    if argv[:1] == ["code-id"] and len(argv) == 2:
        print(code_id(Path(argv[1])))
        return 0
    if argv[:1] == ["payload"] and len(argv) == 2:  # the tool call guard.py reads
        print(json.dumps({"tool_name": "execute_bash", "tool_input": {"command": argv[1]}}))
        return 0
    if argv[:1] == ["add"] and len(argv) == 9:
        return add(Path(argv[1]).resolve(), *argv[2:])
    if argv[:1] == ["check"] and len(argv) == 2:
        return check(argv[1])
    print("evidence.py is run by evidence.sh", file=sys.stderr)
    return 64


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
