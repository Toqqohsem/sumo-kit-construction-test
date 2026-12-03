#!/usr/bin/env bash
# Probe one base-image candidate for the simulation image (M2 task 1, design §2).
# Usage: bash sim/tools/probe_image.sh a|b
# Builds the candidate, runs probe_inside.sh in it under --network none, compares the
# outputs with pyarrow in a separate python:3.12 container, and prints the compressed size.
# Reused by the weekly SUMO-bump task.
set -euo pipefail
export MSYS_NO_PATHCONV=1   # Git Bash on Windows: do not rewrite container paths

cand="${1:?usage: probe_image.sh a|b}"
here="$(cd "$(dirname "$0")" && pwd)"
img="simkit-probe:$cand"
out="$(mktemp -d)"

hostpath() { if command -v cygpath >/dev/null 2>&1; then cygpath -w "$1"; else printf '%s' "$1"; fi; }

# The comparison container uses the same pinned Python base as candidate B.
py_base="$(sed -n 's/^FROM --platform=linux\/amd64 \(python:[^ ]*\).*/\1/p' "$here/candidates/b/Dockerfile")"

echo "== candidate $cand"
docker build -q -t "$img" "$(hostpath "$here/candidates/$cand")" >/dev/null
docker run --rm --network none \
  -v "$(hostpath "$out"):/out" -v "$(hostpath "$here"):/t:ro" \
  "$img" sh /t/probe_inside.sh

docker run --rm \
  -v "$(hostpath "$out"):/out:ro" -v "$(hostpath "$here"):/t:ro" \
  "$py_base" sh -c 'pip install -q --disable-pip-version-check pyarrow >/dev/null 2>&1 && python /t/probe_compare.py /out'

echo "compressed_size_bytes: $(docker save "$img" | gzip -c | wc -c)"
