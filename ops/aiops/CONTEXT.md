# Context pack for the agent host (state on 8 Dec 2026)

Read this before the first cycle on the agent host. It hands over the work that Claude Code did on Ahmad's laptop up to 8 Dec 2026. The rules themselves are in `AGENTS.md`, `CLAUDE.md`, `.kiro/steering/`, `ops/aiops/RULES.md` and `ops/aiops/README.md`; this file adds what the repository does not say on its own: where things stand, what was decided, and what is next.

This is a snapshot. The agents cannot edit it (it sits under `ops/aiops/`). After 8 Dec 2026 the live state is on GitHub: the merged PRs, the open `aiops:*` tickets and the batch manifests. Ahmad updates this file when he wants to.

## The project in one paragraph

Ahmad's R&D project: Eclipse SUMO 1.28.0 simulates construction deliveries to a site in the Klang Valley.
- **Worlds:** a cached mesoscopic world per region carries the background traffic.
- **Sessions:** a microscopic session covers the route to the site's gate.
- **Studies:** each study sweeps delivery plans (gate, start time, headway, lane closure) across seeds and named conditions. It scores every run on lorry delay and on the jam it adds to public roads, and replays the best and worst runs on a 3D web map.

Everything runs on AWS in `ap-southeast-5`, deployed only by GitHub Actions after Ahmad merges. The approved design is `docs/20-specs/full-spec.md`; read it before any module work.

## Pipeline and gates (unchanged)

| Stage | Where | Gate |
| --- | --- | --- |
| 30 Scoped spec, 40 Plan | `.kiro/specs/<module>/{requirements,design,tasks}.md` | Ahmad merges the spec PR |
| 50 Completion report, 60 Evidence | `docs/50-implementations/<module>.md`, `docs/60-evidence/<module>.md` | Ahmad merges the build PR |

- **One module per PR,** except the loop's weekly PR with the fixes of all modules (AGENTS §2).
- **No build before its spec merges.** Never start a module's build until its spec PR has merged.
- **Spec PRs:** a spec PR holds only `.kiro/specs/<module>/`.
- **Build PRs:** a build PR holds the code plus docs/50 and docs/60 with real command output. CI fails a code change without both.
- **Prompts:** `docs/prompts.md` has the spec and build prompts.

## Where things stand

Everything below is merged to `main` (last merge: PR #28, `4ceac83`).

| Module | State | What is left |
| --- | --- | --- |
| M0 Foundation | done | |
| M1 Infra baseline | built (PR #9) | |
| M2 Simulation container | built | |
| M3 Network build | spec merged; synthetic half built (tasks 1–8, 11–13, PR #25) | Tasks 9–10: a Kiro worker task fetches the Klang Valley OSM extract and builds v1 (needs Ahmad's answer to M3 OQ-2, the extract URL). Task 14 records the run. The netedit review of the gate area waits for the golden site. `sim/tools/upload_network.sh` has a symlink gap (a listed symlink is hash-checked but never uploaded); fix it with M3's next batch. |
| M4 Study runner | built (PR #22) | |
| M4b World layer | no spec | Next spec. M5b left it two requirements: a world writes `--vehroute-output.speedfactor`, and its vehroute records are sorted by departure before a session loads them (see `sim/tools/build_golden.py`, `sort_by_departure`). Also M5b OQ-20: hash the condition file's content into `world_id`, and record the persona library in `WorldManifest`. |
| M5a Population | tasks 1–10 built (PR #26) | Task 11: a Kiro worker task fetches and transcribes the DOSM sources. Task 12 (Claude) waits for OQ-17. Task 13 (Kiro) needs M3's `klang-valley.geojson`. Task 14 records the run. |
| M5b Personas and deliveries | built (PR #28) | Ahmad's post-merge steps in AWS: upload the w2 golden worlds, start `golden-m5b`, query `tripinfo` by `vtype`, run `check_golden_m4.sh`. |
| M6 Viewer, M7 Render, M8 Phase 2 | no spec | After M4b. A GeoLibre version of the kit comes after the sumo kit, in this repo, and both are deployed on AWS. |

## Decisions already made (do not reopen)

- **M4 decisions (4 Dec 2026):**
  - P1–P13 approved;
  - OQ-23 and OQ-24 answered;
  - P12: the retry goes to Spot only;
  - OQ-25: keep OpenX for runs.

  The rule text of P1–P13 is not yet in `AGENTS.md`, the steering files or the design doc.
- **M1:** the budget alarm lives in `ap-southeast-1`; runs use full mapping plus OpenX.
- **M5b, PR #28, merged with three items listed under "Please confirm" and no comment on them:**
  1. A condition window is a daily time of day, and the run takes its first occurrence that overlaps the run.
  2. The library gate's value ranges are SUMO 1.28's XSD limits.
  3. Style names are FS's five until OQ-4 is answered.

  If a later change touches condition windows, put item 1 in the decisions digest rather than assume it.
- **Still open, and only Ahmad can answer:**
  - the golden site in the Klang Valley and its delivery origin (a batching plant, quarry or yard);
  - M3 OQ-2 (the extract URL);
  - M5a OQ-17;
  - M5b OQ-2 to OQ-12 (persona shifts and shares, fleets, ban scope, rain, floods, lane closures).

  Nothing that depends on them may be invented (AGENTS §8). Write `TODO(calibration)` or park the ticket on the digest.

## Lessons that cost time (keep them)

- **Review before every PR finds real bugs.** In M5b, three independent reviewers plus a re-check found four bugs and about thirty gaps after every test was green:
  - CRLF line endings changing library hashes;
  - storm windows silently dropped across midnight;
  - a warn-only Lambda path that could fail an execution;
  - a closure check that would take hours on a region network.

  Review against the code of the modules a change depends on, not only their specs, and re-check the fix commit itself.
- **Every test module must import without SUMO and read no files at import time.** The simulation image collects all of them for `pytest -m golden`, and a module that read the golden network at import time broke the golden step (M5b task 6).
- **Measure SUMO behaviour in the image before relying on it.** Each module's task 1 does this. SUMO silently accepts many wrong inputs: teleports, an insertion backlog, a `departPos` past the edge's end, a closing with an empty `allow`, `speed="-1"` on a speed sign.
- **Line endings:** `scenarios/.gitattributes` and `sim/.gitattributes` keep LF everywhere hashes matter. Keep any new hashed file under one of them.
- **Golden fixtures:** rebuild them with `sim/tools/build_golden.py` (mount `sim/tests`; see `sim/tests/golden/README.md`) and check that every committed bundle comes out byte-identical.
- **Never stack PRs.** PR #21 merged into its spec branch, not main, and PR #22 had to land M4 again. Branch every batch from `origin/main`.
- **Push a branch by name** (`git push -u origin <branch>`). A branch cut from `origin/main` may track main, and a bare `git push` would then target it.

## Commands that matter

| What | Command |
| --- | --- |
| simkit lint and unit tests (CI's host step) | `bash sim/tools/host_checks.sh [paths]` |
| Lambda and CLI tests | `bash lambdas/checks.sh lambdas/expand lambdas/summary cli` |
| CDK tests and synth, no network, no credentials | `bash infra/scripts/ci-local.sh` |
| Golden tests in the image | `docker build -q -t simkit:dev sim && docker run --rm --network none --memory 8g simkit:dev pytest -m golden -v` |
| Golden bundle check | `docker run --rm --network none --memory 8g -v "$PWD/sim/tests:/s:ro" -v "$PWD/sim/tools:/t:ro" simkit:dev python /t/check_bundles.py /s/golden` |
| M4's local end-to-end check | `bash sim/tools/check_golden_m4.sh` |
| Everything CI runs | the commands above |

Several jobs may verify at once: in a job, `docker` gives each workspace its own `simkit:dev` and `simkit:ci` (`README.md`, "Workspaces"). Sentences in the specs that say two verifications never run at once were written before that (31 Dec 2026).

On Linux the `MSYS_NO_PATHCONV=1` and `$(pwd -W)` tricks from the Windows laptop are not needed. The laptop's quirks (cp1252, CRLF, Git Bash backslashes) do not apply to the agent host.
