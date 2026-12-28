#!/usr/bin/env bash
# One-time setup of the agent host (idempotent; run it again after signing in). Run it as the agent user (ubuntu),
# from the repository checkout the loop will use:
#   bash ops/aiops/bootstrap.sh            check, create ~/.aiops, install the systemd user units (timer left off)
#   bash ops/aiops/bootstrap.sh --install  also install missing tools (asks for sudo; downloads the official
#                                           installers of Claude Code and Kiro CLI)
# It never configures AWS: the agents use the instance role (AIOPS_AWS_ROLE), and it refuses static keys and AWS
# files (all of ~/.aws but the CLI's own session database). With AWS on, it builds the sim CLI's venv
# (~/.aiops/venvs/sim; ops/aiops/bin/sim runs the CLI from it). Sign-ins stay with Ahmad
# (README, "One-time setup"). When gh is signed in, it also creates the labels and the decisions digest issue.
set -euo pipefail
. "$(dirname "$0")/lib.sh"

[ "$(id -u)" -ne 0 ] || aiops_die "run as the agent user, not root"
[ "$(uname -s)" = Linux ] || aiops_die "the agent host is Linux"
install=0
[ "${1:-}" = --install ] && install=1

echo "== tools"
missing=()
for t in git gh docker python3 flock jq node claude kiro-cli; do command -v "$t" >/dev/null || missing+=("$t"); done
if [ ${#missing[@]} -gt 0 ]; then
  echo "missing: ${missing[*]}"
  if [ $install -eq 1 ]; then
    sudo apt-get update -y
    sudo apt-get install -y git python3 util-linux jq ca-certificates curl gnupg
    command -v gh >/dev/null || sudo apt-get install -y gh
    command -v node >/dev/null || { curl -fsSL https://deb.nodesource.com/setup_24.x | sudo -E bash - \
      && sudo apt-get install -y nodejs; }   # Node 24 LTS (AGENTS §3), for infra's npm commands
    if ! command -v docker >/dev/null; then
      sudo apt-get install -y docker.io && sudo usermod -aG docker "$USER"
      echo "added $USER to the docker group. Reboot the host (sudo reboot) so the systemd user manager, which the"
      echo "timer uses, gets the group too; then run this again."
      exit 0
    fi
    command -v claude >/dev/null || curl -fsSL https://claude.ai/install.sh | bash -s stable
    command -v kiro-cli >/dev/null || curl -fsSL https://cli.kiro.dev/install | bash
  else
    echo "install them (or run with --install), then run this again"
  fi
fi

echo "== AWS: the instance role ${AIOPS_AWS_ROLE:-(none)} only, never static keys or ~/.aws"
[ -z "$(env | grep -E '^AWS_' | grep -vE '^AWS_(REGION|DEFAULT_REGION|PAGER)=' || true)" ] \
  || aiops_die "AWS_* variables other than the Region are set; remove them: the agents use the instance role only"
aws_files="$(aiops_aws_files)"
[ -z "$aws_files" ] \
  || aiops_die "remove $(echo "$aws_files" | head -n 3 | tr '\n' ' ')(the instance role needs no AWS files)"
if [ -n "${AIOPS_AWS_ROLE:-}" ] && ! aws --version 2>&1 | grep -q '^aws-cli/2'; then
  if [ $install -eq 1 ]; then   # AWS CLI v2, AWS's own installer, over HTTPS (Ubuntu no longer packages it)
    sudo apt-get update -y && sudo apt-get install -y unzip
    tmp="$(mktemp -d)"
    curl -fsSL https://awscli.amazonaws.com/awscli-exe-linux-x86_64.zip -o "$tmp/awscliv2.zip"
    unzip -q "$tmp/awscliv2.zip" -d "$tmp"
    sudo "$tmp/aws/install" --update
    rm -rf "$tmp"
    aws --version 2>&1 | grep -q '^aws-cli/2' || aiops_die "the AWS CLI v2 install did not work"
  else
    echo "the AWS CLI v2 is missing (run with --install)"
  fi
fi
if [ -n "${AIOPS_AWS_ROLE:-}" ]; then   # the sim CLI for the agents with full AWS (ops/aiops/bin/sim)
  if ! python3.12 -c 'import ensurepip, venv' >/dev/null 2>&1; then
    if [ $install -eq 1 ]; then sudo apt-get update -y && sudo apt-get install -y python3.12 python3.12-venv
    else echo "python3.12 and its venv module are missing (run with --install)"
    fi
  fi
  if python3.12 -c 'import ensurepip, venv' >/dev/null 2>&1 && [ -n "$(aiops_sim_venv_problem)" ]; then
    echo "== the sim CLI's venv $AIOPS_SIM_VENV (sim/ and cli/ of $AIOPS_REPO, editable)"
    aiops_sim_venv_install || aiops_die "cannot build the sim venv $AIOPS_SIM_VENV"
    problem="$(aiops_sim_venv_problem)"
    [ -z "$problem" ] || aiops_die "$problem"
    echo "built; check the route from the main checkout as README, Running it, shows"
  fi
fi
echo "ok (preflight.sh checks the attached role, its identity, what its policy allows, and the agents' route to it)"

echo "== state folder $AIOPS_HOME"
mkdir -p "$AIOPS_HOME"/{logs,jobs,worktrees,briefs}
chmod 700 "$AIOPS_HOME"
[ -f "$AIOPS_HOME/aiops.env" ] || printf '# Host overrides of ops/aiops/aiops.env\n' > "$AIOPS_HOME/aiops.env"
[ -f "$AIOPS_HOME/secrets.env" ] || { : > "$AIOPS_HOME/secrets.env"; }
chmod 600 "$AIOPS_HOME/secrets.env"
git -C "$AIOPS_REPO" config core.hooksPath /dev/null   # no repository hook runs for the loop (jobs.sh also passes it)
id -nG | grep -qw docker || aiops_die "$USER is not in the docker group (in this login); reboot after adding it"

echo "== Claude Code: no auto-update under the timer"
mkdir -p "$HOME/.claude"
python3 - "$HOME/.claude/settings.json" <<'EOF'
import json, sys
from pathlib import Path
p = Path(sys.argv[1])
data = json.loads(p.read_text()) if p.exists() and p.read_text().strip() else {}
data.setdefault("env", {})["DISABLE_AUTOUPDATER"] = "1"
p.write_text(json.dumps(data, indent=2) + "\n")
EOF

echo "== systemd user units"
if ! loginctl show-user "$USER" --property=Linger 2>/dev/null | grep -q 'Linger=yes'; then
  sudo loginctl enable-linger "$USER"   # user units keep running without a login session
fi
units="$HOME/.config/systemd/user"
mkdir -p "$units"
unit_path="$(aiops_unit_path)" || aiops_die "cannot build the units' PATH"
for f in aiops-cycle.service aiops-cycle.timer aiops-failure.service; do
  sed -e "s#@REPO@#$AIOPS_REPO#g" -e "s#@PATH@#$unit_path#g" "$AIOPS_DIR/systemd/$f" > "$units/$f"
done
systemctl --user daemon-reload
echo "PATH under the timer: $unit_path (run bootstrap.sh again after installing or moving a tool)"
echo "installed; the timer stays off until: systemctl --user enable --now aiops-cycle.timer"

if gh auth status >/dev/null 2>&1; then
  echo "== git identity and credentials of the gh account"
  login="$(gh api user --jq .login)"
  uid="$(gh api user --jq .id)"
  [ "$login" != "$AIOPS_OWNER" ] || aiops_die "gh is signed in as $AIOPS_OWNER; sign in as the bot account"
  git -C "$AIOPS_REPO" config user.name "$login"
  git -C "$AIOPS_REPO" config user.email "$uid+$login@users.noreply.github.com"
  gh auth setup-git
  echo "== GitHub labels and the decisions digest ($AIOPS_REPO_SLUG)"
  while IFS='|' read -r name color desc; do
    gh label create "$name" --repo "$AIOPS_REPO_SLUG" --color "$color" --description "$desc" --force >/dev/null
  done <<'EOF'
aiops:new|ededed|AIOps: proposed, not yet accepted
aiops:ready|0e8a16|AIOps: accepted, waiting for a Kiro slot
aiops:kiro|1d76db|AIOps: a Kiro job is working on it
aiops:review|5319e7|AIOps: Claude and kiro-reviewer are reviewing
aiops:batched|c2e0c6|AIOps: reviewed, nothing blocking, committed on its batch branch
aiops:in-pr|0052cc|AIOps: in an open batch PR
aiops:digest|fbca04|AIOps: the decisions digest
needs-ahmad|d93f0b|Parked: a decision only Ahmad can make
kind:spec|bfdadc|Stage 30/40 spec work
kind:build|bfdadc|Stage 50/60 build work
kind:fix|bfdadc|A CI failure, review finding or bug
kind:worker|bfdadc|Data collection, simulation or scenario run
module:m1|c5def5|M1 infra baseline
module:m2|c5def5|M2 simulation container
module:m3|c5def5|M3 network build
module:m4|c5def5|M4 study runner
module:m4b|c5def5|M4b world layer
module:m5a|c5def5|M5a population
module:m5b|c5def5|M5b personas and deliveries
module:m6|c5def5|M6 viewer
module:m7|c5def5|M7 render
module:m8|c5def5|M8 phase 2
module:ops|c5def5|The AIOps setup itself (a proposal for Ahmad)
EOF
  if [ -z "$(gh issue list --repo "$AIOPS_REPO_SLUG" --label aiops:digest --state open --json number --jq '.[].number')" ]; then
    gh issue create --repo "$AIOPS_REPO_SLUG" --label aiops:digest --title "AIOps: decisions waiting" \
      --body "Every ticket parked with \`needs-ahmad\`, with its question. The loop keeps this list current. Answer on each ticket; only comments by @$AIOPS_OWNER count as decisions." >/dev/null
    echo "created the digest issue"
  fi
else
  echo "== gh is not signed in yet: run gh auth login (as the bot account), then run this again for labels and the digest"
fi

echo
echo "Next (README, One-time setup): sign in to gh, claude and kiro-cli; then bash ops/aiops/preflight.sh;"
echo "then bash ops/aiops/jobs.sh smoke and read its report; then systemctl --user enable --now aiops-cycle.timer"
