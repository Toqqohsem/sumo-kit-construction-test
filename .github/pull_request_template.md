## Module
<!-- e.g. M2 Simulation container. One module per PR. -->

## Type
- [ ] Spec (stages 30 and 40): only `.kiro/specs/<module>/`
- [ ] Build (stages 50 and 60)
- [ ] Kiro worker task: only `kiro-runs/<issue-number>/` and `docs/60-evidence/kiro-<issue-number>.md`

## Pre-PR review
<!-- Spec and build PRs: what the Claude reviewers and checks covered, what they found, and what was fixed. Kiro worker task PRs: leave empty; Claude Code reviews them in a PR comment. -->

## SUMO options added, removed or changed
<!-- One line each, or "none". -->

## Definition of done (build PRs)
- [ ] Every task in `tasks.md` done, each verification output in `docs/60-evidence/<module>.md`
- [ ] Deviations from the plan, with reasons, in `docs/50-implementations/<module>.md`
- [ ] CI green, nothing weakened
- [ ] No hard-coded Region, account or ARN

## Proposed changes to the full spec or rules
<!-- Agents never edit docs/20-specs/, AGENTS.md, .kiro/steering/ or .github/ directly. List proposals here, or "none". -->
