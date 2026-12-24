#!/usr/bin/env bash
# AHMAD ONLY. Agents never run this script: it calls AWS (CLAUDE.md "No AWS from this machine"; AGENTS §1).
# M3 design §9 (R8.3; D9): upload one network bundle from a local store to the stage bucket, at
#   inputs/net/<region>/<version>/
# 1. Refuses unless the bundle folder holds only regular files and folders (no symlink, no special file), the
#    bundle's net.net.xml.gz has the SHA-256 given (the one in the Kiro task's evidence), the manifest names this
#    region and version, every file the manifest lists still has its listed hash, the clipped extract matches
#    build.json, and the folder holds exactly manifest.json, the files it lists and source/region.osm.pbf: none
#    missing and no other. A rebuild that differs never reaches the bucket.
# 2. Refuses if the version's manifest.json is already in the bucket. Goes on only when head-object says 404 Not
#    Found: a 403, a network error or anything else stops it, because a denied check cannot prove the version
#    is absent. S3 answers 403, not 404, for a missing key when the caller lacks s3:ListBucket, so the role this
#    runs under needs s3:ListBucket on the bucket.
# 3. Uploads every other file, then manifest.json last, so a half-uploaded version has no manifest and M2 refuses
#    it (exit 3). Re-running after an interruption is safe: a key that already holds the same bytes is skipped, a
#    key that holds other bytes stops the script. Every put is conditional (--if-none-match '*').
# Usage: AWS_REGION=<stage region> sim/tools/upload_network.sh <stage> <store> <region> <version> <net-sha256>
# Needs bash, the AWS CLI v2, a find with -H and -quit, and sha256sum and md5sum (or shasum and openssl).
set -euo pipefail
usage="usage: upload_network.sh <stage> <store> <region> <version> <net-sha256>"
stage="${1:?$usage}"
store="${2:?$usage}"
region="${3:?$usage}"
version="${4:?$usage}"
want_net="${5:?$usage}"

die() { echo "refusing: $*" >&2; exit 1; }
sha256() { if command -v sha256sum >/dev/null 2>&1; then sha256sum "$1" | cut -d' ' -f1; else shasum -a 256 "$1" | cut -d' ' -f1; fi; }
md5() { if command -v md5sum >/dev/null 2>&1; then md5sum "$1" | cut -d' ' -f1; else openssl md5 -r "$1" | cut -d' ' -f1; fi; }
field() { sed -n "s/^ *\"$1\": *\"\([^\"]*\)\".*/\1/p" "$2" | head -n 1; }  # a top-level string field

[[ "$version" =~ ^v[1-9][0-9]*$ ]] || die "version must be v1, v2, ... (D5), not $version"
[[ "$want_net" =~ ^[0-9a-f]{64}$ ]] || die "<net-sha256> must be 64 lowercase hex characters"
prefix="inputs/net/$region/$version"
dir="$store/$prefix"
[ -f "$dir/manifest.json" ] || die "$dir/manifest.json not found"

# --- 1. the bundle is the one Kiro's evidence names, and intact
# Before anything in the folder is read: only regular files and folders. The checks below would hash through a
# symlink, and the upload would then leave it out; a FIFO would block a hash for ever. find starts from "$dir", the
# path the checks below read, with no `cd`, because under an exported CDPATH `cd` prints the folder and $(...) would
# capture it. -H follows "$dir" itself when it is a symlink and nothing inside it. -quit: no pipe, so no SIGPIPE
# under pipefail.
odd="$(find -H "$dir" ! -type f ! -type d -print -quit)"
[ -z "$odd" ] || die "${odd#"$dir"/} is a symlink or a special file; a bundle holds plain files and folders only"
[ "$(field region "$dir/manifest.json")" = "$region" ] || die "the manifest names another region"
[ "$(field version "$dir/manifest.json")" = "$version" ] || die "the manifest names another version"
net_file="$(field net_file "$dir/manifest.json")"
[ "$net_file" = "net.net.xml.gz" ] || die "manifest net_file is '$net_file', expected net.net.xml.gz"
got_net="$(sha256 "$dir/$net_file")"
[ "$got_net" = "$want_net" ] || die "$net_file has sha256 $got_net, not the $want_net given"
expected=("manifest.json")
while read -r rel hash; do
  [ -f "$dir/$rel" ] || die "the manifest lists $rel, which is not in $dir"
  [ "$(sha256 "$dir/$rel")" = "$hash" ] || die "$rel does not match its manifest hash"
  expected+=("$rel")
done < <(sed -n 's/^ *"\([^"]*\)": *"\([0-9a-f]\{64\}\)",\{0,1\} *$/\1 \2/p' "$dir/manifest.json")
[ "${#expected[@]}" -ge 2 ] || die "no file hashes found in the manifest"
source_rel="source/region.osm.pbf"
source_hash="$(sed -n '/"source_extract"/,/}/s/.*"sha256": *"\([0-9a-f]\{64\}\)".*/\1/p' "$dir/build.json" | head -n 1)"
[ -n "$source_hash" ] || die "build.json records no source_extract sha256"
[ -f "$dir/$source_rel" ] && [ "$(sha256 "$dir/$source_rel")" = "$source_hash" ] \
  || die "$source_rel is missing or does not match build.json"
expected+=("$source_rel")
cd "$dir"
files=$(find . -type f | sed 's|^\./||' | LC_ALL=C sort)
found=0
for rel in $files; do
  known=no
  for e in "${expected[@]}"; do [ "$rel" = "$e" ] && known=yes; done
  [ "$known" = yes ] || die "$rel is in the bundle folder but neither the manifest nor build.json lists it"
  found=$((found + 1))
done
# Every word of $files is an expected name, so the same number means none is missing and the upload leaves none out, but
# only for names with no whitespace or glob character, as the build writes. Header point 1 has this limit and line 57's.
[ "$found" -eq "${#expected[@]}" ] \
  || die "the folder holds $found files, but manifest.json, the files it lists and $source_rel make ${#expected[@]}"

bucket="$(aws cloudformation describe-stacks --stack-name "sumo-sim-${stage}-data" \
  --query "Stacks[0].Outputs[?OutputKey=='BucketName'].OutputValue" --output text)"
[ -n "$bucket" ] && [ "$bucket" != "None" ] || die "no BucketName output on sumo-sim-${stage}-data"

# --- 2. the version must not exist; only a 404 proves that
set +e
head_err="$(aws s3api head-object --bucket "$bucket" --key "$prefix/manifest.json" 2>&1 >/dev/null)"
head_rc=$?
set -e
if [ "$head_rc" -eq 0 ]; then
  die "s3://$bucket/$prefix/manifest.json exists: versions are never overwritten (R5.4); build the next version"
elif ! grep -qE '\(404\)|Not Found' <<<"$head_err"; then
  die "cannot prove s3://$bucket/$prefix/ is absent (head-object: ${head_err:-exit $head_rc})"
fi

# --- 3. every other file, then the manifest
for rel in $files; do
  [ "$rel" = manifest.json ] && continue
  key="$prefix/$rel"
  set +e
  etag="$(aws s3api head-object --bucket "$bucket" --key "$key" --query ETag --output text 2>/dev/null)"
  rc=$?
  set -e
  if [ "$rc" -eq 0 ] && [ -n "$etag" ] && [ "$etag" != "None" ]; then
    # A single-part upload's ETag is the MD5 of its bytes; put-object always uploads in one part.
    [ "$(tr -d '"' <<<"$etag")" = "$(md5 "$rel")" ] || die "s3://$bucket/$key already holds other bytes"
    echo "already there, same bytes: s3://$bucket/$key"
    continue
  fi
  aws s3api put-object --bucket "$bucket" --key "$key" --body "$rel" --if-none-match '*' >/dev/null
  echo "uploaded s3://$bucket/$key"
done
aws s3api put-object --bucket "$bucket" --key "$prefix/manifest.json" --body manifest.json --if-none-match '*' >/dev/null
echo "uploaded s3://$bucket/$prefix/manifest.json (last)"
