#!/usr/bin/env bash
# Self-test for aiops_aws_files (ops/aiops/lib.sh), which preflight.sh and bootstrap.sh use to refuse AWS files in
# ~/.aws: bash ops/aiops/test_aws_files.sh. Each case builds a sample home folder; nothing touches the real ~/.aws.
# Run it on Linux: Git Bash on Windows copies instead of linking, so the two symlink cases fail there.
set -u
repo="$(CDPATH= cd "$(dirname "$0")/../.." && pwd)"
fn="$(sed -n '/^aiops_aws_files() {/,/^}/p' "$repo/ops/aiops/lib.sh")"
pass=0 failed=0

check() {  # check <name> <want: clean|refused> <setup commands>
  local name="$1" want="$2" setup="$3" home out got
  home="$(mktemp -d)"
  ( cd "$home" && eval "$setup" )
  out="$(HOME="$home" bash -c "$fn"$'\n'"aiops_aws_files")"
  got=clean; [ -z "$out" ] || got=refused
  if [ "$got" = "$want" ]; then pass=$((pass + 1)); else failed=$((failed + 1)); echo "FAIL $name: want $want, got $got ($out)"; fi
  rm -rf "$home"
}

check "no ~/.aws" clean ":"
check "empty ~/.aws" clean "mkdir .aws"
check "the host's case: cli/cache/session.db" clean "mkdir -p .aws/cli/cache && : > .aws/cli/cache/session.db"
check "session.db with SQLite side files" clean "mkdir -p .aws/cli/cache && : > .aws/cli/cache/session.db && : > .aws/cli/cache/session.db-journal && : > .aws/cli/cache/session.db-wal"
check "config" refused "mkdir .aws && echo '[default]' > .aws/config"
check "credentials" refused "mkdir .aws && : > .aws/credentials"
check "assume-role cache" refused "mkdir -p .aws/cli/cache && : > .aws/cli/cache/session.db && : > .aws/cli/cache/abc123.json"
check "sso token cache" refused "mkdir -p .aws/sso/cache && : > .aws/sso/cache/token.json"
check "login cache" refused "mkdir -p .aws/login/cache && : > .aws/login/cache/x.json"
check "a symlinked ~/.aws" refused "mkdir elsewhere && ln -s elsewhere .aws"
check "a symlink inside" refused "mkdir -p .aws/cli && ln -s /tmp .aws/cli/cache"
check "a session.db look-alike elsewhere" refused "mkdir -p .aws/x && : > .aws/x/session.db"
check "~/.aws is a file" refused ": > .aws"

echo "aws files test: $pass passed, $failed failed"
[ "$failed" -eq 0 ]
