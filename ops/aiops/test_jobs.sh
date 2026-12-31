#!/usr/bin/env bash
# Behaviour test of ops/aiops/jobs.sh: run `bash ops/aiops/test_jobs.sh` (Linux or Git Bash; needs git, no network).
# It builds a scratch origin and clone holding the AIOps files, stubs systemctl, systemd-run and docker, and checks:
# worktrees, starting jobs, one ticket in flight, commits (and the verify-commit limits), tamper refusals, discard,
# main moving on without counting as tampering, merge-main (also beside a ticket's uncommitted work), push, the 24-hour
# triage limit, workspaces (landing in the shared batch, moving, the weekly push), several jobs at once and the memory they
# reserve, the environment kiro.sh gives a job (no instance credentials for code, ops/aiops/bin first on the PATH, the
# job's AWS level), the containers a job leaves running, and cleanup.
set -u
SRC="$(CDPATH= cd "$(dirname "$0")/../.." && pwd)"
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
printf '#!/usr/bin/env bash\ncat "%s/units" 2>/dev/null\nexit 0\n' "$T" > "$T/bin/systemctl"   # $T/units: the units it lists
printf '#!/usr/bin/env bash\necho "$@" >> "%s/systemd-run.log"\nexit 0\n' "$T" > "$T/bin/systemd-run"
cat > "$T/bin/docker" <<EOF
#!/usr/bin/env bash
echo "\$@" >> "$T/docker.log"
case "\$1 \$2" in "image ls") cat "$T/images" 2>/dev/null;; "ps -q") cat "$T/containers" 2>/dev/null;; esac
exit 0
EOF
chmod +x "$T/bin/"*
export PATH="$T/bin:$PATH" HOME="$T/home"

# a scratch origin with main holding the AIOps files. Stop if it cannot be made: the steps below commit, configure
# and push in the current folder, which must never be the real checkout.
git init -q --bare "$T/origin.git" || { echo "FAIL  cannot create the scratch origin"; exit 1; }
git clone -q "$T/origin.git" "$T/repo" 2>/dev/null || { echo "FAIL  cannot clone the scratch origin"; exit 1; }
cd "$T/repo" || { echo "FAIL  no scratch clone"; exit 1; }
if git rev-parse -q --verify HEAD >/dev/null; then echo "FAIL  not in the empty scratch clone ($(pwd))"; exit 1; fi
git -c init.defaultBranch=main checkout -q -b main
mkdir -p ops .kiro docs/50-implementations sim
cp -r "$SRC/ops/aiops" ops/
cp -r "$SRC/.kiro/agents" "$SRC/.kiro/settings" .kiro/
cp "$SRC/AGENTS.md" .
sed -i "s#^DOCKERS=.*#DOCKERS=($T/bin/docker)#" ops/aiops/bin/docker   # the `docker` of kiro.sh's jobs finds the stub
echo "code" > sim/a.py
git add -A
git -c user.name=t -c user.email=t@t commit -qm init
git push -q origin main
git config user.name t; git config user.email t@t
J="bash $T/repo/ops/aiops/jobs.sh"
B="$HOME/.aiops/briefs"; mkdir -p "$B"
echo "do it" > "$B/41-r1.md"; echo "do that" > "$B/42-r1.md"; echo "fix(m1): x (#41)" > "$B/41.msg"
echo "docs (verify)" > "$B/verify.msg"
settings() { printf 'AIOPS_MEMORY_PERCENT=1000000\n%s\n' "$*" > "$HOME/.aiops/aiops.env"; }   # any machine is big enough
settings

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
# an evidence file is committed only if its entries match their logs (evidence.sh)
E60="docs/60-evidence/aiops-b1.md"
expect_ok   "evidence.sh in a batch's worktree" bash -c "cd '$W' && bash ops/aiops/evidence.sh run $E60 -c 'echo measured'"
sed -i 's/^measured$/invented/' "$W/$E60"
expect_fail "commit of an edited evidence entry" "E1: EDITED" $J commit b1 verify-b1 "$B/verify.msg"
sed -i 's/^invented$/measured/' "$W/$E60"
expect_ok   "commit of evidence as recorded" $J commit b1 verify-b1 "$B/verify.msg"
(cd "$W" && bash ops/aiops/evidence.sh run $E60 -c 'echo failed; exit 1' && true) >/dev/null 2>&1; git -C "$W" checkout -q -- "$E60"
echo "by hand" >> "$W/$E60"
out="$($J commit b1 verify-b1 "$B/verify.msg" 2>&1)" && echo "$out" | grep -q "NOT IN THE FILE.E2.exit 1" \
  && ok "commit names a run the file leaves out" || bad "left-out run: $out"
if [ "$(id -u)" -ne 0 ]; then
  echo again >> "$W/$E60"; echo x > "$W/sim/locked"; chmod 000 "$W/sim/locked"
  expect_fail "a file nobody can read is not called a fault of an entry" "could not check $E60" $J commit b1 41 "$B/41.msg"
  rm -f "$W/sim/locked"; git -C "$W" checkout -q -- "$E60"
fi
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

# merge-main beside a ticket's uncommitted work (#49 A). Every refusal leaves the batch's head and the work as they were.
on_main() {  # on_main <path> <line>: main gains a commit that appends <line> to <path>
  mkdir -p "$(dirname "$T/repo/$1")"; echo "$2" >> "$T/repo/$1"
  git -C "$T/repo" add -A && git -C "$T/repo" commit -qm "main: $1" && git -C "$T/repo" push -q origin main
}
fingerprint() {  # every file of a worktree with its content, its git state and its head
  (cd "$1" && find . -name .git -prune -o -type f -print0 | sort -z | xargs -0 sha256sum)
  git -C "$1" status --porcelain --ignored; git -C "$1" rev-parse HEAD; git -C "$1" rev-parse -q --verify MERGE_HEAD
}
refused() {  # refused <what> <pattern>: merge-main b2 refuses, and changes nothing
  local before
  before="$(fingerprint "$W2")"
  expect_fail "$1" "$2" $J merge-main b2
  [ "$(fingerprint "$W2")" = "$before" ] && ok "  and nothing changed" || bad "  $1 changed the worktree"
}
expect_ok   "worktree b2"                $J worktree b2
W2="$HOME/.aiops/worktrees/b2"
echo "work of 44" > "$W2/sim/c0.py"; echo 44 > "$W2.inflight"; on_main sim/other.py "x"
expect_ok   "merge-main beside the first ticket's work (a fast-forward)" $J merge-main b2
[ "$(git -C "$W2" rev-parse HEAD)" = "$(git -C "$T/repo" rev-parse origin/main)" ] && [ -f "$W2/sim/c0.py" ] \
  && ok "a batch with no commits is at main, with the work" || bad "fast-forward"
rm "$W2/sim/c0.py"; mkdir -p "$W2/sim/pkg"; echo p > "$W2/sim/pkg/p.py"; echo f > "$W2/sim/f"
echo "committed in b2" > "$W2/sim/c.py"; echo 44 > "$W2.inflight"
expect_ok   "commit 44"                  $J commit b2 44 "$B/41.msg"
echo "work of 45" >> "$W2/sim/a.py"; echo "new in 45" > "$W2/sim/new.py"
on_main ops/aiops/RULES.md "# guardrail fix"
refused     "work of no ticket"          "uncommitted changes of no ticket"
echo verify-b2 > "$W2.inflight"
refused     "a verify job's docs"        "uncommitted changes of verify-b2"
echo merge > "$W2.inflight"
refused     "a conflict being resolved"  "uncommitted changes of merge"
echo 45 > "$W2.inflight"
d="$HOME/.aiops/jobs/45-orchestrator-x"; mkdir -p "$d"; echo kiro-orchestrator > "$d/agent"; echo 45 > "$d/ticket"
echo "$W2" > "$d/worktree"; echo "aiops-job-45-orchestrator-x.service loaded active running x" > "$T/units"
refused     "while a job runs"           "a job is still running"
rm -f "$T/units"; echo done > "$d/status"
git -C "$W2" add sim/new.py
refused     "staged changes"             "staged changes"
git -C "$W2" reset -q
git -C "$W2" update-ref MERGE_HEAD origin/main
refused     "a merge in progress"        "a merge is in progress"
git -C "$W2" update-ref -d MERGE_HEAD
echo "# tampered" >> "$W2/ops/aiops/guard.py"
refused     "a protected path changed"   "changed protected paths: ops/aiops/guard.py"
git -C "$W2" checkout -q -- ops/aiops/guard.py
expect_ok   "merge-main beside ticket 45's work" $J merge-main b2
grep -q -- "-v $W2:/w .*chown" "$T/docker.log" && ok "files a container made as root are handed back first" || bad "hand_back"
grep -q "guardrail fix" "$W2/ops/aiops/RULES.md" && git -C "$W2" merge-base --is-ancestor origin/main HEAD \
  && ok "the guardrail fix reached the ticket in flight" || bad "main did not reach b2"
grep -q "work of 45" "$W2/sim/a.py" && [ "$(cat "$W2/sim/new.py")" = "new in 45" ] && [ "$(cat "$W2.inflight")" = 45 ] \
  && [ "$(git -C "$W2" status --porcelain | tr '\n' ' ')" = " M sim/a.py ?? sim/new.py " ] \
  && ok "ticket 45's work is intact, uncommitted and still in flight" || bad "work: $(git -C "$W2" status --porcelain)"
expect_ok   "the next round of 45 starts" $J start 45 kiro-orchestrator b2 "$B/41-r1.md"
for d in "$HOME"/.aiops/jobs/*/; do [ -f "$d/status" ] || echo done > "$d/status"; done
# the remote branch moved too (GitHub's "Update branch", or a push by hand)
on_remote() {  # on_remote <path> <line>: origin's aiops/b2 gains a commit
  (cd "$T/other" && git fetch -q && git checkout -q -B aiops/b2 origin/aiops/b2 && mkdir -p "$(dirname "$1")" \
    && echo "$2" >> "$1" && git add -A && git commit -qm "remote: $1" && git push -q origin aiops/b2)
}
git clone -q "$T/origin.git" "$T/other" 2>/dev/null; git -C "$T/other" config user.name t; git -C "$T/other" config user.email t@t
git -C "$W2" push -q origin HEAD:refs/heads/aiops/b2
on_remote sim/remote.py "from the remote branch"; on_main sim/both.py "from main"
expect_ok   "merge-main takes the remote branch and main beside the work" $J merge-main b2
[ -f "$W2/sim/remote.py" ] && [ -f "$W2/sim/both.py" ] && grep -q "work of 45" "$W2/sim/a.py" \
  && git -C "$W2" merge-base --is-ancestor origin/aiops/b2 HEAD && git -C "$W2" merge-base --is-ancestor origin/main HEAD \
  && ok "both are in, and the work is intact" || bad "two refs: $(git -C "$W2" log --oneline -4)"
git -C "$W2" push -q origin HEAD:refs/heads/aiops/b2
on_main .gitignore "*.parquet"; echo data > "$W2/sim/x.parquet"
refused     "main would ignore the work's new file" "changes ignore rules: .gitignore"
git -C "$T/repo" rm -q .gitignore; on_main sim/.gitignore "*.parquet"
refused     "the same from a folder's ignore file" "changes ignore rules: sim/.gitignore"
git -C "$T/repo" rm -q sim/.gitignore; git -C "$T/repo" commit -qm "no ignore"; git -C "$T/repo" push -q origin main
rm "$W2/sim/x.parquet"
rm -r "$W2/sim/pkg"; echo "a file now" > "$W2/sim/pkg"; on_main sim/pkg/r.py "r"
refused     "main adds to a folder the work made a file" "both change: .*sim/pkg"
rm "$W2/sim/pkg"; git -C "$W2" checkout -q -- sim/pkg
rm "$W2/sim/f"; mkdir "$W2/sim/f"; echo "kept" > "$W2/sim/f/k.py"; mkdir -p "$W2/sim/g"; echo g > "$W2/sim/g/g.py"; on_main sim/g "a file"
refused     "main adds a file where the work has a folder" "both change: sim/g/g.py"
rm -r "$W2/sim/g"
expect_ok   "merge-main beside a file the work made a folder" $J merge-main b2
[ "$(cat "$W2/sim/f/k.py")" = kept ] && ok "the folder is intact" || bad "the folder's file is gone"
rm -r "$W2/sim/f"; git -C "$W2" checkout -q -- sim/f
echo "*.keep" >> "$(git -C "$W2" rev-parse --path-format=absolute --git-common-dir)/info/exclude"
echo "local" > "$W2/sim/i.keep"; echo "main's" > "$T/repo/sim/i.keep"
git -C "$T/repo" add -f sim/i.keep; git -C "$T/repo" commit -qm "i.keep"; git -C "$T/repo" push -q origin main
refused     "main tracks a file the worktree ignores" "git refused to merge"
rm "$W2/sim/i.keep"
git -C "$W2" push -q origin HEAD:refs/heads/aiops/b2
on_remote AGENTS.md "an edit that is not main's"
refused     "the remote branch changed a protected path" "protected paths that are not main's: AGENTS.md"
git -C "$T/other" push -q --force origin "$(git -C "$W2" rev-parse HEAD):refs/heads/aiops/b2"
on_remote sim/remote2.py "fine by itself"
on_main sim/new.py "main's own new.py"
refused     "main adds a file the work holds untracked" "both change: sim/new.py"
rm "$W2/sim/new.py"
on_main sim/a.py "main's line"
refused     "main changes a file the work changed" "both change: sim/a.py"
git -C "$W2" checkout -q -- sim/a.py; echo "more work" > "$W2/sim/d.py"
on_main sim/c.py "main's own c.py"
refused     "main conflicts with the batch's commits" "origin/main conflicts with"
rm "$W2/sim/d.py" "$W2.inflight"
$J merge-main b2 >/dev/null 2>&1; rc=$?
[ "$rc" -eq 3 ] && [ "$(cat "$W2.inflight")" = merge ] && ok "in a clean worktree the conflict is left for a fix ticket (exit 3)" \
  || bad "clean conflict: exit $rc, inflight $(cat "$W2.inflight" 2>/dev/null)"
expect_ok   "discard the conflict"       $J discard b2
R="$HOME/.aiops/evidence"; mkdir -p "$R/b2/aiops-b2"; echo log > "$R/b2/aiops-b2/E1.log"
expect_ok   "cleanup b2"                 $J cleanup b2 --drop
[ ! -e "$R/b2" ] && [ "$(cat "$R"/b2.closed-*/aiops-b2/E1.log)" = log ] \
  && ok "cleanup keeps the batch's evidence logs, out of a later batch's way" || bad "evidence after cleanup: $(ls "$R")"

# main moves while merge-main runs (a fetch elsewhere; the worktrees share the refs): its late commit is not undone
mkdir -p "$T/repo/sim/ro"; on_main sim/ro/r.py "r"
expect_ok   "worktree b3"                $J worktree b3
W3="$HOME/.aiops/worktrees/b3"
echo "b3" > "$W3/sim/b3.py"; echo 46 > "$W3.inflight"
expect_ok   "commit 46"                  $J commit b3 46 "$B/41.msg"
echo "work of 47" > "$W3/sim/w47.py"; echo 47 > "$W3.inflight"
on_main sim/early.py "early"
(cd "$T/other" && git fetch -q && git checkout -q -B main origin/main && echo late > sim/late.py && git add -A && git commit -qm late)
git_real="$(command -v git)"
cat > "$T/bin/git" <<EOF
#!/usr/bin/env bash
"$git_real" "\$@"; rc=\$?
case " \$* " in *" merge-tree "*) if [ -e "$T/race" ]; then rm "$T/race"
  { "$git_real" -C "$T/other" push -q origin main; "$git_real" -C "$T/repo" fetch -q origin; } >/dev/null 2>&1; fi;; esac
exit \$rc
EOF
chmod +x "$T/bin/git"; hash -r; touch "$T/race"
expect_ok   "merge-main while main moves" $J merge-main b3
rm "$T/bin/git"; hash -r
[ ! -e "$T/race" ] && [ -f "$W3/sim/early.py" ] && ! git -C "$W3" merge-base --is-ancestor origin/main HEAD \
  && ok "the batch holds the main it merged, and not the late commit" || bad "the race: $(git -C "$W3" log --oneline -3)"
expect_ok   "merge-main again"           $J merge-main b3
[ -f "$W3/sim/late.py" ] && [ -f "$W3/sim/w47.py" ] && ok "the late commit arrives with the next merge" || bad "main's late commit is undone"
# a write that fails during the fast-forward
git -C "$T/repo" pull -q origin main
echo x >> "$T/repo/sim/early.py"; on_main sim/ro/r.py "changed"
if [ "$(id -u)" -ne 0 ]; then
  chmod a-w "$W3/sim/ro"
  expect_fail "a merge that stops halfway says so" "stopped halfway; these changes are not the ticket's: .*sim/early.py" $J merge-main b3
  chmod u+w "$W3/sim/ro"
  [ "$(cat "$W3/sim/w47.py")" = "work of 47" ] && ok "  and the work is intact" || bad "  the work is gone"
fi
expect_ok   "discard b3"                 $J discard b3
expect_ok   "cleanup b3"                 $J cleanup b3 --drop

# Workspaces: the fixes of all modules share a batch, and each ticket is worked on in a workspace of its own.
real_date="$(command -v date)"
cat > "$T/bin/date" <<EOF
#!/usr/bin/env bash
if [ -f "$T/today" ] && [ "\$*" = "-u +%Y%m%d" ]; then cat "$T/today"; else exec "$real_date" "\$@"; fi
EOF
chmod +x "$T/bin/date"; hash -r
WS="$HOME/.aiops/worktrees"
echo 20270104 > "$T/today"; F=fixes-20270104; WF="$WS/$F"
git -C "$T/repo" checkout -q -f main; git -C "$T/repo" pull -q origin main
ticket() {  # ticket <n> <path> <text>: the ticket's work, committed in its workspace
  mkdir -p "$(dirname "$WS/t$1/$2")"; echo "$3" >> "$WS/t$1/$2"; echo "$1" > "$WS/t$1.inflight"
  echo "fix(m1): $3 (#$1)" > "$B/$1.msg"
  $J commit "t$1" "$1" "$B/$1.msg" >/dev/null 2>&1 || bad "commit t$1"
}
subjects() { git -C "$1" log --format=%s "origin/main..HEAD" | tr '\n' ';'; }
expect_fail "a shared batch opened under another day's name" "named after the day it opens: $F" $J worktree fixes-20270103
expect_ok   "the shared batch"           $J worktree $F
expect_fail "a workspace of no shared batch" "no shared batch fixes-20260101" $J worktree t61 fixes-20260101
expect_fail "a workspace of an ordinary batch" "lands in a shared batch" $J worktree t61 b1
expect_fail "a workspace not named after its ticket" "named after its ticket" $J worktree fix61 $F
expect_fail "a workspace that names no shared batch" "say which shared batch" $J worktree t61
for n in 61 62 63 64; do expect_ok "workspace t$n" $J worktree t$n $F; done
expect_ok   "the same workspace again"   $J worktree t61 $F
expect_fail "a ticket in the shared batch itself" "give ticket 61 its own workspace" $J start 61 kiro-orchestrator $F "$B/41-r1.md"
expect_fail "a ticket in another one's workspace" "the workspace of ticket 62, not of 61" $J start 61 kiro-orchestrator t62 "$B/41-r1.md"
expect_fail "landing a workspace with no commit" "nothing to land" $J land t61
expect_fail "landing an ordinary batch"  "is no workspace" $J land b1
ticket 61 sim/one.py "one"; ticket 62 sim/two.py "two"
expect_fail "pushing a workspace"        "is a workspace: land it" $J push t61
echo x > "$WF/docs-in-progress"
expect_fail "landing beside uncommitted work in the shared batch" "$F has uncommitted changes" $J land t61
rm "$WF/docs-in-progress"
printf 'simkit:dev.WS.t61\nsimkit:dev.WS.t6\nsimkit:dev\n' > "$T/images"
expect_ok   "land t61"                   $J land t61
[ ! -d "$WS/t61" ] && [ ! -e "$WS/t61.base" ] && ok "a landed workspace is gone" || bad "t61 is still there"
[ "$(grep "^image rm " "$T/docker.log")" = "image rm simkit:dev.WS.t61" ] \
  && ok "with its own images, and no other" || bad "images: $(grep "^image rm" "$T/docker.log")"
rm "$T/images"
expect_ok   "land t62 after t61"         $J land t62
[ "$(subjects "$WF")" = "fix(m1): two (#62);fix(m1): one (#61);" ] && ok "one commit per ticket, and no merge commit" \
  || bad "history: $(subjects "$WF")"
# ticket 63 writes a file that a landed ticket added: settled in the workspace, while the shared batch stays whole
ticket 63 sim/one.py "another one"
before="$(git -C "$WF" rev-parse HEAD)"
$J land t63 > "$T/land.txt" 2>&1; rc=$?
[ "$rc" -eq 3 ] && grep -qx "sim/one.py" "$T/land.txt" && [ "$(git -C "$WF" rev-parse HEAD)" = "$before" ] \
  && [ -z "$(git -C "$WF" status --porcelain)" ] && ok "a conflict is named, and changes nothing (exit 3)" \
  || bad "conflict: exit $rc, $(cat "$T/land.txt")"
$J merge-main t63 >/dev/null 2>&1; rc=$?
[ "$rc" -eq 3 ] && [ "$(cat "$WS/t63.inflight")" = merge ] && ok "merge-main brings it into the workspace" || bad "merge-main t63: exit $rc"
printf 'one\nanother one\n' > "$WS/t63/sim/one.py"
expect_ok   "commit the resolved conflict" $J commit t63 63 "$B/63.msg"
expect_ok   "land t63"                   $J land t63
[ "$(cat "$WF/sim/one.py")" = "$(printf 'one\nanother one')" ] && ok "both tickets' lines are in" || bad "one.py: $(cat "$WF/sim/one.py")"
# main moves: it reaches a workspace through the shared batch only, also beside the ticket's uncommitted work
echo "work of 64" > "$WS/t64/sim/w64.py"; echo 64 > "$WS/t64.inflight"
on_main sim/main-moved.py "m"
expect_fail "main reaches a workspace through the shared batch" "$F does not hold origin/main yet" $J merge-main t64
expect_ok   "merge-main of the shared batch" $J merge-main $F
expect_ok   "merge-main of the workspace" $J merge-main t64
[ -f "$WS/t64/sim/main-moved.py" ] && [ -f "$WS/t64/sim/two.py" ] && [ "$(cat "$WS/t64.inflight")" = 64 ] \
  && [ "$(git -C "$WS/t64" status --porcelain)" = "?? sim/w64.py" ] && ok "main and the landed fixes arrive beside the work" \
  || bad "t64 after merge-main: $(git -C "$WS/t64" status --porcelain)"
echo "main's own two" > "$T/repo/sim/two.py"; git -C "$T/repo" add -A; git -C "$T/repo" commit -qm "main: two"; git -C "$T/repo" push -q origin main
$J merge-main $F >/dev/null 2>&1; rc=$?
[ "$rc" -eq 3 ] && [ "$(cat "$WF.inflight")" = merge ] && ok "main conflicts with the shared batch (exit 3)" || bad "conflict with main: exit $rc"
printf "main's own two\\ntwo\\n" > "$WF/sim/two.py"
for round in 1 2; do   # round 2 follows a blocking review
  expect_ok "the ticket that settles it, round $round" $J start 65 kiro-orchestrator $F "$B/41-r1.md"
  for d in "$HOME"/.aiops/jobs/65-*/; do echo done > "$d/status"; done
done
expect_fail "another ticket there meanwhile" "give ticket 66 its own workspace" $J start 66 kiro-orchestrator $F "$B/41-r1.md"
expect_ok   "commit the settled conflict" $J commit $F 65 "$B/41.msg"
expect_ok   "merge-main of the workspace after it" $J merge-main t64
# the weekly pull request
expect_fail "pushing the fixes too early" "is due on 20270111" $J push $F
echo 20270110 > "$T/today"
expect_fail "and on the day before"      "is due on 20270111" $J push $F
expect_fail "a second shared batch meanwhile" "$F is still open" $J worktree fixes-20270110
echo 20270111 > "$T/today"
expect_ok   "pushing the fixes when they are due" $J push $F
echo 20270105 > "$T/today"
expect_ok   "an update of the open pull request" $J push $F
$J worktree t67 $F >/dev/null; $J worktree t68 $F >/dev/null; ticket 67 sim/pr-fix.py "for the pull request"; ticket 68 sim/late.py "late"
expect_fail "a late ticket in a batch that has gone out" "$F has gone out" $J land t68
expect_ok   "a fix for its pull request" $J land t67 --for-pr
expect_fail "cleaning up a batch with a commit that was not pushed" "nowhere on GitHub: [0-9a-f]* fix(m1): for the pull request (#67)" bash -c "
  mv '$WS/t64.base' '$T/t64.base'; mv '$WS/t68.base' '$T/t68.base'; $J cleanup $F; rc=\$?
  mv '$T/t64.base' '$WS/t64.base'; mv '$T/t68.base' '$WS/t68.base'; exit \$rc"
expect_ok   "pushing that fix"           $J push $F
git -C "$T/repo" worktree remove --force "$WF"
expect_ok   "its worktree again while its pull request is open" $J worktree $F
# main moves meanwhile, and reaches the batch and a workspace by merges that never leave the host
on_main sim/main-moved-again.py "m"
expect_ok   "merge-main of a batch that has gone out" $J merge-main $F
expect_ok   "and of a workspace that stays behind" $J merge-main t64
echo 20270111 > "$T/today"; G=fixes-20270111
expect_fail "cleaning up under a workspace" "the workspace t64 lands in $F" $J cleanup $F
expect_ok   "the next shared batch"      $J worktree $G
expect_fail "moving a workspace before the first batch is merged" "does not hold what aiops/t64 was cut from" $J move t64 $G
git -C "$T/repo" fetch -q origin; git -C "$T/repo" merge -q --no-edit "origin/aiops/$F"; git -C "$T/repo" push -q origin main   # Ahmad merges
expect_fail "landing in a merged batch, even for its pull request" "is merged or closed" $J land t68 --for-pr
git -C "$T/repo" push -q origin --delete "aiops/$F"   # and deletes the branch
expect_fail "and once its branch is deleted" "is merged or closed" $J land t68 --for-pr
expect_ok   "merge-main of the next batch" $J merge-main $G
expect_ok   "moving the late ticket"     $J move t68 $G
expect_ok   "landing it there"           $J land t68
expect_ok   "moving a workspace"         $J move t64 $G
expect_ok   "cleanup of the merged batch" $J cleanup $F
[ ! -d "$WF" ] && ok "the merged batch is gone" || bad "$F is still there"
expect_ok   "commit 64 in its new batch" $J commit t64 64 "$B/41.msg"
expect_ok   "land t64"                   $J land t64
[ -f "$WS/$G/sim/w64.py" ] && ok "its work is in the next batch" || bad "t64 did not land in $G"
expect_ok   "pushing early when Ahmad asks" $J push $G --owner-asked
git -C "$T/repo" fetch -q origin; git -C "$T/repo" merge -q --no-edit "origin/aiops/$G"; git -C "$T/repo" push -q origin main   # Ahmad merges
expect_ok   "cleanup of $G"              $J cleanup $G
expect_fail "the same name again on the day it went out" "has gone out and is done" $J worktree $G
echo 20270112 > "$T/today"; H=fixes-20270112
expect_ok   "the next day's batch"       $J worktree $H
$J worktree t69 $H >/dev/null; echo x > "$WS/t69/sim/x69.py"
expect_fail "cleaning up a workspace with uncommitted work" "holds uncommitted work" $J cleanup t69
ticket 69 sim/x69.py "y"
expect_fail "cleaning up a workspace that has not landed" "nowhere on GitHub" $J cleanup t69
expect_ok   "giving it up"               $J cleanup t69 --drop
expect_ok   "cleanup of a shared batch with nothing in it" $J cleanup $H
rm "$T/bin/date"; hash -r

# Several jobs at once, as far as the memory goes. $T/units names the running ones.
finished() { for d in "$HOME"/.aiops/jobs/*/; do [ -f "$d/status" ] || echo done > "$d/status"; done; rm -f "$T/units"; }
running() {
  : > "$T/units"
  for d in "$HOME"/.aiops/jobs/*/; do
    [ -f "$d/status" ] || echo "aiops-job-$(basename "$d").service loaded active running x" >> "$T/units"
  done
}
finished
for n in 1 2 3 4; do $J worktree "p$n" >/dev/null 2>&1; echo "brief $n" > "$B/7$n-r1.md"; done
for n in 1 2 3; do expect_ok "job $n of 3 at once" $J start 7$n kiro-orchestrator "p$n" "$B/7$n-r1.md"; running; done
expect_fail "a fourth job"               "3 jobs running; the limit is 3" $J start 74 kiro-orchestrator p4 "$B/74-r1.md"
[ "$(cat "$HOME"/.aiops/jobs/71-orchestrator-*/memory)" = 16 ] && ok "a job reserves 16 GiB" \
  || bad "reserved: $(cat "$HOME"/.aiops/jobs/71-orchestrator-*/memory)"
for d in "$HOME"/.aiops/jobs/73-orchestrator-*/; do echo done > "$d/status"; done; running
gib="$(awk '/^MemTotal:/ {print $2 / 1048576}' /proc/meminfo)"
room() { settings "AIOPS_MEMORY_PERCENT=$(awk -v g="$1" -v m="$gib" 'BEGIN {print int(g / m * 100)}')"; }   # about <g> GiB for all jobs
echo 'run `docker run --memory 64g simkit:dev x`, then `docker run --memory 8g simkit:dev y`' > "$B/74-r1.md"
room 90
expect_fail "a job that needs more than is left" "reserves 64 GiB and the 2 running 32, of [0-9]* for all jobs" \
            $J start 74 kiro-orchestrator p4 "$B/74-r1.md"
room 100
expect_ok   "the same job when there is room" $J start 74 kiro-orchestrator p4 "$B/74-r1.md"
finished; room 1
echo c9 > "$T/containers"
expect_ok   "alone, a job always starts" $J start 74 kiro-orchestrator p4 "$B/74-r1.md"
rm "$T/containers"
grep -qx "ps -q --filter label=aiops.workspace=p4" "$T/docker.log" && grep -qx "kill c9" "$T/docker.log" \
  && ok "containers of a killed job are ended before the next one starts" || bad "leftovers: $(tail -n 2 "$T/docker.log")"
finished; settings
for n in 1 2 3 4; do $J cleanup "p$n" >/dev/null 2>&1; done
cat > "$T/bin/docker.down" <<EOF
#!/usr/bin/env bash
exit 1
EOF
chmod +x "$T/bin/docker.down"; $J worktree p5 >/dev/null; mv "$T/bin/docker" "$T/docker.up"; mv "$T/bin/docker.down" "$T/bin/docker"
expect_ok   "cleanup while Docker does not answer" $J cleanup p5
git -C "$T/repo" rev-parse -q --verify refs/heads/aiops/p5 >/dev/null && bad "the branch is still there" || ok "  and it finishes"
mv "$T/docker.up" "$T/bin/docker"

# an exported CDPATH does not double the folder lib.sh finds (#49 D)
out="$(cd "$T/repo" && CDPATH=. bash -c '. ops/aiops/lib.sh; echo "$AIOPS_DIR"')"
[ "$out" = "$T/repo/ops/aiops" ] && ok "lib.sh under an exported CDPATH" || bad "AIOPS_DIR under CDPATH: $out"

expect_fail "triage twice in 24 h"       "in the last 24 hours" bash -c "
  $J start triage kiro-triage _triage '$B/41-r1.md' >/dev/null 2>&1
  for d in $HOME/.aiops/jobs/triage-*/; do echo done > \"\$d/status\"; done
  $J start triage kiro-triage _triage '$B/41-r1.md'"
for d in "$HOME"/.aiops/jobs/*/; do [ -f "$d/status" ] || echo done > "$d/status"; done
expect_fail "the orchestrator outside a batch" "works in a batch worktree" \
            $J start 43 kiro-orchestrator _triage "$B/41-r1.md"
expect_fail "a smoke-named orchestrator brief outside a batch" "works in a batch worktree" \
            $J start smoke kiro-orchestrator _triage "$B/41-r1.md"
expect_fail "smoke_orchestrator from the environment" "works in a batch worktree" \
            env smoke_orchestrator=1 $J start smoke kiro-orchestrator _triage "$B/41-r1.md"
expect_ok   "smoke-sim"                  $J smoke-sim
s="$(ls -d "$HOME"/.aiops/jobs/smoke-orchestrator-*/ 2>/dev/null | head -n1)"
[ -n "$s" ] && [ "$(cat "$s/worktree")" = "$HOME/.aiops/worktrees/_triage" ] && [ ! -f "$HOME/.aiops/worktrees/_triage.inflight" ] \
  && ok "smoke-sim runs the orchestrator in the triage worktree, holding no batch" || bad "smoke-sim job: ${s:-none}"
for d in "$HOME"/.aiops/jobs/*/; do [ -f "$d/status" ] || echo done > "$d/status"; done
S="$HOME/.aiops/evidence/_triage/smoke"; mkdir -p "$S"; : > "$S/lock"; echo '{"id": "E1", "exit": 0, "command": "x"}' > "$S/E1.json"
expect_ok   "smoke-leads"                $J smoke-leads
[ ! -e "$S/E1.json" ] && ok "the last smoke test's evidence is set aside" || bad "old smoke evidence: $(ls "$S")"
for d in "$HOME"/.aiops/jobs/*/; do [ -f "$d/status" ] || echo done > "$d/status"; done

# kiro.sh: a job's environment. Code finds no instance credentials; ops/aiops/bin (aws, sim) comes first on the PATH;
# the job's AWS level is the highest among its agent and the agents it can start.
model="$(sed -n 's/^AIOPS_KIRO_MODEL=\([^[:space:]]*\).*/\1/p' "$SRC/ops/aiops/aiops.env")"
cat > "$T/bin/kiro-cli" <<EOF
#!/usr/bin/env bash
case "\$*" in
  *--list-models*) echo '{"models":[{"id":"$model"}]}';;
  *) env > "$T/kiro-env.txt"; echo "=== REPORT ==="; echo "status: DONE";;
esac
EOF
chmod +x "$T/bin/kiro-cli"
kiro_job() {  # kiro_job <agent>: run kiro.sh on a job of <agent> in b1's worktree; prints the job folder
  local d="$HOME/.aiops/jobs/env-$1-$RANDOM"
  mkdir -p "$d"; echo "$1" > "$d/agent"; echo "$W" > "$d/worktree"; echo 41 > "$d/ticket"; echo "brief" > "$d/brief.md"
  rm -f "$T/kiro-env.txt"
  bash "$T/repo/ops/aiops/kiro.sh" "$d" >/dev/null 2>&1
  echo "$d"
}
: > "$T/docker.log"
has_env() { grep -qx -- "$1" "$T/kiro-env.txt" 2>/dev/null; }
d="$(kiro_job kiro-orchestrator)"
[ "$(cat "$d/status")" = done ] && ok "kiro.sh ran an orchestrator job" || bad "kiro.sh status: $(cat "$d/status")"
has_env "AWS_EC2_METADATA_DISABLED=true" && ok "a job's code finds no instance credentials" || bad "metadata default"
grep -q "^PATH=$T/repo/ops/aiops/bin:" "$T/kiro-env.txt" && ok "ops/aiops/bin first on a job's PATH" || bad "job PATH"
has_env "AIOPS_AWS_LEVEL=full" && ok "an orchestrator job has full AWS" || bad "orchestrator level"
grep -qE "^AIOPS_KIRO_SH=[0-9]+$" "$T/kiro-env.txt" && ok "the job names its kiro.sh" || bad "AIOPS_KIRO_SH"
has_env "AWS_REGION=ap-southeast-5" && ok "the job's Region" || bad "Region"
has_env "AIOPS_BATCH=b1" && has_env "AIOPS_JOB=$(basename "$d")" && ok "the job names its workspace and itself (bin/docker)" \
  || bad "AIOPS_BATCH, AIOPS_JOB"
grep -q "^kill " "$T/docker.log" && bad "a container was ended though none was left" || ok "no container left, none ended"
printf 'c1\nc2\n' > "$T/containers"
d="$(kiro_job kiro-orchestrator)"; rm "$T/containers"
grep -qx "ps -q --filter label=aiops.job=$(basename "$d")" "$T/docker.log" && grep -qx "kill c1 c2" "$T/docker.log" \
  && [ "$(cat "$d/status")" = done ] && ok "containers a job leaves running end with it" \
  || bad "left containers: $(tail -n 3 "$T/docker.log")"
d="$(kiro_job kiro-reviewer)"
has_env "AIOPS_AWS_LEVEL=read" && ok "a reviewer job reads only" || bad "reviewer level"
has_env "AIOPS_AGENT=kiro-reviewer" && ok "a job names its agent (evidence.sh records nothing in a review)" || bad "AIOPS_AGENT"
d="$(kiro_job kiro-triage)"
has_env "AIOPS_AWS_LEVEL=read" && ok "a triage job reads only (its researcher reads)" || bad "triage level"
settings "AIOPS_AWS_ROLE="
d="$(kiro_job kiro-orchestrator)"
has_env "AIOPS_AWS_LEVEL=none" && has_env "AWS_EC2_METADATA_DISABLED=true" && ! grep -q "^AWS_REGION=" "$T/kiro-env.txt" \
  && ok "AWS off: no level, no Region, still no credentials" || bad "AWS off"
settings
d="$(kiro_job kiro-nobody)"
grep -q "^refused:guardrails cannot read the AWS level" "$d/status" && [ ! -f "$T/kiro-env.txt" ] \
  && ok "a job whose AWS level cannot be read is refused" || bad "unknown agent: $(cat "$d/status")"

# lib.sh: the sim venv. A stand-in python3.12 makes venvs whose python records its environment and whose pip fails
# while $T/pip-fails exists. The venv is built beside the old one and swapped in only once it works, and its code
# never sees the cycle's secrets.
mkdir -p "$T/stub" "$T/repo/sim" "$T/repo/cli"
cat > "$T/stub/python" <<EOF
#!/usr/bin/env bash
env > "\$(dirname "\$0")/../last-env"
case "\$*" in *"pip install"*) [ ! -e "$T/pip-fails" ];; *simcli*) [ ! -e "$T/cli-broken" ];; *) exit 0;; esac
EOF
cat > "$T/bin/python3.12" <<EOF
#!/usr/bin/env bash
[ "\$1 \$2" = "-m venv" ] || exit 1
mkdir -p "\$3/bin" && cp "$T/stub/python" "\$3/bin/python" && chmod +x "\$3/bin/python"
EOF
chmod +x "$T/bin/python3.12"
echo '[project]' > "$T/repo/sim/pyproject.toml"; echo '[project]' > "$T/repo/cli/pyproject.toml"
venv() { CLAUDE_CODE_OAUTH_TOKEN=secret bash -c ". '$T/repo/ops/aiops/lib.sh'; $1" 2>&1; }
V="$HOME/.aiops/venvs/sim"
expect_ok   "sim venv build"             venv aiops_sim_venv_install
[ -x "$V/bin/python" ] && [ -z "$(venv aiops_sim_venv_problem)" ] && ok "the sim venv works and is current" \
  || bad "sim venv: $(venv aiops_sim_venv_problem)"
grep -q "CLAUDE_CODE_OAUTH_TOKEN" "$V/last-env" && bad "the venv's code saw the cycle's secrets" \
  || ok "the venv's code runs without the cycle's secrets"
echo 'dependencies = ["x"]' >> "$T/repo/cli/pyproject.toml"
case "$(venv aiops_sim_venv_problem)" in stale:*) ok "a dependency change makes the venv stale";;
  *) bad "stale: $(venv aiops_sim_venv_problem)";; esac
touch "$T/pip-fails"
expect_fail "sim venv build while pip fails" "" venv aiops_sim_venv_install
[ -x "$V/bin/python" ] && [ ! -e "$V.new" ] && case "$(venv aiops_sim_venv_problem)" in stale:*) true;; *) false;; esac \
  && ok "a failed build keeps the old venv" || bad "after a failed build: $(ls -a "$HOME/.aiops/venvs")"
rm -f "$T/pip-fails"
expect_ok   "sim venv rebuild"           venv aiops_sim_venv_install
[ -z "$(venv aiops_sim_venv_problem)" ] && [ ! -e "$V.old" ] && ok "the new venv swapped in" \
  || bad "after the rebuild: $(venv aiops_sim_venv_problem)"
touch "$T/cli-broken"   # a merge broke main's cli/: sim is unusable, and rebuilding would not help
case "$(venv aiops_sim_venv_problem)" in unusable:*) ! venv aiops_sim_venv_due >/dev/null \
  && ok "a CLI that does not start is unusable, and no rebuild is due" || bad "a rebuild is due";;
  *) bad "unusable: $(venv aiops_sim_venv_problem)";; esac
rm -f "$T/cli-broken"
expect_ok   "cleanup"                    $J cleanup b1 --drop
[ ! -d "$W" ] && ok "worktree removed" || bad "worktree still there"
echo; echo "jobs.sh test: $pass passed, $fail failed"
[ "$fail" -eq 0 ]
