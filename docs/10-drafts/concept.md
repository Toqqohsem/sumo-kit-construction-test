# SUMO site-access simulator — concept (stage 10)

## Product name
SUMO site-access simulator (working name).

## Problem
In Ahmad's words: when people do high-rise or any kind of construction, they need to know what is going on around a site, so they can bring in the vehicles they need without causing a jam or any trouble on the way and on arrival.

## Proposed solution
Simulate traffic around one site with Eclipse SUMO, using a Malaysian vehicle mix and driver behaviour profiles. Sweep delivery plans (gate, start time, headway, lane closure) across many random seeds, score each plan on lorry delay and on the jam it adds to public roads, and replay the best and worst plans on a 3D web map.

## Key features
- Study = one YAML file; expands to hundreds of runs on AWS.
- KPIs per plan, with the spread across seeds, and a flag when two plans cannot be told apart.
- 3D replay of selected runs in the browser.
- Built by Kiro agents through pull requests, under Ahmad's review.

## Target users and sign-off
- First user and sign-off: Ahmad.
- Later: contractor logistics and planning teams, and the developer's traffic consultant. Who comes first is open (full spec, open questions).

## Success metrics
- A study of at least 200 runs for one real site finishes in under 2 hours.
- Two runs of the same variant give identical results.
- The viewer replays the best and worst plans, and the summary shows which plan adds the least delay and whether that difference is larger than seed noise.

## What this deliberately does not do
- Check whether a vehicle physically fits the gate (swept path); that stays with AutoTURN-class tools.
- AR/VR headsets, live traffic or Waze feeds, a Klang Valley-wide model.
- An LLM driving each vehicle.
- Forecast absolute queue lengths before calibration.

## Context
Research in this conversation found no Malaysian product that combines these pieces. Overseas, the parts exist separately: delivery booking (Voyage Control, Veyor), 3D logistics planning (cmBuilder), swept-path analysis (AutoTURN), and Toda's in-house Route Master 4D.
