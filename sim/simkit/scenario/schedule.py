"""Delivery departures in SUMO seconds (M5b D8; design §6.1). Light: standard library only.

STEP_S is SUMO's default step length, which M2 never changes. It is the one constant M4's `kpi.deliveries_due` uses
too, and the floor below which the persona gate refuses a `tau` (OQ-17).
"""

STEP_S = 1
