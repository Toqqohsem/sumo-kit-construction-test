---
inclusion: fileMatch
fileMatchPattern: ["sim/**", "scenarios/**", "lambdas/**", "cli/**"]
---

# SUMO conventions

Option names below were written from the SUMO documentation, not run. Confirm each against `sumo --help` in the pinned image before relying on it, and record any that differ in the module's completion report.

## Runs
- SUMO 1.28.0 only. Read the version from the image at runtime and write it into the run record.
- Generate one `.sumocfg` per run from the variant; never edit configs by hand.
- `--seed <variant seed>`. Keep SUMO's default single-threaded simulation: parallelism comes from many runs, not threads.
- Keep `--time-to-teleport` at SUMO's default unless the module spec says otherwise; count teleports, never hide them.
- Sublane model: `--lateral-resolution` comes from config (motorcycles need it). Record the value in the run record.
- Never use `sumo-gui` or `netedit` in pipelines. `netedit` is for Ahmad's review of a site's gate area only.
- Sessions run the microscopic model with the sublane model on. Worlds run MESO (next section).

## Worlds (MESO)
- Worlds run SUMO's mesoscopic model: `--mesosim true`. Urban networks also set `--meso-junction-control true`, because junction control is off by default and suited mainly to motorways.
- MESO has no sublane model and no lane-area detectors, so motorcycle filtering and gate queues exist only in sessions. Never configure E2 detectors or `--lateral-resolution` in a world run.
- Persona parameters MESO uses: `minGap`, `maxSpeed`, `speedFactor`, `speedDev`, `impatience`, `tau`; `accel` and `decel` only at junctions.
- Write every vehicle's full route with exit times: `--vehroute-output` with `--vehroute-output.exit-times`. `cutRoutes.py` needs routes listed edge by edge, and takes session departure times from the exit times.
- MESO starts queues late, clears them early and underestimates congestion, worst on short edges. The world supplies volumes and timing only; M4b compares world and session volumes on the golden corridor before any world is trusted.

## Outputs (per run)
- `--tripinfo-output` (trip records), an edgeData meandata definition in an additional file (per-edge statistics, interval from config), lane-area (E2) detectors on each gate approach (queue length), `--statistic-output` (teleports, inserted vs loaded, collisions).
- Near-miss conflicts, in sessions only: SUMO's SSM device (`--device.ssm.*` options) on equipped vehicles, logging time-to-collision (TTC), deceleration to avoid a crash (DRAC) and post-encroachment time (PET). The full spec does not say which vehicles carry it or which thresholds apply: the module spec lists both as open questions, and until they are answered SUMO's defaults apply and the results are marked uncalibrated.
- Write Parquet directly (output file names ending in `.parquet`) only if M2 proved it works in the chosen build; otherwise write XML and convert with `simkit`.
- Trajectories (`--fcd-output`) only in render mode: `--fcd-output.geo`, `--device.fcd.period 1`, restricted to the clip's edges with `--fcd-output.filter-edges.input-file`. Check the network is geo-referenced first.

## Vehicles and personas
- Personas are `vTypeDistribution`s generated from `scenarios/personas/<library>.yaml`. Parameter names are SUMO's (`tau`, `minGap`, `speedFactor`, `lcAssertive`, `lcPushy`, `jmIgnoreFoeProb`, `jmDriveAfterRedTime`, `minGapLat`).
- Vehicle classes: `passenger`, `motorcycle`, `truck`, `trailer`, `bus`. Delivery fleets set length, width, mass and acceleration per fleet.
- Never invent shares or values. v0 is SUMO defaults shifted in the directions in the full spec, marked uncalibrated.

## Study spec
- The schema lives in `scenarios/schema/` and is generated from the pydantic models in `simkit`. One source of truth.
- `variant_id` = first 12 hex characters of SHA-1 over the canonical JSON of the variant's parameters plus seed.
- The expand step adds no-delivery baseline runs for every condition, closure setting and seed.
- Warn (do not refuse) when a vehicle over 7.5 t is scheduled into the DBKL city-centre peak ban: 06:30–09:30 and 16:30–19:30.
- Refuse studies over 5,000 runs unless `allow_large: true`.

## Quality gate (report-only to start)
- Invalid when teleports > 1% of inserted vehicles, or insertion backlog > 2% of planned vehicles, or any collision when collision checks are on. Thresholds come from config.
- Cut boundary, sessions only: invalid when a queue reaches an edge on the cut boundary. The cut cannot see traffic backing up beyond it.
- A missing output file is a hard failure (exit non-zero), not a gate result.

## Scenario conditions
- Named conditions live in `scenarios/conditions/`. The starting library: dry weekday, afternoon storm, flash-flood road closure, and monsoon continuous rain. The Klang Valley golden study uses dry weekday, afternoon storm and flash-flood road closure; monsoon continuous rain waits for the first east-coast route.
- A condition changes the road or the demand: for example lower speeds, longer gaps and gentler acceleration during a rain window, or named edges closed. Each condition file cites the source for the size of its change. No source, no number: leave a `TODO(calibration)`.
- Every condition gets its own no-delivery baseline, so congestion the condition causes is not charged to the lorries.
- A study crosses delivery plans with a short list of conditions, not every combination.
