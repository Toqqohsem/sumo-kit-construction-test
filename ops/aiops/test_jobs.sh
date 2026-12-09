#!/usr/bin/env bash
# Behaviour test of ops/aiops/jobs.sh: run `bash ops/aiops/test_jobs.sh` (Linux or Git Bash; needs git, no network).
# It builds a scratch origin and clone holding the AIOps files, stubs systemctl, systemd-run and docker, and checks:
# worktrees, starting jobs, one ticket in flight, commits (and the verify-commit limits), tamper refusals, discard,
# main moving on without counting as tampering, merge-main, push, the 24-hour triage limit, the environment kiro.sh
# gives a job (no instance credentials for code, ops/aiops/bin first on the PATH, the job's AWS level) and cleanup.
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
has_env() { grep -qx -- "$1" "$T/kiro-env.txt" 2>/dev/null; }
d="$(kiro_job kiro-orchestrator)"
[ "$(cat "$d/status")" = done ] && ok "kiro.sh ran an orchestrator job" || bad "kiro.sh status: $(cat "$d/status")"
has_env "AWS_EC2_METADATA_DISABLED=true" && ok "a job's code finds no instance credentials" || bad "metadata default"
grep -q "^PATH=$T/repo/ops/aiops/bin:" "$T/kiro-env.txt" && ok "ops/aiops/bin first on a job's PATH" || bad "job PATH"
has_env "AIOPS_AWS_LEVEL=full" && ok "an orchestrator job has full AWS" || bad "orchestrator level"
grep -qE "^AIOPS_KIRO_SH=[0-9]+$" "$T/kiro-env.txt" && ok "the job names its kiro.sh" || bad "AIOPS_KIRO_SH"
has_env "AWS_REGION=ap-southeast-5" && ok "the job's Region" || bad "Region"
d="$(kiro_job kiro-reviewer)"
has_env "AIOPS_AWS_LEVEL=read" && ok "a reviewer job reads only" || bad "reviewer level"
d="$(kiro_job kiro-triage)"
has_env "AIOPS_AWS_LEVEL=read" && ok "a triage job reads only (its researcher reads)" || bad "triage level"
printf 'AIOPS_AWS_ROLE=\n' > "$HOME/.aiops/aiops.env"
d="$(kiro_job kiro-orchestrator)"
has_env "AIOPS_AWS_LEVEL=none" && has_env "AWS_EC2_METADATA_DISABLED=true" && ! grep -q "^AWS_REGION=" "$T/kiro-env.txt" \
  && ok "AWS off: no level, no Region, still no credentials" || bad "AWS off"
rm -f "$HOME/.aiops/aiops.env"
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
expect_ok   "cleanup"                    $J cleanup b1
[ ! -d "$W" ] && ok "worktree removed" || bad "worktree still there"
echo; echo "jobs.sh test: $pass passed, $fail failed"
[ "$fail" -eq 0 ]
