# Prompts

Fill the bracketed parts. Each prompt produces one artifact and stops: that stop is the review gate.

## Spec a module (Claude Code)

```
Read AGENTS.md, the steering files and docs/20-specs/full-spec.md.
Write the spec for module [M2 Simulation container] only, in .kiro/specs/[m2-sim-container]/:

1. requirements.md — EARS requirements. Each one cites the full-spec section it comes from.
   List what this module does NOT do and which other modules it depends on.
   Anything the full spec does not settle goes under "Open questions". Do not invent answers or traffic numbers.
2. design.md — files, interfaces, data contracts (schemas, S3 keys, table columns with units), failure handling,
   and which silent failures from AGENTS.md section 9 apply here.
3. tasks.md — numbered atomic tasks. Each: action, files touched, depends on, one verification command.
   Irreversible or hard-to-reverse decisions first. Flag any task you are not confident about.

Before the PR, run independent reviewers on the whole spec, check it against the code of the modules it depends on, and fix what they find.
Open one PR titled "spec([M2]): [module name]" containing only those three files, then stop.
In the PR description, list the open questions and the tasks I should question.
```

## Build a module (Claude Code)

```
Build module [M2 Simulation container] from .kiro/specs/[m2-sim-container]/tasks.md, in order, as AGENTS.md section 6 says.
Run each task's verification before the next. Write docs/50 and docs/60 for the module.
Before the PR, run independent reviewers on the whole build and fix what they find.
```

## A Kiro worker task (GitHub issue, label `kiro`)

Claude Code writes the issue from the "Kiro worker task" template: data collection, a simulation run or a scenario run, with exact commands, pinned inputs and expected outputs. Kiro runs it and decides nothing (AGENTS §6).
