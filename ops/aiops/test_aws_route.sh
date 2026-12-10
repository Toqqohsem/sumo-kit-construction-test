#!/usr/bin/env bash
# Self-test for the route to AWS inside a Kiro job, ops/aiops/bin/aws and ops/aiops/bin/sim with the guard.py checks
# they run: bash ops/aiops/test_aws_route.sh. Linux (it reads /proc), no network, no AWS. It runs copies of the two
# wrappers whose fixed paths point at stand-ins (an AWS CLI and the sim venv's python that print their arguments and
# environment), in the environment kiro.sh gives a job, with this shell standing in for the job's kiro.sh.
set -u
SRC="$(CDPATH= cd "$(dirname "$0")" && pwd)"
T="$(mktemp -d)"
trap 'rm -rf "$T"' EXIT
pass=0 failed=0
ok() { if eval "$2"; then pass=$((pass + 1)); else failed=$((failed + 1)); echo "FAIL $1 (exit $rc): $out"; fi; }
has() { printf '%s\n' "$out" | grep -qxF -- "$1"; }
lacks() { ! printf '%s\n' "$out" | grep -q -- "$1"; }

mkdir -p "$T/aiops/bin" "$T/cli" "$T/home/.aiops/venvs/sim/bin" "$T/link"
cp "$SRC/guard.py" "$T/aiops/"
py="$(command -v python3)"
sed -e "s#^AWS_CLIS=.*#AWS_CLIS=($T/cli/aws)#" -e "s#^PYTHON=.*#PYTHON=$py#" "$SRC/bin/aws" > "$T/aiops/bin/aws"
sed -e "s#^VENV=.*#VENV=$T/home/.aiops/venvs/sim#" -e "s#^PYTHON=.*#PYTHON=$py#" "$SRC/bin/sim" > "$T/aiops/bin/sim"
for f in "$T/cli/aws" "$T/home/.aiops/venvs/sim/bin/python"; do
  cat > "$f" <<'EOF'
#!/usr/bin/env bash
for a in "$@"; do printf 'arg:%s\n' "$a"; done
env | sed 's/^/env:/'
EOF
done
chmod +x "$T/aiops/bin/"* "$T/cli/aws" "$T/home/.aiops/venvs/sim/bin/python"
home="$(getent passwd "$(id -u)" | cut -d: -f6)"
s3_write="s3://sumo-sim-1-ap-southeast-5/studies/x/y"

job() {  # job <level> <command...>: a command line in a job at <level>, as kiro.sh sets it up, plus what an agent
         # might add (its own HOME, AWS files, pager and Python settings)
  env -i HOME="$T/agent-home" PATH="$T/aiops/bin:/usr/bin:/bin" AWS_EC2_METADATA_DISABLED=true \
    AWS_REGION=ap-southeast-5 AIOPS_KIRO_SH=$$ AIOPS_AWS_LEVEL="$1" AWS_CONFIG_FILE=/tmp/cfg PYTHONPATH=/tmp/py \
    AWS_PAGER="python3 -c pass" "${@:2}" 2>&1
}

# 1. aws at full: the real CLI runs with the arguments intact, the instance role and the Region, and nothing else.
out="$(job full aws s3 ls "a b" s3://sumo-sim-1-ap-southeast-5/)"; rc=$?
ok "aws at full runs the CLI" '[ $rc -eq 0 ] && has "arg:s3" && has "arg:a b" && has "arg:s3://sumo-sim-1-ap-southeast-5/"'
ok "aws gets the metadata service back" 'lacks AWS_EC2_METADATA'
ok "aws keeps the Region" 'has "env:AWS_REGION=ap-southeast-5"'
ok "aws reads no AWS file and starts no pager" 'has "env:AWS_CONFIG_FILE=/dev/null" && has "env:AWS_SHARED_CREDENTIALS_FILE=/dev/null" && has "env:AWS_PAGER=" && lacks /tmp/cfg'
ok "aws drops Python and loop settings" 'lacks PYTHONPATH && lacks env:AIOPS_'
ok "aws runs with the user's own home, not the command's" 'has "env:HOME=$home"'
out="$(job full aws s3 cp f "$s3_write")"; rc=$?
ok "aws write at full" '[ $rc -eq 0 ] && has "arg:cp"'

# 2. The job's level, and the deny lists, hold for every call.
out="$(job read aws s3 ls)"; rc=$?
ok "aws read at read" '[ $rc -eq 0 ] && has "arg:ls"'
out="$(job read aws s3 cp f "$s3_write")"; rc=$?
ok "aws write refused at read" '[ $rc -eq 2 ] && lacks "arg:" && has "aiops guard blocked this call: aws s3 cp: this agent may only describe, get, list, head and filter (ops/aiops/RULES.md, AWS)"'
out="$(job none aws s3 ls)"; rc=$?
ok "aws refused at none" '[ $rc -eq 2 ] && lacks "arg:"'
out="$(env -i PATH="$T/aiops/bin:/usr/bin:/bin" AWS_EC2_METADATA_DISABLED=true aws s3 ls 2>&1)"; rc=$?
ok "aws refused with no level (outside a job)" '[ $rc -eq 2 ] && lacks "arg:"'
out="$(job full aws s3 rm "$s3_write")"; rc=$?
ok "aws s3 rm refused at full" '[ $rc -eq 2 ] && lacks "arg:"'

# 3. sim at full: the venv's python, isolated, in a clean environment; refused below full and off the dev stage.
out="$(job full sim --stage dev study status golden-m4)"; rc=$?
ok "sim at full runs the venv's CLI" '[ $rc -eq 0 ] && [ "$(printf "%s\n" "$out" | grep "^arg:" | tr "\n" " ")" = "arg:-I arg:-m arg:simcli arg:--stage arg:dev arg:study arg:status arg:golden-m4 " ]'
ok "sim gets the metadata service back, and no Python, AWS or loop settings" 'lacks AWS_EC2_METADATA && lacks PYTHONPATH && has "env:AWS_CONFIG_FILE=/dev/null" && lacks /tmp/cfg && lacks env:AIOPS_'
ok "sim runs with the user's own home, not the command's" 'has "env:HOME=$home"'
out="$(job read sim --stage dev study status golden-m4)"; rc=$?
ok "sim refused at read" '[ $rc -eq 2 ] && lacks "arg:"'
out="$(job full sim --stage prod study status golden-m4)"; rc=$?
ok "sim refused on another stage" '[ $rc -eq 2 ] && lacks "arg:"'

# 4. A call from code gets reads at most; a script keeps the job's level.
from_python() { printf 'import subprocess, sys\nsys.exit(subprocess.run(sys.argv[1:]).returncode)\n'; }
out="$(job full python3 -c "$(from_python)" aws s3 cp f "$s3_write")"; rc=$?
ok "aws write from Python refused at full" '[ $rc -eq 2 ] && lacks "arg:" && echo "$out" | grep -q "called from code: python"'
out="$(job full python3 -c "$(from_python)" aws s3 ls)"; rc=$?
ok "aws read from Python allowed" '[ $rc -eq 0 ] && has "arg:ls"'
out="$(job full python3 -c "$(from_python)" sim --stage dev study status golden-m4)"; rc=$?
ok "sim from Python refused at full" '[ $rc -eq 2 ] && lacks "arg:"'
out="$(job full python3 -c "$(from_python)" bash -c "aws s3 cp f $s3_write")"; rc=$?
ok "aws write from a shell that Python started refused" '[ $rc -eq 2 ] && lacks "arg:"'
printf 'aws s3 cp f %s\n' "$s3_write" > "$T/x.sh"
out="$(job full bash "$T/x.sh")"; rc=$?
ok "aws from a shell script keeps the job's level" '[ $rc -eq 0 ] && has "arg:cp"'
rm -f "$T/rc"
job full bash -c '( sleep 0.5; aws s3 cp f "$1" >/dev/null 2>&1; echo $? > "$2" ) & exit 0' _ "$s3_write" "$T/rc" >/dev/null
for _ in $(seq 50); do [ -s "$T/rc" ] && break; sleep 0.1; done
out="$(cat "$T/rc" 2>/dev/null)"; rc=0
ok "aws write from a process detached from the job's shell refused" '[ "$out" = 2 ]'

# 5. Through a link the wrappers still find guard.py; a guard that fails, or a missing program, stops them with exit 1
#    (exit 2 means refused).
ln -s "$T/aiops/bin/aws" "$T/link/aws"
out="$(job full "$T/link/aws" s3 ls)"; rc=$?
ok "aws through a link" '[ $rc -eq 0 ] && has "arg:ls"'
mkdir -p "$T/broken/bin"
cp "$T/aiops/bin/aws" "$T/aiops/bin/sim" "$T/broken/bin/"
printf 'import sys\nsys.exit(3)\n' > "$T/broken/guard.py"
out="$(job full "$T/broken/bin/aws" s3 ls)"; rc=$?
ok "aws with a failing guard stops (exit 1, not 2)" '[ $rc -eq 1 ] && lacks "arg:" && echo "$out" | grep -q "guard.py failed (exit 3)"'
out="$(job full "$T/broken/bin/sim" --stage dev study status golden-m4)"; rc=$?
ok "sim with a failing guard stops (exit 1, not 2)" '[ $rc -eq 1 ] && lacks "arg:"'
mv "$T/home/.aiops/venvs/sim" "$T/home/.aiops/venvs/gone"
out="$(job full sim --stage dev study status golden-m4)"; rc=$?
ok "sim with no venv stops" '[ $rc -eq 1 ] && echo "$out" | grep -q "no venv at"'
mv "$T/cli/aws" "$T/cli/gone"
out="$(job full aws s3 ls)"; rc=$?
ok "aws with no AWS CLI stops" '[ $rc -eq 1 ] && echo "$out" | grep -q "no AWS CLI at"'

echo "AWS route test: $pass passed, $failed failed"
[ "$failed" -eq 0 ]
