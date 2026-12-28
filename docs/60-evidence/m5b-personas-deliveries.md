# M5b Personas and deliveries: evidence (stage 60)

Real output of every task's verification command from `.kiro/specs/m5b-personas-deliveries/tasks.md`, tasks 1–11. They were run in order on 7 Dec 2026, on the build branch at commit `b1772f0` (the final code, after the pre-PR review fixes), on Windows 11 with Git Bash and Docker Desktop.

How to read it:
- Each block starts with the command as run and ends with its exit code.
- Host pytest commands are tasks.md's with `-vv` added, so every test is named.
- Task 8 has a second block. It runs the run-side test files by name, so each of their tests is listed.
- Task 10 also has a second block: `check_bundles.py` over every golden world.
- The last block is M4's post-merge check, run locally in the image.
- Only pip upgrade notices, blank lines and the JSON log lines of the golden runs (one `run_started` and one `run_completed` per run) are removed.

Nothing ran against AWS:
- `cdk synth` ran only inside `infra/scripts/ci-local.sh`, in a container with no network and no credentials.
- `infra/scripts/upload-golden-inputs.sh` was only syntax-checked (`bash -n`); Ahmad runs it after merge.

Every library used is an invented fixture (D13). The Klang Valley templates hold `TODO(calibration)` and fail their gates (task 3).

## Task 1: SUMO 1.28 behaviours the design relies on (golden)

```
$ bash -c docker\ build\ -q\ -t\ simkit:dev\ sim\ \&\&\ docker\ run\ --rm\ --network\ none\ simkit:dev\ pytest\ -m\ golden\ -k\ m5b_sumo\ -v
sha256:c9e96b66a151a364e3a42d1d990db90ab78866826bbd4431d92d5cc66e1398fe
============================= test session starts ==============================
platform linux -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0 -- /usr/local/bin/python3.12
rootdir: /opt/simkit
configfile: pyproject.toml
testpaths: tests
collecting ... collected 871 items / 858 deselected / 13 selected
tests/golden/test_m5b_sumo.py::test_m5b_sumo_distribution_members_seed_and_shared_stream PASSED [  7%]
tests/golden/test_m5b_sumo.py::test_m5b_sumo_types_defined_twice_or_not_at_all_exit_1 PASSED [ 15%]
tests/golden/test_m5b_sumo.py::test_m5b_sumo_fractional_departures_and_run_edges PASSED [ 23%]
tests/golden/test_m5b_sumo.py::test_m5b_sumo_variable_speed_signs PASSED [ 30%]
tests/golden/test_m5b_sumo.py::test_m5b_sumo_rerouter_needs_edges_and_soft_closing PASSED [ 38%]
tests/golden/test_m5b_sumo.py::test_m5b_sumo_lane_closings PASSED        [ 46%]
tests/golden/test_m5b_sumo.py::test_m5b_sumo_lane_closing_cuts_a_kerb_lane_turn PASSED [ 53%]
tests/golden/test_m5b_sumo.py::test_m5b_sumo_delivery_trips PASSED       [ 61%]
tests/golden/test_m5b_sumo.py::test_m5b_sumo_delivery_on_service_roads[delivery pedestrian bicycle--truck-True-1-is not allowed on any lane of via edge] PASSED [ 69%]
tests/golden/test_m5b_sumo.py::test_m5b_sumo_delivery_on_service_roads[delivery pedestrian bicycle--truck-False-1-has no valid route] PASSED [ 76%]
tests/golden/test_m5b_sumo.py::test_m5b_sumo_delivery_on_service_roads[delivery pedestrian bicycle--delivery-True-0-] PASSED [ 84%]
tests/golden/test_m5b_sumo.py::test_m5b_sumo_delivery_on_service_roads[-delivery pedestrian bicycle-truck-False-1-is not allowed to depart] PASSED [ 92%]
tests/golden/test_m5b_sumo.py::test_m5b_sumo_traci_from_sumo_tools PASSED [100%]
===================== 13 passed, 858 deselected in 20.56s ======================
[exit 0]
```

## Task 2: SUMO's defaults, packaged and re-read in the image (golden)

```
$ bash -c docker\ build\ -q\ -t\ simkit:dev\ sim\ \&\&\ docker\ run\ --rm\ --network\ none\ simkit:dev\ pytest\ -m\ golden\ -k\ m5b_defaults\ -v
sha256:cc582f71b026e5fe1dabd2690e9c2810f302a786e19bf3f8dde349a0a995d537
============================= test session starts ==============================
platform linux -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0 -- /usr/local/bin/python3.12
rootdir: /opt/simkit
configfile: pyproject.toml
testpaths: tests
collecting ... collected 871 items / 869 deselected / 2 selected
tests/golden/test_m5b_defaults.py::test_m5b_defaults_packaged_file_equals_the_image PASSED [ 50%]
tests/golden/test_m5b_defaults.py::test_m5b_defaults_regenerate_byte_identical PASSED [100%]
====================== 2 passed, 869 deselected in 3.51s =======================
[exit 0]
```

## Task 3: Library models, the gate, the lock, schemas, templates and fixtures

```
$ bash sim/tools/host_checks.sh sim/tests/unit/scenario/test_library.py sim/tests/unit/test_schema_export.py sim/tests/unit/test_study.py -vv
All checks passed!
============================= test session starts ==============================
platform linux -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0 -- /usr/local/bin/python3.12
cachedir: .pytest_cache
rootdir: /w/sim
configfile: pyproject.toml
collecting ... collected 104 items
sim/tests/unit/scenario/test_library.py::test_each_valid_invented_library_passes[closures] PASSED [  0%]
sim/tests/unit/scenario/test_library.py::test_each_valid_invented_library_passes[conditions] PASSED [  1%]
sim/tests/unit/scenario/test_library.py::test_each_valid_invented_library_passes[fleets] PASSED [  2%]
sim/tests/unit/scenario/test_library.py::test_each_valid_invented_library_passes[origins] PASSED [  3%]
sim/tests/unit/scenario/test_library.py::test_each_valid_invented_library_passes[personas] PASSED [  4%]
sim/tests/unit/scenario/test_library.py::test_each_gate_rule[personas-<lambda>-approval missing] PASSED [  5%]
sim/tests/unit/scenario/test_library.py::test_each_gate_rule[personas-<lambda>-must equal the file name] PASSED [  6%]
sim/tests/unit/scenario/test_library.py::test_each_gate_rule[fleets-<lambda>-must end in a version] PASSED [  7%]
sim/tests/unit/scenario/test_library.py::test_each_gate_rule[personas-<lambda>-TODO(calibration) at styles.careful.share] PASSED [  8%]
sim/tests/unit/scenario/test_library.py::test_each_gate_rule[personas-<lambda>-is not an entry in sources0] PASSED [  9%]
sim/tests/unit/scenario/test_library.py::test_each_gate_rule[personas-<lambda>-is not an entry in sources1] PASSED [ 10%]
sim/tests/unit/scenario/test_library.py::test_each_gate_rule[personas-<lambda>-shape0] PASSED [ 11%]
sim/tests/unit/scenario/test_library.py::test_each_gate_rule[personas-<lambda>-shape1] PASSED [ 12%]
sim/tests/unit/scenario/test_library.py::test_each_gate_rule[personas-<lambda>-shape2] PASSED [ 13%]
sim/tests/unit/scenario/test_library.py::test_each_gate_rule[personas-<lambda>-factor on a default of 0.0] PASSED [ 14%]
sim/tests/unit/scenario/test_library.py::test_each_gate_rule[personas-<lambda>-careful must be at least] PASSED [ 15%]
sim/tests/unit/scenario/test_library.py::test_each_gate_rule[personas-<lambda>-careful must be at most] PASSED [ 16%]
sim/tests/unit/scenario/test_library.py::test_each_gate_rule[personas-<lambda>-risky must be at least0] PASSED [ 17%]
sim/tests/unit/scenario/test_library.py::test_each_gate_rule[personas-<lambda>-below the step of 1] PASSED [ 18%]
sim/tests/unit/scenario/test_library.py::test_each_gate_rule[personas-<lambda>-angry may shift only with a published source] PASSED [ 19%]
sim/tests/unit/scenario/test_library.py::test_each_gate_rule[personas-<lambda>-shares sum to] PASSED [ 20%]
sim/tests/unit/scenario/test_library.py::test_each_gate_rule[personas-<lambda>-shape3] PASSED [ 21%]
sim/tests/unit/scenario/test_library.py::test_each_gate_rule[fleets-<lambda>-whose truck value is 7.1] PASSED [ 22%]
sim/tests/unit/scenario/test_library.py::test_each_gate_rule[fleets-<lambda>-SUMO has no registered weight] PASSED [ 23%]
sim/tests/unit/scenario/test_library.py::test_each_gate_rule[fleets-<lambda>-must be positive] PASSED [ 24%]
sim/tests/unit/scenario/test_library.py::test_each_gate_rule[fleets-<lambda>-shape0] PASSED [ 25%]
sim/tests/unit/scenario/test_library.py::test_each_gate_rule[conditions-<lambda>-must be in (0, 1]] PASSED [ 25%]
sim/tests/unit/scenario/test_library.py::test_each_gate_rule[conditions-<lambda>-apply only to the whole run] PASSED [ 26%]
sim/tests/unit/scenario/test_library.py::test_each_gate_rule[conditions-<lambda>-so at least 1] PASSED [ 27%]
sim/tests/unit/scenario/test_library.py::test_each_gate_rule[conditions-<lambda>-so at most 1] PASSED [ 28%]
sim/tests/unit/scenario/test_library.py::test_each_gate_rule[conditions-<lambda>-a window needs a width] PASSED [ 29%]
sim/tests/unit/scenario/test_library.py::test_each_gate_rule[conditions-<lambda>-closed edges name edges of one network] PASSED [ 30%]
sim/tests/unit/scenario/test_library.py::test_each_gate_rule[conditions-<lambda>-shape] PASSED [ 31%]
sim/tests/unit/scenario/test_library.py::test_each_gate_rule[closures-<lambda>-ids repeat] PASSED [ 32%]
sim/tests/unit/scenario/test_library.py::test_each_gate_rule[origins-<lambda>-origins name edges of one network version] PASSED [ 33%]
sim/tests/unit/scenario/test_library.py::test_each_gate_rule[origins-<lambda>-must not be negative] PASSED [ 34%]
sim/tests/unit/scenario/test_library.py::test_each_gate_rule[personas-<lambda>-source ids repeat] PASSED [ 35%]
sim/tests/unit/scenario/test_library.py::test_each_gate_rule[personas-<lambda>-a share is negative] PASSED [ 36%]
sim/tests/unit/scenario/test_library.py::test_each_gate_rule[personas-<lambda>-shape4] PASSED [ 37%]
sim/tests/unit/scenario/test_library.py::test_each_gate_rule[personas-<lambda>-shape5] PASSED [ 38%]
sim/tests/unit/scenario/test_library.py::test_each_gate_rule[personas-<lambda>-a factor must be positive0] PASSED [ 39%]
sim/tests/unit/scenario/test_library.py::test_each_gate_rule[personas-<lambda>-is a probability, in [0, 1]] PASSED [ 40%]
sim/tests/unit/scenario/test_library.py::test_each_gate_rule[personas-<lambda>-is a probability0] PASSED [ 41%]
sim/tests/unit/scenario/test_library.py::test_each_gate_rule[personas-<lambda>-a factor must be positive1] PASSED [ 42%]
sim/tests/unit/scenario/test_library.py::test_each_gate_rule[personas-<lambda>-SUMO needs a minGap of at least 0] PASSED [ 43%]
sim/tests/unit/scenario/test_library.py::test_each_gate_rule[personas-<lambda>-or -1 (off)] PASSED [ 44%]
sim/tests/unit/scenario/test_library.py::test_each_gate_rule[personas-<lambda>-is a probability1] PASSED [ 45%]
sim/tests/unit/scenario/test_library.py::test_each_gate_rule[personas-<lambda>-risky must be at least1] PASSED [ 46%]
sim/tests/unit/scenario/test_library.py::test_each_gate_rule[personas-<lambda>-risky must be at least2] PASSED [ 47%]
sim/tests/unit/scenario/test_library.py::test_each_gate_rule[personas-<lambda>-not one of FS's five styles0] PASSED [ 48%]
sim/tests/unit/scenario/test_library.py::test_each_gate_rule[personas-<lambda>-not one of FS's five styles1] PASSED [ 49%]
sim/tests/unit/scenario/test_library.py::test_each_gate_rule[personas-<lambda>-a v0 library is uncalibrated] PASSED [ 50%]
sim/tests/unit/scenario/test_library.py::test_each_gate_rule[personas-<lambda>-looks like a fixture approver] PASSED [ 50%]
sim/tests/unit/scenario/test_library.py::test_each_gate_rule[fleets-<lambda>-gvw_kg: must be positive] PASSED [ 51%]
sim/tests/unit/scenario/test_library.py::test_each_gate_rule[fleets-<lambda>-shape1] PASSED [ 52%]
sim/tests/unit/scenario/test_library.py::test_each_gate_rule[conditions-<lambda>-more than one lane_speed_factor] PASSED [ 53%]
sim/tests/unit/scenario/test_library.py::test_a_published_source_lets_angry_shift PASSED [ 54%]
sim/tests/unit/scenario/test_library.py::test_risky_min_gap_has_no_rule_and_unknown_weights_are_allowed PASSED [ 55%]
sim/tests/unit/scenario/test_library.py::test_fixture_approvers PASSED   [ 56%]
sim/tests/unit/scenario/test_library.py::test_golden_fixtures_pass_only_on_the_golden_network PASSED [ 57%]
sim/tests/unit/scenario/test_library.py::test_the_templates_fail_with_every_reason[personas-kl-mix-v0-todos0] PASSED [ 58%]
sim/tests/unit/scenario/test_library.py::test_the_templates_fail_with_every_reason[fleets-concrete-mixer-v0-todos1] PASSED [ 59%]
sim/tests/unit/scenario/test_library.py::test_the_templates_fail_with_every_reason[conditions-afternoon-storm-v0-todos2] PASSED [ 60%]
sim/tests/unit/scenario/test_library.py::test_the_templates_fail_with_every_reason[conditions-monsoon-continuous-rain-v0-todos3] PASSED [ 61%]
sim/tests/unit/scenario/test_library.py::test_the_templates_fail_with_every_reason[conditions-flash-flood-closure-v0-todos4] PASSED [ 62%]
sim/tests/unit/scenario/test_library.py::test_the_origin_template_and_the_fleet_defaults PASSED [ 63%]
sim/tests/unit/scenario/test_library.py::test_load_refuses_and_reports_missing PASSED [ 64%]
sim/tests/unit/scenario/test_library.py::test_the_lock PASSED            [ 65%]
sim/tests/unit/scenario/test_library.py::test_every_shape_error_is_listed PASSED [ 66%]
sim/tests/unit/test_schema_export.py::test_committed_schemas_equal_fresh_export PASSED [ 67%]
sim/tests/unit/test_schema_export.py::test_column_types_are_m1_types PASSED [ 68%]
sim/tests/unit/test_schema_export.py::test_no_reserved_or_duplicate_column_names PASSED [ 69%]
sim/tests/unit/test_schema_export.py::test_sort_keys_are_columns PASSED  [ 70%]
sim/tests/unit/test_schema_export.py::test_every_table_has_variant_id_and_units_on_numbers PASSED [ 71%]
sim/tests/unit/test_study.py::test_model_accepts_the_full_spec_example_with_worlds PASSED [ 72%]
sim/tests/unit/test_study.py::test_worlds_must_match_conditions_exactly PASSED [ 73%]
sim/tests/unit/test_study.py::test_study_id_ending_in_execution_suffix_is_refused[s1-a2] PASSED [ 74%]
sim/tests/unit/test_study.py::test_study_id_ending_in_execution_suffix_is_refused[klv-a10] PASSED [ 75%]
sim/tests/unit/test_study.py::test_study_id_ending_in_execution_suffix_is_refused[x-a0] PASSED [ 75%]
sim/tests/unit/test_study.py::test_study_ids_that_only_look_alike_pass[study-a] PASSED [ 76%]
sim/tests/unit/test_study.py::test_study_ids_that_only_look_alike_pass[klv-a1b] PASSED [ 77%]
sim/tests/unit/test_study.py::test_study_ids_that_only_look_alike_pass[a2] PASSED [ 78%]
sim/tests/unit/test_study.py::test_invalid_specs_are_refused[change0] PASSED [ 79%]
sim/tests/unit/test_study.py::test_invalid_specs_are_refused[change1] PASSED [ 80%]
sim/tests/unit/test_study.py::test_invalid_specs_are_refused[change2] PASSED [ 81%]
sim/tests/unit/test_study.py::test_invalid_specs_are_refused[change3] PASSED [ 82%]
sim/tests/unit/test_study.py::test_invalid_specs_are_refused[change4] PASSED [ 83%]
sim/tests/unit/test_study.py::test_invalid_specs_are_refused[change5] PASSED [ 84%]
sim/tests/unit/test_study.py::test_invalid_specs_are_refused[change6] PASSED [ 85%]
sim/tests/unit/test_study.py::test_invalid_specs_are_refused[change7] PASSED [ 86%]
sim/tests/unit/test_study.py::test_invalid_specs_are_refused[change8] PASSED [ 87%]
sim/tests/unit/test_study.py::test_invalid_specs_are_refused[change9] PASSED [ 88%]
sim/tests/unit/test_study.py::test_full_spec_example_expands_to_480_delivery_runs_and_40_baselines PASSED [ 89%]
sim/tests/unit/test_study.py::test_baselines_per_condition_closure_and_seed PASSED [ 90%]
sim/tests/unit/test_study.py::test_count_is_arithmetic_and_a_huge_seed_count_is_refused_fast PASSED [ 91%]
sim/tests/unit/test_study.py::test_cap_and_allow_large PASSED            [ 92%]
sim/tests/unit/test_study.py::test_runs_take_their_world_from_their_condition PASSED [ 93%]
sim/tests/unit/test_study.py::test_every_run_has_render_false_and_its_own_id PASSED [ 94%]
sim/tests/unit/test_study.py::test_seeds_n_means_one_to_n_and_a_list_is_exact PASSED [ 95%]
sim/tests/unit/test_study.py::test_duplicate_variant_ids_are_refused_naming_both PASSED [ 96%]
sim/tests/unit/test_study.py::test_two_expansions_are_byte_identical_and_sorted PASSED [ 97%]
sim/tests/unit/test_study.py::test_variant_id_vectors_round_trip_through_run_input PASSED [ 98%]
sim/tests/unit/test_study.py::test_delivery_grid_covers_every_combination_in_spec_order PASSED [ 99%]
sim/tests/unit/test_study.py::test_plan_id_ignores_seed_condition_and_world_and_nothing_else PASSED [100%]
============================= 104 passed in 2.06s ==============================
[exit 0]
```

## Task 4: Schedule and the lorry-ban warning; M4's count of deliveries due

```
$ bash -c bash\ sim/tools/host_checks.sh\ sim/tests/unit/scenario/test_schedule_ban.py\ sim/tests/unit/test_import_light.py\ -vv\ \&\&\ bash\ lambdas/checks.sh\ lambdas/summary
All checks passed!
============================= test session starts ==============================
platform linux -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0 -- /usr/local/bin/python3.12
cachedir: .pytest_cache
rootdir: /w/sim
configfile: pyproject.toml
collecting ... collected 13 items
sim/tests/unit/scenario/test_schedule_ban.py::test_departures_and_midnight PASSED [  7%]
sim/tests/unit/scenario/test_schedule_ban.py::test_fractional_headways_round_up_to_the_step PASSED [ 15%]
sim/tests/unit/scenario/test_schedule_ban.py::test_due_keeps_begin_to_end_minus_step PASSED [ 23%]
sim/tests/unit/scenario/test_schedule_ban.py::test_not_due_warns_per_swept_combination PASSED [ 30%]
sim/tests/unit/scenario/test_schedule_ban.py::test_ban_windows_on_both_days PASSED [ 38%]
sim/tests/unit/scenario/test_schedule_ban.py::test_ban_weights[25000-True-registered weight 25000 kg] PASSED [ 46%]
sim/tests/unit/scenario/test_schedule_ban.py::test_ban_weights[7500-False-None] PASSED [ 53%]
sim/tests/unit/scenario/test_schedule_ban.py::test_ban_weights[7000-False-None] PASSED [ 61%]
sim/tests/unit/scenario/test_schedule_ban.py::test_ban_weights[unknown-True-not known: may be over 7.5 t] PASSED [ 69%]
sim/tests/unit/scenario/test_schedule_ban.py::test_ban_boundaries_and_the_next_morning PASSED [ 76%]
sim/tests/unit/scenario/test_schedule_ban.py::test_every_swept_combination_is_checked PASSED [ 84%]
sim/tests/unit/test_import_light.py::test_light_modules_import_without_pyarrow_or_sumolib PASSED [ 92%]
sim/tests/unit/test_import_light.py::test_the_blocker_really_blocks PASSED [100%]
============================== 13 passed in 0.87s ==============================
== lambdas/summary
..................................................                       [100%]
50 passed in 0.48s
[exit 0]
```

## Task 5: Network reading, personas and the type check

```
$ bash sim/tools/host_checks.sh sim/tests/unit/scenario/test_personas.py -vv
All checks passed!
============================= test session starts ==============================
platform linux -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0 -- /usr/local/bin/python3.12
cachedir: .pytest_cache
rootdir: /w/sim
configfile: pyproject.toml
collecting ... collected 21 items
sim/tests/unit/scenario/test_personas.py::test_the_types_and_their_values PASSED [  4%]
sim/tests/unit/scenario/test_personas.py::test_the_whole_run_factors_and_identical_bytes PASSED [  9%]
sim/tests/unit/scenario/test_personas.py::test_the_bias_guard PASSED     [ 14%]
sim/tests/unit/scenario/test_personas.py::test_the_bias_guard_sees_every_alias[from simkit.scenario import personas as p\np.write(lib, d, f, out)] PASSED [ 19%]
sim/tests/unit/scenario/test_personas.py::test_the_bias_guard_sees_every_alias[from simkit.scenario.personas import write as w\nw(lib, d, f, out)] PASSED [ 23%]
sim/tests/unit/scenario/test_personas.py::test_the_bias_guard_sees_every_alias[import simkit.scenario.personas as pm\npm.write(lib, d, f, out)] PASSED [ 28%]
sim/tests/unit/scenario/test_personas.py::test_the_bias_guard_sees_every_alias[import simkit.scenario.personas\nsimkit.scenario.personas.write(lib, d, f, out)] PASSED [ 33%]
sim/tests/unit/scenario/test_personas.py::test_the_bias_guard_sees_every_alias[from . import personas\npersonas.write(lib, d, f, out)] PASSED [ 38%]
sim/tests/unit/scenario/test_personas.py::test_xml_constants_equal_assembles PASSED [ 42%]
sim/tests/unit/scenario/test_personas.py::test_type_check_passes_member_types PASSED [ 47%]
sim/tests/unit/scenario/test_personas.py::test_type_check_refusals[<vehicle id="a" type="persona.passenger.wild" depart="0"><route edges="A"/></vehicle>-False-named but not defined: ['persona.passenger.wild']] PASSED [ 52%]
sim/tests/unit/scenario/test_personas.py::test_type_check_refusals[body1-False-defined more than once: ['persona.truck']] PASSED [ 57%]
sim/tests/unit/scenario/test_personas.py::test_type_check_refusals[<vType id="persona.passenger.angry"/>-False-defined more than once] PASSED [ 61%]
sim/tests/unit/scenario/test_personas.py::test_type_check_refusals[<vehicle id="a" type="persona.passenger.mix" depart="0"><route edges="A"/></vehicle>-False-not distributions (R2.5): ['persona.passenger.mix']] PASSED [ 66%]
sim/tests/unit/scenario/test_personas.py::test_type_check_refusals[<vehicle id="a" depart="0"><route edges="A"/></vehicle>-True-cannot reach these types] PASSED [ 71%]
sim/tests/unit/scenario/test_personas.py::test_type_check_refusals[<vType id="probe_car"/><vehicle id="a" type="probe_car" depart="0"><route edges="A"/></vehicle>-True-['probe_car']] PASSED [ 76%]
sim/tests/unit/scenario/test_personas.py::test_a_persona_vehicle_without_its_drawn_speed_factor_is_refused PASSED [ 80%]
sim/tests/unit/scenario/test_personas.py::test_a_persona_type_with_no_speed_deviation_needs_no_speed_factor PASSED [ 85%]
sim/tests/unit/scenario/test_personas.py::test_a_vehicle_with_no_type_is_fine_without_factors PASSED [ 90%]
sim/tests/unit/scenario/test_personas.py::test_netread_on_the_golden_network PASSED [ 95%]
sim/tests/unit/scenario/test_personas.py::test_lane_permissions PASSED   [100%]
============================== 21 passed in 1.58s ==============================
[exit 0]
```

## Task 6: Deliveries

```
$ bash sim/tools/host_checks.sh sim/tests/unit/scenario/test_deliveries.py -vv
All checks passed!
============================= test session starts ==============================
platform linux -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0 -- /usr/local/bin/python3.12
cachedir: .pytest_cache
rootdir: /w/sim
configfile: pyproject.toml
collecting ... collected 16 items
sim/tests/unit/scenario/test_deliveries.py::test_the_golden_delivery_file PASSED [  6%]
sim/tests/unit/scenario/test_deliveries.py::test_only_due_departures_are_written PASSED [ 12%]
sim/tests/unit/scenario/test_deliveries.py::test_factors_identical_bytes_and_unknown_mass PASSED [ 18%]
sim/tests/unit/scenario/test_deliveries.py::test_trips_sorted_across_deliveries PASSED [ 25%]
sim/tests/unit/scenario/test_deliveries.py::test_refusals[kwargs0-name edges of network 'v1', not the run's 'v2'] PASSED [ 31%]
sim/tests/unit/scenario/test_deliveries.py::test_refusals[kwargs1-gate 'north' is not in the site's gates.json] PASSED [ 37%]
sim/tests/unit/scenario/test_deliveries.py::test_refusals[kwargs2-origin 'elsewhere' is not in origins golden] PASSED [ 43%]
sim/tests/unit/scenario/test_deliveries.py::test_refusals[kwargs3-fleet 'other-v0' is not among the study's libraries] PASSED [ 50%]
sim/tests/unit/scenario/test_deliveries.py::test_a_gate_with_two_approaches PASSED [ 56%]
sim/tests/unit/scenario/test_deliveries.py::test_permissions PASSED      [ 62%]
sim/tests/unit/scenario/test_deliveries.py::test_m3_a_two_edge_approach_goes_via_its_first_edge PASSED [ 68%]
sim/tests/unit/scenario/test_deliveries.py::test_m3_an_origin_on_the_approach_only_looks_ahead[1001-None] PASSED [ 75%]
sim/tests/unit/scenario/test_deliveries.py::test_m3_an_origin_on_the_approach_only_looks_ahead[1002-None] PASSED [ 81%]
sim/tests/unit/scenario/test_deliveries.py::test_m3_service_road_is_closed_to_trucks_open_to_delivery PASSED [ 87%]
sim/tests/unit/scenario/test_deliveries.py::test_m3_an_origin_past_the_gate_on_its_last_edge_is_refused PASSED [ 93%]
sim/tests/unit/scenario/test_deliveries.py::test_m3_an_origin_past_the_end_of_its_edge_is_refused PASSED [100%]
============================== 16 passed in 0.67s ==============================
[exit 0]
```

## Task 7: Conditions and closures

```
$ bash sim/tools/host_checks.sh sim/tests/unit/scenario/test_conditions_closures.py -vv
All checks passed!
============================= test session starts ==============================
platform linux -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0 -- /usr/local/bin/python3.12
cachedir: .pytest_cache
rootdir: /w/sim
configfile: pyproject.toml
collecting ... collected 41 items
sim/tests/unit/scenario/test_conditions_closures.py::test_windows PASSED [  2%]
sim/tests/unit/scenario/test_conditions_closures.py::test_windows_around_midnight[21:00-23:00-run0-want0] PASSED [  4%]
sim/tests/unit/scenario/test_conditions_closures.py::test_windows_around_midnight[18:00-06:00-run1-want1] PASSED [  7%]
sim/tests/unit/scenario/test_conditions_closures.py::test_windows_around_midnight[20:00-02:00-run2-want2] PASSED [  9%]
sim/tests/unit/scenario/test_conditions_closures.py::test_windows_around_midnight[23:00-01:00-run3-want3] PASSED [ 12%]
sim/tests/unit/scenario/test_conditions_closures.py::test_windows_around_midnight[00:30-02:00-run4-want4] PASSED [ 14%]
sim/tests/unit/scenario/test_conditions_closures.py::test_windows_around_midnight[03:00-05:00-run5-want5] PASSED [ 17%]
sim/tests/unit/scenario/test_conditions_closures.py::test_windows_around_midnight[04:00-05:00-run6-None] PASSED [ 19%]
sim/tests/unit/scenario/test_conditions_closures.py::test_windows_around_midnight[05:00-07:00-run7-None] PASSED [ 21%]
sim/tests/unit/scenario/test_conditions_closures.py::test_windows_around_midnight[03:00-23:30-run8-want8] PASSED [ 24%]
sim/tests/unit/scenario/test_conditions_closures.py::test_windows_around_midnight[19:30-20:30-run9-want9] PASSED [ 26%]
sim/tests/unit/scenario/test_conditions_closures.py::test_windows_around_midnight[21:00-23:00-run10-want10] PASSED [ 29%]
sim/tests/unit/scenario/test_conditions_closures.py::test_windows_around_midnight[22:00-07:00-run11-want11] PASSED [ 31%]
sim/tests/unit/scenario/test_conditions_closures.py::test_windows_around_midnight[22:00-02:00-run12-want12] PASSED [ 34%]
sim/tests/unit/scenario/test_conditions_closures.py::test_windows_around_midnight[23:00-01:00-run13-want13] PASSED [ 36%]
sim/tests/unit/scenario/test_conditions_closures.py::test_windows_around_midnight[15:00-17:00-run14-None] PASSED [ 39%]
sim/tests/unit/scenario/test_conditions_closures.py::test_the_recorded_window_does_not_depend_on_the_order_of_changes PASSED [ 41%]
sim/tests/unit/scenario/test_conditions_closures.py::test_factors_multiply PASSED [ 43%]
sim/tests/unit/scenario/test_conditions_closures.py::test_one_sign_per_original_limit_with_explicit_restore PASSED [ 46%]
sim/tests/unit/scenario/test_conditions_closures.py::test_whole_run_has_no_restore_and_a_missed_window_changes_nothing PASSED [ 48%]
sim/tests/unit/scenario/test_conditions_closures.py::test_a_factors_only_condition_records_the_whole_run PASSED [ 51%]
sim/tests/unit/scenario/test_conditions_closures.py::test_closed_edges_soft_closing_with_every_incoming_edge PASSED [ 53%]
sim/tests/unit/scenario/test_conditions_closures.py::test_closed_edges_refusals PASSED [ 56%]
sim/tests/unit/scenario/test_conditions_closures.py::test_closed_edge_crossings_are_counted PASSED [ 58%]
sim/tests/unit/scenario/test_conditions_closures.py::test_kerb_lane_closure_keeps_the_fleets_classes PASSED [ 60%]
sim/tests/unit/scenario/test_conditions_closures.py::test_a_closure_that_would_shut_an_edge_to_a_class_is_refused PASSED [ 63%]
sim/tests/unit/scenario/test_conditions_closures.py::test_closure_refusals[None-enabled0-closure golden-gate-lane is not defined for site site] PASSED [ 65%]
sim/tests/unit/scenario/test_conditions_closures.py::test_closure_refusals[file1-enabled1-closure other is not defined for site site] PASSED [ 68%]
sim/tests/unit/scenario/test_conditions_closures.py::test_closure_refusals[file2-enabled2-has one lane] PASSED [ 70%]
sim/tests/unit/scenario/test_conditions_closures.py::test_closure_refusals[file3-enabled3-approach 'south.a1' is not in the site's gates.json] PASSED [ 73%]
sim/tests/unit/scenario/test_conditions_closures.py::test_cut_connections_refused[<vehicle id="side" depart="1"><route edges="XW WJ JE"/></vehicle>-uses XW -> WJ] PASSED [ 75%]
sim/tests/unit/scenario/test_conditions_closures.py::test_cut_connections_refused[<vehicle id="left" depart="1"><route edges="WJ JN"/></vehicle>-uses WJ -> JN] PASSED [ 78%]
sim/tests/unit/scenario/test_conditions_closures.py::test_cut_connections_refused[<route id="r" edges="WJ JN"/><vehicle id="left2" depart="1" route="r"/>-uses WJ -> JN] PASSED [ 80%]
sim/tests/unit/scenario/test_conditions_closures.py::test_cut_connections_refused[<vehicle id="kerb" depart="1" departLane="0"><route edges="WJ JE"/></vehicle>-departs on the closed lane] PASSED [ 82%]
sim/tests/unit/scenario/test_conditions_closures.py::test_cut_connections_refused[<trip id="t" type="car" depart="3" from="XW" to="JE"/>-trip t \\(passenger\\) has no route from XW to JE] PASSED [ 85%]
sim/tests/unit/scenario/test_conditions_closures.py::test_cut_connections_refused[<flow id="f" type="car" begin="0" end="10" period="5"><route edges="XW WJ JE"/></flow>-f .* uses XW -> WJ] PASSED [ 87%]
sim/tests/unit/scenario/test_conditions_closures.py::test_cut_connections_refused[<flow id="g" type="car" begin="0" end="10" period="5" from="WJ" to="JN"/>-trip g .* no route from WJ] PASSED [ 90%]
sim/tests/unit/scenario/test_conditions_closures.py::test_uncut_routes_pass PASSED [ 92%]
sim/tests/unit/scenario/test_conditions_closures.py::test_the_fleets_classes_keep_the_kerb_lane PASSED [ 95%]
sim/tests/unit/scenario/test_conditions_closures.py::test_other_lanes_permissions_count PASSED [ 97%]
sim/tests/unit/scenario/test_conditions_closures.py::test_vehicle_classes_come_from_the_additional_files_too PASSED [100%]
============================== 41 passed in 0.56s ==============================
[exit 0]
```

## Task 8: The run side (every host test, then CDK tests and synth)

```
$ bash -c bash\ sim/tools/host_checks.sh\ \&\&\ bash\ infra/scripts/ci-local.sh
All checks passed!
........................................................................ [  8%]
........................................................................ [ 17%]
........................................................................ [ 26%]
........................................................................ [ 35%]
........................................................................ [ 43%]
........................................................................ [ 52%]
........................................................................ [ 61%]
........................................................................ [ 70%]
........................................................................ [ 78%]
........................................................................ [ 87%]
........................................................................ [ 96%]
..............................                                           [100%]
822 passed, 49 deselected in 76.22s (0:01:16)
$ docker pull -q node:24-bookworm-slim
docker.io/library/node:24-bookworm-slim
image digest: node@sha256:f3690d9da7fcdea20facb2f14f08cbd0f6e442164d8b4bae44f11e850597b48f
$ docker run --rm -v F:\Testing-construction\sumo-sim-kit:/src:ro -v sumo-sim-ci-local-1545:/w node:24-bookworm-slim sh -ec
  cd /src
  tar --exclude=./.git --exclude=./infra/node_modules --exclude=./infra/cdk.out -cf - . | (cd /w && tar -xf -)
  cd /w/infra
  npm ci --no-audit --no-fund
npm warn deprecated glob@10.5.0: Old versions of glob are not supported, and contain widely publicized security vulnerabilities, which have been fixed in the current version. Please update. Support for old versions may be purchased (at exorbitant rates) by contacting i@izs.me
added 313 packages in 12s
npm warn install-scripts 1 package has install scripts not yet covered by allowScripts:
npm warn install-scripts   @parcel/watcher@2.6.0 (install: node scripts/build-from-source.js)
npm warn install-scripts
npm warn install-scripts Run `npm install-scripts ls` to review, or `npm install-scripts approve <pkg>` to allow.
npm notice
npm notice New major version of npm available! 11.21.3 -> 12.2.3
npm notice Changelog: https://github.com/npm/cli/releases/tag/v12.2.3
npm notice To update run: npm install -g npm@12.2.3
npm notice
$ docker run --rm --network none -e CDK_DISABLE_CLI_TELEMETRY=true -e NO_COLOR=1 -v sumo-sim-ci-local-1545:/w -w /w/infra node:24-bookworm-slim sh -exc
  node --version
  npm --version
  env | grep -c "^AWS_" || true
  ls -d ~/.aws || true
  npm test
  npx cdk synth --quiet -c stage=dev
  node scripts/synth-summary.js cdk.out
+ node --version
v24.23.0
+ npm --version
11.21.3
+ env
+ grep -c ^AWS_
0
+ true
+ ls -d /root/.aws
ls: cannot access '/root/.aws': No such file or directory
+ true
+ npm test
> sumo-sim-infra@0.1.0 test
> jest
PASS test/config.test.ts
  stage config
    ✓ the fixture validates (4 ms)
    ✓ the committed dev config validates and carries the answers from the spec review (1 ms)
    ✓ budget.region defaults to the stage Region, and may not be us-east-1 (OQ-10, AGENTS §1) (1 ms)
    ✓ Region defaults to ap-southeast-5 when omitted (R1.2)
    ✓ us-east-1 is refused (R1.6) (1 ms)
    ✓ account: a wrong or missing value fails with the field named (case 0) (1 ms)
    ✓ account: a wrong or missing value fails with the field named (case 1) (1 ms)
    ✓ availabilityZones: a wrong or missing value fails with the field named (case 2)
    ✓ availabilityZones[1]: a wrong or missing value fails with the field named (case 3) (1 ms)
    ✓ vpcCidr: a wrong or missing value fails with the field named (case 4)
    ✓ vpcCidr: a wrong or missing value fails with the field named (case 5)
    ✓ vpcCidr: a wrong or missing value fails with the field named (case 6) (1 ms)
    ✓ network.s3PrefixListId: a wrong or missing value fails with the field named (case 7)
    ✓ cdkQualifier: a wrong or missing value fails with the field named (case 8)
    ✓ tags.owner: a wrong or missing value fails with the field named (case 9)
    ✓ github.oidcProvider: a wrong or missing value fails with the field named (case 10)
    ✓ github.oidcProvider: a wrong or missing value fails with the field named (case 11) (1 ms)
    ✓ fargateSpot: a wrong or missing value fails with the field named (case 12)
    ✓ tasks.architecture: a wrong or missing value fails with the field named (case 13)
    ✓ tasks.session: a wrong or missing value fails with the field named (case 14) (1 ms)
    ✓ tasks.session.cpu: a wrong or missing value fails with the field named (case 15)
    ✓ tasks.world: a wrong or missing value fails with the field named (case 16) (1 ms)
    ✓ tasks.smoke: a wrong or missing value fails with the field named (case 17)
    ✓ quotas.fargateSpotVcpu: a wrong or missing value fails with the field named (case 18)
    ✓ logs.retentionDays: a wrong or missing value fails with the field named (case 19) (1 ms)
    ✓ athena.bytesScannedCutoffGb: a wrong or missing value fails with the field named (case 20)
    ✓ athena.resultsExpiryDays: a wrong or missing value fails with the field named (case 21)
    ✓ budget.limitsUsd: a wrong or missing value fails with the field named (case 22) (1 ms)
    ✓ budget.email: a wrong or missing value fails with the field named (case 23)
    ✓ smoke.egressPort: a wrong or missing value fails with the field named (case 24)
    ✓ an unknown field: a wrong or missing value fails with the field named (case 25) (1 ms)
    ✓ an unknown nested field: a wrong or missing value fails with the field named (case 26)
    ✓ a missing S3 prefix-list id fails and names the README §5 lookup command (OQ-17) (1 ms)
    ✓ null is allowed for account, world size, budget email and Athena expiry
    ✓ every valid Fargate size used by the spec is accepted, including the 32 vCPU sizes
    ✓ every problem is reported at once, not only the first (1 ms)
    ✓ loadConfig refuses a file whose stage field differs from its name (12 ms)
  the study runner config (M4 design §8)
    ✓ dev carries the workflow defaults and no separate alert address
    ✓ childTimeoutSeconds 119 is refused; 120 accepts a margin of 60 (1 ms)
    ✓ refuses a margin under 60 s (1 ms)
    ✓ refuses a margin over half the timeout
    ✓ refuses a tolerance over 100 (1 ms)
    ✓ refuses six Spot retries
    ✓ refuses a retention CloudWatch lacks (1 ms)
    ✓ refuses a zero cap
    ✓ refuses an unknown workflow field (1 ms)
    ✓ refuses no workflow block
    ✓ refuses a bad alert address (1 ms)
    ✓ alerts.email and budget.email both null are refused: no one would get the alerts (1 ms)
    ✓ MaxConcurrency: the smaller quota while Spot is on, the on-demand quota while off, ÷ task vCPU, capped (R5.2) (1 ms)
PASS test/jsonata.test.ts
  the Spot path (P12)
    ✓ Catch output: StopCode SpotInterruption (6 ms)
    ✓ Catch output: stopCode SpotInterruption
    ✓ Catch output: EssentialContainerExited (exit 7)
    ✓ Catch output: States.Timeout (1 ms)
    ✓ Catch output: AmazonECS.Unknown with no Cause (1 ms)
    ✓ Catch output: a Cause that is not JSON
    ✓ the Catch keeps spot_attempt from the input (1 ms)
    ✓ AfterSpotFailure sends work back to Spot until SpotRetries (2) (2 ms)
    ✓ WaitBeforeSpot gives whole seconds in [1, 0] (495 ms)
    ✓ WaitBeforeSpot gives whole seconds in [1, 1] (532 ms)
    ✓ WaitBeforeSpot raises spot_attempt by one (1 ms)
    ✓ under repeated interruptions a child goes Spot, Spot, then on-demand (3 ms)
    ✓ the first child state follows SpotEnabled (1 ms)
  Mode (D8, R1.3, R7.7)
    ✓ start (2 ms)
    ✓ rerun -a2 (4 ms)
    ✓ rerun -a12 (1 ms)
    ✓ publish -a3 (1 ms)
    ✓ publish -a10 (5 ms)
    ✓ id ending in -a with no digits (1 ms)
    ✓ 64-character id (2 ms)
    ✓ missing id
    ✓ null id
    ✓ numeric id
    ✓ id ending in -a2 (1 ms)
    ✓ id with a quote
    ✓ upper-case id
    ✓ 65-character id
    ✓ another name (1 ms)
    ✓ name <id>-a
    ✓ name <id>-a2x (1 ms)
    ✓ name of a longer id
    ✓ name shorter than the id (1 ms)
    ✓ name <id>-a0
    ✓ name <id>-a1
    ✓ name <id>-a01 (1 ms)
    ✓ publish_only "true" (1 ms)
    ✓ publish_only false (2 ms)
    ✓ publish_only with variants_key (1 ms)
    ✓ bare name with variants_key (1 ms)
    ✓ bare name with publish_only (1 ms)
    ✓ -a7 with a start input (2 ms)
    ✓ -a2 with the -a3 list (1 ms)
    ✓ -a2 with the full list (2 ms)
    ✓ -a2 with another study's list (2 ms)
    ✓ -a2 with a null variants_key (2 ms)
    ✓ -a2 with a numeric variants_key (6 ms)
  KpiQuery, the partitions and the events
    ✓ ExecutionParameters are N quoted copies of the study id, taken from the execution context (1 ms)
    ✓ the map reads the execution study id and writes its results under studies/<id>/map-results (1 ms)
    ✓ a partition takes the table's storage descriptor with Location + study_id=<id>/ (D4)
    ✓ PartitionErrors?: no Errors (5 ms)
    ✓ PartitionErrors?: empty Errors
    ✓ PartitionErrors?: AlreadyExists only
    ✓ PartitionErrors?: another code (1 ms)
    ✓ PartitionErrors?: both
    ✓ Announce turns $summary into the event detail with numeric counts and the right status (2 ms)
    ✓ AnnounceRefused turns $audit into the same detail with status refused and no late runs (1 ms)
PASS test/compute.test.ts
  compute stack
    ✓ every guardrail passes: the task role writes only under its four prefixes (R9.1) (18 ms)
    ✓ one cluster named sumo-sim-<stage>-cluster with Container Insights off (R5.1) (5 ms)
    ✓ the task log group keeps 14 days (R5.1) (1 ms)
    ✓ only this account’s ECS tasks may assume the task and execution roles (2 ms)
    ✓ the task role has exactly the three statements of design §7, and nothing else (R6.1) (2 ms)
    ✓ the execution role can only pull this qualifier’s asset images and write the task log group (R6.2)
    ✓ no other IAM policy is attached anywhere in the stack (no construct added its own grant) (2 ms)
    ✓ the smoke task definition: smallest size, x86_64, both roles, logs to the task log group, its settings in env (R5.7, R5.8) (2 ms)
    ✓ session and world are absent while sim/Dockerfile does not exist (D5) (235 ms)
    ✓ with sim/Dockerfile, the session task runs the sim image at the session size, with no command (R5.4, R5.6) (1 ms)
    ✓ the world task is absent while tasks.world is null (R5.5, OQ-9)
    ✓ with a world size, the world task exists, is tagged launch=on-demand and uses that size (R5.5) (251 ms)
    ✓ ARM64 in config makes every task definition ARM64 (R5.8) (183 ms)
    ✓ M4: the session container's SIMKIT_DEADLINE_S is childTimeoutSeconds - deadlineMarginSeconds; the world's has none (R3.5) (161 ms)
    ✓ outputs give the cluster, log group and task definitions (2 ms)
  console.log
    lambdas/expand/Dockerfile: 124 files, 688460 bytes staged
      at Object.<anonymous> (test/workflow.test.ts:292:17)
  console.log
    lambdas/summary/Dockerfile: 124 files, 688460 bytes staged
      at Object.<anonymous> (test/workflow.test.ts:292:17)
PASS test/workflow.test.ts
  the workflow stack
    ✓ DefinitionSubstitutions supply exactly the template placeholders (7 ms)
    ✓ child timeout, Spot settings, tolerance and KpiParameterCount come from config and kpi.sql (1 ms)
    ✓ the values design §6 takes from config follow config, away from their defaults (494 ms)
    ✓ MaxConcurrency follows R5.2: the smaller quota while Spot is on, the on-demand quota off, ÷ task vCPU, capped (1029 ms)
    ✓ names start with the project prefix (R8.6) (1 ms)
    ✓ log groups: the state machine at ERROR without execution data; each Lambda its own (R8.3, R8.6, OQ-21) (3 ms)
    ✓ the state machine role holds exactly the statements of design §8 (R8.4, P13) (1 ms)
    ✓ every state machine role statement has exactly the actions and resources of design §8 (8 ms)
    ✓ every Lambda role statement has exactly the actions and resources of design §8 (R8.5) (1 ms)
    ✓ each rule targets the alerts topic, and the topic policy names exactly those three rules (5 ms)
    ✓ the Lambda roles reach only the keys their Lambdas read and write (R8.5) (1 ms)
    ✓ the three rules: failed executions of this state machine, zero valid runs with none late, late runs (R9) (1 ms)
    ✓ the topic emails the alert address, and only the three rules may publish to it
    ✓ M1's guardrails pass on the workflow stack, and every resource carries the project tags (2 ms)
    ✓ each Lambda image asset stages only the paths the root .dockerignore keeps (design §5, task 11) (403 ms)
    ✓ the outputs the sim command reads (1 ms)
  console.log
    schema_version: bigint
    status: string
    variant_id: string
    seed: bigint
    variant: struct<study_id:string,variant_id:string,seed:bigint,baseline:boolean,scenario:struct<region:string,network_version:string,population:string,site:string,window:struct<start:string,end:string>,world_id:string,condition:string>,personas:string,deliveries:array<struct<fleet:string,count:bigint,origin:string,gate:string,first_departure:string,headway_min:double>>,closures:array<struct<id:string,enabled:boolean>>,render:boolean>
    inputs: struct<network:struct<region:string,version:string,site:string,geo_referenced:boolean,sha256:map<string,string>>,world:struct<world_id:string,population_version:string,condition:string,depart_range_s:array<double>,sha256:map<string,string>,departures_before_begin:bigint>,cut:struct<session_network:string,cut:string>>
    build: struct<sumo_version:string,image_digest:string,image_digest_source:string,simkit_version:string>
    sumo: struct<model:string,sumocfg_sha256:string,run_config_sha256:string,run_config_source:string,options:map<string,string>,lateral_resolution_m:double,warmup_s:bigint,begin_s:bigint,end_s:bigint,output_path:string,e2_thresholds:struct<time_s:double,speed_mps:double,jam_m:double>,ssm:struct<device_probability:double,measures:array<string>,thresholds:map<string,double>>,ssm_results:string>
    counts: struct<loaded:bigint,inserted:bigint,running:bigint,waiting:bigint,teleports:bigint,collisions:bigint,sumo_warnings:bigint,teleport_warnings:bigint>
    tables: map<string,struct<key:string,rows:bigint,sha256:string,row_hash:string>>
    quality_gate: struct<mode:string,valid:boolean,checks:array<struct<name:string,status:string,value:double,threshold:double,reason:string>>>
    integrity_warnings: array<string>
    timing: struct<started_at_utc:string,finished_at_utc:string,sumo_wall_s:double,total_wall_s:double,real_time_factor:double,peak_rss_mb:double>
    scenario: struct<libraries:map<string,string>,generated:map<string,string>,calibrated:boolean,condition_window_s:array<bigint>,deliveries_planned:bigint,deliveries_due:bigint,closed_edge_crossings:bigint,closed_lanes:array<string>,sublane_params_active:boolean,fleet_mass_unknown:array<string>>
      at Object.<anonymous> (test/glue-table.test.ts:162:13)
PASS test/glue-table.test.ts
  Glue tables from schema files
    ✓ the fixture schema becomes a Parquet table partitioned by study_id, with every type mapped (R4.5) (869 ms)
    ✓ an unknown type fails synthesis with the file and the column named (9 ms)
    ✓ a table file must be partitioned by study_id only, and may not carry study_id as a column (1 ms)
    ✓ no schema files and no run-record schema → no tables (19 ms)
    ✓ the runs table reads JSON run records under runs/ with the OpenX JSON SerDe (OQ-6) (18 ms)
    ✓ a schema construct with no obvious Glue type fails with its path named: two non-null alternatives (1 ms)
    ✓ a schema construct with no obvious Glue type fails with its path named: a free-form object
    ✓ a schema construct with no obvious Glue type fails with its path named: a tuple of mixed types (1 ms)
    ✓ a schema construct with no obvious Glue type fails with its path named: an array without items
    ✓ a schema construct with no obvious Glue type fails with its path named: a missing $ref (1 ms)
    ✓ a schema construct with no obvious Glue type fails with its path named: allOf
    ✓ a schema construct with no obvious Glue type fails with its path named: null alone
    ✓ a recursive $ref fails instead of looping
    ✓ the repository's own schemas give the five Parquet tables plus runs, generated from M2's files (2 ms)
    ✓ every runs column type in the real run record, printed for review (12 ms)
PASS test/asl.test.ts
  the study-runner template
    ✓ every placeholder has a test value, and the substituted file parses with QueryLanguage JSONata (2 ms)
    ✓ AGENTS §7: every Task has TimeoutSeconds and a full-jitter Retry; every Map has MaxConcurrency (2 ms)
    ✓ the Distributed Map: tolerated failures, results to S3, STANDARD children, no Retry (R5.1)
    ✓ only two states have a Catch: the Spot task (States.ALL) and batchCreatePartition (AlreadyExists only) (1 ms)
    ✓ Mode: seven BadInput rules first, then publish to Audit, a variants_key to RunVariants, else Expand (D8, R7.7)
    ✓ no top-level state after Mode reads $states.input.study_id
    ✓ Refused? sends $audit.refused to AnnounceRefused and then a Fail; anything else to RegisterPartitions
    ✓ both Announce states write the counts the alert rules read (R6.6) (1 ms)
    ✓ KpiQuery binds ${KpiParameterCount} copies of the quoted study id, in the database context (R6.8) (1 ms)
    ✓ both RunTask states propagate tags, pass only the two ids, and never retry States.TaskFailed
    ✓ the only way back to Spot tests spot_interrupted and spot_attempt, through WaitBeforeSpot (P12)
    ✓ the child holds no variable, so a redrive has nothing to restore beyond state data
    ✓ the file holds no account id, Region or account-bearing ARN (1 ms)
PASS test/network.test.ts
  network stack
    ✓ every guardrail passes; the task group has no ingress and no default allow-all egress (R9.1) (3 ms)
    ✓ no NAT gateway, internet gateway, gateway attachment or egress-only gateway (R3.2)
    ✓ one VPC with the configured CIDR and two isolated subnets in the configured zones (R3.1) (6 ms)
    ✓ no route anywhere, so nothing reaches 0.0.0.0/0 or ::/0 (R3.2)
    ✓ the S3 gateway endpoint is on every route table (R3.3) (10 ms)
    ✓ three interface endpoints with private DNS: ecr.api, ecr.dkr and logs (R3.3)
    ✓ the task security group has no ingress and exactly two egress rules: 443 to the endpoints and to S3 (R3.4) (5 ms)
    ✓ the endpoint security group allows only 443 from the task security group (R3.5) (1 ms)
    ✓ the default security group loses its rules (restrictDefaultSecurityGroup)
    ✓ outputs give the subnet ids and the task security group for RunTask (1 ms)
    ✓ nothing in the stack needs a context lookup (R1.5) (67 ms)
PASS test/guardrails.test.ts
  guardrails
    ✓ every template of the dev app passes every guard (with the bootstrap stack too) (1518 ms)
    ✓ a NAT gateway is caught (1 ms)
    ✓ an internet gateway, its attachment and an egress-only gateway are caught
    ✓ a public subnet is caught (1 ms)
    ✓ a default route, IPv4 or IPv6, is caught (1 ms)
    ✓ a bucket with a Block Public Access flag off, a public ACL, or an open Allow is caught
    ✓ a bucket whose policy does not deny non-TLS requests is caught (1 ms)
    ✓ a task role that can write to inputs/* is caught, and so is s3:* or a write on the whole bucket (1 ms)
    ✓ ingress into the task security group is caught, inline or as its own resource
    ✓ endpoint ingress other than 443 from a security group is caught (1 ms)
    ✓ a security group with no inline egress (AWS default allow-all stays) is caught
    ✓ egress to 0.0.0.0/0 or ::/0 is caught (1 ms)
    ✓ a Glue crawler is caught
    ✓ checkTemplate runs every guard and labels each violation
PASS test/bootstrap.test.ts
  bootstrap stack
    ✓ "create" makes the GitHub OIDC provider for sts.amazonaws.com, with no thumbprint (R6.6, OQ-3) (841 ms)
    ✓ "import" creates no provider and trusts the one in the deploying account, with no ARN in config (OQ-3) (57 ms)
    ✓ the deploy role trusts exactly aud = sts.amazonaws.com and sub = repo:<owner>/<repo>:environment:dev (R6.3) (14 ms)
    ✓ the deploy role may only assume this qualifier’s CDK roles in this account (R6.4) (11 ms)
    ✓ the stack holds only the provider and the role, and outputs the role ARN (8 ms)
PASS test/data.test.ts
  data stack
    ✓ every guardrail passes: no public bucket, TLS enforced, no crawler (R9.1) (2 ms)
    ✓ the bucket is named sumo-sim-<account>-<region> (R4.1) (1 ms)
    ✓ with no account in config, the bucket name takes the deploying account (74 ms)
    ✓ versioning on, all four public access blocks on, SSE-S3, owner-enforced objects (R4.1) (1 ms)
    ✓ the bucket policy denies every request that is not TLS (R4.1) (1 ms)
    ✓ noncurrent versions expire after 30 days, and no other expiry unless configured (R4.1, OQ-5) (50 ms)
    ✓ the bucket is kept when the stack is deleted, and nothing empties it (R4.2, D3)
    ✓ the Glue database is sumo_sim, and there is no crawler (R4.3)
    ✓ the Athena workgroup enforces its settings, writes results under athena-results/, and cuts off at 10 GB (R4.4)
    ✓ outputs name the bucket, database and workgroup (1 ms)
PASS test/app.test.ts (6.206 s)
  the dev app
    ✓ every stack synthesizes without the bootstrap context: network, data, compute, capacity, cost (R9.2) (321 ms)
    ✓ with -c bootstrap=true the bootstrap stack is added, and only then (R6.5, R9.2)
    ✓ every stack passes every guardrail (R9.1) (3 ms)
    ✓ no stack needs a context lookup (R1.5)
    ✓ every stack uses the project qualifier sumosim (OQ-2)
    ✓ every stack is in the stage Region except the cost stack, which is in budget.region; none in us-east-1 (R1.6, OQ-10) (1 ms)
    ✓ every taggable resource carries project, stage and owner, raw CfnResources included (R2.2) (1 ms)
    ✓ every stack name, and every physical name M1 sets, starts with the sumo-sim prefix (R2.1)
    ✓ the prefix allowance accepts exactly the Step Functions log group path, and nothing else new (OQ-21, P8)
    ✓ the Glue tables are the five Parquet result tables plus runs, inside the sumo_sim database
    ✓ no account id, ARN or Region literal in lib/ or bin/ (R1.3) (5 ms)
    ✓ bin/sumo-sim.ts synthesizes the dev app as cdk synth runs it, and a bad stage fails with the file named (R1.4) (3429 ms)
PASS test/cost.test.ts
  cost stack
    ✓ the cost stack deploys to budget.region, the nearest Region that has AWS::Budgets::Budget (OQ-10) (3 ms)
    ✓ one monthly COST budget named sumo-sim-<stage>-monthly, limit = the largest configured amount (R7.1) (2 ms)
    ✓ the budget is filtered on the project tag (R7.1) (1 ms)
    ✓ two ACTUAL notifications, at USD 100 and 200, to the configured email (R7.1)
    ✓ the budget is the only resource in its stack (R7.2, D4) (1 ms)
    ✓ no cost stack is wanted when the email is null or the budget is disabled (design §9) (5 ms)
PASS test/naming.test.ts
  names and tags
    ✓ prefixes follow sumo-sim-<stage> (1 ms)
    ✓ a name part with upper case, spaces or underscores is refused (3 ms)
    ✓ the Glue database uses an underscore, because Glue forbids hyphens (1 ms)
    ✓ the bucket name is sumo-sim-<account>-<region>
    ✓ project tags carry project, stage and owner from config (1 ms)
    ✓ applyTags reaches a resource deep in the tree (614 ms)
PASS test/capacity.test.ts
  capacity stack
    ✓ fargateSpot: true associates FARGATE and FARGATE_SPOT (R5.2) (911 ms)
    ✓ fargateSpot: false associates FARGATE only (R5.2, OQ-14) (116 ms)
    ✓ the default strategy is empty, so every RunTask must name its capacity (design §8) (112 ms)
    ✓ the association is the only resource in its stack, so a Spot failure rolls back nothing else (R5.3, D4) (75 ms)
Test Suites: 14 passed, 14 total
Tests:       233 passed, 233 total
Snapshots:   0 total
Time:        8.855 s
Ran all test suites.
+ npx cdk synth --quiet -c stage=dev
WARNING No cross-stack-reference strength configured, defaulting to "strong". We recommend you set feature flag "@aws-cdk/core:defaultCrossStackReferences" to "both", then deploy everywhere, then set it to "weak". Alternatively, set it to "strong" explicitly to lock in the current producer-protecting behavior. (See: https://github.com/aws/aws-cdk/blob/main/packages/aws-cdk-lib/README.md#reference-strength) (Construct Annotations)
   Compute
   Acknowledge with 'Annotation::@aws-cdk/core:crossStackReferencesDefaultStrong'
Successfully synthesized to /w/infra/cdk.out
Supply a stack id (Network, Data, Compute, Capacity, Workflow, Cost) to display its template.
86 feature flags are not configured. Run 'cdk flags --unstable=flags' to learn more.
+ node scripts/synth-summary.js cdk.out
sumo-sim-dev-network     aws://614817374855/ap-southeast-5     17 resources
    EC2::VPC x1, EC2::Subnet x2, EC2::RouteTable x2, EC2::SubnetRouteTableAssociation x2, Custom::VpcRestrictDefaultSG x1, EC2::VPCEndpoint x4, IAM::Role x1, Lambda::Function x1, EC2::SecurityGroup x2, EC2::SecurityGroupIngress x1
sumo-sim-dev-data        aws://614817374855/ap-southeast-5     10 resources
    S3::Bucket x1, S3::BucketPolicy x1, Glue::Database x1, Athena::WorkGroup x1, Glue::Table x6
sumo-sim-dev-compute     aws://614817374855/ap-southeast-5      6 resources
    ECS::Cluster x1, Logs::LogGroup x1, IAM::Role x2, ECS::TaskDefinition x2
sumo-sim-dev-capacity    aws://614817374855/ap-southeast-5      1 resources
    ECS::ClusterCapacityProviderAssociations x1
sumo-sim-dev-workflow    aws://614817374855/ap-southeast-5     15 resources
    Logs::LogGroup x3, IAM::Role x3, Lambda::Function x2, StepFunctions::StateMachine x1, SNS::Topic x1, SNS::Subscription x1, SNS::TopicPolicy x1, Events::Rule x3
sumo-sim-dev-cost        aws://614817374855/ap-southeast-1      2 resources
    Budgets::Budget x1, CDK::Metadata x1
[exit 0]
```

## Task 8: The run side's test files, by name

```
$ bash sim/tools/host_checks.sh sim/tests/unit/scenario/test_transfer.py sim/tests/unit/test_hooks.py sim/tests/unit/test_bundles.py sim/tests/unit/test_record.py sim/tests/unit/test_assemble.py sim/tests/unit/test_import_light.py -vv
All checks passed!
============================= test session starts ==============================
platform linux -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0 -- /usr/local/bin/python3.12
cachedir: .pytest_cache
rootdir: /w/sim
configfile: pyproject.toml
collecting ... collected 67 items
sim/tests/unit/scenario/test_transfer.py::test_manifest_bytes PASSED     [  1%]
sim/tests/unit/scenario/test_transfer.py::test_needs PASSED              [  2%]
sim/tests/unit/scenario/test_transfer.py::test_fetch_loads_and_checks PASSED [  4%]
sim/tests/unit/scenario/test_transfer.py::test_fetch_refusals PASSED     [  5%]
sim/tests/unit/scenario/test_transfer.py::test_a_closure_only_baseline_loads_the_study_wide_fleet_classes PASSED [  7%]
sim/tests/unit/scenario/test_transfer.py::test_a_closure_only_baseline_fetches_the_closure_file_and_the_study_fleets PASSED [  8%]
sim/tests/unit/scenario/test_transfer.py::test_the_closure_hook_gets_the_fetched_file PASSED [ 10%]
sim/tests/unit/scenario/test_transfer.py::test_closure_side_files_missing_exit_2_never_3 PASSED [ 11%]
sim/tests/unit/scenario/test_transfer.py::test_a_manifest_that_is_not_json_exits_2 PASSED [ 13%]
sim/tests/unit/scenario/test_transfer.py::test_golden_gate_lane_stays_undefined PASSED [ 14%]
sim/tests/unit/scenario/test_transfer.py::test_personas_and_deliveries_in_a_session PASSED [ 16%]
sim/tests/unit/scenario/test_transfer.py::test_no_library_no_scenario PASSED [ 17%]
sim/tests/unit/scenario/test_transfer.py::test_the_type_check_runs_on_every_session PASSED [ 19%]
sim/tests/unit/scenario/test_transfer.py::test_the_record_carries_the_scenario PASSED [ 20%]
sim/tests/unit/test_hooks.py::test_identity_cut PASSED                   [ 22%]
sim/tests/unit/test_hooks.py::test_cut_boundary_not_installed PASSED     [ 23%]
sim/tests/unit/test_hooks.py::test_dry_condition_changes_nothing PASSED  [ 25%]
sim/tests/unit/test_hooks.py::test_other_conditions_refused PASSED       [ 26%]
sim/tests/unit/test_hooks.py::test_nothing_requested_nothing_added PASSED [ 28%]
sim/tests/unit/test_hooks.py::test_a_library_feature_without_its_library_is_refused PASSED [ 29%]
sim/tests/unit/test_hooks.py::test_m5b_hooks_write_their_files_and_report PASSED [ 31%]
sim/tests/unit/test_hooks.py::test_m5b_a_baseline_writes_personas_only PASSED [ 32%]
sim/tests/unit/test_bundles.py::test_golden_inputs_fetch PASSED          [ 34%]
sim/tests/unit/test_bundles.py::test_m5b_libraries_fetched_and_checked PASSED [ 35%]
sim/tests/unit/test_bundles.py::test_m5b_a_dry_baseline_fetches_its_persona_library_only PASSED [ 37%]
sim/tests/unit/test_bundles.py::test_m5b_libraries_come_after_the_world_checks PASSED [ 38%]
sim/tests/unit/test_bundles.py::test_variant_missing PASSED              [ 40%]
sim/tests/unit/test_bundles.py::test_variants_file_missing PASSED        [ 41%]
sim/tests/unit/test_bundles.py::test_variant_duplicated PASSED           [ 43%]
sim/tests/unit/test_bundles.py::test_variant_id_mismatch PASSED          [ 44%]
sim/tests/unit/test_bundles.py::test_variant_schema_failure PASSED       [ 46%]
sim/tests/unit/test_bundles.py::test_network_hash_mismatch PASSED        [ 47%]
sim/tests/unit/test_bundles.py::test_network_manifest_missing PASSED     [ 49%]
sim/tests/unit/test_bundles.py::test_unknown_site PASSED                 [ 50%]
sim/tests/unit/test_bundles.py::test_geo_flag_disagrees_with_network PASSED [ 52%]
sim/tests/unit/test_bundles.py::test_world_network_version_mismatch PASSED [ 53%]
sim/tests/unit/test_bundles.py::test_world_population_mismatch PASSED    [ 55%]
sim/tests/unit/test_bundles.py::test_world_condition_mismatch PASSED     [ 56%]
sim/tests/unit/test_bundles.py::test_world_missing PASSED                [ 58%]
sim/tests/unit/test_bundles.py::test_other_time_base_refused PASSED      [ 59%]
sim/tests/unit/test_bundles.py::test_window_outside_depart_range PASSED  [ 61%]
sim/tests/unit/test_bundles.py::test_post_midnight_departure_out_of_order_refused PASSED [ 62%]
sim/tests/unit/test_bundles.py::test_post_midnight_departures_sorted_by_wrapped_time_refused PASSED [ 64%]
sim/tests/unit/test_bundles.py::test_departures_before_begin_are_counted PASSED [ 65%]
sim/tests/unit/test_bundles.py::test_unsorted_routes_refused PASSED      [ 67%]
sim/tests/unit/test_bundles.py::test_probability_flows_make_the_count_unknown PASSED [ 68%]
sim/tests/unit/test_record.py::test_two_runs_differ_only_in_timing PASSED [ 70%]
sim/tests/unit/test_record.py::test_record_contents PASSED               [ 71%]
sim/tests/unit/test_record.py::test_record_is_one_json_object_on_one_line PASSED [ 73%]
sim/tests/unit/test_record.py::test_override_config_is_marked PASSED     [ 74%]
sim/tests/unit/test_record.py::test_m5b_record_carries_the_scenario PASSED [ 76%]
sim/tests/unit/test_record.py::test_an_m2_run_logs_no_scenario_line PASSED [ 77%]
sim/tests/unit/test_assemble.py::test_session_xml_matches_expected PASSED [ 79%]
sim/tests/unit/test_assemble.py::test_session_parquet_ssm_sublane_matches_expected PASSED [ 80%]
sim/tests/unit/test_assemble.py::test_same_bytes_in_two_directories PASSED [ 82%]
sim/tests/unit/test_assemble.py::test_every_generated_file_declares_its_schema PASSED [ 83%]
sim/tests/unit/test_assemble.py::test_seed_reaches_the_config PASSED     [ 85%]
sim/tests/unit/test_assemble.py::test_world_config_matches_expected PASSED [ 86%]
sim/tests/unit/test_assemble.py::test_unsupported_features_refused[changes0-MissingInput-3-libraries/manifest.json not found] PASSED [ 88%]
sim/tests/unit/test_assemble.py::test_unsupported_features_refused[changes1-MissingInput-3-libraries/manifest.json not found] PASSED [ 89%]
sim/tests/unit/test_assemble.py::test_unsupported_features_refused[changes2-InvalidInput-2-closure kerb is not defined] PASSED [ 91%]
sim/tests/unit/test_assemble.py::test_unsupported_features_refused[changes3-Unsupported-2-render] PASSED [ 92%]
sim/tests/unit/test_assemble.py::test_disabled_closure_is_fine PASSED    [ 94%]
sim/tests/unit/test_assemble.py::test_run_refuses_meso_with_exit_2 PASSED [ 95%]
sim/tests/unit/test_assemble.py::test_assemble_cli_writes_sumocfg PASSED [ 97%]
sim/tests/unit/test_import_light.py::test_light_modules_import_without_pyarrow_or_sumolib PASSED [ 98%]
sim/tests/unit/test_import_light.py::test_the_blocker_really_blocks PASSED [100%]
============================= 67 passed in 11.79s ==============================
[exit 0]
```

## Task 9: The start side: the CLI, the expand Lambda and its IAM (then CDK tests and synth)

```
$ bash -c bash\ lambdas/checks.sh\ cli\ lambdas/expand\ \&\&\ bash\ infra/scripts/ci-local.sh
== cli
............................................                             [100%]
44 passed in 1.13s
== lambdas/expand
..............................                                           [100%]
30 passed in 0.61s
$ docker pull -q node:24-bookworm-slim
docker.io/library/node:24-bookworm-slim
image digest: node@sha256:f3690d9da7fcdea20facb2f14f08cbd0f6e442164d8b4bae44f11e850597b48f
$ docker run --rm -v F:\Testing-construction\sumo-sim-kit:/src:ro -v sumo-sim-ci-local-1592:/w node:24-bookworm-slim sh -ec
  cd /src
  tar --exclude=./.git --exclude=./infra/node_modules --exclude=./infra/cdk.out -cf - . | (cd /w && tar -xf -)
  cd /w/infra
  npm ci --no-audit --no-fund
npm warn deprecated glob@10.5.0: Old versions of glob are not supported, and contain widely publicized security vulnerabilities, which have been fixed in the current version. Please update. Support for old versions may be purchased (at exorbitant rates) by contacting i@izs.me
added 313 packages in 10s
npm warn install-scripts 1 package has install scripts not yet covered by allowScripts:
npm warn install-scripts   @parcel/watcher@2.6.0 (install: node scripts/build-from-source.js)
npm warn install-scripts
npm warn install-scripts Run `npm install-scripts ls` to review, or `npm install-scripts approve <pkg>` to allow.
npm notice
npm notice New major version of npm available! 11.21.3 -> 12.2.3
npm notice Changelog: https://github.com/npm/cli/releases/tag/v12.2.3
npm notice To update run: npm install -g npm@12.2.3
npm notice
$ docker run --rm --network none -e CDK_DISABLE_CLI_TELEMETRY=true -e NO_COLOR=1 -v sumo-sim-ci-local-1592:/w -w /w/infra node:24-bookworm-slim sh -exc
  node --version
  npm --version
  env | grep -c "^AWS_" || true
  ls -d ~/.aws || true
  npm test
  npx cdk synth --quiet -c stage=dev
  node scripts/synth-summary.js cdk.out
+ node --version
v24.23.0
+ npm --version
11.21.3
+ env
+ grep -c ^AWS_
0
+ true
+ ls -d /root/.aws
ls: cannot access '/root/.aws': No such file or directory
+ true
+ npm test
> sumo-sim-infra@0.1.0 test
> jest
PASS test/config.test.ts
  stage config
    ✓ the fixture validates (5 ms)
    ✓ the committed dev config validates and carries the answers from the spec review (2 ms)
    ✓ budget.region defaults to the stage Region, and may not be us-east-1 (OQ-10, AGENTS §1) (1 ms)
    ✓ Region defaults to ap-southeast-5 when omitted (R1.2) (1 ms)
    ✓ us-east-1 is refused (R1.6)
    ✓ account: a wrong or missing value fails with the field named (case 0)
    ✓ account: a wrong or missing value fails with the field named (case 1)
    ✓ availabilityZones: a wrong or missing value fails with the field named (case 2) (1 ms)
    ✓ availabilityZones[1]: a wrong or missing value fails with the field named (case 3)
    ✓ vpcCidr: a wrong or missing value fails with the field named (case 4)
    ✓ vpcCidr: a wrong or missing value fails with the field named (case 5) (1 ms)
    ✓ vpcCidr: a wrong or missing value fails with the field named (case 6)
    ✓ network.s3PrefixListId: a wrong or missing value fails with the field named (case 7)
    ✓ cdkQualifier: a wrong or missing value fails with the field named (case 8)
    ✓ tags.owner: a wrong or missing value fails with the field named (case 9) (1 ms)
    ✓ github.oidcProvider: a wrong or missing value fails with the field named (case 10)
    ✓ github.oidcProvider: a wrong or missing value fails with the field named (case 11)
    ✓ fargateSpot: a wrong or missing value fails with the field named (case 12) (1 ms)
    ✓ tasks.architecture: a wrong or missing value fails with the field named (case 13)
    ✓ tasks.session: a wrong or missing value fails with the field named (case 14)
    ✓ tasks.session.cpu: a wrong or missing value fails with the field named (case 15) (1 ms)
    ✓ tasks.world: a wrong or missing value fails with the field named (case 16)
    ✓ tasks.smoke: a wrong or missing value fails with the field named (case 17)
    ✓ quotas.fargateSpotVcpu: a wrong or missing value fails with the field named (case 18)
    ✓ logs.retentionDays: a wrong or missing value fails with the field named (case 19) (1 ms)
    ✓ athena.bytesScannedCutoffGb: a wrong or missing value fails with the field named (case 20)
    ✓ athena.resultsExpiryDays: a wrong or missing value fails with the field named (case 21)
    ✓ budget.limitsUsd: a wrong or missing value fails with the field named (case 22)
    ✓ budget.email: a wrong or missing value fails with the field named (case 23)
    ✓ smoke.egressPort: a wrong or missing value fails with the field named (case 24) (1 ms)
    ✓ an unknown field: a wrong or missing value fails with the field named (case 25)
    ✓ an unknown nested field: a wrong or missing value fails with the field named (case 26)
    ✓ a missing S3 prefix-list id fails and names the README §5 lookup command (OQ-17) (1 ms)
    ✓ null is allowed for account, world size, budget email and Athena expiry
    ✓ every valid Fargate size used by the spec is accepted, including the 32 vCPU sizes (1 ms)
    ✓ every problem is reported at once, not only the first
    ✓ loadConfig refuses a file whose stage field differs from its name (11 ms)
  the study runner config (M4 design §8)
    ✓ dev carries the workflow defaults and no separate alert address (1 ms)
    ✓ childTimeoutSeconds 119 is refused; 120 accepts a margin of 60 (1 ms)
    ✓ refuses a margin under 60 s
    ✓ refuses a margin over half the timeout
    ✓ refuses a tolerance over 100 (1 ms)
    ✓ refuses six Spot retries
    ✓ refuses a retention CloudWatch lacks (1 ms)
    ✓ refuses a zero cap
    ✓ refuses an unknown workflow field
    ✓ refuses no workflow block (1 ms)
    ✓ refuses a bad alert address
    ✓ alerts.email and budget.email both null are refused: no one would get the alerts (1 ms)
    ✓ MaxConcurrency: the smaller quota while Spot is on, the on-demand quota while off, ÷ task vCPU, capped (R5.2) (1 ms)
PASS test/jsonata.test.ts
  the Spot path (P12)
    ✓ Catch output: StopCode SpotInterruption (5 ms)
    ✓ Catch output: stopCode SpotInterruption (1 ms)
    ✓ Catch output: EssentialContainerExited (exit 7)
    ✓ Catch output: States.Timeout
    ✓ Catch output: AmazonECS.Unknown with no Cause (1 ms)
    ✓ Catch output: a Cause that is not JSON (1 ms)
    ✓ the Catch keeps spot_attempt from the input (1 ms)
    ✓ AfterSpotFailure sends work back to Spot until SpotRetries (2) (2 ms)
    ✓ WaitBeforeSpot gives whole seconds in [1, 0] (458 ms)
    ✓ WaitBeforeSpot gives whole seconds in [1, 1] (636 ms)
    ✓ WaitBeforeSpot raises spot_attempt by one (8 ms)
    ✓ under repeated interruptions a child goes Spot, Spot, then on-demand (2 ms)
    ✓ the first child state follows SpotEnabled
  Mode (D8, R1.3, R7.7)
    ✓ start (1 ms)
    ✓ rerun -a2 (2 ms)
    ✓ rerun -a12 (1 ms)
    ✓ publish -a3 (1 ms)
    ✓ publish -a10 (4 ms)
    ✓ id ending in -a with no digits (1 ms)
    ✓ 64-character id (1 ms)
    ✓ missing id (1 ms)
    ✓ null id (1 ms)
    ✓ numeric id (1 ms)
    ✓ id ending in -a2
    ✓ id with a quote (1 ms)
    ✓ upper-case id
    ✓ 65-character id
    ✓ another name
    ✓ name <id>-a (1 ms)
    ✓ name <id>-a2x (1 ms)
    ✓ name of a longer id
    ✓ name shorter than the id
    ✓ name <id>-a0 (1 ms)
    ✓ name <id>-a1 (1 ms)
    ✓ name <id>-a01
    ✓ publish_only "true" (1 ms)
    ✓ publish_only false (1 ms)
    ✓ publish_only with variants_key
    ✓ bare name with variants_key (9 ms)
    ✓ bare name with publish_only (1 ms)
    ✓ -a7 with a start input (1 ms)
    ✓ -a2 with the -a3 list (2 ms)
    ✓ -a2 with the full list (1 ms)
    ✓ -a2 with another study's list (1 ms)
    ✓ -a2 with a null variants_key (1 ms)
    ✓ -a2 with a numeric variants_key (1 ms)
  KpiQuery, the partitions and the events
    ✓ ExecutionParameters are N quoted copies of the study id, taken from the execution context (1 ms)
    ✓ the map reads the execution study id and writes its results under studies/<id>/map-results (1 ms)
    ✓ a partition takes the table's storage descriptor with Location + study_id=<id>/ (D4)
    ✓ PartitionErrors?: no Errors (1 ms)
    ✓ PartitionErrors?: empty Errors
    ✓ PartitionErrors?: AlreadyExists only
    ✓ PartitionErrors?: another code
    ✓ PartitionErrors?: both
    ✓ Announce turns $summary into the event detail with numeric counts and the right status (2 ms)
    ✓ AnnounceRefused turns $audit into the same detail with status refused and no late runs
PASS test/compute.test.ts
  compute stack
    ✓ every guardrail passes: the task role writes only under its four prefixes (R9.1) (1 ms)
    ✓ one cluster named sumo-sim-<stage>-cluster with Container Insights off (R5.1) (6 ms)
    ✓ the task log group keeps 14 days (R5.1) (1 ms)
    ✓ only this account’s ECS tasks may assume the task and execution roles
    ✓ the task role has exactly the three statements of design §7, and nothing else (R6.1) (1 ms)
    ✓ the execution role can only pull this qualifier’s asset images and write the task log group (R6.2) (1 ms)
    ✓ no other IAM policy is attached anywhere in the stack (no construct added its own grant)
    ✓ the smoke task definition: smallest size, x86_64, both roles, logs to the task log group, its settings in env (R5.7, R5.8) (1 ms)
    ✓ session and world are absent while sim/Dockerfile does not exist (D5) (147 ms)
    ✓ with sim/Dockerfile, the session task runs the sim image at the session size, with no command (R5.4, R5.6)
    ✓ the world task is absent while tasks.world is null (R5.5, OQ-9)
    ✓ with a world size, the world task exists, is tagged launch=on-demand and uses that size (R5.5) (287 ms)
    ✓ ARM64 in config makes every task definition ARM64 (R5.8) (267 ms)
    ✓ M4: the session container's SIMKIT_DEADLINE_S is childTimeoutSeconds - deadlineMarginSeconds; the world's has none (R3.5) (122 ms)
    ✓ outputs give the cluster, log group and task definitions (2 ms)
  console.log
    schema_version: bigint
    status: string
    variant_id: string
    seed: bigint
    variant: struct<study_id:string,variant_id:string,seed:bigint,baseline:boolean,scenario:struct<region:string,network_version:string,population:string,site:string,window:struct<start:string,end:string>,world_id:string,condition:string>,personas:string,deliveries:array<struct<fleet:string,count:bigint,origin:string,gate:string,first_departure:string,headway_min:double>>,closures:array<struct<id:string,enabled:boolean>>,render:boolean>
    inputs: struct<network:struct<region:string,version:string,site:string,geo_referenced:boolean,sha256:map<string,string>>,world:struct<world_id:string,population_version:string,condition:string,depart_range_s:array<double>,sha256:map<string,string>,departures_before_begin:bigint>,cut:struct<session_network:string,cut:string>>
    build: struct<sumo_version:string,image_digest:string,image_digest_source:string,simkit_version:string>
    sumo: struct<model:string,sumocfg_sha256:string,run_config_sha256:string,run_config_source:string,options:map<string,string>,lateral_resolution_m:double,warmup_s:bigint,begin_s:bigint,end_s:bigint,output_path:string,e2_thresholds:struct<time_s:double,speed_mps:double,jam_m:double>,ssm:struct<device_probability:double,measures:array<string>,thresholds:map<string,double>>,ssm_results:string>
    counts: struct<loaded:bigint,inserted:bigint,running:bigint,waiting:bigint,teleports:bigint,collisions:bigint,sumo_warnings:bigint,teleport_warnings:bigint>
    tables: map<string,struct<key:string,rows:bigint,sha256:string,row_hash:string>>
    quality_gate: struct<mode:string,valid:boolean,checks:array<struct<name:string,status:string,value:double,threshold:double,reason:string>>>
    integrity_warnings: array<string>
    timing: struct<started_at_utc:string,finished_at_utc:string,sumo_wall_s:double,total_wall_s:double,real_time_factor:double,peak_rss_mb:double>
    scenario: struct<libraries:map<string,string>,generated:map<string,string>,calibrated:boolean,condition_window_s:array<bigint>,deliveries_planned:bigint,deliveries_due:bigint,closed_edge_crossings:bigint,closed_lanes:array<string>,sublane_params_active:boolean,fleet_mass_unknown:array<string>>
      at Object.<anonymous> (test/glue-table.test.ts:162:13)
PASS test/glue-table.test.ts
  Glue tables from schema files
    ✓ the fixture schema becomes a Parquet table partitioned by study_id, with every type mapped (R4.5) (1303 ms)
    ✓ an unknown type fails synthesis with the file and the column named (13 ms)
    ✓ a table file must be partitioned by study_id only, and may not carry study_id as a column (14 ms)
    ✓ no schema files and no run-record schema → no tables (27 ms)
    ✓ the runs table reads JSON run records under runs/ with the OpenX JSON SerDe (OQ-6) (42 ms)
    ✓ a schema construct with no obvious Glue type fails with its path named: two non-null alternatives (1 ms)
    ✓ a schema construct with no obvious Glue type fails with its path named: a free-form object (6 ms)
    ✓ a schema construct with no obvious Glue type fails with its path named: a tuple of mixed types
    ✓ a schema construct with no obvious Glue type fails with its path named: an array without items (10 ms)
    ✓ a schema construct with no obvious Glue type fails with its path named: a missing $ref (1 ms)
    ✓ a schema construct with no obvious Glue type fails with its path named: allOf
    ✓ a schema construct with no obvious Glue type fails with its path named: null alone (1 ms)
    ✓ a recursive $ref fails instead of looping
    ✓ the repository's own schemas give the five Parquet tables plus runs, generated from M2's files (12 ms)
    ✓ every runs column type in the real run record, printed for review (34 ms)
  console.log
    lambdas/expand/Dockerfile: 124 files, 688460 bytes staged
      at Object.<anonymous> (test/workflow.test.ts:292:17)
  console.log
    lambdas/summary/Dockerfile: 124 files, 688460 bytes staged
      at Object.<anonymous> (test/workflow.test.ts:292:17)
PASS test/workflow.test.ts
  the workflow stack
    ✓ DefinitionSubstitutions supply exactly the template placeholders (3 ms)
    ✓ child timeout, Spot settings, tolerance and KpiParameterCount come from config and kpi.sql (1 ms)
    ✓ the values design §6 takes from config follow config, away from their defaults (344 ms)
    ✓ MaxConcurrency follows R5.2: the smaller quota while Spot is on, the on-demand quota off, ÷ task vCPU, capped (1225 ms)
    ✓ names start with the project prefix (R8.6) (1 ms)
    ✓ log groups: the state machine at ERROR without execution data; each Lambda its own (R8.3, R8.6, OQ-21) (1 ms)
    ✓ the state machine role holds exactly the statements of design §8 (R8.4, P13) (4 ms)
    ✓ every state machine role statement has exactly the actions and resources of design §8 (14 ms)
    ✓ every Lambda role statement has exactly the actions and resources of design §8 (R8.5) (2 ms)
    ✓ each rule targets the alerts topic, and the topic policy names exactly those three rules (1 ms)
    ✓ the Lambda roles reach only the keys their Lambdas read and write (R8.5) (5 ms)
    ✓ the three rules: failed executions of this state machine, zero valid runs with none late, late runs (R9)
    ✓ the topic emails the alert address, and only the three rules may publish to it (1 ms)
    ✓ M1's guardrails pass on the workflow stack, and every resource carries the project tags (1 ms)
    ✓ each Lambda image asset stages only the paths the root .dockerignore keeps (design §5, task 11) (386 ms)
    ✓ the outputs the sim command reads
PASS test/asl.test.ts
  the study-runner template
    ✓ every placeholder has a test value, and the substituted file parses with QueryLanguage JSONata (2 ms)
    ✓ AGENTS §7: every Task has TimeoutSeconds and a full-jitter Retry; every Map has MaxConcurrency (2 ms)
    ✓ the Distributed Map: tolerated failures, results to S3, STANDARD children, no Retry (R5.1)
    ✓ only two states have a Catch: the Spot task (States.ALL) and batchCreatePartition (AlreadyExists only) (1 ms)
    ✓ Mode: seven BadInput rules first, then publish to Audit, a variants_key to RunVariants, else Expand (D8, R7.7)
    ✓ no top-level state after Mode reads $states.input.study_id
    ✓ Refused? sends $audit.refused to AnnounceRefused and then a Fail; anything else to RegisterPartitions (1 ms)
    ✓ both Announce states write the counts the alert rules read (R6.6)
    ✓ KpiQuery binds ${KpiParameterCount} copies of the quoted study id, in the database context (R6.8) (1 ms)
    ✓ both RunTask states propagate tags, pass only the two ids, and never retry States.TaskFailed (1 ms)
    ✓ the only way back to Spot tests spot_interrupted and spot_attempt, through WaitBeforeSpot (P12)
    ✓ the child holds no variable, so a redrive has nothing to restore beyond state data
    ✓ the file holds no account id, Region or account-bearing ARN (1 ms)
PASS test/network.test.ts
  network stack
    ✓ every guardrail passes; the task group has no ingress and no default allow-all egress (R9.1) (3 ms)
    ✓ no NAT gateway, internet gateway, gateway attachment or egress-only gateway (R3.2) (1 ms)
    ✓ one VPC with the configured CIDR and two isolated subnets in the configured zones (R3.1) (2 ms)
    ✓ no route anywhere, so nothing reaches 0.0.0.0/0 or ::/0 (R3.2)
    ✓ the S3 gateway endpoint is on every route table (R3.3)
    ✓ three interface endpoints with private DNS: ecr.api, ecr.dkr and logs (R3.3) (1 ms)
    ✓ the task security group has no ingress and exactly two egress rules: 443 to the endpoints and to S3 (R3.4)
    ✓ the endpoint security group allows only 443 from the task security group (R3.5) (1 ms)
    ✓ the default security group loses its rules (restrictDefaultSecurityGroup)
    ✓ outputs give the subnet ids and the task security group for RunTask (1 ms)
    ✓ nothing in the stack needs a context lookup (R1.5) (84 ms)
PASS test/guardrails.test.ts
  guardrails
    ✓ every template of the dev app passes every guard (with the bootstrap stack too) (1965 ms)
    ✓ a NAT gateway is caught (1 ms)
    ✓ an internet gateway, its attachment and an egress-only gateway are caught (3 ms)
    ✓ a public subnet is caught
    ✓ a default route, IPv4 or IPv6, is caught
    ✓ a bucket with a Block Public Access flag off, a public ACL, or an open Allow is caught (5 ms)
    ✓ a bucket whose policy does not deny non-TLS requests is caught (6 ms)
    ✓ a task role that can write to inputs/* is caught, and so is s3:* or a write on the whole bucket (1 ms)
    ✓ ingress into the task security group is caught, inline or as its own resource (1 ms)
    ✓ endpoint ingress other than 443 from a security group is caught
    ✓ a security group with no inline egress (AWS default allow-all stays) is caught
    ✓ egress to 0.0.0.0/0 or ::/0 is caught (8 ms)
    ✓ a Glue crawler is caught
    ✓ checkTemplate runs every guard and labels each violation
PASS test/data.test.ts
  data stack
    ✓ every guardrail passes: no public bucket, TLS enforced, no crawler (R9.1) (29 ms)
    ✓ the bucket is named sumo-sim-<account>-<region> (R4.1) (2 ms)
    ✓ with no account in config, the bucket name takes the deploying account (148 ms)
    ✓ versioning on, all four public access blocks on, SSE-S3, owner-enforced objects (R4.1)
    ✓ the bucket policy denies every request that is not TLS (R4.1) (4 ms)
    ✓ noncurrent versions expire after 30 days, and no other expiry unless configured (R4.1, OQ-5) (115 ms)
    ✓ the bucket is kept when the stack is deleted, and nothing empties it (R4.2, D3)
    ✓ the Glue database is sumo_sim, and there is no crawler (R4.3)
    ✓ the Athena workgroup enforces its settings, writes results under athena-results/, and cuts off at 10 GB (R4.4) (6 ms)
    ✓ outputs name the bucket, database and workgroup
PASS test/bootstrap.test.ts
  bootstrap stack
    ✓ "create" makes the GitHub OIDC provider for sts.amazonaws.com, with no thumbprint (R6.6, OQ-3) (1001 ms)
    ✓ "import" creates no provider and trusts the one in the deploying account, with no ARN in config (OQ-3) (41 ms)
    ✓ the deploy role trusts exactly aud = sts.amazonaws.com and sub = repo:<owner>/<repo>:environment:dev (R6.3) (28 ms)
    ✓ the deploy role may only assume this qualifier’s CDK roles in this account (R6.4) (29 ms)
    ✓ the stack holds only the provider and the role, and outputs the role ARN (11 ms)
PASS test/cost.test.ts
  cost stack
    ✓ the cost stack deploys to budget.region, the nearest Region that has AWS::Budgets::Budget (OQ-10) (1 ms)
    ✓ one monthly COST budget named sumo-sim-<stage>-monthly, limit = the largest configured amount (R7.1) (2 ms)
    ✓ the budget is filtered on the project tag (R7.1)
    ✓ two ACTUAL notifications, at USD 100 and 200, to the configured email (R7.1) (1 ms)
    ✓ the budget is the only resource in its stack (R7.2, D4)
    ✓ no cost stack is wanted when the email is null or the budget is disabled (design §9) (4 ms)
PASS test/app.test.ts (6.883 s)
  the dev app
    ✓ every stack synthesizes without the bootstrap context: network, data, compute, capacity, cost (R9.2) (328 ms)
    ✓ with -c bootstrap=true the bootstrap stack is added, and only then (R6.5, R9.2) (5 ms)
    ✓ every stack passes every guardrail (R9.1) (18 ms)
    ✓ no stack needs a context lookup (R1.5)
    ✓ every stack uses the project qualifier sumosim (OQ-2)
    ✓ every stack is in the stage Region except the cost stack, which is in budget.region; none in us-east-1 (R1.6, OQ-10) (1 ms)
    ✓ every taggable resource carries project, stage and owner, raw CfnResources included (R2.2) (5 ms)
    ✓ every stack name, and every physical name M1 sets, starts with the sumo-sim prefix (R2.1) (1 ms)
    ✓ the prefix allowance accepts exactly the Step Functions log group path, and nothing else new (OQ-21, P8)
    ✓ the Glue tables are the five Parquet result tables plus runs, inside the sumo_sim database
    ✓ no account id, ARN or Region literal in lib/ or bin/ (R1.3) (2 ms)
    ✓ bin/sumo-sim.ts synthesizes the dev app as cdk synth runs it, and a bad stage fails with the file named (R1.4) (3886 ms)
PASS test/naming.test.ts
  names and tags
    ✓ prefixes follow sumo-sim-<stage> (2 ms)
    ✓ a name part with upper case, spaces or underscores is refused (3 ms)
    ✓ the Glue database uses an underscore, because Glue forbids hyphens
    ✓ the bucket name is sumo-sim-<account>-<region>
    ✓ project tags carry project, stage and owner from config (1 ms)
    ✓ applyTags reaches a resource deep in the tree (629 ms)
PASS test/capacity.test.ts
  capacity stack
    ✓ fargateSpot: true associates FARGATE and FARGATE_SPOT (R5.2) (870 ms)
    ✓ fargateSpot: false associates FARGATE only (R5.2, OQ-14) (124 ms)
    ✓ the default strategy is empty, so every RunTask must name its capacity (design §8) (84 ms)
    ✓ the association is the only resource in its stack, so a Spot failure rolls back nothing else (R5.3, D4) (76 ms)
Test Suites: 14 passed, 14 total
Tests:       233 passed, 233 total
Snapshots:   0 total
Time:        9.621 s
Ran all test suites.
+ npx cdk synth --quiet -c stage=dev
WARNING No cross-stack-reference strength configured, defaulting to "strong". We recommend you set feature flag "@aws-cdk/core:defaultCrossStackReferences" to "both", then deploy everywhere, then set it to "weak". Alternatively, set it to "strong" explicitly to lock in the current producer-protecting behavior. (See: https://github.com/aws/aws-cdk/blob/main/packages/aws-cdk-lib/README.md#reference-strength) (Construct Annotations)
   Compute
   Acknowledge with 'Annotation::@aws-cdk/core:crossStackReferencesDefaultStrong'
Successfully synthesized to /w/infra/cdk.out
Supply a stack id (Network, Data, Compute, Capacity, Workflow, Cost) to display its template.
86 feature flags are not configured. Run 'cdk flags --unstable=flags' to learn more.
+ node scripts/synth-summary.js cdk.out
sumo-sim-dev-network     aws://614817374855/ap-southeast-5     17 resources
    EC2::VPC x1, EC2::Subnet x2, EC2::RouteTable x2, EC2::SubnetRouteTableAssociation x2, Custom::VpcRestrictDefaultSG x1, EC2::VPCEndpoint x4, IAM::Role x1, Lambda::Function x1, EC2::SecurityGroup x2, EC2::SecurityGroupIngress x1
sumo-sim-dev-data        aws://614817374855/ap-southeast-5     10 resources
    S3::Bucket x1, S3::BucketPolicy x1, Glue::Database x1, Athena::WorkGroup x1, Glue::Table x6
sumo-sim-dev-compute     aws://614817374855/ap-southeast-5      6 resources
    ECS::Cluster x1, Logs::LogGroup x1, IAM::Role x2, ECS::TaskDefinition x2
sumo-sim-dev-capacity    aws://614817374855/ap-southeast-5      1 resources
    ECS::ClusterCapacityProviderAssociations x1
sumo-sim-dev-workflow    aws://614817374855/ap-southeast-5     15 resources
    Logs::LogGroup x3, IAM::Role x3, Lambda::Function x2, StepFunctions::StateMachine x1, SNS::Topic x1, SNS::Subscription x1, SNS::TopicPolicy x1, Events::Rule x3
sumo-sim-dev-cost        aws://614817374855/ap-southeast-1      2 resources
    Budgets::Budget x1, CDK::Metadata x1
[exit 0]
```

## Task 10: The golden runs (golden-studies host test, then every golden test in the image)

```
$ bash -c bash\ -n\ infra/scripts/upload-golden-inputs.sh\ \&\&\ bash\ sim/tools/host_checks.sh\ sim/tests/unit/test_golden_studies.py\ -vv\ \&\&\ docker\ build\ -q\ -t\ simkit:dev\ sim\ \&\&\ docker\ run\ --rm\ --network\ none\ simkit:dev\ pytest\ -m\ golden\ -v
All checks passed!
============================= test session starts ==============================
platform linux -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0 -- /usr/local/bin/python3.12
cachedir: .pytest_cache
rootdir: /w/sim
configfile: pyproject.toml
collecting ... collected 14 items
sim/tests/unit/test_golden_studies.py::test_run_counts[golden-m4-3] PASSED [  7%]
sim/tests/unit/test_golden_studies.py::test_run_counts[golden-m4-twin-3] PASSED [ 14%]
sim/tests/unit/test_golden_studies.py::test_run_counts[golden-m4-redrive-6] PASSED [ 21%]
sim/tests/unit/test_golden_studies.py::test_run_counts[golden-m4-overload-3] PASSED [ 28%]
sim/tests/unit/test_golden_studies.py::test_run_counts[golden-m4-spot-6] PASSED [ 35%]
sim/tests/unit/test_golden_studies.py::test_run_counts[golden-m5b-4] PASSED [ 42%]
sim/tests/unit/test_golden_studies.py::test_the_twin_has_the_same_variant_ids PASSED [ 50%]
sim/tests/unit/test_golden_studies.py::test_spot_equals_redrive_apart_from_its_study_id PASSED [ 57%]
sim/tests/unit/test_golden_studies.py::test_redrive_has_three_runs_with_the_closure_on PASSED [ 64%]
sim/tests/unit/test_golden_studies.py::test_overload_uses_seeds_1_2_3_on_the_overload_world PASSED [ 71%]
sim/tests/unit/test_golden_studies.py::test_golden_m4_runs_are_the_golden_worlds_baselines PASSED [ 78%]
sim/tests/unit/test_golden_studies.py::test_golden_m5b_runs_are_the_golden_tests_runs PASSED [ 85%]
sim/tests/unit/test_golden_studies.py::test_golden_m5b_names_the_golden_fixtures_and_they_pass_their_gates PASSED [ 92%]
sim/tests/unit/test_golden_studies.py::test_the_w2_worlds_were_drawn_from_the_current_persona_fixture PASSED [100%]
============================== 14 passed in 0.72s ==============================
sha256:1c6eac4398a7415e49c7caabb6d97be4575681a5e36468d8b6cbbedc32725c71
============================= test session starts ==============================
platform linux -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0 -- /usr/local/bin/python3.12
rootdir: /opt/simkit
configfile: pyproject.toml
testpaths: tests
collecting ... collected 871 items / 822 deselected / 49 selected
tests/golden/net_build/test_net_build.py::test_testrun_on_the_committed_fixtures[clean-0] PASSED [  2%]
tests/golden/net_build/test_net_build.py::test_testrun_on_the_committed_fixtures[stuck-1] PASSED [  4%]
tests/golden/net_build/test_net_build.py::test_check_region_fills_the_district_and_the_pin PASSED [  6%]
tests/golden/net_build/test_net_build.py::test_clean_passes_every_check_and_writes_a_bundle PASSED [  8%]
tests/golden/net_build/test_net_build.py::test_the_network_is_left_hand PASSED [ 10%]
tests/golden/net_build/test_net_build.py::test_the_site_resolves_to_a_kerb_lane_sequence PASSED [ 12%]
tests/golden/net_build/test_net_build.py::test_a_second_build_is_byte_identical PASSED [ 14%]
tests/golden/net_build/test_net_build.py::test_an_existing_version_is_refused PASSED [ 16%]
tests/golden/net_build/test_net_build.py::test_each_broken_fixture_fails_exactly_its_check[island-islands] PASSED [ 18%]
tests/golden/net_build/test_net_build.py::test_each_broken_fixture_fails_exactly_its_check[dead_end-dead_ends] PASSED [ 20%]
tests/golden/net_build/test_net_build.py::test_each_broken_fixture_fails_exactly_its_check[no_connection-connections] PASSED [ 22%]
tests/golden/net_build/test_net_build.py::test_each_broken_fixture_fails_exactly_its_check[stuck-test_run] PASSED [ 24%]
tests/golden/net_build/test_net_build.py::test_a_wrong_extract_hash_stops_the_build PASSED [ 26%]
tests/golden/net_build/test_net_build.py::test_a_region_file_without_a_pin_stops_the_build PASSED [ 28%]
tests/golden/net_build/test_net_build.py::test_several_matching_relations_stop_the_lookup_and_list_them PASSED [ 30%]
tests/golden/net_build/test_net_build.py::test_an_unknown_district_stops_the_lookup PASSED [ 32%]
tests/golden/net_build/test_net_build.py::test_a_review_pack_is_produced PASSED [ 34%]
tests/golden/test_golden.py::test_same_seed_twice_is_identical PASSED    [ 36%]
tests/golden/test_golden.py::test_different_seed_changes_tripinfo PASSED [ 38%]
tests/golden/test_golden.py::test_xml_and_parquet_paths
[golden 3] XML vs Parquet: 4 differing values [('edgedata', 'distance', 2436.09, 2436.08), ('gate_queue', 'max_jam_length_in_meters', 49.5, 49.51), ('gate_queue', 'jam_length_in_meters_sum', 9563.45, 9563.46), ('gate_queue', 'max_jam_length_in_meters', 50.8, 50.81)]
PASSED           [ 40%]
tests/golden/test_golden.py::test_probe_kpis PASSED                      [ 42%]
tests/golden/test_golden.py::test_overload_is_invalid_but_completes PASSED [ 44%]
tests/golden/test_golden.py::test_meso_runs_and_is_deterministic PASSED  [ 46%]
tests/golden/test_golden.py::test_meso_routes_load_as_session_routes PASSED [ 48%]
tests/golden/test_golden.py::test_vehicle_skipped_by_real_sumo_is_exit_5 PASSED [ 51%]
tests/golden/test_golden.py::test_ssm_conflicts_table PASSED             [ 53%]
tests/golden/test_m5b.py::test_runs_complete PASSED                      [ 55%]
tests/golden/test_m5b.py::test_tripinfo_holds_the_worlds_member_types PASSED [ 57%]
tests/golden/test_m5b.py::test_due_deliveries_appear_in_tripinfo PASSED  [ 59%]
tests/golden/test_m5b.py::test_baselines_hold_no_delivery PASSED         [ 61%]
tests/golden/test_m5b.py::test_storm_speeds_drop_inside_its_window
[m5b golden] baseline=False 22:05-22:10 mean speed (m/s), dry -> storm: CG 13.11 -> 6.40, CN 13.13 -> 6.21, CS 12.73 -> 6.38, CW 12.11 -> 5.73, SC 9.82 -> 5.11, WC 9.44 -> 5.17
[m5b golden] baseline=True 22:05-22:10 mean speed (m/s), dry -> storm: CN 13.11 -> 6.20, CS 12.70 -> 6.38, CW 12.09 -> 5.73, SC 9.81 -> 5.11, WC 9.46 -> 5.26
PASSED [ 63%]
tests/golden/test_m5b.py::test_print_persona_mix
[m5b golden] dry baseline=False valid=True: delivery.golden-mixer-v0 3, persona.passenger.angry 21, persona.passenger.anxious 17, persona.passenger.careful 32, persona.passenger.dissociative 13, persona.passenger.risky 20
[m5b golden] dry baseline=True valid=True: persona.passenger.angry 21, persona.passenger.anxious 17, persona.passenger.careful 32, persona.passenger.dissociative 13, persona.passenger.risky 20
[m5b golden] golden-storm-v0 baseline=False valid=True: delivery.golden-mixer-v0 3, persona.passenger.angry 21, persona.passenger.anxious 17, persona.passenger.careful 32, persona.passenger.dissociative 13, persona.passenger.risky 20
[m5b golden] golden-storm-v0 baseline=True valid=True: persona.passenger.angry 21, persona.passenger.anxious 17, persona.passenger.careful 32, persona.passenger.dissociative 13, persona.passenger.risky 20
PASSED                  [ 65%]
tests/golden/test_m5b.py::test_world_routes_are_sorted_and_hold_no_types PASSED [ 67%]
tests/golden/test_m5b.py::test_same_routes_in_both_worlds PASSED         [ 69%]
tests/golden/test_m5b_defaults.py::test_m5b_defaults_packaged_file_equals_the_image PASSED [ 71%]
tests/golden/test_m5b_defaults.py::test_m5b_defaults_regenerate_byte_identical PASSED [ 73%]
tests/golden/test_m5b_sumo.py::test_m5b_sumo_distribution_members_seed_and_shared_stream PASSED [ 75%]
tests/golden/test_m5b_sumo.py::test_m5b_sumo_types_defined_twice_or_not_at_all_exit_1 PASSED [ 77%]
tests/golden/test_m5b_sumo.py::test_m5b_sumo_fractional_departures_and_run_edges PASSED [ 79%]
tests/golden/test_m5b_sumo.py::test_m5b_sumo_variable_speed_signs PASSED [ 81%]
tests/golden/test_m5b_sumo.py::test_m5b_sumo_rerouter_needs_edges_and_soft_closing PASSED [ 83%]
tests/golden/test_m5b_sumo.py::test_m5b_sumo_lane_closings PASSED        [ 85%]
tests/golden/test_m5b_sumo.py::test_m5b_sumo_lane_closing_cuts_a_kerb_lane_turn PASSED [ 87%]
tests/golden/test_m5b_sumo.py::test_m5b_sumo_delivery_trips PASSED       [ 89%]
tests/golden/test_m5b_sumo.py::test_m5b_sumo_delivery_on_service_roads[delivery pedestrian bicycle--truck-True-1-is not allowed on any lane of via edge] PASSED [ 91%]
tests/golden/test_m5b_sumo.py::test_m5b_sumo_delivery_on_service_roads[delivery pedestrian bicycle--truck-False-1-has no valid route] PASSED [ 93%]
tests/golden/test_m5b_sumo.py::test_m5b_sumo_delivery_on_service_roads[delivery pedestrian bicycle--delivery-True-0-] PASSED [ 95%]
tests/golden/test_m5b_sumo.py::test_m5b_sumo_delivery_on_service_roads[-delivery pedestrian bicycle-truck-False-1-is not allowed to depart] PASSED [ 97%]
tests/golden/test_m5b_sumo.py::test_m5b_sumo_traci_from_sumo_tools PASSED [100%]
===================== 49 passed, 822 deselected in 46.83s ======================
[exit 0]
```

## Task 10: check_bundles.py over every golden world, with the scenario fixtures mounted

```
$ bash -c docker\ run\ --rm\ --network\ none\ -v\ \"\$\(pwd\ -W\)/sim/tests:/s:ro\"\ -v\ \"\$\(pwd\ -W\)/sim/tools:/t:ro\"\ simkit:dev\ python\ /t/check_bundles.py\ /s/golden
net: 2 file hashes match
w1: 1 file hashes match
w1: begin 79200.0 end 80100.0; loaded 113 inserted 113 running 8 waiting 0; teleports 0; collisions 0; warnings 0
w1-overload: 1 file hashes match
w1-overload: begin 79200.0 end 80100.0; loaded 722 inserted 128 running 124 waiting 594; teleports 4; collisions 0; warnings 8
w2-dry: 1 file hashes match
w2-dry: begin 79200.0 end 80100.0; loaded 103 inserted 103 running 9 waiting 0; teleports 0; collisions 0; warnings 0
w2-storm: 1 file hashes match
w2-storm: begin 79200.0 end 80100.0; loaded 103 inserted 103 running 9 waiting 0; teleports 0; collisions 0; warnings 0
[exit 0]
```

## Task 11: CI's steps (simkit lint and unit tests, Lambda and CLI tests, CDK tests and synth, golden)

```
$ bash -c bash\ sim/tools/host_checks.sh\ \&\&\ bash\ lambdas/checks.sh\ lambdas/expand\ lambdas/summary\ cli\ \&\&\ bash\ infra/scripts/ci-local.sh\ \&\&\ docker\ build\ -t\ simkit:ci\ sim\ \&\&\ docker\ run\ --rm\ simkit:ci\ pytest\ -m\ golden
All checks passed!
........................................................................ [  8%]
........................................................................ [ 17%]
........................................................................ [ 26%]
........................................................................ [ 35%]
........................................................................ [ 43%]
........................................................................ [ 52%]
........................................................................ [ 61%]
........................................................................ [ 70%]
........................................................................ [ 78%]
........................................................................ [ 87%]
........................................................................ [ 96%]
..............................                                           [100%]
822 passed, 49 deselected in 78.83s (0:01:18)
== lambdas/expand
..............................                                           [100%]
30 passed in 0.74s
== lambdas/summary
..................................................                       [100%]
50 passed in 0.52s
== cli
............................................                             [100%]
44 passed in 1.16s
$ docker pull -q node:24-bookworm-slim
docker.io/library/node:24-bookworm-slim
image digest: node@sha256:f3690d9da7fcdea20facb2f14f08cbd0f6e442164d8b4bae44f11e850597b48f
$ docker run --rm -v F:\Testing-construction\sumo-sim-kit:/src:ro -v sumo-sim-ci-local-1677:/w node:24-bookworm-slim sh -ec
  cd /src
  tar --exclude=./.git --exclude=./infra/node_modules --exclude=./infra/cdk.out -cf - . | (cd /w && tar -xf -)
  cd /w/infra
  npm ci --no-audit --no-fund
npm warn deprecated glob@10.5.0: Old versions of glob are not supported, and contain widely publicized security vulnerabilities, which have been fixed in the current version. Please update. Support for old versions may be purchased (at exorbitant rates) by contacting i@izs.me
added 313 packages in 10s
npm warn install-scripts 1 package has install scripts not yet covered by allowScripts:
npm warn install-scripts   @parcel/watcher@2.6.0 (install: node scripts/build-from-source.js)
npm warn install-scripts
npm warn install-scripts Run `npm install-scripts ls` to review, or `npm install-scripts approve <pkg>` to allow.
npm notice
npm notice New major version of npm available! 11.21.3 -> 12.2.3
npm notice Changelog: https://github.com/npm/cli/releases/tag/v12.2.3
npm notice To update run: npm install -g npm@12.2.3
npm notice
$ docker run --rm --network none -e CDK_DISABLE_CLI_TELEMETRY=true -e NO_COLOR=1 -v sumo-sim-ci-local-1677:/w -w /w/infra node:24-bookworm-slim sh -exc
  node --version
  npm --version
  env | grep -c "^AWS_" || true
  ls -d ~/.aws || true
  npm test
  npx cdk synth --quiet -c stage=dev
  node scripts/synth-summary.js cdk.out
+ node --version
v24.23.0
+ npm --version
11.21.3
+ env
+ grep -c ^AWS_
0
+ true
+ ls -d /root/.aws
ls: cannot access '/root/.aws': No such file or directory
+ true
+ npm test
> sumo-sim-infra@0.1.0 test
> jest
PASS test/config.test.ts
  stage config
    ✓ the fixture validates (4 ms)
    ✓ the committed dev config validates and carries the answers from the spec review (1 ms)
    ✓ budget.region defaults to the stage Region, and may not be us-east-1 (OQ-10, AGENTS §1) (1 ms)
    ✓ Region defaults to ap-southeast-5 when omitted (R1.2)
    ✓ us-east-1 is refused (R1.6)
    ✓ account: a wrong or missing value fails with the field named (case 0) (1 ms)
    ✓ account: a wrong or missing value fails with the field named (case 1)
    ✓ availabilityZones: a wrong or missing value fails with the field named (case 2)
    ✓ availabilityZones[1]: a wrong or missing value fails with the field named (case 3) (1 ms)
    ✓ vpcCidr: a wrong or missing value fails with the field named (case 4)
    ✓ vpcCidr: a wrong or missing value fails with the field named (case 5) (2 ms)
    ✓ vpcCidr: a wrong or missing value fails with the field named (case 6) (1 ms)
    ✓ network.s3PrefixListId: a wrong or missing value fails with the field named (case 7)
    ✓ cdkQualifier: a wrong or missing value fails with the field named (case 8) (1 ms)
    ✓ tags.owner: a wrong or missing value fails with the field named (case 9)
    ✓ github.oidcProvider: a wrong or missing value fails with the field named (case 10) (1 ms)
    ✓ github.oidcProvider: a wrong or missing value fails with the field named (case 11)
    ✓ fargateSpot: a wrong or missing value fails with the field named (case 12) (1 ms)
    ✓ tasks.architecture: a wrong or missing value fails with the field named (case 13) (1 ms)
    ✓ tasks.session: a wrong or missing value fails with the field named (case 14)
    ✓ tasks.session.cpu: a wrong or missing value fails with the field named (case 15) (2 ms)
    ✓ tasks.world: a wrong or missing value fails with the field named (case 16) (1 ms)
    ✓ tasks.smoke: a wrong or missing value fails with the field named (case 17)
    ✓ quotas.fargateSpotVcpu: a wrong or missing value fails with the field named (case 18) (1 ms)
    ✓ logs.retentionDays: a wrong or missing value fails with the field named (case 19) (1 ms)
    ✓ athena.bytesScannedCutoffGb: a wrong or missing value fails with the field named (case 20)
    ✓ athena.resultsExpiryDays: a wrong or missing value fails with the field named (case 21) (1 ms)
    ✓ budget.limitsUsd: a wrong or missing value fails with the field named (case 22)
    ✓ budget.email: a wrong or missing value fails with the field named (case 23) (1 ms)
    ✓ smoke.egressPort: a wrong or missing value fails with the field named (case 24)
    ✓ an unknown field: a wrong or missing value fails with the field named (case 25) (1 ms)
    ✓ an unknown nested field: a wrong or missing value fails with the field named (case 26)
    ✓ a missing S3 prefix-list id fails and names the README §5 lookup command (OQ-17) (1 ms)
    ✓ null is allowed for account, world size, budget email and Athena expiry
    ✓ every valid Fargate size used by the spec is accepted, including the 32 vCPU sizes (1 ms)
    ✓ every problem is reported at once, not only the first
    ✓ loadConfig refuses a file whose stage field differs from its name (12 ms)
  the study runner config (M4 design §8)
    ✓ dev carries the workflow defaults and no separate alert address (1 ms)
    ✓ childTimeoutSeconds 119 is refused; 120 accepts a margin of 60 (1 ms)
    ✓ refuses a margin under 60 s
    ✓ refuses a margin over half the timeout (1 ms)
    ✓ refuses a tolerance over 100
    ✓ refuses six Spot retries
    ✓ refuses a retention CloudWatch lacks
    ✓ refuses a zero cap
    ✓ refuses an unknown workflow field (1 ms)
    ✓ refuses no workflow block
    ✓ refuses a bad alert address (1 ms)
    ✓ alerts.email and budget.email both null are refused: no one would get the alerts (2 ms)
    ✓ MaxConcurrency: the smaller quota while Spot is on, the on-demand quota while off, ÷ task vCPU, capped (R5.2)
PASS test/jsonata.test.ts
  the Spot path (P12)
    ✓ Catch output: StopCode SpotInterruption (5 ms)
    ✓ Catch output: stopCode SpotInterruption (1 ms)
    ✓ Catch output: EssentialContainerExited (exit 7) (1 ms)
    ✓ Catch output: States.Timeout (1 ms)
    ✓ Catch output: AmazonECS.Unknown with no Cause (1 ms)
    ✓ Catch output: a Cause that is not JSON (1 ms)
    ✓ the Catch keeps spot_attempt from the input (1 ms)
    ✓ AfterSpotFailure sends work back to Spot until SpotRetries (2) (3 ms)
    ✓ WaitBeforeSpot gives whole seconds in [1, 0] (471 ms)
    ✓ WaitBeforeSpot gives whole seconds in [1, 1] (596 ms)
    ✓ WaitBeforeSpot raises spot_attempt by one (2 ms)
    ✓ under repeated interruptions a child goes Spot, Spot, then on-demand (1 ms)
    ✓ the first child state follows SpotEnabled (1 ms)
  Mode (D8, R1.3, R7.7)
    ✓ start (7 ms)
    ✓ rerun -a2 (9 ms)
    ✓ rerun -a12 (9 ms)
    ✓ publish -a3 (2 ms)
    ✓ publish -a10 (1 ms)
    ✓ id ending in -a with no digits (1 ms)
    ✓ 64-character id (2 ms)
    ✓ missing id
    ✓ null id (1 ms)
    ✓ numeric id (1 ms)
    ✓ id ending in -a2
    ✓ id with a quote (5 ms)
    ✓ upper-case id
    ✓ 65-character id
    ✓ another name (1 ms)
    ✓ name <id>-a (3 ms)
    ✓ name <id>-a2x
    ✓ name of a longer id (1 ms)
    ✓ name shorter than the id
    ✓ name <id>-a0 (1 ms)
    ✓ name <id>-a1
    ✓ name <id>-a01 (1 ms)
    ✓ publish_only "true" (1 ms)
    ✓ publish_only false (1 ms)
    ✓ publish_only with variants_key (1 ms)
    ✓ bare name with variants_key (5 ms)
    ✓ bare name with publish_only (1 ms)
    ✓ -a7 with a start input (1 ms)
    ✓ -a2 with the -a3 list (7 ms)
    ✓ -a2 with the full list (1 ms)
    ✓ -a2 with another study's list (1 ms)
    ✓ -a2 with a null variants_key (1 ms)
    ✓ -a2 with a numeric variants_key (2 ms)
  KpiQuery, the partitions and the events
    ✓ ExecutionParameters are N quoted copies of the study id, taken from the execution context (1 ms)
    ✓ the map reads the execution study id and writes its results under studies/<id>/map-results (1 ms)
    ✓ a partition takes the table's storage descriptor with Location + study_id=<id>/ (D4)
    ✓ PartitionErrors?: no Errors (1 ms)
    ✓ PartitionErrors?: empty Errors
    ✓ PartitionErrors?: AlreadyExists only (1 ms)
    ✓ PartitionErrors?: another code (1 ms)
    ✓ PartitionErrors?: both
    ✓ Announce turns $summary into the event detail with numeric counts and the right status (1 ms)
    ✓ AnnounceRefused turns $audit into the same detail with status refused and no late runs (1 ms)
PASS test/compute.test.ts
  compute stack
    ✓ every guardrail passes: the task role writes only under its four prefixes (R9.1) (6 ms)
    ✓ one cluster named sumo-sim-<stage>-cluster with Container Insights off (R5.1) (4 ms)
    ✓ the task log group keeps 14 days (R5.1) (1 ms)
    ✓ only this account’s ECS tasks may assume the task and execution roles (1 ms)
    ✓ the task role has exactly the three statements of design §7, and nothing else (R6.1) (1 ms)
    ✓ the execution role can only pull this qualifier’s asset images and write the task log group (R6.2) (1 ms)
    ✓ no other IAM policy is attached anywhere in the stack (no construct added its own grant)
    ✓ the smoke task definition: smallest size, x86_64, both roles, logs to the task log group, its settings in env (R5.7, R5.8) (1 ms)
    ✓ session and world are absent while sim/Dockerfile does not exist (D5) (175 ms)
    ✓ with sim/Dockerfile, the session task runs the sim image at the session size, with no command (R5.4, R5.6) (1 ms)
    ✓ the world task is absent while tasks.world is null (R5.5, OQ-9)
    ✓ with a world size, the world task exists, is tagged launch=on-demand and uses that size (R5.5) (301 ms)
    ✓ ARM64 in config makes every task definition ARM64 (R5.8) (194 ms)
    ✓ M4: the session container's SIMKIT_DEADLINE_S is childTimeoutSeconds - deadlineMarginSeconds; the world's has none (R3.5) (115 ms)
    ✓ outputs give the cluster, log group and task definitions (1 ms)
  console.log
    schema_version: bigint
    status: string
    variant_id: string
    seed: bigint
    variant: struct<study_id:string,variant_id:string,seed:bigint,baseline:boolean,scenario:struct<region:string,network_version:string,population:string,site:string,window:struct<start:string,end:string>,world_id:string,condition:string>,personas:string,deliveries:array<struct<fleet:string,count:bigint,origin:string,gate:string,first_departure:string,headway_min:double>>,closures:array<struct<id:string,enabled:boolean>>,render:boolean>
    inputs: struct<network:struct<region:string,version:string,site:string,geo_referenced:boolean,sha256:map<string,string>>,world:struct<world_id:string,population_version:string,condition:string,depart_range_s:array<double>,sha256:map<string,string>,departures_before_begin:bigint>,cut:struct<session_network:string,cut:string>>
    build: struct<sumo_version:string,image_digest:string,image_digest_source:string,simkit_version:string>
    sumo: struct<model:string,sumocfg_sha256:string,run_config_sha256:string,run_config_source:string,options:map<string,string>,lateral_resolution_m:double,warmup_s:bigint,begin_s:bigint,end_s:bigint,output_path:string,e2_thresholds:struct<time_s:double,speed_mps:double,jam_m:double>,ssm:struct<device_probability:double,measures:array<string>,thresholds:map<string,double>>,ssm_results:string>
    counts: struct<loaded:bigint,inserted:bigint,running:bigint,waiting:bigint,teleports:bigint,collisions:bigint,sumo_warnings:bigint,teleport_warnings:bigint>
    tables: map<string,struct<key:string,rows:bigint,sha256:string,row_hash:string>>
    quality_gate: struct<mode:string,valid:boolean,checks:array<struct<name:string,status:string,value:double,threshold:double,reason:string>>>
    integrity_warnings: array<string>
    timing: struct<started_at_utc:string,finished_at_utc:string,sumo_wall_s:double,total_wall_s:double,real_time_factor:double,peak_rss_mb:double>
    scenario: struct<libraries:map<string,string>,generated:map<string,string>,calibrated:boolean,condition_window_s:array<bigint>,deliveries_planned:bigint,deliveries_due:bigint,closed_edge_crossings:bigint,closed_lanes:array<string>,sublane_params_active:boolean,fleet_mass_unknown:array<string>>
      at Object.<anonymous> (test/glue-table.test.ts:162:13)
PASS test/glue-table.test.ts
  Glue tables from schema files
    ✓ the fixture schema becomes a Parquet table partitioned by study_id, with every type mapped (R4.5) (1141 ms)
    ✓ an unknown type fails synthesis with the file and the column named (22 ms)
    ✓ a table file must be partitioned by study_id only, and may not carry study_id as a column (4 ms)
    ✓ no schema files and no run-record schema → no tables (30 ms)
    ✓ the runs table reads JSON run records under runs/ with the OpenX JSON SerDe (OQ-6) (52 ms)
    ✓ a schema construct with no obvious Glue type fails with its path named: two non-null alternatives (1 ms)
    ✓ a schema construct with no obvious Glue type fails with its path named: a free-form object
    ✓ a schema construct with no obvious Glue type fails with its path named: a tuple of mixed types (1 ms)
    ✓ a schema construct with no obvious Glue type fails with its path named: an array without items (1 ms)
    ✓ a schema construct with no obvious Glue type fails with its path named: a missing $ref
    ✓ a schema construct with no obvious Glue type fails with its path named: allOf
    ✓ a schema construct with no obvious Glue type fails with its path named: null alone
    ✓ a recursive $ref fails instead of looping
    ✓ the repository's own schemas give the five Parquet tables plus runs, generated from M2's files (2 ms)
    ✓ every runs column type in the real run record, printed for review (29 ms)
  console.log
    lambdas/expand/Dockerfile: 124 files, 688460 bytes staged
      at Object.<anonymous> (test/workflow.test.ts:292:17)
  console.log
    lambdas/summary/Dockerfile: 124 files, 688460 bytes staged
      at Object.<anonymous> (test/workflow.test.ts:292:17)
PASS test/workflow.test.ts
  the workflow stack
    ✓ DefinitionSubstitutions supply exactly the template placeholders (8 ms)
    ✓ child timeout, Spot settings, tolerance and KpiParameterCount come from config and kpi.sql (1 ms)
    ✓ the values design §6 takes from config follow config, away from their defaults (329 ms)
    ✓ MaxConcurrency follows R5.2: the smaller quota while Spot is on, the on-demand quota off, ÷ task vCPU, capped (1209 ms)
    ✓ names start with the project prefix (R8.6)
    ✓ log groups: the state machine at ERROR without execution data; each Lambda its own (R8.3, R8.6, OQ-21) (1 ms)
    ✓ the state machine role holds exactly the statements of design §8 (R8.4, P13) (1 ms)
    ✓ every state machine role statement has exactly the actions and resources of design §8 (14 ms)
    ✓ every Lambda role statement has exactly the actions and resources of design §8 (R8.5) (4 ms)
    ✓ each rule targets the alerts topic, and the topic policy names exactly those three rules
    ✓ the Lambda roles reach only the keys their Lambdas read and write (R8.5) (1 ms)
    ✓ the three rules: failed executions of this state machine, zero valid runs with none late, late runs (R9)
    ✓ the topic emails the alert address, and only the three rules may publish to it (1 ms)
    ✓ M1's guardrails pass on the workflow stack, and every resource carries the project tags
    ✓ each Lambda image asset stages only the paths the root .dockerignore keeps (design §5, task 11) (359 ms)
    ✓ the outputs the sim command reads
PASS test/asl.test.ts
  the study-runner template
    ✓ every placeholder has a test value, and the substituted file parses with QueryLanguage JSONata (2 ms)
    ✓ AGENTS §7: every Task has TimeoutSeconds and a full-jitter Retry; every Map has MaxConcurrency (7 ms)
    ✓ the Distributed Map: tolerated failures, results to S3, STANDARD children, no Retry (R5.1) (2 ms)
    ✓ only two states have a Catch: the Spot task (States.ALL) and batchCreatePartition (AlreadyExists only) (2 ms)
    ✓ Mode: seven BadInput rules first, then publish to Audit, a variants_key to RunVariants, else Expand (D8, R7.7)
    ✓ no top-level state after Mode reads $states.input.study_id (2 ms)
    ✓ Refused? sends $audit.refused to AnnounceRefused and then a Fail; anything else to RegisterPartitions (1 ms)
    ✓ both Announce states write the counts the alert rules read (R6.6) (1 ms)
    ✓ KpiQuery binds ${KpiParameterCount} copies of the quoted study id, in the database context (R6.8) (2 ms)
    ✓ both RunTask states propagate tags, pass only the two ids, and never retry States.TaskFailed (1 ms)
    ✓ the only way back to Spot tests spot_interrupted and spot_attempt, through WaitBeforeSpot (P12) (1 ms)
    ✓ the child holds no variable, so a redrive has nothing to restore beyond state data
    ✓ the file holds no account id, Region or account-bearing ARN (1 ms)
PASS test/guardrails.test.ts
  guardrails
    ✓ every template of the dev app passes every guard (with the bootstrap stack too) (1730 ms)
    ✓ a NAT gateway is caught
    ✓ an internet gateway, its attachment and an egress-only gateway are caught
    ✓ a public subnet is caught
    ✓ a default route, IPv4 or IPv6, is caught
    ✓ a bucket with a Block Public Access flag off, a public ACL, or an open Allow is caught (5 ms)
    ✓ a bucket whose policy does not deny non-TLS requests is caught
    ✓ a task role that can write to inputs/* is caught, and so is s3:* or a write on the whole bucket
    ✓ ingress into the task security group is caught, inline or as its own resource (1 ms)
    ✓ endpoint ingress other than 443 from a security group is caught
    ✓ a security group with no inline egress (AWS default allow-all stays) is caught (1 ms)
    ✓ egress to 0.0.0.0/0 or ::/0 is caught
    ✓ a Glue crawler is caught
    ✓ checkTemplate runs every guard and labels each violation
PASS test/network.test.ts
  network stack
    ✓ every guardrail passes; the task group has no ingress and no default allow-all egress (R9.1) (3 ms)
    ✓ no NAT gateway, internet gateway, gateway attachment or egress-only gateway (R3.2) (1 ms)
    ✓ one VPC with the configured CIDR and two isolated subnets in the configured zones (R3.1) (5 ms)
    ✓ no route anywhere, so nothing reaches 0.0.0.0/0 or ::/0 (R3.2)
    ✓ the S3 gateway endpoint is on every route table (R3.3) (2 ms)
    ✓ three interface endpoints with private DNS: ecr.api, ecr.dkr and logs (R3.3) (1 ms)
    ✓ the task security group has no ingress and exactly two egress rules: 443 to the endpoints and to S3 (R3.4) (1 ms)
    ✓ the endpoint security group allows only 443 from the task security group (R3.5) (16 ms)
    ✓ the default security group loses its rules (restrictDefaultSecurityGroup)
    ✓ outputs give the subnet ids and the task security group for RunTask (2 ms)
    ✓ nothing in the stack needs a context lookup (R1.5) (100 ms)
PASS test/bootstrap.test.ts
  bootstrap stack
    ✓ "create" makes the GitHub OIDC provider for sts.amazonaws.com, with no thumbprint (R6.6, OQ-3) (1210 ms)
    ✓ "import" creates no provider and trusts the one in the deploying account, with no ARN in config (OQ-3) (19 ms)
    ✓ the deploy role trusts exactly aud = sts.amazonaws.com and sub = repo:<owner>/<repo>:environment:dev (R6.3) (14 ms)
    ✓ the deploy role may only assume this qualifier’s CDK roles in this account (R6.4) (9 ms)
    ✓ the stack holds only the provider and the role, and outputs the role ARN (7 ms)
PASS test/data.test.ts
  data stack
    ✓ every guardrail passes: no public bucket, TLS enforced, no crawler (R9.1) (2 ms)
    ✓ the bucket is named sumo-sim-<account>-<region> (R4.1) (2 ms)
    ✓ with no account in config, the bucket name takes the deploying account (80 ms)
    ✓ versioning on, all four public access blocks on, SSE-S3, owner-enforced objects (R4.1)
    ✓ the bucket policy denies every request that is not TLS (R4.1) (1 ms)
    ✓ noncurrent versions expire after 30 days, and no other expiry unless configured (R4.1, OQ-5) (60 ms)
    ✓ the bucket is kept when the stack is deleted, and nothing empties it (R4.2, D3) (1 ms)
    ✓ the Glue database is sumo_sim, and there is no crawler (R4.3)
    ✓ the Athena workgroup enforces its settings, writes results under athena-results/, and cuts off at 10 GB (R4.4) (4 ms)
    ✓ outputs name the bucket, database and workgroup (1 ms)
PASS test/app.test.ts (6.045 s)
  the dev app
    ✓ every stack synthesizes without the bootstrap context: network, data, compute, capacity, cost (R9.2) (170 ms)
    ✓ with -c bootstrap=true the bootstrap stack is added, and only then (R6.5, R9.2) (1 ms)
    ✓ every stack passes every guardrail (R9.1) (2 ms)
    ✓ no stack needs a context lookup (R1.5) (1 ms)
    ✓ every stack uses the project qualifier sumosim (OQ-2) (1 ms)
    ✓ every stack is in the stage Region except the cost stack, which is in budget.region; none in us-east-1 (R1.6, OQ-10) (1 ms)
    ✓ every taggable resource carries project, stage and owner, raw CfnResources included (R2.2) (1 ms)
    ✓ every stack name, and every physical name M1 sets, starts with the sumo-sim prefix (R2.1) (1 ms)
    ✓ the prefix allowance accepts exactly the Step Functions log group path, and nothing else new (OQ-21, P8)
    ✓ the Glue tables are the five Parquet result tables plus runs, inside the sumo_sim database
    ✓ no account id, ARN or Region literal in lib/ or bin/ (R1.3) (3 ms)
    ✓ bin/sumo-sim.ts synthesizes the dev app as cdk synth runs it, and a bad stage fails with the file named (R1.4) (3313 ms)
PASS test/naming.test.ts
  names and tags
    ✓ prefixes follow sumo-sim-<stage> (3 ms)
    ✓ a name part with upper case, spaces or underscores is refused (9 ms)
    ✓ the Glue database uses an underscore, because Glue forbids hyphens
    ✓ the bucket name is sumo-sim-<account>-<region>
    ✓ project tags carry project, stage and owner from config (2 ms)
    ✓ applyTags reaches a resource deep in the tree (806 ms)
PASS test/cost.test.ts
  cost stack
    ✓ the cost stack deploys to budget.region, the nearest Region that has AWS::Budgets::Budget (OQ-10) (2 ms)
    ✓ one monthly COST budget named sumo-sim-<stage>-monthly, limit = the largest configured amount (R7.1) (2 ms)
    ✓ the budget is filtered on the project tag (R7.1)
    ✓ two ACTUAL notifications, at USD 100 and 200, to the configured email (R7.1) (1 ms)
    ✓ the budget is the only resource in its stack (R7.2, D4)
    ✓ no cost stack is wanted when the email is null or the budget is disabled (design §9) (5 ms)
PASS test/capacity.test.ts
  capacity stack
    ✓ fargateSpot: true associates FARGATE and FARGATE_SPOT (R5.2) (1122 ms)
    ✓ fargateSpot: false associates FARGATE only (R5.2, OQ-14) (103 ms)
    ✓ the default strategy is empty, so every RunTask must name its capacity (design §8) (78 ms)
    ✓ the association is the only resource in its stack, so a Spot failure rolls back nothing else (R5.3, D4) (82 ms)
Test Suites: 14 passed, 14 total
Tests:       233 passed, 233 total
Snapshots:   0 total
Time:        9.44 s
Ran all test suites.
+ npx cdk synth --quiet -c stage=dev
WARNING No cross-stack-reference strength configured, defaulting to "strong". We recommend you set feature flag "@aws-cdk/core:defaultCrossStackReferences" to "both", then deploy everywhere, then set it to "weak". Alternatively, set it to "strong" explicitly to lock in the current producer-protecting behavior. (See: https://github.com/aws/aws-cdk/blob/main/packages/aws-cdk-lib/README.md#reference-strength) (Construct Annotations)
   Compute
   Acknowledge with 'Annotation::@aws-cdk/core:crossStackReferencesDefaultStrong'
Successfully synthesized to /w/infra/cdk.out
Supply a stack id (Network, Data, Compute, Capacity, Workflow, Cost) to display its template.
86 feature flags are not configured. Run 'cdk flags --unstable=flags' to learn more.
+ node scripts/synth-summary.js cdk.out
sumo-sim-dev-network     aws://614817374855/ap-southeast-5     17 resources
    EC2::VPC x1, EC2::Subnet x2, EC2::RouteTable x2, EC2::SubnetRouteTableAssociation x2, Custom::VpcRestrictDefaultSG x1, EC2::VPCEndpoint x4, IAM::Role x1, Lambda::Function x1, EC2::SecurityGroup x2, EC2::SecurityGroupIngress x1
sumo-sim-dev-data        aws://614817374855/ap-southeast-5     10 resources
    S3::Bucket x1, S3::BucketPolicy x1, Glue::Database x1, Athena::WorkGroup x1, Glue::Table x6
sumo-sim-dev-compute     aws://614817374855/ap-southeast-5      6 resources
    ECS::Cluster x1, Logs::LogGroup x1, IAM::Role x2, ECS::TaskDefinition x2
sumo-sim-dev-capacity    aws://614817374855/ap-southeast-5      1 resources
    ECS::ClusterCapacityProviderAssociations x1
sumo-sim-dev-workflow    aws://614817374855/ap-southeast-5     15 resources
    Logs::LogGroup x3, IAM::Role x3, Lambda::Function x2, StepFunctions::StateMachine x1, SNS::Topic x1, SNS::Subscription x1, SNS::TopicPolicy x1, Events::Rule x3
sumo-sim-dev-cost        aws://614817374855/ap-southeast-1      2 resources
    Budgets::Budget x1, CDK::Metadata x1
#0 building with "desktop-linux" instance using docker driver
#1 [internal] load build definition from Dockerfile
#1 transferring dockerfile: 1.58kB done
#1 DONE 0.3s
#2 [internal] load metadata for docker.io/library/python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016
#2 DONE 0.5s
#3 [internal] load .dockerignore
#3 transferring context: 136B done
#3 DONE 0.2s
#4 [internal] load build context
#4 DONE 0.0s
#5 [1/9] FROM docker.io/library/python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016
#5 resolve docker.io/library/python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016
#5 resolve docker.io/library/python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016 0.5s done
#5 DONE 0.6s
#4 [internal] load build context
#4 transferring context: 1.91MB 0.2s done
#4 DONE 1.1s
#6 [2/9] RUN apt-get update  && apt-get install -y --no-install-recommends libx11-6 libxext6 libxrender1 libgl1 libatomic1 libexpat1       osmium-tool  && rm -rf /var/lib/apt/lists/*
#6 CACHED
#7 [3/9] WORKDIR /opt/simkit
#7 CACHED
#8 [4/9] COPY requirements.lock ./
#8 CACHED
#9 [5/9] RUN pip install --require-hashes --only-binary=:all: --no-deps -r requirements.lock
#9 CACHED
#10 [6/9] COPY pyproject.toml ./
#10 CACHED
#11 [7/9] COPY simkit ./simkit
#11 CACHED
#12 [8/9] COPY tests ./tests
#12 CACHED
#13 [9/9] RUN pip install --no-deps --no-build-isolation .  && useradd --create-home --uid 10001 simkit
#13 CACHED
#14 exporting to image
#14 exporting layers done
#14 exporting manifest sha256:dea85a9d1dfbdba828c4adef0e6bc023410e78bb32f60da4d8f0b67967b684d1 0.1s done
#14 exporting config sha256:990408007abf0d41017dd76fa3132077f2de565d853fe526fb24eadabc31a77e
#14 exporting config sha256:990408007abf0d41017dd76fa3132077f2de565d853fe526fb24eadabc31a77e 0.1s done
#14 exporting attestation manifest sha256:ffc1fa5e6bffff0ece063b8a2ac02f97b9f6ade26f369a6872c81637823782b5
#14 exporting attestation manifest sha256:ffc1fa5e6bffff0ece063b8a2ac02f97b9f6ade26f369a6872c81637823782b5 0.5s done
#14 exporting manifest list sha256:0f74acee486b5d17563ddfe84b3f724ff10b42dbda45f057e078eadb7561a5e8
#14 exporting manifest list sha256:0f74acee486b5d17563ddfe84b3f724ff10b42dbda45f057e078eadb7561a5e8 0.4s done
#14 naming to docker.io/library/simkit:ci
#14 naming to docker.io/library/simkit:ci 0.1s done
#14 unpacking to docker.io/library/simkit:ci 0.1s done
#14 DONE 1.9s
 [33m1 warning found (use docker --debug to expand):
[0m - FromPlatformFlagConstDisallowed: FROM --platform flag should not use constant value "linux/amd64" (line 4)
View build details: docker-desktop://dashboard/build/desktop-linux/desktop-linux/zj98cy1r0tl32p9gnufiyuea4
============================= test session starts ==============================
platform linux -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0
rootdir: /opt/simkit
configfile: pyproject.toml
testpaths: tests
collected 871 items / 822 deselected / 49 selected
tests/golden/net_build/test_net_build.py .................               [ 34%]
tests/golden/test_golden.py ..
[golden 3] XML vs Parquet: 4 differing values [('edgedata', 'distance', 2436.09, 2436.08), ('gate_queue', 'max_jam_length_in_meters', 49.5, 49.51), ('gate_queue', 'jam_length_in_meters_sum', 9563.45, 9563.46), ('gate_queue', 'max_jam_length_in_meters', 50.8, 50.81)]
.......                                    [ 53%]
tests/golden/test_m5b.py ....
[m5b golden] baseline=False 22:05-22:10 mean speed (m/s), dry -> storm: CG 13.11 -> 6.40, CN 13.13 -> 6.21, CS 12.73 -> 6.38, CW 12.11 -> 5.73, SC 9.82 -> 5.11, WC 9.44 -> 5.17
[m5b golden] baseline=True 22:05-22:10 mean speed (m/s), dry -> storm: CN 13.11 -> 6.20, CS 12.70 -> 6.38, CW 12.09 -> 5.73, SC 9.81 -> 5.11, WC 9.46 -> 5.26
.
[m5b golden] dry baseline=False valid=True: delivery.golden-mixer-v0 3, persona.passenger.angry 21, persona.passenger.anxious 17, persona.passenger.careful 32, persona.passenger.dissociative 13, persona.passenger.risky 20
[m5b golden] dry baseline=True valid=True: persona.passenger.angry 21, persona.passenger.anxious 17, persona.passenger.careful 32, persona.passenger.dissociative 13, persona.passenger.risky 20
[m5b golden] golden-storm-v0 baseline=False valid=True: delivery.golden-mixer-v0 3, persona.passenger.angry 21, persona.passenger.anxious 17, persona.passenger.careful 32, persona.passenger.dissociative 13, persona.passenger.risky 20
[m5b golden] golden-storm-v0 baseline=True valid=True: persona.passenger.angry 21, persona.passenger.anxious 17, persona.passenger.careful 32, persona.passenger.dissociative 13, persona.passenger.risky 20
...                                        [ 69%]
tests/golden/test_m5b_defaults.py ..                                     [ 73%]
tests/golden/test_m5b_sumo.py .............                              [100%]
===================== 49 passed, 822 deselected in 45.95s ======================
[exit 0]
```

## Extra: M4's post-merge check (check_golden_m4.sh), with the w2 worlds in the store

```
$ bash sim/tools/check_golden_m4.sh
$ docker build -t simkit:ci sim
sha256:9b2e98f014d9ae18dc727c902083abdeff3e1d775a3b35f87c98f64ab095adc7
$ docker run --rm --network none -v <repo>:/w:ro simkit:ci python /w/sim/tools/check_golden_m4.py /w
golden-m4 266e04d88cf1 seed 1 closures []: exit 0, valid True
golden-m4 bf4ed23afb8a seed 3 closures []: exit 0, valid True
golden-m4 e80119dedb04 seed 2 closures []: exit 0, valid True
golden-m4-twin 266e04d88cf1 seed 1 closures []: exit 0, valid True
golden-m4-twin bf4ed23afb8a seed 3 closures []: exit 0, valid True
golden-m4-twin e80119dedb04 seed 2 closures []: exit 0, valid True
golden-m4-redrive 138081d54ad0 seed 1 closures [True]: exit 2, valid None
golden-m4-redrive 81446bd6b0cd seed 3 closures [False]: exit 0, valid True
golden-m4-redrive b2ad0a0f2c40 seed 2 closures [True]: exit 2, valid None
golden-m4-redrive e76b07157b00 seed 1 closures [False]: exit 0, valid True
golden-m4-redrive f135d53b41b8 seed 3 closures [True]: exit 2, valid None
golden-m4-redrive f9d12e5d7c37 seed 2 closures [False]: exit 0, valid True
golden-m4-overload 54291de66ff5 seed 1 closures []: exit 0, valid False
golden-m4-overload 633d4a92d872 seed 2 closures []: exit 0, valid False
golden-m4-overload 917416ff6f4d seed 3 closures []: exit 0, valid False
PASS  golden-m4 seed 1 exits 0 and is valid
PASS  golden-m4 seed 3 exits 0 and is valid
PASS  golden-m4 seed 2 exits 0 and is valid
PASS  golden-m4-redrive seed 1 closure on exits 2 with no record
PASS  golden-m4-redrive seed 3 closure off exits 0 and is valid
PASS  golden-m4-redrive seed 2 closure on exits 2 with no record
PASS  golden-m4-redrive seed 1 closure off exits 0 and is valid
PASS  golden-m4-redrive seed 3 closure on exits 2 with no record
PASS  golden-m4-redrive seed 2 closure off exits 0 and is valid
PASS  golden-m4-overload seed 1 completes and is invalid
PASS  golden-m4-overload seed 2 completes and is invalid
PASS  golden-m4-overload seed 3 completes and is invalid
PASS  golden-m4 266e04d88cf1 tripinfo: record rows 113 = Parquet 113
PASS  golden-m4 266e04d88cf1 edgedata: record rows 36 = Parquet 36
PASS  golden-m4 266e04d88cf1 gate_queue: record rows 3 = Parquet 3
PASS  golden-m4 266e04d88cf1 stats: record rows 1 = Parquet 1
PASS  golden-m4 266e04d88cf1: no conflicts table with SSM off
PASS  golden-m4 bf4ed23afb8a tripinfo: record rows 113 = Parquet 113
PASS  golden-m4 bf4ed23afb8a edgedata: record rows 36 = Parquet 36
PASS  golden-m4 bf4ed23afb8a gate_queue: record rows 3 = Parquet 3
PASS  golden-m4 bf4ed23afb8a stats: record rows 1 = Parquet 1
PASS  golden-m4 bf4ed23afb8a: no conflicts table with SSM off
PASS  golden-m4 e80119dedb04 tripinfo: record rows 113 = Parquet 113
PASS  golden-m4 e80119dedb04 edgedata: record rows 36 = Parquet 36
PASS  golden-m4 e80119dedb04 gate_queue: record rows 3 = Parquet 3
PASS  golden-m4 e80119dedb04 stats: record rows 1 = Parquet 1
PASS  golden-m4 e80119dedb04: no conflicts table with SSM off
PASS  golden-m4-twin 266e04d88cf1 tripinfo: record rows 113 = Parquet 113
PASS  golden-m4-twin 266e04d88cf1 edgedata: record rows 36 = Parquet 36
PASS  golden-m4-twin 266e04d88cf1 gate_queue: record rows 3 = Parquet 3
PASS  golden-m4-twin 266e04d88cf1 stats: record rows 1 = Parquet 1
PASS  golden-m4-twin 266e04d88cf1: no conflicts table with SSM off
PASS  golden-m4-twin bf4ed23afb8a tripinfo: record rows 113 = Parquet 113
PASS  golden-m4-twin bf4ed23afb8a edgedata: record rows 36 = Parquet 36
PASS  golden-m4-twin bf4ed23afb8a gate_queue: record rows 3 = Parquet 3
PASS  golden-m4-twin bf4ed23afb8a stats: record rows 1 = Parquet 1
PASS  golden-m4-twin bf4ed23afb8a: no conflicts table with SSM off
PASS  golden-m4-twin e80119dedb04 tripinfo: record rows 113 = Parquet 113
PASS  golden-m4-twin e80119dedb04 edgedata: record rows 36 = Parquet 36
PASS  golden-m4-twin e80119dedb04 gate_queue: record rows 3 = Parquet 3
PASS  golden-m4-twin e80119dedb04 stats: record rows 1 = Parquet 1
PASS  golden-m4-twin e80119dedb04: no conflicts table with SSM off
PASS  golden-m4-redrive 81446bd6b0cd tripinfo: record rows 113 = Parquet 113
PASS  golden-m4-redrive 81446bd6b0cd edgedata: record rows 36 = Parquet 36
PASS  golden-m4-redrive 81446bd6b0cd gate_queue: record rows 3 = Parquet 3
PASS  golden-m4-redrive 81446bd6b0cd stats: record rows 1 = Parquet 1
PASS  golden-m4-redrive 81446bd6b0cd: no conflicts table with SSM off
PASS  golden-m4-redrive e76b07157b00 tripinfo: record rows 113 = Parquet 113
PASS  golden-m4-redrive e76b07157b00 edgedata: record rows 36 = Parquet 36
PASS  golden-m4-redrive e76b07157b00 gate_queue: record rows 3 = Parquet 3
PASS  golden-m4-redrive e76b07157b00 stats: record rows 1 = Parquet 1
PASS  golden-m4-redrive e76b07157b00: no conflicts table with SSM off
PASS  golden-m4-redrive f9d12e5d7c37 tripinfo: record rows 113 = Parquet 113
PASS  golden-m4-redrive f9d12e5d7c37 edgedata: record rows 36 = Parquet 36
PASS  golden-m4-redrive f9d12e5d7c37 gate_queue: record rows 3 = Parquet 3
PASS  golden-m4-redrive f9d12e5d7c37 stats: record rows 1 = Parquet 1
PASS  golden-m4-redrive f9d12e5d7c37: no conflicts table with SSM off
PASS  golden-m4-overload 54291de66ff5 tripinfo: record rows 128 = Parquet 128
PASS  golden-m4-overload 54291de66ff5 edgedata: record rows 36 = Parquet 36
PASS  golden-m4-overload 54291de66ff5 gate_queue: record rows 3 = Parquet 3
PASS  golden-m4-overload 54291de66ff5 stats: record rows 1 = Parquet 1
PASS  golden-m4-overload 54291de66ff5: no conflicts table with SSM off
PASS  golden-m4-overload 633d4a92d872 tripinfo: record rows 128 = Parquet 128
PASS  golden-m4-overload 633d4a92d872 edgedata: record rows 36 = Parquet 36
PASS  golden-m4-overload 633d4a92d872 gate_queue: record rows 3 = Parquet 3
PASS  golden-m4-overload 633d4a92d872 stats: record rows 1 = Parquet 1
PASS  golden-m4-overload 633d4a92d872: no conflicts table with SSM off
PASS  golden-m4-overload 917416ff6f4d tripinfo: record rows 128 = Parquet 128
PASS  golden-m4-overload 917416ff6f4d edgedata: record rows 36 = Parquet 36
PASS  golden-m4-overload 917416ff6f4d gate_queue: record rows 3 = Parquet 3
PASS  golden-m4-overload 917416ff6f4d stats: record rows 1 = Parquet 1
PASS  golden-m4-overload 917416ff6f4d: no conflicts table with SSM off
PASS  twin 266e04d88cf1 tripinfo: byte-identical Parquet
PASS  twin 266e04d88cf1 edgedata: byte-identical Parquet
PASS  twin 266e04d88cf1 gate_queue: byte-identical Parquet
PASS  twin 266e04d88cf1 stats: byte-identical Parquet
twin 266e04d88cf1: record fields that differ: ['study_id', 'tables.edgedata.key', 'tables.gate_queue.key', 'tables.stats.key', 'tables.tripinfo.key', 'timing', 'variant.study_id']
PASS  twin 266e04d88cf1: records differ only in study_id, variant.study_id, tables.<t>.key and timing
PASS  twin bf4ed23afb8a tripinfo: byte-identical Parquet
PASS  twin bf4ed23afb8a edgedata: byte-identical Parquet
PASS  twin bf4ed23afb8a gate_queue: byte-identical Parquet
PASS  twin bf4ed23afb8a stats: byte-identical Parquet
twin bf4ed23afb8a: record fields that differ: ['study_id', 'tables.edgedata.key', 'tables.gate_queue.key', 'tables.stats.key', 'tables.tripinfo.key', 'timing', 'variant.study_id']
PASS  twin bf4ed23afb8a: records differ only in study_id, variant.study_id, tables.<t>.key and timing
PASS  twin e80119dedb04 tripinfo: byte-identical Parquet
PASS  twin e80119dedb04 edgedata: byte-identical Parquet
PASS  twin e80119dedb04 gate_queue: byte-identical Parquet
PASS  twin e80119dedb04 stats: byte-identical Parquet
twin e80119dedb04: record fields that differ: ['study_id', 'tables.edgedata.key', 'tables.gate_queue.key', 'tables.stats.key', 'tables.tripinfo.key', 'timing', 'variant.study_id']
PASS  twin e80119dedb04: records differ only in study_id, variant.study_id, tables.<t>.key and timing
golden-m4 seed 1 tripinfo: {'rows': 113, 'unfinished': 8, 'null_vtype': 0, 'null_depart_delay': 0, 'null_time_loss': 0}
PASS  golden-m4 seed 1 tripinfo: 113 rows, 8 unfinished, no null vtype, depart_delay or time_loss
golden-m4-overload seed 1 tripinfo: {'rows': 128, 'unfinished': 124, 'null_vtype': 0, 'null_depart_delay': 0, 'null_time_loss': 0}
PASS  golden-m4-overload seed 1 tripinfo: 128 rows, 124 unfinished
timeLoss case blocker: depart 0.00 departDelay 0.00 duration 137.00 timeLoss 6.32
timeLoss case late: depart 64.00 departDelay 63.00 duration 85.00 timeLoss 7.72
timeLoss case free: depart 300.00 departDelay 0.00 duration 78.00 timeLoss 6.16
PASS  the held vehicle's timeLoss is well below its departDelay: timeLoss leaves out departDelay
PASS  the held vehicle loses about as much time on the road as the free one
ALL PASS
[exit 0]
```

## Post-merge checks on AWS (design §14, "Post-merge" row; 9 Dec 2026)

Ahmad ran these on the agent host (`ip-172-31-12-177`) as the Linux user `sumo-deploy`, with his own `aws login --remote`, after the first successful `deploy-dev` (run 48268291077). Each block is his pasted output. Claude Code ran no AWS. The M4 post-merge studies ran in the same session.

The CLI's commit and environment, read after the checks:

```
sumo-deploy@ip-172-31-12-177:~/sumo-sim-kit$ git -C ~/sumo-sim-kit log -1 --format='%h %s'; python3 --version
~/.venvs/sim/bin/pip list 2>/dev/null | grep -iE '^(boto3|botocore|awscrt) '
a4818ee Merge pull request #52 from Toqqohsem/fix/m1-oidc-immutable-subject
Python 3.12.3
awscrt            0.38.0
boto3             1.44.18
botocore          1.44.21
```

The shell was set up once for both modules' checks (these blocks use only `PATH` and `AWS_REGION` from it):

```
sumo-deploy@ip-172-31-12-177:~/sumo-sim-kit$ cd ~/sumo-sim-kit && export PATH="$HOME/.venvs/sim/bin:$PATH" AWS_REGION=ap-southeast-5
B=sumo-sim-614817374855-ap-southeast-5
SM=arn:aws:states:ap-southeast-5:614817374855:stateMachine:sumo-sim-dev-study-runner
X=arn:aws:states:ap-southeast-5:614817374855:execution:sumo-sim-dev-study-runner:golden-m4
```

**Upload the w2 worlds.** `infra/scripts/upload-golden-inputs.sh dev` ran once, for M4's inputs and M5b's together. Its w2 lines:

```
uploaded s3://sumo-sim-614817374855-ap-southeast-5/worlds/golden-w2-dry/manifest.json
uploaded s3://sumo-sim-614817374855-ap-southeast-5/worlds/golden-w2-dry/routes.rou.xml.gz
uploaded s3://sumo-sim-614817374855-ap-southeast-5/worlds/golden-w2-storm/manifest.json
uploaded s3://sumo-sim-614817374855-ap-southeast-5/worlds/golden-w2-storm/routes.rou.xml.gz
```

**Start `golden-m5b`** with `sim --stage dev study start scenarios/studies/golden-m5b.yaml --scenarios sim/tests/fixtures/scenario`. The start's output was not pasted. The status once it finished, read together with two M4 studies:

```
sumo-deploy@ip-172-31-12-177:~/sumo-sim-kit$ for s in golden-m4-twin golden-m4-overload golden-m5b; do sim --stage dev study status $s; done
execution golden-m4-twin: SUCCEEDED
  map run: total 3, succeeded 3, failed 0, aborted 0, running 0, pending 0
run records: 3
summary: s3://sumo-sim-614817374855-ap-southeast-5/viewer-data/golden-m4-twin/summary.json (valid 3, late 0)
execution golden-m4-overload: SUCCEEDED
  map run: total 3, succeeded 3, failed 0, aborted 0, running 0, pending 0
run records: 3
summary: s3://sumo-sim-614817374855-ap-southeast-5/viewer-data/golden-m4-overload/summary.json (valid 0, late 0)
execution golden-m5b: SUCCEEDED
  map run: total 4, succeeded 4, failed 0, aborted 0, running 0, pending 0
run records: 4
summary: s3://sumo-sim-614817374855-ap-southeast-5/viewer-data/golden-m5b/summary.json (valid 4, late 0)
```

`golden-m5b` ran 4 runs, all valid: for each of `dry` and `golden-storm-v0`, one delivery run and one no-delivery baseline.

**Query `tripinfo` by `vtype` per condition in Athena (D11).** The condition and the baseline flag come from the `runs` table:

```
sumo-deploy@ip-172-31-12-177:~/sumo-sim-kit$ sql="SELECT r.variant.scenario.condition AS condition, r.variant.baseline AS baseline, t.vtype, count(*) AS trips, round(avg(t.time_loss), 1) AS mean_time_loss_s FROM tripinfo t JOIN runs r ON r.variant_id = t.variant_id AND r.study_id = 'golden-m5b' WHERE t.study_id = 'golden-m5b' GROUP BY 1, 2, 3 ORDER BY 1, 2, 3"
id=$(aws athena start-query-execution --work-group sumo-sim-dev --query-execution-context Database=sumo_sim --query-string "$sql" --query QueryExecutionId --output text)
while s=$(aws athena get-query-execution --query-execution-id $id --query QueryExecution.Status.State --output text); [ "$s" = QUEUED ] || [ "$s" = RUNNING ]; do sleep 2; done; echo "$id $s"
aws athena get-query-execution --query-execution-id $id --query 'QueryExecution.[Status.StateChangeReason, Statistics.DataScannedInBytes]' --output text
aws athena get-query-results --query-execution-id $id --output json | jq -r '.ResultSet.Rows[] | [.Data[].VarCharValue] | @tsv'
dbb07c77-3ea9-4e36-9974-d6239e9273fa SUCCEEDED
None    22864
condition       baseline        vtype   trips   mean_time_loss_s
dry     false   delivery.golden-mixer-v0        3       26.1
dry     false   persona.passenger.angry 21      13.7
dry     false   persona.passenger.anxious       17      13.9
dry     false   persona.passenger.careful       32      18.5
dry     false   persona.passenger.dissociative  13      19.7
dry     false   persona.passenger.risky 20      18.0
dry     true    persona.passenger.angry 21      13.3
dry     true    persona.passenger.anxious       17      14.1
dry     true    persona.passenger.careful       32      20.1
dry     true    persona.passenger.dissociative  13      19.5
dry     true    persona.passenger.risky 20      17.6
golden-storm-v0 false   delivery.golden-mixer-v0        3       35.9
golden-storm-v0 false   persona.passenger.angry 21      19.5
golden-storm-v0 false   persona.passenger.anxious       17      22.4
golden-storm-v0 false   persona.passenger.careful       32      24.6
golden-storm-v0 false   persona.passenger.dissociative  13      27.0
golden-storm-v0 false   persona.passenger.risky 20      23.8
golden-storm-v0 true    persona.passenger.angry 21      19.2
golden-storm-v0 true    persona.passenger.anxious       17      22.5
golden-storm-v0 true    persona.passenger.careful       32      24.4
golden-storm-v0 true    persona.passenger.dissociative  13      26.9
golden-storm-v0 true    persona.passenger.risky 20      23.2
```

- **The persona mix on AWS equals the golden test's.** In each of the four runs, every `vtype` count equals the `[m5b golden]` lines of task 11's golden run in the image (above, "Task 11"):
  - 21 angry, 17 anxious, 32 careful, 13 dissociative and 20 risky passenger cars;
  - 3 `delivery.golden-mixer-v0` in each delivery run.
- **The storm costs time in every class.** `golden-storm-v0` halves lane speeds from 22:05 to 22:10. Under it, mean time loss is higher than under `dry` for every `vtype`: by 4.3 to 8.5 s per passenger-car type and run, and by 9.8 s for the mixers.
- **These are golden fixtures, not results.** Every library this study names is an invented golden fixture (D15), so the numbers describe the test network only.
- **Bytes scanned:** 22,864 for this query, which filters both tables on a literal `study_id`.

**`check_golden_m4.sh`: not re-run after the merge, because no code has changed since it last passed.** It runs locally in the image, not on AWS. Its last run, "Extra: M4's post-merge check" above, was on the build's final code. No later commit on `main` (at `a4818ee`) changes `sim/`, `scenarios/`, `lambdas/`, `workflows/` or `cli/`. The last commit that does is the build's last fix commit (on Ahmad's laptop):

```
$ git log -1 --format='%h %s' main -- sim/ scenarios/ lambdas/ workflows/ cli/
b1772f0 fix(M5b): findings of the re-check: windows as daily occurrences, order-free window record, closure check cost, origin past the gate, closure-file message
```

## Ticket #38 (28 Dec 2026): the summary tested with real delivery KPI values

This section is apart from the tasks above, and the head of this file does not describe it. It ran:
- on the agent host (Linux, Docker), in the AIOps loop;
- in the worktree at commit `0ad1b89` (branch `aiops/m5b-fix`), with this ticket's changes uncommitted;
- on 28 Dec 2026 (`date -u` in blocks 38-3, 38-7 and 38-16).

The work had two rounds, with a review inside Kiro between them:
- **The first round** wrote six test functions (8 test ids) and the changed copies m1 to m21.
- **The second round** wrote the changed copies m22 to m28 and ran them against the first round's tests (block 38-7). Then it added one case to the bound test and one test function. `test_kpi.py` has not changed since.

How to read it:
- **Blocks are numbered 38-1 to 38-16.** Each starts with the command as run and ends with its exit code.
- **Two groups of blocks show an earlier state of `test_kpi.py`, and say so:** blocks 38-1 to 38-3 are from before the first edit, and block 38-7 is from before the second round's edit. Every other run of the tests is later than the last change to `test_kpi.py` (block 38-16).
- **What is removed:** pip's upgrade notices, blank lines, and spaces at the end of a line. From the blocks that print a script's text (`cat`) only spaces at the end of a line are removed.
- **`/tmp/aiops-38/` is a scratch folder outside the repository.** It holds the scripts, the changed copies of `kpi.py` and the saved outputs. This section holds the text of every script and the diff of every changed copy, so it can be checked without that folder. The scripts are:
  - `run.py` (block 38-4), which runs one command and prints its block;
  - `make_copies.py` (block 38-5), which writes the changed copies;
  - `copies.py` (block 38-6), which runs the tests against a copy;
  - `h_measure.py` (block 38-12), the measurements;
  - `build_docs60.py` (block 38-15), which put this section into this file.
- **`run.py` ran every command here** and printed its block. With `--out <file>` it also saved the block; without it, it writes nothing. `build_docs60.py` pasted the saved blocks between this section's own sentences, unchanged. It runs no command.
- **The container runs** are line 12 of `lambdas/checks.sh` with `--memory 2g`, and for the changed copies:
  - the copy mounted read-only over `lambdas/summary/sumo_summary/kpi.py`;
  - `-e PYTHONPYCACHEPREFIX=/tmp/pycache`, a path inside the container. Without it Python caches `kpi.py`'s bytecode in the worktree and trusts that cache when the source's size and modification time (to the second) match. A copy of the same size written in the same second would then run another copy's code, and a changed copy would seem to pass;
  - `sha256sum lambdas/summary/sumo_summary/kpi.py` inside the container, so each run shows which copy it ran.

Nothing ran against AWS. Every value in the new tests and in the measurements is an invented test value, not a traffic figure.

### 38-1 Verification 1 before any change

The summary's package has 50 tests.

```
$ bash lambdas/checks.sh lambdas/summary
== lambdas/summary
..................................................                       [100%]
50 passed in 0.17s
[exit 0]
```

### 38-2 The test ids of `test_kpi.py` before the change

The same container setup as the runs below, with `pytest --collect-only`: 31 test ids.

```
$ docker run --rm --platform linux/amd64 --memory 2g -e PYTHONPYCACHEPREFIX=/tmp/pycache -v simkit-pip-cache:/root/.cache/pip -v /home/ubuntu/.aiops/worktrees/m5b-fix:/w -w /w python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016 sh -c 'set -e; pip install -q --root-user-action=ignore -e "sim[dev]"; pip install -q --root-user-action=ignore -e "lambdas/summary[dev]"; pytest --collect-only -q lambdas/summary/tests/test_kpi.py'
tests/test_kpi.py::test_audit_counts_and_refusals
tests/test_kpi.py::test_a_second_digest_among_the_summarys_records_fails
tests/test_kpi.py::test_baseline_join_extra_delay_medians_spreads_and_counts
tests/test_kpi.py::test_cannot_tell_apart_when_the_gap_is_within_the_wider_spread
tests/test_kpi.py::test_plans_span_conditions_and_worst_case_takes_the_worst_condition
tests/test_kpi.py::test_a_delivery_run_with_an_invalid_baseline_keeps_its_other_kpis
tests/test_kpi.py::test_no_valid_baseline_at_all_gives_a_reason
tests/test_kpi.py::test_all_runs_invalid_and_no_record_at_all_still_summarize
tests/test_kpi.py::test_a_record_with_no_kpi_row_and_a_kpi_row_with_no_record_fail
tests/test_kpi.py::test_row_and_valid_mismatches_fail_naming_run_and_table[rows_tripinfo-None-rows_tripinfo is NULL]
tests/test_kpi.py::test_row_and_valid_mismatches_fail_naming_run_and_table[rows_tripinfo-0-table tripinfo: the query counts 0 rows, the record says 113]
tests/test_kpi.py::test_row_and_valid_mismatches_fail_naming_run_and_table[rows_conflicts-4-table conflicts: the query counts 4 rows, the record says 0]
tests/test_kpi.py::test_row_and_valid_mismatches_fail_naming_run_and_table[valid-None-the KPI row's valid is None]
tests/test_kpi.py::test_row_and_valid_mismatches_fail_naming_run_and_table[valid-false-the KPI row's valid is 'false']
tests/test_kpi.py::test_a_duplicate_kpi_row_fails
tests/test_kpi.py::test_late_records_are_dropped_with_their_kpi_rows
tests/test_kpi.py::test_a_record_after_the_audit_and_before_the_query_is_counted
tests/test_kpi.py::test_a_late_baseline_makes_its_delivery_runs_no_baseline
tests/test_kpi.py::test_lower_bound_ignores_the_runs_own_waiting_lorries
tests/test_kpi.py::test_lower_bound_counts_background_waiting_teleports_and_unfinished[change0]
tests/test_kpi.py::test_lower_bound_counts_background_waiting_teleports_and_unfinished[change1]
tests/test_kpi.py::test_lower_bound_counts_background_waiting_teleports_and_unfinished[change2]
tests/test_kpi.py::test_a_lower_bound_plan_is_never_picked_as_best
tests/test_kpi.py::test_a_negative_background_waiting_count_fails_naming_the_run
tests/test_kpi.py::test_write_unfinished_off_fails_naming_the_run
tests/test_kpi.py::test_deliveries_due_in_sumo_seconds
tests/test_kpi.py::test_output_is_deterministic
tests/test_kpi.py::test_a_lower_bound_in_any_condition_bars_the_best_pick
tests/test_kpi.py::test_a_plan_with_an_unknown_condition_is_not_picked_as_best
tests/test_kpi.py::test_a_null_delivery_trips_reads_as_zero_for_a_delivery_run
tests/test_kpi.py::test_plans_whose_gap_exceeds_the_wider_spread_can_be_told_apart
31 tests collected in 0.04s
[exit 0]
```

### 38-3 The time before the first edit

Taken right after blocks 38-1 and 38-2.

```
$ date -u
Mon Dec 28 03:00:07 UTC 2026
[exit 0]
```

### 38-4 The script that runs a command and prints its block (`run.py`)

```
$ cat /tmp/aiops-38/run.py
"""Scratch tool of ticket #38: run one command and print it as a docs/60 block.

Usage: python3 /tmp/aiops-38/run.py [--out FILE] [--raw] [--cwd DIR] -- <command> [arguments ...]

It prints "$ <command>", the command's output (stdout and stderr together, in order) and "[exit N]".
Unless --raw is given it leaves out pip's upgrade notices and blank lines, and nothing else. Spaces at the end
of a line are always removed (git diff --check refuses them in docs/60).
It writes no file unless --out names one. Its own exit code is the command's.
"""

import shlex
import subprocess
import sys

WORKTREE = "/home/ubuntu/.aiops/worktrees/m5b-fix"


def keep(line: str, raw: bool) -> bool:
    if raw:
        return True
    if not line.strip():
        return False
    return not (line.startswith("[notice] A new release of pip") or line.startswith("[notice] To update, run: pip"))


def block(command: list[str], cwd: str = WORKTREE, raw: bool = False) -> tuple[str, int]:
    """The block's text and the command's exit code."""
    done = subprocess.run(command, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    lines = [line.rstrip() for line in done.stdout.splitlines()]
    body = [line for line in lines if keep(line, raw)]
    text = "\n".join(["$ " + shlex.join(command), *body, f"[exit {done.returncode}]"]) + "\n"
    return text, done.returncode


def main(argv: list[str]) -> int:
    out, raw, cwd = None, False, WORKTREE
    while argv and argv[0] != "--":
        flag = argv.pop(0)
        if flag == "--out":
            out = argv.pop(0)
        elif flag == "--raw":
            raw = True
        elif flag == "--cwd":
            cwd = argv.pop(0)
        else:
            print(__doc__)
            return 2
    command = argv[1:]
    if not command:
        print(__doc__)
        return 2
    text, code = block(command, cwd, raw)
    sys.stdout.write(text)
    if out:
        with open(out, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
[exit 0]
```

### 38-5 The changed copies of `kpi.py`: the generator and its check

Each copy is the worktree's `kpi.py` with one line changed. The generator refuses a change whose old text is not on the named line exactly once. Its text:

```
$ cat /tmp/aiops-38/make_copies.py
"""Scratch tool of ticket #38: the changed copies of lambdas/summary/sumo_summary/kpi.py.

Usage: python3 /tmp/aiops-38/make_copies.py [--write]

Each copy is the worktree's kpi.py with one line changed. The old text must be on the named line exactly once,
or the tool stops. Without --write it writes nothing: it compares each copy on disk with what it would write.
With --write it writes the copies that are missing or different, and leaves the others as they are.
The control (m0-control.py) is never written here: it must already equal the worktree's file.
"""

import hashlib
import pathlib
import sys

SOURCE = pathlib.Path("/home/ubuntu/.aiops/worktrees/m5b-fix/lambdas/summary/sumo_summary/kpi.py")
CHANGED = pathlib.Path("/tmp/aiops-38/changed")

# name, line, old text, new text, what the change is
COPIES = [
    ("m1", 195, "_number(row, k)", '_number(row, "delivery_median_duration_s")',
     "all three delivery KPIs read the median duration's column"),
    ("m2", 232, "median=_round(statistics.median(values))", "median=_round(statistics.mean(values))",
     "the mean where the median is"),
    ("m3", 232, "max=_round(max(values))", "max=_round(statistics.median(values))",
     "the median where the maximum is"),
    ("m4", 227, "v = round(x, ROUND)", "v = x",
     "no rounding"),
    ("m5", 237, 'r.status == "valid"', 'r.status in ("valid", "invalid")',
     "invalid runs count as valid"),
    ("m6", 257, "values = [r.kpi[name] for r in valid if r.kpi[name] is not None]",
     "values = [r.kpi[name] or 0.0 for r in valid]",
     "a missing value reads as 0 and is kept"),
    ("m7", 268, "m > best[0]", "m < best[0]",
     "the worst case keeps the lowest median"),
    ("m8", 289, "<= spread", "< spread",
     "a gap equal to the spread tells the plans apart"),
    ("m9", 288, "spread = max(", "spread = min(",
     "the narrower spread"),
    ("m10", 258, 'KpiStat.null("not computed until M5b")', 'KpiStat.null("no valid run")',
     "another null reason"),
    ("m11", 232, "min=_round(min(values))", "min=_round(statistics.median(values))",
     "the median where the minimum is"),
    ("m12", 257, "for r in valid if", "for r in runs if",
     "a KPI's values come from every run, not only the valid ones"),
    ("m13", 288, "spread = max(sa.max - sa.min, sb.max - sb.min)", "spread = (sa.max - sa.min) + (sb.max - sb.min)",
     "the sum of the two spreads"),
    ("m14", 259, "seeds=len(valid)", "seeds=len(runs)",
     "seeds counts every run"),
    ("m15", 259, "seeds=len(valid)", "seeds=len(values)",
     "seeds counts the runs with a value of the last KPI"),
    ("m16", 290, "plans=[a, b]", "plans=[a, a]",
     "the pair names one plan twice"),
    ("m17", 227, "v = round(x, ROUND)", "v = int(x * 100) / 100",
     "the third decimal is cut off"),
    ("m18", 227, "v = round(x, ROUND)", "v = -(-x * 100 // 1) / 100",
     "the second decimal always goes up"),
    ("m19", 290, "condition=condition", "condition=name",
     "the pair carries the KPI's name as its condition"),
    ("m20", 267, "m = res.kpi[name].median", "m = res.kpi[name].max",
     "the worst case goes by the maximum, not the median"),
    ("m21", 268, "if m is not None and (best is None or m > best[0]):", "if m is not None:",
     "the worst case names the last condition that has a value"),
    # m22 to m28 were added after the review inside Kiro
    ("m22", 259, "seeds=len(valid)", "seeds=len(kpi)",
     "seeds counts the KPIs, not the runs"),
    ("m23", 244, "no_baseline=sum(1 for r in valid if r.no_baseline)", "no_baseline=len(valid)",
     "every valid run counts as having no baseline"),
    ("m24", 288, "spread = max(sa.max - sa.min, sb.max - sb.min)", "spread = sb.max - sb.min",
     "the spread of the second plan of the pair only"),
    ("m25", 288, "spread = max(sa.max - sa.min, sb.max - sb.min)", "spread = sa.max - sa.min",
     "the spread of the first plan of the pair only"),
    ("m26", 257, "if r.kpi[name] is not None", "if r.kpi[name]",
     "a value of 0 is dropped as if it were missing"),
    ("m27", 268, "if m is not None and (", "if m and (",
     "a median of 0 never becomes the worst case"),
    ("m28", 284, ".median is not None", ".median",
     "a plan whose median is 0 is left out of the comparison"),
]


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def main(argv: list[str]) -> int:
    write = argv == ["--write"]
    if argv and not write:
        print(__doc__)
        return 2
    source = SOURCE.read_bytes()
    lines = source.decode("utf-8").split("\n")
    print(f"source {SOURCE} sha256 {sha(source)}")
    control = (CHANGED / "m0-control.py").read_bytes()
    if control != source:
        print("m0-control.py differs from the source: stop")
        return 1
    print(f"m0-control.py equals the source (sha256 {sha(control)})")
    bad = 0
    for name, number, old, new, what in COPIES:
        line = lines[number - 1]
        if line.count(old) != 1:
            print(f"{name}: line {number} does not hold the old text exactly once: {line!r}")
            return 1
        changed = lines[:number - 1] + [line.replace(old, new)] + lines[number:]
        data = "\n".join(changed).encode("utf-8")
        path = CHANGED / f"{name}.py"
        if path.exists() and path.read_bytes() == data:
            state = "on disk, as generated"
        elif write:
            path.write_bytes(data)
            state = "written"
        else:
            state = "MISSING OR DIFFERENT on disk"
            bad += 1
        print(f"{name}: line {number}, {what}; sha256 {sha(data)}; {state}")
    print(f"{len(COPIES)} changed copies and the control")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
[exit 0]
```

The copies were written with `--write`: m1 to m21 in the first round, m22 to m28 in the second. This run, without it, writes nothing: it compares the copies on disk with what the generator would write. There are 28 changed copies and the control, which equals the worktree's file.

```
$ python3 /tmp/aiops-38/make_copies.py
source /home/ubuntu/.aiops/worktrees/m5b-fix/lambdas/summary/sumo_summary/kpi.py sha256 8e1159816f605faabf6fd64e95a7087a34d1fd67685928945be5e9027131ca17
m0-control.py equals the source (sha256 8e1159816f605faabf6fd64e95a7087a34d1fd67685928945be5e9027131ca17)
m1: line 195, all three delivery KPIs read the median duration's column; sha256 95906bd052dd2b8bf9fcb6c2d98b37a3c0538d70deeb33c7fa0bb3e2ad7572d2; on disk, as generated
m2: line 232, the mean where the median is; sha256 0eb5cc4f6d1294124dd2afed7c6fdcd4fac4acda4c0f18fed7e87148a5289350; on disk, as generated
m3: line 232, the median where the maximum is; sha256 8a0f43c4a3d05478b2bb274be616bbaeadf2b920c909e1efdab8c34144c72c2e; on disk, as generated
m4: line 227, no rounding; sha256 746b9c649863cf77c27202b06a27f220150f80ae799633cdedc69573cda0dd66; on disk, as generated
m5: line 237, invalid runs count as valid; sha256 efb06fed2fbd565be271c47cc85655fbdb68f5869fd32afc7068b1faa5d502eb; on disk, as generated
m6: line 257, a missing value reads as 0 and is kept; sha256 c2788583347302c34d8a6a2729d782fd5f539f6f5b1a9982f182d051950b8b31; on disk, as generated
m7: line 268, the worst case keeps the lowest median; sha256 bb02cb4f17a7fe11df6a88d8e3eb003469863694dee7d95db16964e31fb028f1; on disk, as generated
m8: line 289, a gap equal to the spread tells the plans apart; sha256 a18714ce903971c08c17672d49e250655a1eced4adab989779f3a4756c4def5e; on disk, as generated
m9: line 288, the narrower spread; sha256 1137ed28a5c87518a8c19ce74944ad8c536a814d4b24c2ce8e2178c23718d1d2; on disk, as generated
m10: line 258, another null reason; sha256 c13a80cff5596cdfcd9a061e675909fc775f54d658e5cca99ec8a75de86e6bb8; on disk, as generated
m11: line 232, the median where the minimum is; sha256 ca93b4e370f3554babb3f2c61077f91137188f128a26856fe612855d16aac16f; on disk, as generated
m12: line 257, a KPI's values come from every run, not only the valid ones; sha256 cb18fe3d116a24abba68a75449143a99621043c5e6b2507c43285a3a5f3bdf5f; on disk, as generated
m13: line 288, the sum of the two spreads; sha256 5b00562a378edd072ff84d24ccbf0929f9b3fb80be6a9dd4f32b714f27413752; on disk, as generated
m14: line 259, seeds counts every run; sha256 450b060aa39c37f9f194f29c90bc57e66001062cc782919abf5c4df9778f2430; on disk, as generated
m15: line 259, seeds counts the runs with a value of the last KPI; sha256 bfb96cd213e7e7c607f71c403f1c0f545bc88854bb66431906c12907b37df09e; on disk, as generated
m16: line 290, the pair names one plan twice; sha256 cdc08bf6887ed251915ff3567f0a4bb01f6dd0d43541c0001ee89335300cc913; on disk, as generated
m17: line 227, the third decimal is cut off; sha256 c8a045392a963b9251b4a0382cc7dbe91f37ccd76bfe26236fbaddfcc9f79e8e; on disk, as generated
m18: line 227, the second decimal always goes up; sha256 c649d5a0cfa57dedc5f362b948c9569443ca4c87b413d0799facc8de156df63f; on disk, as generated
m19: line 290, the pair carries the KPI's name as its condition; sha256 f70cda2a741b4746b5277324a646adcf1e6c53f27ebe38be5a105775751e0665; on disk, as generated
m20: line 267, the worst case goes by the maximum, not the median; sha256 69cc2ee5ecb3ac0f1ebe5b7b85af92db31b6f850787f307ae97632e4444e4512; on disk, as generated
m21: line 268, the worst case names the last condition that has a value; sha256 aaf13fbf54d4afa9b8d85b7f02ab5048ce373eb573b427895f5ed24706f383d1; on disk, as generated
m22: line 259, seeds counts the KPIs, not the runs; sha256 a23cf6756c314af4ff306afab13f1b25758aa5b99965dc086611515bdf5e53a8; on disk, as generated
m23: line 244, every valid run counts as having no baseline; sha256 05c91b7541b88b754c8b44b1aeccd38f301466fe425f78d3d9a9d4805663ba28; on disk, as generated
m24: line 288, the spread of the second plan of the pair only; sha256 aa46f69b13e773f50cf7fe0edae5e2a4c552e9f88273b20d8b9587cc51be0f1c; on disk, as generated
m25: line 288, the spread of the first plan of the pair only; sha256 be5d2cecca1b1a4bbda2f39afbce072b8b4236b7bf00f55091a913c0650d378f; on disk, as generated
m26: line 257, a value of 0 is dropped as if it were missing; sha256 cfbe0819b64fd6d229cd3e362ce2e4334619c18a3edd7ecc05155014dbf699ca; on disk, as generated
m27: line 268, a median of 0 never becomes the worst case; sha256 1cc74f8ef6254234f9a1c92537a3954217c0896d0a1ed6741e83623ab85b4cff; on disk, as generated
m28: line 284, a plan whose median is 0 is left out of the comparison; sha256 7c554b1382c37f7f031a638019c1e0bf301253e60a2bc617e502d6a273ac0882; on disk, as generated
28 changed copies and the control
[exit 0]
```

### 38-6 The driver that runs the tests against a copy (`copies.py`)

For each copy it prints the `diff` against the worktree's `kpi.py`, the `docker run` command, the container's output and both exit codes, and it checks that the container's `sha256sum` line names the copy. With `--stops` it prints, of all that, only the lines its text names. Its text:

```
$ cat /tmp/aiops-38/copies.py
"""Scratch tool of ticket #38: run test_kpi.py against the control and the changed copies of kpi.py.

Usage:
  python3 /tmp/aiops-38/copies.py [--lines | --stops] [--out FILE] <copy> [<copy> ...]
      For each copy named (m0-control, m1 ...): its diff against the worktree's kpi.py, then one container run
      of test_kpi.py with the copy mounted read-only over kpi.py. Prints each command, its output and [exit N],
      then a summary. Exit 0 when the control passes, every changed copy fails at least one test, and every
      container ran the copy it was given (sha256).
      Without --lines pytest runs with "-q --tb=no -rf": the names of the failed tests.
      With --lines it runs the new tests only (-k) with "-q --tb=line": the line each failed test stopped at.
      --stops is the short form of --lines: the same container run, of which it prints, per copy, only these
      lines of the container's output, unchanged and in their order: the sha256sum line, the line each failed
      test stopped at, the FAILED lines, the result line; then the container's [exit N].
  python3 /tmp/aiops-38/copies.py --matrix --before FILE --after FILE <saved output> [<saved output> ...]
      Reads saved outputs of the first form (without --lines) and two saved "pytest --collect-only -q" outputs
      (the test ids before and after the ticket). Prints, for each new test id, the copies it failed under.

It writes no file unless --out names one. PYTHONPYCACHEPREFIX keeps Python's bytecode cache inside the
container: without it a copy of the same size written in the same second would run another copy's cached code.
"""

import hashlib
import pathlib
import re
import sys

sys.path.insert(0, "/tmp/aiops-38")
from run import WORKTREE, block  # noqa: E402

CHANGED = pathlib.Path("/tmp/aiops-38/changed")
TARGET = "lambdas/summary/sumo_summary/kpi.py"
TESTS = "lambdas/summary/tests/test_kpi.py"
# the seven test functions that ticket #38 added, by the parts of their names that no earlier test has
NEW = "delivery_kpi or delivery_plans or no_delivery_value or seed_with_delivery_values"
IMAGE = "python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016"
INSTALL = ('set -e; pip install -q --root-user-action=ignore -e "sim[dev]"; '
           'pip install -q --root-user-action=ignore -e "lambdas/summary[dev]"; '
           f"sha256sum {TARGET}; ")


def docker(copy: pathlib.Path, lines: bool) -> list[str]:
    pytest = f'pytest -q --tb=line -k "{NEW}" {TESTS}' if lines else f"pytest -q --tb=no -rf {TESTS}"
    return ["docker", "run", "--rm", "--platform", "linux/amd64", "--memory", "2g",
            "-e", "PYTHONPYCACHEPREFIX=/tmp/pycache", "-v", "simkit-pip-cache:/root/.cache/pip",
            "-v", f"{WORKTREE}:/w", "-v", f"{copy}:/w/{TARGET}:ro", "-w", "/w", IMAGE, "sh", "-c", INSTALL + pytest]


def run_copies(names: list[str], lines: bool, stops: bool, out: str | None) -> int:
    text, summary, ok = [], [], True
    for name in names:
        copy = CHANGED / f"{name}.py"
        want = hashlib.sha256(copy.read_bytes()).hexdigest()
        diff_text, _ = block(["diff", TARGET, str(copy)])
        run_text, code = block(docker(copy, lines))
        ran = f"{want}  {TARGET}" in run_text.splitlines()
        mark = re.compile(r"^/\S+:\d+: ") if lines else re.compile(r"^FAILED ")
        failed = [line for line in run_text.splitlines() if mark.search(line)]
        result = [line for line in run_text.splitlines() if re.search(r"\d+ (passed|failed|error)", line)]
        if stops:
            short = re.compile(r"^[0-9a-f]{64}  |^/\S+:\d+: |^FAILED |^\[exit \d+\]$")
            kept = [line for line in run_text.splitlines() if short.search(line) or line in result]
            part = f"== copy {name}\n" + "\n".join(kept) + "\n"
        else:
            part = f"== copy {name}\n{diff_text}{run_text}"
        part += f"the container ran this copy (sha256 as on the host): {'yes' if ran else 'NO'}\n"
        sys.stdout.write(part)
        sys.stdout.flush()
        text.append(part)
        expected = (code == 0) if name == "m0-control" else (code == 1 and bool(failed))
        ok = ok and ran and expected
        summary.append(f"{name}: exit {code}; {result[-1] if result else 'no result line'}; "
                       f"{len(failed)} {'failure' if lines else 'FAILED'} lines; "
                       f"as expected: {'yes' if expected and ran else 'NO'}")
    tail = "== summary of this call\n" + "\n".join(summary) + "\n"
    sys.stdout.write(tail)
    text.append(tail)
    if out:
        with open(out, "w", encoding="utf-8", newline="\n") as fh:
            fh.write("".join(text))
    return 0 if ok else 1


def ids_of(path: str) -> list[str]:
    lines = pathlib.Path(path).read_text(encoding="utf-8").splitlines()
    return [line.split("::", 1)[1] for line in lines if "::" in line and not line.startswith("$ ")]


def matrix(before: str, after: str, files: list[str]) -> int:
    old, new_all = ids_of(before), ids_of(after)
    new = [i for i in new_all if i not in old]
    failed: dict[str, list[str]] = {}
    order: list[str] = []
    for path in files:
        copy = None
        for line in pathlib.Path(path).read_text(encoding="utf-8").splitlines():
            if line.startswith("== copy "):
                copy = line[len("== copy "):]
                order.append(copy)
                failed[copy] = []
            elif line.startswith("== summary"):
                copy = None
            elif copy and line.startswith("FAILED "):
                rest = line.split("::", 1)[1]
                known = [i for i in new_all if rest == i or rest.startswith(i + " - ")]
                if not known:
                    print(f"unknown test id in {path}: {line}")
                    return 1
                failed[copy].append(max(known, key=len))
    print(f"test ids before: {len(old)}; after: {len(new_all)}; new: {len(new)}; "
          f"missing after: {len([i for i in old if i not in new_all])}")
    print(f"copies read: {len(order)} ({', '.join(order)})")
    print("== each new test id and the copies it failed under")
    under_none = []
    for i in new:
        under = [c for c in order if i in failed[c]]
        if not under:
            under_none.append(i)
        print(f"{i}: {', '.join(under) if under else 'NONE'}")
    print(f"new test ids that failed under no changed copy: {len(under_none)}")
    print("== each copy: new tests failed, existing tests failed")
    for c in order:
        n = len([i for i in failed[c] if i in new])
        print(f"{c}: {n} new, {len(failed[c]) - n} existing")
    return 1 if under_none else 0


def main(argv: list[str]) -> int:
    if argv[:1] == ["--matrix"]:
        if len(argv) < 6 or argv[1] != "--before" or argv[3] != "--after":
            print(__doc__)
            return 2
        return matrix(argv[2], argv[4], argv[5:])
    lines, stops, out = False, False, None
    if argv[:1] == ["--lines"]:
        lines, argv = True, argv[1:]
    elif argv[:1] == ["--stops"]:
        lines, stops, argv = True, True, argv[1:]
    if argv[:1] == ["--out"]:
        out, argv = argv[1], argv[2:]
    if not argv or any(not (CHANGED / f"{name}.py").is_file() for name in argv):
        print(__doc__)
        return 2
    return run_copies(argv, lines, stops, out)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
[exit 0]
```

### 38-7 Before the second round's change: the copies m22 to m28 against the first round's tests

These blocks are about the state before the second round changed `test_kpi.py`. The file was then as the first round left it: 39 test ids, last changed at 03:05 UTC. `kpi.py` is `main`'s:

```
$ ls -l --time-style=full-iso lambdas/summary/tests/test_kpi.py lambdas/summary/sumo_summary/kpi.py
-rw-rw-r-- 1 ubuntu ubuntu 16179 2026-12-08 09:22:02.665737704 +0000 lambdas/summary/sumo_summary/kpi.py
-rw-rw-r-- 1 ubuntu ubuntu 33104 2026-12-28 03:05:31.177985184 +0000 lambdas/summary/tests/test_kpi.py
[exit 0]
```

```
$ date -u
Mon Dec 28 03:54:05 UTC 2026
[exit 0]
```

The driver marks a changed copy that passes every test "as expected: NO" and exits 1. In these two blocks that mark is the finding: the first round's tests did not catch that change.

**38-7a** m22 to m25. m24 passed all 39 test ids:

```
$ python3 /tmp/aiops-38/copies.py m22 m23 m24 m25
== copy m22
$ diff lambdas/summary/sumo_summary/kpi.py /tmp/aiops-38/changed/m22.py
259c259
<     return ConditionResult(seeds=len(valid), counts=counts, kpi=kpi)
---
>     return ConditionResult(seeds=len(kpi), counts=counts, kpi=kpi)
[exit 1]
$ docker run --rm --platform linux/amd64 --memory 2g -e PYTHONPYCACHEPREFIX=/tmp/pycache -v simkit-pip-cache:/root/.cache/pip -v /home/ubuntu/.aiops/worktrees/m5b-fix:/w -v /tmp/aiops-38/changed/m22.py:/w/lambdas/summary/sumo_summary/kpi.py:ro -w /w python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016 sh -c 'set -e; pip install -q --root-user-action=ignore -e "sim[dev]"; pip install -q --root-user-action=ignore -e "lambdas/summary[dev]"; sha256sum lambdas/summary/sumo_summary/kpi.py; pytest -q --tb=no -rf lambdas/summary/tests/test_kpi.py'
a23cf6756c314af4ff306afab13f1b25758aa5b99965dc086611515bdf5e53a8  lambdas/summary/sumo_summary/kpi.py
..F....F.......................F.....FF                                  [100%]
=========================== short test summary info ============================
FAILED lambdas/summary/tests/test_kpi.py::test_baseline_join_extra_delay_medians_spreads_and_counts
FAILED lambdas/summary/tests/test_kpi.py::test_all_runs_invalid_and_no_record_at_all_still_summarize
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_kpis_give_median_min_and_max_per_plan_and_the_baseline_keeps_its_null_reason
FAILED lambdas/summary/tests/test_kpi.py::test_a_valid_seed_with_no_delivery_value_is_left_out_of_the_delivery_statistics_and_still_counts_as_a_seed
FAILED lambdas/summary/tests/test_kpi.py::test_an_invalid_seed_with_delivery_values_does_not_move_the_delivery_statistics
5 failed, 34 passed in 0.17s
[exit 1]
the container ran this copy (sha256 as on the host): yes
== copy m23
$ diff lambdas/summary/sumo_summary/kpi.py /tmp/aiops-38/changed/m23.py
244c244
<         no_baseline=sum(1 for r in valid if r.no_baseline),
---
>         no_baseline=len(valid),
[exit 1]
$ docker run --rm --platform linux/amd64 --memory 2g -e PYTHONPYCACHEPREFIX=/tmp/pycache -v simkit-pip-cache:/root/.cache/pip -v /home/ubuntu/.aiops/worktrees/m5b-fix:/w -v /tmp/aiops-38/changed/m23.py:/w/lambdas/summary/sumo_summary/kpi.py:ro -w /w python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016 sh -c 'set -e; pip install -q --root-user-action=ignore -e "sim[dev]"; pip install -q --root-user-action=ignore -e "lambdas/summary[dev]"; sha256sum lambdas/summary/sumo_summary/kpi.py; pytest -q --tb=no -rf lambdas/summary/tests/test_kpi.py'
05c91b7541b88b754c8b44b1aeccd38f301466fe425f78d3d9a9d4805663ba28  lambdas/summary/sumo_summary/kpi.py
..F..F...........F....................F                                  [100%]
=========================== short test summary info ============================
FAILED lambdas/summary/tests/test_kpi.py::test_baseline_join_extra_delay_medians_spreads_and_counts
FAILED lambdas/summary/tests/test_kpi.py::test_a_delivery_run_with_an_invalid_baseline_keeps_its_other_kpis
FAILED lambdas/summary/tests/test_kpi.py::test_a_late_baseline_makes_its_delivery_runs_no_baseline
FAILED lambdas/summary/tests/test_kpi.py::test_an_invalid_seed_with_delivery_values_does_not_move_the_delivery_statistics
4 failed, 35 passed in 0.17s
[exit 1]
the container ran this copy (sha256 as on the host): yes
== copy m24
$ diff lambdas/summary/sumo_summary/kpi.py /tmp/aiops-38/changed/m24.py
288c288
<                     spread = max(sa.max - sa.min, sb.max - sb.min)
---
>                     spread = sb.max - sb.min
[exit 1]
$ docker run --rm --platform linux/amd64 --memory 2g -e PYTHONPYCACHEPREFIX=/tmp/pycache -v simkit-pip-cache:/root/.cache/pip -v /home/ubuntu/.aiops/worktrees/m5b-fix:/w -v /tmp/aiops-38/changed/m24.py:/w/lambdas/summary/sumo_summary/kpi.py:ro -w /w python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016 sh -c 'set -e; pip install -q --root-user-action=ignore -e "sim[dev]"; pip install -q --root-user-action=ignore -e "lambdas/summary[dev]"; sha256sum lambdas/summary/sumo_summary/kpi.py; pytest -q --tb=no -rf lambdas/summary/tests/test_kpi.py'
aa46f69b13e773f50cf7fe0edae5e2a4c552e9f88273b20d8b9587cc51be0f1c  lambdas/summary/sumo_summary/kpi.py
.......................................                                  [100%]
39 passed in 0.17s
[exit 0]
the container ran this copy (sha256 as on the host): yes
== copy m25
$ diff lambdas/summary/sumo_summary/kpi.py /tmp/aiops-38/changed/m25.py
288c288
<                     spread = max(sa.max - sa.min, sb.max - sb.min)
---
>                     spread = sa.max - sa.min
[exit 1]
$ docker run --rm --platform linux/amd64 --memory 2g -e PYTHONPYCACHEPREFIX=/tmp/pycache -v simkit-pip-cache:/root/.cache/pip -v /home/ubuntu/.aiops/worktrees/m5b-fix:/w -v /tmp/aiops-38/changed/m25.py:/w/lambdas/summary/sumo_summary/kpi.py:ro -w /w python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016 sh -c 'set -e; pip install -q --root-user-action=ignore -e "sim[dev]"; pip install -q --root-user-action=ignore -e "lambdas/summary[dev]"; sha256sum lambdas/summary/sumo_summary/kpi.py; pytest -q --tb=no -rf lambdas/summary/tests/test_kpi.py'
be5d2cecca1b1a4bbda2f39afbce072b8b4236b7bf00f55091a913c0650d378f  lambdas/summary/sumo_summary/kpi.py
..................................FF...                                  [100%]
=========================== short test summary info ============================
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_plans_cannot_be_told_apart_while_the_gap_is_within_the_wider_spread[below]
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_plans_cannot_be_told_apart_while_the_gap_is_within_the_wider_spread[equal]
2 failed, 37 passed in 0.17s
[exit 1]
the container ran this copy (sha256 as on the host): yes
== summary of this call
m22: exit 1; 5 failed, 34 passed in 0.17s; 5 FAILED lines; as expected: yes
m23: exit 1; 4 failed, 35 passed in 0.17s; 4 FAILED lines; as expected: yes
m24: exit 0; 39 passed in 0.17s; 0 FAILED lines; as expected: NO
m25: exit 1; 2 failed, 37 passed in 0.17s; 2 FAILED lines; as expected: yes
[exit 1]
```

**38-7b** m26 to m28. Each of the three passed all 39 test ids:

```
$ python3 /tmp/aiops-38/copies.py m26 m27 m28
== copy m26
$ diff lambdas/summary/sumo_summary/kpi.py /tmp/aiops-38/changed/m26.py
257c257
<             values = [r.kpi[name] for r in valid if r.kpi[name] is not None]
---
>             values = [r.kpi[name] for r in valid if r.kpi[name]]
[exit 1]
$ docker run --rm --platform linux/amd64 --memory 2g -e PYTHONPYCACHEPREFIX=/tmp/pycache -v simkit-pip-cache:/root/.cache/pip -v /home/ubuntu/.aiops/worktrees/m5b-fix:/w -v /tmp/aiops-38/changed/m26.py:/w/lambdas/summary/sumo_summary/kpi.py:ro -w /w python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016 sh -c 'set -e; pip install -q --root-user-action=ignore -e "sim[dev]"; pip install -q --root-user-action=ignore -e "lambdas/summary[dev]"; sha256sum lambdas/summary/sumo_summary/kpi.py; pytest -q --tb=no -rf lambdas/summary/tests/test_kpi.py'
cfbe0819b64fd6d229cd3e362ce2e4334619c18a3edd7ecc05155014dbf699ca  lambdas/summary/sumo_summary/kpi.py
.......................................                                  [100%]
39 passed in 0.16s
[exit 0]
the container ran this copy (sha256 as on the host): yes
== copy m27
$ diff lambdas/summary/sumo_summary/kpi.py /tmp/aiops-38/changed/m27.py
268c268
<             if m is not None and (best is None or m > best[0]):
---
>             if m and (best is None or m > best[0]):
[exit 1]
$ docker run --rm --platform linux/amd64 --memory 2g -e PYTHONPYCACHEPREFIX=/tmp/pycache -v simkit-pip-cache:/root/.cache/pip -v /home/ubuntu/.aiops/worktrees/m5b-fix:/w -v /tmp/aiops-38/changed/m27.py:/w/lambdas/summary/sumo_summary/kpi.py:ro -w /w python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016 sh -c 'set -e; pip install -q --root-user-action=ignore -e "sim[dev]"; pip install -q --root-user-action=ignore -e "lambdas/summary[dev]"; sha256sum lambdas/summary/sumo_summary/kpi.py; pytest -q --tb=no -rf lambdas/summary/tests/test_kpi.py'
1cc74f8ef6254234f9a1c92537a3954217c0896d0a1ed6741e83623ab85b4cff  lambdas/summary/sumo_summary/kpi.py
.......................................                                  [100%]
39 passed in 0.17s
[exit 0]
the container ran this copy (sha256 as on the host): yes
== copy m28
$ diff lambdas/summary/sumo_summary/kpi.py /tmp/aiops-38/changed/m28.py
284c284
<                 if condition in p.by_condition and p.by_condition[condition].kpi[name].median is not None
---
>                 if condition in p.by_condition and p.by_condition[condition].kpi[name].median
[exit 1]
$ docker run --rm --platform linux/amd64 --memory 2g -e PYTHONPYCACHEPREFIX=/tmp/pycache -v simkit-pip-cache:/root/.cache/pip -v /home/ubuntu/.aiops/worktrees/m5b-fix:/w -v /tmp/aiops-38/changed/m28.py:/w/lambdas/summary/sumo_summary/kpi.py:ro -w /w python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016 sh -c 'set -e; pip install -q --root-user-action=ignore -e "sim[dev]"; pip install -q --root-user-action=ignore -e "lambdas/summary[dev]"; sha256sum lambdas/summary/sumo_summary/kpi.py; pytest -q --tb=no -rf lambdas/summary/tests/test_kpi.py'
7c554b1382c37f7f031a638019c1e0bf301253e60a2bc617e502d6a273ac0882  lambdas/summary/sumo_summary/kpi.py
.......................................                                  [100%]
39 passed in 0.16s
[exit 0]
the container ran this copy (sha256 as on the host): yes
== summary of this call
m26: exit 0; 39 passed in 0.16s; 0 FAILED lines; as expected: NO
m27: exit 0; 39 passed in 0.17s; 0 FAILED lines; as expected: NO
m28: exit 0; 39 passed in 0.16s; 0 FAILED lines; as expected: NO
[exit 1]
```

So four of the seven new copies passed every test of the first round: m24, m26, m27 and m28. The other three (m22, m23 and m25) failed at least one.

### 38-8 The control and every changed copy, on the final `test_kpi.py`

Six calls of the driver. In each, `diff` exits 1 for a changed copy (the files differ) and 0 for the control; pytest exits 1 when a test failed. The driver exits 0 when the control passed, every changed copy failed at least one test, and every container ran the copy it was given. All six calls exit 0.

**38-8a** The control (41 passed) and m1 to m4:

```
$ python3 /tmp/aiops-38/copies.py m0-control m1 m2 m3 m4
== copy m0-control
$ diff lambdas/summary/sumo_summary/kpi.py /tmp/aiops-38/changed/m0-control.py
[exit 0]
$ docker run --rm --platform linux/amd64 --memory 2g -e PYTHONPYCACHEPREFIX=/tmp/pycache -v simkit-pip-cache:/root/.cache/pip -v /home/ubuntu/.aiops/worktrees/m5b-fix:/w -v /tmp/aiops-38/changed/m0-control.py:/w/lambdas/summary/sumo_summary/kpi.py:ro -w /w python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016 sh -c 'set -e; pip install -q --root-user-action=ignore -e "sim[dev]"; pip install -q --root-user-action=ignore -e "lambdas/summary[dev]"; sha256sum lambdas/summary/sumo_summary/kpi.py; pytest -q --tb=no -rf lambdas/summary/tests/test_kpi.py'
8e1159816f605faabf6fd64e95a7087a34d1fd67685928945be5e9027131ca17  lambdas/summary/sumo_summary/kpi.py
.........................................                                [100%]
41 passed in 0.17s
[exit 0]
the container ran this copy (sha256 as on the host): yes
== copy m1
$ diff lambdas/summary/sumo_summary/kpi.py /tmp/aiops-38/changed/m1.py
195c195
<         result.kpi[k] = _number(row, k)
---
>         result.kpi[k] = _number(row, "delivery_median_duration_s")
[exit 1]
$ docker run --rm --platform linux/amd64 --memory 2g -e PYTHONPYCACHEPREFIX=/tmp/pycache -v simkit-pip-cache:/root/.cache/pip -v /home/ubuntu/.aiops/worktrees/m5b-fix:/w -v /tmp/aiops-38/changed/m1.py:/w/lambdas/summary/sumo_summary/kpi.py:ro -w /w python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016 sh -c 'set -e; pip install -q --root-user-action=ignore -e "sim[dev]"; pip install -q --root-user-action=ignore -e "lambdas/summary[dev]"; sha256sum lambdas/summary/sumo_summary/kpi.py; pytest -q --tb=no -rf lambdas/summary/tests/test_kpi.py'
95906bd052dd2b8bf9fcb6c2d98b37a3c0538d70deeb33c7fa0bb3e2ad7572d2  lambdas/summary/sumo_summary/kpi.py
...............................FFFFFFFFFF                                [100%]
=========================== short test summary info ============================
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_kpis_give_median_min_and_max_per_plan_and_the_baseline_keeps_its_null_reason
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_kpi_statistics_are_rounded_to_two_decimals
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_kpi_worst_case_names_the_condition_with_the_higher_median
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_plans_cannot_be_told_apart_while_the_gap_is_within_the_wider_spread[below]
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_plans_cannot_be_told_apart_while_the_gap_is_within_the_wider_spread[equal]
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_plans_cannot_be_told_apart_while_the_gap_is_within_the_wider_spread[above]
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_plans_cannot_be_told_apart_while_the_gap_is_within_the_wider_spread[mirrored]
FAILED lambdas/summary/tests/test_kpi.py::test_a_valid_seed_with_no_delivery_value_is_left_out_of_the_delivery_statistics_and_still_counts_as_a_seed
FAILED lambdas/summary/tests/test_kpi.py::test_an_invalid_seed_with_delivery_values_does_not_move_the_delivery_statistics
FAILED lambdas/summary/tests/test_kpi.py::test_a_delivery_kpi_of_zero_is_a_value_in_the_statistics_the_worst_case_and_the_comparison
10 failed, 31 passed in 0.18s
[exit 1]
the container ran this copy (sha256 as on the host): yes
== copy m2
$ diff lambdas/summary/sumo_summary/kpi.py /tmp/aiops-38/changed/m2.py
232c232
<     return KpiStat(median=_round(statistics.median(values)), min=_round(min(values)), max=_round(max(values)),
---
>     return KpiStat(median=_round(statistics.mean(values)), min=_round(min(values)), max=_round(max(values)),
[exit 1]
$ docker run --rm --platform linux/amd64 --memory 2g -e PYTHONPYCACHEPREFIX=/tmp/pycache -v simkit-pip-cache:/root/.cache/pip -v /home/ubuntu/.aiops/worktrees/m5b-fix:/w -v /tmp/aiops-38/changed/m2.py:/w/lambdas/summary/sumo_summary/kpi.py:ro -w /w python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016 sh -c 'set -e; pip install -q --root-user-action=ignore -e "sim[dev]"; pip install -q --root-user-action=ignore -e "lambdas/summary[dev]"; sha256sum lambdas/summary/sumo_summary/kpi.py; pytest -q --tb=no -rf lambdas/summary/tests/test_kpi.py'
0eb5cc4f6d1294124dd2afed7c6fdcd4fac4acda4c0f18fed7e87148a5289350  lambdas/summary/sumo_summary/kpi.py
...............................FFFFFFF..F                                [100%]
=========================== short test summary info ============================
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_kpis_give_median_min_and_max_per_plan_and_the_baseline_keeps_its_null_reason
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_kpi_statistics_are_rounded_to_two_decimals
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_kpi_worst_case_names_the_condition_with_the_higher_median
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_plans_cannot_be_told_apart_while_the_gap_is_within_the_wider_spread[below]
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_plans_cannot_be_told_apart_while_the_gap_is_within_the_wider_spread[equal]
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_plans_cannot_be_told_apart_while_the_gap_is_within_the_wider_spread[above]
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_plans_cannot_be_told_apart_while_the_gap_is_within_the_wider_spread[mirrored]
FAILED lambdas/summary/tests/test_kpi.py::test_a_delivery_kpi_of_zero_is_a_value_in_the_statistics_the_worst_case_and_the_comparison
8 failed, 33 passed in 0.18s
[exit 1]
the container ran this copy (sha256 as on the host): yes
== copy m3
$ diff lambdas/summary/sumo_summary/kpi.py /tmp/aiops-38/changed/m3.py
232c232
<     return KpiStat(median=_round(statistics.median(values)), min=_round(min(values)), max=_round(max(values)),
---
>     return KpiStat(median=_round(statistics.median(values)), min=_round(min(values)), max=_round(statistics.median(values)),
[exit 1]
$ docker run --rm --platform linux/amd64 --memory 2g -e PYTHONPYCACHEPREFIX=/tmp/pycache -v simkit-pip-cache:/root/.cache/pip -v /home/ubuntu/.aiops/worktrees/m5b-fix:/w -v /tmp/aiops-38/changed/m3.py:/w/lambdas/summary/sumo_summary/kpi.py:ro -w /w python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016 sh -c 'set -e; pip install -q --root-user-action=ignore -e "sim[dev]"; pip install -q --root-user-action=ignore -e "lambdas/summary[dev]"; sha256sum lambdas/summary/sumo_summary/kpi.py; pytest -q --tb=no -rf lambdas/summary/tests/test_kpi.py'
8a0f43c4a3d05478b2bb274be616bbaeadf2b920c909e1efdab8c34144c72c2e  lambdas/summary/sumo_summary/kpi.py
..F............................FFFFFFFFFF                                [100%]
=========================== short test summary info ============================
FAILED lambdas/summary/tests/test_kpi.py::test_baseline_join_extra_delay_medians_spreads_and_counts
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_kpis_give_median_min_and_max_per_plan_and_the_baseline_keeps_its_null_reason
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_kpi_statistics_are_rounded_to_two_decimals
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_kpi_worst_case_names_the_condition_with_the_higher_median
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_plans_cannot_be_told_apart_while_the_gap_is_within_the_wider_spread[below]
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_plans_cannot_be_told_apart_while_the_gap_is_within_the_wider_spread[equal]
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_plans_cannot_be_told_apart_while_the_gap_is_within_the_wider_spread[above]
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_plans_cannot_be_told_apart_while_the_gap_is_within_the_wider_spread[mirrored]
FAILED lambdas/summary/tests/test_kpi.py::test_a_valid_seed_with_no_delivery_value_is_left_out_of_the_delivery_statistics_and_still_counts_as_a_seed
FAILED lambdas/summary/tests/test_kpi.py::test_an_invalid_seed_with_delivery_values_does_not_move_the_delivery_statistics
FAILED lambdas/summary/tests/test_kpi.py::test_a_delivery_kpi_of_zero_is_a_value_in_the_statistics_the_worst_case_and_the_comparison
11 failed, 30 passed in 0.18s
[exit 1]
the container ran this copy (sha256 as on the host): yes
== copy m4
$ diff lambdas/summary/sumo_summary/kpi.py /tmp/aiops-38/changed/m4.py
227c227
<     v = round(x, ROUND)
---
>     v = x
[exit 1]
$ docker run --rm --platform linux/amd64 --memory 2g -e PYTHONPYCACHEPREFIX=/tmp/pycache -v simkit-pip-cache:/root/.cache/pip -v /home/ubuntu/.aiops/worktrees/m5b-fix:/w -v /tmp/aiops-38/changed/m4.py:/w/lambdas/summary/sumo_summary/kpi.py:ro -w /w python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016 sh -c 'set -e; pip install -q --root-user-action=ignore -e "sim[dev]"; pip install -q --root-user-action=ignore -e "lambdas/summary[dev]"; sha256sum lambdas/summary/sumo_summary/kpi.py; pytest -q --tb=no -rf lambdas/summary/tests/test_kpi.py'
746b9c649863cf77c27202b06a27f220150f80ae799633cdedc69573cda0dd66  lambdas/summary/sumo_summary/kpi.py
................................F........                                [100%]
=========================== short test summary info ============================
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_kpi_statistics_are_rounded_to_two_decimals
1 failed, 40 passed in 0.17s
[exit 1]
the container ran this copy (sha256 as on the host): yes
== summary of this call
m0-control: exit 0; 41 passed in 0.17s; 0 FAILED lines; as expected: yes
m1: exit 1; 10 failed, 31 passed in 0.18s; 10 FAILED lines; as expected: yes
m2: exit 1; 8 failed, 33 passed in 0.18s; 8 FAILED lines; as expected: yes
m3: exit 1; 11 failed, 30 passed in 0.18s; 11 FAILED lines; as expected: yes
m4: exit 1; 1 failed, 40 passed in 0.17s; 1 FAILED lines; as expected: yes
[exit 0]
```

**38-8b** m5 to m9:

```
$ python3 /tmp/aiops-38/copies.py m5 m6 m7 m8 m9
== copy m5
$ diff lambdas/summary/sumo_summary/kpi.py /tmp/aiops-38/changed/m5.py
237c237
<     valid = [r for r in runs if r.status == "valid"]
---
>     valid = [r for r in runs if r.status in ("valid", "invalid")]
[exit 1]
$ docker run --rm --platform linux/amd64 --memory 2g -e PYTHONPYCACHEPREFIX=/tmp/pycache -v simkit-pip-cache:/root/.cache/pip -v /home/ubuntu/.aiops/worktrees/m5b-fix:/w -v /tmp/aiops-38/changed/m5.py:/w/lambdas/summary/sumo_summary/kpi.py:ro -w /w python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016 sh -c 'set -e; pip install -q --root-user-action=ignore -e "sim[dev]"; pip install -q --root-user-action=ignore -e "lambdas/summary[dev]"; sha256sum lambdas/summary/sumo_summary/kpi.py; pytest -q --tb=no -rf lambdas/summary/tests/test_kpi.py'
efb06fed2fbd565be271c47cc85655fbdb68f5869fd32afc7068b1faa5d502eb  lambdas/summary/sumo_summary/kpi.py
.....FFF...............................F.                                [100%]
=========================== short test summary info ============================
FAILED lambdas/summary/tests/test_kpi.py::test_a_delivery_run_with_an_invalid_baseline_keeps_its_other_kpis
FAILED lambdas/summary/tests/test_kpi.py::test_no_valid_baseline_at_all_gives_a_reason
FAILED lambdas/summary/tests/test_kpi.py::test_all_runs_invalid_and_no_record_at_all_still_summarize
FAILED lambdas/summary/tests/test_kpi.py::test_an_invalid_seed_with_delivery_values_does_not_move_the_delivery_statistics
4 failed, 37 passed in 0.17s
[exit 1]
the container ran this copy (sha256 as on the host): yes
== copy m6
$ diff lambdas/summary/sumo_summary/kpi.py /tmp/aiops-38/changed/m6.py
257c257
<             values = [r.kpi[name] for r in valid if r.kpi[name] is not None]
---
>             values = [r.kpi[name] or 0.0 for r in valid]
[exit 1]
$ docker run --rm --platform linux/amd64 --memory 2g -e PYTHONPYCACHEPREFIX=/tmp/pycache -v simkit-pip-cache:/root/.cache/pip -v /home/ubuntu/.aiops/worktrees/m5b-fix:/w -v /tmp/aiops-38/changed/m6.py:/w/lambdas/summary/sumo_summary/kpi.py:ro -w /w python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016 sh -c 'set -e; pip install -q --root-user-action=ignore -e "sim[dev]"; pip install -q --root-user-action=ignore -e "lambdas/summary[dev]"; sha256sum lambdas/summary/sumo_summary/kpi.py; pytest -q --tb=no -rf lambdas/summary/tests/test_kpi.py'
c2788583347302c34d8a6a2729d782fd5f539f6f5b1a9982f182d051950b8b31  lambdas/summary/sumo_summary/kpi.py
..F............................F.F....F.F                                [100%]
=========================== short test summary info ============================
FAILED lambdas/summary/tests/test_kpi.py::test_baseline_join_extra_delay_medians_spreads_and_counts
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_kpis_give_median_min_and_max_per_plan_and_the_baseline_keeps_its_null_reason
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_kpi_worst_case_names_the_condition_with_the_higher_median
FAILED lambdas/summary/tests/test_kpi.py::test_a_valid_seed_with_no_delivery_value_is_left_out_of_the_delivery_statistics_and_still_counts_as_a_seed
FAILED lambdas/summary/tests/test_kpi.py::test_a_delivery_kpi_of_zero_is_a_value_in_the_statistics_the_worst_case_and_the_comparison
5 failed, 36 passed in 0.18s
[exit 1]
the container ran this copy (sha256 as on the host): yes
== copy m7
$ diff lambdas/summary/sumo_summary/kpi.py /tmp/aiops-38/changed/m7.py
268c268
<             if m is not None and (best is None or m > best[0]):
---
>             if m is not None and (best is None or m < best[0]):
[exit 1]
$ docker run --rm --platform linux/amd64 --memory 2g -e PYTHONPYCACHEPREFIX=/tmp/pycache -v simkit-pip-cache:/root/.cache/pip -v /home/ubuntu/.aiops/worktrees/m5b-fix:/w -v /tmp/aiops-38/changed/m7.py:/w/lambdas/summary/sumo_summary/kpi.py:ro -w /w python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016 sh -c 'set -e; pip install -q --root-user-action=ignore -e "sim[dev]"; pip install -q --root-user-action=ignore -e "lambdas/summary[dev]"; sha256sum lambdas/summary/sumo_summary/kpi.py; pytest -q --tb=no -rf lambdas/summary/tests/test_kpi.py'
bb02cb4f17a7fe11df6a88d8e3eb003469863694dee7d95db16964e31fb028f1  lambdas/summary/sumo_summary/kpi.py
....F......................F.....F.......                                [100%]
=========================== short test summary info ============================
FAILED lambdas/summary/tests/test_kpi.py::test_plans_span_conditions_and_worst_case_takes_the_worst_condition
FAILED lambdas/summary/tests/test_kpi.py::test_a_lower_bound_in_any_condition_bars_the_best_pick
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_kpi_worst_case_names_the_condition_with_the_higher_median
3 failed, 38 passed in 0.18s
[exit 1]
the container ran this copy (sha256 as on the host): yes
== copy m8
$ diff lambdas/summary/sumo_summary/kpi.py /tmp/aiops-38/changed/m8.py
289c289
<                     if abs(sa.median - sb.median) <= spread:
---
>                     if abs(sa.median - sb.median) < spread:
[exit 1]
$ docker run --rm --platform linux/amd64 --memory 2g -e PYTHONPYCACHEPREFIX=/tmp/pycache -v simkit-pip-cache:/root/.cache/pip -v /home/ubuntu/.aiops/worktrees/m5b-fix:/w -v /tmp/aiops-38/changed/m8.py:/w/lambdas/summary/sumo_summary/kpi.py:ro -w /w python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016 sh -c 'set -e; pip install -q --root-user-action=ignore -e "sim[dev]"; pip install -q --root-user-action=ignore -e "lambdas/summary[dev]"; sha256sum lambdas/summary/sumo_summary/kpi.py; pytest -q --tb=no -rf lambdas/summary/tests/test_kpi.py'
a18714ce903971c08c17672d49e250655a1eced4adab989779f3a4756c4def5e  lambdas/summary/sumo_summary/kpi.py
...................................F.....                                [100%]
=========================== short test summary info ============================
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_plans_cannot_be_told_apart_while_the_gap_is_within_the_wider_spread[equal]
1 failed, 40 passed in 0.17s
[exit 1]
the container ran this copy (sha256 as on the host): yes
== copy m9
$ diff lambdas/summary/sumo_summary/kpi.py /tmp/aiops-38/changed/m9.py
288c288
<                     spread = max(sa.max - sa.min, sb.max - sb.min)
---
>                     spread = min(sa.max - sa.min, sb.max - sb.min)
[exit 1]
$ docker run --rm --platform linux/amd64 --memory 2g -e PYTHONPYCACHEPREFIX=/tmp/pycache -v simkit-pip-cache:/root/.cache/pip -v /home/ubuntu/.aiops/worktrees/m5b-fix:/w -v /tmp/aiops-38/changed/m9.py:/w/lambdas/summary/sumo_summary/kpi.py:ro -w /w python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016 sh -c 'set -e; pip install -q --root-user-action=ignore -e "sim[dev]"; pip install -q --root-user-action=ignore -e "lambdas/summary[dev]"; sha256sum lambdas/summary/sumo_summary/kpi.py; pytest -q --tb=no -rf lambdas/summary/tests/test_kpi.py'
1137ed28a5c87518a8c19ce74944ad8c536a814d4b24c2ce8e2178c23718d1d2  lambdas/summary/sumo_summary/kpi.py
..................................FF.F..F                                [100%]
=========================== short test summary info ============================
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_plans_cannot_be_told_apart_while_the_gap_is_within_the_wider_spread[below]
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_plans_cannot_be_told_apart_while_the_gap_is_within_the_wider_spread[equal]
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_plans_cannot_be_told_apart_while_the_gap_is_within_the_wider_spread[mirrored]
FAILED lambdas/summary/tests/test_kpi.py::test_a_delivery_kpi_of_zero_is_a_value_in_the_statistics_the_worst_case_and_the_comparison
4 failed, 37 passed in 0.17s
[exit 1]
the container ran this copy (sha256 as on the host): yes
== summary of this call
m5: exit 1; 4 failed, 37 passed in 0.17s; 4 FAILED lines; as expected: yes
m6: exit 1; 5 failed, 36 passed in 0.18s; 5 FAILED lines; as expected: yes
m7: exit 1; 3 failed, 38 passed in 0.18s; 3 FAILED lines; as expected: yes
m8: exit 1; 1 failed, 40 passed in 0.17s; 1 FAILED lines; as expected: yes
m9: exit 1; 4 failed, 37 passed in 0.17s; 4 FAILED lines; as expected: yes
[exit 0]
```

**38-8c** m10 to m14:

```
$ python3 /tmp/aiops-38/copies.py m10 m11 m12 m13 m14
== copy m10
$ diff lambdas/summary/sumo_summary/kpi.py /tmp/aiops-38/changed/m10.py
258c258
<             kpi[name] = _stat(values) if values else KpiStat.null("not computed until M5b")
---
>             kpi[name] = _stat(values) if values else KpiStat.null("no valid run")
[exit 1]
$ docker run --rm --platform linux/amd64 --memory 2g -e PYTHONPYCACHEPREFIX=/tmp/pycache -v simkit-pip-cache:/root/.cache/pip -v /home/ubuntu/.aiops/worktrees/m5b-fix:/w -v /tmp/aiops-38/changed/m10.py:/w/lambdas/summary/sumo_summary/kpi.py:ro -w /w python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016 sh -c 'set -e; pip install -q --root-user-action=ignore -e "sim[dev]"; pip install -q --root-user-action=ignore -e "lambdas/summary[dev]"; sha256sum lambdas/summary/sumo_summary/kpi.py; pytest -q --tb=no -rf lambdas/summary/tests/test_kpi.py'
c13a80cff5596cdfcd9a061e675909fc775f54d658e5cca99ec8a75de86e6bb8  lambdas/summary/sumo_summary/kpi.py
..F............................F.........                                [100%]
=========================== short test summary info ============================
FAILED lambdas/summary/tests/test_kpi.py::test_baseline_join_extra_delay_medians_spreads_and_counts
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_kpis_give_median_min_and_max_per_plan_and_the_baseline_keeps_its_null_reason
2 failed, 39 passed in 0.17s
[exit 1]
the container ran this copy (sha256 as on the host): yes
== copy m11
$ diff lambdas/summary/sumo_summary/kpi.py /tmp/aiops-38/changed/m11.py
232c232
<     return KpiStat(median=_round(statistics.median(values)), min=_round(min(values)), max=_round(max(values)),
---
>     return KpiStat(median=_round(statistics.median(values)), min=_round(statistics.median(values)), max=_round(max(values)),
[exit 1]
$ docker run --rm --platform linux/amd64 --memory 2g -e PYTHONPYCACHEPREFIX=/tmp/pycache -v simkit-pip-cache:/root/.cache/pip -v /home/ubuntu/.aiops/worktrees/m5b-fix:/w -v /tmp/aiops-38/changed/m11.py:/w/lambdas/summary/sumo_summary/kpi.py:ro -w /w python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016 sh -c 'set -e; pip install -q --root-user-action=ignore -e "sim[dev]"; pip install -q --root-user-action=ignore -e "lambdas/summary[dev]"; sha256sum lambdas/summary/sumo_summary/kpi.py; pytest -q --tb=no -rf lambdas/summary/tests/test_kpi.py'
ca93b4e370f3554babb3f2c61077f91137188f128a26856fe612855d16aac16f  lambdas/summary/sumo_summary/kpi.py
..F............................FFFFFFFFFF                                [100%]
=========================== short test summary info ============================
FAILED lambdas/summary/tests/test_kpi.py::test_baseline_join_extra_delay_medians_spreads_and_counts
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_kpis_give_median_min_and_max_per_plan_and_the_baseline_keeps_its_null_reason
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_kpi_statistics_are_rounded_to_two_decimals
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_kpi_worst_case_names_the_condition_with_the_higher_median
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_plans_cannot_be_told_apart_while_the_gap_is_within_the_wider_spread[below]
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_plans_cannot_be_told_apart_while_the_gap_is_within_the_wider_spread[equal]
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_plans_cannot_be_told_apart_while_the_gap_is_within_the_wider_spread[above]
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_plans_cannot_be_told_apart_while_the_gap_is_within_the_wider_spread[mirrored]
FAILED lambdas/summary/tests/test_kpi.py::test_a_valid_seed_with_no_delivery_value_is_left_out_of_the_delivery_statistics_and_still_counts_as_a_seed
FAILED lambdas/summary/tests/test_kpi.py::test_an_invalid_seed_with_delivery_values_does_not_move_the_delivery_statistics
FAILED lambdas/summary/tests/test_kpi.py::test_a_delivery_kpi_of_zero_is_a_value_in_the_statistics_the_worst_case_and_the_comparison
11 failed, 30 passed in 0.18s
[exit 1]
the container ran this copy (sha256 as on the host): yes
== copy m12
$ diff lambdas/summary/sumo_summary/kpi.py /tmp/aiops-38/changed/m12.py
257c257
<             values = [r.kpi[name] for r in valid if r.kpi[name] is not None]
---
>             values = [r.kpi[name] for r in runs if r.kpi[name] is not None]
[exit 1]
$ docker run --rm --platform linux/amd64 --memory 2g -e PYTHONPYCACHEPREFIX=/tmp/pycache -v simkit-pip-cache:/root/.cache/pip -v /home/ubuntu/.aiops/worktrees/m5b-fix:/w -v /tmp/aiops-38/changed/m12.py:/w/lambdas/summary/sumo_summary/kpi.py:ro -w /w python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016 sh -c 'set -e; pip install -q --root-user-action=ignore -e "sim[dev]"; pip install -q --root-user-action=ignore -e "lambdas/summary[dev]"; sha256sum lambdas/summary/sumo_summary/kpi.py; pytest -q --tb=no -rf lambdas/summary/tests/test_kpi.py'
cb18fe3d116a24abba68a75449143a99621043c5e6b2507c43285a3a5f3bdf5f  lambdas/summary/sumo_summary/kpi.py
...............F.F.....................F.                                [100%]
=========================== short test summary info ============================
FAILED lambdas/summary/tests/test_kpi.py::test_late_records_are_dropped_with_their_kpi_rows
FAILED lambdas/summary/tests/test_kpi.py::test_a_late_baseline_makes_its_delivery_runs_no_baseline
FAILED lambdas/summary/tests/test_kpi.py::test_an_invalid_seed_with_delivery_values_does_not_move_the_delivery_statistics
3 failed, 38 passed in 0.17s
[exit 1]
the container ran this copy (sha256 as on the host): yes
== copy m13
$ diff lambdas/summary/sumo_summary/kpi.py /tmp/aiops-38/changed/m13.py
288c288
<                     spread = max(sa.max - sa.min, sb.max - sb.min)
---
>                     spread = (sa.max - sa.min) + (sb.max - sb.min)
[exit 1]
$ docker run --rm --platform linux/amd64 --memory 2g -e PYTHONPYCACHEPREFIX=/tmp/pycache -v simkit-pip-cache:/root/.cache/pip -v /home/ubuntu/.aiops/worktrees/m5b-fix:/w -v /tmp/aiops-38/changed/m13.py:/w/lambdas/summary/sumo_summary/kpi.py:ro -w /w python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016 sh -c 'set -e; pip install -q --root-user-action=ignore -e "sim[dev]"; pip install -q --root-user-action=ignore -e "lambdas/summary[dev]"; sha256sum lambdas/summary/sumo_summary/kpi.py; pytest -q --tb=no -rf lambdas/summary/tests/test_kpi.py'
5b00562a378edd072ff84d24ccbf0929f9b3fb80be6a9dd4f32b714f27413752  lambdas/summary/sumo_summary/kpi.py
....................................F....                                [100%]
=========================== short test summary info ============================
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_plans_cannot_be_told_apart_while_the_gap_is_within_the_wider_spread[above]
1 failed, 40 passed in 0.17s
[exit 1]
the container ran this copy (sha256 as on the host): yes
== copy m14
$ diff lambdas/summary/sumo_summary/kpi.py /tmp/aiops-38/changed/m14.py
259c259
<     return ConditionResult(seeds=len(valid), counts=counts, kpi=kpi)
---
>     return ConditionResult(seeds=len(runs), counts=counts, kpi=kpi)
[exit 1]
$ docker run --rm --platform linux/amd64 --memory 2g -e PYTHONPYCACHEPREFIX=/tmp/pycache -v simkit-pip-cache:/root/.cache/pip -v /home/ubuntu/.aiops/worktrees/m5b-fix:/w -v /tmp/aiops-38/changed/m14.py:/w/lambdas/summary/sumo_summary/kpi.py:ro -w /w python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016 sh -c 'set -e; pip install -q --root-user-action=ignore -e "sim[dev]"; pip install -q --root-user-action=ignore -e "lambdas/summary[dev]"; sha256sum lambdas/summary/sumo_summary/kpi.py; pytest -q --tb=no -rf lambdas/summary/tests/test_kpi.py'
450b060aa39c37f9f194f29c90bc57e66001062cc782919abf5c4df9778f2430  lambdas/summary/sumo_summary/kpi.py
.......F...............................F.                                [100%]
=========================== short test summary info ============================
FAILED lambdas/summary/tests/test_kpi.py::test_all_runs_invalid_and_no_record_at_all_still_summarize
FAILED lambdas/summary/tests/test_kpi.py::test_an_invalid_seed_with_delivery_values_does_not_move_the_delivery_statistics
2 failed, 39 passed in 0.17s
[exit 1]
the container ran this copy (sha256 as on the host): yes
== summary of this call
m10: exit 1; 2 failed, 39 passed in 0.17s; 2 FAILED lines; as expected: yes
m11: exit 1; 11 failed, 30 passed in 0.18s; 11 FAILED lines; as expected: yes
m12: exit 1; 3 failed, 38 passed in 0.17s; 3 FAILED lines; as expected: yes
m13: exit 1; 1 failed, 40 passed in 0.17s; 1 FAILED lines; as expected: yes
m14: exit 1; 2 failed, 39 passed in 0.17s; 2 FAILED lines; as expected: yes
[exit 0]
```

**38-8d** m15 to m19:

```
$ python3 /tmp/aiops-38/copies.py m15 m16 m17 m18 m19
== copy m15
$ diff lambdas/summary/sumo_summary/kpi.py /tmp/aiops-38/changed/m15.py
259c259
<     return ConditionResult(seeds=len(valid), counts=counts, kpi=kpi)
---
>     return ConditionResult(seeds=len(values), counts=counts, kpi=kpi)
[exit 1]
$ docker run --rm --platform linux/amd64 --memory 2g -e PYTHONPYCACHEPREFIX=/tmp/pycache -v simkit-pip-cache:/root/.cache/pip -v /home/ubuntu/.aiops/worktrees/m5b-fix:/w -v /tmp/aiops-38/changed/m15.py:/w/lambdas/summary/sumo_summary/kpi.py:ro -w /w python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016 sh -c 'set -e; pip install -q --root-user-action=ignore -e "sim[dev]"; pip install -q --root-user-action=ignore -e "lambdas/summary[dev]"; sha256sum lambdas/summary/sumo_summary/kpi.py; pytest -q --tb=no -rf lambdas/summary/tests/test_kpi.py'
bfb96cd213e7e7c607f71c403f1c0f545bc88854bb66431906c12907b37df09e  lambdas/summary/sumo_summary/kpi.py
..F...FF....................F.........F..                                [100%]
=========================== short test summary info ============================
FAILED lambdas/summary/tests/test_kpi.py::test_baseline_join_extra_delay_medians_spreads_and_counts
FAILED lambdas/summary/tests/test_kpi.py::test_no_valid_baseline_at_all_gives_a_reason
FAILED lambdas/summary/tests/test_kpi.py::test_all_runs_invalid_and_no_record_at_all_still_summarize
FAILED lambdas/summary/tests/test_kpi.py::test_a_plan_with_an_unknown_condition_is_not_picked_as_best
FAILED lambdas/summary/tests/test_kpi.py::test_a_valid_seed_with_no_delivery_value_is_left_out_of_the_delivery_statistics_and_still_counts_as_a_seed
5 failed, 36 passed in 0.17s
[exit 1]
the container ran this copy (sha256 as on the host): yes
== copy m16
$ diff lambdas/summary/sumo_summary/kpi.py /tmp/aiops-38/changed/m16.py
290c290
<                         out.append(CannotTellApart(kpi=name, condition=condition, plans=[a, b]))
---
>                         out.append(CannotTellApart(kpi=name, condition=condition, plans=[a, a]))
[exit 1]
$ docker run --rm --platform linux/amd64 --memory 2g -e PYTHONPYCACHEPREFIX=/tmp/pycache -v simkit-pip-cache:/root/.cache/pip -v /home/ubuntu/.aiops/worktrees/m5b-fix:/w -v /tmp/aiops-38/changed/m16.py:/w/lambdas/summary/sumo_summary/kpi.py:ro -w /w python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016 sh -c 'set -e; pip install -q --root-user-action=ignore -e "sim[dev]"; pip install -q --root-user-action=ignore -e "lambdas/summary[dev]"; sha256sum lambdas/summary/sumo_summary/kpi.py; pytest -q --tb=no -rf lambdas/summary/tests/test_kpi.py'
cdc08bf6887ed251915ff3567f0a4bb01f6dd0d43541c0001ee89335300cc913  lambdas/summary/sumo_summary/kpi.py
..................................FF.F..F                                [100%]
=========================== short test summary info ============================
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_plans_cannot_be_told_apart_while_the_gap_is_within_the_wider_spread[below]
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_plans_cannot_be_told_apart_while_the_gap_is_within_the_wider_spread[equal]
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_plans_cannot_be_told_apart_while_the_gap_is_within_the_wider_spread[mirrored]
FAILED lambdas/summary/tests/test_kpi.py::test_a_delivery_kpi_of_zero_is_a_value_in_the_statistics_the_worst_case_and_the_comparison
4 failed, 37 passed in 0.17s
[exit 1]
the container ran this copy (sha256 as on the host): yes
== copy m17
$ diff lambdas/summary/sumo_summary/kpi.py /tmp/aiops-38/changed/m17.py
227c227
<     v = round(x, ROUND)
---
>     v = int(x * 100) / 100
[exit 1]
$ docker run --rm --platform linux/amd64 --memory 2g -e PYTHONPYCACHEPREFIX=/tmp/pycache -v simkit-pip-cache:/root/.cache/pip -v /home/ubuntu/.aiops/worktrees/m5b-fix:/w -v /tmp/aiops-38/changed/m17.py:/w/lambdas/summary/sumo_summary/kpi.py:ro -w /w python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016 sh -c 'set -e; pip install -q --root-user-action=ignore -e "sim[dev]"; pip install -q --root-user-action=ignore -e "lambdas/summary[dev]"; sha256sum lambdas/summary/sumo_summary/kpi.py; pytest -q --tb=no -rf lambdas/summary/tests/test_kpi.py'
c8a045392a963b9251b4a0382cc7dbe91f37ccd76bfe26236fbaddfcc9f79e8e  lambdas/summary/sumo_summary/kpi.py
................................F........                                [100%]
=========================== short test summary info ============================
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_kpi_statistics_are_rounded_to_two_decimals
1 failed, 40 passed in 0.17s
[exit 1]
the container ran this copy (sha256 as on the host): yes
== copy m18
$ diff lambdas/summary/sumo_summary/kpi.py /tmp/aiops-38/changed/m18.py
227c227
<     v = round(x, ROUND)
---
>     v = -(-x * 100 // 1) / 100
[exit 1]
$ docker run --rm --platform linux/amd64 --memory 2g -e PYTHONPYCACHEPREFIX=/tmp/pycache -v simkit-pip-cache:/root/.cache/pip -v /home/ubuntu/.aiops/worktrees/m5b-fix:/w -v /tmp/aiops-38/changed/m18.py:/w/lambdas/summary/sumo_summary/kpi.py:ro -w /w python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016 sh -c 'set -e; pip install -q --root-user-action=ignore -e "sim[dev]"; pip install -q --root-user-action=ignore -e "lambdas/summary[dev]"; sha256sum lambdas/summary/sumo_summary/kpi.py; pytest -q --tb=no -rf lambdas/summary/tests/test_kpi.py'
c649d5a0cfa57dedc5f362b948c9569443ca4c87b413d0799facc8de156df63f  lambdas/summary/sumo_summary/kpi.py
................................F........                                [100%]
=========================== short test summary info ============================
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_kpi_statistics_are_rounded_to_two_decimals
1 failed, 40 passed in 0.17s
[exit 1]
the container ran this copy (sha256 as on the host): yes
== copy m19
$ diff lambdas/summary/sumo_summary/kpi.py /tmp/aiops-38/changed/m19.py
290c290
<                         out.append(CannotTellApart(kpi=name, condition=condition, plans=[a, b]))
---
>                         out.append(CannotTellApart(kpi=name, condition=name, plans=[a, b]))
[exit 1]
$ docker run --rm --platform linux/amd64 --memory 2g -e PYTHONPYCACHEPREFIX=/tmp/pycache -v simkit-pip-cache:/root/.cache/pip -v /home/ubuntu/.aiops/worktrees/m5b-fix:/w -v /tmp/aiops-38/changed/m19.py:/w/lambdas/summary/sumo_summary/kpi.py:ro -w /w python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016 sh -c 'set -e; pip install -q --root-user-action=ignore -e "sim[dev]"; pip install -q --root-user-action=ignore -e "lambdas/summary[dev]"; sha256sum lambdas/summary/sumo_summary/kpi.py; pytest -q --tb=no -rf lambdas/summary/tests/test_kpi.py'
f70cda2a741b4746b5277324a646adcf1e6c53f27ebe38be5a105775751e0665  lambdas/summary/sumo_summary/kpi.py
...F..............................FF.F..F                                [100%]
=========================== short test summary info ============================
FAILED lambdas/summary/tests/test_kpi.py::test_cannot_tell_apart_when_the_gap_is_within_the_wider_spread
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_plans_cannot_be_told_apart_while_the_gap_is_within_the_wider_spread[below]
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_plans_cannot_be_told_apart_while_the_gap_is_within_the_wider_spread[equal]
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_plans_cannot_be_told_apart_while_the_gap_is_within_the_wider_spread[mirrored]
FAILED lambdas/summary/tests/test_kpi.py::test_a_delivery_kpi_of_zero_is_a_value_in_the_statistics_the_worst_case_and_the_comparison
5 failed, 36 passed in 0.18s
[exit 1]
the container ran this copy (sha256 as on the host): yes
== summary of this call
m15: exit 1; 5 failed, 36 passed in 0.17s; 5 FAILED lines; as expected: yes
m16: exit 1; 4 failed, 37 passed in 0.17s; 4 FAILED lines; as expected: yes
m17: exit 1; 1 failed, 40 passed in 0.17s; 1 FAILED lines; as expected: yes
m18: exit 1; 1 failed, 40 passed in 0.17s; 1 FAILED lines; as expected: yes
m19: exit 1; 5 failed, 36 passed in 0.18s; 5 FAILED lines; as expected: yes
[exit 0]
```

**38-8e** m20 to m24:

```
$ python3 /tmp/aiops-38/copies.py m20 m21 m22 m23 m24
== copy m20
$ diff lambdas/summary/sumo_summary/kpi.py /tmp/aiops-38/changed/m20.py
267c267
<             m = res.kpi[name].median
---
>             m = res.kpi[name].max
[exit 1]
$ docker run --rm --platform linux/amd64 --memory 2g -e PYTHONPYCACHEPREFIX=/tmp/pycache -v simkit-pip-cache:/root/.cache/pip -v /home/ubuntu/.aiops/worktrees/m5b-fix:/w -v /tmp/aiops-38/changed/m20.py:/w/lambdas/summary/sumo_summary/kpi.py:ro -w /w python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016 sh -c 'set -e; pip install -q --root-user-action=ignore -e "sim[dev]"; pip install -q --root-user-action=ignore -e "lambdas/summary[dev]"; sha256sum lambdas/summary/sumo_summary/kpi.py; pytest -q --tb=no -rf lambdas/summary/tests/test_kpi.py'
69cc2ee5ecb3ac0f1ebe5b7b85af92db31b6f850787f307ae97632e4444e4512  lambdas/summary/sumo_summary/kpi.py
.................................F......F                                [100%]
=========================== short test summary info ============================
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_kpi_worst_case_names_the_condition_with_the_higher_median
FAILED lambdas/summary/tests/test_kpi.py::test_a_delivery_kpi_of_zero_is_a_value_in_the_statistics_the_worst_case_and_the_comparison
2 failed, 39 passed in 0.17s
[exit 1]
the container ran this copy (sha256 as on the host): yes
== copy m21
$ diff lambdas/summary/sumo_summary/kpi.py /tmp/aiops-38/changed/m21.py
268c268
<             if m is not None and (best is None or m > best[0]):
---
>             if m is not None:
[exit 1]
$ docker run --rm --platform linux/amd64 --memory 2g -e PYTHONPYCACHEPREFIX=/tmp/pycache -v simkit-pip-cache:/root/.cache/pip -v /home/ubuntu/.aiops/worktrees/m5b-fix:/w -v /tmp/aiops-38/changed/m21.py:/w/lambdas/summary/sumo_summary/kpi.py:ro -w /w python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016 sh -c 'set -e; pip install -q --root-user-action=ignore -e "sim[dev]"; pip install -q --root-user-action=ignore -e "lambdas/summary[dev]"; sha256sum lambdas/summary/sumo_summary/kpi.py; pytest -q --tb=no -rf lambdas/summary/tests/test_kpi.py'
aaf13fbf54d4afa9b8d85b7f02ab5048ce373eb573b427895f5ed24706f383d1  lambdas/summary/sumo_summary/kpi.py
.................................F.......                                [100%]
=========================== short test summary info ============================
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_kpi_worst_case_names_the_condition_with_the_higher_median
1 failed, 40 passed in 0.17s
[exit 1]
the container ran this copy (sha256 as on the host): yes
== copy m22
$ diff lambdas/summary/sumo_summary/kpi.py /tmp/aiops-38/changed/m22.py
259c259
<     return ConditionResult(seeds=len(valid), counts=counts, kpi=kpi)
---
>     return ConditionResult(seeds=len(kpi), counts=counts, kpi=kpi)
[exit 1]
$ docker run --rm --platform linux/amd64 --memory 2g -e PYTHONPYCACHEPREFIX=/tmp/pycache -v simkit-pip-cache:/root/.cache/pip -v /home/ubuntu/.aiops/worktrees/m5b-fix:/w -v /tmp/aiops-38/changed/m22.py:/w/lambdas/summary/sumo_summary/kpi.py:ro -w /w python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016 sh -c 'set -e; pip install -q --root-user-action=ignore -e "sim[dev]"; pip install -q --root-user-action=ignore -e "lambdas/summary[dev]"; sha256sum lambdas/summary/sumo_summary/kpi.py; pytest -q --tb=no -rf lambdas/summary/tests/test_kpi.py'
a23cf6756c314af4ff306afab13f1b25758aa5b99965dc086611515bdf5e53a8  lambdas/summary/sumo_summary/kpi.py
..F....F.......................F......FF.                                [100%]
=========================== short test summary info ============================
FAILED lambdas/summary/tests/test_kpi.py::test_baseline_join_extra_delay_medians_spreads_and_counts
FAILED lambdas/summary/tests/test_kpi.py::test_all_runs_invalid_and_no_record_at_all_still_summarize
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_kpis_give_median_min_and_max_per_plan_and_the_baseline_keeps_its_null_reason
FAILED lambdas/summary/tests/test_kpi.py::test_a_valid_seed_with_no_delivery_value_is_left_out_of_the_delivery_statistics_and_still_counts_as_a_seed
FAILED lambdas/summary/tests/test_kpi.py::test_an_invalid_seed_with_delivery_values_does_not_move_the_delivery_statistics
5 failed, 36 passed in 0.18s
[exit 1]
the container ran this copy (sha256 as on the host): yes
== copy m23
$ diff lambdas/summary/sumo_summary/kpi.py /tmp/aiops-38/changed/m23.py
244c244
<         no_baseline=sum(1 for r in valid if r.no_baseline),
---
>         no_baseline=len(valid),
[exit 1]
$ docker run --rm --platform linux/amd64 --memory 2g -e PYTHONPYCACHEPREFIX=/tmp/pycache -v simkit-pip-cache:/root/.cache/pip -v /home/ubuntu/.aiops/worktrees/m5b-fix:/w -v /tmp/aiops-38/changed/m23.py:/w/lambdas/summary/sumo_summary/kpi.py:ro -w /w python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016 sh -c 'set -e; pip install -q --root-user-action=ignore -e "sim[dev]"; pip install -q --root-user-action=ignore -e "lambdas/summary[dev]"; sha256sum lambdas/summary/sumo_summary/kpi.py; pytest -q --tb=no -rf lambdas/summary/tests/test_kpi.py'
05c91b7541b88b754c8b44b1aeccd38f301466fe425f78d3d9a9d4805663ba28  lambdas/summary/sumo_summary/kpi.py
..F..F...........F.....................F.                                [100%]
=========================== short test summary info ============================
FAILED lambdas/summary/tests/test_kpi.py::test_baseline_join_extra_delay_medians_spreads_and_counts
FAILED lambdas/summary/tests/test_kpi.py::test_a_delivery_run_with_an_invalid_baseline_keeps_its_other_kpis
FAILED lambdas/summary/tests/test_kpi.py::test_a_late_baseline_makes_its_delivery_runs_no_baseline
FAILED lambdas/summary/tests/test_kpi.py::test_an_invalid_seed_with_delivery_values_does_not_move_the_delivery_statistics
4 failed, 37 passed in 0.18s
[exit 1]
the container ran this copy (sha256 as on the host): yes
== copy m24
$ diff lambdas/summary/sumo_summary/kpi.py /tmp/aiops-38/changed/m24.py
288c288
<                     spread = max(sa.max - sa.min, sb.max - sb.min)
---
>                     spread = sb.max - sb.min
[exit 1]
$ docker run --rm --platform linux/amd64 --memory 2g -e PYTHONPYCACHEPREFIX=/tmp/pycache -v simkit-pip-cache:/root/.cache/pip -v /home/ubuntu/.aiops/worktrees/m5b-fix:/w -v /tmp/aiops-38/changed/m24.py:/w/lambdas/summary/sumo_summary/kpi.py:ro -w /w python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016 sh -c 'set -e; pip install -q --root-user-action=ignore -e "sim[dev]"; pip install -q --root-user-action=ignore -e "lambdas/summary[dev]"; sha256sum lambdas/summary/sumo_summary/kpi.py; pytest -q --tb=no -rf lambdas/summary/tests/test_kpi.py'
aa46f69b13e773f50cf7fe0edae5e2a4c552e9f88273b20d8b9587cc51be0f1c  lambdas/summary/sumo_summary/kpi.py
.....................................F..F                                [100%]
=========================== short test summary info ============================
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_plans_cannot_be_told_apart_while_the_gap_is_within_the_wider_spread[mirrored]
FAILED lambdas/summary/tests/test_kpi.py::test_a_delivery_kpi_of_zero_is_a_value_in_the_statistics_the_worst_case_and_the_comparison
2 failed, 39 passed in 0.17s
[exit 1]
the container ran this copy (sha256 as on the host): yes
== summary of this call
m20: exit 1; 2 failed, 39 passed in 0.17s; 2 FAILED lines; as expected: yes
m21: exit 1; 1 failed, 40 passed in 0.17s; 1 FAILED lines; as expected: yes
m22: exit 1; 5 failed, 36 passed in 0.18s; 5 FAILED lines; as expected: yes
m23: exit 1; 4 failed, 37 passed in 0.18s; 4 FAILED lines; as expected: yes
m24: exit 1; 2 failed, 39 passed in 0.17s; 2 FAILED lines; as expected: yes
[exit 0]
```

**38-8f** m25 to m28:

```
$ python3 /tmp/aiops-38/copies.py m25 m26 m27 m28
== copy m25
$ diff lambdas/summary/sumo_summary/kpi.py /tmp/aiops-38/changed/m25.py
288c288
<                     spread = max(sa.max - sa.min, sb.max - sb.min)
---
>                     spread = sa.max - sa.min
[exit 1]
$ docker run --rm --platform linux/amd64 --memory 2g -e PYTHONPYCACHEPREFIX=/tmp/pycache -v simkit-pip-cache:/root/.cache/pip -v /home/ubuntu/.aiops/worktrees/m5b-fix:/w -v /tmp/aiops-38/changed/m25.py:/w/lambdas/summary/sumo_summary/kpi.py:ro -w /w python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016 sh -c 'set -e; pip install -q --root-user-action=ignore -e "sim[dev]"; pip install -q --root-user-action=ignore -e "lambdas/summary[dev]"; sha256sum lambdas/summary/sumo_summary/kpi.py; pytest -q --tb=no -rf lambdas/summary/tests/test_kpi.py'
be5d2cecca1b1a4bbda2f39afbce072b8b4236b7bf00f55091a913c0650d378f  lambdas/summary/sumo_summary/kpi.py
..................................FF.....                                [100%]
=========================== short test summary info ============================
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_plans_cannot_be_told_apart_while_the_gap_is_within_the_wider_spread[below]
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_plans_cannot_be_told_apart_while_the_gap_is_within_the_wider_spread[equal]
2 failed, 39 passed in 0.17s
[exit 1]
the container ran this copy (sha256 as on the host): yes
== copy m26
$ diff lambdas/summary/sumo_summary/kpi.py /tmp/aiops-38/changed/m26.py
257c257
<             values = [r.kpi[name] for r in valid if r.kpi[name] is not None]
---
>             values = [r.kpi[name] for r in valid if r.kpi[name]]
[exit 1]
$ docker run --rm --platform linux/amd64 --memory 2g -e PYTHONPYCACHEPREFIX=/tmp/pycache -v simkit-pip-cache:/root/.cache/pip -v /home/ubuntu/.aiops/worktrees/m5b-fix:/w -v /tmp/aiops-38/changed/m26.py:/w/lambdas/summary/sumo_summary/kpi.py:ro -w /w python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016 sh -c 'set -e; pip install -q --root-user-action=ignore -e "sim[dev]"; pip install -q --root-user-action=ignore -e "lambdas/summary[dev]"; sha256sum lambdas/summary/sumo_summary/kpi.py; pytest -q --tb=no -rf lambdas/summary/tests/test_kpi.py'
cfbe0819b64fd6d229cd3e362ce2e4334619c18a3edd7ecc05155014dbf699ca  lambdas/summary/sumo_summary/kpi.py
........................................F                                [100%]
=========================== short test summary info ============================
FAILED lambdas/summary/tests/test_kpi.py::test_a_delivery_kpi_of_zero_is_a_value_in_the_statistics_the_worst_case_and_the_comparison
1 failed, 40 passed in 0.18s
[exit 1]
the container ran this copy (sha256 as on the host): yes
== copy m27
$ diff lambdas/summary/sumo_summary/kpi.py /tmp/aiops-38/changed/m27.py
268c268
<             if m is not None and (best is None or m > best[0]):
---
>             if m and (best is None or m > best[0]):
[exit 1]
$ docker run --rm --platform linux/amd64 --memory 2g -e PYTHONPYCACHEPREFIX=/tmp/pycache -v simkit-pip-cache:/root/.cache/pip -v /home/ubuntu/.aiops/worktrees/m5b-fix:/w -v /tmp/aiops-38/changed/m27.py:/w/lambdas/summary/sumo_summary/kpi.py:ro -w /w python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016 sh -c 'set -e; pip install -q --root-user-action=ignore -e "sim[dev]"; pip install -q --root-user-action=ignore -e "lambdas/summary[dev]"; sha256sum lambdas/summary/sumo_summary/kpi.py; pytest -q --tb=no -rf lambdas/summary/tests/test_kpi.py'
1cc74f8ef6254234f9a1c92537a3954217c0896d0a1ed6741e83623ab85b4cff  lambdas/summary/sumo_summary/kpi.py
........................................F                                [100%]
=========================== short test summary info ============================
FAILED lambdas/summary/tests/test_kpi.py::test_a_delivery_kpi_of_zero_is_a_value_in_the_statistics_the_worst_case_and_the_comparison
1 failed, 40 passed in 0.18s
[exit 1]
the container ran this copy (sha256 as on the host): yes
== copy m28
$ diff lambdas/summary/sumo_summary/kpi.py /tmp/aiops-38/changed/m28.py
284c284
<                 if condition in p.by_condition and p.by_condition[condition].kpi[name].median is not None
---
>                 if condition in p.by_condition and p.by_condition[condition].kpi[name].median
[exit 1]
$ docker run --rm --platform linux/amd64 --memory 2g -e PYTHONPYCACHEPREFIX=/tmp/pycache -v simkit-pip-cache:/root/.cache/pip -v /home/ubuntu/.aiops/worktrees/m5b-fix:/w -v /tmp/aiops-38/changed/m28.py:/w/lambdas/summary/sumo_summary/kpi.py:ro -w /w python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016 sh -c 'set -e; pip install -q --root-user-action=ignore -e "sim[dev]"; pip install -q --root-user-action=ignore -e "lambdas/summary[dev]"; sha256sum lambdas/summary/sumo_summary/kpi.py; pytest -q --tb=no -rf lambdas/summary/tests/test_kpi.py'
7c554b1382c37f7f031a638019c1e0bf301253e60a2bc617e502d6a273ac0882  lambdas/summary/sumo_summary/kpi.py
........................................F                                [100%]
=========================== short test summary info ============================
FAILED lambdas/summary/tests/test_kpi.py::test_a_delivery_kpi_of_zero_is_a_value_in_the_statistics_the_worst_case_and_the_comparison
1 failed, 40 passed in 0.17s
[exit 1]
the container ran this copy (sha256 as on the host): yes
== summary of this call
m25: exit 1; 2 failed, 39 passed in 0.17s; 2 FAILED lines; as expected: yes
m26: exit 1; 1 failed, 40 passed in 0.18s; 1 FAILED lines; as expected: yes
m27: exit 1; 1 failed, 40 passed in 0.18s; 1 FAILED lines; as expected: yes
m28: exit 1; 1 failed, 40 passed in 0.17s; 1 FAILED lines; as expected: yes
[exit 0]
```

### 38-9 The test ids of `test_kpi.py` after the change

41 test ids. The last 10 are new; they come from 7 test functions.

```
$ docker run --rm --platform linux/amd64 --memory 2g -e PYTHONPYCACHEPREFIX=/tmp/pycache -v simkit-pip-cache:/root/.cache/pip -v /home/ubuntu/.aiops/worktrees/m5b-fix:/w -w /w python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016 sh -c 'set -e; pip install -q --root-user-action=ignore -e "sim[dev]"; pip install -q --root-user-action=ignore -e "lambdas/summary[dev]"; pytest --collect-only -q lambdas/summary/tests/test_kpi.py'
tests/test_kpi.py::test_audit_counts_and_refusals
tests/test_kpi.py::test_a_second_digest_among_the_summarys_records_fails
tests/test_kpi.py::test_baseline_join_extra_delay_medians_spreads_and_counts
tests/test_kpi.py::test_cannot_tell_apart_when_the_gap_is_within_the_wider_spread
tests/test_kpi.py::test_plans_span_conditions_and_worst_case_takes_the_worst_condition
tests/test_kpi.py::test_a_delivery_run_with_an_invalid_baseline_keeps_its_other_kpis
tests/test_kpi.py::test_no_valid_baseline_at_all_gives_a_reason
tests/test_kpi.py::test_all_runs_invalid_and_no_record_at_all_still_summarize
tests/test_kpi.py::test_a_record_with_no_kpi_row_and_a_kpi_row_with_no_record_fail
tests/test_kpi.py::test_row_and_valid_mismatches_fail_naming_run_and_table[rows_tripinfo-None-rows_tripinfo is NULL]
tests/test_kpi.py::test_row_and_valid_mismatches_fail_naming_run_and_table[rows_tripinfo-0-table tripinfo: the query counts 0 rows, the record says 113]
tests/test_kpi.py::test_row_and_valid_mismatches_fail_naming_run_and_table[rows_conflicts-4-table conflicts: the query counts 4 rows, the record says 0]
tests/test_kpi.py::test_row_and_valid_mismatches_fail_naming_run_and_table[valid-None-the KPI row's valid is None]
tests/test_kpi.py::test_row_and_valid_mismatches_fail_naming_run_and_table[valid-false-the KPI row's valid is 'false']
tests/test_kpi.py::test_a_duplicate_kpi_row_fails
tests/test_kpi.py::test_late_records_are_dropped_with_their_kpi_rows
tests/test_kpi.py::test_a_record_after_the_audit_and_before_the_query_is_counted
tests/test_kpi.py::test_a_late_baseline_makes_its_delivery_runs_no_baseline
tests/test_kpi.py::test_lower_bound_ignores_the_runs_own_waiting_lorries
tests/test_kpi.py::test_lower_bound_counts_background_waiting_teleports_and_unfinished[change0]
tests/test_kpi.py::test_lower_bound_counts_background_waiting_teleports_and_unfinished[change1]
tests/test_kpi.py::test_lower_bound_counts_background_waiting_teleports_and_unfinished[change2]
tests/test_kpi.py::test_a_lower_bound_plan_is_never_picked_as_best
tests/test_kpi.py::test_a_negative_background_waiting_count_fails_naming_the_run
tests/test_kpi.py::test_write_unfinished_off_fails_naming_the_run
tests/test_kpi.py::test_deliveries_due_in_sumo_seconds
tests/test_kpi.py::test_output_is_deterministic
tests/test_kpi.py::test_a_lower_bound_in_any_condition_bars_the_best_pick
tests/test_kpi.py::test_a_plan_with_an_unknown_condition_is_not_picked_as_best
tests/test_kpi.py::test_a_null_delivery_trips_reads_as_zero_for_a_delivery_run
tests/test_kpi.py::test_plans_whose_gap_exceeds_the_wider_spread_can_be_told_apart
tests/test_kpi.py::test_delivery_kpis_give_median_min_and_max_per_plan_and_the_baseline_keeps_its_null_reason
tests/test_kpi.py::test_delivery_kpi_statistics_are_rounded_to_two_decimals
tests/test_kpi.py::test_delivery_kpi_worst_case_names_the_condition_with_the_higher_median
tests/test_kpi.py::test_delivery_plans_cannot_be_told_apart_while_the_gap_is_within_the_wider_spread[below]
tests/test_kpi.py::test_delivery_plans_cannot_be_told_apart_while_the_gap_is_within_the_wider_spread[equal]
tests/test_kpi.py::test_delivery_plans_cannot_be_told_apart_while_the_gap_is_within_the_wider_spread[above]
tests/test_kpi.py::test_delivery_plans_cannot_be_told_apart_while_the_gap_is_within_the_wider_spread[mirrored]
tests/test_kpi.py::test_a_valid_seed_with_no_delivery_value_is_left_out_of_the_delivery_statistics_and_still_counts_as_a_seed
tests/test_kpi.py::test_an_invalid_seed_with_delivery_values_does_not_move_the_delivery_statistics
tests/test_kpi.py::test_a_delivery_kpi_of_zero_is_a_value_in_the_statistics_the_worst_case_and_the_comparison
41 tests collected in 0.08s
[exit 0]
```

### 38-10 Each new test id and the copies it failed under

The driver's second form reads the saved blocks 38-2, 38-9 and 38-8a to 38-8f (the files named on its command line hold exactly those blocks) and counts their `FAILED` lines. Every new test id failed under at least one copy. "existing" counts the 31 earlier tests of `test_kpi.py`.

```
$ python3 /tmp/aiops-38/copies.py --matrix --before /tmp/aiops-38/out/38-collect-before.txt --after /tmp/aiops-38/out/38-collect-after.txt /tmp/aiops-38/out/38-8a.txt /tmp/aiops-38/out/38-8b.txt /tmp/aiops-38/out/38-8c.txt /tmp/aiops-38/out/38-8d.txt /tmp/aiops-38/out/38-8e.txt /tmp/aiops-38/out/38-8f.txt
test ids before: 31; after: 41; new: 10; missing after: 0
copies read: 29 (m0-control, m1, m2, m3, m4, m5, m6, m7, m8, m9, m10, m11, m12, m13, m14, m15, m16, m17, m18, m19, m20, m21, m22, m23, m24, m25, m26, m27, m28)
== each new test id and the copies it failed under
test_delivery_kpis_give_median_min_and_max_per_plan_and_the_baseline_keeps_its_null_reason: m1, m2, m3, m6, m10, m11, m22
test_delivery_kpi_statistics_are_rounded_to_two_decimals: m1, m2, m3, m4, m11, m17, m18
test_delivery_kpi_worst_case_names_the_condition_with_the_higher_median: m1, m2, m3, m6, m7, m11, m20, m21
test_delivery_plans_cannot_be_told_apart_while_the_gap_is_within_the_wider_spread[below]: m1, m2, m3, m9, m11, m16, m19, m25
test_delivery_plans_cannot_be_told_apart_while_the_gap_is_within_the_wider_spread[equal]: m1, m2, m3, m8, m9, m11, m16, m19, m25
test_delivery_plans_cannot_be_told_apart_while_the_gap_is_within_the_wider_spread[above]: m1, m2, m3, m11, m13
test_delivery_plans_cannot_be_told_apart_while_the_gap_is_within_the_wider_spread[mirrored]: m1, m2, m3, m9, m11, m16, m19, m24
test_a_valid_seed_with_no_delivery_value_is_left_out_of_the_delivery_statistics_and_still_counts_as_a_seed: m1, m3, m6, m11, m15, m22
test_an_invalid_seed_with_delivery_values_does_not_move_the_delivery_statistics: m1, m3, m5, m11, m12, m14, m22, m23
test_a_delivery_kpi_of_zero_is_a_value_in_the_statistics_the_worst_case_and_the_comparison: m1, m2, m3, m6, m9, m11, m16, m19, m20, m24, m26, m27, m28
new test ids that failed under no changed copy: 0
== each copy: new tests failed, existing tests failed
m0-control: 0 new, 0 existing
m1: 10 new, 0 existing
m2: 8 new, 0 existing
m3: 10 new, 1 existing
m4: 1 new, 0 existing
m5: 1 new, 3 existing
m6: 4 new, 1 existing
m7: 1 new, 2 existing
m8: 1 new, 0 existing
m9: 4 new, 0 existing
m10: 1 new, 1 existing
m11: 10 new, 1 existing
m12: 1 new, 2 existing
m13: 1 new, 0 existing
m14: 1 new, 1 existing
m15: 1 new, 4 existing
m16: 4 new, 0 existing
m17: 1 new, 0 existing
m18: 1 new, 0 existing
m19: 4 new, 1 existing
m20: 2 new, 0 existing
m21: 1 new, 0 existing
m22: 3 new, 2 existing
m23: 1 new, 3 existing
m24: 2 new, 0 existing
m25: 2 new, 0 existing
m26: 1 new, 0 existing
m27: 1 new, 0 existing
m28: 1 new, 0 existing
[exit 0]
```

### 38-11 The line each new test stopped at, per copy

A second run of every changed copy, on the new tests only, with `--tb=line` in place of `--tb=no -rf`. These six blocks are the driver's own output. With `--stops` it prints, per copy, these lines of the container's output, unchanged and in their order: the `sha256sum` line, the line each failed test stopped at, the `FAILED` lines and the result line; then the container's exit code.

- **The stop lines and the `FAILED` lines are in the same order** (pytest prints both in the order the tests ran), so the first stop line belongs to the first `FAILED` line.
- **Each copy's `diff` and `docker run` line are in block 38-8.** Here the `docker run` line differs only in pytest's arguments, which `copies.py` builds (block 38-6).
- **A path under `/w/`** is the worktree's path inside the container.

**38-11a** m1 to m5:

```
$ python3 /tmp/aiops-38/copies.py --stops m1 m2 m3 m4 m5
== copy m1
95906bd052dd2b8bf9fcb6c2d98b37a3c0538d70deeb33c7fa0bb3e2ad7572d2  lambdas/summary/sumo_summary/kpi.py
/w/lambdas/summary/tests/test_kpi.py:445: assert (402.0, 389.0, 431.0) == (492, 448, 517)
/w/lambdas/summary/tests/test_kpi.py:471: assert (412.34, 398.13, 427.87) == (498.74, 471.45, 520.62)
/w/lambdas/summary/tests/test_kpi.py:488: assert (402.0, 389.0, 431.0) == (492, 448, 517)
/w/lambdas/summary/tests/test_kpi.py:555: AssertionError: assert [CannotTellAp...777d968b9f'])] == []
/w/lambdas/summary/tests/test_kpi.py:555: AssertionError: assert [CannotTellAp...777d968b9f'])] == []
/w/lambdas/summary/tests/test_kpi.py:563: assert (402.0, 400.0, 404.0) == (495, 492, 498)
/w/lambdas/summary/tests/test_kpi.py:555: AssertionError: assert [CannotTellAp...777d968b9f'])] == []
/w/lambdas/summary/tests/test_kpi.py:582: assert (410.0, 389.0, 431.0) == (504.5, 492, 517)
/w/lambdas/summary/tests/test_kpi.py:602: assert (416.5, 402.0, 431.0) == (470.0, 448, 492)
/w/lambdas/summary/tests/test_kpi.py:619: assert (402.0, 389.0, 431.0) == (0, 0, 7)
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_kpis_give_median_min_and_max_per_plan_and_the_baseline_keeps_its_null_reason
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_kpi_statistics_are_rounded_to_two_decimals
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_kpi_worst_case_names_the_condition_with_the_higher_median
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_plans_cannot_be_told_apart_while_the_gap_is_within_the_wider_spread[below]
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_plans_cannot_be_told_apart_while_the_gap_is_within_the_wider_spread[equal]
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_plans_cannot_be_told_apart_while_the_gap_is_within_the_wider_spread[above]
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_plans_cannot_be_told_apart_while_the_gap_is_within_the_wider_spread[mirrored]
FAILED lambdas/summary/tests/test_kpi.py::test_a_valid_seed_with_no_delivery_value_is_left_out_of_the_delivery_statistics_and_still_counts_as_a_seed
FAILED lambdas/summary/tests/test_kpi.py::test_an_invalid_seed_with_delivery_values_does_not_move_the_delivery_statistics
FAILED lambdas/summary/tests/test_kpi.py::test_a_delivery_kpi_of_zero_is_a_value_in_the_statistics_the_worst_case_and_the_comparison
10 failed, 31 deselected in 0.11s
[exit 1]
the container ran this copy (sha256 as on the host): yes
== copy m2
0eb5cc4f6d1294124dd2afed7c6fdcd4fac4acda4c0f18fed7e87148a5289350  lambdas/summary/sumo_summary/kpi.py
/w/lambdas/summary/tests/test_kpi.py:443: assert (407.33, 389.0, 431.0) == (402, 389, 431)
/w/lambdas/summary/tests/test_kpi.py:469: assert (412.78, 398.13, 427.87) == (412.34, 398.13, 427.87)
/w/lambdas/summary/tests/test_kpi.py:487: assert (407.33, 389.0, 431.0) == (402, 389, 431)
/w/lambdas/summary/tests/test_kpi.py:559: assert (411.33, 407.0, 417.0) == (410, 407, 417)
/w/lambdas/summary/tests/test_kpi.py:552: AssertionError: assert [] == [('dry', {'08...d968b9f'}, 2)]
/w/lambdas/summary/tests/test_kpi.py:559: assert (414.33, 410.0, 420.0) == (413, 410, 420)
/w/lambdas/summary/tests/test_kpi.py:558: assert (403.33, 399.0, 409.0) == (402, 399, 409)
/w/lambdas/summary/tests/test_kpi.py:619: assert (2.33, 0.0, 7.0) == (0, 0, 7)
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_kpis_give_median_min_and_max_per_plan_and_the_baseline_keeps_its_null_reason
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_kpi_statistics_are_rounded_to_two_decimals
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_kpi_worst_case_names_the_condition_with_the_higher_median
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_plans_cannot_be_told_apart_while_the_gap_is_within_the_wider_spread[below]
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_plans_cannot_be_told_apart_while_the_gap_is_within_the_wider_spread[equal]
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_plans_cannot_be_told_apart_while_the_gap_is_within_the_wider_spread[above]
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_plans_cannot_be_told_apart_while_the_gap_is_within_the_wider_spread[mirrored]
FAILED lambdas/summary/tests/test_kpi.py::test_a_delivery_kpi_of_zero_is_a_value_in_the_statistics_the_worst_case_and_the_comparison
8 failed, 2 passed, 31 deselected in 0.11s
[exit 1]
the container ran this copy (sha256 as on the host): yes
== copy m3
8a0f43c4a3d05478b2bb274be616bbaeadf2b920c909e1efdab8c34144c72c2e  lambdas/summary/sumo_summary/kpi.py
/w/lambdas/summary/tests/test_kpi.py:443: assert (402.0, 389.0, 402.0) == (402, 389, 431)
/w/lambdas/summary/tests/test_kpi.py:469: assert (412.34, 398.13, 412.34) == (412.34, 398.13, 427.87)
/w/lambdas/summary/tests/test_kpi.py:487: assert (402.0, 389.0, 402.0) == (402, 389, 431)
/w/lambdas/summary/tests/test_kpi.py:552: AssertionError: assert [] == [('dry', {'08...d968b9f'}, 2)]
/w/lambdas/summary/tests/test_kpi.py:552: AssertionError: assert [] == [('dry', {'08...d968b9f'}, 2)]
/w/lambdas/summary/tests/test_kpi.py:558: assert (402.0, 400.0, 402.0) == (402, 400, 404)
/w/lambdas/summary/tests/test_kpi.py:552: AssertionError: assert [] == [('dry', {'08...d968b9f'}, 2)]
/w/lambdas/summary/tests/test_kpi.py:580: assert (410.0, 389.0, 410.0) == (410.0, 389, 431)
/w/lambdas/summary/tests/test_kpi.py:600: assert (416.5, 402.0, 416.5) == (416.5, 402, 431)
/w/lambdas/summary/tests/test_kpi.py:619: assert (0.0, 0.0, 0.0) == (0, 0, 7)
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_kpis_give_median_min_and_max_per_plan_and_the_baseline_keeps_its_null_reason
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_kpi_statistics_are_rounded_to_two_decimals
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_kpi_worst_case_names_the_condition_with_the_higher_median
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_plans_cannot_be_told_apart_while_the_gap_is_within_the_wider_spread[below]
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_plans_cannot_be_told_apart_while_the_gap_is_within_the_wider_spread[equal]
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_plans_cannot_be_told_apart_while_the_gap_is_within_the_wider_spread[above]
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_plans_cannot_be_told_apart_while_the_gap_is_within_the_wider_spread[mirrored]
FAILED lambdas/summary/tests/test_kpi.py::test_a_valid_seed_with_no_delivery_value_is_left_out_of_the_delivery_statistics_and_still_counts_as_a_seed
FAILED lambdas/summary/tests/test_kpi.py::test_an_invalid_seed_with_delivery_values_does_not_move_the_delivery_statistics
FAILED lambdas/summary/tests/test_kpi.py::test_a_delivery_kpi_of_zero_is_a_value_in_the_statistics_the_worst_case_and_the_comparison
10 failed, 31 deselected in 0.11s
[exit 1]
the container ran this copy (sha256 as on the host): yes
== copy m4
746b9c649863cf77c27202b06a27f220150f80ae799633cdedc69573cda0dd66  lambdas/summary/sumo_summary/kpi.py
/w/lambdas/summary/tests/test_kpi.py:469: assert (412.344, 398.126, 427.871) == (412.34, 398.13, 427.87)
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_kpi_statistics_are_rounded_to_two_decimals
1 failed, 9 passed, 31 deselected in 0.10s
[exit 1]
the container ran this copy (sha256 as on the host): yes
== copy m5
efb06fed2fbd565be271c47cc85655fbdb68f5869fd32afc7068b1faa5d502eb  lambdas/summary/sumo_summary/kpi.py
/w/lambdas/summary/sumo_summary/kpi.py:238: pydantic_core._pydantic_core.ValidationError: 1 validation error for PlanCounts
FAILED lambdas/summary/tests/test_kpi.py::test_an_invalid_seed_with_delivery_values_does_not_move_the_delivery_statistics
1 failed, 9 passed, 31 deselected in 0.10s
[exit 1]
the container ran this copy (sha256 as on the host): yes
== summary of this call
m1: exit 1; 10 failed, 31 deselected in 0.11s; 10 failure lines; as expected: yes
m2: exit 1; 8 failed, 2 passed, 31 deselected in 0.11s; 8 failure lines; as expected: yes
m3: exit 1; 10 failed, 31 deselected in 0.11s; 10 failure lines; as expected: yes
m4: exit 1; 1 failed, 9 passed, 31 deselected in 0.10s; 1 failure lines; as expected: yes
m5: exit 1; 1 failed, 9 passed, 31 deselected in 0.10s; 1 failure lines; as expected: yes
[exit 0]
```

**38-11b** m6 to m10:

```
$ python3 /tmp/aiops-38/copies.py --stops m6 m7 m8 m9 m10
== copy m6
c2788583347302c34d8a6a2729d782fd5f539f6f5b1a9982f182d051950b8b31  lambdas/summary/sumo_summary/kpi.py
/w/lambdas/summary/tests/test_kpi.py:458: assert (0.0, 0.0, 0.0) == (None, None, None)
/w/lambdas/summary/tests/test_kpi.py:518: AssertionError: assert {'value': 0.0...ition': 'dry'} == {'value': Non...dition': None}
/w/lambdas/summary/tests/test_kpi.py:580: assert (389.0, 0.0, 431.0) == (410.0, 389, 431)
/w/lambdas/summary/tests/test_kpi.py:627: AssertionError: assert [('dry', {'08...d968b9f'}, 2)] == [('dry', {'08...d968b9f'}, 2)]
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_kpis_give_median_min_and_max_per_plan_and_the_baseline_keeps_its_null_reason
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_kpi_worst_case_names_the_condition_with_the_higher_median
FAILED lambdas/summary/tests/test_kpi.py::test_a_valid_seed_with_no_delivery_value_is_left_out_of_the_delivery_statistics_and_still_counts_as_a_seed
FAILED lambdas/summary/tests/test_kpi.py::test_a_delivery_kpi_of_zero_is_a_value_in_the_statistics_the_worst_case_and_the_comparison
4 failed, 6 passed, 31 deselected in 0.11s
[exit 1]
the container ran this copy (sha256 as on the host): yes
== copy m7
bb02cb4f17a7fe11df6a88d8e3eb003469863694dee7d95db16964e31fb028f1  lambdas/summary/sumo_summary/kpi.py
/w/lambdas/summary/tests/test_kpi.py:498: AssertionError: assert {'value': 402...ition': 'dry'} == {'value': 474...ion': 'storm'}
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_kpi_worst_case_names_the_condition_with_the_higher_median
1 failed, 9 passed, 31 deselected in 0.10s
[exit 1]
the container ran this copy (sha256 as on the host): yes
== copy m8
a18714ce903971c08c17672d49e250655a1eced4adab989779f3a4756c4def5e  lambdas/summary/sumo_summary/kpi.py
/w/lambdas/summary/tests/test_kpi.py:552: AssertionError: assert [] == [('dry', {'08...d968b9f'}, 2)]
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_plans_cannot_be_told_apart_while_the_gap_is_within_the_wider_spread[equal]
1 failed, 9 passed, 31 deselected in 0.10s
[exit 1]
the container ran this copy (sha256 as on the host): yes
== copy m9
1137ed28a5c87518a8c19ce74944ad8c536a814d4b24c2ce8e2178c23718d1d2  lambdas/summary/sumo_summary/kpi.py
/w/lambdas/summary/tests/test_kpi.py:552: AssertionError: assert [] == [('dry', {'08...d968b9f'}, 2)]
/w/lambdas/summary/tests/test_kpi.py:552: AssertionError: assert [] == [('dry', {'08...d968b9f'}, 2)]
/w/lambdas/summary/tests/test_kpi.py:552: AssertionError: assert [] == [('dry', {'08...d968b9f'}, 2)]
/w/lambdas/summary/tests/test_kpi.py:627: AssertionError: assert [] == [('dry', {'08...d968b9f'}, 2)]
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_plans_cannot_be_told_apart_while_the_gap_is_within_the_wider_spread[below]
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_plans_cannot_be_told_apart_while_the_gap_is_within_the_wider_spread[equal]
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_plans_cannot_be_told_apart_while_the_gap_is_within_the_wider_spread[mirrored]
FAILED lambdas/summary/tests/test_kpi.py::test_a_delivery_kpi_of_zero_is_a_value_in_the_statistics_the_worst_case_and_the_comparison
4 failed, 6 passed, 31 deselected in 0.11s
[exit 1]
the container ran this copy (sha256 as on the host): yes
== copy m10
c13a80cff5596cdfcd9a061e675909fc775f54d658e5cca99ec8a75de86e6bb8  lambdas/summary/sumo_summary/kpi.py
/w/lambdas/summary/tests/test_kpi.py:459: AssertionError: assert 'no valid run' == 'not computed until M5b'
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_kpis_give_median_min_and_max_per_plan_and_the_baseline_keeps_its_null_reason
1 failed, 9 passed, 31 deselected in 0.10s
[exit 1]
the container ran this copy (sha256 as on the host): yes
== summary of this call
m6: exit 1; 4 failed, 6 passed, 31 deselected in 0.11s; 4 failure lines; as expected: yes
m7: exit 1; 1 failed, 9 passed, 31 deselected in 0.10s; 1 failure lines; as expected: yes
m8: exit 1; 1 failed, 9 passed, 31 deselected in 0.10s; 1 failure lines; as expected: yes
m9: exit 1; 4 failed, 6 passed, 31 deselected in 0.11s; 4 failure lines; as expected: yes
m10: exit 1; 1 failed, 9 passed, 31 deselected in 0.10s; 1 failure lines; as expected: yes
[exit 0]
```

**38-11c** m11 to m15:

```
$ python3 /tmp/aiops-38/copies.py --stops m11 m12 m13 m14 m15
== copy m11
ca93b4e370f3554babb3f2c61077f91137188f128a26856fe612855d16aac16f  lambdas/summary/sumo_summary/kpi.py
/w/lambdas/summary/tests/test_kpi.py:443: assert (402.0, 402.0, 431.0) == (402, 389, 431)
/w/lambdas/summary/tests/test_kpi.py:469: assert (412.34, 412.34, 427.87) == (412.34, 398.13, 427.87)
/w/lambdas/summary/tests/test_kpi.py:487: assert (402.0, 402.0, 431.0) == (402, 389, 431)
/w/lambdas/summary/tests/test_kpi.py:552: AssertionError: assert [] == [('dry', {'08...d968b9f'}, 2)]
/w/lambdas/summary/tests/test_kpi.py:552: AssertionError: assert [] == [('dry', {'08...d968b9f'}, 2)]
/w/lambdas/summary/tests/test_kpi.py:558: assert (402.0, 402.0, 404.0) == (402, 400, 404)
/w/lambdas/summary/tests/test_kpi.py:552: AssertionError: assert [] == [('dry', {'08...d968b9f'}, 2)]
/w/lambdas/summary/tests/test_kpi.py:580: assert (410.0, 410.0, 431.0) == (410.0, 389, 431)
/w/lambdas/summary/tests/test_kpi.py:600: assert (416.5, 416.5, 431.0) == (416.5, 402, 431)
/w/lambdas/summary/tests/test_kpi.py:621: assert (4.0, 4.0, 5.0) == (4, 3, 5)
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_kpis_give_median_min_and_max_per_plan_and_the_baseline_keeps_its_null_reason
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_kpi_statistics_are_rounded_to_two_decimals
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_kpi_worst_case_names_the_condition_with_the_higher_median
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_plans_cannot_be_told_apart_while_the_gap_is_within_the_wider_spread[below]
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_plans_cannot_be_told_apart_while_the_gap_is_within_the_wider_spread[equal]
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_plans_cannot_be_told_apart_while_the_gap_is_within_the_wider_spread[above]
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_plans_cannot_be_told_apart_while_the_gap_is_within_the_wider_spread[mirrored]
FAILED lambdas/summary/tests/test_kpi.py::test_a_valid_seed_with_no_delivery_value_is_left_out_of_the_delivery_statistics_and_still_counts_as_a_seed
FAILED lambdas/summary/tests/test_kpi.py::test_an_invalid_seed_with_delivery_values_does_not_move_the_delivery_statistics
FAILED lambdas/summary/tests/test_kpi.py::test_a_delivery_kpi_of_zero_is_a_value_in_the_statistics_the_worst_case_and_the_comparison
10 failed, 31 deselected in 0.11s
[exit 1]
the container ran this copy (sha256 as on the host): yes
== copy m12
cb18fe3d116a24abba68a75449143a99621043c5e6b2507c43285a3a5f3bdf5f  lambdas/summary/sumo_summary/kpi.py
/w/lambdas/summary/tests/test_kpi.py:600: assert (431.0, 402.0, 880.0) == (416.5, 402, 431)
FAILED lambdas/summary/tests/test_kpi.py::test_an_invalid_seed_with_delivery_values_does_not_move_the_delivery_statistics
1 failed, 9 passed, 31 deselected in 0.11s
[exit 1]
the container ran this copy (sha256 as on the host): yes
== copy m13
5b00562a378edd072ff84d24ccbf0929f9b3fb80be6a9dd4f32b714f27413752  lambdas/summary/sumo_summary/kpi.py
/w/lambdas/summary/tests/test_kpi.py:552: AssertionError: assert [('dry', {'08...d968b9f'}, 2)] == []
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_plans_cannot_be_told_apart_while_the_gap_is_within_the_wider_spread[above]
1 failed, 9 passed, 31 deselected in 0.10s
[exit 1]
the container ran this copy (sha256 as on the host): yes
== copy m14
450b060aa39c37f9f194f29c90bc57e66001062cc782919abf5c4df9778f2430  lambdas/summary/sumo_summary/kpi.py
/w/lambdas/summary/tests/test_kpi.py:605: AssertionError: assert 3 == 2
FAILED lambdas/summary/tests/test_kpi.py::test_an_invalid_seed_with_delivery_values_does_not_move_the_delivery_statistics
1 failed, 9 passed, 31 deselected in 0.10s
[exit 1]
the container ran this copy (sha256 as on the host): yes
== copy m15
bfb96cd213e7e7c607f71c403f1c0f545bc88854bb66431906c12907b37df09e  lambdas/summary/sumo_summary/kpi.py
/w/lambdas/summary/tests/test_kpi.py:585: AssertionError: assert (2 == 3)
FAILED lambdas/summary/tests/test_kpi.py::test_a_valid_seed_with_no_delivery_value_is_left_out_of_the_delivery_statistics_and_still_counts_as_a_seed
1 failed, 9 passed, 31 deselected in 0.10s
[exit 1]
the container ran this copy (sha256 as on the host): yes
== summary of this call
m11: exit 1; 10 failed, 31 deselected in 0.11s; 10 failure lines; as expected: yes
m12: exit 1; 1 failed, 9 passed, 31 deselected in 0.11s; 1 failure lines; as expected: yes
m13: exit 1; 1 failed, 9 passed, 31 deselected in 0.10s; 1 failure lines; as expected: yes
m14: exit 1; 1 failed, 9 passed, 31 deselected in 0.10s; 1 failure lines; as expected: yes
m15: exit 1; 1 failed, 9 passed, 31 deselected in 0.10s; 1 failure lines; as expected: yes
[exit 0]
```

**38-11d** m16 to m20:

```
$ python3 /tmp/aiops-38/copies.py --stops m16 m17 m18 m19 m20
== copy m16
cdc08bf6887ed251915ff3567f0a4bb01f6dd0d43541c0001ee89335300cc913  lambdas/summary/sumo_summary/kpi.py
/w/lambdas/summary/tests/test_kpi.py:552: AssertionError: assert [('dry', {'089c958a5e81'}, 2)] == [('dry', {'08...d968b9f'}, 2)]
/w/lambdas/summary/tests/test_kpi.py:552: AssertionError: assert [('dry', {'089c958a5e81'}, 2)] == [('dry', {'08...d968b9f'}, 2)]
/w/lambdas/summary/tests/test_kpi.py:552: AssertionError: assert [('dry', {'089c958a5e81'}, 2)] == [('dry', {'08...d968b9f'}, 2)]
/w/lambdas/summary/tests/test_kpi.py:627: AssertionError: assert [('dry', {'089c958a5e81'}, 2)] == [('dry', {'08...d968b9f'}, 2)]
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_plans_cannot_be_told_apart_while_the_gap_is_within_the_wider_spread[below]
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_plans_cannot_be_told_apart_while_the_gap_is_within_the_wider_spread[equal]
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_plans_cannot_be_told_apart_while_the_gap_is_within_the_wider_spread[mirrored]
FAILED lambdas/summary/tests/test_kpi.py::test_a_delivery_kpi_of_zero_is_a_value_in_the_statistics_the_worst_case_and_the_comparison
4 failed, 6 passed, 31 deselected in 0.11s
[exit 1]
the container ran this copy (sha256 as on the host): yes
== copy m17
c8a045392a963b9251b4a0382cc7dbe91f37ccd76bfe26236fbaddfcc9f79e8e  lambdas/summary/sumo_summary/kpi.py
/w/lambdas/summary/tests/test_kpi.py:469: assert (412.34, 398.12, 427.87) == (412.34, 398.13, 427.87)
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_kpi_statistics_are_rounded_to_two_decimals
1 failed, 9 passed, 31 deselected in 0.10s
[exit 1]
the container ran this copy (sha256 as on the host): yes
== copy m18
c649d5a0cfa57dedc5f362b948c9569443ca4c87b413d0799facc8de156df63f  lambdas/summary/sumo_summary/kpi.py
/w/lambdas/summary/tests/test_kpi.py:469: assert (412.35, 398.13, 427.88) == (412.34, 398.13, 427.87)
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_kpi_statistics_are_rounded_to_two_decimals
1 failed, 9 passed, 31 deselected in 0.10s
[exit 1]
the container ran this copy (sha256 as on the host): yes
== copy m19
f70cda2a741b4746b5277324a646adcf1e6c53f27ebe38be5a105775751e0665  lambdas/summary/sumo_summary/kpi.py
/w/lambdas/summary/tests/test_kpi.py:552: AssertionError: assert [('delivery_m...d968b9f'}, 2)] == [('dry', {'08...d968b9f'}, 2)]
/w/lambdas/summary/tests/test_kpi.py:552: AssertionError: assert [('delivery_m...d968b9f'}, 2)] == [('dry', {'08...d968b9f'}, 2)]
/w/lambdas/summary/tests/test_kpi.py:552: AssertionError: assert [('delivery_m...d968b9f'}, 2)] == [('dry', {'08...d968b9f'}, 2)]
/w/lambdas/summary/tests/test_kpi.py:627: AssertionError: assert [('delivery_w...d968b9f'}, 2)] == [('dry', {'08...d968b9f'}, 2)]
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_plans_cannot_be_told_apart_while_the_gap_is_within_the_wider_spread[below]
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_plans_cannot_be_told_apart_while_the_gap_is_within_the_wider_spread[equal]
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_plans_cannot_be_told_apart_while_the_gap_is_within_the_wider_spread[mirrored]
FAILED lambdas/summary/tests/test_kpi.py::test_a_delivery_kpi_of_zero_is_a_value_in_the_statistics_the_worst_case_and_the_comparison
4 failed, 6 passed, 31 deselected in 0.11s
[exit 1]
the container ran this copy (sha256 as on the host): yes
== copy m20
69cc2ee5ecb3ac0f1ebe5b7b85af92db31b6f850787f307ae97632e4444e4512  lambdas/summary/sumo_summary/kpi.py
/w/lambdas/summary/tests/test_kpi.py:498: AssertionError: assert {'value': 513...ion': 'storm'} == {'value': 474...ion': 'storm'}
/w/lambdas/summary/tests/test_kpi.py:623: AssertionError: assert {'value': 7.0...ition': 'dry'} == {'value': 0, ...ition': 'dry'}
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_kpi_worst_case_names_the_condition_with_the_higher_median
FAILED lambdas/summary/tests/test_kpi.py::test_a_delivery_kpi_of_zero_is_a_value_in_the_statistics_the_worst_case_and_the_comparison
2 failed, 8 passed, 31 deselected in 0.10s
[exit 1]
the container ran this copy (sha256 as on the host): yes
== summary of this call
m16: exit 1; 4 failed, 6 passed, 31 deselected in 0.11s; 4 failure lines; as expected: yes
m17: exit 1; 1 failed, 9 passed, 31 deselected in 0.10s; 1 failure lines; as expected: yes
m18: exit 1; 1 failed, 9 passed, 31 deselected in 0.10s; 1 failure lines; as expected: yes
m19: exit 1; 4 failed, 6 passed, 31 deselected in 0.11s; 4 failure lines; as expected: yes
m20: exit 1; 2 failed, 8 passed, 31 deselected in 0.10s; 2 failure lines; as expected: yes
[exit 0]
```

**38-11e** m21 to m25:

```
$ python3 /tmp/aiops-38/copies.py --stops m21 m22 m23 m24 m25
== copy m21
aaf13fbf54d4afa9b8d85b7f02ab5048ce373eb573b427895f5ed24706f383d1  lambdas/summary/sumo_summary/kpi.py
/w/lambdas/summary/tests/test_kpi.py:500: AssertionError: assert {'value': 52....ion': 'storm'} == {'value': 66,...ition': 'dry'}
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_kpi_worst_case_names_the_condition_with_the_higher_median
1 failed, 9 passed, 31 deselected in 0.10s
[exit 1]
the container ran this copy (sha256 as on the host): yes
== copy m22
a23cf6756c314af4ff306afab13f1b25758aa5b99965dc086611515bdf5e53a8  lambdas/summary/sumo_summary/kpi.py
/w/lambdas/summary/tests/test_kpi.py:454: AssertionError: assert (5 == 3)
/w/lambdas/summary/tests/test_kpi.py:585: AssertionError: assert (5 == 3)
/w/lambdas/summary/tests/test_kpi.py:605: AssertionError: assert 5 == 2
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_kpis_give_median_min_and_max_per_plan_and_the_baseline_keeps_its_null_reason
FAILED lambdas/summary/tests/test_kpi.py::test_a_valid_seed_with_no_delivery_value_is_left_out_of_the_delivery_statistics_and_still_counts_as_a_seed
FAILED lambdas/summary/tests/test_kpi.py::test_an_invalid_seed_with_delivery_values_does_not_move_the_delivery_statistics
3 failed, 7 passed, 31 deselected in 0.11s
[exit 1]
the container ran this copy (sha256 as on the host): yes
== copy m23
05c91b7541b88b754c8b44b1aeccd38f301466fe425f78d3d9a9d4805663ba28  lambdas/summary/sumo_summary/kpi.py
/w/lambdas/summary/tests/test_kpi.py:606: AssertionError: assert {'planned': 3...iled': 0, ...} == {'planned': 3...iled': 0, ...}
FAILED lambdas/summary/tests/test_kpi.py::test_an_invalid_seed_with_delivery_values_does_not_move_the_delivery_statistics
1 failed, 9 passed, 31 deselected in 0.11s
[exit 1]
the container ran this copy (sha256 as on the host): yes
== copy m24
aa46f69b13e773f50cf7fe0edae5e2a4c552e9f88273b20d8b9587cc51be0f1c  lambdas/summary/sumo_summary/kpi.py
/w/lambdas/summary/tests/test_kpi.py:552: AssertionError: assert [] == [('dry', {'08...d968b9f'}, 2)]
/w/lambdas/summary/tests/test_kpi.py:627: AssertionError: assert [] == [('dry', {'08...d968b9f'}, 2)]
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_plans_cannot_be_told_apart_while_the_gap_is_within_the_wider_spread[mirrored]
FAILED lambdas/summary/tests/test_kpi.py::test_a_delivery_kpi_of_zero_is_a_value_in_the_statistics_the_worst_case_and_the_comparison
2 failed, 8 passed, 31 deselected in 0.10s
[exit 1]
the container ran this copy (sha256 as on the host): yes
== copy m25
be5d2cecca1b1a4bbda2f39afbce072b8b4236b7bf00f55091a913c0650d378f  lambdas/summary/sumo_summary/kpi.py
/w/lambdas/summary/tests/test_kpi.py:552: AssertionError: assert [] == [('dry', {'08...d968b9f'}, 2)]
/w/lambdas/summary/tests/test_kpi.py:552: AssertionError: assert [] == [('dry', {'08...d968b9f'}, 2)]
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_plans_cannot_be_told_apart_while_the_gap_is_within_the_wider_spread[below]
FAILED lambdas/summary/tests/test_kpi.py::test_delivery_plans_cannot_be_told_apart_while_the_gap_is_within_the_wider_spread[equal]
2 failed, 8 passed, 31 deselected in 0.11s
[exit 1]
the container ran this copy (sha256 as on the host): yes
== summary of this call
m21: exit 1; 1 failed, 9 passed, 31 deselected in 0.10s; 1 failure lines; as expected: yes
m22: exit 1; 3 failed, 7 passed, 31 deselected in 0.11s; 3 failure lines; as expected: yes
m23: exit 1; 1 failed, 9 passed, 31 deselected in 0.11s; 1 failure lines; as expected: yes
m24: exit 1; 2 failed, 8 passed, 31 deselected in 0.10s; 2 failure lines; as expected: yes
m25: exit 1; 2 failed, 8 passed, 31 deselected in 0.11s; 2 failure lines; as expected: yes
[exit 0]
```

**38-11f** m26 to m28:

```
$ python3 /tmp/aiops-38/copies.py --stops m26 m27 m28
== copy m26
cfbe0819b64fd6d229cd3e362ce2e4334619c18a3edd7ecc05155014dbf699ca  lambdas/summary/sumo_summary/kpi.py
/w/lambdas/summary/tests/test_kpi.py:619: assert (7.0, 7.0, 7.0) == (0, 0, 7)
FAILED lambdas/summary/tests/test_kpi.py::test_a_delivery_kpi_of_zero_is_a_value_in_the_statistics_the_worst_case_and_the_comparison
1 failed, 9 passed, 31 deselected in 0.11s
[exit 1]
the container ran this copy (sha256 as on the host): yes
== copy m27
1cc74f8ef6254234f9a1c92537a3954217c0896d0a1ed6741e83623ab85b4cff  lambdas/summary/sumo_summary/kpi.py
/w/lambdas/summary/tests/test_kpi.py:623: AssertionError: assert {'value': Non...dition': None} == {'value': 0, ...ition': 'dry'}
FAILED lambdas/summary/tests/test_kpi.py::test_a_delivery_kpi_of_zero_is_a_value_in_the_statistics_the_worst_case_and_the_comparison
1 failed, 9 passed, 31 deselected in 0.10s
[exit 1]
the container ran this copy (sha256 as on the host): yes
== copy m28
7c554b1382c37f7f031a638019c1e0bf301253e60a2bc617e502d6a273ac0882  lambdas/summary/sumo_summary/kpi.py
/w/lambdas/summary/tests/test_kpi.py:627: AssertionError: assert [] == [('dry', {'08...d968b9f'}, 2)]
FAILED lambdas/summary/tests/test_kpi.py::test_a_delivery_kpi_of_zero_is_a_value_in_the_statistics_the_worst_case_and_the_comparison
1 failed, 9 passed, 31 deselected in 0.10s
[exit 1]
the container ran this copy (sha256 as on the host): yes
== summary of this call
m26: exit 1; 1 failed, 9 passed, 31 deselected in 0.11s; 1 failure lines; as expected: yes
m27: exit 1; 1 failed, 9 passed, 31 deselected in 0.10s; 1 failure lines; as expected: yes
m28: exit 1; 1 failed, 9 passed, 31 deselected in 0.10s; 1 failure lines; as expected: yes
[exit 0]
```

### 38-12 Measured, not pinned: the scratch script and its output

Three behaviours measured through `summarize`. No committed test asserts any of them. The script's text:

```
$ cat /tmp/aiops-38/h_measure.py
"""Scratch measurements of ticket #38 (criterion H). Measured through kpi.summarize, reported, pinned by no test.

Run inside the container of lambdas/checks.sh, after the two installs, with the worktree at /w and this
folder at /scratch (read-only). Every value is an invented test value, not a traffic figure. It writes no file.
"""

import statistics
import sys
from decimal import Decimal

sys.path.insert(0, "/w/lambdas/summary/tests")
from conftest import EARLY, SUBMITTED, kpi_row, record, spec  # noqa: E402

from simkit import study  # noqa: E402
from sumo_summary import kpi  # noqa: E402

COLUMNS = ("delivery_median_duration_s", "delivery_p90_duration_s", "delivery_waiting_s")
TWO_WORLDS = {"dry": "golden-w1", "storm": "golden-w1-storm"}


def summarize(spec_obj, values):
    """values[(headway_min, condition)]: for each seed in order, the three delivery columns as the query's text."""
    planned = study.expand(spec_obj)
    recs = {r.variant_id: record(r) for r in planned}
    rows = []
    for rec in recs.values():
        run = rec.variant
        if run.baseline:
            rows.append(kpi_row(rec))
        else:
            got = values[(run.deliveries[0].headway_min, run.scenario.condition)][run.seed - 1]
            rows.append(kpi_row(rec, **dict(zip(COLUMNS, got))))
    records = {vid: (rec, EARLY) for vid, rec in recs.items()}
    return kpi.summarize(spec_obj.study_id, planned, records, rows, SUBMITTED, spec_obj.render.best,
                         spec_obj.render.worst)


def plan(out, headway):
    return next(p for p in out.plans if not p.baseline and p.parameters["deliveries"][0]["headway_min"] == headway)


def rows_for(column, texts, others):
    """One seed per text: `column` takes the text, the other two columns take `others`."""
    return [tuple(text if c == column else others[c] for c in COLUMNS) for text in texts]


def bound(label, column, h4_texts, h6_texts, others):
    out = summarize(spec(), {(4, "dry"): rows_for(column, h4_texts, others),
                             (6, "dry"): rows_for(column, h6_texts, others)})
    h4, h6 = plan(out, 4.0), plan(out, 6.0)
    sa, sb = h4.by_condition["dry"].kpi[column], h6.by_condition["dry"].kpi[column]
    spread_a, spread_b = sa.max - sa.min, sb.max - sb.min
    gap = abs(sa.median - sb.median)
    listed = [c for c in out.cannot_tell_apart if c.kpi == column]
    da, db = [Decimal(t) for t in h4_texts], [Decimal(t) for t in h6_texts]
    exact_gap = abs(statistics.median(da) - statistics.median(db))
    exact_spread = max(max(da) - min(da), max(db) - min(db))
    print(f"H1 {label}: {column}")
    print(f"  input, seeds 1 to 3: headway 4 {h4_texts}; headway 6 {h6_texts}")
    print(f"  summary, headway 4: median {sa.median!r} min {sa.min!r} max {sa.max!r}; spread max - min = {spread_a!r}")
    print(f"  summary, headway 6: median {sb.median!r} min {sb.min!r} max {sb.max!r}; spread max - min = {spread_b!r}")
    print(f"  wider spread {max(spread_a, spread_b)!r}; gap between medians {gap!r}; "
          f"gap <= wider spread: {gap <= max(spread_a, spread_b)}")
    print(f"  as written, in decimal: gap {exact_gap}, wider spread {exact_spread}, "
          f"gap not larger than the wider spread: {exact_gap <= exact_spread}")
    print(f"  listed in cannot_tell_apart under {column}: {'yes' if listed else 'no'} "
          f"(entries under that KPI: {len(listed)})")


def half(label, column, texts, others):
    two = spec(seeds=2)
    whole = [("455", "601", "97"), ("478", "533", "120")]
    out = summarize(two, {(4, "dry"): rows_for(column, texts, others), (6, "dry"): whole})
    cond = plan(out, 4.0).by_condition["dry"]
    stat = cond.kpi[column]
    before = statistics.median([float(t) for t in texts])
    exact = statistics.median([Decimal(t) for t in texts])
    way = "up" if Decimal(repr(stat.median)) > exact else "down"
    print(f"H2 {label}: {column}")
    print(f"  input, seeds 1 and 2: headway 4 {texts}; valid seeds {cond.seeds}")
    print(f"  median before rounding: {before!r}; as written, in decimal: {exact}")
    print(f"  summary: median {stat.median!r} min {stat.min!r} max {stat.max!r}; the half went {way}")


def tie():
    two = spec(conditions=["dry", "storm"], scenario={**spec().scenario.model_dump(), "worlds": TWO_WORLDS})
    values = {
        (4, "dry"): [("431", "492", "41"), ("389", "517", "85"), ("402", "448", "66")],
        (4, "storm"): [("474", "566", "52"), ("468", "603", "66"), ("513", "571", "91")],
        (6, "dry"): [("455", "601", "97"), ("478", "533", "120"), ("419", "560", "61")],
        (6, "storm"): [("497", "552", "131"), ("506", "529", "104"), ("489", "547", "126")],
    }
    out = summarize(two, values)
    h4 = plan(out, 4.0)
    column = "delivery_waiting_s"
    print(f"H3 two conditions with the same median: {column}, headway 4")
    for condition in ("dry", "storm"):
        stat = h4.by_condition[condition].kpi[column]
        texts = [row[2] for row in values[(4, condition)]]
        print(f"  {condition}: input, seeds 1 to 3 {texts}; summary median {stat.median!r} min {stat.min!r} "
              f"max {stat.max!r}")
    worst = h4.worst_case[column]
    print(f"  worst case: value {worst.value!r}, condition {worst.condition!r}")
    print(f"  conditions in the summary's order: {list(h4.by_condition)}")


def main():
    durations = {"delivery_median_duration_s": "400", "delivery_p90_duration_s": "500"}
    others = {"delivery_p90_duration_s": "500", "delivery_waiting_s": "50"}
    print(f"python {sys.version.split()[0]}")
    bound("(a) small values", "delivery_waiting_s", ["0.1", "0.2", "0.3"], ["0.4", "0.4", "0.4"], durations)
    bound("(b) the same shape at a realistic size", "delivery_median_duration_s", ["300.1", "300.2", "300.3"],
          ["300.4", "300.4", "300.4"], others)
    half("(a)", "delivery_waiting_s", ["10.01", "10.02"], durations)
    half("(b)", "delivery_median_duration_s", ["410.01", "410.02"], others)
    tie()


if __name__ == "__main__":
    main()
[exit 0]
```

Its run, in the same container setup, with the scratch folder mounted read-only at `/scratch`. The first `sha256sum` line shows that it ran the worktree's unchanged `kpi.py`:

```
$ docker run --rm --platform linux/amd64 --memory 2g -e PYTHONPYCACHEPREFIX=/tmp/pycache -v simkit-pip-cache:/root/.cache/pip -v /home/ubuntu/.aiops/worktrees/m5b-fix:/w -v /tmp/aiops-38:/scratch:ro -w /w python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016 sh -c 'set -e; pip install -q --root-user-action=ignore -e "sim[dev]"; pip install -q --root-user-action=ignore -e "lambdas/summary[dev]"; sha256sum lambdas/summary/sumo_summary/kpi.py /scratch/h_measure.py; python /scratch/h_measure.py'
8e1159816f605faabf6fd64e95a7087a34d1fd67685928945be5e9027131ca17  lambdas/summary/sumo_summary/kpi.py
5b69873e395b9668f7f6a739f28f6fa33e9a8a95d42f9931a2846e8246310734  /scratch/h_measure.py
python 3.12.16
H1 (a) small values: delivery_waiting_s
  input, seeds 1 to 3: headway 4 ['0.1', '0.2', '0.3']; headway 6 ['0.4', '0.4', '0.4']
  summary, headway 4: median 0.2 min 0.1 max 0.3; spread max - min = 0.19999999999999998
  summary, headway 6: median 0.4 min 0.4 max 0.4; spread max - min = 0.0
  wider spread 0.19999999999999998; gap between medians 0.2; gap <= wider spread: False
  as written, in decimal: gap 0.2, wider spread 0.2, gap not larger than the wider spread: True
  listed in cannot_tell_apart under delivery_waiting_s: no (entries under that KPI: 0)
H1 (b) the same shape at a realistic size: delivery_median_duration_s
  input, seeds 1 to 3: headway 4 ['300.1', '300.2', '300.3']; headway 6 ['300.4', '300.4', '300.4']
  summary, headway 4: median 300.2 min 300.1 max 300.3; spread max - min = 0.19999999999998863
  summary, headway 6: median 300.4 min 300.4 max 300.4; spread max - min = 0.0
  wider spread 0.19999999999998863; gap between medians 0.19999999999998863; gap <= wider spread: True
  as written, in decimal: gap 0.2, wider spread 0.2, gap not larger than the wider spread: True
  listed in cannot_tell_apart under delivery_median_duration_s: yes (entries under that KPI: 1)
H2 (a): delivery_waiting_s
  input, seeds 1 and 2: headway 4 ['10.01', '10.02']; valid seeds 2
  median before rounding: 10.015; as written, in decimal: 10.015
  summary: median 10.02 min 10.01 max 10.02; the half went up
H2 (b): delivery_median_duration_s
  input, seeds 1 and 2: headway 4 ['410.01', '410.02']; valid seeds 2
  median before rounding: 410.015; as written, in decimal: 410.015
  summary: median 410.01 min 410.01 max 410.02; the half went down
H3 two conditions with the same median: delivery_waiting_s, headway 4
  dry: input, seeds 1 to 3 ['41', '85', '66']; summary median 66.0 min 41.0 max 85.0
  storm: input, seeds 1 to 3 ['52', '66', '91']; summary median 66.0 min 52.0 max 91.0
  worst case: value 66.0, condition 'dry'
  conditions in the summary's order: ['dry', 'storm']
[exit 0]
```

### 38-13 Verification 1 on the final files

The summary's package has 60 tests: the 50 of block 38-1 and the 10 new ones.

```
$ bash lambdas/checks.sh lambdas/summary
== lambdas/summary
............................................................             [100%]
60 passed in 0.25s
[exit 0]
```

### 38-14 Verification 2 on the final files

CI's "Lambda and CLI tests" step for the three packages.

```
$ bash lambdas/checks.sh lambdas/expand lambdas/summary cli
== lambdas/expand
..............................                                           [100%]
30 passed in 0.18s
== lambdas/summary
............................................................             [100%]
60 passed in 0.19s
== cli
.............................................                            [100%]
45 passed in 0.79s
[exit 0]
```

### 38-15 The script that put this section into this file (`build_docs60.py`)

It holds this section's own sentences and pastes the saved blocks between them. Before it writes, it checks that each `cat` block equals the script on disk, its own text included, and that each saved run is on the side of the last change to `test_kpi.py` that this section says. Its text:

```
$ cat /tmp/aiops-38/build_docs60.py
"""Scratch tool of ticket #38: put the "Ticket #38" section at the end of docs/60-evidence/m5b-personas-deliveries.md.

Usage: python3 /tmp/aiops-38/build_docs60.py

It pastes the saved blocks (/tmp/aiops-38/out/) unchanged between the section's own sentences. It runs no command.
Everything before the section's heading stays as it is; an earlier copy of the section is replaced.
Before it writes, it checks that:
- each saved "cat" block equals the script's text on disk now (this script's own text too);
- each saved run that the section places after the last change to test_kpi.py is later than that change, and each
  one it places before the change is earlier.
"""

import pathlib
import sys

WORKTREE = pathlib.Path("/home/ubuntu/.aiops/worktrees/m5b-fix")
DOC = WORKTREE / "docs/60-evidence/m5b-personas-deliveries.md"
TESTS = WORKTREE / "lambdas/summary/tests/test_kpi.py"
SCRATCH = pathlib.Path("/tmp/aiops-38")
OUT = SCRATCH / "out"
HEADING = "## Ticket #38 (28 Dec 2026): the summary tested with real delivery KPI values"
FENCE = "`" * 3

# the saved "cat" blocks and the scripts they show
SCRIPTS = {
    "38-cat-run.txt": "run.py",
    "38-cat-make-copies.txt": "make_copies.py",
    "38-cat-copies.txt": "copies.py",
    "38-cat-h.txt": "h_measure.py",
    "38-cat-build.txt": "build_docs60.py",
}
# saved runs from before the last change to test_kpi.py, and saved runs on the final file
BEFORE = ["38-v1-before.txt", "38-collect-before.txt", "38-date-start.txt", "38-pre-state.txt", "38-pre-date.txt",
          "38-pre-a.txt", "38-pre-b.txt"]
AFTER = ["38-8a.txt", "38-8b.txt", "38-8c.txt", "38-8d.txt", "38-8e.txt", "38-8f.txt", "38-collect-after.txt",
         "38-matrix.txt", "38-stops-a.txt", "38-stops-b.txt", "38-stops-c.txt", "38-stops-d.txt", "38-stops-e.txt",
         "38-stops-f.txt", "38-h.txt", "38-v1-after.txt", "38-v2-after.txt"]


def block(name: str) -> str:
    text = (OUT / name).read_text(encoding="utf-8")
    assert FENCE not in text, name
    assert text.startswith("$ ") and text.rstrip("\n").splitlines()[-1].startswith("[exit "), name
    return f"{FENCE}\n{text.rstrip(chr(10))}\n{FENCE}\n"


def checks() -> None:
    for name, script in SCRIPTS.items():
        saved = (OUT / name).read_text(encoding="utf-8").splitlines()
        now = [line.rstrip() for line in (SCRATCH / script).read_text(encoding="utf-8").splitlines()]
        assert saved[0] == f"$ cat {SCRATCH / script}" and saved[-1] == "[exit 0]", name
        assert saved[1:-1] == now, f"{name} is not the text of {script} as it is now"
    changed = TESTS.stat().st_mtime
    for name in BEFORE:
        assert (OUT / name).stat().st_mtime < changed, f"{name} is not from before the last change to test_kpi.py"
    for name in AFTER:
        assert (OUT / name).stat().st_mtime > changed, f"{name} is not later than the last change to test_kpi.py"


HEAD = f"""{HEADING}

This section is apart from the tasks above, and the head of this file does not describe it. It ran:
- on the agent host (Linux, Docker), in the AIOps loop;
- in the worktree at commit `0ad1b89` (branch `aiops/m5b-fix`), with this ticket's changes uncommitted;
- on 28 Dec 2026 (`date -u` in blocks 38-3, 38-7 and 38-16).

The work had two rounds, with a review inside Kiro between them:
- **The first round** wrote six test functions (8 test ids) and the changed copies m1 to m21.
- **The second round** wrote the changed copies m22 to m28 and ran them against the first round's tests (block 38-7). Then it added one case to the bound test and one test function. `test_kpi.py` has not changed since.

How to read it:
- **Blocks are numbered 38-1 to 38-16.** Each starts with the command as run and ends with its exit code.
- **Two groups of blocks show an earlier state of `test_kpi.py`, and say so:** blocks 38-1 to 38-3 are from before the first edit, and block 38-7 is from before the second round's edit. Every other run of the tests is later than the last change to `test_kpi.py` (block 38-16).
- **What is removed:** pip's upgrade notices, blank lines, and spaces at the end of a line. From the blocks that print a script's text (`cat`) only spaces at the end of a line are removed.
- **`/tmp/aiops-38/` is a scratch folder outside the repository.** It holds the scripts, the changed copies of `kpi.py` and the saved outputs. This section holds the text of every script and the diff of every changed copy, so it can be checked without that folder. The scripts are:
  - `run.py` (block 38-4), which runs one command and prints its block;
  - `make_copies.py` (block 38-5), which writes the changed copies;
  - `copies.py` (block 38-6), which runs the tests against a copy;
  - `h_measure.py` (block 38-12), the measurements;
  - `build_docs60.py` (block 38-15), which put this section into this file.
- **`run.py` ran every command here** and printed its block. With `--out <file>` it also saved the block; without it, it writes nothing. `build_docs60.py` pasted the saved blocks between this section's own sentences, unchanged. It runs no command.
- **The container runs** are line 12 of `lambdas/checks.sh` with `--memory 2g`, and for the changed copies:
  - the copy mounted read-only over `lambdas/summary/sumo_summary/kpi.py`;
  - `-e PYTHONPYCACHEPREFIX=/tmp/pycache`, a path inside the container. Without it Python caches `kpi.py`'s bytecode in the worktree and trusts that cache when the source's size and modification time (to the second) match. A copy of the same size written in the same second would then run another copy's code, and a changed copy would seem to pass;
  - `sha256sum lambdas/summary/sumo_summary/kpi.py` inside the container, so each run shows which copy it ran.

Nothing ran against AWS. Every value in the new tests and in the measurements is an invented test value, not a traffic figure.
"""

PARTS = [
    ("### 38-1 Verification 1 before any change",
     "`git status --short` was empty before this run. The summary's package has 50 tests.",
     ["38-v1-before.txt"]),
    ("### 38-2 The test ids of `test_kpi.py` before the change",
     "The same container setup as the runs below, with `pytest --collect-only`: 31 test ids.",
     ["38-collect-before.txt"]),
    ("### 38-3 The time before the first edit",
     "Taken right after blocks 38-1 and 38-2.",
     ["38-date-start.txt"]),
    ("### 38-4 The script that runs a command and prints its block (`run.py`)",
     "",
     ["38-cat-run.txt"]),
    ("### 38-5 The changed copies of `kpi.py`: the generator and its check",
     "Each copy is the worktree's `kpi.py` with one line changed. The generator refuses a change whose old text is "
     "not on the named line exactly once. Its text:",
     ["38-cat-make-copies.txt"]),
    ("",
     "The copies were written with `--write`: m1 to m21 in the first round, m22 to m28 in the second. This run, "
     "without it, writes nothing: it compares the copies on disk with what the generator would write. There are 28 "
     "changed copies and the control, which equals the worktree's file.",
     ["38-generator-check.txt"]),
    ("### 38-6 The driver that runs the tests against a copy (`copies.py`)",
     "For each copy it prints the `diff` against the worktree's `kpi.py`, the `docker run` command, the "
     "container's output and both exit codes, and it checks that the container's `sha256sum` line names the copy. "
     "With `--stops` it prints, of all that, only the lines its text names. Its text:",
     ["38-cat-copies.txt"]),
    ("### 38-7 Before the second round's change: the copies m22 to m28 against the first round's tests",
     "These blocks are about the state before the second round changed `test_kpi.py`. The file was then as the "
     "first round left it: 39 test ids, last changed at 03:05 UTC. `kpi.py` is `main`'s:",
     ["38-pre-state.txt", "38-pre-date.txt"]),
    ("",
     "The driver marks a changed copy that passes every test \"as expected: NO\" and exits 1. In these two blocks "
     "that mark is the finding: the first round's tests did not catch that change.\n\n"
     "**38-7a** m22 to m25. m24 passed all 39 test ids:",
     ["38-pre-a.txt"]),
    ("",
     "**38-7b** m26 to m28. Each of the three passed all 39 test ids:",
     ["38-pre-b.txt"]),
    ("",
     "So four of the seven new copies passed every test of the first round: m24, m26, m27 and m28. The other three "
     "(m22, m23 and m25) failed at least one.",
     []),
    ("### 38-8 The control and every changed copy, on the final `test_kpi.py`",
     "Six calls of the driver. In each, `diff` exits 1 for a changed copy (the files differ) and 0 for the "
     "control; pytest exits 1 when a test failed. The driver exits 0 when the control passed, every changed copy "
     "failed at least one test, and every container ran the copy it was given. All six calls exit 0.\n\n"
     "**38-8a** The control (41 passed) and m1 to m4:",
     ["38-8a.txt"]),
    ("", "**38-8b** m5 to m9:", ["38-8b.txt"]),
    ("", "**38-8c** m10 to m14:", ["38-8c.txt"]),
    ("", "**38-8d** m15 to m19:", ["38-8d.txt"]),
    ("", "**38-8e** m20 to m24:", ["38-8e.txt"]),
    ("", "**38-8f** m25 to m28:", ["38-8f.txt"]),
    ("### 38-9 The test ids of `test_kpi.py` after the change",
     "41 test ids. The last 10 are new; they come from 7 test functions.",
     ["38-collect-after.txt"]),
    ("### 38-10 Each new test id and the copies it failed under",
     "The driver's second form reads the saved blocks 38-2, 38-9 and 38-8a to 38-8f (the files named on its "
     "command line hold exactly those blocks) and counts their `FAILED` lines. Every new test id failed under at "
     "least one copy. \"existing\" counts the 31 earlier tests of `test_kpi.py`.",
     ["38-matrix.txt"]),
    ("### 38-11 The line each new test stopped at, per copy",
     "A second run of every changed copy, on the new tests only, with `--tb=line` in place of `--tb=no -rf`. "
     "These six blocks are the driver's own output. With `--stops` it prints, per copy, these lines of the "
     "container's output, unchanged and in their order: the `sha256sum` line, the line each failed test stopped "
     "at, the `FAILED` lines and the result line; then the container's exit code.\n\n"
     "- **The stop lines and the `FAILED` lines are in the same order** (pytest prints both in the order the tests "
     "ran), so the first stop line belongs to the first `FAILED` line.\n"
     "- **Each copy's `diff` and `docker run` line are in block 38-8.** Here the `docker run` line differs only "
     "in pytest's arguments, which `copies.py` builds (block 38-6).\n"
     "- **A path under `/w/`** is the worktree's path inside the container.\n\n"
     "**38-11a** m1 to m5:",
     ["38-stops-a.txt"]),
    ("", "**38-11b** m6 to m10:", ["38-stops-b.txt"]),
    ("", "**38-11c** m11 to m15:", ["38-stops-c.txt"]),
    ("", "**38-11d** m16 to m20:", ["38-stops-d.txt"]),
    ("", "**38-11e** m21 to m25:", ["38-stops-e.txt"]),
    ("", "**38-11f** m26 to m28:", ["38-stops-f.txt"]),
    ("### 38-12 Measured, not pinned: the scratch script and its output",
     "Three behaviours measured through `summarize`. No committed test asserts any of them. The script's text:",
     ["38-cat-h.txt"]),
    ("",
     "Its run, in the same container setup, with the scratch folder mounted read-only at `/scratch`. The first "
     "`sha256sum` line shows that it ran the worktree's unchanged `kpi.py`:",
     ["38-h.txt"]),
    ("### 38-13 Verification 1 on the final files",
     "The summary's package has 60 tests: the 50 of block 38-1 and the 10 new ones.",
     ["38-v1-after.txt"]),
    ("### 38-14 Verification 2 on the final files",
     "CI's \"Lambda and CLI tests\" step for the three packages.",
     ["38-v2-after.txt"]),
    ("### 38-15 The script that put this section into this file (`build_docs60.py`)",
     "It holds this section's own sentences and pastes the saved blocks between them. Before it writes, it checks "
     "that each `cat` block equals the script on disk, its own text included, and that each saved run is on the "
     "side of the last change to `test_kpi.py` that this section says. Its text:",
     ["38-cat-build.txt"]),
    ("### 38-16 The final state",
     "`test_kpi.py` was last changed after the runs of block 38-7 and before every saved run on the final file "
     "(the control and the copies, the test ids, the runs of block 38-11, the measurements, and verifications 1 "
     "and 2). `kpi.py` was not changed on that day:",
     ["38-final-ls.txt"]),
    ("",
     "The three changed files, and nothing changed under `lambdas/summary/sumo_summary/` or in `conftest.py` "
     "(the second command prints nothing):",
     ["38-final-status.txt", "38-final-nochange.txt"]),
    ("", "The head commit and the time at the end:", ["38-final-head.txt", "38-date-end.txt"]),
]


def main() -> int:
    checks()
    text = DOC.read_text(encoding="utf-8")
    base = text.split("\n" + HEADING + "\n")[0]
    assert base.endswith(FENCE + "\n"), "the file before the section must end with its last block"
    out = [HEAD]
    missing = []
    for heading, words, names in PARTS:
        if heading:
            out.append(f"\n{heading}\n")
        if words:
            out.append(f"\n{words}\n")
        for name in names:
            if (OUT / name).is_file():
                out.append("\n" + block(name))
            else:
                missing.append(name)
                out.append(f"\n(block {name} not saved yet)\n")
    section = "".join(out)
    for number, line in enumerate(section.split("\n"), 1):
        assert line == line.rstrip() and "\r" not in line, f"line {number} of the section: {line!r}"
    DOC.write_text(base + "\n" + section, encoding="utf-8", newline="\n")
    print(f"section: {len(section.splitlines())} lines; file: {len((base + chr(10) + section).splitlines())} lines; "
          f"blocks not saved yet: {missing or 'none'}")
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
[exit 0]
```

**Note (28 Dec 2026, after the loop's review).** The script's text above is as it ran. After the loop's review, one sentence was removed by hand from the text under the heading of block 38-1, because no block shows what it says. So the text under that heading differs from the script's text in that one sentence.

### 38-16 The final state

`test_kpi.py` was last changed after the runs of block 38-7 and before every saved run on the final file (the control and the copies, the test ids, the runs of block 38-11, the measurements, and verifications 1 and 2). `kpi.py` was not changed on that day:

```
$ ls -l --time-style=full-iso lambdas/summary/sumo_summary/kpi.py lambdas/summary/tests/test_kpi.py /tmp/aiops-38/out/38-pre-a.txt /tmp/aiops-38/out/38-pre-b.txt /tmp/aiops-38/out/38-v1-after.txt /tmp/aiops-38/out/38-collect-after.txt /tmp/aiops-38/out/38-8a.txt /tmp/aiops-38/out/38-8b.txt /tmp/aiops-38/out/38-8c.txt /tmp/aiops-38/out/38-8d.txt /tmp/aiops-38/out/38-8e.txt /tmp/aiops-38/out/38-8f.txt /tmp/aiops-38/out/38-matrix.txt /tmp/aiops-38/out/38-stops-a.txt /tmp/aiops-38/out/38-stops-b.txt /tmp/aiops-38/out/38-stops-c.txt /tmp/aiops-38/out/38-stops-d.txt /tmp/aiops-38/out/38-stops-e.txt /tmp/aiops-38/out/38-stops-f.txt /tmp/aiops-38/out/38-h.txt /tmp/aiops-38/out/38-v2-after.txt
-rw-rw-r-- 1 ubuntu ubuntu  9972 2026-12-28 03:58:42.856491783 +0000 /tmp/aiops-38/out/38-8a.txt
-rw-rw-r-- 1 ubuntu ubuntu  8351 2026-12-28 03:59:42.219464178 +0000 /tmp/aiops-38/out/38-8b.txt
-rw-rw-r-- 1 ubuntu ubuntu  8826 2026-12-28 04:00:38.955714780 +0000 /tmp/aiops-38/out/38-8c.txt
-rw-rw-r-- 1 ubuntu ubuntu  8240 2026-12-28 04:01:38.368884312 +0000 /tmp/aiops-38/out/38-8d.txt
-rw-rw-r-- 1 ubuntu ubuntu  7879 2026-12-28 04:02:35.536242674 +0000 /tmp/aiops-38/out/38-8e.txt
-rw-rw-r-- 1 ubuntu ubuntu  5814 2026-12-28 04:03:24.056126131 +0000 /tmp/aiops-38/out/38-8f.txt
-rw-rw-r-- 1 ubuntu ubuntu  4153 2026-12-28 03:57:43.086509288 +0000 /tmp/aiops-38/out/38-collect-after.txt
-rw-rw-r-- 1 ubuntu ubuntu  2745 2026-12-28 04:10:13.868672510 +0000 /tmp/aiops-38/out/38-h.txt
-rw-rw-r-- 1 ubuntu ubuntu  2569 2026-12-28 04:03:32.157450548 +0000 /tmp/aiops-38/out/38-matrix.txt
-rw-rw-r-- 1 ubuntu ubuntu  6229 2026-12-28 03:54:51.774476948 +0000 /tmp/aiops-38/out/38-pre-a.txt
-rw-rw-r-- 1 ubuntu ubuntu  3606 2026-12-28 03:55:29.518068275 +0000 /tmp/aiops-38/out/38-pre-b.txt
-rw-rw-r-- 1 ubuntu ubuntu  8250 2026-12-28 04:04:30.439873354 +0000 /tmp/aiops-38/out/38-stops-a.txt
-rw-rw-r-- 1 ubuntu ubuntu  4274 2026-12-28 04:05:30.425650379 +0000 /tmp/aiops-38/out/38-stops-b.txt
-rw-rw-r-- 1 ubuntu ubuntu  4729 2026-12-28 04:06:29.062351686 +0000 /tmp/aiops-38/out/38-stops-c.txt
-rw-rw-r-- 1 ubuntu ubuntu  4672 2026-12-28 04:07:27.179062239 +0000 /tmp/aiops-38/out/38-stops-d.txt
-rw-rw-r-- 1 ubuntu ubuntu  3722 2026-12-28 04:08:24.927980899 +0000 /tmp/aiops-38/out/38-stops-e.txt
-rw-rw-r-- 1 ubuntu ubuntu  1738 2026-12-28 04:09:02.285578961 +0000 /tmp/aiops-38/out/38-stops-f.txt
-rw-rw-r-- 1 ubuntu ubuntu   168 2026-12-28 03:57:21.195254994 +0000 /tmp/aiops-38/out/38-v1-after.txt
-rw-rw-r-- 1 ubuntu ubuntu   410 2026-12-28 04:10:30.262601060 +0000 /tmp/aiops-38/out/38-v2-after.txt
-rw-rw-r-- 1 ubuntu ubuntu 16179 2026-12-08 09:22:02.665737704 +0000 lambdas/summary/sumo_summary/kpi.py
-rw-rw-r-- 1 ubuntu ubuntu 35633 2026-12-28 03:56:40.670283823 +0000 lambdas/summary/tests/test_kpi.py
[exit 0]
```

The three changed files, and nothing changed under `lambdas/summary/sumo_summary/` or in `conftest.py` (the second command prints nothing):

```
$ git status --short --untracked-files=all
 M docs/50-implementations/m5b-personas-deliveries.md
 M docs/60-evidence/m5b-personas-deliveries.md
 M lambdas/summary/tests/test_kpi.py
[exit 0]
```

```
$ git diff --stat -- lambdas/summary/sumo_summary lambdas/summary/tests/conftest.py
[exit 0]
```

The head commit and the time at the end:

```
$ git log -1 --format=%H
0ad1b89f1e02e98db173840ff7c26c270793f10a
[exit 0]
```

```
$ date -u
Mon Dec 28 04:15:35 UTC 2026
[exit 0]
```

## Ticket #38, after the loop's review (28 Dec 2026)

This section is apart from the one before it. What that section's head says about its commands and about blocks 38-1 to 38-16 is about that section only. This one ran:
- on the agent host, in the AIOps loop, on 28 Dec 2026 (block 38-17);
- in the same worktree, now at commit `c19e29a` (block 38-20), with this ticket's changes uncommitted (block 38-18).

How to read it:
- **Blocks are numbered 38-17 to 38-28.** Each starts with the command as run and ends with its exit code.
- **Each command was run directly in the shell,** one command per call, from the worktree's root. None was run through `run.py`.
- **This section was written by hand,** not by `build_docs60.py`.
- **Nothing is removed from the outputs** except spaces at the end of a line, where a line had any. pip's upgrade notices and the empty lines are kept as printed.
- **Blocks 38-17 to 38-26 ran before any file was edited after the review,** in the order shown.
- **Blocks 38-27 and 38-28 ran after the edits.** When they ran, this file ended with block 38-26, so the hash of this file in block 38-28 is the hash of that state.
- **The three changed copies of `kpi.py` (blocks 38-24 to 38-26) existed only inside their containers.** Each container copied the package to its own `/tmp/try`, changed one line there with `sed`, and was removed when it ended (`--rm`).

Nothing ran against AWS.

### 38-17 The time at the start

```
$ date -u
Mon Dec 28 07:25:43 UTC 2026
[exit 0]
```

### 38-18 The worktree before the edits

Three changed files, and no untracked one.

```
$ git status --short --untracked-files=all
 M docs/50-implementations/m5b-personas-deliveries.md
 M docs/60-evidence/m5b-personas-deliveries.md
 M lambdas/summary/tests/test_kpi.py
[exit 0]
```

### 38-19 Five hashes before the edits

The three changed files of block 38-18, then `kpi.py` and `conftest.py`.

```
$ sha256sum lambdas/summary/tests/test_kpi.py docs/50-implementations/m5b-personas-deliveries.md docs/60-evidence/m5b-personas-deliveries.md lambdas/summary/sumo_summary/kpi.py lambdas/summary/tests/conftest.py
d78a9cd5c12a78e46de5b372895bd93dd486c36c39476b1d67f9d4c6047e6a1b  lambdas/summary/tests/test_kpi.py
60a6fd951cce3afb1d19d7797b2585df9d90547bb5dd193466a238903788942e  docs/50-implementations/m5b-personas-deliveries.md
b7add70f488e10f13170218b28736a9d96b64fac64954b1f5bb03930bddf646e  docs/60-evidence/m5b-personas-deliveries.md
8e1159816f605faabf6fd64e95a7087a34d1fd67685928945be5e9027131ca17  lambdas/summary/sumo_summary/kpi.py
6e791672a1667b7366fef17d3d4f74ac78c23bacb93e2fd95fc53a6edc45ead7  lambdas/summary/tests/conftest.py
[exit 0]
```

### 38-20 The head commit

```
$ git log -1 --format=%H
c19e29a07af47c9ccbf7d79d14ed79205b506b50
[exit 0]
```

### 38-21 The files that differ between `0ad1b89` and `c19e29a`

Ten files: `.kiro/agents/kiro-orchestrator.json` and nine under `ops/aiops/`.

```
$ git diff --stat 0ad1b89f1e02e98db173840ff7c26c270793f10a c19e29a07af47c9ccbf7d79d14ed79205b506b50
 .kiro/agents/kiro-orchestrator.json        |   4 +
 ops/aiops/CONTEXT.md                       |   4 +-
 ops/aiops/README.md                        |  13 +-
 ops/aiops/RULES.md                         |   5 +
 ops/aiops/guard.py                         | 568 +++++++++++++++++++++++++++--
 ops/aiops/kiro/make_agents.py              |   5 +-
 ops/aiops/kiro/prompts/kiro-verifier.md    |   2 +
 ops/aiops/kiro/prompts/kiro-worker-lead.md |   1 +
 ops/aiops/prompts/brief.md                 |   2 +-
 ops/aiops/test_guard.py                    | 265 +++++++++++++-
 10 files changed, 834 insertions(+), 35 deletions(-)
[exit 0]
```

### 38-22 Verification 1 on `c19e29a`

The summary's package: 60 passed.

```
$ bash lambdas/checks.sh lambdas/summary

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
== lambdas/summary

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
............................................................             [100%]
60 passed in 0.19s
[exit 0]
```

### 38-23 Verification 2 on `c19e29a`

Three packages: 30, 60 and 45 passed.

```
$ bash lambdas/checks.sh lambdas/expand lambdas/summary cli

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
== lambdas/expand

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
..............................                                           [100%]
30 passed in 0.18s
== lambdas/summary

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
............................................................             [100%]
60 passed in 0.19s
== cli

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
.............................................                            [100%]
45 passed in 0.79s
[exit 0]
```

### 38-24 Line 257 of `kpi.py`, changed in a copy

The `diff` shows one changed line, line 257. The printed path is the copy's: with `PYTHONPATH=/tmp/try`, Python imports `sumo_summary.kpi` from there. Then `test_kpi.py` gives 41 passed.

```
$ docker run --memory 2g --rm --platform linux/amd64 -e PYTHONPYCACHEPREFIX=/tmp/pycache -v simkit-pip-cache:/root/.cache/pip -v /home/ubuntu/.aiops/worktrees/m5b-fix:/w -w /w python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016 sh -c 'set -e; pip install -q --root-user-action=ignore -e "sim[dev]"; pip install -q --root-user-action=ignore -e "lambdas/summary[dev]"; mkdir /tmp/try; cp -r lambdas/summary/sumo_summary /tmp/try/; sed -i "257s/is not None]/is not None and not r.no_baseline]/" /tmp/try/sumo_summary/kpi.py; diff lambdas/summary/sumo_summary/kpi.py /tmp/try/sumo_summary/kpi.py || true; export PYTHONPATH=/tmp/try; python -c "import sumo_summary.kpi as k; print(k.__file__)"; pytest -q --tb=line lambdas/summary/tests/test_kpi.py'

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
257c257
<             values = [r.kpi[name] for r in valid if r.kpi[name] is not None]
---
>             values = [r.kpi[name] for r in valid if r.kpi[name] is not None and not r.no_baseline]
/tmp/try/sumo_summary/kpi.py
.........................................                                [100%]
41 passed in 0.17s
[exit 0]
```

### 38-25 Line 289 of `kpi.py`, changed in a copy

The same command with another `sed` expression. One changed line, line 289; the copy's path; 41 passed.

```
$ docker run --memory 2g --rm --platform linux/amd64 -e PYTHONPYCACHEPREFIX=/tmp/pycache -v simkit-pip-cache:/root/.cache/pip -v /home/ubuntu/.aiops/worktrees/m5b-fix:/w -w /w python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016 sh -c 'set -e; pip install -q --root-user-action=ignore -e "sim[dev]"; pip install -q --root-user-action=ignore -e "lambdas/summary[dev]"; mkdir /tmp/try; cp -r lambdas/summary/sumo_summary /tmp/try/; sed -i "289s/abs(sa.median - sb.median)/sb.median - sa.median/" /tmp/try/sumo_summary/kpi.py; diff lambdas/summary/sumo_summary/kpi.py /tmp/try/sumo_summary/kpi.py || true; export PYTHONPATH=/tmp/try; python -c "import sumo_summary.kpi as k; print(k.__file__)"; pytest -q --tb=line lambdas/summary/tests/test_kpi.py'

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
289c289
<                     if abs(sa.median - sb.median) <= spread:
---
>                     if sb.median - sa.median <= spread:
/tmp/try/sumo_summary/kpi.py
.........................................                                [100%]
41 passed in 0.17s
[exit 0]
```

### 38-26 Line 232 of `kpi.py`, changed in a copy

The same command with another `sed` expression. One changed line, line 232; the copy's path; 41 passed.

```
$ docker run --memory 2g --rm --platform linux/amd64 -e PYTHONPYCACHEPREFIX=/tmp/pycache -v simkit-pip-cache:/root/.cache/pip -v /home/ubuntu/.aiops/worktrees/m5b-fix:/w -w /w python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016 sh -c 'set -e; pip install -q --root-user-action=ignore -e "sim[dev]"; pip install -q --root-user-action=ignore -e "lambdas/summary[dev]"; mkdir /tmp/try; cp -r lambdas/summary/sumo_summary /tmp/try/; sed -i "232s/median=_round(statistics.median(values))/median=statistics.median([_round(v) for v in values])/" /tmp/try/sumo_summary/kpi.py; diff lambdas/summary/sumo_summary/kpi.py /tmp/try/sumo_summary/kpi.py || true; export PYTHONPATH=/tmp/try; python -c "import sumo_summary.kpi as k; print(k.__file__)"; pytest -q --tb=line lambdas/summary/tests/test_kpi.py'

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
232c232
<     return KpiStat(median=_round(statistics.median(values)), min=_round(min(values)), max=_round(max(values)),
---
>     return KpiStat(median=statistics.median([_round(v) for v in values]), min=_round(min(values)), max=_round(max(values)),
/tmp/try/sumo_summary/kpi.py
.........................................                                [100%]
41 passed in 0.17s
[exit 0]
```

### 38-27 `git diff --check` after the edits

It prints nothing.

```
$ git diff --check
[exit 0]
```

### 38-28 The worktree and the five hashes after the edits

The same three files as in block 38-18, and no untracked one.

```
$ git status --short --untracked-files=all
 M docs/50-implementations/m5b-personas-deliveries.md
 M docs/60-evidence/m5b-personas-deliveries.md
 M lambdas/summary/tests/test_kpi.py
[exit 0]
```

The hashes of `test_kpi.py`, `kpi.py` and `conftest.py` are those of block 38-19. The second hash is the edited docs/50. The third is this file as it was when the command ran, ending with block 38-26.

```
$ sha256sum lambdas/summary/tests/test_kpi.py docs/50-implementations/m5b-personas-deliveries.md docs/60-evidence/m5b-personas-deliveries.md lambdas/summary/sumo_summary/kpi.py lambdas/summary/tests/conftest.py
d78a9cd5c12a78e46de5b372895bd93dd486c36c39476b1d67f9d4c6047e6a1b  lambdas/summary/tests/test_kpi.py
66b94718a832fb998f3d29924bca35a2a960f05ffa5bfdfad363c19afb3daca2  docs/50-implementations/m5b-personas-deliveries.md
4b75a301f9eb897de66183950377fd97b0326ab6193ccc204eaeb67720230a76  docs/60-evidence/m5b-personas-deliveries.md
8e1159816f605faabf6fd64e95a7087a34d1fd67685928945be5e9027131ca17  lambdas/summary/sumo_summary/kpi.py
6e791672a1667b7366fef17d3d4f74ac78c23bacb93e2fd95fc53a6edc45ead7  lambdas/summary/tests/conftest.py
[exit 0]
```

**Note (28 Dec 2026, after block 38-28).** Blocks 38-27 and 38-28 ran after the edits that the head of this section speaks of. One correction to docs/50 was made later: its line 202 now names the sub-section "Review inside Kiro: what it found" where it said "last part of this section", and one bullet on that line was added under "What was corrected" in its last sub-section. So every block of this section shows the state before that correction, and the second hash in block 38-28 is docs/50 before it.
