#!/usr/bin/env bash
# Runs ci.yml's "CDK assertion tests and synth" step locally on Node 24, with no way to reach AWS
# (docs/60-evidence/m1-infra-baseline.md, task 15). Safe on a machine that holds AWS credentials:
#   1. a container with network but no credentials copies the repository into a Docker volume
#      (without .git, node_modules or cdk.out) and runs `npm ci`;
#   2. a container with `--network none` and no credentials runs `npm test`, `cdk synth` and the
#      stack summary. With neither credentials nor network, no AWS API can be called.
# Needs Docker. Run from anywhere in the repository: infra/scripts/ci-local.sh
set -euo pipefail

image="node:24-bookworm-slim"
volume="sumo-sim-ci-local-$$"
root="$(git rev-parse --show-toplevel)"
src="$root"
if command -v cygpath >/dev/null 2>&1; then # Git Bash on Windows
  src="$(cygpath -w "$root")"
  export MSYS_NO_PATHCONV=1
fi
trap 'docker volume rm -f "$volume" >/dev/null 2>&1 || true' EXIT

show() { printf '$ %s\n' "$*"; "$@"; }

show docker pull -q "$image"
echo "image digest: $(docker image inspect "$image" --format '{{index .RepoDigests 0}}')"

show docker run --rm -v "$src:/src:ro" -v "$volume:/w" "$image" sh -ec '
  cd /src
  tar --exclude=./.git --exclude=./infra/node_modules --exclude=./infra/cdk.out -cf - . | (cd /w && tar -xf -)
  cd /w/infra
  npm ci --no-audit --no-fund'

show docker run --rm --network none -e CDK_DISABLE_CLI_TELEMETRY=true -e NO_COLOR=1 \
  -v "$volume:/w" -w /w/infra "$image" sh -exc '
  node --version
  npm --version
  env | grep -c "^AWS_" || true
  ls -d ~/.aws || true
  npm test
  npx cdk synth --quiet -c stage=dev
  node scripts/synth-summary.js cdk.out'
