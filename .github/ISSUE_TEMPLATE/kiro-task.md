---
name: Kiro worker task
about: A data, simulation or scenario task written by Claude Code. Kiro runs it and decides nothing. Add the `kiro` label only after filling this in.
title: "task: <what>"
labels: []
---

<!-- Claude Code fills this in, then adds the `kiro` label. The label starts the agent at once. -->

**Kind:** data collection | simulation run | scenario run
**For:** module M? (spec `.kiro/specs/<module-folder>/`, merged in PR #<number>)

**Inputs** (pinned: versions, URLs, file hashes):
- ...

**Run exactly these commands, in order:**
1. ...

**Expected outputs** (files, row counts, checks):
- ...

Rules:
- Follow `AGENTS.md` and the steering files.
- Run only the commands above, in order. Change nothing else in the repository.
- Decide nothing: no choice of data source, parameter, threshold, design or code, and no review, unless this issue quotes Ahmad's green light for that decision. If a command fails, anything is unclear, or an output differs from the expected outputs, stop and report it here. Do not work around it.
- You hold no AWS credentials, and nothing you run may call an AWS API.
- Do not invent numbers (AGENTS §8). Never run with `--trust-all-tools`.
- GitHub warns above 50 MB a file and refuses 100 MB: commit no file over 50 MB. Report its name, size and SHA-256 instead.

Deliver one PR, from a branch `kiro/<issue-number>-<short-name>`, that contains only:
- the expected outputs, under `kiro-runs/<issue-number>/`;
- `docs/60-evidence/kiro-<issue-number>.md`, with every command and its real output.

Use the "Kiro worker task" type in the PR template. Then stop.
