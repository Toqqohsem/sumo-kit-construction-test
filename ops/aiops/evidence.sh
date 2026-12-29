#!/usr/bin/env bash
# Records verification evidence by running the command itself, so no agent writes or copies output by hand.
#
#   bash ops/aiops/evidence.sh run docs/60-evidence/<file>.md -c '<command>'
#       Runs the command with bash from the worktree's root and appends one entry to the file: the command, its exit
#       code, the time, the commit, a fingerprint of the code, and the output (whole when short, else its last lines).
#       The full log stays on this host, in ~/.aiops/evidence/<worktree>/<file>/, and the entry holds its SHA-256.
#       Prints the entry and exits with the command's own exit code. Exit 64: refused, and nothing ran. A run that is
#       killed or interrupted gets no entry, but its record stays, and check lists it.
#   bash ops/aiops/evidence.sh check <path to the file>
#       Compares every entry with its record and changes nothing. Exit 1 if an entry was edited, or has no record and is
#       in no commit. It also says what each entry ran on: `code as now`, `other code`, or `image not built on this
#       code`; `kiro-runs/ not compared` (or `docs/`) after it means that the command names that folder, which the
#       fingerprint leaves out. jobs.sh commit runs it on every evidence file a commit changes.
#
# The command must follow `-c` as one argument: guard.py reads what follows a shell's -c, so the agent's guard hook
# checks the command as if the agent had typed it, and it refuses a call with no -c that it can read (test_guard.py,
# "evidence.sh"). This script then asks guard.py again, at the job's AWS level, for a call the hook did not see through.
# A pipeline's exit code is that of the last part that failed (pipefail), so `pytest | tail` cannot hide a failure. A
# part that stops reading early (`| head`, `| grep -q`) makes the one before it fail with 141. The command reads no
# standard input.
set -uo pipefail
here="$(CDPATH= cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
refuse() { echo "evidence: refused: $*" >&2; exit 64; }
py() { python3 -I "$here/evidence.py" "$@"; }

case "${1:-}" in
  check)
    [ $# -eq 2 ] || refuse "usage: evidence.sh check <path to the file>"
    py check "$2"
    exit $?;;
  run) ;;
  *) refuse "usage: evidence.sh run docs/60-evidence/<file>.md -c '<command>' | evidence.sh check <path>";;
esac

[ $# -eq 4 ] && [ "$3" = -c ] || refuse "usage: evidence.sh run docs/60-evidence/<file>.md -c '<command>'"
[[ "$2" =~ ^docs/60-evidence/[A-Za-z0-9][A-Za-z0-9._-]*\.md$ ]] || refuse "the file must be docs/60-evidence/<file>.md: $2"
[[ "$4" =~ [^[:space:]] ]] || refuse "an empty command"
# guard.py takes a word that starts with - or + after a shell's -c for one of its options, and would not read it.
[[ "$4" != [-+]* ]] || refuse "a command cannot start with - or +"
# The entry holds the command, so a search of its own file would find itself there.
[[ "$4" != *"$2"* ]] || refuse "the command names the evidence file it would be recorded in; run it without this script"
# A reviewer changes no file: a job that did would be marked `modified`, and the ticket's work discarded.
[ "${AIOPS_AGENT:-}" != kiro-reviewer ] || refuse "a review job changes no file; use evidence.sh check"

py payload "$4" | python3 -I "$here/guard.py" --aws="${AIOPS_AWS_LEVEL:-none}" || refuse "guard.py did not pass the command"

root="$(git rev-parse --show-toplevel)" || refuse "not in a git worktree"
cd "$root" || refuse "cannot enter $root"
log="$(py begin "$root" "$2" "$4")" || refuse "cannot record the run"
SECONDS=0
stopped=""
trap 'stopped=1' INT   # how systemd stops a job. A command may catch it and exit 0: a run cut short is not a pass
bash -o pipefail -c "$4" < /dev/null > "$log" 2>&1
rc=$?
[ -z "$stopped" ] || { echo "evidence: interrupted before the command finished; no entry written" >&2; exit 130; }
py end "$root" "$2" "$log" "$rc" "$SECONDS" \
  || { echo "evidence: the command ran (exit $rc) but was not recorded" >&2; exit 70; }
exit "$rc"
