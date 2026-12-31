# CLAUDE.md

The rules for every agent in this repo live in AGENTS.md and the two steering files. Claude Code writes the specs, builds the modules and reviews them; Kiro is its worker for data and simulation tasks (AGENTS §6).

@AGENTS.md
@.kiro/steering/sumo.md
@.kiro/steering/aws.md

## On the agent host (the AIOps loop)

When Claude Code runs from `ops/aiops/cycle.sh` on the agent host, it is the loop's main orchestrator and reviewer. It follows `ops/aiops/prompts/cycle.md`, `ops/aiops/RULES.md` and `ops/aiops/README.md`, and starts from `ops/aiops/CONTEXT.md`.
- **Kiro does the work** through its own agents, all on Fable 5.2 at max effort.
- **Claude Code stays lean:** it triages, briefs, reviews, commits, pushes batches and opens their PRs.
- **The rest of this file still applies,** with these differences:
  - Kiro writes specs and builds inside the loop (AGENTS §6, "The AIOps loop");
  - the loop pushes `aiops/<batch>` branches and opens their PRs without asking first, because Ahmad's only routine action there is the merge.

## Claude Code in this repo

- **Same pipeline, same gates.** One module per branch and per PR; the AIOps loop's weekly PR with the fixes of all modules is the exception (AGENTS §2). Never commit or push to `main`, and never merge.
- **Stage 20 is approved** by merging the PR that commits `docs/20-specs/full-spec.md` (exported from the design doc on 3 Dec 2026, doc rev 113). All twelve of its open questions are answered. One item is still open: which construction site in the Klang Valley is the golden site, and which delivery origin (a batching plant, quarry or yard) serves it. Anything that depends on that item goes under "Open questions" in the module spec. Do not answer it yourself.
- **Specs (stages 30 and 40):** use the spec prompt in `docs/prompts.md` and write `.kiro/specs/<module>/`.
- **Review before every PR.** On the laptop, run independent Claude reviewers (subagents) on the whole artefact, and check it against the code of the modules it depends on, not only their specs. In the AIOps loop, Claude Code reviews each result itself (it spawns no subagents there) and `kiro-reviewer` reviews it independently. Fix everything they find before the PR. There is no reviewer in CI, so this is the review.
- **Batch.** Fix locally and accumulate. Do not push or open a PR for one small fix; push when the batch is worth a PR or Ahmad asks.
- **Kiro is the worker.** Write Kiro tasks from the "Kiro worker task" issue template: data collection, simulation runs, scenario runs, with exact commands and expected outputs. Kiro decides nothing. Review each Kiro PR before Ahmad does.
- **Builds (stages 50 and 60):** execute the module's `tasks.md` in order. Each build PR carries `docs/50-implementations/<module>.md` and `docs/60-evidence/<module>.md` with real command output.
- **No AWS from this machine.** This laptop may hold Ahmad's AWS credentials. Never run `aws`, `cdk deploy`, `cdk bootstrap`, `cdk diff`, or any script that calls an AWS API. Only `cdk synth` and the tests. `.claude/settings.json` denies the common commands; this rule covers the rest. Deploys happen only in GitHub Actions after Ahmad merges. On the agent host, Kiro agents use AWS only through its instance role (AGENTS §6, "The AIOps loop"), and Claude Code runs no AWS there either.
- **Steering scope.** Both steering files are imported for every task here. In Kiro they load only for matching paths; their `fileMatchPattern` shows where each applies.
- **Local runs need no AWS.** Run the simulation image with `docker run` against a local folder.

## Where things stand (6 Dec 2026)

- M0 Foundation, M1 (infra baseline) and M2 (simulation container) are built and merged.
- M4 (study runner): spec merged (PRs #11–#18); the build is next.
- P1–P13 are approved; their rule text is not yet in `AGENTS.md`, the steering files or the design doc.
- Still open: the golden site in the Klang Valley and its delivery origin. M3's netedit review of the gate area waits for it.
- After the sumo kit is finished: a GeoLibre version of the kit, in this repo, with both deployed on AWS.
- Kiro runs worker tasks only: label a task issue `kiro`. Its CI review was removed on 6 Dec 2026.
