# Prompts for Kiro

Fill the bracketed parts. Each prompt produces one artifact and stops: that stop is the review gate.

## Spec a module (Kiro Web, spec mode)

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

Open one PR titled "spec([M2]): [module name]" containing only those three files, then stop.
In the PR description, list the open questions and the tasks I should question.
```

## Build a module (GitHub issue, label `kiro`)

Use the "Kiro module" issue template. It carries the build prompt.

## Fix loop (Kiro Web, default mode, on a build PR)

```
Review found these issues on PR #[number]: [paste the reviewer findings you agree with].
Write a fix plan in the same format as tasks.md (atomic steps, files, verification) as a comment on the PR.
Do not change any code yet. Stop.
```

After you approve the plan in a comment: "Execute the fix plan, update docs/50 and docs/60 for this module, push to the same PR, stop."

## Adversarial review (runs automatically)

`.github/kiro/review-prompt.md`, run by `.github/workflows/kiro-review.yml` on every PR with a pinned model different from the builder's.
