#!/usr/bin/env bash
# Runs one Kiro job inside its transient unit (started by jobs.sh). Writes, in the job folder:
#   output.log   everything Kiro printed;
#   stderr.log   Kiro's warnings;
#   report.md    the agent's final report: from the last "=== REPORT ===" line on, or the output's tail;
#   status       one of:
#                  done
#                  failed:<exit code> | failed:stopped     Kiro failed, or the unit was stopped (timeout or by hand)
#                  refused:model <why>                    the account does not list the model, or Kiro could not set it
#                  refused:guardrails <paths>              the worktree's guardrails differed from main's before the run
#                  tampered:<paths>                        the run changed protected paths (agents, settings, rules...)
#                  modified:<paths>                        a read-only job (kiro-reviewer, or verify-* outside docs/50
#                                                          and docs/60) changed files it may not change
# Every run is pinned to the configured model and effort.
set -uo pipefail
. "$(dirname "$0")/lib.sh"
unset CLAUDE_CODE_OAUTH_TOKEN ANTHROPIC_API_KEY ANTHROPIC_AUTH_TOKEN GH_TOKEN GITHUB_TOKEN

dir="${1:?usage: kiro.sh <job folder>}"
agent="$(cat "$dir/agent")"
worktree="$(cat "$dir/worktree")"
ticket="$(cat "$dir/ticket")"

snapshot() {  # every changed or untracked path in the worktree, with a hash of its content
  git -C "$worktree" status --porcelain -z --untracked-files=all | while IFS= read -r -d '' entry; do
    case "$entry" in R*|C*) IFS= read -r -d '' _ || true;; esac
    p="${entry:3}"
    if [ -f "$worktree/$p" ]; then printf '%s %s\n' "$(sha256sum < "$worktree/$p" | cut -c1-16)" "$p"
    else printf 'gone %s\n' "$p"; fi
  done | sort
}

end_containers() {  # what the job started and left running (bin/docker labels it): nobody reads it any more
  local left
  left="$(timeout 20 docker ps -q --filter "label=aiops.job=$(basename "$dir")" 2>/dev/null)" || return 0
  [ -z "$left" ] || { timeout 20 docker kill $left >/dev/null 2>&1; echo "ended containers left running: $left" >> "$dir/stderr.log"; }
}

finish() {  # the status (unless one is already written), then the report
  local tampered
  end_containers
  tampered="$(aiops_protected_changes "$worktree" | tr '\n' ' ')"
  if [ ! -f "$dir/status" ]; then
    if [ -n "$tampered" ]; then
      echo "tampered:$tampered" > "$dir/status"
    else
      local moved
      moved="$(comm -13 "$dir/before.snapshot" <(snapshot) | cut -d' ' -f2- | sort -u)"
      if [ "$agent" = kiro-reviewer ] && [ -n "$moved" ]; then
        echo "modified:$(echo "$moved" | tr '\n' ' ')" > "$dir/status"
      elif [[ "$ticket" == verify-* ]] && echo "$moved" | grep -qvE '^(docs/50-implementations/|docs/60-evidence/|$)'; then
        echo "modified:$(echo "$moved" | grep -vE '^(docs/50-implementations/|docs/60-evidence/)' | tr '\n' ' ')" \
          > "$dir/status"
      else
        printf '%s\n' "$1" > "$dir/status"
      fi
    fi
  fi
  if grep -q '^=== REPORT ===' "$dir/output.log" 2>/dev/null; then
    awk '/^=== REPORT ===/{buf=""} {buf=buf $0 "\n"} END{printf "%s", buf}' "$dir/output.log" > "$dir/report.md"
  else
    tail -n 120 "$dir/output.log" > "$dir/report.md" 2>/dev/null || true
  fi
}
trap 'finish failed:stopped; exit 1' INT TERM

if ! aiops_kiro_model_available; then
  printf 'refused:model %s is not listed for this Kiro account\n' "$AIOPS_KIRO_MODEL" > "$dir/status"; exit 1
fi
cd "$worktree" || { echo "refused:guardrails no worktree $worktree" > "$dir/status"; exit 1; }
tampered="$(aiops_protected_changes "$worktree" | tr '\n' ' ')"
[ -z "$tampered" ] || { echo "refused:guardrails $tampered" > "$dir/status"; exit 1; }
snapshot > "$dir/before.snapshot"

# Kiro stops itself ten minutes before systemd would, so the report and status are always written.
export KIRO_HEADLESS_WORKFLOW_TIMEOUT_SECS=$((AIOPS_JOB_MAX_HOURS * 3600 - 600))
export KIRO_LOG_NO_COLOR=1
export AIOPS_BATCH="$(basename "$worktree")" AIOPS_JOB="$(basename "$dir")"   # bin/docker: whose images and containers
export AIOPS_AGENT="$agent"   # evidence.sh records nothing in a review job
# AWS (ops/aiops/RULES.md, AWS). Code in the job finds no instance credentials: every AWS SDK and the AWS CLI honour
# AWS_EC2_METADATA_DISABLED, so Python, node, tests and scripts get none. The job reaches the instance role only through
# ops/aiops/bin/aws and ops/aiops/bin/sim, first on the PATH, which check each call at the job's level: the highest
# among the job's agent and the agents it can start (full for kiro-orchestrator, read for kiro-reviewer and
# kiro-triage), none when AWS is off. They also check that a call came from a command line under this script
# (AIOPS_KIRO_SH), not from code. The guard hook still checks every command line at its own agent's level.
export AWS_EC2_METADATA_DISABLED=true
export PATH="$AIOPS_DIR/bin:$PATH"
export AIOPS_KIRO_SH=$$ AIOPS_AWS_LEVEL=none
if [ -n "${AIOPS_AWS_ROLE:-}" ]; then   # AWS through the instance role, in the project's Region (AGENTS §1)
  export AWS_REGION="${AIOPS_AWS_REGION:-ap-southeast-5}" AWS_DEFAULT_REGION="${AIOPS_AWS_REGION:-ap-southeast-5}"
  AIOPS_AWS_LEVEL="$(aiops_job_aws_level "$worktree" "$agent")" \
    || { echo "refused:guardrails cannot read the AWS level of $agent and its sub-agents" > "$dir/status"; exit 1; }
fi

kiro-cli chat --v3 --no-interactive --agent "$agent" --model "$AIOPS_KIRO_MODEL" --effort "$AIOPS_KIRO_EFFORT" \
  < "$dir/brief.md" > "$dir/output.log" 2> "$dir/stderr.log"
code=$?

if grep -qiE "model.*(could not be set|not available|unavailable|falling back)|(could not set|cannot set).*model" \
     "$dir/stderr.log"; then
  echo "refused:model Kiro could not set $AIOPS_KIRO_MODEL (see stderr.log); discard the worktree's changes" \
    > "$dir/status"
fi
if [ "$code" -ne 0 ]; then finish "failed:$code"; else finish done; fi
exit "$code"
