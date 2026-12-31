"""PreToolUse guard for every agent on the AIOps host (Claude Code and Kiro). Standard library only.

Both tools pass the tool call as JSON on stdin. This reads the shell command, splits it into simple commands, and
exits 2, with the reason on stderr, when a command could:
- on AWS (Kiro only, through the host's instance role; Ahmad, 8 Dec 2026): go beyond the agent's level, touch
  resources outside `sumo-sim`, run a non-read Athena query, or do what no build or recording step needs and cannot be
  undone: IAM and account changes, assuming roles, printing credentials, secrets or tokens, deploys (GitHub Actions
  deploys), running commands on or changing instances, interrupting runs, deleting (objects, buckets, logs, keys...),
  or opening resources up. Each Kiro agent's hook passes its level: `--aws=full`, `--aws=read` (describe, get, list,
  head, filter, `s3 ls`) or `--aws=none`, the default. Claude Code (tool "Bash") runs no AWS at all;
- run the sim CLI (`sim --stage dev study start|status|rerun-failed|publish`) without full AWS, on another stage, or
  with anything else;
- undo the Kiro job's no-credentials default: code in a job finds no instance credentials (kiro.sh sets
  AWS_EC2_METADATA_DISABLED=true), and only the aws and sim wrappers in ops/aiops/bin reach the role. So `unset`,
  `export -n`, `declare +x`, `env -u` of an AWS_* or AIOPS_* name, `declare -n`, `env -i`, `exec -c`, any AIOPS_*
  setting, and any path into the sim venv (~/.aiops/venvs) are blocked;
- deploy with CDK (only synth and other read-only cdk commands pass);
- read the instance metadata service directly, or read or write AWS configuration (~/.aws) or AWS_* settings;
- write to git, configure git, or make git run a program. Every git write the loop makes goes through
  ops/aiops/jobs.sh (commit, merge-main, push), which agents call as a script;
- merge, approve, or change the repository's settings, secrets or labels on GitHub, or use the `kiro` label;
- read credentials, change the host's services, start an agent itself or with every tool trusted, or start a
  container with the host's network, processes or home folder, or with no memory limit;
- run another program through sed, awk, rg, sort, tar or find -delete.

It looks past shell keywords (`{ cmd; }`, `then cmd`, `do cmd`, `! cmd`) and inside `sh -c` (and `bash -lc`,
`bash -c --`...), `eval`, `env -S`, `$(...)`, `<(...)`, backticks, `find -exec`, common wrapper programs (timeout,
nice, strace, taskset...), and heredocs: a quoted heredoc's body is data; an unquoted one's substitutions run; a
heredoc fed to a shell is a script. Commands nested deeper than it looks are blocked. aws, sim, git and gh fed
arguments by xargs, and any program named through a variable or a substitution, are blocked (fail closed). An `aws`
word inside another program's arguments, followed by a service, is checked as an aws call (against the deny lists, not
the level); a `sim` word followed by `--stage` is checked as a sim call (level included). GitHub rules look at gh's
subcommand and flags, so titles and bodies may say anything.

Every text is read twice: by patterns, which also look inside quotes, and by _Reader, which follows nested quotes,
parentheses and heredocs. What either finds is checked. A text _Reader cannot follow to its end is blocked, and so is
one the guard itself fails on or needs more than CHECK_SECONDS for. What it does not see: a command an alias, `${x@P}`,
`mapfile -C` or `compgen -C` runs, and what bash makes of the lines after a syntax error.

With `--argv <program> <args...>` it checks one aws or sim call instead of a shell command: the wrappers in
ops/aiops/bin run it before they start the real program, at the job's level (AIOPS_AWS_LEVEL), so an aws or sim
started from a script or from code is checked too. A call whose caller chain (`--caller`, the wrapper's parent) holds
an interpreter, such as Python or node, or that does not lead back to the job's kiro.sh (AIOPS_KIRO_SH), came from
code: it gets aws reads at most, and no sim. A call in the background whose shell has already exited counts as such.

It is a guardrail, not a wall: all of a job's agents share one process tree and one Linux user. Code that sets out to
get past it still reaches what the instance role allows: by clearing its environment, calling the metadata service
itself, replacing itself with aws or sim (exec, so no interpreter is left in the chain), or setting AIOPS_AWS_LEVEL and
AIOPS_KIRO_SH for the wrappers. The walls are the role's own IAM policy (ops/aiops/kiro-agents-ec2-policy.json) and
branch protection on `main` (ops/aiops/README.md, "Safety").
"""

import json
import os
import re
import shlex
import sys
import time

SHELLS = {"sh", "bash", "dash", "zsh"}
EVIDENCE = "evidence.sh"  # runs the command after its -c and records it (ops/aiops/evidence.sh)
NAME = re.compile(r"^[a-z0-9][a-z0-9-]*$")
# Wrappers and the options of theirs that take a separate argument.
WRAPPERS = {"env": {"-u", "--unset", "-C", "--chdir"},
            "timeout": {"-s", "--signal", "-k", "--kill-after"},
            "nice": {"-n", "--adjustment"}, "ionice": {"-c", "-n", "-p", "-t"}, "nohup": set(), "command": set(),
            "exec": {"-a"}, "stdbuf": {"-i", "-o", "-e"}, "time": {"-f", "-o"}, "builtin": set(), "setsid": set(),
            "strace": {"-o", "-e", "-p", "-s", "-u", "-E", "-a", "-b", "-I", "-O", "-S", "-X", "-P", "-U"},
            "ltrace": {"-o", "-e", "-p", "-s", "-u", "-a", "-n", "-l", "-L", "-F"}, "taskset": set(), "chrt": set(),
            "unbuffer": set(), "prlimit": {"-p", "--pid", "-o", "--output"}, "rlwrap": set(), "catchsegv": set(),
            "xargs": {"-a", "-d", "-E", "-I", "-L", "-n", "-P", "-s", "--arg-file", "--delimiter", "--max-args"}}
WRAPPER_POSITIONAL = {"timeout", "taskset", "chrt"}  # a duration, CPU mask or priority before the command
POSITIONAL = re.compile(r"^[0-9][0-9a-fA-Fx,.-]*[smhd]?$")
FORBIDDEN_PROGRAMS = {
    "kiro-cli": "starting an agent directly (use ops/aiops/jobs.sh)",
    "claude": "starting an agent directly",
    "sudo": "changing the host", "su": "changing the host", "doas": "changing the host",
    "systemctl": "changing the host's services",
    "systemd-run": "starting host units directly (use ops/aiops/jobs.sh)",
    "loginctl": "changing the host", "crontab": "changing the host", "at": "scheduling on the host",
    "parallel": "running commands it builds itself (GNU parallel)",
}
FORBIDDEN_ENV = re.compile(r"^(GIT_|AWS_(?!REGION=|DEFAULT_REGION=|PAGER=)|AIOPS_|BASH_ENV=|ENV=|LD_PRELOAD=|"
                           r"PROMPT_COMMAND=|PAGER=|EDITOR=|VISUAL=)")
# Names a command may not unset or un-export: they carry the job's no-credentials default and its AWS level. A name
# given through a variable or a pattern is refused too (fail closed).
GUARDED_NAME = re.compile(r"^(?:AWS_(?!(?:REGION|DEFAULT_REGION|PAGER)$)|AIOPS_)|[$`*?\[!{]")
# Read-only git subcommands any agent may run. Writes go through ops/aiops/jobs.sh.
GIT_READ = {"status", "diff", "log", "show", "ls-files", "ls-tree", "rev-parse", "rev-list", "fetch", "blame", "grep",
            "describe", "cat-file", "check-attr", "check-ignore", "merge-base", "shortlog", "name-rev", "for-each-ref", "restore"}
GIT_RUNS_PROGRAM = ("--upload-pack", "--receive-pack", "--open-files-in-pager", "--output", "--ext-diff", "--exec",
                    "--textconv", "--filters")
GIT_LS_REMOTE_READ = {"--heads", "--branches", "--tags", "--refs", "--symref", "--exit-code", "--quiet", "-q"}  # none takes a value
GIT_BRANCH_READ = {"--list", "-l", "-a", "--all", "-r", "--remotes", "--show-current", "-v", "-vv", "-av", "-avv",
                   "--contains", "--no-contains", "--merged", "--no-merged", "--points-at"}
# With one of these, `git branch` lists: a name beside it is a pattern or a commit, never a new branch.
GIT_BRANCH_LISTS = {"--list", "-l", "--contains", "--no-contains", "--merged", "--no-merged", "--points-at"}
# `public.ecr.aws`, Amazon's public image registry, is the one name that ends like the folder and is not it (Ahmad,
# 28 Dec 2026, ticket #72). Only that exact text is let through: `$X.aws/` or `x.aws/` could still be the folder.
CREDENTIALS = re.compile(r"secrets?\.env|\.credentials\.json|gh/host|(?<!public\.ecr)\.aws(?:/|$)|\.ssh/|"
                         r"\.git-credentials|"
                         r"\.docker/config\.json|\.local/share/kiro|CLAUDE_CODE_OAUTH_TOKEN|ANTHROPIC_API_KEY|"
                         r"ANTHROPIC_AUTH_TOKEN|AWS_SECRET|AWS_SESSION_TOKEN|AWS_ACCESS_KEY|AWS_EC2_METADATA|"
                         r"/\.(?:aiops|claude|config|ssh|kiro|aws|docker|local)/[^\s]*[*?\[]|"
                         r"(?:~|\$HOME|\$\{HOME\}|/home/[^/\s]+)/\.[A-Za-z]*[*?\[]")
TEXT = [  # over the whole command text; rare enough in titles and bodies to keep this simple
    (re.compile(r"169\.254\.169\.254|fd00:ec2::254|/latest/(?:meta-data|api/token|dynamic)|instance-data"),
     "the instance metadata service"),
    (re.compile(r"--trust-all-tools|--dangerously-skip-permissions|bypassPermissions"), "trusting every tool"),
]
HOME_TARGETS = re.compile(r"^(?:/|~/?|\$HOME/?|\$\{HOME\}/?|/home/?|/home/[^/]+/?|/root/?)$")
SUBSTITUTION = re.compile(r"\$\(([^()]*)\)|`([^`]*)`|[<>]\(([^()]*)\)")
SHELL_C = re.compile(r"^-[A-Za-z]*c[A-Za-z]*$")


def _inner(m: re.Match) -> str:
    return next((g for g in m.groups() if g is not None), "")


PLAIN_OUTSIDE = re.compile(r"[\"`\\#]|\$[(\[{]|[<>]\(|\(\(|<<")
QUOTED_DATA_PROGRAMS = {"gh", "echo"}  # never evaluate an argument (let, [[, declare, printf -v... do: a[$(...)])
CONTINUATION = re.compile(r"(?<!\\)((?:\\\\)*)\\\n")  # a backslash-newline that is not itself an escaped backslash


def _substitution_text(text: str) -> str:
    """The text to scan for `$(...)`, backticks and `<(...)`. A backtick or `$(...)` inside single quotes is data
    (Ahmad, 9 Dec 2026, ticket #44): `gh issue comment 5 --body 'run `git push` later'`. Read that way only when:
    - the text outside the single-quoted spans is plain: no double quote, backtick, backslash, `#`, `$(`, `$[`, `${`,
      `<(`, `>(`, `((` or `<<`, and no `$'`, so nothing can make a `'` mean anything else and no substitution is left
      outside the spans;
    - every simple command is `gh` or `echo`, with no assignment: some builtins evaluate a quoted array subscript
      (`let 'a[$(...)]'`, `[[ 'a[...]' -eq 0 ]]`, `printf -v 'a[...]'`), which runs the substitution.
    Otherwise, or with an unbalanced quote, the whole text is scanned (fail closed)."""
    spans, i = [], 0
    while (j := text.find("'", i)) >= 0:
        k = text.find("'", j + 1)
        if k < 0:
            return text
        spans.append((j, k))
        i = k + 1
    if not spans or any(j > 0 and text[j - 1] == "$" for j, _ in spans):
        return text
    starts, ends = [0] + [k + 1 for _, k in spans], [j for j, _ in spans] + [len(text)]
    if PLAIN_OUTSIDE.search(" ".join(text[a:b] for a, b in zip(starts, ends))):
        return text
    lexer = shlex.shlex(text, posix=True, punctuation_chars="();<>|&\n")
    lexer.whitespace, lexer.whitespace_split, lexer.commenters = " \t\r", True, ""
    first = True
    try:
        for token in lexer:
            if token and set(token) <= set(";&|\n()"):
                first = True
            elif first:
                if token not in QUOTED_DATA_PROGRAMS:
                    return text
                first = False
    except ValueError:
        return text
    out = list(text)
    for j, k in spans:
        out[j + 1:k] = [c if c == "\n" else " " for c in text[j + 1:k]]
    return "".join(out)


# ---------------------------------------------------------------- heredocs (quote-aware)

def _unquoted_heredocs(text: str):
    """(start of `<<`, end of its line, delimiter, quoted?) for every `<<` that is outside quotes."""
    i, quote, n, word_end = 0, None, len(text), True  # word_end: the last character ends a word
    while i < n:
        c = text[i]
        if quote:
            if c == "\\" and quote == '"':
                i += 2
                continue
            if c == quote:
                quote = None
        elif c == "\\":  # an escaped character, a blank included, continues the word
            i += 2
            word_end = False
            continue
        elif c in "'\"":
            quote = c
        elif c == "#" and word_end:  # a comment: a `<<` in it starts no heredoc
            eol = text.find("\n", i)
            i = n if eol < 0 else eol
            continue
        elif text.startswith("<<", i) and not text.startswith("<<<", i):
            m = re.match(r"<<-?\s*(['\"]?)([A-Za-z_][A-Za-z0-9_]*)\1", text[i:])
            if m:
                eol = text.find("\n", i)
                yield i, (n if eol < 0 else eol), m.group(2), bool(m.group(1))
                i += m.end()
                word_end = False
                continue
        word_end = quote is None and c in " \t\n;&|()"
        i += 1


FEEDS_SHELL = re.compile(r"(?:^|[\s;&|(])(?:sh|bash|dash|zsh)(?:\s+-[A-Za-z]+)?\s*<<|\|\s*(?:sh|bash|dash|zsh)\b")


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
        if FEEDS_SHELL.search(line):
            keep = body
        elif quoted:
            keep = ""
        else:
            keep = "\n".join(_inner(m) for m in SUBSTITUTION.finditer(body))
        out.append(text[pos:eol + 1] + keep + "\n")
        pos = end.end()
    out.append(text[pos:])
    return "".join(out)


# ---------------------------------------------------------------- reading the text the way bash does

class _Reader:
    """Finds what bash would run inside `text`: the commands in `$(...)`, backticks, `<(...)` and unquoted heredocs, at
    any depth of quotes and parentheses. The pattern SUBSTITUTION stops at the first inner parenthesis, and shlex does
    not know that quotes inside `"$(...)"` start afresh, so each can lose a command that bash runs.

    `inner`: the outermost substitutions' commands (reading those again finds the nested ones), and the heredocs a
    shell gets as its script. `flat`: the text with each substitution replaced by a word, and with heredoc bodies and
    comments removed, so that shlex splits what is left as bash does. A text it cannot follow to the end raises
    ValueError, which blocks the command (fail closed). So does a shape bash is known to read in more than one way."""

    WORD = "$__SUBSTITUTION__"  # holds a `$`: a program named by a substitution stays refused
    FILE = "$__OUTPUT_OF__"  # `<(...)`: a file name, whose content the commands inside make
    SUBSCRIPT = re.compile(r"[A-Za-z_][A-Za-z0-9_]*\[")  # of an assignment: a[k]=1
    DECLARE = {"declare", "typeset", "local", "export", "readonly"}  # their arguments may be assignments
    BARE = re.compile(r"[A-Za-z_][A-Za-z0-9_]*(?=[\s;&|()]|$)")
    BEFORE_COMMAND = {"then", "do", "else", "elif", "if", "while", "until", "time", "{", "!", "in"}
    BEFORE_NAME = {"coproc", "function"}  # then a name, then perhaps a command

    def __init__(self, text: str):
        self.t, self.n, self.depth = text, len(text), 0
        self.inner: list[str] = []
        self.cuts: list[tuple[int, int, str]] = []  # (start, end, what stands there in `flat`)
        self.not_arithmetic: set[int] = set()  # where a `((` was tried: trying again at every level doubles the work

    def read(self) -> "_Reader":
        self.command(0, None)
        out, pos = [], 0
        for start, end, stand_in in sorted(self.cuts):
            if start >= pos:  # one inside another (in an arithmetic expression) goes with the outer one
                out.append(self.t[pos:start] + stand_in)
                pos = end
        self.flat = CONTINUATION.sub(r"\1", "".join(out) + self.t[pos:])
        return self

    def cut(self, start: int, end: int, stand_in: str = "", inner: str | None = None) -> int:
        if self.depth == 0:
            self.cuts.append((start, end, stand_in))
            if inner is not None:
                self.inner.append(inner)
        return end

    def at(self, i: int, *what: str) -> bool:
        return any(self.t.startswith(w, i) for w in what)

    def to(self, what: str, i: int) -> int:
        """The index just after the next unescaped `what`."""
        while i < self.n:
            if self.t[i] == "\\":
                i += 2
            elif self.t[i] == what:
                return i + 1
            else:
                i += 1
        raise ValueError(f"No closing {what}")

    def expansion(self, i: int, quoted: bool, literal: bool = False) -> int | None:
        """The end of the expansion that starts at `i`, or None when none does. `quoted`: inside double quotes or a
        heredoc, where `<(` and `$'` are plain text. `literal`: a heredoc, where a `'` is, too."""
        t = self.t
        if t[i] == "`":
            end = self.to("`", i + 1)
            return self.cut(i, end, self.WORD, re.sub(r"\\([`\\$])", r"\1", t[i + 1:end - 1]))
        if self.at(i, "$(("):
            end = self.arithmetic(i + 3)
            if end is not None:
                return self.cut(i, end, self.WORD)
        if self.at(i, "$(") or not quoted and self.at(i, "<(", ">("):
            self.depth += 1
            end = self.command(i + 2, ")")
            self.depth -= 1
            self.no_heredoc(i, end, "$((")
            return self.cut(i, end, self.WORD if t[i] == "$" else self.FILE, t[i + 2:end - 1])
        if self.at(i, "${"):
            end = self.close(i + 2, "}", quoted, literal)
            return self.cut(i, end, "${__PARAMETER__}") if re.search(r"['\"\\\s]", t[i:end]) else end
        if self.at(i, "$["):  # the old form of $((...))
            return self.cut(i, self.close(i + 2, "]", quoted, literal), self.WORD)
        if not quoted and self.at(i, "$'"):  # shlex would end it at an escaped quote
            end = self.to("'", i + 2)
            return self.cut(i, end, "$'" + t[i + 2:end - 1].replace("\\'", "") + "'")
        return None

    def double_quoted(self, i: int) -> int:
        while i < self.n:
            if self.t[i] == '"':
                return i + 1
            i = i + 2 if self.t[i] == "\\" else self.expansion(i, True) or i + 1
        raise ValueError('No closing "')

    def close(self, i: int, closer: str, quoted: bool, literal: bool) -> int:
        """The end of a `${...}` or `$[...]`. In one, a `'` quotes inside double quotes, too."""
        while i < self.n:
            c = self.t[i]
            if c == closer:
                return i + 1
            if c == "\\":
                i += 2
            elif c == '"':
                i = self.double_quoted(i + 1)
            elif c == "'" and not literal:
                i = self.single_quoted(i + 1)
            elif c == "[" and closer == "]":
                i = self.close(i + 1, closer, quoted, literal)
            else:
                i = self.expansion(i, quoted, literal) or i + 1
        raise ValueError(f"No closing {closer}")

    def single_quoted(self, i: int) -> int:
        end = self.t.find("'", i)
        if end < 0:
            raise ValueError("No closing '")
        return end + 1

    def arithmetic(self, i: int) -> int | None:
        """The end of `((...))` from just after its `((`, or None when it does not end in `))`: then it is a command
        that starts with a subshell. What was found on the way is dropped with it."""
        _check_time()
        first, found, level = i, (len(self.inner), len(self.cuts)), 0
        if first in self.not_arithmetic:
            return None
        try:
            while i < self.n:
                c = self.t[i]
                if c == ")" and not level:
                    if self.at(i, "))"):
                        return i + 2
                    break
                level += (c == "(") - (c == ")")
                i = i + 2 if c == "\\" else self.double_quoted(i + 1) if c == '"' else \
                    self.single_quoted(i + 1) if c == "'" else self.expansion(i, True) or i + 1
        except ValueError:
            pass
        self.not_arithmetic.add(first)
        del self.inner[found[0]:], self.cuts[found[1]:]
        return None

    def no_heredoc(self, start: int, end: int, opening: str) -> None:
        """bash reads a `((` that turns out not to be arithmetic a second time, and may then run a heredoc's body as
        commands (seen in bash 5.1). Refused rather than followed."""
        if self.at(start, opening) and "<<" in self.t[start:end]:
            raise ValueError(f"a heredoc inside a {opening} that is not arithmetic")

    def odd_backslashes(self, i: int) -> bool:
        """Is the character at `i` escaped by the backslashes just before it?"""
        k = i
        while k > 0 and self.t[k - 1] == "\\":
            k -= 1
        return (i - k) % 2 == 1

    def heredoc_word(self, i: int) -> tuple[int, str, bool]:
        """The delimiter after `<<`: (its end, its text, was any of it quoted)."""
        start = i
        while i < self.n and self.t[i] not in " \t\n;&|<>()":
            c = self.t[i]
            if self.at(i, "$'", '$"', "`", "$(", "${"):
                raise ValueError("a heredoc delimiter that is not plain text")
            i = i + 2 if c == "\\" else self.single_quoted(i + 1) if c == "'" else \
                self.to('"', i + 1) if c == '"' else i + 1
        word = self.t[start:i]
        return i, re.sub(r"\\(.)|['\"]", lambda m: m[1] or "", word), bool(re.search(r"['\"\\]", word))

    def heredoc_body(self, i: int, delimiter: str, quoted: bool, tabs: bool, line: str, closer: str | None) -> int:
        """Reads a body from `i` on: the end of its delimiter's line. A body fed to a shell is a script."""
        start = i
        while i < self.n:
            eol = self.t.find("\n", i)
            eol = self.n if eol < 0 else eol
            text = self.t[i:eol]
            text = text.lstrip("\t") if tabs else text
            joined = not quoted and i > start and self.odd_backslashes(i - 1)  # to the line before it
            if text == delimiter and not joined:
                end = min(eol + 1, self.n)
                break
            if closer and text.startswith(delimiter + closer):  # bash's versions differ on where this body ends
                raise ValueError(f"{delimiter}{closer}: put the heredoc's {delimiter} on a line of its own")
            i = eol + 1
        else:  # bash would take everything to the end as the body: then a mistake here would hide all of it
            raise ValueError(f"no line {delimiter} ends the heredoc")
        body = self.t[start:i]
        if self.depth == 0:
            if FEEDS_SHELL.search(line):
                self.inner.append(body)
            if not quoted:
                inside = _Reader(body)
                k = 0
                while k < inside.n:
                    k = k + 2 if body[k] == "\\" else inside.expansion(k, True, literal=True) or k + 1
                self.inner += inside.inner
            self.cuts = [c for c in self.cuts if c[0] < start]
        return self.cut(start, end)

    def command(self, i: int, closer: str | None, array: bool = False) -> int:
        """Reads commands from `i` to the end of the text, or to just after `closer`. `array`: the words of `a=(...)`,
        which are no commands."""
        _check_time()
        t, line_start, new_word, new_command, cases, heredocs = self.t, i, True, True, 0, []
        name_next = declares = False
        while i < self.n:
            c = t[i]
            if c == "\n":
                line, i = t[line_start:i], i + 1
                for delimiter, quoted, tabs in heredocs:
                    i = self.heredoc_body(i, delimiter, quoted, tabs, line, closer)
                line_start, new_word, new_command, heredocs, declares = i, True, True, [], False
            elif c in " \t":
                i, new_word = i + 1, True
            elif self.at(i, "\\\n"):  # bash deletes it: the word, or the blank, goes on
                i += 2
            elif c == "#" and new_word:
                eol = t.find("\n", i)
                i = self.cut(i, self.n if eol < 0 else eol)
            elif c in ";&|":
                i, new_word, new_command, declares = i + 1, True, True, False
            elif c == ")":
                if closer == ")" and not cases:  # with a `case` open, it ends a pattern
                    if heredocs:
                        raise ValueError("a ) before the body of its heredoc")
                    return i + 1
                i, new_word, new_command = i + 1, True, True
            elif c == "(":
                words = i > 0 and t[i - 1] == "=" and not new_word  # a=(...)
                end = self.arithmetic(i + 2) if self.at(i, "((") and not words else None
                if end is None:
                    end = self.command(i + 1, ")", words)
                    self.no_heredoc(i, end, "((")
                    i = end
                else:
                    i = self.cut(i, end, " \n ")
                new_word = new_command = True
            elif self.at(i, "<<<"):
                i, new_word = i + 3, True
            elif self.at(i, "<<"):
                tabs = self.at(i, "<<-")
                i += 3 if tabs else 2
                while i < self.n and t[i] in " \t":
                    i += 1
                i, delimiter, quoted = self.heredoc_word(i)
                heredocs.append((delimiter, quoted, tabs))
                new_word = False
            elif new_word and (new_command or declares) and (m := self.SUBSCRIPT.match(t, i)):
                i, new_word, new_command = self.close(m.end(), "]", False, False), False, False
            elif new_word and array and c == "[":
                i, new_word = self.close(i + 1, "]", False, False), False
            else:
                new_command = new_command and not array
                word = self.BARE.match(t, i) if new_word else None
                declares = declares or bool(word) and new_command and word[0] in self.DECLARE
                if new_word and new_command and re.compile(r"-p(?=\s)").match(t, i):  # time -p
                    i, new_word = i + 2, False
                    continue
                if word and new_command and word[0] == "case":
                    cases += 1
                elif word and new_command and word[0] == "esac":
                    cases = max(0, cases - 1)
                named, name_next = name_next, bool(word) and new_command and word[0] in self.BEFORE_NAME
                new_command = new_command and c in "{!" or bool(word) and (
                    named or name_next or new_command and word[0] in self.BEFORE_COMMAND
                    or cases > 0 and word[0] == "in")
                new_word = False
                if word:
                    i = word.end()
                elif c == "\\":
                    i += 2
                elif c == "'":
                    i = self.single_quoted(i + 1)
                elif c == '"':
                    i = self.double_quoted(i + 1)
                else:
                    i = self.expansion(i, False) or i + 1
        if closer:
            raise ValueError(f"No closing {closer}")
        return self.n


CHECK_SECONDS = 8.0  # the slowest real command measured takes under one
_deadline = float("inf")


def _check_time() -> None:
    if time.monotonic() > _deadline:
        raise ValueError(f"it takes more than {CHECK_SECONDS:.0f} seconds to check")


def _also_scanned(text: str, reader: _Reader) -> list[str]:
    r"""Substitutions that bash would not run from here, but that another shell or a builtin could (`\$(...)` in a
    `sh -c` string, `let 'a[$(...)]'`): the ones SUBSTITUTION reads, now with their inner parentheses. Data (see
    _substitution_text), comments and quoted heredocs are left out."""
    out = []
    for m in re.finditer(r"\$\(|[<>]\(", _substitution_text(text)):
        _check_time()
        if not any(start <= m.start() < end for start, end, _ in reader.cuts):
            rest = _Reader(text[m.end():])
            try:
                out.append(rest.t[:rest.command(0, ")") - 1])
            except ValueError:
                pass
    return out


# ---------------------------------------------------------------- splitting into simple commands

def simple_commands(text: str, depth: int = 0, runs: bool = True, seen_by_pattern: bool = True):
    """Every simple command (argv list) in `text`, including those inside shells, eval, env -S, substitutions and
    find -exec. An argv may start with a marker: `__forbidden_env__` or `__xargs__`.

    The text is read twice, and what either reading finds is checked: by patterns, which also look inside quotes, and
    by _Reader, which follows nested quotes and parentheses as bash does. `runs`: bash runs this text. When it is only
    what a pattern cut out of quoted text, _Reader need not make sense of it. `seen_by_pattern`: when only _Reader found
    this text, its arithmetic is not split into commands."""
    if depth > 4:
        yield ["__too_deep__"]  # fail closed: nothing nested deeper goes unchecked
        return
    reader = _Reader(text)
    try:
        reader.read()
    except ValueError:
        if runs:
            raise
        reader = _Reader("").read()
    found = _also_scanned(text, reader)
    text = strip_heredocs(CONTINUATION.sub(r"\1", text))  # bash deletes a backslash-newline, not `\\` + newline
    found += [_inner(m) for m in SUBSTITUTION.finditer(_substitution_text(text))]
    for script in dict.fromkeys(reader.inner + found):
        _check_time()
        yield from simple_commands(script, depth + 1, runs and script in reader.inner, script in found)
    as_written = seen_by_pattern or not re.search(r"\(\(|\$\[", text)
    if as_written:
        yield from _split(text, depth)
    if not as_written or reader.flat != text:
        yield from _split(reader.flat, depth)


OPERATOR = re.compile(r"&>>?|[<>]&|<<<|<<-?|>>|>\||<>|[<>]|[;&|()\n]")


def _split(text: str, depth: int, apart: bool = False):
    """The simple commands of one level of `text`. The lexer gives signs that touch as one word (`;>` in `a;>f b`),
    which is no separator then; when there are such words, the text is read once more with their signs taken apart."""
    mixed = False
    lexer = shlex.shlex(text, posix=True, punctuation_chars="();<>|&\n")
    lexer.whitespace = " \t\r"
    lexer.whitespace_split = True
    lexer.commenters = ""
    argv: list[str] = []
    for token in lexer:  # raises ValueError on an unbalanced quote
        signs = [token]
        if set(token) <= set(";&|\n()<>") and set(token) & set("<>") and set(token) & set(";|\n()&"):
            mixed = True
            signs = OPERATOR.findall(token) if apart else signs
        for sign in signs:
            if sign and set(sign) <= set(";&|\n()"):
                if argv:
                    yield from _unwrap(argv, depth)
                argv = []
            else:
                argv.append(sign)
    if argv:
        yield from _unwrap(argv, depth)
    if mixed and not apart:
        yield from _split(text, depth, apart=True)


def _env_option(a: str, nxt: str) -> tuple[str | None, str | None, int]:
    """One option of `env` (`nxt` is the word after it): what it drops from the environment the job set (`-i`, `-`,
    `--ignore-environment`, or `-u`/`--unset` of a guarded name), the string `-S`/`--split-string` gives it, and how
    many words it takes. Short options may be grouped (`-0iu NAME`); long ones abbreviated (`--uns NAME`)."""
    if a == "-" or a.startswith("--ignore-e"):
        return a, None, 1
    if a.startswith("--"):
        base, eq, value = a.partition("=")
        for option, kind in (("--unset", "u"), ("--split-string", "S"), ("--chdir", "C")):
            if len(base) >= 3 and option.startswith(base):
                v, used = (value, 1) if eq else (nxt, 2)
                if kind == "u":
                    return (f"{option} {v}" if GUARDED_NAME.search(v) else None), None, used
                return None, (v if kind == "S" else None), used
        return None, None, 1
    for k, c in enumerate(a[1:], 1):
        if c == "i":
            return a, None, 1
        if c in "uCS":  # the rest of the word, or the next word, is the option's value
            v, used = (a[k + 1:], 1) if a[k + 1:] else (nxt, 2)
            if c == "u":
                return (f"-u {v}" if GUARDED_NAME.search(v) else None), None, used
            return None, (v if c == "S" else None), used
    return None, None, 1


# Shell keywords a command may follow: `{ cmd; }`, `if x; then cmd; fi`, `while x; do cmd; done`, `! cmd`.
SHELL_KEYWORDS = {"{", "}", "!", "if", "then", "else", "elif", "fi", "while", "until", "do", "done", "esac"}


def _braces(word: str) -> list[str]:
    """The words bash makes of `{git,push}` or `/usr/bin/{git,x}`. A range (`{g..g}it`) becomes a word with a `$`, which
    is refused as a program's name."""
    words = [re.sub(r"\{\w+\.\.\w+(?:\.\.\w+)?\}", "$__RANGE__", word)]
    k = 0
    while k < len(words):
        w, m = words[k], re.search(r"\{([^{},]*,[^{}]*)\}", words[k])
        if m is None:
            k += 1
            continue
        words[k:k + 1] = [w[:m.start()] + part + w[m.end():] for part in m[1].split(",")]
        if len(words) > 256:
            raise ValueError("a program's name in braces that make more than 256 words")
    return [w for w in words if w] or [word]


def _unwrap(argv: list[str], depth: int):
    """Skip shell keywords, assignments and wrappers; recurse into shells' -c scripts, eval, env -S, watch, flock -c,
    script -c and find -exec."""
    if depth > 6:
        yield ["__too_deep__"]
        return
    i = 0
    while i < len(argv):
        word = argv[i]
        if word in SHELL_KEYWORDS:
            i += 1
            continue
        if word == "function" or (word == "coproc" and i + 2 < len(argv) and argv[i + 2] == "{"):
            i += 2  # `function NAME { ...`, `coproc NAME { ...`
            continue
        if word == "coproc":
            i += 1
            continue
        if re.match(r"^[A-Za-z_][A-Za-z0-9_]*(?:\[[^\]]*\])?\+?=", word):
            if FORBIDDEN_ENV.match(word.replace("+=", "=", 1)):
                yield ["__forbidden_env__", word.replace("+=", "=", 1)]
            if not re.match(r"\w+=", word):
                yield argv[i:]
            i += 1
            continue
        # What stands before a program's name is skipped to find the name, but its words are checked as they are, too:
        # `< ~/.aws/credentials cat`.
        if REDIRECTION.fullmatch(word):  # `>f git push`
            yield argv[i:]
            i += 2
            continue
        if re.fullmatch(r"[0-9]+|\{[A-Za-z_][A-Za-z0-9_]*\}", word) and i + 1 < len(argv) \
                and REDIRECTION.fullmatch(argv[i + 1]):
            yield argv[i:]
            i += 1  # `2>f git push`, `{fd}>f git push`
            continue
        if "{" in word and (words := _braces(word)) != [word]:
            yield argv[i:]
            argv = argv[:i] + words + argv[i + 1:]
            continue
        name = os.path.basename(word)
        rest = argv[i + 1:]
        if name in ("export", "declare", "typeset", "readonly", "local"):
            # `export -n NAME`, `declare +x NAME`: the name stays, but programs started afterwards no longer get it
            unexport = any(re.fullmatch(r"-[A-Za-z]*n[A-Za-z]*" if name == "export" else r"\+[A-Za-z]*x[A-Za-z]*", a)
                           for a in rest)
            if name != "export" and any(re.fullmatch(r"-[A-Za-z]*n[A-Za-z]*", a) for a in rest):
                yield ["__aws_default__", f"{name} -n (a name reference can unset or change any variable)"]
            for a in rest:
                if FORBIDDEN_ENV.match(a):
                    yield ["__forbidden_env__", a]
                elif unexport and not a.startswith(("-", "+")) and GUARDED_NAME.search(a.split("=", 1)[0]):
                    yield ["__aws_default__", f"{name} {a}"]
            yield argv[i:]
            return
        if name == "trap":  # trap [--] 'commands' SIGNAL...
            yield argv[i:]
            script = next((a for a in rest if a != "--"), "-")
            if not script.startswith("-"):
                yield from simple_commands(script, depth + 1)
            return
        if name in ("source", ".") or name in SHELLS:
            words = _without_redirections(rest)
            while words and words[0][:1] in ("-", "+"):  # the shell's options; -o and -O take a word
                words = words[2 if words[0][1:] in ("o", "O") else 1:]
            made = words[0] if words else ""
            if made == _Reader.FILE or re.fullmatch(r"/dev/stdin|(?:/dev|/proc/self)/fd/[0-9]+", made):
                yield ["__unread_script__"]
                return
        if name == "eval":
            yield from simple_commands(" ".join(rest), depth + 1)
            return
        if name == "env":
            j = i + 1
            while j < len(argv):
                a = argv[j]
                if re.match(r"^[A-Za-z_][A-Za-z0-9_]*=", a):
                    if FORBIDDEN_ENV.match(a):
                        yield ["__forbidden_env__", a]
                    j += 1
                    continue
                if not a.startswith("-"):
                    break
                cleared, split, used = _env_option(a, argv[j + 1] if j + 1 < len(argv) else "")
                if cleared:
                    yield ["__aws_default__", f"env {cleared}"]
                if split is not None and re.search(r"[$\\]", split):  # env expands ${VAR} and `\_` itself
                    yield ["__aws_default__", "env -S with $ or \\ (env expands and splits it itself; fail closed)"]
                    return
                if split is not None:  # env splits the string into its own options, settings and command
                    yield from _unwrap(["env", *shlex.split(split), *argv[j + used:]], depth + 1)
                    return
                j += used
            i = j
            continue
        if name == "xargs":
            j = i + 1
            while j < len(argv) and argv[j].startswith("-"):
                j += 2 if argv[j] in WRAPPERS["xargs"] else 1
            if j < len(argv):
                yield ["__xargs__", *argv[j:]]
                yield from _unwrap(argv[j:], depth + 1)
            return
        if name in WRAPPERS:
            takes = WRAPPERS[name]
            i += 1
            while i < len(argv) and argv[i].startswith("-"):
                if name == "exec" and re.fullmatch(r"-[A-Za-z]*c[A-Za-z]*", argv[i]):  # an empty environment
                    yield ["__aws_default__", "exec -c"]
                i += 2 if argv[i] in takes else 1
            if name in WRAPPER_POSITIONAL and i < len(argv) and POSITIONAL.match(argv[i]):
                i += 1
            continue
        if name == "watch":  # watch joins its arguments and runs them with sh -c
            j = i + 1
            while j < len(argv) and argv[j].startswith("-"):
                j += 2 if argv[j] in ("-n", "--interval", "-d") else 1
            yield from simple_commands(" ".join(argv[j:]), depth + 1)
            return
        if name in ("flock", "script"):
            for k in range(i + 1, len(argv)):
                if argv[k] in ("-c", "--command") or (name == "script" and SHELL_C.match(argv[k])):
                    yield from simple_commands(argv[k + 1] if k + 1 < len(argv) else "", depth + 1)
                    yield from _redirections(rest)
                    return
            if name == "flock":  # flock [options] <lockfile> <command...>
                j = i + 1
                while j < len(argv) and argv[j].startswith("-"):
                    j += 2 if argv[j] in ("-w", "--timeout", "-E", "--conflict-exit-code") else 1
                if j + 1 < len(argv):
                    yield from _unwrap(argv[j + 1:], depth + 1)
                return
        if name in SHELLS:
            words = argv
            if any(os.path.basename(a) == EVIDENCE for a in rest):  # `> -c` would pass for its -c
                words = argv[:i + 1] + _without_redirections(rest)
            for k in range(i + 1, len(words)):
                if SHELL_C.match(words[k]):
                    j = k + 1
                    while j < len(words) and words[j][:1] in ("-", "+"):  # options after -c; `--` ends them
                        if words[j] == "--":
                            j += 1
                            break
                        j += 2 if words[j] in ("-o", "+o", "-O", "+O") else 1
                    yield from simple_commands(words[j] if j < len(words) else "", depth + 1)
                    yield from _redirections(rest)
                    return
        if name == "find":
            for j, a in enumerate(argv):
                if a in ("-exec", "-execdir", "-ok", "-okdir"):
                    end = next((k for k in range(j + 1, len(argv)) if argv[k] in (";", "\\;", "+")), len(argv))
                    if argv[j + 1:end]:
                        yield from _unwrap(argv[j + 1:end], depth + 1)
        yield argv[i:]
        return


# ---------------------------------------------------------------- git, gh, cdk, docker

def _git_runs_program(sub: str, a: str) -> bool:
    """Whether an option makes git run a program or write a file. git also takes a long option by its first letters
    (`--open=x` for `--open-files-in-pager=x`), and joins short ones (`-nOx`)."""
    name = a.split("=")[0]
    if a.startswith(GIT_RUNS_PROGRAM):
        return True
    if len(name) > 2 and name.startswith("--") and any(o.startswith(name) for o in GIT_RUNS_PROGRAM):
        return name != "--text" and (name != "--filter" or sub == "cat-file")  # two options of their own elsewhere
    if sub == "grep" and re.match(r"-[A-Za-z0-9]", a):  # -5O is -5 -O
        for letter in a[1:]:
            if letter == "O":
                return True
            if letter in "efmABC":  # it takes a value: the rest of the word
                return False
    return False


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
        if _git_runs_program(sub, a):
            return f"git {sub} {a.split('=')[0]} (it runs or writes outside git's control)"
    if sub in GIT_READ:
        return None
    if sub == "checkout":
        return None if rest[:1] == ["--"] else "git checkout of a branch or commit (restore files with `checkout --`)"
    if sub == "branch":
        listing = any(a in GIT_BRANCH_LISTS for a in rest)
        ok = all(a in GIT_BRANCH_READ or a.startswith(("--format=", "--sort=")) or (listing and not a.startswith("-"))
                 for a in rest)
        return None if ok else "git branch that creates, moves or deletes a branch"
    if sub == "worktree" and rest[:1] == ["list"]:
        return None
    if sub == "stash" and rest[:1] in (["list"], ["show"]):
        return None
    if sub == "reflog" and (not rest or rest[0] in ("show", "HEAD") or rest[0].startswith("-")):  # not expire, delete
        return None
    if sub == "ls-remote":  # `origin` and no other address: an option with a value could make it something else
        words = [a for a in rest if a not in GIT_LS_REMOTE_READ]
        if words[:1] == ["origin"] and not any(a.startswith("-") for a in words):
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
    if head[:1] and not NAME.match(head[0]):
        return f"gh {head[0]}: a subcommand named through a variable (fail closed)"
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


CDK_READ = {"synth", "synthesize", "ls", "list", "doctor", "notices", "acknowledge", "ack", "context", "version",
            "metadata", "docs", "--version", "--help", "-h", "help"}
CDK_OPTION_VALUES = {"-a", "--app", "-c", "--context", "-o", "--output", "--profile", "-r", "--role-arn", "--plugin",
                     "-p", "--toolkit-stack-name", "--ca-bundle-path", "--build", "-e", "--proxy"}


def _cdk_problem(argv: list[str]) -> str | None:
    """Any cdk (npx cdk, npx aws-cdk@2, npm exec cdk, node .../cdk) whose command is not a read-only one."""
    for k, a in enumerate(argv):
        base = os.path.basename(a).split("@")[0] if not a.startswith("@") else os.path.basename(a)
        if base not in ("cdk", "aws-cdk") or (k > 0 and argv[k - 1] in CDK_OPTION_VALUES):
            continue
        j = k + 1
        while j < len(argv):
            b = argv[j]
            if b == "--":
                j += 1
                continue
            if b in CDK_OPTION_VALUES:
                j += 2
                continue
            if b.startswith("-") and b not in CDK_READ:
                j += 1
                continue
            break
        command = argv[j] if j < len(argv) else None
        if command is not None and command not in CDK_READ:
            return f"cdk {command}: only synth and other read-only cdk commands (GitHub Actions deploys)"
    return None


DOCKER_SENSITIVE_MOUNT = re.compile(r"^(?:/|/root|/home|/home/[^/]+|/etc|(?:/var)?/run|/var/run/docker\.sock|~|\$HOME|"
                                    r"\$\{HOME\})/?(?::|$)|"
                                    r"\.aws|\.claude|\.ssh|\.config/gh|\.aiops/?(?::|$)|\.aiops/secrets|docker\.sock")


# Every container an agent starts carries its own memory limit (Ahmad, 28 Dec 2026, ticket #75): on 12 Dec 2026 one
# without a limit took almost all of the host's memory, which other work shares. A limit of 0 is Docker's "no limit".
# The maximum is Claude Code's choice, not Ahmad's: a third of the host, and room for a build nobody has measured yet.
DOCKER_MEMORY_MAX_GIB = 64
DOCKER_MEMORY = re.compile(r"([0-9]{1,15}(?:\.[0-9]{1,6})?|\.[0-9]{1,6})([kmg]?)(?:i?b)?", re.ASCII | re.IGNORECASE)
DOCKER_MEMORY_HOW = (f"write --memory <n>g straight after `docker run`, at most {DOCKER_MEMORY_MAX_GIB}g, for example "
                     "`docker run --memory 8g ...`")
DOCKER_GLOBAL_WITH_VALUE = {"--config", "--context", "--host", "--log-level", "--tlscacert", "--tlscert", "--tlskey"}
DOCKER_GLOBAL_SHORT_WITH_VALUE = set("cHl")
# The options of `docker run` and `docker create` that take no value; every other one takes the next word.
DOCKER_RUN_FLAGS = {"--detach", "--disable-content-trust", "--help", "--init", "--interactive", "--no-healthcheck",
                    "--oom-kill-disable", "--privileged", "--publish-all", "--quiet", "--read-only", "--rm",
                    "--sig-proxy", "--tty", "--use-api-socket"}
DOCKER_RUN_SHORT_FLAGS = set("ditPq")


def _docker_command(args: list[str]) -> list[str]:
    """docker's words from the subcommand on: its own options come first, and short ones may be joined (-Dl error)."""
    k = 0
    while k < len(args) and args[k].startswith("-"):
        a, takes_next = args[k], args[k] in DOCKER_GLOBAL_WITH_VALUE
        if not a.startswith("--"):
            first = next((n for n, c in enumerate(a[1:], 1) if c in DOCKER_GLOBAL_SHORT_WITH_VALUE), None)
            takes_next = first == len(a) - 1
        k += 2 if takes_next else 1
    return args[k:]


def _docker_run_options(args: list[str]) -> tuple[list[tuple[str, str]], str]:
    """The options before the image, as (name, value), and the image ("" when the words end before it). What follows
    the image is the container's own command."""
    out, k = [], 0
    while k < len(args) and args[k].startswith("-") and args[k] not in ("-", "--"):
        a = args[k]
        if a.startswith("--"):
            name, eq, value = a.partition("=")
            if not eq and name not in DOCKER_RUN_FLAGS:
                k += 1
                value = args[k] if k < len(args) else ""
            out.append((name, value))
        else:  # short options may be joined: -it, -m2g, -itm 2g
            rest = a[1:]
            while rest:
                name, rest = "-" + rest[0], rest[1:]
                if name[1] in DOCKER_RUN_SHORT_FLAGS and not rest.startswith("="):
                    out.append((name, ""))
                    continue
                if not rest:
                    k += 1
                    rest = args[k] if k < len(args) else ""
                out.append((name, rest.removeprefix("=")))
                break
        k += 1
    if args[k:k + 1] == ["--"]:
        k += 1
    return out, args[k] if k < len(args) else ""


def _docker_mount_sources(name: str, value: str) -> list[str]:
    """The host paths a -v or a --mount option names, as written and tidied (`/./` is `/`, `/home/x/..` is `/home`)."""
    if name in ("-v", "--volume"):
        sources = [value, value.split(":")[0]]
    elif name == "--mount":  # comma-separated key=value fields; docker ignores a key's case and takes the last one
        fields = [f.strip('"').partition("=") for f in value.split(",")]
        sources = [v.strip('"') for key, _, v in fields if key.strip().lower() in ("source", "src")]
    else:
        return []
    return sources + [re.sub("^/+", "/", os.path.normpath(s)) for s in sources if s.startswith("/")]


def _docker_run_problem(args: list[str]) -> str | None:
    """`args`: what follows `run` or `create`. Every memory limit given must hold: Docker takes the last one."""
    if args == ["--help"]:
        return None
    options, image = _docker_run_options(args)
    limits = 0
    for name, value in options:
        on = value.lower() not in ("false", "0", "f")
        if name in ("--network", "--net") and "host" in re.split("[=,]", value):
            return "a container on the host's network (it reaches the instance metadata service)"
        if name == "--cap-add" or name == "--privileged" and on or name in ("--pid", "--ipc", "--userns") \
                and value == "host":
            return "a privileged container or one sharing the host's namespaces"
        if name == "--use-api-socket" and on:
            return "a container that controls Docker itself (--use-api-socket)"
        if name == "--oom-kill-disable" and on:
            return "a container that is not stopped at its memory limit (--oom-kill-disable)"
        for source in _docker_mount_sources(name, value):
            if DOCKER_SENSITIVE_MOUNT.search(source):
                return f"a container mounting {source.split(':')[0]} (the host's root, home or credentials)"
        if name in ("--memory", "-m", "--memory-swap"):
            m = DOCKER_MEMORY.fullmatch(value)
            # whole bytes, as Docker counts them: --memory 0.5 is half a byte, which it takes as 0, no limit
            size = int(float(m[1]) * 1024 ** {"": 0, "k": 1, "m": 2, "g": 3}[m[2].lower()]) if m else 0
            if not 0 < size <= DOCKER_MEMORY_MAX_GIB * 1024 ** 3:
                return f"a container whose {name} is {value!r}: {DOCKER_MEMORY_HOW}"
            limits += name != "--memory-swap"
    if image in ("", "$"):  # an unquoted $( ) ends the words the guard sees, and what comes after it counts too
        return "a docker run whose image the guard cannot see: name it, and put each \"$(...)\" in double quotes"
    return None if limits else f"a container with no memory limit: {DOCKER_MEMORY_HOW}"


def _docker_problem(args: list[str]) -> str | None:
    args = _docker_command(_without_redirections(args))
    if not args:
        return None
    if re.search("[$`]", " ".join(args[:2] if args[0] == "container" else args[:1])):
        return "docker with its subcommand in a variable or a substitution"
    if args[0] == "update" or args[:2] == ["container", "update"]:
        return "changing the limits of a container (docker update)"
    if args[0] in ("builder", "buildx", "container", "image", "network", "system", "volume") and "prune" in args:
        return "docker prune: it deletes images, volumes and build steps that other workspaces use"
    if args[0] not in ("run", "create", "container"):
        return None
    for k, a in enumerate(args):
        nxt = args[k + 1] if k + 1 < len(args) else ""
        if a in ("--network", "--net") and nxt == "host" or a in ("--network=host", "--net=host"):
            return "a container on the host's network (it reaches the instance metadata service)"
        if a == "--privileged" or a.startswith("--cap-add") or a in ("--pid=host", "--ipc=host", "--userns=host") \
                or (a in ("--pid", "--ipc", "--userns") and nxt == "host"):
            return "a privileged container or one sharing the host's namespaces"
        mount = nxt if a in ("-v", "--volume", "--mount") else a.split("=", 1)[1] if a.startswith(("--volume=",
                                                                                                    "--mount=")) else ""
        if mount:
            source = re.sub(r"^(?:type=bind,)?(?:source|src)=", "", mount)
            if DOCKER_SENSITIVE_MOUNT.search(source.split(",")[0]):
                return f"a container mounting {source.split(':')[0]} (the host's root, home or credentials)"
    start = args[1:] if args[0] == "container" else args
    return _docker_run_problem(start[1:]) if start and start[0] in ("run", "create") else None


# ---------------------------------------------------------------- aws (Kiro only)

AWS_GLOBAL_WITH_VALUE = {"--region", "--profile", "--output", "--query", "--endpoint-url", "--color", "--ca-bundle",
                         "--cli-read-timeout", "--cli-connect-timeout", "--cli-binary-format", "--cli-error-format"}
AWS_GLOBAL_FLAGS = {"--no-cli-pager", "--debug", "--no-paginate", "--no-sign-request", "--no-cli-auto-prompt",
                    "--version"}
AWS_DENY_SERVICES = {
    "iam": "identity changes (IAM)", "organizations": "account changes", "account": "account changes",
    "sso-admin": "identity changes", "identitystore": "identity changes", "ssm": "running commands on instances (SSM)",
    "cloudtrail": "audit logging", "config": "audit recording", "budgets": "cost alerts", "kms": "keys",
    "secretsmanager": "secrets", "ec2-instance-connect": "instance access",
}
AWS_SERVICE_READ_OPS = ("get-", "list-", "describe-", "simulate-", "lookup-", "search-")
AWS_DENY_OPS = {
    ("sts", "get-session-token"): "minting credentials", ("sts", "get-federation-token"): "minting credentials",
    ("ecr", "get-login-password"): "printing a registry token", ("ecr", "get-authorization-token"): "printing a token",
    ("secretsmanager", "get-secret-value"): "printing a secret", ("athena", "update-work-group"): "changing the "
    "workgroup's limits", ("athena", "create-work-group"): "deploying",
    ("codeartifact", "get-authorization-token"): "printing a token",
    ("cloudformation", "create-stack"): "deploying", ("cloudformation", "update-stack"): "deploying",
    ("cloudformation", "deploy"): "deploying", ("cloudformation", "create-change-set"): "deploying",
    ("cloudformation", "execute-change-set"): "deploying", ("cloudformation", "create-stack-set"): "deploying",
    ("cloudformation", "update-stack-set"): "deploying", ("cloudformation", "create-stack-instances"): "deploying",
    ("cloudformation", "update-stack-instances"): "deploying", ("cloudformation", "rollback-stack"): "deploying",
    ("cloudformation", "continue-update-rollback"): "deploying", ("cloudformation", "set-stack-policy"): "deploying",
    ("cloudformation", "update-termination-protection"): "deploying",
    ("lambda", "create-function"): "deploying", ("lambda", "update-function-code"): "deploying",
    ("lambda", "update-function-configuration"): "deploying", ("lambda", "publish-version"): "deploying",
    ("lambda", "put-function-concurrency"): "deploying", ("lambda", "add-permission"): "opening a function up",
    ("lambda", "create-function-url-config"): "opening a function up",
    ("stepfunctions", "create-state-machine"): "deploying", ("stepfunctions", "update-state-machine"): "deploying",
    ("stepfunctions", "create-state-machine-alias"): "deploying",
    ("stepfunctions", "update-state-machine-alias"): "deploying",
    ("stepfunctions", "publish-state-machine-version"): "deploying",
    ("stepfunctions", "stop-execution"): "interrupting a run",
    ("ecs", "register-task-definition"): "deploying", ("ecs", "update-service"): "deploying",
    ("ecs", "create-service"): "deploying", ("ecs", "update-cluster"): "deploying",
    ("ecs", "run-task"): "running tasks outside the study workflow", ("ecs", "stop-task"): "interrupting a run",
    ("ec2", "run-instances"): "starting instances", ("ec2", "reboot-instances"): "rebooting instances",
    ("ec2", "stop-instances"): "stopping instances (possibly this host)",
    ("ec2", "modify-instance-attribute"): "changing instances",
    ("ec2", "modify-instance-metadata-options"): "changing instances",
    ("ec2", "associate-iam-instance-profile"): "changing instance roles",
    ("ec2", "replace-iam-instance-profile-association"): "changing instance roles",
    ("ec2", "authorize-security-group-ingress"): "opening network access (AGENTS §11 rule 3)",
    ("ec2", "authorize-security-group-egress"): "opening network access (AGENTS §11 rule 3)",
    ("ec2", "create-internet-gateway"): "opening network access (AGENTS §11 rule 3)",
    ("ec2", "attach-internet-gateway"): "opening network access (AGENTS §11 rule 3)",
    ("ec2", "create-nat-gateway"): "opening network access (AGENTS §11 rule 3)",
    ("events", "disable-rule"): "silencing alerts", ("events", "put-rule"): "changing alerts",
    ("events", "put-targets"): "changing alerts", ("sns", "unsubscribe"): "silencing alerts",
    ("sqs", "purge-queue"): "deleting messages", ("logs", "put-retention-policy"): "shortening log retention",
    ("s3", "rb"): "deleting a bucket", ("s3", "rm"): "deleting objects (AGENTS §8)",
    ("s3", "mv"): "moving objects deletes the source (AGENTS §8)", ("s3", "presign"): "sharing objects by URL",
    ("s3", "website"): "opening a bucket up",
}
AWS_DENY_OP_PREFIX = ("delete-", "batch-delete-", "terminate-", "remove-", "deregister-", "disable-", "schedule-",
                      "put-bucket-policy", "put-bucket-acl", "put-object-acl", "put-public-access-block",
                      "put-bucket-versioning", "put-bucket-lifecycle", "put-bucket-replication", "put-bucket-website",
                      "disassociate-iam-instance-profile", "assume-")
ATHENA_READ = re.compile(r"^\s*(?:select|with|show|describe|desc|explain)\b", re.I)
AWS_SECRET_OP = re.compile(r"password|token|credential|secret-value|access-key|decrypt")
AWS_READ_LEVEL_OPS = ("describe-", "get-", "list-", "head-", "filter-")


def _aws_words(args: list[str]) -> tuple[str | None, str, str]:
    """(problem, service, operation) of aws's arguments: only exact global options may come before the service."""
    i = 0
    while i < len(args) and args[i].startswith("-"):
        a, base = args[i], args[i].split("=", 1)[0]
        if base in AWS_GLOBAL_WITH_VALUE:
            i += 1 if "=" in a else 2
        elif a in AWS_GLOBAL_FLAGS:
            i += 1
        else:
            return f"aws option {a} before the service (only exact global options)", "", ""
    rest, words, j = args[i:], [], 0
    while j < len(rest) and len(words) < 2:
        a = rest[j]
        if a.startswith("-"):
            j += 2 if a.split("=", 1)[0] in AWS_GLOBAL_WITH_VALUE and "=" not in a else 1
            continue
        words.append(a)
        j += 1
    if not words:
        return (None if "--version" in args or not rest else "aws with no service (fail closed)"), "", ""
    service, op = (words + [""])[:2]
    if not NAME.match(service) or (op and not NAME.match(op)):
        return f"aws {service} {op}: a service or operation named through a variable or pattern (fail closed)", "", ""
    return None, service, op


def _aws_level_problem(args: list[str], level: str) -> str | None:
    """What this agent's level forbids: none, or anything but reads."""
    if level == "full":
        return None
    if level != "read":
        return "aws: this agent has no AWS (ops/aiops/RULES.md, AWS)"
    problem, service, op = _aws_words(args)
    if problem or not service or (service, op) == ("s3", "ls") or op.startswith(AWS_READ_LEVEL_OPS):
        return None  # a parse problem is reported by _aws_problem
    return f"aws {service} {op}: this agent may only describe, get, list, head and filter (ops/aiops/RULES.md, AWS)"


def _option_values(args: list[str], option: str, shortest: int) -> list[str]:
    """Every value given to `option`, or to an abbreviation of it at least `shortest` characters long."""
    out = []
    for k, a in enumerate(args):
        base = a.split("=", 1)[0]
        if len(base) >= shortest and option.startswith(base):
            out.append(a.split("=", 1)[1] if "=" in a else (args[k + 1] if k + 1 < len(args) else ""))
    return out


def _aws_problem(args: list[str]) -> str | None:
    problem, service, op = _aws_words(args)
    if problem or not service:
        return problem
    if any(a.split("=", 1)[0].startswith("--cli-input") for a in args):
        return "aws --cli-input-json/yaml: parameters the guard cannot read (pass them as options)"
    if AWS_SECRET_OP.search(op) or _option_values(args, "--with-decryption", 8):
        return f"aws {service} {op}: printing credentials, secrets or tokens"
    if service == "configure" and op not in ("list", ""):
        return "aws configure: AWS configuration (the agents use the instance role)"
    if service == "configure" and not op:
        return "aws configure: AWS configuration (the agents use the instance role)"
    if service in AWS_DENY_SERVICES and not op.startswith(AWS_SERVICE_READ_OPS):
        return f"aws {service} {op}: {AWS_DENY_SERVICES[service]}"
    if (service, op) in AWS_DENY_OPS:
        return f"aws {service} {op}: {AWS_DENY_OPS[(service, op)]}"
    if op.startswith(AWS_DENY_OP_PREFIX):
        return f"aws {service} {op}: an operation that deletes, interrupts, escalates or opens up resources"
    if service == "s3" and op == "sync" and any(len(a) >= 5 and "--delete".startswith(a) for a in args):
        return "aws s3 sync --delete: deleting objects (AGENTS §8)"
    for a in args:
        if "s3://" in a and not re.search(r"s3://sumo-sim-", a):
            return f"aws on {a}: only this project's sumo-sim bucket (the account is shared)"
        if "arn:aws" in a and "sumo-sim" not in a and "sumo_sim" not in a:
            return f"aws on {a}: only sumo-sim resources (the account is shared)"
    for bucket in _option_values(args, "--bucket", 5) + _option_values(args, "--copy-source", 7):
        if not bucket.startswith("sumo-sim-"):
            return f"aws on bucket {bucket or '(none)'}: only this project's sumo-sim bucket (the account is shared)"
    if service == "athena" and op == "start-query-execution":
        queries = _option_values(args, "--query-string", len("--query-"))
        if len(queries) != 1 or queries[0].startswith(("file://", "fileb://")) or not ATHENA_READ.match(queries[0]):
            return "an Athena query that is not one inline read (SELECT, WITH, SHOW, DESCRIBE, EXPLAIN)"
    return None


# ---------------------------------------------------------------- sim, the study CLI (Kiro agents with full AWS)

SIM_STAGES = {"dev"}  # the stages the loop may submit to; another one is Ahmad's decision
SIM_COMMANDS = {"start", "status", "rerun-failed", "publish"}  # cli/simcli/__main__.py
SIM_VENV = re.compile(r"\.aiops/+venvs|(?:^|/)venvs/+sim(?:/|$)")  # ops/aiops/bin/sim runs its code with the role
REDIRECTION = re.compile(r"[<>&|]*[<>][<>&|]*")  # >, >>, >&, &>, <, <<<, >| as the lexer gives them


def _without_redirections(args: list[str]) -> list[str]:
    """A command line's words without its redirections: each operator, its target, and a file descriptor number
    before it (`2>&1` comes from the lexer as `2`, `>&`, `1`)."""
    out, skip = [], False
    for a in args:
        if skip:
            skip = False
        elif REDIRECTION.fullmatch(a):
            skip = True
            if out and out[-1].isdigit():
                out.pop()
        else:
            out.append(a)
    return out


def _redirections(args: list[str]):
    """The redirections of a shell whose -c script is read instead of its words: `bash -c x > f` writes f, too."""
    for k, a in enumerate(args):
        if REDIRECTION.fullmatch(a):
            yield args[k:k + 2]


def _sim_problem(args: list[str], level: str, claude: bool = False) -> str | None:
    """`sim --stage dev study start <spec> [--scenarios <folder>]`, or `study status|rerun-failed|publish <id>`,
    for agents with full AWS; anything else is refused (fail closed)."""
    if claude:
        return "Claude Code runs no AWS (only Kiro agents do; sim calls AWS)"
    if level != "full":
        return "sim: only the agents with full AWS submit or watch studies (ops/aiops/RULES.md, AWS)"
    if args in (["-h"], ["--help"]):
        return None
    stage, words, scenarios, k = None, [], 0, 0
    while k < len(args):
        a = args[k]
        if a == "--stage" and k + 1 < len(args):
            stage, k = args[k + 1], k + 2
        elif a.startswith("--stage="):
            stage, k = a.split("=", 1)[1], k + 1
        elif a == "--scenarios" and k + 1 < len(args):
            scenarios, k = scenarios + 1, k + 2
        elif a.startswith("--scenarios="):
            scenarios, k = scenarios + 1, k + 1
        elif a.startswith("-"):
            return f"sim option {a}: only --stage and, for study start, --scenarios (fail closed)"
        else:
            words.append(a)
            k += 1
    if stage not in SIM_STAGES:
        return f"sim --stage {stage or '(none)'}: the loop submits only to {', '.join(sorted(SIM_STAGES))}"
    if words[:1] != ["study"] or len(words) < 2 or words[1] not in SIM_COMMANDS:
        return f"sim {' '.join(words[:2])}: only study start, status, rerun-failed and publish (fail closed)"
    if len(words) != 3 or (scenarios and words[1] != "start") or scenarios > 1:
        return f"sim study {words[1]}: one spec or study id (and --scenarios only for start)"
    return None


# ---------------------------------------------------------------- everything else

def _evidence_problem(name: str, args: list[str]) -> str | None:
    """evidence.sh runs the command after its -c, which _unwrap reads. A call that reaches this point has no -c it
    could read: only `check <file>` and `bash -n` may. (The script is not executable, so it needs a shell in front.)"""
    words = _without_redirections(args)
    at = next((k for k, a in enumerate(words) if os.path.basename(a) == EVIDENCE), None)
    if at is None or (name not in SHELLS and name not in ("source", ".")):
        return None
    if words[:at] == ["-n"] or (at == 0 and name in SHELLS and words[1:2] == ["check"] and len(words) == 3):
        return None
    return f"{EVIDENCE}: write `bash ops/aiops/{EVIDENCE} run <file> -c '<command>'`, or `check <file>` (fail closed)"


def _program_problem(name: str, argv: list[str]) -> str | None:
    args = argv[1:]
    if evidence := _evidence_problem(name, args):
        return evidence
    if name == "docker":
        if argv[0] != "docker":
            return "docker by its path: write `docker`, which gives this workspace its own simkit images (ops/aiops/bin)"
        return _docker_problem(args)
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
    if name == "unset":
        for a in args:
            if not a.startswith("-") and GUARDED_NAME.search(a):
                return _default_problem(f"unset {a}")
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


def _default_problem(what: str) -> str:
    return (f"{what}: it would undo the Kiro job's no-credentials default; only the aws and sim wrappers reach the "
            "instance role (ops/aiops/RULES.md, AWS)")


def reasons(command: str, claude: bool = False, aws: str = "full") -> list[str]:
    """Why `command` is blocked; empty when it may run. `claude`: the caller is Claude Code, which runs no AWS.
    `aws`: the Kiro agent's level (full, read or none)."""
    global _deadline
    out = [why for pattern, why in TEXT if pattern.search(command)]
    _deadline = time.monotonic() + CHECK_SECONDS
    try:
        commands = list(simple_commands(command))
    except RecursionError:
        return sorted(set(out + ["commands nested too deep to check (fail closed)"]))
    except ValueError as exc:
        return sorted(set(out + [f"cannot parse the command ({exc}); blocked"]))
    for argv in commands:
        name = os.path.basename(argv[0])
        if name == "__forbidden_env__":
            out.append(f"setting {argv[1].split('=')[0]} (it can change what git, AWS, the shell or the loop runs)")
            continue
        if name == "__aws_default__":
            out.append(_default_problem(argv[1]))
            continue
        if name == "__unread_script__":
            out.append("a shell reading its script from standard input or from a command (run a script file instead)")
            continue
        if name == "__too_deep__":
            out.append("commands nested too deep to check (fail closed)")
            continue
        if name == "__xargs__":
            if os.path.basename(argv[1]) in ("aws", "sim", "git", "gh"):
                out.append(f"{os.path.basename(argv[1])} with arguments from standard input (xargs; fail closed)")
            continue
        if "$" in argv[0] or "`" in argv[0]:
            out.append(f"a program named through a variable or substitution ({argv[0]}; fail closed)")
            continue
        if name in ("git", "gh", "aws", "sim", "docker") and re.search(r"\{[^{}]*(?:,|\.\.)", "".join(argv[1:2])):
            out.append(f"{name} with its subcommand in braces ({argv[1]}; fail closed)")
        if name in FORBIDDEN_PROGRAMS:
            out.append(FORBIDDEN_PROGRAMS[name])
        if name not in ("aws", "sim"):  # an aws or sim call hidden in another program's arguments (an unknown wrapper)
            for k in range(1, len(argv) - 1):
                nxt = argv[k + 1]
                if os.path.basename(argv[k]) == "aws" and (NAME.match(nxt) or nxt.split("=", 1)[0] in
                                                           AWS_GLOBAL_WITH_VALUE | AWS_GLOBAL_FLAGS):
                    hidden = _aws_problem(argv[k + 1:])
                    if hidden:
                        out.append(hidden)
                if os.path.basename(argv[k]) == "sim" and nxt.startswith("--stage"):
                    hidden = _sim_problem(_without_redirections(argv[k + 1:]), aws, claude)
                    if hidden:
                        out.append(hidden)
        if name == "aws":
            problem = "Claude Code runs no AWS (only Kiro agents do)" if claude else \
                (_aws_level_problem(argv[1:], aws) or _aws_problem(argv[1:]))
        elif name == "sim":
            problem = _sim_problem(_without_redirections(argv[1:]), aws, claude)
        elif name == "git":
            problem = _git_problem(argv)
        elif name == "gh":
            problem = _gh_problem(argv)
        else:
            problem = _program_problem(name, argv)
        if problem:
            out.append(problem)
        if name in ("cdk", "aws-cdk", "npx", "npm", "node", "pnpm", "yarn", "bunx"):
            cdk = _cdk_problem(argv)
            if cdk:
                out.append(cdk)
        if name != "gh" and any(CREDENTIALS.search(a) for a in argv):
            out.append("reading or writing credentials or AWS configuration")
        elif name == "gh" and any(CREDENTIALS.search(a) for a in argv if " " not in a):
            out.append("reading credentials")
        if any(SIM_VENV.search(a) for a in argv if name != "gh" or " " not in a):
            out.append("the sim venv (~/.aiops/venvs): ops/aiops/bin/sim runs its code with the instance role")
    return sorted(set(out))


def command_of(payload) -> str | None:
    tool_input = payload.get("tool_input") if isinstance(payload, dict) else None
    if isinstance(tool_input, dict):
        for key in ("command", "cmd", "script"):
            if isinstance(tool_input.get(key), str):
                return tool_input[key]
    return None


# Programs that run code an agent wrote: an aws or sim call with one of these in its caller chain came from code.
INTERPRETERS = re.compile(r"^(?:python[0-9.]*|pypy[0-9.]*|node(?:js)?|deno|bun|perl[0-9.]*|ruby[0-9.]*|php[0-9.]*|"
                          r"lua(?:jit)?[0-9.]*|java|R|Rscript|julia|tclsh[0-9.]*|guile[0-9.]*|pwsh|gawk|mawk|awk)$")


def _parent(pid: int) -> int | None:
    try:
        with open(f"/proc/{pid}/stat", encoding="utf-8", errors="replace") as f:
            return int(f.read().rsplit(")", 1)[1].split()[1])
    except (OSError, ValueError, IndexError):
        return None


def from_code(caller: int, anchor: int | None) -> str | None:
    """Whether an aws or sim call came from code rather than from a command line the guard hook checked: the
    interpreter in its caller chain, or why the chain does not lead back to the job's kiro.sh (`anchor`). Without an
    anchor (a run outside a Kiro job, such as preflight's), only an interpreter counts. Linux only (/proc)."""
    p = caller
    for _ in range(64):
        if anchor is not None and p == anchor:
            return None
        if p is None or p <= 1:
            return "a process detached from the job's shell" if anchor is not None else None
        try:
            exe = os.path.basename(os.readlink(f"/proc/{p}/exe")).removesuffix(" (deleted)")
        except OSError:
            exe = ""  # another user's process: not one an agent started
        if INTERPRETERS.match(exe):
            return exe
        p = _parent(p)
    return "a caller chain deeper than 64 processes"


def argv_problem(argv: list[str], level: str, caller: int | None, anchor: int | None) -> str | None:
    """Why the aws or sim call `argv` may not run at the job's `level` (the wrappers in ops/aiops/bin ask)."""
    if not argv:
        return "no program (fail closed)"
    name = os.path.basename(argv[0])
    if name not in ("aws", "sim"):
        return f"{name}: the wrappers check only aws and sim"
    text = " ".join(argv)
    found = [why for pattern, why in TEXT if pattern.search(text)]
    if any(CREDENTIALS.search(a) for a in argv):
        found.append("reading or writing credentials or AWS configuration")
    if found:
        return "; ".join(found)
    code = from_code(caller, anchor) if caller is not None else None
    if code and level == "full":
        level = "read"
    if name == "aws":
        problem = _aws_level_problem(argv[1:], level) or _aws_problem(argv[1:])
    else:
        problem = _sim_problem(argv[1:], level)
    return f"{problem} (called from code: {code}, which gets aws reads at most and no sim)" if problem and code \
        else problem


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    own = argv[:argv.index("--argv")] if "--argv" in argv else argv  # the guard's own options come first
    level = next((a.split("=", 1)[1] for a in own if a.startswith("--aws=")), "none")  # no level: no AWS
    if level not in ("full", "read", "none"):
        print(f"aiops guard blocked this command: unknown --aws level {level!r}", file=sys.stderr)
        return 2
    if "--argv" in argv:  # a wrapper in ops/aiops/bin checks one call before it starts the real program
        caller = next((a.split("=", 1)[1] for a in own if a.startswith("--caller=")), None)
        anchor = os.environ.get("AIOPS_KIRO_SH")
        try:
            problem = argv_problem(argv[len(own) + 1:], level, int(caller) if caller else None,
                                   int(anchor) if anchor else None)
        except ValueError:
            problem = "a caller or kiro.sh process id that is not a number (fail closed)"
        if problem:
            print(f"aiops guard blocked this call: {problem}", file=sys.stderr)
            return 2
        return 0
    raw = sys.stdin.read()
    try:
        payload = json.loads(raw) if raw.strip() else {}
    except json.JSONDecodeError:
        print("aiops guard blocked this command: the tool call is not JSON", file=sys.stderr)
        return 2
    command = command_of(payload)
    tool = payload.get("tool_name") if isinstance(payload, dict) else None
    if command is None:
        # The hooks match shell tools only. A shell call whose command cannot be read is blocked (fail closed).
        if tool and re.search(r"bash|shell|pwsh", str(tool), re.I):
            print(f"aiops guard blocked this command: cannot read the command of {tool}", file=sys.stderr)
            return 2
        return 0
    found = reasons(command, claude=(tool == "Bash"), aws=level)  # Claude Code's shell tool is "Bash"; Kiro's are not
    if found:
        print("aiops guard blocked this command: " + "; ".join(found), file=sys.stderr)
        return 2
    return 0


def fail_closed() -> int:
    """main(), with every fault of the guard itself as a refusal: a hook that ends with another code than 2 may let the
    call go on."""
    try:
        return main()
    except Exception as exc:  # noqa: BLE001: whatever it is, the command was not checked
        print(f"aiops guard blocked this command: the guard failed on it ({type(exc).__name__})", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(fail_closed())
