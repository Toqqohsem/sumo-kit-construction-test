#!/usr/bin/env bash
# Checks the agent host before every cycle (cycle.sh) and after setup. Prints "preflight: ok" or stops on the first
# problem. With AWS on (AIOPS_AWS_ROLE), it calls only sts:GetCallerIdentity and iam:SimulatePrincipalPolicy,
# through the instance role in a clean environment, to check the role. Then, in the environment a Kiro job gets, it
# checks the agents' route to AWS: sts:GetCallerIdentity through ops/aiops/bin/aws, and `sim study status` of a study
# that does not exist through ops/aiops/bin/sim (stack outputs, the study's executions and run records: reads only).
# Usage: bash ops/aiops/preflight.sh
set -euo pipefail
. "$(dirname "$0")/lib.sh"

fail() { echo "preflight: FAILED: $*" >&2; exit 1; }
note() { echo "preflight: $*"; }

# Claude Code's token sign-in, when preflight is run by hand (cycle.sh has already read it).
if [ -z "${CLAUDE_CODE_OAUTH_TOKEN:-}" ] && [ -f "$AIOPS_HOME/secrets.env" ]; then
  while IFS= read -r line; do
    if [[ "$line" =~ ^CLAUDE_CODE_OAUTH_TOKEN=(.+)$ ]]; then export CLAUDE_CODE_OAUTH_TOKEN="${BASH_REMATCH[1]}"; fi
  done < "$AIOPS_HOME/secrets.env"
fi
[ "$(uname -m)" = x86_64 ] || fail "the agent host must be x86_64 (the simulation image is linux/amd64)"

# 1. AWS only through the instance role named in AIOPS_AWS_ROLE (Ahmad, 8 Dec 2026). No static keys, nothing in
#    ~/.aws but the CLI's own session database (the role needs no files, and a config file could run a command or
#    name another identity), no AWS_* settings that redirect the CLI. With AIOPS_AWS_ROLE empty, no AWS at all.
#    Its own aws calls run in a clean environment.
role_wanted="${AIOPS_AWS_ROLE:-}"
region="${AIOPS_AWS_REGION:-ap-southeast-5}"
[ -z "$(env | grep -E '^AWS_' | grep -vE '^AWS_(REGION|DEFAULT_REGION|PAGER)=' || true)" ] \
  || fail "AWS_* variables other than the Region are set; the agents use the instance role only"
aws_files="$(aiops_aws_files)"
[ -z "$aws_files" ] \
  || fail "remove $(echo "$aws_files" | head -n 3 | tr '\n' ' ')(the instance role needs no AWS files; README, Safety 1)"
aws_clean() {  # the aws CLI with nothing but the instance role: no config files, no environment
  local home rc=0
  home="$(mktemp -d)"
  env -i PATH="$PATH" HOME="$home" AWS_REGION="$region" \
    aws --cli-connect-timeout 5 --cli-read-timeout 15 "$@" || rc=$?
  rm -rf "$home"
  return "$rc"
}
# Instance metadata: a role name under iam/security-credentials/ means an instance profile is attached.
token="$(curl -fs --max-time 2 -X PUT http://169.254.169.254/latest/api/token \
  -H 'X-aws-ec2-metadata-token-ttl-seconds: 60' 2>/dev/null || true)"
role=""
if [ -n "$token" ]; then
  role="$(curl -fs --max-time 2 -H "X-aws-ec2-metadata-token: $token" \
    http://169.254.169.254/latest/meta-data/iam/security-credentials/ 2>/dev/null || true)"
  case "$role" in *[!A-Za-z0-9+=,.@_-]*) fail "instance metadata gave an odd role name: $role";; esac
fi
if [ -z "$role_wanted" ]; then
  [ -z "$role" ] || fail "an instance profile ($role) is attached and AIOPS_AWS_ROLE is empty (no AWS): detach it"
  note "no AWS: no instance profile"
elif [ -z "$role" ]; then
  note "WARNING: no instance profile is attached; the agents have no AWS"
else
  [ "$role" = "$role_wanted" ] || fail "the instance profile is $role, not the configured $role_wanted (ops/aiops/aiops.env)"
  grep -q "use its instance role" "$AIOPS_REPO/AGENTS.md" \
    || fail "AGENTS.md §1 still says agents hold no AWS credentials: Ahmad applies PROPOSED-RULES.md edit 3b first"
  command -v aws >/dev/null || fail "the aws CLI is not installed (bootstrap.sh --install)"
  aws --version 2>&1 | grep -q '^aws-cli/2' || fail "the aws CLI is not version 2 (bootstrap.sh --install)"
  arn="$(aws_clean sts get-caller-identity --query Arn --output text 2>&1)" || fail "the instance role gives no working AWS credentials: $arn"
  case "$arn" in
    arn:aws:sts::*:assumed-role/"$role_wanted"/*) ;;
    *) fail "AWS answers as $arn, not as the instance role $role_wanted";;
  esac
  # The role's IAM policy is the real limit. Ask IAM whether it allows what no agent may do (on any resource), or
  # reaches another project's bucket. A role that cannot ask is not the scoped one: fail closed.
  account="$(echo "$arn" | cut -d: -f5)"
  simulate() {
    aws_clean iam simulate-principal-policy --policy-source-arn "arn:aws:iam::$account:role/$role_wanted" "$@" \
      --query "EvaluationResults[?EvalDecision=='allowed'].EvalActionName" --output text 2>&1
  }
  allowed="$(simulate --action-names iam:PassRole iam:CreateUser iam:AttachRolePolicy iam:PutRolePolicy \
      sts:AssumeRole ssm:SendCommand ssm:GetParameter secretsmanager:GetSecretValue ec2:RunInstances \
      ec2:RebootInstances ec2:StopInstances ec2:TerminateInstances s3:DeleteBucket s3:DeleteObject \
      s3:PutBucketPolicy cloudformation:CreateStack cloudformation:DeleteStack lambda:UpdateFunctionCode \
      states:StopExecution ecs:RunTask athena:UpdateWorkGroup)" \
    || fail "cannot check the instance role's policy ($allowed); attach ops/aiops/kiro-agents-ec2-policy.json"
  [ -z "$allowed" ] || [ "$allowed" = None ] \
    || fail "the instance role allows $allowed on every resource; scope it (ops/aiops/kiro-agents-ec2-policy.json)"
  allowed="$(simulate --action-names s3:GetObject s3:PutObject s3:ListBucket \
      --resource-arns arn:aws:s3:::aiops-probe-not-sumo-sim arn:aws:s3:::aiops-probe-not-sumo-sim/x)" \
    || fail "cannot check the instance role's policy ($allowed)"
  [ -z "$allowed" ] || [ "$allowed" = None ] \
    || fail "the instance role reaches buckets outside sumo-sim ($allowed); scope it (ops/aiops/kiro-agents-ec2-policy.json)"
  # The hop limit of 1 keeps only IMDSv2's token out of containers. With IMDSv1 on, code in any container on Docker's
  # network could still read the role's credentials.
  v1="$(curl -s -o /dev/null -w '%{http_code}' --max-time 2 http://169.254.169.254/latest/meta-data/ 2>/dev/null || true)"
  [ "$v1" != 200 ] || fail "the instance answers IMDSv1, so containers reach the role's credentials despite the hop limit: require IMDSv2 (README, One-time setup 2)"
  # The route to AWS inside a Kiro job (kiro.sh; RULES.md, AWS): code finds no credentials, and only the wrappers in
  # ops/aiops/bin reach the role, with sim from its venv.
  problem="$(aiops_sim_venv_problem)"
  sim_runs=1
  case "$problem" in
    "") ;;
    stale:*) note "WARNING: $problem; cycle.sh builds a new one, and until then sim runs with the old dependencies";;
    unusable:*) note "WARNING: $problem; the agents have no sim until it starts again"; sim_runs=0;;
    *) fail "$problem (bash ops/aiops/bootstrap.sh)";;
  esac
  job_env() {  # the environment kiro.sh gives a job whose agents have full AWS
    env -i HOME="$HOME" PATH="$AIOPS_DIR/bin:$PATH" AWS_REGION="$region" AWS_DEFAULT_REGION="$region" \
      AWS_EC2_METADATA_DISABLED=true AIOPS_AWS_LEVEL=full "$@"
  }
  method='import boto3; c = boto3.session.Session().get_credentials(); print(c.method if c else "none")'
  found="$(job_env "$AIOPS_SIM_VENV/bin/python" -I -c "$method" 2>&1)" || fail "cannot run the sim venv's boto3: $found"
  [ "$found" = none ] || fail "code in a Kiro job finds AWS credentials ($found): AWS_EC2_METADATA_DISABLED is not honoured"
  found="$(env -i HOME="$HOME" AWS_REGION="$region" "$AIOPS_SIM_VENV/bin/python" -I -c "$method" 2>&1)" || true
  [ "$found" = iam-role ] || fail "the sim venv's boto3 does not find the instance role through the metadata service ($found)"
  found="$(job_env aws sts get-caller-identity --query Arn --output text 2>&1)" \
    || fail "ops/aiops/bin/aws does not reach the instance role in a job's environment: $found"
  [ "$found" = "$arn" ] || fail "ops/aiops/bin/aws answers as $found, not $arn"
  # The whole route, end to end, from the main checkout (sim reads infra/config/ from its folder): a study that does
  # not exist has no execution, and the CLI says so after reading the stacks, the executions and the bucket.
  if [ "$sim_runs" = 1 ]; then
    found="$(cd "$AIOPS_REPO" && job_env sim --stage dev study status preflight-probe 2>&1)" \
      || fail "ops/aiops/bin/sim does not run the study CLI through the instance role: $found"
    case "$found" in *"study preflight-probe: no execution"*) ;;
      *) fail "ops/aiops/bin/sim gave an unexpected answer: $found";; esac
  fi
  found="$(cd "$AIOPS_REPO" && job_env AIOPS_AWS_LEVEL=read sim --stage dev study status preflight-probe 2>&1)" && rc=0 || rc=$?
  [ "$rc" -eq 2 ] && [[ "$found" == *"aiops guard blocked this call: sim: only the agents with full AWS"* ]] \
    || fail "ops/aiops/bin/sim did not refuse a job without full AWS (exit $rc): $found"
  found="$(cd "$AIOPS_REPO" && job_env "$AIOPS_SIM_VENV/bin/python" -I -c 'import subprocess, sys
sys.exit(subprocess.run(["sim", "--stage", "dev", "study", "status", "preflight-probe"]).returncode)' 2>&1)" \
    && rc=0 || rc=$?
  [ "$rc" -eq 2 ] && [[ "$found" == *"called from code: python"* ]] \
    || fail "ops/aiops/bin/sim did not refuse a call from code (exit $rc): $found"
  note "AWS for Kiro agents as $arn in $region; code in a job finds no credentials; aws and sim reach the role"
fi

# 2. Ahmad has applied the rule change the loop needs (ops/aiops/PROPOSED-RULES.md). Until then AGENTS.md says Kiro
#    writes no specs and builds no modules, and the agents would run under contradictory rules.
grep -qE '^(> ?)?### The AIOps loop on the agent host' "$AIOPS_REPO/AGENTS.md" \
  || fail "AGENTS.md has no \"### The AIOps loop on the agent host\" section: Ahmad applies ops/aiops/PROPOSED-RULES.md first"

# 3. Tools and sign-ins.
for t in git gh docker python3 flock systemd-run journalctl node claude kiro-cli; do
  command -v "$t" >/dev/null && continue
  [ -z "${INVOCATION_ID:-}" ] \
    || fail "$t is not on the timer's PATH ($PATH): run bash ops/aiops/bootstrap.sh again from a shell that finds it"
  fail "$t is not installed (see ops/aiops/README.md, One-time setup)"
done
docker info >/dev/null 2>&1 || fail "docker is not running, or $USER is not in the docker group"
AIOPS_BATCH=preflight bash "$AIOPS_DIR/bin/docker" version >/dev/null 2>&1 \
  || fail "ops/aiops/bin/docker finds no Docker: a Kiro job would have none (see its DOCKERS line)"
gh auth status >/dev/null 2>&1 || fail "gh is not signed in (gh auth login, as the bot account)"
gh_user="$(gh api user --jq .login 2>/dev/null || true)"
[ "$gh_user" != "$AIOPS_OWNER" ] || fail "gh is signed in as $AIOPS_OWNER: the loop must use its own account, or its comments would count as decisions and it could merge"
[ -n "$gh_user" ] || fail "cannot read the gh login"
[ -n "$(git -C "$AIOPS_REPO" config user.email || true)" ] || fail "git has no user.email (run bootstrap.sh again after gh auth login)"
[ "$(git -C "$AIOPS_REPO" config core.hooksPath || true)" = /dev/null ] || fail "core.hooksPath is not /dev/null (bootstrap.sh)"
git -C "$AIOPS_REPO" ls-remote -q --heads origin >/dev/null 2>&1 || fail "cannot reach origin (gh auth setup-git, as the bot account)"
cv="$(claude --version 2>/dev/null | grep -Eo '[0-9]+\.[0-9]+\.[0-9]+' | head -n1)"
[ -n "$cv" ] || fail "cannot read claude --version"
aiops_version_ge "$cv" "$AIOPS_CLAUDE_MIN_VERSION" || fail "Claude Code $cv is older than $AIOPS_CLAUDE_MIN_VERSION (Fable 5.2)"
claude auth status --text >/dev/null 2>&1 || fail "Claude Code is not signed in (claude auth login, or CLAUDE_CODE_OAUTH_TOKEN)"
[ -z "${ANTHROPIC_API_KEY:-}" ] || note "WARNING: ANTHROPIC_API_KEY is set; Claude Code bills the API, not the subscription"
kiro-cli whoami >/dev/null 2>&1 || fail "Kiro is not signed in (kiro-cli login --use-device-flow)"
aiops_kiro_model_available || fail "Kiro does not list $AIOPS_KIRO_MODEL for this account (Fable 5.2 is for Kiro Enterprise orgs whose admin approved it); the cycle will not run on another model"

# 4. Configuration: every Kiro agent on the configured model, the guards in place, and they work.
python3 "$AIOPS_DIR/check_config.py" || fail "configuration check (ops/aiops/check_config.py)"
python3 "$AIOPS_DIR/test_guard.py" >/dev/null || fail "guard self-test (python3 ops/aiops/test_guard.py)"
bash "$AIOPS_DIR/test_aws_route.sh" >/dev/null || fail "AWS route self-test (bash ops/aiops/test_aws_route.sh)"
bash "$AIOPS_DIR/test_evidence.sh" >/dev/null || fail "evidence self-test (bash ops/aiops/test_evidence.sh)"
bash "$AIOPS_DIR/test_docker.sh" >/dev/null || fail "docker stand-in self-test (bash ops/aiops/test_docker.sh)"
for agent in "$AIOPS_REPO"/.kiro/agents/*.json; do
  kiro-cli agent validate --path "$agent" >/dev/null 2>&1 || fail "kiro-cli agent validate --path $agent"
done

note "Claude Code $cv on $AIOPS_CLAUDE_MODEL; Kiro on $AIOPS_KIRO_MODEL at effort $AIOPS_KIRO_EFFORT; gh as ${gh_user:-?}"
echo "preflight: ok"
