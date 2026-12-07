# Invented M5b libraries for M2's golden network (M5b design §11; D13, D15)

Every value in these files is **invented**: none is a published figure, and none may be copied into `scenarios/`.
They exist so the golden test, and the post-merge golden study, can run personas, a delivery fleet and a storm on
M2's synthetic golden network.

- They are approved by `golden fixture`, which the gate accepts only in a study whose region is `golden` (D15).
  `sim study start --scenarios sim/tests/fixtures/scenario` starts `scenarios/studies/golden-m5b.yaml`.
- `personas/golden-mix-v0.yaml`: five styles with invented shares. Careful and risky have invented shifts in FS's
  directions. Risky `tau` stays at its default, because a 1 s step allows no lower value (OQ-17). Angry, anxious and
  dissociative have no shift (R2.4).
- `fleets/golden-mixer-v0.yaml`: an invented truck fleet, over 7.5 t. Region `golden` has no lorry ban, so it never
  warns: the post-merge study shows that a fleet over the limit outside a ban region starts with no warning.
- `conditions/golden-storm-v0.yaml`: speed limits halved from 22:05 to 22:10, inside the golden window
  (22:00-22:15), so the test sees a slower stretch and normal stretches around it.
- `origins/golden.yaml`: edge `WC` of the golden network `v1`.
- No closure file: every golden edge has one lane, and a closure on a one-lane edge is refused (D9).

The unit tests build their own invented libraries, approved by `synthetic fixture`, in `sim/tests/unit/scenario/`.
