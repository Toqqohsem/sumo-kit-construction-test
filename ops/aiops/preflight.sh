#!/usr/bin/env bash
# Checks the agent host before every cycle (cycle.sh) and after setup. Prints "preflight: ok" or stops on the first
# problem. Never calls an AWS API: it only looks for credentials, so that it can refuse to run if any exist.
# Usage: bash ops/aiops/preflight.sh
set -euo pipefail
. "$(dirname "$0")/lib.sh"

fail() { echo "preflight: FAILED: $*" >&2; exit 1; }
note() { echo "preflight: $*"; }

# Claude Code's token sign-in, when preflight is run by hand (cycle.sh has already read it).
if [ -z "${CLAUDE_CODE_OAUTH_TOKEN:-}" ] && [ -f "$AIOPS_HOME/secrets.env" ]; then
  while IFS= read -r line; do
    if [[ "$line" =~ ^CLAUDE_CODE_OAUTH_TOKEN=(.+)$ ]]; then export CLAUDE_CODE_OAUTH_TOKEN="${BASH_REMATCH[1]}"; fi
  done < "$AIOPS_HOME/secrets.env"
fi
[ "$(uname -m)" = x86_64 ] || fail "the agent host must be x86_64 (the simulation image is linux/amd64)"

# 1. No AWS credentials anywhere an agent could pick them up (AGENTS §1; README "Safety" 1).
[ -z "$(env | grep '^AWS_' || true)" ] || fail "AWS_* variables are set in this environment"
[ -e "$HOME/.aws" ] && fail "$HOME/.aws exists; the agent host must hold no AWS credentials"
# Instance metadata: a role name under iam/security-credentials/ means an instance profile is attached.
token="$(curl -s --max-time 2 -X PUT http://169.254.169.254/latest/api/token \
  -H 'X-aws-ec2-metadata-token-ttl-seconds: 60' 2>/dev/null || true)"
if [ -n "$token" ]; then
  role="$(curl -s --max-time 2 -H "X-aws-ec2-metadata-token: $token" \
    http://169.254.169.254/latest/meta-data/iam/security-credentials/ 2>/dev/null || true)"
  case "$role" in
    ""|*"404"*|*"Not Found"*) note "no instance profile";;
    *) fail "an instance profile ($role) is attached; detach it: the agents must hold no AWS credentials";;
  esac
else
  note "instance metadata not reachable (no IMDSv2 token); no instance profile visible"
fi

# 2. Ahmad has applied the rule change the loop needs (ops/aiops/PROPOSED-RULES.md). Until then AGENTS.md says Kiro
#    writes no specs and builds no modules, and the agents would run under contradictory rules.
grep -qE '^(> ?)?### The AIOps loop on the agent host' "$AIOPS_REPO/AGENTS.md" \
  || fail "AGENTS.md has no \"### The AIOps loop on the agent host\" section: Ahmad applies ops/aiops/PROPOSED-RULES.md first"

# 3. Tools and sign-ins.
for t in git gh docker python3 flock systemd-run journalctl node claude kiro-cli; do
  command -v "$t" >/dev/null || fail "$t is not installed (see ops/aiops/README.md, One-time setup)"
done
docker info >/dev/null 2>&1 || fail "docker is not running, or $USER is not in the docker group"
gh auth status >/dev/null 2>&1 || fail "gh is not signed in (gh auth login, as the bot account)"
gh_user="$(gh api user --jq .login 2>/dev/null || true)"
[ "$gh_user" != "$AIOPS_OWNER" ] || fail "gh is signed in as $AIOPS_OWNER: the loop must use its own account, or its comments would count as decisions and it could merge"
[ -n "$gh_user" ] || fail "cannot read the gh login"
[ -n "$(git -C "$AIOPS_REPO" config user.email || true)" ] || fail "git has no user.email (run bootstrap.sh again after gh auth login)"
[ "$(git -C "$AIOPS_REPO" config core.hooksPath || true)" = /dev/null ] || fail "core.hooksPath is not /dev/null (bootstrap.sh)"
git -C "$AIOPS_REPO" ls-remote -q --heads origin >/dev/null 2>&1 || fail "cannot reach origin (gh auth setup-git, as the bot account)"
cv="$(claude --version 2>/dev/null | grep -Eo '[0-9]+\.[0-9]+\.[0-9]+' | head -n1)"
[ -n "$cv" ] || fail "cannot read claude --version"
aiops_version_ge "$cv" "$AIOPS_CLAUDE_MIN_VERSION" || fail "Claude Code $cv is older than $AIOPS_CLAUDE_MIN_VERSION (Fable 5.2)"
claude auth status --text >/dev/null 2>&1 || fail "Claude Code is not signed in (claude auth login, or CLAUDE_CODE_OAUTH_TOKEN)"
[ -z "${ANTHROPIC_API_KEY:-}" ] || note "WARNING: ANTHROPIC_API_KEY is set; Claude Code bills the API, not the subscription"
kiro-cli whoami >/dev/null 2>&1 || fail "Kiro is not signed in (kiro-cli login --use-device-flow)"
aiops_kiro_model_available || fail "Kiro does not list $AIOPS_KIRO_MODEL for this account (Fable 5.2 is for Kiro Enterprise orgs whose admin approved it); the cycle will not run on another model"

# 4. Configuration: every Kiro agent on the configured model, the guards in place, and they work.
python3 "$AIOPS_DIR/check_config.py" || fail "configuration check (ops/aiops/check_config.py)"
python3 "$AIOPS_DIR/test_guard.py" >/dev/null || fail "guard self-test (python3 ops/aiops/test_guard.py)"
for agent in "$AIOPS_REPO"/.kiro/agents/*.json; do
  kiro-cli agent validate --path "$agent" >/dev/null 2>&1 || fail "kiro-cli agent validate --path $agent"
done

note "Claude Code $cv on $AIOPS_CLAUDE_MODEL; Kiro on $AIOPS_KIRO_MODEL at effort $AIOPS_KIRO_EFFORT; gh as ${gh_user:-?}"
echo "preflight: ok"
