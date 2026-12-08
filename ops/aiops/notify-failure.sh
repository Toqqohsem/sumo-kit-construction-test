#!/usr/bin/env bash
# Run by aiops-failure.service when a cycle fails: comments on the digest issue, so a stopped loop is never silent.
# Posts the unit's last journal lines, with anything that looks like a token masked.
set -uo pipefail
. "$(dirname "$0")/lib.sh"

digest="$(gh issue list --repo "$AIOPS_REPO_SLUG" --label aiops:digest --state open --json number --jq '.[0].number' 2>/dev/null)"
[ -n "$digest" ] || exit 0
tail="$(journalctl --user -u aiops-cycle.service -n 25 --no-pager -o cat 2>/dev/null \
  | sed -E 's/(sk-[A-Za-z0-9_-]{8})[A-Za-z0-9_-]+/\1…/g; s/(gh[pousr]_[A-Za-z0-9]{4})[A-Za-z0-9]+/\1…/g; s/(ksk_[A-Za-z0-9]{4})[A-Za-z0-9]+/\1…/g')"
body="$(printf 'An AIOps cycle failed at %s. The timer tries again in 2 h; each cycle fails the same way until the cause is fixed on the host.\n\n```\n%s\n```\n' \
  "$(date -u '+%Y-%m-%d %H:%M UTC')" "$tail")"
printf '%s' "$body" | gh issue comment "$digest" --repo "$AIOPS_REPO_SLUG" --body-file - >/dev/null
