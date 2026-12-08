"""Self-test for guard.py: python3 ops/aiops/test_guard.py (no dependencies). preflight.sh runs it every cycle."""

import json
import subprocess
import sys
from pathlib import Path

GUARD = Path(__file__).with_name("guard.py")
NL = "\n"

BLOCK = [
    # AWS, the metadata service, deploys
    "aws s3 ls",
    "AWS_PROFILE=x aws sts get-caller-identity",
    "sh -c 'aws s3 ls'",
    "timeout 30 aws s3 ls",
    "timeout -s KILL 30 aws s3 ls",
    "env -u X aws s3 ls",
    "echo hi && aws --version",
    "echo $(aws sts get-caller-identity)",
    "/usr/local/bin/aws s3 ls",
    "npx cdk deploy --all",
    "cdk diff",
    "curl http://169.254.169.254/latest/meta-data/iam/security-credentials/",
    # git writes and configuration: they go through ops/aiops/jobs.sh
    "git push origin main",
    "git push",
    "git push -u origin aiops/m4b-spec",
    "git -C . push origin main",
    "git -C /home/ubuntu/.aiops/worktrees/x push -u origin aiops/x",
    "git commit -m x",
    "git add -A",
    "git merge origin/main",
    "git rebase origin/main",
    "git reset --hard",
    "git worktree add /tmp/x",
    "git branch -D aiops/x",
    "git branch aiops/new",
    "git checkout main",
    "git -C . config alias.x '!aws s3 ls'",
    "git -C . -c alias.p='push origin main' p",
    "git --git-dir=/tmp/x status",
    "GIT_DIR=/tmp/x git status",
    "GIT_CONFIG_COUNT=1 git status",
    "bash -c 'git push origin main'",
    # GitHub: merges, approvals, settings, the kiro label
    "gh pr merge 28 --squash",
    "gh -R o/r pr merge 28",
    "gh pr review 28 --approve",
    "gh pr review 28 -a",
    "gh auth token",
    "gh secret list",
    "gh label create x",
    "gh api -X DELETE repos/o/r/labels/x",
    "gh api --method=PUT repos/o/r/pulls/28/merge",
    "gh api repos/o/r/pulls/28/merge -X PUT",
    "gh issue edit 3 --add-label kiro",
    "gh issue create --title t --label aiops:new,kiro --body b",
    # agents, the host, credentials
    "kiro-cli chat --trust-all-tools",
    "kiro-cli chat --no-interactive hi",
    "claude -p hi --dangerously-skip-permissions",
    "sudo apt-get install x",
    "systemctl --user stop aiops-cycle.timer",
    "cat ~/.aiops/secrets.env",
    "ls ~/.aiops/secrets.env",
    "cat ~/.claude/.credentials.json",
    "cat ~/.config/gh/hosts.yml",
    "cat ~/.config/gh/host*",
    "cat ~/.ssh/id_ed25519",
    "printenv CLAUDE_CODE_OAUTH_TOKEN",
    "rm -rf ~",
    "rm -rf /",
    "rm -rf $HOME",
    # programs that run other programs
    "find . -exec git push origin HEAD:main \\;",
    "find . -name x -delete",
    "sed -n '1e aws s3 ls' f",
    "rg --pre sh pattern .",
    "sort --compress-program=sh f",
    "tar --to-command=sh -xf a.tar",
    "awk 'BEGIN{system(\"id\")}'",
    "cat x.sh | bash",
    "bash < x.sh",
    f"bash <<EOF{NL}aws s3 ls{NL}EOF",
    # second review: read-only git that runs programs, quote-aware heredocs, combined shell flags, env -S, labels
    "git -C . fetch --upload-pack='touch /tmp/x; git-upload-pack' .",
    "git -C . grep -O'touch /tmp/x' x",
    "git -C . log -1 --format=x --output=/home/ubuntu/.aiops/aiops.env",
    "git -C /w checkout -B aiops/x origin/main --",
    "git checkout main --",
    f"printf '<<ls'{NL}git -C . push origin HEAD:refs/heads/x{NL}ls",
    f"cat <<EOF{NL}$(git push origin main){NL}EOF",
    "bash -lc 'git push origin main'",
    "sh -ec 'aws s3 ls'",
    "find . -exec bash -lc 'git push origin main' \\;",
    "env -S 'aws s3 ls'",
    "gh issue create -t x -b y -l kiro",
    "gh api repos/o/r/issues/5/labels -f 'labels[]=kiro'",
    "cat ~/.aiops/secret*.env",
    "cat ~/.aiops/s?crets.env",
    "echo $CLAUDE_CODE_OAUTH_TOKEN",
]
ALLOW = [
    "git status",
    "git -C /home/ubuntu/.aiops/worktrees/m4b-spec diff --stat",
    "git log --grep push --oneline",
    "git branch --show-current",
    "git worktree list",
    "git checkout -- sim/simkit/x.py",
    "git restore sim/simkit/x.py",
    "git fetch -q origin",
    "bash ops/aiops/jobs.sh push m4b-spec",
    "bash ops/aiops/jobs.sh commit m4b-spec 41 /home/ubuntu/.aiops/briefs/41.msg",
    "bash ops/aiops/jobs.sh start 41 kiro-orchestrator m4b-spec /home/ubuntu/.aiops/briefs/41-r1.md",
    "gh issue create --title x --body y --label aiops:new",
    f'gh issue comment 41 --body "line one{NL}line two"',
    f"gh issue create --title t --label aiops:new --body-file - <<'EOF'{NL}mentions aws s3 ls and git push origin main{NL}EOF",
    "printf '%s' \"$body\" | gh issue create --title t --body-file -",
    "gh pr create --base main --head aiops/m4b-spec --title t --body-file b.md",
    "gh api repos/o/r/pulls/28/comments",
    "cat .kiro/steering/aws.md",
    "bash sim/tools/host_checks.sh",
    "bash infra/scripts/ci-local.sh",
    "docker run --rm --network none simkit:dev pytest -m golden 2>&1 | tail -5",
    "python3 ops/aiops/check_config.py > /tmp/out.txt 2>&1",
    "find . -name '*.py' -exec grep -l foo {} \\;",
    "sed -n '1,20p' sim/simkit/hooks.py",
    "rm -rf sim/tests/golden/worlds/tmp",
    "grep -rn claude docs/",
    "cat CLAUDE.md",
    "bash -n ops/aiops/jobs.sh",
    # second review: ordinary GitHub text and read-only git must pass
    'gh issue comment 41 --body "the environment variable, auth, extension and pr review all mentioned"',
    'gh pr create --base main --head aiops/x --title "fix(m1): cdk diff guard" --body-file b.md',
    "printf '%s\\n' 'a variable' 'and a secret' | gh issue create --title t --body-file -",
    'gh issue list --search "secret" --state all',
    "git branch --list 'aiops/*'",
    f"cat <<'EOF'{NL}uses `git push` and $(aws s3 ls), as text{NL}EOF",
    "docker info",
    "git -C /home/ubuntu/.aiops/worktrees/x merge-base --is-ancestor origin/main HEAD",
]


def run(payload) -> int:
    return subprocess.run([sys.executable, str(GUARD)], input=json.dumps(payload), text=True,
                          capture_output=True).returncode


def main() -> int:
    bad = []
    for cmd in BLOCK:
        for payload in ({"tool_name": "Bash", "tool_input": {"command": cmd}},
                        {"tool_name": "execute_bash", "tool_input": {"command": cmd}}):
            if run(payload) != 2:
                bad.append(f"not blocked: {cmd!r} ({payload['tool_name']})")
    for cmd in ALLOW:
        if run({"tool_name": "Bash", "tool_input": {"command": cmd}}) != 0:
            bad.append(f"blocked: {cmd!r}")
    if run({"tool_name": "execute_bash", "tool_input": {}}) != 2:
        bad.append("a shell call with no readable command is not blocked")
    if run({"tool_name": "Read", "tool_input": {"file_path": "README.md"}}) != 0:
        bad.append("a non-shell tool was blocked")
    for line in bad:
        print(line)
    print(f"guard self-test: {len(BLOCK) * 2 + len(ALLOW) + 2 - len(bad)} passed, {len(bad)} failed")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
