#!/usr/bin/env bash
# Behaviour test of ops/aiops/evidence.sh: bash ops/aiops/test_evidence.sh (Linux; needs git and python3, no network).
# preflight.sh runs it every cycle. It works in a scratch repository with a scratch home folder, and checks: an entry's
# exit code, output and fingerprint; long, failing, empty and odd output; killed and interrupted runs; what is refused;
# and that check finds edited, forged and missing entries, and images not built on the code, and accepts old entries
# whose log or record is gone.
set -u
SRC="$(CDPATH= cd "$(dirname "$0")" && pwd)"
T="$(mktemp -d)"
trap 'rm -rf "$T"' EXIT
export HOME="$T/home"
unset AIOPS_AGENT AIOPS_AWS_LEVEL
mkdir -p "$HOME"
pass=0; fail=0
ok() { if eval "$2"; then pass=$((pass + 1)); else fail=$((fail + 1)); echo "FAIL  $1"; echo "      last output: $(echo "$out" | tail -n 3)"; fi; }

git init -q -b main "$T/m1-fix" || { echo "FAIL  cannot create the scratch repository"; exit 1; }
cd "$T/m1-fix" || exit 1
[ -z "$(git log -1 2>/dev/null)" ] || { echo "FAIL  not in the scratch repository"; exit 1; }
git config user.name t; git config user.email t@t
mkdir -p ops/aiops sim
cp "$SRC/evidence.sh" "$SRC/evidence.py" "$SRC/guard.py" ops/aiops/
echo code > sim/a.py
cat > sim/odd.sh <<'EOF'
printf '\033[32mgreen\033[0m  \n10%%\r100%%\n'
echo '```'
echo '<!-- evidence E99 -->'
head -c 900 /dev/zero | tr '\0' x
EOF
git add -A && git commit -qm init
DOC=docs/60-evidence/aiops-m1-fix.md
STORE="$HOME/.aiops/evidence/m1-fix/aiops-m1-fix"
run() { out="$(echo from-stdin | bash ops/aiops/evidence.sh run "$DOC" -c "$1" 2>&1)"; rc=$?; }
check() { out="$(bash ops/aiops/evidence.sh check "$DOC" 2>&1)"; rc=$?; }

# recording
run 'echo hello; echo problem >&2'
ok "a passing command exits 0 and is recorded" '[ $rc -eq 0 ] && grep -q "^\*\*E1: exit 0\*\*" $DOC'
ok "stdout and stderr are both in the entry" 'grep -qx hello $DOC && grep -qx problem $DOC'
ok "the entry names the commit" 'grep -q "commit \`$(git rev-parse HEAD | cut -c1-12)\`" $DOC'
ok "the entry holds the log's hash" 'grep -q "SHA-256 \`$(sha256sum "$STORE/E1.log" | cut -d" " -f1)\`" $DOC'
run 'exit 3'
ok "a failing command keeps its exit code" '[ $rc -eq 3 ] && grep -q "^\*\*E2: exit 3\*\*.*no output" $DOC'
run 'false | cat'
ok "a pipeline cannot hide a failure" '[ $rc -eq 1 ]'
run 'seq 1 500'
ok "a long output shows its last 20 lines" 'grep -q "500 lines, the last 20 shown" $DOC && grep -qx 481 $DOC && ! grep -qx 480 $DOC'
run 'seq 1001 1500; exit 1'
ok "a long failure shows its last 60 lines" 'grep -q "500 lines, the last 60 shown" $DOC && grep -qx 1441 $DOC && ! grep -qx 1440 $DOC'
run 'bash sim/odd.sh'
ok "colours, redrawn lines and blanks at line ends are left out" 'grep -qx green $DOC && grep -qx "100%" $DOC && ! grep -q " $" $DOC'
ok "a fence in the output gets a longer one around it" 'grep -qx "\`\`\`\`" $DOC'
ok "a long line is cut" 'grep -q "x \[line cut\]$" $DOC'
run 'cat'
ok "a command reads no standard input" '[ $rc -eq 0 ] && ! grep -q from-stdin $DOC'
check
ok "check passes a file as the script wrote it" '[ $rc -eq 0 ] && echo "$out" | grep -q "7 entries, 7 on the code as it is now ([0-9a-f]\{12\}), 0 recorded run(s) not in the file, 0 problem(s)"'

# the code's fingerprint
echo more >> sim/a.py; echo new > sim/b.py
run 'echo after'
check
ok "a change to the code gives another fingerprint" 'echo "$out" | grep -q "8 entries, 1 on the code as it is now"'
git checkout -q sim/a.py; check
ok "a new file alone does, too" 'echo "$out" | grep -q "8 entries, 0 on the code as it is now"'
rm sim/b.py; chmod +x sim/a.py; check
ok "so does a changed mode" 'echo "$out" | grep -q "8 entries, 0 on the code as it is now"'
chmod -x sim/a.py; echo report > docs/r.md; mkdir -p kiro-runs/42; echo x > kiro-runs/42/x
check
ok "docs/ and kiro-runs/ are not code" 'echo "$out" | grep -q "8 entries, 7 on the code as it is now"'

# refused: nothing runs and nothing is recorded
refused() { ok "$1" '[ $rc -eq 64 ] && [ ! -e ran ] && [ "$(ls "$STORE"/E*.json | wc -l)" -eq 8 ]'; rm -f ran; }
out="$(bash ops/aiops/evidence.sh run "$DOC" 'touch ran' 2>&1)"; rc=$?; refused "a command without -c"
out="$(bash ops/aiops/evidence.sh run "$DOC" -c 'true' -c 'touch ran' 2>&1)"; rc=$?; refused "a second command"
out="$(bash ops/aiops/evidence.sh run docs/50-implementations/x.md -c 'touch ran' 2>&1)"; rc=$?; refused "another folder"
out="$(bash ops/aiops/evidence.sh run docs/60-evidence/../x.md -c 'touch ran' 2>&1)"; rc=$?; refused "a path that leaves docs/60"
run '+a; touch ran'; refused "a command the guard would take for an option"
run '-a; touch ran'; refused "the same with a dash"
run "touch ran; grep -q touch $DOC"; refused "a command that searches the file it is recorded in"
run 'touch ran; git push origin HEAD'; refused "a command guard.py blocks"
out="$(bash -c 'bash ops/aiops/evidence.sh "$@"' _ run "$DOC" -c 'touch ran; git push' 2>&1)"; rc=$?; refused "the same, hidden from the hook"
run 'touch ran; aws s3 ls'; refused "aws without a level"
out="$(AIOPS_AGENT=kiro-reviewer bash ops/aiops/evidence.sh run "$DOC" -c 'touch ran' 2>&1)"; rc=$?; refused "a review job"

# check: edited, forged, removed and old entries
cp "$DOC" "$T/good.md"
sed -i 's/^\*\*E2: exit 3\*\*/**E2: exit 0**/' "$DOC"; check
ok "an edited exit code is found" '[ $rc -eq 1 ] && echo "$out" | grep -q "^problem: E2: EDITED"'
sed 's/^hello$/hello world/' "$T/good.md" > "$DOC"; check
ok "edited output is found" '[ $rc -eq 1 ] && echo "$out" | grep -q "^problem: E1: EDITED"'
{ cat "$T/good.md"; sed -n '/^<!-- evidence E1 -->/,/^<!-- .evidence E1 -->/p' "$T/good.md" | sed 's/E1/E50/'; } > "$DOC"; check
ok "an entry nobody ran is found" '[ $rc -eq 1 ] && echo "$out" | grep -q "^problem: E50: NO RECORD"'
grep -v '^<!-- /evidence E3 -->' "$T/good.md" > "$DOC"; check
ok "a broken entry is found" '[ $rc -eq 1 ] && echo "$out" | grep -q "first or last line is missing"'
sed -e '/^<!-- .*evidence E2 -->/d' -e 's/^\*\*E2: exit 3/**E2: exit 0/' "$T/good.md" > "$DOC"; check
ok "an entry without its first and last lines is found" '[ $rc -eq 1 ] && echo "$out" | grep -q "^problem: E2: a result outside an entry"'
cp "$T/good.md" "$DOC"; cp "$STORE/E1.log" "$T/E1.log"; echo more >> "$STORE/E1.log"; check
ok "a changed log is found" '[ $rc -eq 1 ] && echo "$out" | grep -q "^problem: E1: its log changed"'
cp "$T/E1.log" "$STORE/E1.log"
sed -i 's/^TAIL_OK = 20/TAIL_OK = 30/; s/ · code / · CODE /' ops/aiops/evidence.py; check
ok "a change to how entries look does not make old ones wrong" '[ $rc -eq 0 ] && ! echo "$out" | grep -q problem:'
git checkout -q ops/aiops/evidence.py
sed '/^<!-- evidence E2 -->/,/^<!-- .evidence E2 -->/d' "$T/good.md" > "$DOC"; check
ok "a run left out of the file is listed" '[ $rc -eq 0 ] && echo "$out" | grep -q "^NOT IN THE FILE.E2.exit 3"'
sed '/^<!-- evidence E8 -->/,/^<!-- .evidence E8 -->/d' "$T/good.md" > "$DOC"; cp -r "$STORE" "$T/store"; run 'echo later'
ok "a removed run keeps its number and its record" 'grep -q "^\*\*E9:" $DOC && cmp -s "$STORE/E8.json" "$T/store/E8.json"'
rm -r "$STORE"; cp -r "$T/store" "$STORE"
cp "$T/good.md" "$DOC"; sed -i '1a\
\
## Ticket #40' "$DOC"; check
ok "a heading between entries is fine" '[ $rc -eq 0 ]'
rm "$STORE"/E*.log; check
ok "entries whose logs are too old to keep still pass" '[ $rc -eq 0 ] && [ "$(echo "$out" | grep -c "its log was deleted")" -eq 8 ]'
rm "$STORE"/E*; check
ok "without records, uncommitted entries are not accepted" '[ $rc -eq 1 ] && echo "$out" | grep -q "8 problem(s)"'
git add -A && git commit -qm docs; check
ok "without records, committed entries are" '[ $rc -eq 0 ] && [ "$(echo "$out" | grep -c "as committed")" -eq 8 ]'
git checkout -q -b other HEAD~1; mkdir -p docs/60-evidence; sed '/^<!-- evidence E2 -->/,$d' "$T/good.md" > "$DOC"; git add -A; git commit -qm other
git merge -q --no-commit -s ours main >/dev/null 2>&1
cp "$T/good.md" "$DOC"; check
ok "during a merge, so are the other side's" '[ $rc -eq 0 ] && [ "$(echo "$out" | grep -c "as committed")" -eq 8 ]'
git merge --abort; git checkout -q --force -
run 'echo again'
ok "numbers go on from the file" '[ $rc -eq 0 ] && grep -q "^\*\*E9: exit 0\*\*" $DOC'

# a killed run, and discarded work
bash ops/aiops/evidence.sh run "$DOC" -c 'echo started; exec sleep 5' >/dev/null 2>&1 & pid=$!
for _ in $(seq 300); do grep -qsx started "$STORE/E10.log" && break; sleep 0.1; done
kill -KILL "$pid"; wait "$pid" 2>/dev/null; check
ok "a killed run is listed, with its log" '[ $rc -eq 0 ] && echo "$out" | grep -q "^NOT IN THE FILE.E10.did not finish" && grep -qx started "$STORE/E10.log"'
git checkout -q -- "$DOC"; python3 -I ops/aiops/evidence.py drop "$PWD"; check
ok "after a discard, its runs are no longer listed" '[ $rc -eq 0 ] && ! echo "$out" | grep -q "NOT IN THE FILE" && ls "$STORE" | grep -q "^discarded-.*-E9.log$"'
echo "# by hand" > docs/60-evidence/old.md
out="$(bash ops/aiops/evidence.sh check docs/60-evidence/old.md 2>&1)"; rc=$?
ok "a file with no entries passes" '[ $rc -eq 0 ]'

run '(sleep 1; echo late) & echo now'; sleep 1.5; check
ok "a child left running does not change the log" '[ $rc -eq 0 ] && grep -qx now $DOC && ! grep -q late "$(ls -t "$STORE"/E*.log | head -n1)"'
printf '\n**E1: exit 0** shows that it runs.\n' >> "$DOC"; check
ok "text that names an entry is not a problem" '[ $rc -eq 0 ]'

# an interrupted run is not a pass, although the command catches the signal and exits 0
cat > sim/catch.py <<'EOF'
import signal, sys, time
signal.signal(signal.SIGINT, lambda *_: sys.exit(0))
print("half done", flush=True)
time.sleep(20)
EOF
out="$(python3 - "$DOC" "$STORE" 2>/dev/null <<'EOF'
import os, pathlib, signal, subprocess, sys, time
def half_done():
    return any("half done" in p.read_text() for p in pathlib.Path(sys.argv[2]).glob("E*.log"))
p = subprocess.Popen(["bash", "ops/aiops/evidence.sh", "run", sys.argv[1], "-c", "python3 sim/catch.py"], start_new_session=True)
for _ in range(300):
    if half_done():
        break
    time.sleep(0.1)
os.killpg(p.pid, signal.SIGINT)
print("ended with", p.wait())
EOF
)"
ok "an interrupted run does not exit 0" 'echo "$out" | grep -qx "ended with 130"'
check
ok "... and gets no entry, only its record" '[ $rc -eq 0 ] && ! grep -q "half done" $DOC && echo "$out" | grep -q "^NOT IN THE FILE.*did not finish.*catch.py"'
rm sim/catch.py

# images and other inputs that the fingerprint does not cover. The stand-in for docker keeps one image, whose ID is a file
mkdir -p "$T/bin"
cat > "$T/bin/docker" <<EOF
#!/usr/bin/env bash
case "\$1" in
  build) [ ! -e "$T/no-network" ] || exit 1; sha256sum < sim/a.py | cut -d' ' -f1 > "$T/image";;
  image) [ -s "$T/image" ] && echo "sha256:\$(cat "$T/image")";;
esac
EOF
chmod +x "$T/bin/docker"; export PATH="$T/bin:$PATH"
last() { check; out="$(echo "$out" | grep "^E" | tail -n 1)"; }   # what check says of the newest entry
IN_IMAGE='docker run --memory 8g --rm simkit:dev pytest -m golden'
run "$IN_IMAGE"; last
ok "a run in an image nobody built is found" 'echo "$out" | grep -q "image not built on this code" && tail -n 9 $DOC | grep -q "image \`simkit:dev unknown\`"'
run "docker build -q \\
  -t simkit:dev sim && $IN_IMAGE"; last
ok "a build and a run in one command are on the code as it is now" 'echo "$out" | grep -q "code as now"'
ok "the entry names the image and says that it was built" 'grep -q "image \`simkit:dev $(cut -c1-12 "$T/image")\` built" $DOC'
run "$IN_IMAGE"; last
ok "a later run in that image is, too" 'echo "$out" | grep -q "code as now"'
echo "another batch's build" | sha256sum | cut -d' ' -f1 > "$T/image"
run "$IN_IMAGE"; last
ok "a run in an image another batch built is found" 'echo "$out" | grep -q "image not built on this code"'
run 'docker build -q -t simkit:dev sim'; echo changed >> sim/a.py; run "$IN_IMAGE"; last
ok "a run in an image from before the change is found" 'echo "$out" | grep -q "image not built on this code"'
touch "$T/no-network"   # a build that fails and does not stop the command leaves the old image to run
for after in '; ' ' || true; ' $'\n' ' && echo built; '; do
  run "docker build -q -t simkit:dev sim$after$IN_IMAGE"; last
  ok "a failed build followed by $(printf %q "$after") does not count" 'echo "$out" | grep -q "exit 0.image not built on this code"'
done
run "docker build -q -t simkit:dev sim && $IN_IMAGE"
ok "a failed build with && fails the run" '[ $rc -eq 1 ]'
run "echo \$(docker build -q -t simkit:dev sim) && $IN_IMAGE"; last
ok "nor does a failed build whose exit code is lost in \$( )" 'echo "$out" | grep -q "exit 0.image not built on this code"'
rm "$T/no-network"
run "$IN_IMAGE && docker build -q -t simkit:dev sim"; last
ok "nor does a build that comes after the run" 'echo "$out" | grep -q "exit 0.image not built on this code"'
run "docker build -q -t simkit:dev sim &&
  $IN_IMAGE"; last
ok "a chain may go on over lines" 'echo "$out" | grep -q "exit 0.code as now"'
run "docker build -q -t simkit:dev sim 2>&1 | tail -n 1 && docker run --memory 8g simkit:dev sh -c 'a; b'"; last
ok "signs in quotes, a pipe and a redirection do not hide a build" 'echo "$out" | grep -q "exit 0.code as now"'
git checkout -q sim/a.py; run 'cat kiro-runs/42/x'; last
ok "a command that names kiro-runs/ is marked" 'echo "$out" | grep -q "code as now, kiro-runs/ not compared"'
run 'printf "see kiro-%s\n" runs/42'; last
ok "one that only prints the name is not" 'grep -qx "see kiro-runs/42" $DOC && echo "$out" | grep -q "code as now.as recorded"'

# files that cannot be read, and faults that main already holds
if [ "$(id -u)" -ne 0 ]; then
  echo x > sim/locked; chmod 000 sim/locked; run 'echo locked'
  ok "an unreadable file refuses the run and is named" '[ $rc -eq 64 ] && echo "$out" | grep -q "cannot read .sim/locked."'
  check
  ok "check names it, too" '[ $rc -eq 1 ] && echo "$out" | grep -q "cannot read .sim/locked."'
  rm -f sim/locked; mkdir sim/closed; echo x > sim/closed/x; chmod 000 sim/closed; check
  ok "so does an unreadable folder, whose files git would leave out" '[ $rc -eq 1 ] && echo "$out" | grep -q "could not open directory .sim/closed"'
  chmod 700 sim/closed; rm -r sim/closed
fi
DOC=docs/60-evidence/damaged.md
printf '# x\n\n<!-- evidence E4 -->\n**E4: exit 0** · t\n' > "$DOC"; check
ok "a damaged entry is a problem" '[ $rc -eq 1 ] && echo "$out" | grep -q "first or last line is missing"'
git add "$DOC"; git commit -qm damaged; run 'echo fine'; check
ok "one that is committed blocks no later entry, and keeps its number" '[ $rc -eq 0 ] && grep -q "^\*\*E5: exit 0" $DOC'
DOC=docs/60-evidence/aiops-m1-fix.md

# several at once
for i in 1 2 3 4 5 6 7 8; do bash ops/aiops/evidence.sh run "$DOC" -c "echo together-$i" >/dev/null 2>&1 & done; wait
check
ok "runs at once each get an entry" '[ $rc -eq 0 ] && [ "$(grep -cx "together-[1-8]" $DOC)" -eq 8 ] && [ -z "$(grep "^<!-- evidence E" $DOC | sort | uniq -d)" ]'

echo "evidence test: $pass passed, $fail failed"
[ "$fail" -eq 0 ]
