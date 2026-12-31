# Brief template (Claude Code fills it; Kiro's orchestrator reads it on stdin)

Copy the block below into `~/.aiops/briefs/<ticket>-r<round>.md` and fill every bracket. A brief must stand alone: Kiro sees nothing else from the ticket.

Before you save it, read it once as someone who must obey every line:
- **Facts.** You opened every line you cite. A statement you did not check is marked "(not checked)": what a brief states as fact ends up in the code and the reports.
- **Criteria.** All of them can be met at once, with the files the brief lets Kiro change.
- **Findings from an earlier round** are quoted in full, with everything the ticket they point to says about them.

Kiro checks the brief before it builds, and stops with `BLOCKED` if a fault changes what is asked. It goes on, and lists the fault, when every way to read it asks for the same work.

Other jobs may run beside this one (`RULES.md`, "Other jobs run at the same time"), so give scratch files a folder of the ticket's own, `/tmp/aiops-<ticket>-<what>/`. The largest `--memory` in the brief is what the job reserves on the host: name no larger one than the work needs.

```
# Ticket #[n]: [title] (round [k])

Kind: [spec | build | fix | worker | verify batch]   Module: [m4b-world-layer]   Batch: aiops/[batch; for a fix in a workspace: t<ticket>, which lands in fixes-<yyyymmdd>]
Worktree: [path], on branch aiops/[batch or t<ticket>]. Work only here. Leave every change uncommitted: Claude Code commits.

## Goal
[One paragraph: what must be true when this is done.]

## Acceptance criteria (each one checkable)
- [ ] [...]

## Where to look
- Spec: [docs/20-specs/full-spec.md § ...; .kiro/specs/<module>/ R.., design §.., tasks.md task ..]
- Code it depends on: [paths of other modules' code to read, not only their specs]
- Earlier work: [tickets, PRs, docs/50 sections]

## Verification (run exactly these, through ops/aiops/evidence.sh; report each entry's number and exit code)
Evidence file: [docs/60-evidence/<module>.md for a module's build | docs/60-evidence/aiops-<ticket>.md for a fix ticket in a workspace | docs/60-evidence/aiops-<batch>.md for a hotfix, for a conflict settled in the shared worktree, and for a batch's verify job | docs/60-evidence/kiro-<ticket>.md for a worker ticket | none for a spec batch or a correction to a spec, and for a worker batch's verify job]
1. [command; every `docker run` with its memory limit straight after it: RULES.md, "Containers"; no `| head` or `| grep -q`: RULES.md, "Evidence"; a command that runs `simkit:dev` builds it first, joined with `&&`, or follows one that does]

## Findings to fix (round 2 and later; the ones that block, from Claude Code's and kiro-reviewer's reviews)
- [severity, file:line, the finding, the failure scenario]

## Small remarks on files this ticket changes anyway (settle them with the work; open no other file for them)
- [file: what, from small-remarks.md; or "none"]

## Limits
- A fix ticket in a workspace writes no docs/50: Claude Code lists it for the batch's report. Correct a sentence of a
  module's report only where this change makes it false.
- AGENTS.md and the steering files apply in full. Decide nothing that is Ahmad's: if a decision is needed, stop with
  status NEEDS-AHMAD and one question with its options.
- Never commit, push, or touch AGENTS.md, CLAUDE.md, .kiro/steering/, .kiro/agents/, .kiro/settings/, .kiro/hooks/,
  .github/, docs/20-specs/, ops/aiops/, .claude/.
- AWS only as ops/aiops/RULES.md allows (the instance role; no deploys, IAM, deletes or other projects'
  resources), and only for what this brief names. Do not invent numbers: use TODO(calibration).

End with the "=== REPORT ===" block (ops/aiops/RULES.md).
```
