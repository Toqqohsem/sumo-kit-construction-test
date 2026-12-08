#!/usr/bin/env bash
# Lay the golden bundles out as a local store in the bucket layout (design §4.2), for runs in the image.
# Usage: bash sim/tools/golden_store.sh <store root>
# Writes inputs/net/golden/v1/, worlds/golden-w1/, worlds/golden-w1-overload/, M5b's worlds/golden-w2-dry/ and
# worlds/golden-w2-storm/, studies/golden/variants.jsonl, and <root>/golden-variant-id (the main w1 variant, seed 1).
# Refuses to touch an existing folder unless an earlier run of this script made it.
set -euo pipefail
root="${1:?usage: golden_store.sh <store root>}"
golden="$(cd "$(dirname "$0")/../tests/golden" && pwd)"

if [ -e "$root" ]; then
  if [ ! -f "$root/.golden-store" ]; then
    echo "refusing: $root exists and was not made by golden_store.sh" >&2
    exit 1
  fi
  rm -rf "$root"
fi
mkdir -p "$root/inputs/net/golden" "$root/worlds" "$root/studies/golden"
touch "$root/.golden-store"
cp -r "$golden/net" "$root/inputs/net/golden/v1"
for w in w1 w1-overload w2-dry w2-storm; do cp -r "$golden/worlds/$w" "$root/worlds/golden-$w"; done
cp "$golden/variants.jsonl" "$root/studies/golden/variants.jsonl"
sed -n '1s/.*"variant_id": *"\([0-9a-f]\{12\}\)".*/\1/p' "$golden/variants.jsonl" > "$root/golden-variant-id"
echo "golden store at $root (main variant $(cat "$root/golden-variant-id"))"
