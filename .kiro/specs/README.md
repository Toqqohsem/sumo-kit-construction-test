# Module specs (stages 30 and 40)

One folder per module, written by Kiro spec mode and merged by Ahmad before any build starts. The eleven modules and their dependencies come from the full spec, "Building it with Kiro agents".

| Folder | Module | Needs | Done when |
| --- | --- | --- | --- |
| none (this kit) | M0 Foundation | — | An empty PR goes green |
| `m1-infra-baseline` | M1 Infra baseline | M0 | CI deploys; a test task writes to S3 with no internet route |
| `m2-sim-container` | M2 Simulation container | M0 | Two golden runs hash-identical; runtime and sublane overhead recorded in evidence |
| `m3-network-build` | M3 Network build | M0 | The golden region passes the automated checks; Ahmad approves the golden site's gate area |
| `m4-study-runner` | M4 Study runner | M1, M2 | A repeated run changes nothing; a redrive and a duplicate start behave; every alarm fired once |
| `m4b-world-layer` | M4b World layer | M3, M4, M5a | A repeat request reuses the cached world; a session cut from the golden world matches the world's corridor volumes within tolerance |
| `m5a-population` | M5a Population generator | M2 (output schema) | District totals match DOSM within tolerance; no ethnicity field anywhere |
| `m5b-personas-deliveries` | M5b Personas and deliveries | M2 (output schema), M5a | The golden study shows the persona mix under two conditions; the ban warning has a test |
| `m6-viewer` | M6 Viewer | M2 (output schema) | A golden clip replays smoothly on a laptop; KPI table matches Athena |
| `m7-render` | M7 Render pipeline | M4, M6 | A rendered golden clip loads in the viewer |
| `m8-phase2` | M8 Phase 2 | Phase 1 gate | Specified after phase 1 |

The network (M3), the personas (M5a, M5b), the world (M4b) and the replay (M7) meet at the phase 1 gate.

Each folder holds:

- `requirements.md` — EARS requirements, each citing its full-spec section; out of scope; open questions (never invented answers).
- `design.md` — files, interfaces, data contracts, failure handling.
- `tasks.md` — atomic tasks, each with files touched, dependencies and one verification command. Irreversible decisions first.
