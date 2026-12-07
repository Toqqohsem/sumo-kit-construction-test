#!/usr/bin/env bash
# AHMAD ONLY. Agents never run this script: it calls AWS (CLAUDE.md, AGENTS §1).
# M4 post-merge step 2 (OQ-4): put M2's golden network and the golden worlds into the stage bucket, at
#   inputs/net/golden/v1/, worlds/golden-w1/ and worlds/golden-w1-overload/; and, since M5b (post-merge step 1),
#   worlds/golden-w2-dry/ and worlds/golden-w2-storm/. Keys already there with the same bytes are skipped, so
#   running it again after M5b uploads only the w2 worlds.
# Inputs are immutable once versioned (AGENTS §8): a key that already holds the same bytes is left alone, so a
# run that broke off part-way can be run again; a key that holds other bytes stops the script before any upload.
# Usage: AWS_REGION=<stage region> infra/scripts/upload-golden-inputs.sh <stage>
# Needs bash, the AWS CLI v2 and openssl (Linux, macOS or Git Bash).
set -euo pipefail
stage="${1:?usage: upload-golden-inputs.sh <stage>}"
root="$(git rev-parse --show-toplevel)"
bucket="$(aws cloudformation describe-stacks --stack-name "sumo-sim-${stage}-data" \
  --query "Stacks[0].Outputs[?OutputKey=='BucketName'].OutputValue" --output text)"
[ -n "$bucket" ] && [ "$bucket" != "None" ] || { echo "no BucketName output on sumo-sim-${stage}-data" >&2; exit 1; }

work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
bash "$root/sim/tools/golden_store.sh" "$work/store" >/dev/null

cd "$work/store"
keys=$(find inputs worlds -type f | sort)
todo=()
for key in $keys; do
  # A single-part upload's ETag is the MD5 of its bytes; these files are far below the multipart size.
  etag="$(aws s3api head-object --bucket "$bucket" --key "$key" --query ETag --output text 2>/dev/null || true)"
  if [ -z "$etag" ] || [ "$etag" = "None" ]; then
    todo+=("$key")
  elif [ "$(tr -d '"' <<<"$etag")" = "$(openssl md5 -r "$key" | cut -d' ' -f1)" ]; then
    echo "already there, same bytes: s3://$bucket/$key"
  else
    echo "refusing: s3://$bucket/$key already holds other bytes (inputs are immutable once versioned)" >&2
    exit 1
  fi
done
for key in ${todo[@]+"${todo[@]}"}; do  # an empty array is safe under set -u in bash 3.2 too
  aws s3api put-object --bucket "$bucket" --key "$key" --body "$key" --if-none-match '*' >/dev/null
  echo "uploaded s3://$bucket/$key"
done
