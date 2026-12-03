---
name: Kiro module build
about: Hand a module whose spec PR is merged to Kiro autonomous mode. Add the `kiro` label only after filling this in.
title: "build(M?): <module name>"
labels: []
---

<!-- Fill in the module, then add the `kiro` label. The label starts the agent at once. -->

**Module:** M? — <module name>
**Spec:** `.kiro/specs/<module-folder>/` (merged in PR #<number>)

Execute `.kiro/specs/<module-folder>/tasks.md` in order.

Rules:
- Follow `AGENTS.md` and the steering files.
- Run each task's verification command before starting the next task.
- If reality departs from the plan, stop and ask here (Needs attention). Do not improvise.
- Do not edit `docs/20-specs/`, `AGENTS.md`, `.kiro/steering/` or `.github/`. Propose such changes in the PR description.

Deliver one PR that contains:
1. The code for this module only.
2. `docs/50-implementations/<module-folder>.md` — what was built, per task, and every deviation with its reason.
3. `docs/60-evidence/<module-folder>.md` — the actual output of every verification command.
4. A PR description that follows the template, including SUMO options changed.

Then stop. Do not start the next module.
