# CLAUDE.md

The rules for every agent in this repo live in AGENTS.md and the two steering files. Claude Code follows them exactly as Kiro does.

@AGENTS.md
@.kiro/steering/sumo.md
@.kiro/steering/aws.md

## Claude Code in this repo

- **Same pipeline, same gates.** One module per branch and per PR. Never commit or push to `main`, and never merge.
- **Stage 20 is approved** by merging the PR that commits `docs/20-specs/full-spec.md` (exported from the design doc on 3 Dec 2026, doc rev 113). All twelve of its open questions are answered. One item is still open: which construction site in the Klang Valley is the golden site, and which delivery origin (a batching plant, quarry or yard) serves it. Anything that depends on that item goes under "Open questions" in the module spec. Do not answer it yourself.
- **Specs (stages 30 and 40):** use the spec prompt in `docs/prompts.md`. Write `.kiro/specs/<module>/` as Kiro spec mode would, so either tool can build from the result.
- **Builds (stages 50 and 60):** execute the module's `tasks.md` in order. Each build PR carries `docs/50-implementations/<module>.md` and `docs/60-evidence/<module>.md` with real command output.
- **No AWS from this machine.** This laptop may hold Ahmad's AWS credentials. Never run `aws`, `cdk deploy`, `cdk bootstrap`, `cdk diff`, or any script that calls an AWS API. Only `cdk synth` and the tests. `.claude/settings.json` denies the common commands; this rule covers the rest. Deploys happen only in GitHub Actions after Ahmad merges.
- **Steering scope.** Both steering files are imported for every task here. In Kiro they load only for matching paths; their `fileMatchPattern` shows where each applies.
- **Local runs need no AWS.** Run the simulation image with `docker run` against a local folder.

## Where things stand (3 Dec 2026)

- M0 Foundation: this kit. It is done when an empty PR goes green.
- Stage 20: approved (full spec, doc rev 113).
- Next: the stage 30/40 specs for M1 (infra baseline), M2 (simulation container) and M3 (network build). Each needs only M0.
- Still open: the golden site in the Klang Valley and its delivery origin. M3's netedit review of the gate area waits for it.
- The Kiro flow still works: label a build issue `kiro`. Whichever agent builds a module, the gates do not change.
