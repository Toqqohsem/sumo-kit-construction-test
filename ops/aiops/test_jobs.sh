#!/usr/bin/env bash
# Behaviour test of ops/aiops/jobs.sh: run `bash ops/aiops/test_jobs.sh` (Linux or Git Bash; needs git, no network).
# It builds a scratch origin and clone holding the AIOps files, stubs systemctl, systemd-run and docker, and checks:
# worktrees, starting jobs, one ticket in flight, commits (and the verify-commit limits), tamper refusals, discard,
# main moving on without counting as tampering, merge-main, push, the 24-hour triage limit and cleanup.
set -u
SRC="$(cd "$(dirname "$0")/../.." && pwd)"
T="$(mktemp -d)"
trap 'rm -rf "$T"' EXIT
mkdir -p "$T/bin" "$T/home"
pass=0; fail=0
ok()   { echo "PASS  $*"; pass=$((pass+1)); }
bad()  { echo "FAIL  $*"; fail=$((fail+1)); }
expect_ok()   { local what="$1"; shift; if out="$("$@" 2>&1)"; then ok "$what"; else bad "$what: $out"; fi; }
expect_fail() { local what="$1" pat="$2"; shift 2; if out="$("$@" 2>&1)"; then bad "$what: succeeded: $out";
                elif echo "$out" | grep -q "$pat"; then ok "$what"; else bad "$what: wrong error: $out"; fi; }

# stubs
printf '#!/usr/bin/env bash\nexit 0\n' > "$T/bin/systemctl"
printf '#!/usr/bin/env bash\necho "$@" >> "%s/systemd-run.log"\nexit 0\n' "$T" > "$T/bin/systemd-run"
printf '#!/usr/bin/env bash\nexit 0\n' > "$T/bin/docker"
chmod +x "$T/bin/"*
export PATH="$T/bin:$PATH" HOME="$T/home"

# a scratch origin with main holding the AIOps files
git init -q --bare "$T/origin.git"
git clone -q "$T/origin.git" "$T/repo" 2>/dev/null
cd "$T/repo"
git -c init.defaultBranch=main checkout -q -b main
mkdir -p ops .kiro docs/50-implementations sim
cp -r "$SRC/ops/aiops" ops/
cp -r "$SRC/.kiro/agents" "$SRC/.kiro/settings" .kiro/
cp "$SRC/AGENTS.md" .
echo "code" > sim/a.py
git add -A
git -c user.name=t -c user.email=t@t commit -qm init
git push -q origin main
git config user.name t; git config user.email t@t
J="bash $T/repo/ops/aiops/jobs.sh"
B="$HOME/.aiops/briefs"; mkdir -p "$B"
echo "do it" > "$B/41-r1.md"; echo "do that" > "$B/42-r1.md"; echo "fix(m1): x (#41)" > "$B/41.msg"
echo "docs (verify)" > "$B/verify.msg"

expect_ok   "worktree b1"                $J worktree b1
W="$HOME/.aiops/worktrees/b1"
[ "$(git -C "$W" rev-parse --abbrev-ref HEAD)" = aiops/b1 ] && ok "on aiops/b1" || bad "branch"
expect_ok   "start 41 orchestrator"      $J start 41 kiro-orchestrator b1 "$B/41-r1.md"
[ "$(cat "$W.inflight")" = 41 ] && ok "inflight is 41" || bad "inflight"
grep -q "kiro.sh" "$T/systemd-run.log" && ok "systemd-run called with kiro.sh" || bad "systemd-run"
expect_fail "brief outside briefs/"      "briefs live in" $J start 41 kiro-orchestrator b1 /etc/hostname
expect_fail "a non-top agent"            "cannot be started directly" $J start 41 kiro-coder b1 "$B/41-r1.md"
echo "change" >> "$W/sim/a.py"
expect_fail "second ticket while 41 is in flight" "holds uncommitted work of ticket 41" \
            $J start 42 kiro-orchestrator b1 "$B/42-r1.md"
for d in "$HOME"/.aiops/jobs/*/; do echo done > "$d/status"; done
expect_ok   "list"                       $J list
expect_ok   "reviewer on the same worktree" $J start 41 kiro-reviewer b1 "$B/41-r1.md"
for d in "$HOME"/.aiops/jobs/*/; do [ -f "$d/status" ] || echo done > "$d/status"; done
expect_ok   "commit 41"                  $J commit b1 41 "$B/41.msg"
[ ! -f "$W.inflight" ] && ok "inflight cleared" || bad "inflight not cleared"
expect_fail "nothing to commit"          "nothing to commit" $J commit b1 41 "$B/41.msg"
echo "x" > "$W/sim/b.py"
expect_fail "verify commit outside docs" "only docs/50 and docs/60" $J commit b1 verify-b1 "$B/verify.msg"
rm "$W/sim/b.py"
mkdir -p "$W/docs/50-implementations"; echo "report" > "$W/docs/50-implementations/aiops-b1.md"
expect_ok   "verify commit of docs"      $J commit b1 verify-b1 "$B/verify.msg"
echo "# tampered" >> "$W/ops/aiops/guard.py"
expect_fail "start refused after tampering" "changed protected paths itself" $J start 42 kiro-orchestrator b1 "$B/42-r1.md"
expect_fail "commit refused after tampering" "protected paths" $J commit b1 41 "$B/41.msg"
expect_ok   "discard"                    $J discard b1
[ -z "$(git -C "$W" status --porcelain)" ] && ok "worktree clean after discard" || bad "not clean"
# main moves on, changing a protected file: not tampering
git -C "$T/repo" checkout -q main
echo "# main update" >> "$T/repo/ops/aiops/RULES.md"
git -C "$T/repo" -c user.name=t -c user.email=t@t commit -qam "main moves"
git -C "$T/repo" push -q origin main
git -C "$T/repo" fetch -q origin
expect_ok   "start after main changed a protected file" $J start 42 kiro-orchestrator b1 "$B/42-r1.md"
for d in "$HOME"/.aiops/jobs/*/; do [ -f "$d/status" ] || echo done > "$d/status"; done
expect_ok   "discard 42's (empty) run"   $J discard b1
expect_ok   "merge-main"                 $J merge-main b1
grep -q "main update" "$W/ops/aiops/RULES.md" && ok "main's change reached the batch" || bad "merge"
expect_ok   "push"                       $J push b1
git --git-dir="$T/origin.git" rev-parse -q --verify refs/heads/aiops/b1 >/dev/null && ok "aiops/b1 on origin" || bad "push"
expect_fail "triage twice in 24 h"       "in the last 24 hours" bash -c "
  $J start triage kiro-triage _triage '$B/41-r1.md' >/dev/null 2>&1
  for d in $HOME/.aiops/jobs/triage-*/; do echo done > \"\$d/status\"; done
  $J start triage kiro-triage _triage '$B/41-r1.md'"
expect_ok   "cleanup"                    $J cleanup b1
[ ! -d "$W" ] && ok "worktree removed" || bad "worktree still there"
echo; echo "jobs.sh test: $pass passed, $fail failed"
[ "$fail" -eq 0 ]
