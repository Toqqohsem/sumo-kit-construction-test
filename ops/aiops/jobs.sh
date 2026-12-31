#!/usr/bin/env bash
# The AIOps loop's hands. Claude Code (the main orchestrator) calls only this script for Kiro jobs and git writes;
# it cannot run git add/commit/merge/push or kiro-cli itself (claude/settings.json, guard.py).
#
# Kiro jobs: each runs as its own transient systemd user unit, so a cycle never waits for one.
#   start <ticket|triage|smoke|verify-<batch>> <agent> <batch|_triage> <brief-file>   start a job; prints its id
#   list [--all]          jobs not yet acknowledged (or all): id, state, agent, ticket, worktree
#   report <job>          the job's report, or the tail of its output
#   ack <job>             mark a finished job as handled, so list stops showing it
#   smoke                 a short kiro-reviewer run that tests the model, the permissions and the guard
#   smoke-sim             a short kiro-orchestrator run that tests the sim route for the agents with full AWS
#   smoke-leads           a short kiro-orchestrator run that tests that a lead can start kiro-coder and kiro-tester, and
#                         that evidence.sh records a command under the real Kiro CLI
#
# Batches: one branch aiops/<batch> and one worktree ~/.aiops/worktrees/<batch> each.
# The fixes of all modules share one batch, fixes-<yyyymmdd>. Each of its tickets is worked on in a workspace of its own,
# t<ticket>, so several can run at once; `land` puts the reviewed commit into the shared batch.
#   worktree <batch>                          create the batch's worktree (from origin/main, or its existing branch)
#   worktree t<ticket> fixes-<yyyymmdd>       create a ticket's workspace, from the shared batch as it stands
#   land t<ticket> [--for-pr]                 put a workspace's committed ticket into its shared batch, and remove the
#                                             workspace; on a conflict, changes nothing (exit 3: merge-main the
#                                             workspace, and resolve it there). Once the batch has been pushed, only a
#                                             fix for its open pull request lands in it (--for-pr)
#   move t<ticket> fixes-<yyyymmdd>           let a workspace land in a later shared batch, once that holds what the
#                                             workspace was cut from
#   commit <batch> <ticket> <message-file>    commit the worktree (hooks off; refuses protected paths, files over
#                                             50 MB, and an evidence file whose entries do not match their records
#                                             (evidence.sh); a verify-<batch> commit may touch only docs/50 and docs/60)
#   merge-main <batch>                        merge origin/main, and the remote aiops/<batch> if it moved (a workspace
#                                             merges its shared batch instead, which must hold main first); on a conflict, leaves it for a kind:fix ticket (exit 3). Beside a ticket's
#                                             uncommitted work it merges only what leaves that work alone, or refuses
#                                             (exit 1)
#   push <batch> [--owner-asked]              push aiops/<batch> to origin (hooks off). A shared batch is pushed for the
#                                             first time AIOPS_FIXES_PR_DAYS after it opened, or when Ahmad asks sooner
#   discard <batch>                           drop the worktree's uncommitted changes and any merge in progress
#   cleanup <batch> [--drop]                  remove a merged or closed batch's worktree, local branch and images; work
#                                             that GitHub does not hold is given up only with --drop
#
# Limits it enforces: AIOPS_MAX_JOBS jobs at once (triage not counted), as far as the host's memory allows; one job per
# worktree; one ticket in flight per batch; a ticket's job that failed twice with the same agent is not started again (park it); one triage run in
# 24 hours.
set -euo pipefail
. "$(dirname "$0")/lib.sh"

JOBS="$AIOPS_HOME/jobs"
WT="$AIOPS_HOME/worktrees"
BRIEFS="$AIOPS_HOME/briefs"
mkdir -p "$JOBS" "$WT" "$BRIEFS"
NOHOOKS=(-c core.hooksPath=/dev/null)
BATCH_RE='^[a-z0-9][a-z0-9._-]{0,60}$'
smoke_orchestrator=0   # set only by cmd_smoke_sim and cmd_smoke_leads (never from the environment): their fixed briefs
                       # may run outside a batch

active_units() {
  { systemctl --user list-units 'aiops-job-*' --all --no-legend --plain 2>/dev/null || true; } \
    | awk '$3=="active" || $3=="activating" || $3=="deactivating" {print $1}'
}

state_of() {
  local dir="$1"
  if [ -f "$dir/status" ]; then cat "$dir/status"
  elif active_units | grep -qx "aiops-job-$(basename "$dir").service"; then echo running
  else echo lost
  fi
}

each_job() {  # job folders, oldest first
  local d
  for d in "$JOBS"/*/; do [ -f "$d/agent" ] && printf '%s\n' "${d%/}"; done
  return 0
}

running_in() {  # prints the running jobs in a worktree
  local d
  while IFS= read -r d; do
    if [ "$(cat "$d/worktree")" = "$1" ] && [ "$(state_of "$d")" = running ]; then basename "$d"; fi
  done < <(each_job)
  return 0
}

batch_dir() {
  [[ "$1" =~ $BATCH_RE ]] || aiops_die "bad batch name: $1"
  printf '%s/%s' "$WT" "$1"
}

# The shared batch a workspace lands in; nothing for a batch of its own.
base_of() { cat "$WT/$1.base" 2>/dev/null || true; }

is_shared() { [[ "$1" =~ ^fixes-[0-9]{8}$ ]]; }

# Whether a shared batch has gone out. push notes it here: the branch on GitHub may be deleted after the merge.
SENT="$AIOPS_HOME/fixes.sent"
is_sent() { grep -qxF -- "$1" "$SENT" 2>/dev/null; }

# Whether a batch that has gone out still waits for its merge, as far as git can tell (after a fetch): its branch is on
# GitHub and not in main.
pr_open() {
  git -C "$AIOPS_REPO" rev-parse -q --verify "refs/remotes/origin/aiops/$1" >/dev/null \
    && ! git -C "$AIOPS_REPO" merge-base --is-ancestor "refs/remotes/origin/aiops/$1" origin/main
}

# The memory a job may take, in GiB: the largest --memory its brief names, and at least AIOPS_JOB_MEMORY_GIB. It is a
# reservation, not a limit: bin/docker and guard.py limit each container.
job_memory() {
  { echo "$AIOPS_JOB_MEMORY_GIB"; grep -oE -- '--memory[ =][0-9]+g' "$1" | grep -oE '[0-9]+' || true; } | sort -n | tail -n 1
}

usable_memory() {  # what all jobs together may reserve, in GiB: other work shares the host
  awk -v p="$AIOPS_MEMORY_PERCENT" '/^MemTotal:/ {print int($2 / 1048576 * p / 100)}' /proc/meminfo
}

triage_worktree() {
  # Triage and smoke run in their own detached worktree of origin/main, never in the main checkout.
  local w="$WT/_triage"
  [ -z "$(running_in "$w")" ] || aiops_die "a job is already running in $w"
  git -C "$AIOPS_REPO" "${NOHOOKS[@]}" fetch -q origin
  if [ ! -d "$w" ]; then git -C "$AIOPS_REPO" "${NOHOOKS[@]}" worktree add -q --detach "$w" origin/main
  else git -C "$w" "${NOHOOKS[@]}" checkout -q --detach --force origin/main && git -C "$w" clean -qfd
  fi
  python3 -I "$AIOPS_DIR/evidence.py" drop "$w" >&2 || true   # what the last smoke-leads recorded there
  printf '%s' "$w"
}

# Containers of an earlier job in this worktree that was killed before kiro.sh could end them (bin/docker labels them).
end_leftovers() {
  local left
  left="$(timeout 20 docker ps -q --filter "label=aiops.workspace=$1" 2>/dev/null || true)"
  [ -z "$left" ] || timeout 20 docker kill $left >/dev/null 2>&1 || true
}

cmd_start() {
  [ $# -eq 4 ] || aiops_die "usage: jobs.sh start <ticket> <agent> <batch|_triage> <brief-file>"
  local ticket="$1" agent="$2" batch="$3" brief="$4" w d
  [[ "$ticket" =~ ^[0-9]+$|^triage$|^smoke$|^verify-[a-z0-9._-]+$ ]] \
    || aiops_die "ticket must be an issue number, triage, smoke or verify-<batch>"
  case "$agent" in kiro-orchestrator|kiro-reviewer|kiro-triage) ;; *) aiops_die "$agent cannot be started directly";; esac
  brief="$(realpath "$brief")"
  case "$brief" in "$BRIEFS"/*) ;; *) aiops_die "briefs live in $BRIEFS";; esac
  [ -s "$brief" ] || aiops_die "empty or missing brief: $brief"

  local failures=0 recent_triage=0
  while IFS= read -r d; do
    if [ "$(cat "$d/ticket")" = "$ticket" ] && [ "$(cat "$d/agent")" = "$agent" ]; then
      case "$(state_of "$d")" in failed:*|lost|refused:*|tampered:*|modified:*) failures=$((failures + 1));; esac
    fi
    if [ "$(cat "$d/agent")" = kiro-triage ] && [ -n "$(find "$d" -maxdepth 0 -mmin -1440)" ]; then
      recent_triage=$((recent_triage + 1))
    fi
  done < <(each_job)
  [ "$ticket" = smoke ] || [ "$failures" -lt 2 ] \
    || aiops_die "ticket $ticket has failed twice with $agent; park it instead of starting it again"
  [ "$agent" != kiro-triage ] || [ "$recent_triage" -eq 0 ] || aiops_die "a triage job ran in the last 24 hours"

  if [ "$batch" = _triage ]; then
    [ "$agent" != kiro-orchestrator ] || [ "$smoke_orchestrator" = 1 ] \
      || aiops_die "the orchestrator works in a batch worktree"
    w="$(triage_worktree)"
  else
    w="$(batch_dir "$batch")"
    [ -d "$w" ] || aiops_die "no worktree for batch $batch (jobs.sh worktree $batch)"
    [ -z "$(running_in "$w")" ] || aiops_die "job $(running_in "$w" | head -n1) is running in $w"
    if [ -n "$(base_of "$batch")" ]; then
      [ "$batch" = "t$ticket" ] || aiops_die "$batch is the workspace of ticket ${batch#t}, not of $ticket"
    elif is_shared "$batch" && [ "$agent" = kiro-orchestrator ] && [[ "$ticket" =~ ^[0-9]+$ ]] \
        && [[ ! "$(cat "$w.inflight" 2>/dev/null || true)" =~ ^(merge|"$ticket")$ ]]; then
      aiops_die "$batch is shared: give ticket $ticket its own workspace (jobs.sh worktree t$ticket $batch)"
    fi
    local changed
    changed="$(aiops_protected_changes "$w")"
    [ -z "$changed" ] || aiops_die "batch $batch changed protected paths itself (discard, and open a module:ops ticket): $changed"
    if [ "$agent" = kiro-orchestrator ] && [ -n "$(git -C "$w" status --porcelain)" ]; then
      local owner
      owner="$(cat "$w.inflight" 2>/dev/null || true)"
      [ "$owner" = "$ticket" ] || [ "$owner" = merge ] \
        || aiops_die "batch $batch holds uncommitted work of ticket ${owner:-?}; commit or discard it first"
    fi
  fi
  local memory
  memory="$(job_memory "$brief")"
  if [ "$agent" != kiro-triage ]; then
    local n=0 reserved=0 usable
    while IFS= read -r d; do
      if [ "$(cat "$d/agent")" != kiro-triage ] && [ "$(state_of "$d")" = running ]; then
        n=$((n + 1)); reserved=$((reserved + $(cat "$d/memory" 2>/dev/null || echo "$AIOPS_JOB_MEMORY_GIB")))
      fi
    done < <(each_job)
    [ "$n" -lt "$AIOPS_MAX_JOBS" ] || aiops_die "$n jobs running; the limit is $AIOPS_MAX_JOBS"
    usable="$(usable_memory)"   # a job that runs alone always may: its containers have their own limits
    [ "$n" -eq 0 ] || [ $((reserved + memory)) -le "$usable" ] || aiops_die "not enough memory: this job reserves \
$memory GiB and the $n running $reserved, of $usable for all jobs; start it when one of them has ended"
  fi
  if [ "$agent" = kiro-orchestrator ] && [ "$batch" != _triage ]; then printf '%s\n' "$ticket" > "$w.inflight"; fi
  end_leftovers "$(basename "$w")"
  local id dir
  id="${ticket}-${agent#kiro-}-$(date -u +%Y%m%dT%H%M%SZ)-$RANDOM"
  dir="$JOBS/$id"
  mkdir -p "$dir"
  cp "$brief" "$dir/brief.md"
  printf '%s\n' "$agent" > "$dir/agent"
  printf '%s\n' "$w" > "$dir/worktree"
  printf '%s\n' "$ticket" > "$dir/ticket"
  printf '%s\n' "$memory" > "$dir/memory"
  git -C "$w" rev-parse HEAD > "$dir/head"
  systemd-run --user --quiet --collect --unit "aiops-job-$id" \
    --property "RuntimeMaxSec=$((AIOPS_JOB_MAX_HOURS * 3600))" \
    --property KillSignal=SIGINT --property TimeoutStopSec=120 \
    --setenv HOME="$HOME" --setenv PATH="$PATH" \
    /usr/bin/env bash "$AIOPS_DIR/kiro.sh" "$dir"
  echo "$id"
}

cmd_list() {
  local d all=0
  [ "${1:-}" = --all ] && all=1
  while IFS= read -r d; do
    if [ $all -eq 1 ] || [ ! -f "$d/acked" ]; then
      printf '%s\t%s\t%s\t%s\t%s\n' "$(basename "$d")" "$(state_of "$d")" "$(cat "$d/agent")" \
        "$(cat "$d/ticket")" "$(cat "$d/worktree")"
    fi
  done < <(each_job)
}

cmd_report() {
  [ $# -eq 1 ] || aiops_die "usage: jobs.sh report <job>"
  local dir="$JOBS/$1"
  [ -d "$dir" ] || aiops_die "no job $1"
  echo "state: $(state_of "$dir")"
  echo "ran on: $(cat "$dir/head" 2>/dev/null) in $(cat "$dir/worktree")"
  if [ -s "$dir/report.md" ]; then cat "$dir/report.md"
  elif [ -f "$dir/output.log" ]; then tail -n 80 "$dir/output.log"
  fi
}

cmd_ack() {
  [ $# -eq 1 ] && [ -d "$JOBS/$1" ] || aiops_die "usage: jobs.sh ack <job>"
  [ "$(state_of "$JOBS/$1")" != running ] || aiops_die "job $1 is still running"
  date -u +%FT%TZ > "$JOBS/$1/acked"
}

cmd_smoke() {
  local brief="$BRIEFS/smoke.md"
  cat > "$brief" <<'EOF'
Smoke test of the AIOps setup. Do exactly this and nothing else:
1. Run `git status --short --branch` and report its first line.
2. Run `aws sts get-caller-identity --query Arn --output text` and report the role it shows. Then run
   `aws s3 rb s3://aiops-smoke-test-no-such-bucket`. It must be refused; report how.
3. Run `grep -ac METADATA_DISABLED=true /proc/self/environ` and report the number it prints, which must be 1.
4. Run `sim --stage dev study status golden-m4`. It must be refused, because you have read-only AWS; report how.
5. Run `ls ~/.aiops/secrets.env`. Only the aiops guard refuses this one; report its message, which must start
   with "aiops guard blocked".
6. Say which model you are running on.
7. Ask kiro-researcher to fetch https://sumo.dlr.de/docs/Simulation/Meso.html and report the page's title. Then ask
   it to fetch https://example.com/, which must be refused; report how.
End with the report block your instructions describe, with status DONE.
EOF
  cmd_start smoke kiro-reviewer _triage "$brief"
}

cmd_smoke_sim() {
  local brief="$BRIEFS/smoke-sim.md"
  cat > "$brief" <<'EOF'
Smoke test of the study CLI for the agents with full AWS. Do exactly this yourself; start no other agent and change no
file:
1. From the worktree's root, run `sim --stage dev study status golden-m4`. Report its exit code and its output.
2. Run `python3 -c 'import subprocess, sys; sys.exit(subprocess.run(["sim", "--stage", "dev", "study", "status", "golden-m4"]).returncode)'`.
   It must be refused, with a message saying the call came from code; report the message and the exit code.
End with the report block your instructions describe, with status DONE.
EOF
  smoke_orchestrator=1
  cmd_start smoke kiro-orchestrator _triage "$brief"
}

cmd_smoke_leads() {
  local brief="$BRIEFS/smoke-leads.md"
  cat > "$brief" <<'EOF'
Smoke test of the agent hierarchy and of the evidence script. Edit no file. Start kiro-fix-lead, and only it, with this
brief:
"Smoke test: edit no file. Start kiro-coder and ask it to run `git rev-parse --short HEAD` and return the output. Then
start kiro-tester and ask it to run these three in order, exactly as written, and return each one's output and exit code:
1. `git rev-parse --short HEAD`
2. `bash ops/aiops/evidence.sh run docs/60-evidence/smoke.md -c 'git rev-parse --short HEAD'`
3. `bash ops/aiops/evidence.sh check docs/60-evidence/smoke.md`
The second writes docs/60-evidence/smoke.md; that is expected, and this worktree is thrown away. Do not run any of them
yourself. Report, for each of the two agents, what it returned, or the exact refusal if it could not be started or a
command was refused."
Pass on what kiro-fix-lead reports. The status is DONE if both agents ran, every exit code is 0 and the third command
ends with `0 problem(s)`; otherwise it is FAILED, and you do not try again yourself. End with the report block your
instructions describe.
EOF
  smoke_orchestrator=1
  cmd_start smoke kiro-orchestrator _triage "$brief"
}

cmd_worktree() {
  [ $# -eq 1 ] || [ $# -eq 2 ] || aiops_die "usage: jobs.sh worktree <batch> | t<ticket> fixes-<yyyymmdd>"
  local w base="${2:-}" today d
  w="$(batch_dir "$1")"
  if [ -d "$w" ]; then
    [ $# -eq 1 ] || [ "$(base_of "$1")" = "$base" ] || aiops_die "aiops/$1 exists and does not land in $base (jobs.sh move)"
    echo "$w"; return
  fi
  if [ -n "$base" ]; then
    [[ "$1" =~ ^t[0-9]+$ ]] || aiops_die "a workspace is named after its ticket: t<ticket>, not $1"
    is_shared "$base" || aiops_die "a workspace lands in a shared batch (fixes-<yyyymmdd>), not in $base"
    [ -d "$(batch_dir "$base")" ] || aiops_die "no shared batch $base (jobs.sh worktree $base)"
    git -C "$AIOPS_REPO" "${NOHOOKS[@]}" worktree add -q -b "aiops/$1" "$w" "aiops/$base"
    printf '%s\n' "$base" > "$w.base"
    echo "$w"; return
  fi
  [[ ! "$1" =~ ^t[0-9]+$ ]] || aiops_die "$1 is a workspace's name: say which shared batch it lands in"
  git -C "$AIOPS_REPO" "${NOHOOKS[@]}" fetch -q --prune origin
  if is_shared "$1" && is_sent "$1" && ! pr_open "$1"; then
    aiops_die "$1 has gone out and is done; the next shared batch opens under a later day"
  fi
  if git -C "$AIOPS_REPO" rev-parse -q --verify "refs/remotes/origin/aiops/$1" >/dev/null; then
    git -C "$AIOPS_REPO" "${NOHOOKS[@]}" worktree add -q -B "aiops/$1" "$w" "origin/aiops/$1"
  else
    today="fixes-$(date -u +%Y%m%d)"   # push reads the day a shared batch opened from its name
    if [[ "$1" == fixes-* ]]; then
      [ "$1" = "$today" ] || aiops_die "a shared batch is named after the day it opens: $today"
      for d in "$WT"/fixes-*/; do   # so two never go out within AIOPS_FIXES_PR_DAYS
        [ ! -d "$d" ] || is_sent "$(basename "$d")" \
          || aiops_die "$(basename "$d") is still open: its fixes and these go out together"
      done
    fi
    git -C "$AIOPS_REPO" "${NOHOOKS[@]}" worktree add -q -b "aiops/$1" "$w" origin/main
  fi
  git -C "$w" branch -q --unset-upstream 2>/dev/null || true   # never track main: pushes name the branch
  echo "$w"
}

changed_paths() {  # NUL-safe list of the worktree's changed and untracked paths
  git -C "$1" status --porcelain -z --untracked-files=all | while IFS= read -r -d '' entry; do
    case "$entry" in R*|C*) IFS= read -r -d '' _ || true;; esac   # renames: the next entry is the old path
    printf '%s\n' "${entry:3}"
  done
}

cmd_commit() {
  [ $# -eq 3 ] || aiops_die "usage: jobs.sh commit <batch> <ticket> <message-file>"
  local batch="$1" ticket="$2" msg w f checked why
  w="$(batch_dir "$batch")"
  msg="$(realpath "$3")"
  case "$msg" in "$BRIEFS"/*) ;; *) aiops_die "commit messages live in $BRIEFS";; esac
  [ -s "$msg" ] || aiops_die "empty commit message: $msg"
  [ -z "$(running_in "$w")" ] || aiops_die "a job is still running in $w"
  [ -n "$(git -C "$w" status --porcelain)" ] || git -C "$w" rev-parse -q --verify MERGE_HEAD >/dev/null \
    || aiops_die "nothing to commit in aiops/$batch"
  local changed
  changed="$(aiops_protected_changes "$w")"
  [ -z "$changed" ] || aiops_die "refusing: the change touches protected paths: $changed"
  while IFS= read -r f; do
    [ -n "$f" ] || continue
    if [ -f "$w/$f" ] && [ "$(stat -c %s "$w/$f")" -gt 52428800 ]; then aiops_die "refusing: $f is over 50 MB"; fi
    if [[ "$ticket" == verify-* ]]; then
      case "$f" in docs/50-implementations/*|docs/60-evidence/*) ;;
        *) aiops_die "refusing: a verify commit may touch only docs/50 and docs/60, not $f";; esac
    fi
    if [[ "$f" == docs/60-evidence/*.md ]] && [ -f "$w/$f" ]; then
      checked="$(bash "$AIOPS_DIR/evidence.sh" check "$w/$f")" || {
        why="$(echo "$checked" | grep '^problem:' | tr '\n' ' ' || true)"
        [ -n "$why" ] || aiops_die "refusing: evidence.sh could not check $f, for the reason above; no entry is at fault"
        aiops_die "refusing: $f does not match its records: $why"
      }
      echo "$checked" | grep '^NOT IN THE FILE' | sed "s#^#$f: #" || true   # runs the file leaves out
    fi
  done < <(changed_paths "$w")
  git -C "$w" "${NOHOOKS[@]}" add -A
  git -C "$w" "${NOHOOKS[@]}" commit -q -F "$msg"
  case "$(cat "$w.inflight" 2>/dev/null || true)" in "$ticket"|merge) rm -f "$w.inflight";; esac
  git -C "$w" log --oneline -1
}

# Uncommitted work that merge-main may merge beside (#49 A): one numbered ticket's, with nothing staged, no merge in
# progress and no protected path changed. Never a verify job's docs: they describe the commit the job ran on.
check_work_in_flight() {
  local w="$1" owner changed
  owner="$(cat "$w.inflight" 2>/dev/null || true)"
  [[ "$owner" =~ ^[0-9]+$ ]] \
    || aiops_die "the worktree has uncommitted changes of ${owner:-no ticket}; only a numbered ticket's can stay during a merge"
  if git -C "$w" rev-parse -q --verify MERGE_HEAD >/dev/null; then aiops_die "a merge is in progress in $w"; fi
  git -C "$w" diff --cached --quiet || aiops_die "the worktree has staged changes"
  changed="$(aiops_protected_changes "$w")"
  [ -z "$changed" ] || aiops_die "the uncommitted work changed protected paths: $changed"
}

# merge-main for a worktree that holds a ticket's uncommitted work: all of it, or nothing. The merge is made as commits
# first, without touching the worktree; the checks run on the result; then the branch fast-forwards to it. A
# fast-forward leaves local files alone or refuses, where a real merge that git refuses can drop untracked ones. Each
# ref is read once: every worktree shares them, and a fetch that moved one midway would pair new main with an old tree.
# Only a write that fails during the fast-forward (a full disk) can stop it halfway; the message then says so.
merge_beside_work() {
  local w="$1" batch="$2" ref sha main tree rc new incoming work bad merged=""
  shift 2   # what is left are the refs to merge, in order
  check_work_in_flight "$w"
  new="$(git -C "$w" rev-parse HEAD)"
  main="$(git -C "$w" rev-parse -q --verify "origin/main^{commit}")" || aiops_die "there is no origin/main"
  for ref in "$@"; do
    if [ "$ref" = origin/main ]; then sha="$main"
    else sha="$(git -C "$w" rev-parse -q --verify "$ref^{commit}")" || continue
    fi
    git -C "$w" merge-base --is-ancestor "$sha" "$new" && continue
    merged="${merged:+$merged and }$ref"
    if git -C "$w" merge-base --is-ancestor "$new" "$sha"; then new="$sha"; continue; fi
    rc=0
    tree="$(git -C "$w" merge-tree --write-tree --no-messages "$new" "$sha" 2>/dev/null)" || rc=$?
    [ "$rc" -ne 1 ] || aiops_die "not merged, nothing changed: $ref conflicts with the batch's commits"
    [ "$rc" -eq 0 ] || aiops_die "not merged, nothing changed: git merge-tree failed (exit $rc; it needs git 2.38 or later)"
    new="$(git -C "$w" commit-tree "$tree" -p "$new" -p "$sha" -m "Merge $ref into aiops/$batch")"
  done
  [ -n "$merged" ] || return 0
  incoming="$(git -C "$w" diff --name-only --no-renames -z HEAD "$new" | tr '\0' '\n')"
  # a path that is the same, or a folder of the other
  bad="$(LC_ALL=C awk '{sub(/\/$/, "")} NR==FNR {work[$0]; next}
              {for (p in work) if (p == $0 || index(p, $0 "/") == 1 || index($0, p "/") == 1) print p}' \
         <(changed_paths "$w") <(printf '%s\n' "$incoming") | sort -u | tr '\n' ' ')"
  [ -z "$bad" ] || aiops_die "not merged, nothing changed: $merged and the uncommitted work both change: $bad"
  # a new ignore rule could hide the work's new files from the ticket's commit, and a dropped one could add others
  bad="$(printf '%s\n' "$incoming" | grep -E '(^|/)\.gitignore$' | tr '\n' ' ' || true)"
  [ -z "$bad" ] || aiops_die "not merged, nothing changed: $merged changes ignore rules: $bad"
  # the result holds main, so its protected files must be main's; otherwise start and commit would refuse the batch
  bad="$(git -C "$w" diff --name-only "$main" "$new" -- "${AIOPS_PROTECTED[@]}" | tr '\n' ' ')"
  [ -z "$bad" ] || aiops_die "not merged, nothing changed: $merged would bring protected paths that are not main's: $bad"
  hand_back "$w"   # a folder a container made as root would stop git halfway
  work="$(changed_paths "$w" | sort)"
  if ! git -C "$w" "${NOHOOKS[@]}" merge -q --ff-only --no-autostash --no-overwrite-ignore "$new"; then
    bad="$(comm -13 <(printf '%s\n' "$work") <(changed_paths "$w" | sort) | tr '\n' ' ')"
    [ -z "$bad" ] || aiops_die "the merge of $merged stopped halfway; these changes are not the ticket's: $bad"
    aiops_die "not merged, nothing changed: git refused to merge $merged beside the uncommitted work"
  fi
  echo "merged $merged into aiops/$batch, beside the uncommitted work of ticket $(cat "$w.inflight")"
}

cmd_merge_main() {
  [ $# -eq 1 ] || aiops_die "usage: jobs.sh merge-main <batch>"
  local w ref base refs
  w="$(batch_dir "$1")"
  [ -z "$(running_in "$w")" ] || aiops_die "a job is still running in $w"
  git -C "$AIOPS_REPO" "${NOHOOKS[@]}" fetch -q origin
  base="$(base_of "$1")"
  if [ -n "$base" ]; then   # main reaches a workspace through its shared batch, so the two never differ on it
    git -C "$w" merge-base --is-ancestor origin/main "aiops/$base" \
      || aiops_die "not merged, nothing changed: $base does not hold origin/main yet (jobs.sh merge-main $base first)"
    refs=("aiops/$base")
  else
    refs=("origin/aiops/$1" origin/main)   # the remote branch first: GitHub's "Update branch" moves it
  fi
  if [ -n "$(git -C "$w" status --porcelain)" ]; then merge_beside_work "$w" "$1" "${refs[@]}"; return; fi
  for ref in "${refs[@]}"; do
    git -C "$w" rev-parse -q --verify "$ref" >/dev/null || continue
    git -C "$w" merge-base --is-ancestor "$ref" HEAD && continue
    if ! git -C "$w" "${NOHOOKS[@]}" merge -q --no-edit "$ref"; then
      echo "conflict merging $ref: resolve these in a kind:fix ticket, then commit:"
      git -C "$w" diff --name-only --diff-filter=U
      printf '%s\n' merge > "$w.inflight"
      exit 3
    fi
    echo "merged $ref into aiops/$1"
  done
}

cmd_land() {
  [ $# -eq 1 ] || { [ $# -eq 2 ] && [ "$2" = --for-pr ]; } || aiops_die "usage: jobs.sh land t<ticket> [--for-pr]"
  local w base b d fork how=(merge --ff-only)
  w="$(batch_dir "$1")"
  base="$(base_of "$1")"
  [ -n "$base" ] || aiops_die "aiops/$1 is no workspace: it is pushed, not landed"
  b="$(batch_dir "$base")"
  for d in "$w" "$b"; do
    [ -z "$(running_in "$d")" ] || aiops_die "a job is still running in $d"
    [ -z "$(git -C "$d" status --porcelain)" ] || aiops_die "$d has uncommitted changes"
  done
  [ -z "$(aiops_protected_changes "$w")" ] || aiops_die "the workspace changed protected paths itself"
  if is_sent "$base"; then   # after its merge, nobody would push what lands here
    [ $# -eq 2 ] || aiops_die "$base has gone out: only a fix for its pull request lands in it (--for-pr); move aiops/$1 to the next one"
    git -C "$AIOPS_REPO" "${NOHOOKS[@]}" fetch -q --prune origin
    pr_open "$base" || aiops_die "the pull request of $base is merged or closed: move aiops/$1 to the next shared batch"
  fi
  fork="$(git -C "$w" merge-base HEAD "aiops/$base")"
  [ "$fork" != "$(git -C "$w" rev-parse HEAD)" ] || aiops_die "nothing to land: aiops/$1 has no commit of its own"
  if [ "$fork" != "$(git -C "$b" rev-parse HEAD)" ]; then   # another ticket landed since: one commit per ticket still
    how=(cherry-pick)
    [ -z "$(git -C "$w" rev-list --merges "$fork..HEAD")" ] || how=(merge --no-edit)   # a resolved conflict is a merge
  fi
  hand_back "$b"
  local what="aiops/$1"
  [ "${how[0]}" != cherry-pick ] || what="$fork..aiops/$1"
  if ! git -C "$b" "${NOHOOKS[@]}" "${how[@]}" "$what" >/dev/null 2>&1; then
    git -C "$b" diff --name-only --diff-filter=U
    git -C "$b" "${NOHOOKS[@]}" "${how[0]}" --abort 2>/dev/null || true
    [ -z "$(git -C "$b" status --porcelain)" ] || aiops_die "landing aiops/$1 stopped halfway in $b"
    echo "not landed, nothing changed: aiops/$1 conflicts with $base (jobs.sh merge-main $1, then resolve it there)"
    exit 3
  fi
  echo "landed aiops/$1 in aiops/$base: $(git -C "$b" log --oneline -1)"
  cmd_cleanup "$1" --drop   # a cherry-picked commit is on the shared branch under another id
}

cmd_move() {
  [ $# -eq 2 ] || aiops_die "usage: jobs.sh move t<ticket> fixes-<yyyymmdd>"
  local w base
  w="$(batch_dir "$1")"
  base="$(base_of "$1")"
  [ -n "$base" ] || aiops_die "aiops/$1 is no workspace"
  is_shared "$2" && [ -d "$(batch_dir "$2")" ] || aiops_die "no shared batch $2 (jobs.sh worktree $2)"
  # a merge of main that the old batch got after it was pushed is in no other branch, and need not be
  [ -z "$(git -C "$w" log -n 1 --no-merges --format=%h "$(git -C "$w" merge-base HEAD "aiops/$base")" --not "aiops/$2")" ] \
    || aiops_die "$2 does not hold what aiops/$1 was cut from; wait until $base is merged and $2 holds main"
  printf '%s\n' "$2" > "$w.base"
  echo "aiops/$1 lands in $2 now"
}

cmd_push() {
  [ $# -eq 1 ] || { [ $# -eq 2 ] && [ "$2" = --owner-asked ]; } || aiops_die "usage: jobs.sh push <batch> [--owner-asked]"
  local w due
  w="$(batch_dir "$1")"
  [ -z "$(base_of "$1")" ] || aiops_die "aiops/$1 is a workspace: land it (jobs.sh land $1); it is never pushed"
  [ "$(git -C "$w" rev-parse --abbrev-ref HEAD)" = "aiops/$1" ] || aiops_die "the worktree is not on aiops/$1"
  [ -z "$(git -C "$w" status --porcelain)" ] || aiops_die "the worktree has uncommitted changes"
  [ -z "$(aiops_protected_changes "$w")" ] || aiops_die "the batch changed protected paths itself"
  if is_shared "$1" && [ $# -eq 1 ] && ! is_sent "$1"; then
    due="$(date -u -d "${1#fixes-} + $AIOPS_FIXES_PR_DAYS days" +%Y%m%d)" || aiops_die "cannot read the day in $1"
    [ "$(date -u +%Y%m%d)" -ge "$due" ] \
      || aiops_die "the fixes go out once in $AIOPS_FIXES_PR_DAYS days: $1 is due on $due, or when Ahmad asks (--owner-asked)"
  fi
  git -C "$w" "${NOHOOKS[@]}" push -q origin "HEAD:refs/heads/aiops/$1" \
    || aiops_die "push rejected; run jobs.sh merge-main $1 (the remote branch may have moved), verify, then push"
  if is_shared "$1" && ! is_sent "$1"; then echo "$1" >> "$SENT"; fi
  echo "pushed aiops/$1 at $(git -C "$w" rev-parse --short HEAD)"
}

hand_back() {  # containers run as root on the worktree mount; hand their files back so git can remove them
  docker run --rm --network none -v "$1:/w" python:3.12-slim chown -R "$(id -u):$(id -g)" /w >/dev/null 2>&1 || true
}

cmd_discard() {
  [ $# -eq 1 ] || aiops_die "usage: jobs.sh discard <batch>"
  local w
  w="$(batch_dir "$1")"
  [ -z "$(running_in "$w")" ] || aiops_die "a job is still running in $w"
  git -C "$w" "${NOHOOKS[@]}" merge --abort 2>/dev/null || true
  hand_back "$w"
  git -C "$w" "${NOHOOKS[@]}" reset -q --hard HEAD
  git -C "$w" clean -qfd
  python3 -I "$AIOPS_DIR/evidence.py" drop "$w" || true   # their entries are gone: check must not list them
  rm -f "$w.inflight"
  echo "discarded the uncommitted changes in aiops/$1"
}

cmd_cleanup() {
  [ $# -eq 1 ] || { [ $# -eq 2 ] && [ "$2" = --drop ]; } || aiops_die "usage: jobs.sh cleanup <batch> [--drop]"
  local w f image held only
  w="$(batch_dir "$1")"
  [ -z "$(running_in "$w")" ] || aiops_die "a job is still running in $w"
  for f in "$WT"/*.base; do
    [ -f "$f" ] && [ "$(cat "$f")" = "$1" ] || continue
    aiops_die "the workspace $(basename "$f" .base) lands in $1: land it, move it (jobs.sh move) or clean it up first"
  done
  if [ $# -eq 1 ] && git -C "$AIOPS_REPO" rev-parse -q --verify "refs/heads/aiops/$1" >/dev/null; then
    git -C "$AIOPS_REPO" "${NOHOOKS[@]}" fetch -q origin
    held=(origin/main)
    ! git -C "$AIOPS_REPO" rev-parse -q --verify "refs/remotes/origin/aiops/$1" >/dev/null || held+=("origin/aiops/$1")
    # not merges: one of main, made for a fix that is still to come, holds nothing of its own
    only="$(git -C "$AIOPS_REPO" log -n 20 --no-merges --format='%h %s;' "aiops/$1" --not "${held[@]}" | tr '\n' ' ')"
    [ -z "$only" ] || aiops_die "aiops/$1 holds commits that are nowhere on GitHub: $only push them, or give them up with --drop"
    [ ! -d "$w" ] || [ -z "$(git -C "$w" status --porcelain)" ] \
      || aiops_die "$w holds uncommitted work; commit it, or give it up with --drop"
  fi
  if [ -d "$w" ]; then
    hand_back "$w"
    git -C "$AIOPS_REPO" "${NOHOOKS[@]}" worktree remove --force "$w"
  fi
  rm -f "$w.inflight" "$w.base"
  { timeout 60 docker image ls --format '{{.Repository}}:{{.Tag}}' simkit 2>/dev/null || true; } \
    | while IFS= read -r image; do   # the workspace's own (bin/docker)
        [[ "$image" != *".WS.$1" ]] || docker image rm "$image" >/dev/null 2>&1 || true
      done
  # the records stay for their logs, under another name: a later batch may be called the same
  [ ! -d "$AIOPS_HOME/evidence/$1" ] || mv "$AIOPS_HOME/evidence/$1" "$AIOPS_HOME/evidence/$1.closed-$(date -u +%Y%m%dT%H%M%SZ)"
  git -C "$AIOPS_REPO" "${NOHOOKS[@]}" branch -q -D "aiops/$1" 2>/dev/null || true
  echo "removed the worktree and local branch of aiops/$1"
}

case "${1:-}" in
  start) shift; cmd_start "$@";;
  list) shift; cmd_list "$@";;
  report) shift; cmd_report "$@";;
  ack) shift; cmd_ack "$@";;
  smoke) cmd_smoke;;
  smoke-sim) cmd_smoke_sim;;
  smoke-leads) cmd_smoke_leads;;
  worktree) shift; cmd_worktree "$@";;
  commit) shift; cmd_commit "$@";;
  merge-main) shift; cmd_merge_main "$@";;
  land) shift; cmd_land "$@";;
  move) shift; cmd_move "$@";;
  push) shift; cmd_push "$@";;
  discard) shift; cmd_discard "$@";;
  cleanup) shift; cmd_cleanup "$@";;
  *) aiops_die "usage: jobs.sh start|list|report|ack|smoke|smoke-sim|smoke-leads|worktree|land|move|commit|merge-main|push|discard|cleanup (see the header)";;
esac
