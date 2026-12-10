# Shared shell helpers for the AIOps scripts. Source it; do not run it.
# Sets AIOPS_DIR (this folder), AIOPS_REPO (the main checkout) and AIOPS_HOME (always ~/.aiops: the Claude Code and
# Kiro permission rules name that path). Reads aiops.env, then the host's ~/.aiops/aiops.env, as NAME=value lines:
# never executed. Secrets (~/.aiops/secrets.env) are read by cycle.sh and preflight.sh only, never in a Kiro job.

# CDPATH= because cd prints the folder it finds through an exported CDPATH, and $(...) would hold it twice.
AIOPS_DIR="$(CDPATH= cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
AIOPS_REPO="$( (git -C "$AIOPS_DIR" rev-parse --path-format=absolute --git-common-dir 2>/dev/null || true) \
  | sed 's#/\.git$##')"
[ -n "$AIOPS_REPO" ] || AIOPS_REPO="$(cd "$AIOPS_DIR/../.." && pwd)"
AIOPS_HOME="$HOME/.aiops"
export AIOPS_DIR AIOPS_REPO AIOPS_HOME

aiops_die() { echo "aiops: $*" >&2; exit 1; }

# Reads NAME=value lines (a value ends at whitespace; # starts a comment) and exports them. Nothing is executed.
aiops_read_env() {
  local line
  [ -f "$1" ] || return 0
  while IFS= read -r line || [ -n "$line" ]; do
    if [[ "$line" =~ ^([A-Z_][A-Z0-9_]*)=([^[:space:]#]*) ]]; then
      export "${BASH_REMATCH[1]}=${BASH_REMATCH[2]}"
    fi
  done < "$1"
}

aiops_read_env "$AIOPS_DIR/aiops.env"
_aiops_committed_models="$AIOPS_KIRO_MODEL|$AIOPS_KIRO_EFFORT|$AIOPS_CLAUDE_MODEL"
aiops_read_env "$AIOPS_HOME/aiops.env"
# The models are fixed in the repository (make_agents.py writes them into every agent); a host may not override them.
[ "$_aiops_committed_models" = "$AIOPS_KIRO_MODEL|$AIOPS_KIRO_EFFORT|$AIOPS_CLAUDE_MODEL" ] \
  || aiops_die "~/.aiops/aiops.env overrides a model or the effort; change ops/aiops/aiops.env and run make_agents.py instead"

AIOPS_PROTECTED=(AGENTS.md CLAUDE.md .kiro/steering .kiro/agents .kiro/settings .kiro/hooks .github docs/20-specs \
  ops/aiops .claude)

# The sim CLI's venv, at a fixed path: ops/aiops/bin/sim runs the CLI from it (bootstrap.sh builds it; cycle.sh
# rebuilds it when main's sim/ or cli/ dependencies change).
AIOPS_SIM_VENV="$AIOPS_HOME/venvs/sim"
export AIOPS_SIM_VENV

# A fingerprint of what the sim venv is built from: main's sim/ and cli/ pyproject.toml.
aiops_sim_venv_stamp() {
  cat "$AIOPS_REPO/sim/pyproject.toml" "$AIOPS_REPO/cli/pyproject.toml" | sha256sum | cut -c1-16
}

# Runs a command with nothing of this shell's environment but HOME and PATH. The sim venv runs main's sim/ and cli/
# code, so it never runs with the environment where cycle.sh has loaded Claude Code's sign-in (defense in depth: job
# code runs as the same Linux user).
aiops_clean_env() { env -i HOME="$HOME" PATH="$PATH" LANG=C.UTF-8 "$@"; }

# Whether the sim venv must be built: there is none, or main's sim/ or cli/ dependencies changed since it was.
aiops_sim_venv_due() {
  [ ! -x "$AIOPS_SIM_VENV/bin/python" ] \
    || [ "$(cat "$AIOPS_SIM_VENV/aiops-stamp" 2>/dev/null || true)" != "$(aiops_sim_venv_stamp)" ]
}

# Builds the sim venv: Python 3.12 (AGENTS §3), with sim/ and cli/ of the main checkout installed editable, so the code
# follows main, which cycle.sh keeps current. cli/ pins botocore[crt] for `aws login` credentials (#56); the venv uses
# the instance role, which does not need it. It is built beside the old one and swapped in only once it works, so a
# failed build (PyPI out of reach, say) leaves the old venv in place. A sim call at the moment of the swap can fail once.
aiops_sim_venv_install() {
  local py new="$AIOPS_SIM_VENV.new" old="$AIOPS_SIM_VENV.old"
  py="$(command -v python3.12 || true)"
  [ -n "$py" ] || { echo "aiops: python3.12 is not installed (bash ops/aiops/bootstrap.sh --install)" >&2; return 1; }
  mkdir -p "$(dirname "$AIOPS_SIM_VENV")"
  rm -rf "$new" "$old"
  aiops_clean_env "$py" -m venv "$new" || return 1
  aiops_clean_env "$new/bin/python" -m pip install --quiet --disable-pip-version-check \
    -e "$AIOPS_REPO/sim" -e "$AIOPS_REPO/cli" || { rm -rf "$new"; return 1; }
  (cd / && aiops_clean_env "$new/bin/python" -I -m simcli --help >/dev/null) || { rm -rf "$new"; return 1; }
  aiops_sim_venv_stamp > "$new/aiops-stamp"
  if [ -e "$AIOPS_SIM_VENV" ]; then mv "$AIOPS_SIM_VENV" "$old"; fi
  mv "$new" "$AIOPS_SIM_VENV"
  rm -rf "$old"
}

# Prints what is wrong with the sim venv, or nothing. Two problems leave the loop running (preflight warns):
# - "unusable:" the CLI does not start, as when a merge broke main's cli/ (the venv imports main's code); sim is
#   unavailable until main is fixed, and the loop must keep running to fix it;
# - "stale:" a venv built for other dependencies than main's; it still works, and cycle.sh builds a new one.
aiops_sim_venv_problem() {
  local py="$AIOPS_SIM_VENV/bin/python"
  if [ ! -x "$py" ]; then
    echo "there is no sim venv at $AIOPS_SIM_VENV"
  elif ! aiops_clean_env "$py" -I -c 'import sys; sys.exit(sys.version_info[:2] != (3, 12))' 2>/dev/null; then
    echo "the sim venv at $AIOPS_SIM_VENV is not Python 3.12"
  elif ! (cd / && aiops_clean_env "$py" -I -m simcli --help >/dev/null 2>&1); then
    echo "unusable: the sim venv at $AIOPS_SIM_VENV cannot start the sim CLI (does main's cli/ import?)"
  elif aiops_sim_venv_due; then
    echo "stale: the sim venv at $AIOPS_SIM_VENV was built for other sim/ or cli/ dependencies than main's"
  fi
}

# The AWS level of a Kiro job: the highest among its agent and every agent it can start, read from the agent files the
# job runs (<worktree>/.kiro/agents). Prints full, read or none; fails if an agent's file is missing or unreadable.
aiops_job_aws_level() {
  python3 - "$1/.kiro/agents" "$2" <<'EOF'
import json, re, sys
from pathlib import Path
folder, todo, seen = Path(sys.argv[1]), [sys.argv[2]], set()
rank, best = {"none": 0, "read": 1, "full": 2}, "none"
while todo:
    name = todo.pop()
    if name in seen:
        continue
    seen.add(name)
    agent = json.loads((folder / f"{name}.json").read_text(encoding="utf-8"))
    for hook in agent.get("hooks", []):
        m = re.search(r"--aws=(full|read|none)\b", hook.get("action", {}).get("command", ""))
        if m and rank[m.group(1)] > rank[best]:
            best = m.group(1)
    for rule in agent.get("permissions", {}).get("rules", []):
        if rule.get("capability") == "subagent" and rule.get("effect") == "allow":
            todo += rule.get("match", [])
print(best)
EOF
}

# What ~/.aws holds besides the AWS CLI's own session database (~/.aws/cli/cache/session.db and its SQLite side
# files, which CLI v2 writes on first use and which hold no credentials). Anything else is refused: a config or
# credentials file could hold static keys, run a command or name another identity, and the sso, login and cli caches
# hold credentials. The instance role needs none of them. Prints nothing when ~/.aws is clean or absent.
aiops_aws_files() {
  if [ -L "$HOME/.aws" ]; then echo "$HOME/.aws (a link)"; return 0; fi
  [ -d "$HOME/.aws" ] || { [ ! -e "$HOME/.aws" ] || echo "$HOME/.aws (not a folder)"; return 0; }
  find "$HOME/.aws" -mindepth 1 ! -type d ! -path "$HOME/.aws/cli/cache/session.db" \
    ! -path "$HOME/.aws/cli/cache/session.db-*" 2>/dev/null || echo "$HOME/.aws (cannot be read)"
}

# The PATH for the systemd units: the folders where this shell finds the loop's tools (node from nvm, claude and
# kiro-cli in ~/.local/bin...), then the usual ones, without repeats. A cycle under the timer then finds the same
# tools preflight finds by hand. Fails when a folder's name could not sit in a unit file.
aiops_unit_path() {
  local t p d out=""
  for t in node npm npx claude kiro-cli gh git docker python3 jq flock aws; do
    p="$(command -v "$t" 2>/dev/null || true)"
    case "$p" in /*) d="$(dirname "$p")";; *) continue;; esac
    case ":$out:" in *":$d:"*) ;; *) out="${out:+$out:}$d";; esac
  done
  for d in "$HOME/.local/bin" /usr/local/bin /usr/bin /bin; do
    case ":$out:" in *":$d:"*) ;; *) out="${out:+$out:}$d";; esac
  done
  [[ "$out" =~ ^[A-Za-z0-9/._:+-]+$ ]] || { echo "a tool's folder has a name a unit file cannot hold: $out" >&2; return 1; }
  echo "$out"
}

# Version a >= version b (dotted numbers).
aiops_version_ge() { [ "$(printf '%s\n%s\n' "$2" "$1" | sort -V | head -n1)" = "$2" ]; }

# Fails unless the Kiro account lists the configured model: headless Kiro would warn and carry on with another one.
aiops_kiro_model_available() {
  local models
  models="$(kiro-cli chat --list-models --format json 2>/dev/null)" || return 1
  printf '%s' "$models" | python3 -c '
import json, sys
want = sys.argv[1]
data = json.load(sys.stdin)
def ids(x):
    if isinstance(x, dict):
        for k, v in x.items():
            if k in ("id", "model_id", "modelId", "name") and isinstance(v, str):
                yield v
            else:
                yield from ids(v)
    elif isinstance(x, list):
        for v in x:
            yield from ids(v)
sys.exit(0 if want in set(ids(data)) else 1)
' "$AIOPS_KIRO_MODEL"
}

# Prints the protected paths a worktree changed itself. A protected file counts only if its working copy matches
# neither origin/main's version nor the version where the batch forked from main: so main moving on, or a merge of
# main in progress, is not a change, but an edit by an agent is. Untracked protected files always count.
aiops_protected_changes() {
  local wt="$1" base f
  base="$(git -C "$wt" merge-base origin/main HEAD 2>/dev/null || git -C "$wt" rev-parse HEAD)"
  {
    git -C "$wt" status --porcelain --untracked-files=all -- "${AIOPS_PROTECTED[@]}" | while IFS= read -r f; do
      case "$f" in "??"*) echo "untracked:${f:3}";; *) echo "${f:3}";; esac
    done
    git -C "$wt" diff --name-only "$base" HEAD -- "${AIOPS_PROTECTED[@]}"
  } | sort -u | while IFS= read -r f; do
    [ -n "$f" ] || continue
    case "$f" in untracked:*) echo "$f"; continue;; esac
    f="${f##* -> }"
    git -C "$wt" diff --quiet origin/main -- "$f" 2>/dev/null && continue
    git -C "$wt" diff --quiet "$base" -- "$f" 2>/dev/null && continue
    echo "$f"
  done
}
