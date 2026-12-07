#!/usr/bin/env bash
# Run CI's "Lambda and CLI tests" step in python:3.12-slim (the sim image's base digest), for hosts whose
# own Python is not 3.12. Usage: bash lambdas/checks.sh lambdas/expand [lambdas/summary cli ...]
# Like CI, it installs simkit first (CI's earlier step), then each package with its dev extras, then pytest.
set -euo pipefail
export MSYS_NO_PATHCONV=1
root="$(cd "$(dirname "$0")/.." && pwd)"
hostpath() { if command -v cygpath >/dev/null 2>&1; then cygpath -w "$1"; else printf '%s' "$1"; fi; }
base="$(sed -n 's/^FROM --platform=linux\/amd64 \(python:[^ ]*\).*/\1/p' "$root/sim/Dockerfile")"
[ $# -gt 0 ] || { echo "usage: $0 <package dir>..." >&2; exit 2; }
# A named volume keeps pip's download cache between runs (local runs only; CI has its own cache).
docker run --rm --platform linux/amd64 -v simkit-pip-cache:/root/.cache/pip -v "$(hostpath "$root"):/w" -w /w "$base" sh -c '
  set -e
  pip install -q --root-user-action=ignore -e "sim[dev]"
  for d in "$@"; do
    echo "== $d"
    pip install -q --root-user-action=ignore -e "$d[dev]"
    pytest -q "$d"
  done' sh "$@"
