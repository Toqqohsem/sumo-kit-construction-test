#!/usr/bin/env bash
# M4 task 13: repeat design §14's local run in the simulation image and fail on any difference.
# Builds simkit:ci from the working tree (so the image has task 5's `simkit expand`), then runs
# sim/tools/check_golden_m4.py inside it with the repository read-only and no network.
# Usage: bash sim/tools/check_golden_m4.sh
set -euo pipefail
export MSYS_NO_PATHCONV=1
root="$(cd "$(dirname "$0")/../.." && pwd)"
hostpath() { if command -v cygpath >/dev/null 2>&1; then cygpath -w "$1"; else printf '%s' "$1"; fi; }
echo "$ docker build -t simkit:ci sim"
docker build -q -t simkit:ci "$(hostpath "$root/sim")"
echo "$ docker run --rm --network none -v <repo>:/w:ro simkit:ci python /w/sim/tools/check_golden_m4.py /w"
docker run --rm --network none -e SIMKIT_IMAGE_DIGEST=local-check -v "$(hostpath "$root"):/w:ro" simkit:ci \
  python /w/sim/tools/check_golden_m4.py /w
