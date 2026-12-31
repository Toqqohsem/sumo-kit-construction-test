#!/usr/bin/env bash
# One AIOps cycle, run by aiops-cycle.service (systemd user timer). Claude Code, the main orchestrator, reads the
# tickets and the finished Kiro jobs, reviews, dispatches, commits, pushes verified batches and opens their PRs, then
# exits. Its work is bounded by AIOPS_CLAUDE_MAX_TURNS; Kiro jobs run on their own (jobs.sh).
#
# It does nothing when ~/.aiops/PAUSED exists (running Kiro jobs finish; stop them with
# `systemctl --user stop 'aiops-job-*'`) or another cycle holds the lock. It fails, and aiops-failure.service
# comments on the digest issue, if the main checkout has local changes or preflight.sh fails.
set -euo pipefail
. "$(dirname "$0")/lib.sh"

mkdir -p "$AIOPS_HOME/logs" "$AIOPS_HOME/jobs" "$AIOPS_HOME/worktrees" "$AIOPS_HOME/briefs"
chmod 700 "$AIOPS_HOME"
if [ -e "$AIOPS_HOME/PAUSED" ]; then echo "aiops: paused ($AIOPS_HOME/PAUSED)"; exit 0; fi
if [ -z "${AIOPS_LOCKED:-}" ]; then
  exec 9>"$AIOPS_HOME/cycle.lock"
  flock -n 9 || { echo "aiops: another cycle is running"; exit 0; }
  export AIOPS_LOCKED=1
fi

cd "$AIOPS_REPO"
git fetch -q origin --prune
[ -z "$(git status --porcelain)" ] || aiops_die "$AIOPS_REPO has local changes; the orchestrator's checkout must stay a clean main"
before="$(git rev-parse HEAD)"
git checkout -q main
git merge -q --ff-only origin/main   # picks up merged batches, and any change to these scripts
if [ "$(git rev-parse HEAD)" != "$before" ] && [ -z "${AIOPS_REEXEC:-}" ]; then
  export AIOPS_REEXEC=1
  exec bash "$AIOPS_DIR/cycle.sh"     # run the updated scripts and settings, still holding the lock (fd 9)
fi

# Claude Code's sign-in, if it is a token rather than ~/.claude/.credentials.json. Kiro jobs never see it: they run
# in their own units, and kiro.sh unsets it.
if [ -f "$AIOPS_HOME/secrets.env" ]; then set -a; . "$AIOPS_HOME/secrets.env"; set +a; fi

# The sim CLI's venv (ops/aiops/bin/sim) follows main: built when there is none or main's sim/ or cli/ dependencies
# changed. A failed build keeps the old venv; preflight then warns, or stops the cycle if there is none.
if [ -n "${AIOPS_AWS_ROLE:-}" ] && aiops_sim_venv_due; then
  echo "aiops: building the sim venv for main's sim/ and cli/ ($AIOPS_SIM_VENV)"
  aiops_sim_venv_install || echo "aiops: WARNING: cannot build the sim venv $AIOPS_SIM_VENV (preflight decides)"
fi

bash "$AIOPS_DIR/preflight.sh"

find "$AIOPS_HOME/logs" -type f -mtime +"$AIOPS_KEEP_DAYS" -delete 2>/dev/null || true
find "$AIOPS_HOME/evidence" -type f -name '*.log' -mtime +"$AIOPS_EVIDENCE_KEEP_DAYS" -delete 2>/dev/null || true
find "$AIOPS_HOME/jobs" -mindepth 1 -maxdepth 1 -type d -mtime +"$AIOPS_KEEP_DAYS" \
  -exec test -f '{}/acked' ';' -exec rm -rf '{}' ';' 2>/dev/null || true

bot="$(gh api user --jq .login 2>/dev/null || echo '?')"
header="Cycle start: $(date -u '+%Y-%m-%d %H:%M UTC') ($(TZ=Asia/Kuala_Lumpur date '+%Y-%m-%d %H:%M MYT')).
Repository: $AIOPS_REPO_SLUG; main checkout $AIOPS_REPO at $(git rev-parse --short HEAD); state folder $AIOPS_HOME.
Owner, the only login whose comments are decisions: $AIOPS_OWNER. The loop's own GitHub login: $bot.
Limits: $AIOPS_MAX_JOBS Kiro jobs at once (triage not counted); $AIOPS_REVIEW_ROUNDS review rounds per ticket; one PR of fixes in $AIOPS_FIXES_PR_DAYS days.
Kiro model: $AIOPS_KIRO_MODEL at effort $AIOPS_KIRO_EFFORT.
Unacknowledged jobs (id, state, agent, ticket, worktree):
$(bash "$AIOPS_DIR/jobs.sh" list || true)"

log="$AIOPS_HOME/logs/cycle-$(date -u +%Y%m%dT%H%M%SZ).jsonl"
# The prompt comes first (some flags are variadic). Never --bare: CLAUDE.md and its imports must load.
rc=0
claude -p "$header

$(cat "$AIOPS_DIR/prompts/cycle.md")" \
  --model "$AIOPS_CLAUDE_MODEL" \
  --permission-mode dontAsk --permission-prompts none \
  --settings "$AIOPS_DIR/claude/settings.json" \
  --add-dir "$AIOPS_HOME" \
  --max-turns "$AIOPS_CLAUDE_MAX_TURNS" \
  --output-format stream-json --verbose > "$log" || rc=$?
if [ "$rc" -ne 0 ] && grep -q '"subtype":"error_max_turns"' "$log"; then
  echo "aiops: the cycle reached its turn limit; the next cycle carries on (log $log)"
  exit 0
fi
[ "$rc" -eq 0 ] || aiops_die "Claude Code exited $rc (log $log)"
echo "aiops: cycle finished; log $log"
