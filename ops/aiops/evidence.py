"""Writes and checks the entries of an evidence file (docs/60-evidence/). evidence.sh calls it; standard library only.

Each run has a record in ~/.aiops/evidence/<worktree>/<file>/: `E<n>.json` (the command, the commit, the exit code),
`E<n>.log` (the full output) and `E<n>.md` (the entry as it was written). `check` compares the file with E<n>.md, so a
later change to how entries look never makes an old one wrong. It is a guardrail, not a wall: the records belong to the
same Linux user as the agents.
"""

import collections
import fcntl
import hashlib
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import time
from pathlib import Path

WHOLE = 20        # output of up to this many lines is shown whole
TAIL_OK = 20      # else the last lines: test runners put their summary there
TAIL_FAILED = 60  # a failure needs more
WIDTH = 400       # a longer line is cut
NOT_CODE = ("docs/", "kiro-runs/")  # what a job writes about its runs is not the code they ran on
ENTRY = re.compile(r"^<!-- evidence (E[1-9][0-9]*) -->\n.*?^<!-- /evidence \1 -->$", re.MULTILINE | re.DOTALL)
MARKER = re.compile(r"^<!-- /?evidence (?:E([1-9][0-9]*))?", re.MULTILINE)
IMAGE = re.compile(r"\bsimkit:[A-Za-z0-9_.-]+")  # the local image that commands build and run under a fixed tag
IMAGES = re.compile(r" · image `(\S+) (\S+)`( built)?")  # ... and as an entry's result line names it
RESULT = re.compile(r"^\*\*(E[0-9]+): exit ([0-9]+)\*\* · ", re.MULTILINE)  # an entry's result line, as render writes it
ANSI = re.compile(r"\x1b\[[0-?]*[ -/]*[@-~]")

HEADER = """# {title}: evidence (stage 60)

`ops/aiops/evidence.sh` ran every command below and wrote its entry. Do not edit an entry: `jobs.sh commit` compares each one with its record.

- **Exit code:** the command's own. A pipeline's is that of the last part that failed.
- **Code:** a fingerprint of every file outside `docs/` and `kiro-runs/`, with uncommitted changes. Two entries with the same one ran on the same code.
- **Image:** the ID that a `simkit` tag in the command had after the run, since the fingerprint does not cover images. `built` means that the command built it.
- **Output:** whole up to {whole} lines, else the last {ok} ({failed} after a failure). Colour codes and blanks at line ends are left out, and a line over {width} characters is cut. The SHA-256 is of the full log, kept on the host that ran it.
"""


def git(root: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-C", str(root), *args], capture_output=True, check=False)


def read(path: Path) -> str:
    return path.read_bytes().decode("utf-8", errors="replace")  # read_text would turn a carriage return into a new line


def write(path: Path, text: str, store: Path) -> None:
    """All of it or nothing: a run that is stopped here must not leave half a file."""
    new = store / f"new-{os.getpid()}"
    new.write_bytes(text.encode("utf-8", errors="replace"))
    path.parent.mkdir(parents=True, exist_ok=True)
    shutil.move(new, path)


def code_id(root: Path) -> str:
    """A fingerprint of the worktree's tracked and new files outside NOT_CODE: their paths, modes and contents."""
    listed = git(root, "ls-files", "-z", "--cached", "--others", "--exclude-standard", "--deduplicate")
    if listed.returncode != 0:
        sys.exit("evidence: git ls-files failed: " + listed.stderr.decode(errors="replace").strip())
    if b"could not open directory" in listed.stderr:  # git leaves its files out and carries on
        sys.exit("evidence: " + listed.stderr.decode(errors="replace").strip() + " (a container that ran as root?)")
    total = hashlib.sha256()
    for name in sorted(n for n in listed.stdout.decode(errors="surrogateescape").split("\0") if n):
        path = root / name
        if name.startswith(NOT_CODE):
            continue
        try:
            if path.is_symlink():
                kind, content = b"l", str(path.readlink()).encode(errors="surrogateescape")
            elif path.is_file():
                kind, content = b"x" if path.stat().st_mode & 0o100 else b"-", path.read_bytes()
            else:
                continue
        except FileNotFoundError:
            continue  # gone since git listed it
        except OSError as e:
            sys.exit(f"evidence: cannot read {name!r} ({e.strerror}); a container that ran as root may have left it")
        total.update(name.encode(errors="surrogateescape") + b"\0" + kind + hashlib.sha256(content).digest())
    return total.hexdigest()[:12]


def builds(command: str, tag: str) -> bool:
    """Whether the command builds the image, and stops if that fails. Only a chain of `&&` does: after `;`, a new line or
    `||`, a build that failed would leave the old image to run. When in doubt, no."""
    joined = re.sub(r"(&&|\|)[ \t]*\n\s*", r"\1 ", command.replace("\\\n", " ")).strip()  # a chain may go on over lines
    lexer = shlex.shlex(joined, posix=True, punctuation_chars="();<>|&\n")
    lexer.whitespace, lexer.whitespace_split, lexer.commenters = " \t\r", True, ""
    try:
        words = list(lexer)
    except ValueError:
        return False
    steps: list[list[str]] = [[]]
    for word in words:
        if not word or set(word) - set("();<>|&\n"):
            steps[-1].append(word)
        elif word.strip("()") in ("", "&&", "|"):
            # `echo $(docker build ...)` goes on after a build that failed: what `$(` opens is no step of the chain
            steps.append(["$("] if "(" in word and steps[-1] and steps[-1][-1].endswith("$") else [])
        elif not re.fullmatch(r"&?[<>]+&?", word):  # a redirection
            return False
    first = next((step for step in steps if any(tag in word for word in step)), [])  # a run before the build had the old one
    return bool(re.match(r"docker (?:image |buildx )?build ", " ".join(first))) and any(
        first[k:k + 2] in (["-t", tag], ["--tag", tag]) or word == f"--tag={tag}" for k, word in enumerate(first))


def images(command: str) -> str:
    """The images the command names, for its entry's result line: a stale one is not the code of the fingerprint."""
    text = ""
    for tag in sorted(set(IMAGE.findall(command))):
        try:
            asked = subprocess.run(["docker", "image", "inspect", "--format", "{{.Id}}", tag], capture_output=True,
                                   text=True, timeout=60, check=False)
            found = re.fullmatch(r"sha256:([0-9a-f]{12})[0-9a-f]*", asked.stdout.strip())
        except (OSError, subprocess.TimeoutExpired):
            found = None
        text += f" · image `{tag} {found[1] if found else 'unknown'}`{' built' if builds(command, tag) else ''}"
    return text


def store_of(root: Path, doc: str) -> Path:
    return Path.home() / ".aiops" / "evidence" / root.name / Path(doc).stem


def number(entry: str) -> int:
    return int(entry[1:])


def records(store: Path) -> list[dict]:
    return sorted((json.loads(read(p)) for p in store.glob("E*.json")), key=lambda r: number(r["id"]))


class Lock:
    """One writer at a time in a store: verifiers may run side by side."""

    def __init__(self, store: Path):
        store.mkdir(parents=True, exist_ok=True)
        self.file = (store / "lock").open("w")

    def __enter__(self):
        fcntl.flock(self.file, fcntl.LOCK_EX)

    def __exit__(self, *_):
        self.file.close()


def digest_of(log: Path) -> str:
    total = hashlib.sha256()
    with log.open("rb") as f:
        while block := f.read(1 << 20):
            total.update(block)
    return total.hexdigest()


def render(record: dict, log: Path) -> str:
    count, keep = 0, TAIL_OK if record["exit"] == 0 else TAIL_FAILED
    last: collections.deque[str] = collections.deque(maxlen=max(WHOLE, keep))
    with log.open("rb") as f:
        for raw in f:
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
         f"· code `{record['code']}`{record['images']} · {what} · SHA-256 `{record['sha256']}`"),
        "",
        fence,
        *body,
        fence,
        f"<!-- /evidence {record['id']} -->",
    ])


def begin(root: Path, doc: str, command: str) -> int:
    """Records that a run starts, and prints where its log goes. A run that is killed leaves this record behind."""
    store, code = store_of(root, doc), code_id(root)
    command = command.encode("utf-8", errors="replace").decode("utf-8")
    with Lock(store):
        text = read(root / doc) if (root / doc).is_file() else ""
        used = [int(n) for n in MARKER.findall(text) if n] + [number(r["id"]) for r in records(store)]
        name = f"E{max(used, default=0) + 1}"
        record = {"id": name, "command": command, "started": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                  "commit": git(root, "rev-parse", "HEAD").stdout.decode().strip(), "code": code, "exit": None}
        write(store / f"{name}.json", json.dumps(record, indent=1) + "\n", store)
    print(store / f"{name}.log")
    return 0


def end(root: Path, doc: str, log: str, rc: str, seconds: str) -> int:
    store, path, kept = store_of(root, doc), root / doc, Path(log)
    record = json.loads(read(kept.with_suffix(".json")))
    final = store / f"new-{os.getpid()}"
    shutil.copyfile(kept, final)
    final.replace(kept)  # a child the command left running still writes to the old file, not to this one
    record.update(exit=int(rc), seconds=int(seconds), sha256=digest_of(kept), images=images(record["command"]))
    entry = render(record, kept)
    with Lock(store):
        text = read(path) if path.is_file() else HEADER.format(title=path.stem, whole=WHOLE, ok=TAIL_OK,
                                                               failed=TAIL_FAILED, width=WIDTH)
        write(kept.with_suffix(".md"), entry, store)
        write(kept.with_suffix(".json"), json.dumps(record, indent=1) + "\n", store)
        write(path, text.rstrip("\n") + "\n\n" + entry + "\n", store)
    print(entry)
    print(f"evidence: {record['id']} added to {doc}; full log {kept}")
    return 0


def locate(file: str) -> tuple[Path, str]:
    path = Path(file).resolve()
    top = git(path.parent, "rev-parse", "--show-toplevel") if path.is_file() else None
    if top is None or top.returncode != 0:
        sys.exit(f"evidence check: no such file in a git worktree: {file}")
    root = Path(top.stdout.decode().strip()).resolve()
    return root, path.relative_to(root).as_posix()


def committed(root: Path, doc: str, *refs: str) -> str:
    return "".join(git(root, "show", f"{ref}:{doc}").stdout.decode("utf-8", errors="replace") for ref in refs)


def result_line(entry: str) -> str:
    return entry.split("\n", 2)[1]


def built_on(entries: list[str], now: str) -> set[tuple[str, str]]:
    """The images, as (tag, ID), that these entries built from the code as it is now."""
    lines = [line for line in map(result_line, entries) if f"code `{now}`" in line and ": exit 0** " in line]
    return {(tag, image) for line in lines for tag, image, here in IMAGES.findall(line) if here and image != "unknown"}


def ran_on(entry: str, command: str, now: str, built: set[tuple[str, str]]) -> str:
    """What `check` says about the code an entry ran on."""
    if f"code `{now}`" not in result_line(entry):
        return "other code"
    if any(not here and (tag, image) not in built for tag, image, here in IMAGES.findall(result_line(entry))):
        return "image not built on this code"
    unseen = [folder for folder in NOT_CODE if folder in command]
    return "code as now" + (f", {' and '.join(unseen)} not compared" if unseen else "")


def check(file: str) -> int:
    root, doc = locate(file)
    store, text, now = store_of(root, doc), read(root / doc), code_id(root)
    # Entries of earlier batches, or of the other side of a merge, need no record here: a commit already holds them.
    old = committed(root, doc, "HEAD", "MERGE_HEAD")
    problems, seen, same = [], [], 0
    built = built_on([m.group(0) for m in ENTRY.finditer(text)], now)
    commands = {r["id"]: r["command"] for r in records(store)}
    for m in ENTRY.finditer(text):
        name, entry = m.group(1), m.group(0)
        kept, log = store / f"{name}.md", store / f"{name}.log"
        seen.append(name)
        command = entry.partition("\n$ ")[2].split("\n")[0]  # without its record, the first line is all that is sure
        if kept.is_file() and entry == read(kept):
            command = commands.get(name, command)
            how = "as recorded; its log was deleted"
            if log.is_file():
                how = "as recorded"
                if f"SHA-256 `{digest_of(log)}`" not in entry:
                    problems.append(f"{name}: its log changed after the run")
        elif entry in old:
            how = "as committed"
        else:
            how = "EDITED" if kept.is_file() else "NO RECORD on this host, and in no commit"
            problems.append(f"{name}: {how}")
        result = RESULT.search(entry)
        code = ran_on(entry, command, now, built)
        same += code.startswith("code as now")
        print(f"{name}\t{'exit ' + result.group(2) if result else '?'}\t{code}\t{how}")
    outside, outside_old = ENTRY.sub("", text), ENTRY.sub("", old)  # what a commit already holds is not this change's
    problems += [f"an entry's first or last line is missing or changed; this one stands alone: {line}"
                 for line in outside.split("\n") if MARKER.match(line) and line not in outside_old.split("\n")]
    problems += [f"{m.group(1)}: a result outside an entry" for m in RESULT.finditer(outside)
                 if m.group(0) not in outside_old]
    left_out = [r for r in records(store) if r["id"] not in seen]
    for r in left_out:
        result = "did not finish" if r["exit"] is None else f"exit {r['exit']}"
        print(f"NOT IN THE FILE\t{r['id']}\t{result}\t{r['command'][:120]!r}")
    for line in problems:
        print(f"problem: {line}")
    print(f"evidence check: {doc}: {len(seen)} entries, {same} on the code as it is now ({now}), {len(left_out)} recorded "
          f"run(s) not in the file, {len(problems)} problem(s)")
    return 1 if problems else 0


def drop(root: Path) -> int:
    """After jobs.sh discard: sets aside the records of runs that no commit holds, so check stops listing them."""
    for store in [p.parent for p in (Path.home() / ".aiops" / "evidence" / root.name).glob("*/lock")]:
        old = committed(root, f"docs/60-evidence/{store.name}.md", "HEAD")
        for r in records(store):
            if f"<!-- evidence {r['id']} -->" not in old:
                for p in store.glob(f"{r['id']}.*"):
                    p.rename(store / f"discarded-{time.time_ns()}-{p.name}")
    return 0


def main(argv: list[str]) -> int:
    if argv[:1] == ["payload"] and len(argv) == 2:  # the tool call guard.py reads
        print(json.dumps({"tool_name": "execute_bash", "tool_input": {"command": argv[1]}}))
        return 0
    if argv[:1] == ["begin"] and len(argv) == 4:
        return begin(Path(argv[1]).resolve(), *argv[2:])
    if argv[:1] == ["end"] and len(argv) == 6:
        return end(Path(argv[1]).resolve(), *argv[2:])
    if argv[:1] == ["check"] and len(argv) == 2:
        return check(argv[1])
    if argv[:1] == ["drop"] and len(argv) == 2:
        return drop(Path(argv[1]).resolve())
    print("evidence.py is run by evidence.sh and jobs.sh", file=sys.stderr)
    return 64


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
