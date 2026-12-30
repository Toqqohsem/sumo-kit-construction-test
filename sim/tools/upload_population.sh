#!/usr/bin/env bash
# AHMAD ONLY. Agents never run this script: it calls AWS (CLAUDE.md "No AWS from this machine"; AGENTS §1).
# M5a design §9 (R4.5; D13, D14): upload one population bundle from a local store to the stage bucket, at
#   inputs/population/<region>/<version>/
# The bundle folder, <store>/inputs/population/<region>/<version>, is resolved once, by one `cd -P` with CDPATH
# emptied, before any file in it is read; every check and every upload below reads that one folder.
# 1. Refuses a version not of D13's form: <3 letters>-<4-digit year>-v<N>, N from 1 with no leading zero.
# 2. Refuses unless the bundle's manifest.json has the SHA-256 given: the one in the Kiro task's evidence (D14). A
#    rebuild that differs never reaches the bucket.
# 3. Reads only the manifest's top-level "sha256" object (never row_hashes, code_sha256 or polygons) and refuses
#    unless every file it lists is present with that hash.
# 4. Refuses any file in the bundle folder that the manifest does not list, apart from manifest.json.
# 5. Finds the bucket from the BucketName output of the sumo-sim-<stage>-data stack.
# 6. Refuses if the version's manifest.json is already in the bucket. Goes on only when head-object says 404 Not
#    Found: a 403, a network error or anything else stops it, because a denied check cannot prove the version is
#    absent. S3 answers 403, not 404, for a missing key when the caller lacks s3:ListBucket, so the role this runs
#    under needs s3:ListBucket on the bucket.
# 7. Uploads every other file: a key that already holds the same bytes is skipped (a single-part upload's ETag is
#    its MD5), a key that holds other bytes stops the script, and every put is conditional (--if-none-match '*').
# 8. Uploads manifest.json last, so a half-uploaded version has no manifest.
# Usage: AWS_REGION=<stage region> sim/tools/upload_population.sh <stage> <store> <region> <version> <manifest-sha256>
# Needs bash (3.2 or later), the AWS CLI v2, and sha256sum and md5sum (or shasum and openssl).
set -euo pipefail
usage="usage: upload_population.sh <stage> <store> <region> <version> <manifest-sha256>"
stage="${1:?$usage}"
store="${2:?$usage}"
region="${3:?$usage}"
version="${4:?$usage}"
want_manifest="${5:?$usage}"

die() { echo "refusing: $*" >&2; exit 1; }
sha256() { if command -v sha256sum >/dev/null 2>&1; then sha256sum "$1" | cut -d' ' -f1; else shasum -a 256 "$1" | cut -d' ' -f1; fi; }
md5() { if command -v md5sum >/dev/null 2>&1; then md5sum "$1" | cut -d' ' -f1; else openssl md5 -r "$1" | cut -d' ' -f1; fi; }
field() { sed -n "s/^  \"$1\": *\"\([^\"]*\)\".*/\1/p" "$2" | head -n 1; }  # a top-level string field

# --- 1. the version's form
[[ "$version" =~ ^[a-z]{3}-[0-9]{4}-v[1-9][0-9]*$ ]] \
  || die "version must be <3 letters>-<4-digit year>-v<N> with N from 1 (D13), not '$version'"
[[ "$region" =~ ^[a-z0-9][a-z0-9-]*$ ]] || die "region must be lowercase letters, digits and hyphens, not '$region'"
[[ "$want_manifest" =~ ^[0-9a-f]{64}$ ]] || die "<manifest-sha256> must be 64 lowercase hex characters"
prefix="inputs/population/$region/$version"
dir="$store/$prefix"
# The bundle folder, resolved once, before any file in it is read: every check and every upload below reads this one
# folder, by names relative to it. CDPATH= (for this one command) so that cd cannot go to a folder of the same
# relative name under an exported CDPATH, nor print it; -P so that the kernel resolves the path, `..` and symlinks
# included, and not bash from the text of the path or of $PWD. No --, on purpose: a <store> that starts with - was
# refused before this line existed (sha256sum took it for an option), and with -- it would start to pass; cd refuses
# it here. There is no other cd, and nothing below reads "$dir/...": $dir is for messages only.
CDPATH= cd -P "$dir" 2>/dev/null && [ -f manifest.json ] || die "$dir/manifest.json not found"

# --- 2. the manifest is the one Kiro's evidence names
got_manifest="$(sha256 manifest.json)"
[ "$got_manifest" = "$want_manifest" ] || die "manifest.json has sha256 $got_manifest, not the $want_manifest given"
[ "$(field region manifest.json)" = "$region" ] || die "the manifest names another region"
[ "$(field version manifest.json)" = "$version" ] || die "the manifest names another version"

# --- 3. every file the top-level "sha256" object lists, present with its hash
expected=("manifest.json")
while read -r rel hash; do
  case "$rel" in /*|*..*) die "the manifest lists '$rel', which is not a plain relative path" ;; esac
  # ./ before the name, so that a listed name starting with - is never an option to sha256sum or shasum here.
  [ -f "./$rel" ] || die "the manifest lists $rel, which is not in $dir"
  [ "$(sha256 "./$rel")" = "$hash" ] || die "$rel does not match its manifest hash"
  expected+=("$rel")
done < <(sed -n '/^  "sha256": {$/,/^  }/p' manifest.json \
         | sed -n 's/^    "\([^"]*\)": "\([0-9a-f]\{64\}\)",\{0,1\}$/\1 \2/p')
[ "${#expected[@]}" -ge 2 ] || die "the manifest's sha256 object lists no files"

# --- 4. nothing else in the folder: only regular files and folders, exactly the listed files
odd="$(find . ! -type f ! -type d -print -quit)"  # -quit: no pipe, so no SIGPIPE under pipefail
[ -z "$odd" ] || die "${odd#./} is not a regular file (a symlink or a special file); a bundle holds plain files only"
files=()
while IFS= read -r rel; do files+=("$rel"); done < <(find . -type f | sed 's|^\./||' | LC_ALL=C sort)
for rel in "${files[@]}"; do
  known=no
  for e in "${expected[@]}"; do [ "$rel" = "$e" ] && known=yes; done
  [ "$known" = yes ] || die "$rel is in the bundle folder but the manifest does not list it"
done
[ "${#files[@]}" -eq "${#expected[@]}" ] || die "the folder holds ${#files[@]} files, the manifest lists ${#expected[@]}"

# --- 5. the bucket
bucket="$(aws cloudformation describe-stacks --stack-name "sumo-sim-${stage}-data" \
  --query "Stacks[0].Outputs[?OutputKey=='BucketName'].OutputValue" --output text)"
[ -n "$bucket" ] && [ "$bucket" != "None" ] || die "no BucketName output on sumo-sim-${stage}-data"

# --- 6. the version must not exist; only a 404 proves that
set +e
head_err="$(aws s3api head-object --bucket "$bucket" --key "$prefix/manifest.json" 2>&1 >/dev/null)"
head_rc=$?
set -e
if [ "$head_rc" -eq 0 ]; then
  die "s3://$bucket/$prefix/manifest.json exists: versions are never overwritten (R4.3); build the next version"
elif ! grep -qE '\(404\)|Not Found' <<<"$head_err"; then
  die "cannot prove s3://$bucket/$prefix/ is absent (head-object: ${head_err:-exit $head_rc})"
fi

# --- 7. every other file
for rel in "${files[@]}"; do
  [ "$rel" = manifest.json ] && continue
  key="$prefix/$rel"
  set +e
  etag="$(aws s3api head-object --bucket "$bucket" --key "$key" --query ETag --output text 2>/dev/null)"
  rc=$?
  set -e
  if [ "$rc" -eq 0 ] && [ -n "$etag" ] && [ "$etag" != "None" ]; then
    [ "$(tr -d '"' <<<"$etag")" = "$(md5 "$rel")" ] || die "s3://$bucket/$key already holds other bytes"
    echo "already there, same bytes: s3://$bucket/$key"
    continue
  fi
  aws s3api put-object --bucket "$bucket" --key "$key" --body "$rel" --if-none-match '*' >/dev/null
  echo "uploaded s3://$bucket/$key"
done

# --- 8. the manifest, last
aws s3api put-object --bucket "$bucket" --key "$prefix/manifest.json" --body manifest.json --if-none-match '*' >/dev/null
echo "uploaded s3://$bucket/$prefix/manifest.json (last)"
