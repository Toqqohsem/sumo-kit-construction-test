#!/usr/bin/env bash
# Run CI's host-side simkit steps in python:3.12-slim (same digest as the image base), for hosts
# whose own Python is not 3.12. Usage: bash sim/tools/host_checks.sh [pytest args...]
# With no arguments it runs exactly CI's three steps: install, ruff, pytest -m "not golden".
set -euo pipefail
export MSYS_NO_PATHCONV=1
root="$(cd "$(dirname "$0")/../.." && pwd)"
hostpath() { if command -v cygpath >/dev/null 2>&1; then cygpath -w "$1"; else printf '%s' "$1"; fi; }
base="$(sed -n 's/^FROM --platform=linux\/amd64 \(python:[^ ]*\).*/\1/p' "$root/sim/Dockerfile")"
args=("$@")
[ ${#args[@]} -eq 0 ] && args=(sim/tests -m "not golden")
# A named volume keeps pip's download cache between runs (local runs only; CI has its own cache).
docker run --rm --platform linux/amd64 -v simkit-pip-cache:/root/.cache/pip -v "$(hostpath "$root"):/w" -w /w "$base" \
  sh -c 'pip install -q --root-user-action=ignore -e "sim[dev]" && ruff check sim && pytest -q "$@"' sh "${args[@]}"
