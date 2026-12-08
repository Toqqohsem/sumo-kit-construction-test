"""PreToolUse guard for every agent on the AIOps host (Claude Code and Kiro). Standard library only.

Both tools pass the tool call as JSON on stdin. This reads the shell command, splits it into simple commands, and
exits 2, with the reason on stderr, when a command could:
- reach AWS or the instance metadata service;
- write to git, configure git, or make git run a program. Every git write the loop makes goes through
  ops/aiops/jobs.sh (commit, merge-main, push), which agents call as a script;
- merge, approve, or change the repository's settings, secrets or labels on GitHub, or use the `kiro` label;
- read credentials, change the host's services, or start an agent itself or with every tool trusted;
- run another program through sed, awk, rg, sort, tar or find -delete.

It looks inside `sh -c` (and `bash -lc`...), `env -S`, `$(...)`, backticks, `find -exec`, wrapper programs, and
heredocs: a quoted heredoc's body is data; an unquoted one's substitutions run; a heredoc fed to a shell is a
script. GitHub rules look at gh's subcommand and flags, so titles and bodies may say anything.

It is a guardrail, not a wall: the walls are no AWS credentials on the host and branch protection on `main`
(ops/aiops/README.md, "Safety").
"""

import json
import os
import re
import shlex
import sys

SHELLS = {"sh", "bash", "dash", "zsh"}
# Wrappers and the options of theirs that take a separate argument.
WRAPPERS = {"env": {"-u", "--unset", "-C", "--chdir"},
            "timeout": {"-s", "--signal", "-k", "--kill-after"},
            "nice": {"-n", "--adjustment"}, "ionice": {"-c", "-n", "-p", "-t"}, "nohup": set(), "command": set(),
            "exec": {"-a"}, "stdbuf": {"-i", "-o", "-e"}, "time": {"-f", "-o"}, "builtin": set(),
            "xargs": {"-a", "-d", "-E", "-I", "-L", "-n", "-P", "-s", "--arg-file", "--delimiter", "--max-args"}}
FORBIDDEN_PROGRAMS = {
    "aws": "the aws CLI: no agent calls AWS (AGENTS §1)",
    "kiro-cli": "starting an agent directly (use ops/aiops/jobs.sh)",
    "claude": "starting an agent directly",
    "sudo": "changing the host", "su": "changing the host", "doas": "changing the host",
    "systemctl": "changing the host's services",
    "systemd-run": "starting host units directly (use ops/aiops/jobs.sh)",
    "loginctl": "changing the host", "crontab": "changing the host", "at": "scheduling on the host",
}
# Read-only git subcommands any agent may run. Writes go through ops/aiops/jobs.sh.
GIT_READ = {"status", "diff", "log", "show", "ls-files", "ls-tree", "rev-parse", "rev-list", "fetch", "blame", "grep",
            "describe", "cat-file", "merge-base", "shortlog", "name-rev", "for-each-ref", "restore"}
GIT_RUNS_PROGRAM = ("--upload-pack", "--receive-pack", "--open-files-in-pager", "--output", "--ext-diff", "--exec",
                    "--textconv", "--filters")
GIT_BRANCH_READ = {"--list", "-l", "-a", "--all", "-r", "--remotes", "--show-current", "-v", "-vv", "--contains",
                   "--merged", "--no-merged", "--format", "--sort"}
CREDENTIALS = re.compile(r"secrets?\.env|\.credentials\.json|gh/host|\.aws/|\.ssh/|\.git-credentials|"
                         r"\.docker/config\.json|\.local/share/kiro|CLAUDE_CODE_OAUTH_TOKEN|ANTHROPIC_API_KEY|"
                         r"ANTHROPIC_AUTH_TOKEN|AWS_SECRET|AWS_SESSION_TOKEN|"
                         r"/\.(?:aiops|claude|config|ssh|kiro|aws|docker|local)/[^\s]*[*?\[]|"
                         r"(?:~|\$HOME|\$\{HOME\}|/home/[^/\s]+)/\.[A-Za-z]*[*?\[]")
TEXT = [  # over the whole command text; rare enough in titles and bodies to keep this simple
    (re.compile(r"169\.254\.169\.254|fd00:ec2::254"), "the instance metadata service"),
    (re.compile(r"--trust-all-tools|--dangerously-skip-permissions|bypassPermissions"), "trusting every tool"),
]
HOME_TARGETS = re.compile(r"^(?:/|~/?|\$HOME/?|\$\{HOME\}/?|/home/?|/home/[^/]+/?|/root/?)$")
SUBSTITUTION = re.compile(r"\$\(([^()]*)\)|`([^`]*)`")
SHELL_C = re.compile(r"^-[A-Za-z]*c[A-Za-z]*$")


# ---------------------------------------------------------------- heredocs (quote-aware)

def _unquoted_heredocs(text: str):
    """(start of `<<`, end of its line, delimiter, quoted?) for every `<<` that is outside quotes."""
    i, quote, n = 0, None, len(text)
    while i < n:
        c = text[i]
        if quote:
            if c == "\\" and quote == '"':
                i += 2
                continue
            if c == quote:
                quote = None
        elif c == "\\":
            i += 2
            continue
        elif c in "'\"":
            quote = c
        elif text.startswith("<<", i) and not text.startswith("<<<", i):
            m = re.match(r"<<-?\s*(['\"]?)([A-Za-z_][A-Za-z0-9_]*)\1", text[i:])
            if m:
                eol = text.find("\n", i)
                yield i, (n if eol < 0 else eol), m.group(2), bool(m.group(1))
                i += m.end()
                continue
        i += 1


def strip_heredocs(text: str) -> str:
    """Replace each heredoc body: a quoted one's with nothing (it is data); an unquoted one's with the commands its
    `$(...)` and backticks would run; a body fed to a shell stays whole (it is a script)."""
    out, pos = [], 0
    for start, eol, delim, quoted in _unquoted_heredocs(text):
        if start < pos or eol >= len(text):
            continue
        end = re.compile(rf"^\s*{re.escape(delim)}\s*$", re.M).search(text, eol + 1)
        if not end:
            continue
        line, body = text[text.rfind("\n", 0, start) + 1:eol], text[eol + 1:end.start()]
        feeds_shell = re.search(r"(?:^|[\s;&|(])(?:sh|bash|dash|zsh)(?:\s+-[A-Za-z]+)?\s*<<|\|\s*(?:sh|bash|dash|zsh)\b",
                                line)
        if feeds_shell:
            keep = body
        elif quoted:
            keep = ""
        else:
            keep = "\n".join((m.group(1) or m.group(2) or "") for m in SUBSTITUTION.finditer(body))
        out.append(text[pos:eol + 1] + keep + "\n")
        pos = end.end()
    out.append(text[pos:])
    return "".join(out)


# ---------------------------------------------------------------- splitting into simple commands

def simple_commands(text: str, depth: int = 0):
    """Every simple command (argv list) in `text`, including those inside shells, env -S, $(...), find -exec."""
    if depth > 4:
        return
    text = strip_heredocs(text.replace("\\\n", " "))
    for m in SUBSTITUTION.finditer(text):
        yield from simple_commands(m.group(1) or m.group(2) or "", depth + 1)
    lexer = shlex.shlex(text, posix=True, punctuation_chars="();<>|&\n")
    lexer.whitespace = " \t\r"
    lexer.whitespace_split = True
    lexer.commenters = ""
    argv: list[str] = []
    for token in lexer:  # raises ValueError on an unbalanced quote
        if token and set(token) <= set(";&|\n()"):
            if argv:
                yield from _unwrap(argv, depth)
            argv = []
        else:
            argv.append(token)
    if argv:
        yield from _unwrap(argv, depth)


def _unwrap(argv: list[str], depth: int):
    """Skip VAR=value assignments and wrappers; recurse into shells' -c scripts, env -S strings and find -exec."""
    i = 0
    while i < len(argv):
        word = argv[i]
        if re.match(r"^[A-Za-z_][A-Za-z0-9_]*=", word):
            if word.startswith(("GIT_", "BASH_ENV=", "ENV=", "LD_PRELOAD=", "PROMPT_COMMAND=", "PAGER=",
                                "EDITOR=", "VISUAL=")):
                yield ["__forbidden_env__", word]
            i += 1
            continue
        name = os.path.basename(word)
        if name == "env":
            j = i + 1
            while j < len(argv):
                a = argv[j]
                if a in ("-S", "--split-string") and j + 1 < len(argv):
                    yield from simple_commands(argv[j + 1], depth + 1)
                    return
                if a.startswith("-S") and len(a) > 2:
                    yield from simple_commands(a[2:], depth + 1)
                    return
                if a.startswith("--split-string="):
                    yield from simple_commands(a.split("=", 1)[1], depth + 1)
                    return
                if not a.startswith("-") and not re.match(r"^[A-Za-z_][A-Za-z0-9_]*=", a):
                    break
                j += 2 if a in WRAPPERS["env"] else 1
            i = j
            continue
        if name in WRAPPERS:
            takes = WRAPPERS[name]
            i += 1
            while i < len(argv) and (argv[i].startswith("-") or (name == "timeout" and re.match(r"^\d", argv[i]))
                                     or re.match(r"^[A-Za-z_][A-Za-z0-9_]*=", argv[i])):
                i += 2 if argv[i] in takes else 1
            continue
        if name in SHELLS:
            for k in range(i + 1, len(argv)):
                if SHELL_C.match(argv[k]):
                    yield from simple_commands(argv[k + 1] if k + 1 < len(argv) else "", depth + 1)
                    return
        if name == "find":
            for j, a in enumerate(argv):
                if a in ("-exec", "-execdir", "-ok", "-okdir"):
                    end = next((k for k in range(j + 1, len(argv)) if argv[k] in (";", "\\;", "+")), len(argv))
                    if argv[j + 1:end]:
                        yield from _unwrap(argv[j + 1:end], depth + 1)
        yield argv[i:]
        return


# ---------------------------------------------------------------- per-program rules

def _git_problem(argv: list[str]) -> str | None:
    args = argv[1:]
    while args and args[0].startswith("-"):  # git's global options come before the subcommand
        opt = args.pop(0)
        if opt == "-C" and args:
            args.pop(0)
            continue
        return f"git global option {opt} (configuration and paths can run commands)"
    if not args:
        return None
    sub, rest = args[0], args[1:]
    for a in rest:
        if a.startswith(GIT_RUNS_PROGRAM) or (sub == "grep" and a.startswith("-O")):
            return f"git {sub} {a.split('=')[0]} (it runs or writes outside git's control)"
    if sub in GIT_READ:
        return None
    if sub == "checkout":
        return None if rest[:1] == ["--"] else "git checkout of a branch or commit (restore files with `checkout --`)"
    if sub == "branch":
        listing = "--list" in rest or "-l" in rest
        ok = all(a in GIT_BRANCH_READ or a.startswith(("--format=", "--sort=")) or (listing and not a.startswith("-"))
                 for a in rest)
        return None if ok else "git branch that creates, moves or deletes a branch"
    if sub == "worktree" and rest[:1] == ["list"]:
        return None
    if sub == "stash" and rest[:1] in (["list"], ["show"]):
        return None
    return f"git {sub}: git writes go through ops/aiops/jobs.sh (commit, merge-main, push, worktree)"


def _gh_problem(argv: list[str]) -> str | None:
    words, flags, k = [], [], 1
    while k < len(argv):
        a = argv[k]
        if a in ("-R", "--repo") and k + 1 < len(argv):
            k += 2
            continue
        if a.startswith("-"):
            flags.append(a)
            if "=" not in a and k + 1 < len(argv) and not argv[k + 1].startswith("-"):
                flags.append(argv[k + 1])
                k += 2
                continue
        else:
            words.append(a)
        k += 1
    head = words[:2]
    if head[:1] and head[0] in ("auth", "secret", "variable", "ruleset", "ssh-key", "gpg-key", "extension", "alias",
                                "config", "codespace"):
        return f"gh {head[0]}: credentials, settings or extensions"
    if head == ["pr", "merge"] or head == ["pr", "review"]:
        return "merging or reviewing a PR: only Ahmad does"
    if head[:1] == ["repo"] and len(head) > 1 and head[1] in ("delete", "edit", "rename", "archive", "set-default"):
        return "changing the repository"
    if head[:1] == ["label"] and len(head) > 1 and head[1] in ("delete", "edit", "create", "clone"):
        return "changing labels (bootstrap.sh makes them)"
    labels = []
    for i, f in enumerate(flags):
        if f in ("-l", "--label", "--add-label") and i + 1 < len(flags):
            labels += flags[i + 1].split(",")
        elif f.startswith(("--label=", "--add-label=")):
            labels += f.split("=", 1)[1].split(",")
        elif f.startswith("-l") and len(f) > 2:
            labels += f[2:].split(",")
    if "kiro" in [x.strip() for x in labels]:
        return "the `kiro` label: it starts Kiro's cloud agent"
    if head[:1] == ["api"]:
        text = " ".join(argv[1:])
        if re.search(r"(?:-X|--method)[\s=]*['\"]?(DELETE|PUT|PATCH)", text, re.I):
            return "a writing gh api call"
        if re.search(r"/(merges?|protection|collaborators|hooks|keys|rulesets|actions/secrets)\b", text):
            return "a gh api call on merges or settings"
        if "/labels" in text and re.search(r"\bkiro\b", text):
            return "the `kiro` label: it starts Kiro's cloud agent"
    return None


def _program_problem(name: str, argv: list[str]) -> str | None:
    args = argv[1:]
    if name == "cdk" or (name in ("npx", "npm") and "cdk" in args):
        after = args[args.index("cdk") + 1:] if "cdk" in args else args
        if after[:1] and after[0] in ("deploy", "bootstrap", "diff", "destroy"):
            return "cdk deploy/bootstrap/diff/destroy (CLAUDE.md: synth only)"
    if name == "sed":
        for a in args:
            if not a.startswith("-") or a.startswith("-e") or a == "--expression":
                if re.search(r"(?:^|[;{}\s0-9$/,])[ew](?:\s|$)|/[ew]\b|/[ew]\s|^[ew]\s", a):
                    return "sed running a command or writing a file (its e and w commands)"
    if name in ("awk", "gawk", "mawk") and any(re.search(r"\b(system|getline)\b|\|\s*\"", a) for a in args):
        return "awk running a command"
    if name in ("rg", "sort", "tar", "zip", "unzip") and any(
            re.match(r"--?(pre|compress-program|to-command|use-compress-program|checkpoint-action|unzip-command)"
                     r"(?:=|$)", a) or (name == "tar" and a == "-I") for a in args):
        return "an option that runs another program"
    if name == "find" and "-delete" in args:
        return "find -delete"
    if name in SHELLS and not _script_argument(args):
        return "a shell reading its script from standard input (run a script file instead)"
    if name == "rm" and any(a.startswith("-") and "r" in a.lower() for a in args) \
            and any(HOME_TARGETS.match(a) for a in args if not a.startswith("-")):
        return "deleting a home or root folder"
    return None


def _script_argument(args: list[str]) -> bool:
    """Whether a shell's arguments name a script file (redirections and their targets do not count)."""
    skip = False
    for a in args:
        if skip:
            skip = False
            continue
        if re.fullmatch(r"\d*[<>]+&?|&>>?", a):
            skip = True
            continue
        if not a.startswith("-"):
            return True
    return False


def reasons(command: str) -> list[str]:
    out = [why for pattern, why in TEXT if pattern.search(command)]
    try:
        commands = list(simple_commands(command))
    except ValueError as exc:
        return sorted(set(out + [f"cannot parse the command ({exc}); blocked"]))
    for argv in commands:
        name = os.path.basename(argv[0])
        if name == "__forbidden_env__":
            out.append(f"setting {argv[1].split('=')[0]} (it can change what git or the shell runs)")
            continue
        if name in FORBIDDEN_PROGRAMS:
            out.append(FORBIDDEN_PROGRAMS[name])
        problem = (_git_problem(argv) if name == "git" else _gh_problem(argv) if name == "gh"
                   else _program_problem(name, argv))
        if problem:
            out.append(problem)
        if name not in ("gh",) and any(CREDENTIALS.search(a) for a in argv):
            out.append("reading credentials")
        elif name == "gh" and any(CREDENTIALS.search(a) for a in argv if a.startswith(("@", "/", "~", "$"))):
            out.append("reading credentials")
    return sorted(set(out))


def command_of(payload) -> str | None:
    tool_input = payload.get("tool_input") if isinstance(payload, dict) else None
    if isinstance(tool_input, dict):
        for key in ("command", "cmd", "script"):
            if isinstance(tool_input.get(key), str):
                return tool_input[key]
    return None


def main() -> int:
    raw = sys.stdin.read()
    try:
        payload = json.loads(raw) if raw.strip() else {}
    except json.JSONDecodeError:
        print("aiops guard blocked this command: the tool call is not JSON", file=sys.stderr)
        return 2
    command = command_of(payload)
    if command is None:
        tool = payload.get("tool_name") if isinstance(payload, dict) else None
        # The hooks match shell tools only. A shell call whose command cannot be read is blocked (fail closed).
        if tool and re.search(r"bash|shell|pwsh", str(tool), re.I):
            print(f"aiops guard blocked this command: cannot read the command of {tool}", file=sys.stderr)
            return 2
        return 0
    found = reasons(command)
    if found:
        print("aiops guard blocked this command: " + "; ".join(found), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
