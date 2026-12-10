#!/usr/bin/env bash
# Self-test for aiops_unit_path (ops/aiops/lib.sh), the PATH bootstrap.sh writes into the systemd units:
# bash ops/aiops/test_unit_path.sh. Builds a fake home with nvm's node, claude and kiro-cli; run it on Linux.
set -u
repo="$(CDPATH= cd "$(dirname "$0")/../.." && pwd)"
fn="$(sed -n '/^aiops_unit_path() {/,/^}/p' "$repo/ops/aiops/lib.sh")"
pass=0 failed=0
ok() { if eval "$2"; then pass=$((pass + 1)); else failed=$((failed + 1)); echo "FAIL $1"; fi; }

home="$(mktemp -d)"
mkdir -p "$home/.nvm/versions/node/v24.11.1/bin" "$home/.local/bin"
for t in node npm npx; do printf '#!/bin/sh\n' > "$home/.nvm/versions/node/v24.11.1/bin/$t"; chmod +x "$home/.nvm/versions/node/v24.11.1/bin/$t"; done
for t in claude kiro-cli; do printf '#!/bin/sh\n' > "$home/.local/bin/$t"; chmod +x "$home/.local/bin/$t"; done

# 1. An interactive-like PATH with nvm first: node's folder leads, ~/.local/bin and the defaults follow, no repeats.
out="$(HOME="$home" PATH="$home/.nvm/versions/node/v24.11.1/bin:$home/.local/bin:/usr/local/bin:/usr/bin:/bin" bash -c "$fn"$'\n'"aiops_unit_path")"
echo "unit PATH: $out"
ok "nvm node folder comes first" '[ "${out%%:*}" = "$home/.nvm/versions/node/v24.11.1/bin" ]'
ok "~/.local/bin is in" 'case ":$out:" in *":$home/.local/bin:"*) true;; *) false;; esac'
ok "/usr/bin and /bin are in" 'case ":$out:" in *":/usr/bin:"*":/bin:"*) true;; *) false;; esac'
ok "no folder twice" '[ "$(echo "$out" | tr ":" "\n" | sort | uniq -d)" = "" ]'

# 2. Under that PATH, a non-interactive shell finds node, claude and kiro-cli (what preflight does under the timer).
ok "node, claude and kiro-cli found under the unit PATH" \
  'env -i HOME="$home" PATH="$out" bash -c "command -v node && command -v claude && command -v kiro-cli" >/dev/null'

# 3. The old fixed PATH misses nvm's node: the bug this fixes.
ok "the old fixed PATH misses nvm's node" \
  '[ "$(env -i HOME="$home" PATH="$home/.local/bin:/usr/local/bin:/usr/bin:/bin" bash -c "command -v node")" != "$home/.nvm/versions/node/v24.11.1/bin/node" ]'
ok "the unit PATH finds nvm's node" \
  '[ "$(env -i HOME="$home" PATH="$out" bash -c "command -v node")" = "$home/.nvm/versions/node/v24.11.1/bin/node" ]'

# 4. A folder name a unit file cannot hold is refused.
mkdir -p "$home/odd dir"; printf '#!/bin/sh\n' > "$home/odd dir/node"; chmod +x "$home/odd dir/node"
ok "a folder with a space is refused" \
  '! HOME="$home" PATH="$home/odd dir:/usr/bin:/bin" bash -c "$fn"$'"'"'\n'"'"'"aiops_unit_path" >/dev/null 2>&1'

# 5. The rendered cycle unit carries the PATH and the repo, and no placeholder is left.
rendered="$(sed -e "s#@REPO@#/home/ubuntu/sumo-sim-kit#g" -e "s#@PATH@#$out#g" "$repo/ops/aiops/systemd/aiops-cycle.service")"
ok "the unit has the PATH line" 'echo "$rendered" | grep -qx "Environment=PATH=$out"'
ok "no placeholder left" '! echo "$rendered" | grep -q "@[A-Z]*@"'
if command -v systemd-analyze >/dev/null; then
  f="$(mktemp -d)/aiops-cycle.service"; echo "$rendered" > "$f"
  echo "systemd-analyze verify (warnings about the missing repo path are expected):"
  systemd-analyze verify "$f" 2>&1 | grep -iv "No such file\|not executable\|Failed to prepare\|OnFailure\|aiops-failure" | head -5
fi

rm -rf "$home"
echo "unit PATH test: $pass passed, $failed failed"
[ "$failed" -eq 0 ]
