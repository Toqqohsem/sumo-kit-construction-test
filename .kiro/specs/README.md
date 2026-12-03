# Module specs (stages 30 and 40)

One folder per module, written by Kiro spec mode and merged by Ahmad before any build starts.

| Folder | Module | Needs |
| --- | --- | --- |
| `m1-infra-baseline` | M1 Infra baseline | M0 |
| `m2-sim-container` | M2 Simulation container | M0 |
| `m3-network-build` | M3 Network build | M0 |
| `m4-study-runner` | M4 Study runner | M1, M2 |
| `m5-personas-deliveries` | M5 Personas and deliveries | M2 |
| `m6-viewer` | M6 Viewer | M2 (output schema) |
| `m7-render` | M7 Render pipeline | M4, M6 |
| `m8-phase2` | M8 Phase 2 | Phase 1 gate |

Each folder holds:

- `requirements.md` — EARS requirements, each citing its full-spec section; out of scope; open questions (never invented answers).
- `design.md` — files, interfaces, data contracts, failure handling.
- `tasks.md` — atomic tasks, each with files touched, dependencies and one verification command. Irreversible decisions first.
