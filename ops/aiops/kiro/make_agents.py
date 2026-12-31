"""Generate the Kiro agents (.kiro/agents/*.json) and Kiro's workspace settings (.kiro/settings/cli.json) from one
table, so every agent at every level runs the same model at the same effort, with the same denies and guard.

    python3 ops/aiops/kiro/make_agents.py           write the files
    python3 ops/aiops/kiro/make_agents.py --check   exit 1 if a committed file differs (check_config.py runs this)

The model comes from ops/aiops/aiops.env (AIOPS_KIRO_MODEL). Effort `max` is set for that model in
.kiro/settings/cli.json (chat.modelDefaults), which every agent and sub-agent reads; kiro.sh also passes --effort.
Kiro CLI V3 format: `permissions.rules` (deny wins; in headless runs anything not allowed is denied).
"""

import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
AGENTS = REPO / ".kiro" / "agents"
SETTINGS = REPO / ".kiro" / "settings" / "cli.json"


def env_value(name: str) -> str:
    for line in (HERE.parent / "aiops.env").read_text(encoding="utf-8").splitlines():
        m = re.match(rf"^{name}=(\S+)", line)
        if m:
            return m.group(1)
    raise SystemExit(f"{name} is not set in ops/aiops/aiops.env")


MODEL = env_value("AIOPS_KIRO_MODEL")
EFFORT = env_value("AIOPS_KIRO_EFFORT")

RESOURCES = ["file://AGENTS.md", "file://ops/aiops/RULES.md", "file://ops/aiops/CONTEXT.md",
             "file://.kiro/steering/**/*.md"]
def guard(aws: str) -> dict:
    """The guard hook; `aws` is the agent's AWS level, which the guard enforces (full, read or none)."""
    return {"name": "aiops-guard", "trigger": "PreToolUse", "matcher": "^(execute_bash|execute_pwsh|shell|bash)$",
            "action": {"type": "command", "command": f"python3 ops/aiops/guard.py --aws={aws}"}}

READ_ONLY = ["pwd", "ls*", "cat *", "head *", "tail *", "wc *", "grep *", "rg *", "find *", "sort *", "uniq *",
             "cut *", "tr *", "paste *", "sed -n*", "diff *", "cmp *", "comm *", "od *", "sha256sum*", "zcat *",
             "gzip -dc*", "jq *", "file *", "stat *", "du *",
             "tree*", "echo *", "printf *", "date*", "git status*", "git diff*", "git log*", "git show*",
             "git ls-files*", "git check-attr*", "git check-ignore*", "git rev-parse*", "git rev-list*", "git branch*",
             "git blame*", "git grep*", "git cat-file*", "git merge-base*", "git reflog*", "git stash list*",
             "git ls-remote*", "gh issue view*", "gh issue list*",
             "gh pr view*", "gh pr list*", "gh pr checks*", "gh run view*", "gh run list*"]
# AWS through the instance role (Ahmad, 8 Dec 2026). Full use for the agents that build and record, with the study CLI
# (`sim --stage dev study ...`); reads for the rest; none for triage. DENY_SHELL and guard.py keep the irreversible
# out; the role's policy is the limit. In a Kiro job only `aws` and `sim` (ops/aiops/bin, first on the job's PATH)
# reach the role: code finds no credentials (kiro.sh), so the python, pytest, node and npm entries in TESTS stay
# runnable for every agent without being a way around its AWS level.
AWS_FULL = ["aws *", "sim *"]
AWS_READ = ["aws --version*", "aws sts get-caller-identity*", "aws s3 ls*", "aws * describe-*", "aws * list-*",
            "aws * get-*", "aws * head-*"]
TESTS = ["cd *", "bash -n *", "bash ops/aiops/evidence.sh *", "docker info*", "id*", "uname*", "nproc*", "bash sim/tools/*", "bash lambdas/checks.sh*", "bash infra/scripts/ci-local.sh*",
         "docker build*", "docker run*", "docker image*", "docker ps*", "python3 *", "python *", "pytest*", "ruff*",
         "npm --prefix *", "npm ci*", "npm test*", "npm run *", "npx *"]
EDITS = ["mkdir *", "cp *", "mv *", "rm *", "touch *", "gzip *", "tar *", "chmod *", "git restore*",
         "git checkout -- *"]
# Downloads. The orchestrator holds them too (Ahmad, 28 Dec 2026, ticket #68): the worker lead runs under it, and in a
# headless run what a sub-agent may run in the shell is the list of the session's own agent, not its own (measured on
# 11 Dec 2026 with kiro-reviewer and kiro-worker-lead). So every agent under the orchestrator can download as well.
FETCH = ["curl -fL*", "curl -fsSL*", "wget *", "osmium *"]
# Waiting for a build that outlives one shell call (ticket #90, point 6): the worker lead, and so the orchestrator too.
WAIT = ["sleep *"]
TRIAGE = ["gh issue create*", "gh issue comment*", "gh api repos/*", "gh label list*", "gh search*"]
DENY_SHELL = ["aws iam create*", "aws iam put*", "aws iam attach*", "aws iam update*", "aws iam add*",
              "aws sts assume-role*", "aws configure*", "aws cloudformation create*", "aws cloudformation update*",
              "aws cloudformation deploy*", "aws cloudformation execute*", "aws ec2 stop*", "aws s3 rb*",
              "aws s3 rm*", "aws s3 mv*", "aws * delete-*", "aws * terminate-*", "aws * remove-*", "*cdk deploy*", "*cdk bootstrap*", "*cdk diff*", "*cdk destroy*", "git push*", "git commit*",
              "git add*", "git config*", "git rebase*", "git reset*", "git merge", "git merge *", "git mergetool*", "git merge-file*", "git merge-index*",
              "git stash", "git stash -*", "git stash push*", "git stash save*", "git stash pop*", "git stash apply*",
              "git stash drop*", "git stash clear*", "git stash branch*", "git stash create*", "git stash store*",
              "git reflog expire*", "git reflog delete*", "git worktree*",
              "git -c*", "gh pr merge*",
              "gh pr create*", "gh pr review*", "gh pr edit*", "gh issue edit*", "gh issue close*", "gh auth*",
              "gh secret*", "gh repo*", "gh label delete*", "sudo*", "su *", "systemctl*", "systemd-run*",
              "loginctl*", "crontab*", "kiro-cli*", "claude*", "*169.254.169.254*"]
DENY_WRITE = ["~/.aws/**", "/home/ubuntu/.aws/**", "~/.aiops/venvs/**", "/home/ubuntu/.aiops/venvs/**",
              "~/.aiops/evidence/**", "/home/ubuntu/.aiops/evidence/**", "AGENTS.md", "CLAUDE.md", ".kiro/steering/**", ".kiro/agents/**", ".kiro/settings/**", ".kiro/hooks/**",
              ".github/**", "docs/20-specs/**", "ops/aiops/**", ".claude/**", ".git/**", "**/*.env", "**/*.pem",
              "**/*.key"]
SECRET_PATHS = [".aiops/secrets.env", ".claude/**", ".config/gh/**", ".kiro/**", ".local/share/kiro-cli/**",
                ".aws/**", ".ssh/**", ".git-credentials", ".docker/config.json"]
SECRETS = [f"~/{p}" for p in SECRET_PATHS] + [f"/home/ubuntu/{p}" for p in SECRET_PATHS]  # the agent host's user

# A headless run refuses a sub-agent that the session's own agent may not start, even when a lead asks for it (seen in
# #36's job, ticket #49 B). So the orchestrator's list names every specialist its leads use; its prompt still sends the
# work through a lead. check_config.py checks this for every agent.
LEADS = ["kiro-spec-lead", "kiro-build-lead", "kiro-fix-lead", "kiro-worker-lead"]
# Web access (Ahmad, 9 Dec 2026, ticket #45): fetch from documentation sites only, search allowed. Kiro matches web
# fetch by domain (`*` is the only wildcard), so a path such as github.com/eclipse-sumo cannot be scoped; GitHub stays
# out. A sub-agent's allow never grants more than its parent session allows, and a headless run refuses what the
# parent has no rule for (kiro.dev/docs/permissions, "Sub-agents"). So every agent that can start a web agent carries
# these rules too, without the `web` tool, which only the agents marked web in TABLE get.
WEB_DOMAINS = ["sumo.dlr.de", "docs.aws.amazon.com"]
WEB_RULES = [{"capability": "web_fetch", "match": WEB_DOMAINS, "effect": "allow"},
             {"capability": "web_search", "effect": "allow"}]

# name: (description, shell allow, write allow (None: no write), the sub-agents it may start, web)
TABLE = {
    "kiro-orchestrator": ("Secondary orchestrator: takes one ticket brief from Claude Code, picks the lead, "
                          "integrates and verifies the result, and reports.",
                          READ_ONLY + TESTS + EDITS + FETCH + WAIT + AWS_FULL, ["**"],
                          LEADS + ["kiro-coder", "kiro-tester", "kiro-verifier", "kiro-doc-writer", "kiro-reviewer",
                                   "kiro-researcher"], False),
    "kiro-spec-lead": ("Writes a module's stage 30/40 spec (.kiro/specs/<module>/) from the full spec, with "
                       "specialists; never invents answers to open questions.",
                       READ_ONLY + TESTS + EDITS + AWS_READ, [".kiro/specs/**"], ["kiro-researcher", "kiro-reviewer"],
                       True),
    "kiro-build-lead": ("Executes a module's tasks.md task by task, with specialists; runs each verification "
                        "before the next task.",
                        READ_ONLY + TESTS + EDITS + AWS_FULL, ["**"], ["kiro-researcher", "kiro-coder", "kiro-tester",
                                                                       "kiro-verifier", "kiro-reviewer"], False),
    "kiro-fix-lead": ("Fixes one CI failure, review finding or bug, with a test that fails before the fix.",
                      READ_ONLY + TESTS + EDITS + AWS_FULL, ["**"], ["kiro-researcher", "kiro-coder", "kiro-tester",
                                                                     "kiro-verifier", "kiro-doc-writer",
                                                                     "kiro-reviewer"], False),
    "kiro-worker-lead": ("Runs a data collection, simulation or scenario task with exact commands; decides "
                         "nothing.",
                         READ_ONLY + TESTS + EDITS + FETCH + WAIT + AWS_FULL, ["kiro-runs/**", "docs/60-evidence/**"],
                         ["kiro-researcher", "kiro-verifier", "kiro-doc-writer"], True),
    "kiro-researcher": ("Read-only: finds the facts a lead needs in the spec, the code of dependent modules, "
                        "SUMO's documentation, and AWS (describe, list, get).",
                        READ_ONLY + AWS_READ, None, [], True),
    "kiro-coder": ("Writes the code for one task or fix, within the files the lead names.",
                   READ_ONLY + TESTS + EDITS + AWS_READ, ["**"], [], False),
    "kiro-tester": ("Writes and runs the tests for one task or fix; makes sure each can fail.",
                    READ_ONLY + TESTS + EDITS + AWS_READ, ["sim/tests/**", "lambdas/**/tests/**", "cli/tests/**",
                                                 "infra/test/**", "viewer/**/*.test.*"], [], False),
    "kiro-verifier": ("Runs the verification commands exactly as written, recorded by evidence.sh, and reports their "
                      "exit codes and results.",
                      READ_ONLY + TESTS + AWS_FULL, None, [], False),
    "kiro-doc-writer": ("Writes docs/50 (completion report, deviations) for a batch; evidence.sh writes docs/60's "
                        "entries.",
                        READ_ONLY + TESTS + AWS_READ, ["docs/50-implementations/**", "docs/60-evidence/**"], [],
                        False),
    "kiro-reviewer": ("Independent read-only reviewer of every result, against the spec and the code it depends on.",
                      READ_ONLY + TESTS + AWS_READ, None, ["kiro-researcher"], False),
    "kiro-triage": ("Finds what needs doing or fixing and opens small AIOps tickets (label aiops:new); fixes "
                    "nothing.",
                    READ_ONLY + TRIAGE, None, ["kiro-researcher"], False),
}


def starts_web_agent(name: str, seen: frozenset = frozenset()) -> bool:
    """Whether `name` uses the web itself or can start, directly or through its sub-agents, an agent that does."""
    if name in seen:
        return False
    _, _, _, subagents, web = TABLE[name]
    return web or any(starts_web_agent(s, seen | {name}) for s in subagents)


def agent(name: str) -> dict:
    description, shell, write, subagents, web = TABLE[name]
    tools = ["read", "shell"] + (["write"] if write else []) + (["web"] if web else []) + \
        (["subagent"] if subagents else [])
    rules = [
        {"capability": "fs_read", "match": ["**"], "effect": "allow"},
        {"capability": "fs_read", "match": SECRETS, "effect": "deny"},
        {"capability": "shell", "match": sorted(set(shell)), "effect": "allow"},
        {"capability": "shell", "match": DENY_SHELL, "effect": "deny"},
        {"capability": "fs_write", "match": DENY_WRITE + ([] if write else ["**"]), "effect": "deny"},
    ]
    if write:
        rules.insert(2, {"capability": "fs_write", "match": write, "effect": "allow"})
    if starts_web_agent(name):
        rules += [dict(r) for r in WEB_RULES]
    if subagents:  # only these; headless Kiro denies anything not allowed (a blanket deny would beat this allow)
        rules.append({"capability": "subagent", "match": sorted(subagents), "effect": "allow"})
    else:
        rules.append({"capability": "subagent", "effect": "deny"})
    return {
        "name": name,
        "description": description,
        "model": MODEL,
        "prompt": f"file://../../ops/aiops/kiro/prompts/{name}.md",
        "tools": tools,
        "resources": RESOURCES,
        "permissions": {"rules": rules},
        "hooks": [guard("full" if "aws *" in shell else "read" if set(AWS_READ) <= set(shell) else "none")],
    }


def settings() -> dict:
    # Only the model's defaults: kiro.sh passes --agent and --model, so other Kiro sessions in this repo keep theirs.
    return {
        "chat.modelDefaults": {MODEL: {"output_config": {"effort": EFFORT},
                                       "thinking": {"type": "adaptive", "display": "summarized"}}},
    }


def render(obj: dict) -> str:
    return json.dumps(obj, indent=2) + "\n"


def files() -> dict[Path, str]:
    out = {AGENTS / f"{name}.json": render(agent(name)) for name in TABLE}
    out[SETTINGS] = render(settings())
    return out


def main(argv: list[str]) -> int:
    check = "--check" in argv
    bad = []
    for path, text in files().items():
        if check:
            if not path.exists() or path.read_text(encoding="utf-8") != text:
                bad.append(str(path.relative_to(REPO)))
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8", newline="\n")
    extra = sorted(p.name for p in AGENTS.glob("*.json") if p.stem not in TABLE) if AGENTS.exists() else []
    if check:
        for line in bad:
            print(f"differs from make_agents.py: {line}")
        for name in extra:
            print(f"not made by make_agents.py: .kiro/agents/{name}")
        return 1 if bad or extra else 0
    print(f"wrote {len(TABLE)} agents and .kiro/settings/cli.json for {MODEL} at effort {EFFORT}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
