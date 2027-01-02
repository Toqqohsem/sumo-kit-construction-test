# M5a Population generator: evidence (stage 60)

Real output of every task's verification command from `.kiro/specs/m5a-population/tasks.md`, tasks 1–10, run in order on 7 Dec 2026 on the build branch at commit `b665bfc`, on Windows 11 with Git Bash and Docker Desktop. Each block starts with the command as run and ends with its exit code. The pytest commands are tasks.md's with `-vv` added, so every test is named. Only pip upgrade notices and blank lines are removed.

Nothing ran against AWS. `cdk synth` ran only inside `infra/scripts/ci-local.sh`, in a container with no network and no credentials. The upload script ran only inside pytest cases, in a container, against a stub `aws` first on `PATH` with the environment sealed; the section of ticket #51 says which cases, and which copies of the script. Every table, polygon and trip model used here is the invented synthetic region (D7); no real figure was read. Tasks 12, 15 and 16 and ticket #51, each in its own section below, are the exceptions: Task 12 was run on 24 Dec 2026 and reads the real sources; Task 15 was run on 28 Dec 2026 (UTC) on the agent host, where the full host run includes the test that checks the committed source files against their pinned hashes; Task 16 was run on 1 Jan 2027 (UTC) on the agent host, on tables that its own tests invent, and its full host run includes the test that checks the committed source files against their pinned hashes; and ticket #51 was run on 29 Dec 2026 (UTC) on the agent host, where each of its two full host runs includes a test that checks the committed source files against their pinned hashes (its section names it).

## Task 1: Settings, sources and trip-model models; the synthetic region

```
$ bash sim/tools/host_checks.sh sim/tests/unit/pop/test_pop_config.py sim/tests/unit/test_schema_export.py -vv
All checks passed!
============================= test session starts ==============================
platform linux -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0 -- /usr/local/bin/python3.12
cachedir: .pytest_cache
rootdir: /w/sim
configfile: pyproject.toml
collecting ... collected 24 items
sim/tests/unit/pop/test_pop_config.py::test_klang_valley_settings_and_sources_load_and_agree PASSED [  4%]
sim/tests/unit/pop/test_pop_config.py::test_the_trip_model_template_fails_the_gate_with_every_reason PASSED [  8%]
sim/tests/unit/pop/test_pop_config.py::test_the_synthetic_settings_load PASSED [ 12%]
sim/tests/unit/pop/test_pop_config.py::test_invalid_settings_are_refused[change0] PASSED [ 16%]
sim/tests/unit/pop/test_pop_config.py::test_invalid_settings_are_refused[change1] PASSED [ 20%]
sim/tests/unit/pop/test_pop_config.py::test_invalid_settings_are_refused[change2] PASSED [ 25%]
sim/tests/unit/pop/test_pop_config.py::test_invalid_settings_are_refused[change3] PASSED [ 29%]
sim/tests/unit/pop/test_pop_config.py::test_invalid_settings_are_refused[change4] PASSED [ 33%]
sim/tests/unit/pop/test_pop_config.py::test_invalid_settings_are_refused[change5] PASSED [ 37%]
sim/tests/unit/pop/test_pop_config.py::test_invalid_settings_are_refused[change6] PASSED [ 41%]
sim/tests/unit/pop/test_pop_config.py::test_invalid_settings_are_refused[change7] PASSED [ 45%]
sim/tests/unit/pop/test_pop_config.py::test_invalid_settings_are_refused[change8] PASSED [ 50%]
sim/tests/unit/pop/test_pop_config.py::test_invalid_settings_are_refused[change9] PASSED [ 54%]
sim/tests/unit/pop/test_pop_config.py::test_invalid_settings_are_refused[change10] PASSED [ 58%]
sim/tests/unit/pop/test_pop_config.py::test_invalid_settings_are_refused[change11] PASSED [ 62%]
sim/tests/unit/pop/test_pop_config.py::test_a_name_key_must_name_a_known_source PASSED [ 66%]
sim/tests/unit/pop/test_pop_config.py::test_sources_rules PASSED         [ 70%]
sim/tests/unit/pop/test_pop_config.py::test_the_synthetic_trip_model_is_refused_outside_tests_and_passes_inside PASSED [ 75%]
sim/tests/unit/pop/test_pop_config.py::test_day_start_mapping PASSED     [ 79%]
sim/tests/unit/test_schema_export.py::test_committed_schemas_equal_fresh_export PASSED [ 83%]
sim/tests/unit/test_schema_export.py::test_column_types_are_m1_types PASSED [ 87%]
sim/tests/unit/test_schema_export.py::test_no_reserved_or_duplicate_column_names PASSED [ 91%]
sim/tests/unit/test_schema_export.py::test_sort_keys_are_columns PASSED  [ 95%]
sim/tests/unit/test_schema_export.py::test_every_table_has_variant_id_and_units_on_numbers PASSED [100%]
============================== 24 passed in 1.83s ==============================
[exit 0]
```

## Task 2: Import

```
$ bash sim/tools/host_checks.sh sim/tests/unit/pop/test_pop_sources.py -vv
All checks passed!
============================= test session starts ==============================
platform linux -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0 -- /usr/local/bin/python3.12
cachedir: .pytest_cache
rootdir: /w/sim
configfile: pyproject.toml
collecting ... collected 84 items
sim/tests/unit/pop/test_pop_sources.py::test_the_synthetic_region_imports PASSED [  1%]
sim/tests/unit/pop/test_pop_sources.py::test_forbidden_columns_are_dropped_and_named PASSED [  2%]
sim/tests/unit/pop/test_pop_sources.py::test_forbidden_tokens[ethnicity-True] PASSED [  3%]
sim/tests/unit/pop/test_pop_sources.py::test_forbidden_tokens[Ethnic_Group-True] PASSED [  4%]
sim/tests/unit/pop/test_pop_sources.py::test_forbidden_tokens[race-True] PASSED [  5%]
sim/tests/unit/pop/test_pop_sources.py::test_forbidden_tokens[religiousAffiliation-True] PASSED [  7%]
sim/tests/unit/pop/test_pop_sources.py::test_forbidden_tokens[bangsa-True] PASSED [  8%]
sim/tests/unit/pop/test_pop_sources.py::test_forbidden_tokens[kaum-True] PASSED [  9%]
sim/tests/unit/pop/test_pop_sources.py::test_forbidden_tokens[etnik-True] PASSED [ 10%]
sim/tests/unit/pop/test_pop_sources.py::test_forbidden_tokens[agama-True] PASSED [ 11%]
sim/tests/unit/pop/test_pop_sources.py::test_forbidden_tokens[nama-True] PASSED [ 13%]
sim/tests/unit/pop/test_pop_sources.py::test_forbidden_tokens[first_name-True] PASSED [ 14%]
sim/tests/unit/pop/test_pop_sources.py::test_forbidden_tokens[names-True] PASSED [ 15%]
sim/tests/unit/pop/test_pop_sources.py::test_forbidden_tokens[trace-False] PASSED [ 16%]
sim/tests/unit/pop/test_pop_sources.py::test_forbidden_tokens[rename_flag-False] PASSED [ 17%]
sim/tests/unit/pop/test_pop_sources.py::test_forbidden_tokens[district-False] PASSED [ 19%]
sim/tests/unit/pop/test_pop_sources.py::test_forbidden_tokens[state-False] PASSED [ 20%]
sim/tests/unit/pop/test_pop_sources.py::test_forbidden_tokens[maker-False] PASSED [ 21%]
sim/tests/unit/pop/test_pop_sources.py::test_forbidden_tokens[measure-False] PASSED [ 22%]
sim/tests/unit/pop/test_pop_sources.py::test_forbidden_tokens[races_total-True] PASSED [ 23%]
sim/tests/unit/pop/test_pop_sources.py::test_forbidden_tokens[racial_group-True] PASSED [ 25%]
sim/tests/unit/pop/test_pop_sources.py::test_forbidden_tokens[Surname-True] PASSED [ 26%]
sim/tests/unit/pop/test_pop_sources.py::test_forbidden_tokens[fullName-True] PASSED [ 27%]
sim/tests/unit/pop/test_pop_sources.py::test_forbidden_tokens[embraces-False] PASSED [ 28%]
sim/tests/unit/pop/test_pop_sources.py::test_forbidden_tokens[lastname_initial-True] PASSED [ 29%]
sim/tests/unit/pop/test_pop_sources.py::test_year_ranges_pick_the_old_spelling PASSED [ 30%]
sim/tests/unit/pop/test_pop_sources.py::test_a_district_missing_from_a_table_stops_the_build PASSED [ 32%]
sim/tests/unit/pop/test_pop_sources.py::test_without_state_tables_a_federal_territory_is_missing PASSED [ 33%]
sim/tests/unit/pop/test_pop_sources.py::test_a_missing_year_stops_the_build PASSED [ 34%]
sim/tests/unit/pop/test_pop_sources.py::test_percent_shares_and_their_rounding_bound PASSED [ 35%]
sim/tests/unit/pop/test_pop_sources.py::test_hashes_are_checked PASSED   [ 36%]
sim/tests/unit/pop/test_pop_sources.py::test_a_reader_stops_on_a_missing_column PASSED [ 38%]
sim/tests/unit/pop/test_pop_sources.py::test_inspect_needs_no_sources_file PASSED [ 39%]
sim/tests/unit/pop/test_pop_sources.py::test_a_renamed_ethnicity_column_stops_the_build PASSED [ 40%]
sim/tests/unit/pop/test_pop_sources.py::test_a_repeated_row_stops_the_build[population_district] PASSED [ 41%]
sim/tests/unit/pop/test_pop_sources.py::test_a_repeated_row_stops_the_build[lfs_state_sex] PASSED [ 42%]
sim/tests/unit/pop/test_pop_sources.py::test_a_repeated_row_stops_the_build[employment_sector] PASSED [ 44%]
sim/tests/unit/pop/test_pop_sources.py::test_a_repeated_row_stops_the_build[wages_occupation] PASSED [ 45%]
sim/tests/unit/pop/test_pop_sources.py::test_nan_infinite_and_negative_figures_stop_the_build[nan-not a finite number] PASSED [ 46%]
sim/tests/unit/pop/test_pop_sources.py::test_nan_infinite_and_negative_figures_stop_the_build[inf-not a finite number] PASSED [ 47%]
sim/tests/unit/pop/test_pop_sources.py::test_nan_infinite_and_negative_figures_stop_the_build[-1.0-not negative] PASSED [ 48%]
sim/tests/unit/pop/test_pop_sources.py::test_a_bad_figure_in_a_row_the_build_never_reads_is_left_alone PASSED [ 50%]
sim/tests/unit/pop/test_pop_sources.py::test_every_reader_checks_every_column[employment_sector-date] PASSED [ 51%]
sim/tests/unit/pop/test_pop_sources.py::test_every_reader_checks_every_column[employment_sector-sector] PASSED [ 52%]
sim/tests/unit/pop/test_pop_sources.py::test_every_reader_checks_every_column[employment_sector-sex] PASSED [ 53%]
sim/tests/unit/pop/test_pop_sources.py::test_every_reader_checks_every_column[employment_sector-proportion] PASSED [ 54%]
sim/tests/unit/pop/test_pop_sources.py::test_every_reader_checks_every_column[hh_income-date] PASSED [ 55%]
sim/tests/unit/pop/test_pop_sources.py::test_every_reader_checks_every_column[hh_income-income_mean] PASSED [ 57%]
sim/tests/unit/pop/test_pop_sources.py::test_every_reader_checks_every_column[hh_income-income_median] PASSED [ 58%]
sim/tests/unit/pop/test_pop_sources.py::test_every_reader_checks_every_column[hh_poverty-date] PASSED [ 59%]
sim/tests/unit/pop/test_pop_sources.py::test_every_reader_checks_every_column[hh_poverty-poverty_absolute] PASSED [ 60%]
sim/tests/unit/pop/test_pop_sources.py::test_every_reader_checks_every_column[hh_poverty-poverty_relative] PASSED [ 61%]
sim/tests/unit/pop/test_pop_sources.py::test_every_reader_checks_every_column[lfs_district-date] PASSED [ 63%]
sim/tests/unit/pop/test_pop_sources.py::test_every_reader_checks_every_column[lfs_district-state] PASSED [ 64%]
sim/tests/unit/pop/test_pop_sources.py::test_every_reader_checks_every_column[lfs_district-district] PASSED [ 65%]
sim/tests/unit/pop/test_pop_sources.py::test_every_reader_checks_every_column[lfs_district-lf_employed] PASSED [ 66%]
sim/tests/unit/pop/test_pop_sources.py::test_every_reader_checks_every_column[lfs_district-lf_unemployed] PASSED [ 67%]
sim/tests/unit/pop/test_pop_sources.py::test_every_reader_checks_every_column[lfs_district-lf_outside] PASSED [ 69%]
sim/tests/unit/pop/test_pop_sources.py::test_every_reader_checks_every_column[lfs_state_sex-date] PASSED [ 70%]
sim/tests/unit/pop/test_pop_sources.py::test_every_reader_checks_every_column[lfs_state_sex-state] PASSED [ 71%]
sim/tests/unit/pop/test_pop_sources.py::test_every_reader_checks_every_column[lfs_state_sex-sex] PASSED [ 72%]
sim/tests/unit/pop/test_pop_sources.py::test_every_reader_checks_every_column[lfs_state_sex-lf_employed] PASSED [ 73%]
sim/tests/unit/pop/test_pop_sources.py::test_every_reader_checks_every_column[lfs_state_sex-lf_unemployed] PASSED [ 75%]
sim/tests/unit/pop/test_pop_sources.py::test_every_reader_checks_every_column[lfs_state_sex-lf_outside] PASSED [ 76%]
sim/tests/unit/pop/test_pop_sources.py::test_every_reader_checks_every_column[population_district-date] PASSED [ 77%]
sim/tests/unit/pop/test_pop_sources.py::test_every_reader_checks_every_column[population_district-state] PASSED [ 78%]
sim/tests/unit/pop/test_pop_sources.py::test_every_reader_checks_every_column[population_district-district] PASSED [ 79%]
sim/tests/unit/pop/test_pop_sources.py::test_every_reader_checks_every_column[population_district-sex] PASSED [ 80%]
sim/tests/unit/pop/test_pop_sources.py::test_every_reader_checks_every_column[population_district-age] PASSED [ 82%]
sim/tests/unit/pop/test_pop_sources.py::test_every_reader_checks_every_column[population_district-ethnicity] PASSED [ 83%]
sim/tests/unit/pop/test_pop_sources.py::test_every_reader_checks_every_column[population_district-population] PASSED [ 84%]
sim/tests/unit/pop/test_pop_sources.py::test_every_reader_checks_every_column[transcribed-district] PASSED [ 85%]
sim/tests/unit/pop/test_pop_sources.py::test_every_reader_checks_every_column[transcribed-measure] PASSED [ 86%]
sim/tests/unit/pop/test_pop_sources.py::test_every_reader_checks_every_column[transcribed-value] PASSED [ 88%]
sim/tests/unit/pop/test_pop_sources.py::test_every_reader_checks_every_column[transcribed-unit] PASSED [ 89%]
sim/tests/unit/pop/test_pop_sources.py::test_every_reader_checks_every_column[wages_occupation-date] PASSED [ 90%]
sim/tests/unit/pop/test_pop_sources.py::test_every_reader_checks_every_column[wages_occupation-sex] PASSED [ 91%]
sim/tests/unit/pop/test_pop_sources.py::test_every_reader_checks_every_column[wages_occupation-occupation] PASSED [ 92%]
sim/tests/unit/pop/test_pop_sources.py::test_every_reader_checks_every_column[wages_occupation-recipients] PASSED [ 94%]
sim/tests/unit/pop/test_pop_sources.py::test_a_reader_checks_types PASSED [ 95%]
sim/tests/unit/pop/test_pop_sources.py::test_csv_reading PASSED          [ 96%]
sim/tests/unit/pop/test_pop_sources.py::test_both_vehicle_shares_are_range_checked PASSED [ 97%]
sim/tests/unit/pop/test_pop_sources.py::test_a_transcription_needs_its_document_hash PASSED [ 98%]
sim/tests/unit/pop/test_pop_sources.py::test_inspect_prints_the_columns_of_a_table_that_does_not_fit PASSED [100%]
============================== 84 passed in 4.99s ==============================
[exit 0]
```

## Task 3: Persons and ids

```
$ bash sim/tools/host_checks.sh sim/tests/unit/pop/test_pop_persons.py -vv
All checks passed!
============================= test session starts ==============================
platform linux -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0 -- /usr/local/bin/python3.12
cachedir: .pytest_cache
rootdir: /w/sim
configfile: pyproject.toml
collecting ... collected 8 items
sim/tests/unit/pop/test_pop_persons.py::test_exact_cell_counts[1.0-1000] PASSED [ 12%]
sim/tests/unit/pop/test_pop_persons.py::test_exact_cell_counts[0.01-10] PASSED [ 25%]
sim/tests/unit/pop/test_pop_persons.py::test_decimal_rounding_where_float_differs PASSED [ 37%]
sim/tests/unit/pop/test_pop_persons.py::test_cell_count_refusals PASSED  [ 50%]
sim/tests/unit/pop/test_pop_persons.py::test_persons_match_their_cells_and_repeat_with_the_seed PASSED [ 62%]
sim/tests/unit/pop/test_pop_persons.py::test_the_district_code_keeps_draws_apart PASSED [ 75%]
sim/tests/unit/pop/test_pop_persons.py::test_ids PASSED                  [ 87%]
sim/tests/unit/pop/test_pop_persons.py::test_ids_are_unique_sortable_and_usable_in_sumo PASSED [100%]
============================== 8 passed in 0.77s ===============================
[exit 0]
```

## Task 4: Households, income, vehicles, home places

```
$ bash sim/tools/host_checks.sh sim/tests/unit/pop/test_pop_households.py -vv
All checks passed!
============================= test session starts ==============================
platform linux -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0 -- /usr/local/bin/python3.12
cachedir: .pytest_cache
rootdir: /w/sim
configfile: pyproject.toml
collecting ... collected 24 items
sim/tests/unit/pop/test_pop_households.py::test_lambda_hits_the_mean[1.01] PASSED [  4%]
sim/tests/unit/pop/test_pop_households.py::test_lambda_hits_the_mean[1.5] PASSED [  8%]
sim/tests/unit/pop/test_pop_households.py::test_lambda_hits_the_mean[2.2] PASSED [ 12%]
sim/tests/unit/pop/test_pop_households.py::test_lambda_hits_the_mean[3.2] PASSED [ 16%]
sim/tests/unit/pop/test_pop_households.py::test_lambda_hits_the_mean[3.6] PASSED [ 20%]
sim/tests/unit/pop/test_pop_households.py::test_lambda_hits_the_mean[4.7] PASSED [ 25%]
sim/tests/unit/pop/test_pop_households.py::test_lambda_hits_the_mean[9.0] PASSED [ 29%]
sim/tests/unit/pop/test_pop_households.py::test_lambda_stops_at_or_below_one[1.0] PASSED [ 33%]
sim/tests/unit/pop/test_pop_households.py::test_lambda_stops_at_or_below_one[0.9] PASSED [ 37%]
sim/tests/unit/pop/test_pop_households.py::test_lambda_stops_at_or_below_one[0.0] PASSED [ 41%]
sim/tests/unit/pop/test_pop_households.py::test_inversion_draws_are_zero_truncated PASSED [ 45%]
sim/tests/unit/pop/test_pop_households.py::test_sizes_reach_the_persons_exactly PASSED [ 50%]
sim/tests/unit/pop/test_pop_households.py::test_every_person_in_one_household_with_an_adult_head PASSED [ 54%]
sim/tests/unit/pop/test_pop_households.py::test_too_few_heads_stops PASSED [ 58%]
sim/tests/unit/pop/test_pop_households.py::test_households_repeat_with_the_seed PASSED [ 62%]
sim/tests/unit/pop/test_pop_households.py::test_the_lognormal_fit PASSED [ 66%]
sim/tests/unit/pop/test_pop_households.py::test_bands_and_poverty_line PASSED [ 70%]
sim/tests/unit/pop/test_pop_households.py::test_exact_vehicle_counts PASSED [ 75%]
sim/tests/unit/pop/test_pop_households.py::test_band_index_agrees_with_a_plain_ray_cast PASSED [ 79%]
sim/tests/unit/pop/test_pop_households.py::test_band_index_at_vertices_band_edges_and_the_bounding_box PASSED [ 83%]
sim/tests/unit/pop/test_pop_households.py::test_m5a_reads_the_region_geojson_m3_writes PASSED [ 87%]
sim/tests/unit/pop/test_pop_households.py::test_the_polygons_file_needs_its_extract_hash PASSED [ 91%]
sim/tests/unit/pop/test_pop_households.py::test_every_home_lies_inside_its_district PASSED [ 95%]
sim/tests/unit/pop/test_pop_households.py::test_the_polygons_file_is_checked PASSED [100%]
============================= 24 passed in 12.55s ==============================
[exit 0]
```

## Task 5: Labour, sector, occupation, driving style, route familiarity

```
$ bash sim/tools/host_checks.sh sim/tests/unit/pop/test_pop_labour_style.py -vv
All checks passed!
============================= test session starts ==============================
platform linux -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0 -- /usr/local/bin/python3.12
cachedir: .pytest_cache
rootdir: /w/sim
configfile: pyproject.toml
collecting ... collected 9 items
sim/tests/unit/pop/test_pop_labour_style.py::test_ipf_meets_both_margins_and_keeps_the_odds_ratio PASSED [ 11%]
sim/tests/unit/pop/test_pop_labour_style.py::test_ipf_stops_on_an_impossible_table PASSED [ 22%]
sim/tests/unit/pop/test_pop_labour_style.py::test_largest_remainder_ties_break_in_the_fixed_order PASSED [ 33%]
sim/tests/unit/pop/test_pop_labour_style.py::test_statuses_sectors_and_jobs PASSED [ 44%]
sim/tests/unit/pop/test_pop_labour_style.py::test_sector_and_job_mixes_are_by_sex PASSED [ 55%]
sim/tests/unit/pop/test_pop_labour_style.py::test_categories_draw_in_sorted_order PASSED [ 66%]
sim/tests/unit/pop/test_pop_labour_style.py::test_style_is_null_without_shares_and_drawn_from_shares_alone PASSED [ 77%]
sim/tests/unit/pop/test_pop_labour_style.py::test_style_draw_has_a_single_call_site PASSED [ 88%]
sim/tests/unit/pop/test_pop_labour_style.py::test_route_familiarity_is_null PASSED [100%]
============================== 9 passed in 1.02s ===============================
[exit 0]
```

## Task 6: Trips, behind the gate

```
$ bash sim/tools/host_checks.sh sim/tests/unit/pop/test_pop_trips.py -vv
All checks passed!
============================= test session starts ==============================
platform linux -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0 -- /usr/local/bin/python3.12
cachedir: .pytest_cache
rootdir: /w/sim
configfile: pyproject.toml
collecting ... collected 50 items
sim/tests/unit/pop/test_pop_trips.py::test_the_template_fails_with_every_reason PASSED [  2%]
sim/tests/unit/pop/test_pop_trips.py::test_each_gate_rule[age bands] PASSED [  4%]
sim/tests/unit/pop/test_pop_trips.py::test_each_gate_rule[age bands ignored] PASSED [  6%]
sim/tests/unit/pop/test_pop_trips.py::test_each_gate_rule[approval] PASSED [  8%]
sim/tests/unit/pop/test_pop_trips.py::test_each_gate_rule[assumption on employed_only] PASSED [ 10%]
sim/tests/unit/pop/test_pop_trips.py::test_each_gate_rule[assumption on labour_status] PASSED [ 12%]
sim/tests/unit/pop/test_pop_trips.py::test_each_gate_rule[bin shape] PASSED [ 14%]
sim/tests/unit/pop/test_pop_trips.py::test_each_gate_rule[day_start] PASSED [ 16%]
sim/tests/unit/pop/test_pop_trips.py::test_each_gate_rule[destination a string] PASSED [ 18%]
sim/tests/unit/pop/test_pop_trips.py::test_each_gate_rule[distribution an int] PASSED [ 20%]
sim/tests/unit/pop/test_pop_trips.py::test_each_gate_rule[gap] PASSED    [ 22%]
sim/tests/unit/pop/test_pop_trips.py::test_each_gate_rule[gravity] PASSED [ 24%]
sim/tests/unit/pop/test_pop_trips.py::test_each_gate_rule[key a list] PASSED [ 26%]
sim/tests/unit/pop/test_pop_trips.py::test_each_gate_rule[key field] PASSED [ 28%]
sim/tests/unit/pop/test_pop_trips.py::test_each_gate_rule[mode without class] PASSED [ 30%]
sim/tests/unit/pop/test_pop_trips.py::test_each_gate_rule[mode_vehicle a list] PASSED [ 32%]
sim/tests/unit/pop/test_pop_trips.py::test_each_gate_rule[modes an int] PASSED [ 34%]
sim/tests/unit/pop/test_pop_trips.py::test_each_gate_rule[negative] PASSED [ 36%]
sim/tests/unit/pop/test_pop_trips.py::test_each_gate_rule[not a number] PASSED [ 38%]
sim/tests/unit/pop/test_pop_trips.py::test_each_gate_rule[overlap] PASSED [ 40%]
sim/tests/unit/pop/test_pop_trips.py::test_each_gate_rule[parameters ignored] PASSED [ 42%]
sim/tests/unit/pop/test_pop_trips.py::test_each_gate_rule[profiles a mapping] PASSED [ 44%]
sim/tests/unit/pop/test_pop_trips.py::test_each_gate_rule[purpose without profile] PASSED [ 46%]
sim/tests/unit/pop/test_pop_trips.py::test_each_gate_rule[purposes an int] PASSED [ 48%]
sim/tests/unit/pop/test_pop_trips.py::test_each_gate_rule[return_home] PASSED [ 50%]
sim/tests/unit/pop/test_pop_trips.py::test_each_gate_rule[source a list] PASSED [ 52%]
sim/tests/unit/pop/test_pop_trips.py::test_each_gate_rule[source id a list] PASSED [ 54%]
sim/tests/unit/pop/test_pop_trips.py::test_each_gate_rule[straddle] PASSED [ 56%]
sim/tests/unit/pop/test_pop_trips.py::test_each_gate_rule[sum] PASSED    [ 58%]
sim/tests/unit/pop/test_pop_trips.py::test_each_gate_rule[thin source] PASSED [ 60%]
sim/tests/unit/pop/test_pop_trips.py::test_each_gate_rule[todo] PASSED   [ 62%]
sim/tests/unit/pop/test_pop_trips.py::test_each_gate_rule[trip count] PASSED [ 64%]
sim/tests/unit/pop/test_pop_trips.py::test_each_gate_rule[trips_per_day an int] PASSED [ 66%]
sim/tests/unit/pop/test_pop_trips.py::test_each_gate_rule[two profiles for a purpose] PASSED [ 68%]
sim/tests/unit/pop/test_pop_trips.py::test_each_gate_rule[unknown source] PASSED [ 70%]
sim/tests/unit/pop/test_pop_trips.py::test_each_gate_rule[vehicle class] PASSED [ 72%]
sim/tests/unit/pop/test_pop_trips.py::test_each_gate_rule[who a list] PASSED [ 74%]
sim/tests/unit/pop/test_pop_trips.py::test_each_gate_rule[who rule] PASSED [ 76%]
sim/tests/unit/pop/test_pop_trips.py::test_each_gate_rule[zero-width bin] PASSED [ 78%]
sim/tests/unit/pop/test_pop_trips.py::test_a_bin_may_end_at_day_start PASSED [ 80%]
sim/tests/unit/pop/test_pop_trips.py::test_a_model_with_a_shape_error_exits_2 PASSED [ 82%]
sim/tests/unit/pop/test_pop_trips.py::test_a_misspelt_key_exits_2_even_with_other_reasons[<lambda>-unknown key 'destinaton'] PASSED [ 84%]
sim/tests/unit/pop/test_pop_trips.py::test_a_misspelt_key_exits_2_even_with_other_reasons[<lambda>-unknown key 'who_travel'] PASSED [ 86%]
sim/tests/unit/pop/test_pop_trips.py::test_a_misspelt_key_exits_2_even_with_other_reasons[<lambda>-unknown key depart_profiles[0].'sourse'] PASSED [ 88%]
sim/tests/unit/pop/test_pop_trips.py::test_a_misspelt_key_exits_2_even_with_other_reasons[<lambda>-unknown key approval.'approved_by'] PASSED [ 90%]
sim/tests/unit/pop/test_pop_trips.py::test_the_template_has_no_unknown_keys PASSED [ 92%]
sim/tests/unit/pop/test_pop_trips.py::test_a_cited_block_may_read_labour_status PASSED [ 94%]
sim/tests/unit/pop/test_pop_trips.py::test_the_synthetic_model_needs_the_test_switch PASSED [ 96%]
sim/tests/unit/pop/test_pop_trips.py::test_trips_from_the_synthetic_model PASSED [ 98%]
sim/tests/unit/pop/test_pop_trips.py::test_uniform_in_region_and_employed_only PASSED [100%]
============================== 50 passed in 2.56s ==============================
[exit 0]
```

## Task 7: Lineage, row hash, checks, bundle, `simkit pop` commands

```
$ bash sim/tools/host_checks.sh sim/tests/unit/pop/test_pop_bundle_checks.py -vv
All checks passed!
============================= test session starts ==============================
platform linux -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0 -- /usr/local/bin/python3.12
cachedir: .pytest_cache
rootdir: /w/sim
configfile: pyproject.toml
collecting ... collected 25 items
sim/tests/unit/pop/test_pop_bundle_checks.py::test_every_column_has_a_lineage_entry[False] PASSED [  4%]
sim/tests/unit/pop/test_pop_bundle_checks.py::test_every_column_has_a_lineage_entry[True] PASSED [  8%]
sim/tests/unit/pop/test_pop_bundle_checks.py::test_the_streamed_row_hash_equals_m2s PASSED [ 12%]
sim/tests/unit/pop/test_pop_bundle_checks.py::test_the_forbidden_column_check PASSED [ 16%]
sim/tests/unit/pop/test_pop_bundle_checks.py::test_the_rounding_bound PASSED [ 20%]
sim/tests/unit/pop/test_pop_bundle_checks.py::test_match_cells PASSED    [ 24%]
sim/tests/unit/pop/test_pop_bundle_checks.py::test_cramers_v_on_hand_computed_tables PASSED [ 28%]
sim/tests/unit/pop/test_pop_bundle_checks.py::test_relative_poverty_against_the_analytic_share PASSED [ 32%]
sim/tests/unit/pop/test_pop_bundle_checks.py::test_feasibility_and_diversity_on_a_toy_table PASSED [ 36%]
sim/tests/unit/pop/test_pop_bundle_checks.py::test_version_names PASSED  [ 40%]
sim/tests/unit/pop/test_pop_bundle_checks.py::test_code_sha256_ignores_pyc PASSED [ 44%]
sim/tests/unit/pop/test_pop_bundle_checks.py::test_a_url_store_is_refused PASSED [ 48%]
sim/tests/unit/pop/test_pop_bundle_checks.py::test_a_build_writes_the_bundle_and_refuses_the_same_version PASSED [ 52%]
sim/tests/unit/pop/test_pop_bundle_checks.py::test_the_template_trip_model_writes_no_trips PASSED [ 56%]
sim/tests/unit/pop/test_pop_bundle_checks.py::test_a_failed_check_writes_no_bundle PASSED [ 60%]
sim/tests/unit/pop/test_pop_bundle_checks.py::test_a_store_write_failure_exits_6_and_leaves_nothing PASSED [ 64%]
sim/tests/unit/pop/test_pop_bundle_checks.py::test_a_forbidden_column_in_a_written_file_fails_the_build PASSED [ 68%]
sim/tests/unit/pop/test_pop_bundle_checks.py::test_the_default_work_folder_is_kept_on_failure PASSED [ 72%]
sim/tests/unit/pop/test_pop_bundle_checks.py::test_a_fraction_that_empties_a_district_exits_2 PASSED [ 76%]
sim/tests/unit/pop/test_pop_bundle_checks.py::test_the_bias_threshold_fails_the_build_when_set PASSED [ 80%]
sim/tests/unit/pop/test_pop_bundle_checks.py::test_style_association_is_reported_when_shares_are_set PASSED [ 84%]
sim/tests/unit/pop/test_pop_bundle_checks.py::test_inspect_needs_no_sources_file PASSED [ 88%]
sim/tests/unit/pop/test_pop_bundle_checks.py::test_inspect_prints_a_mismatched_table_then_exits_2 PASSED [ 92%]
sim/tests/unit/pop/test_pop_bundle_checks.py::test_check_sources PASSED  [ 96%]
sim/tests/unit/pop/test_pop_bundle_checks.py::test_build_command_refuses_a_bad_version PASSED [100%]
============================== 25 passed in 4.21s ==============================
[exit 0]
```

## Task 8: End to end on the synthetic region

```
$ bash sim/tools/host_checks.sh sim/tests/unit/pop/test_pop_end_to_end.py -vv
All checks passed!
============================= test session starts ==============================
platform linux -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0 -- /usr/local/bin/python3.12
cachedir: .pytest_cache
rootdir: /w/sim
configfile: pyproject.toml
collecting ... collected 4 items
sim/tests/unit/pop/test_pop_end_to_end.py::test_two_builds_in_separate_processes_are_identical PASSED [ 25%]
sim/tests/unit/pop/test_pop_end_to_end.py::test_the_template_trip_model_gives_no_trips PASSED [ 50%]
sim/tests/unit/pop/test_pop_end_to_end.py::test_the_synthetic_model_outside_tests_gives_no_trips PASSED [ 75%]
sim/tests/unit/pop/test_pop_end_to_end.py::test_a_total_raised_by_5000_fails_and_by_1000_builds PASSED [100%]
============================== 4 passed in 6.47s ===============================
[exit 0]
```

## Task 9: Upload script (syntax)

```
$ bash -n sim/tools/upload_population.sh
[exit 0]
```

## Task 9: Upload script against the sealed stub

```
$ bash sim/tools/host_checks.sh sim/tests/unit/pop/test_pop_upload.py -vv
All checks passed!
============================= test session starts ==============================
platform linux -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0 -- /usr/local/bin/python3.12
cachedir: .pytest_cache
rootdir: /w/sim
configfile: pyproject.toml
collecting ... collected 25 items
sim/tests/unit/pop/test_pop_upload.py::test_a_404_uploads_every_file_with_the_manifest_last PASSED [  4%]
sim/tests/unit/pop/test_pop_upload.py::test_a_rerun_skips_keys_that_hold_the_same_bytes PASSED [  8%]
sim/tests/unit/pop/test_pop_upload.py::test_a_key_with_other_bytes_stops_the_upload PASSED [ 12%]
sim/tests/unit/pop/test_pop_upload.py::test_a_wrong_manifest_hash_stops_before_any_aws_call PASSED [ 16%]
sim/tests/unit/pop/test_pop_upload.py::test_a_bad_version_name_stops_before_any_aws_call[syn-2024-v01] PASSED [ 20%]
sim/tests/unit/pop/test_pop_upload.py::test_a_bad_version_name_stops_before_any_aws_call[syn-2024-v0] PASSED [ 24%]
sim/tests/unit/pop/test_pop_upload.py::test_a_bad_version_name_stops_before_any_aws_call[SYN-2024-v1] PASSED [ 28%]
sim/tests/unit/pop/test_pop_upload.py::test_a_bad_version_name_stops_before_any_aws_call[syn-24-v1] PASSED [ 32%]
sim/tests/unit/pop/test_pop_upload.py::test_a_bad_version_name_stops_before_any_aws_call[v1] PASSED [ 36%]
sim/tests/unit/pop/test_pop_upload.py::test_a_bundle_that_is_not_intact_stops_before_any_aws_call[<lambda>-checks.json does not match] PASSED [ 40%]
sim/tests/unit/pop/test_pop_upload.py::test_a_bundle_that_is_not_intact_stops_before_any_aws_call[<lambda>-inputs/settings.yaml does not match] PASSED [ 44%]
sim/tests/unit/pop/test_pop_upload.py::test_a_bundle_that_is_not_intact_stops_before_any_aws_call[<lambda>-stray.txt is in the bundle folder] PASSED [ 48%]
sim/tests/unit/pop/test_pop_upload.py::test_a_bundle_that_is_not_intact_stops_before_any_aws_call[<lambda>-persons.parquet, which is not in] PASSED [ 52%]
sim/tests/unit/pop/test_pop_upload.py::test_only_the_top_level_sha256_object_is_read PASSED [ 56%]
sim/tests/unit/pop/test_pop_upload.py::test_a_repinned_manifest_that_is_wrong_stops_before_any_aws_call[<lambda>-the manifest names another region] PASSED [ 60%]
sim/tests/unit/pop/test_pop_upload.py::test_a_repinned_manifest_that_is_wrong_stops_before_any_aws_call[<lambda>-the manifest names another version] PASSED [ 64%]
sim/tests/unit/pop/test_pop_upload.py::test_a_repinned_manifest_that_is_wrong_stops_before_any_aws_call[<lambda>-is not a plain relative path0] PASSED [ 68%]
sim/tests/unit/pop/test_pop_upload.py::test_a_repinned_manifest_that_is_wrong_stops_before_any_aws_call[<lambda>-is not a plain relative path1] PASSED [ 72%]
sim/tests/unit/pop/test_pop_upload.py::test_a_repinned_manifest_that_is_wrong_stops_before_any_aws_call[<lambda>-lists no files] PASSED [ 76%]
sim/tests/unit/pop/test_pop_upload.py::test_a_symlink_in_the_bundle_stops_before_any_aws_call PASSED [ 80%]
sim/tests/unit/pop/test_pop_upload.py::test_a_network_error_is_not_taken_as_absent PASSED [ 84%]
sim/tests/unit/pop/test_pop_upload.py::test_a_refused_conditional_put_stops_before_the_manifest PASSED [ 88%]
sim/tests/unit/pop/test_pop_upload.py::test_an_existing_version_stops_before_any_upload PASSED [ 92%]
sim/tests/unit/pop/test_pop_upload.py::test_a_403_is_not_taken_as_absent PASSED [ 96%]
sim/tests/unit/pop/test_pop_upload.py::test_header_says_agents_never_run_it PASSED [100%]
============================== 25 passed in 1.96s ==============================
[exit 0]
```

## Task 10: CI's simkit steps (install, ruff, pytest -m "not golden")

```
$ bash sim/tools/host_checks.sh
All checks passed!
........................................................................ [ 11%]
........................................................................ [ 22%]
........................................................................ [ 33%]
........................................................................ [ 45%]
........................................................................ [ 56%]
........................................................................ [ 67%]
........................................................................ [ 78%]
........................................................................ [ 90%]
..............................................................           [100%]
638 passed, 26 deselected in 70.32s (0:01:10)
[exit 0]
```

## Task 10: The image and the golden tests

```
$ bash -c docker\ build\ -q\ -t\ simkit:ci\ sim\ \&\&\ docker\ run\ --rm\ simkit:ci\ pytest\ -m\ golden
sha256:4517fdee7936ebe2dfbe0780bd8bee334b017135a8d40ca94ac41225c6264301
============================= test session starts ==============================
platform linux -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0
rootdir: /opt/simkit
configfile: pyproject.toml
testpaths: tests
collected 664 items / 638 deselected / 26 selected
tests/golden/net_build/test_net_build.py .................               [ 65%]
tests/golden/test_golden.py ..
[golden 3] XML vs Parquet: 4 differing values [('edgedata', 'distance', 2436.09, 2436.08), ('gate_queue', 'max_jam_length_in_meters', 49.5, 49.51), ('gate_queue', 'jam_length_in_meters_sum', 9563.45, 9563.46), ('gate_queue', 'max_jam_length_in_meters', 50.8, 50.81)]
.......                                    [100%]
===================== 26 passed, 638 deselected in 36.66s ======================
[exit 0]
```

## Task 10: CI's Lambda and CLI tests

```
$ bash lambdas/checks.sh lambdas/expand lambdas/summary cli
== lambdas/expand
...................                                                      [100%]
19 passed in 0.52s
== lambdas/summary
..................................................                       [100%]
50 passed in 0.63s
== cli
..............................                                           [100%]
30 passed in 0.93s
[exit 0]
```

## Task 10: CDK tests and synth (ci-local.sh: no network, no credentials)

```
$ bash infra/scripts/ci-local.sh
$ docker pull -q node:24-bookworm-slim
docker.io/library/node:24-bookworm-slim
image digest: node@sha256:f3690d9da7fcdea20facb2f14f08cbd0f6e442164d8b4bae44f11e850597b48f
$ docker run --rm -v F:\Testing-construction\sumo-sim-kit:/src:ro -v sumo-sim-ci-local-785:/w node:24-bookworm-slim sh -ec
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
$ docker run --rm --network none -e CDK_DISABLE_CLI_TELEMETRY=true -e NO_COLOR=1 -v sumo-sim-ci-local-785:/w -w /w/infra node:24-bookworm-slim sh -exc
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
    ✓ Region defaults to ap-southeast-5 when omitted (R1.2) (1 ms)
    ✓ us-east-1 is refused (R1.6) (1 ms)
    ✓ account: a wrong or missing value fails with the field named (case 0)
    ✓ account: a wrong or missing value fails with the field named (case 1)
    ✓ availabilityZones: a wrong or missing value fails with the field named (case 2) (1 ms)
    ✓ availabilityZones[1]: a wrong or missing value fails with the field named (case 3)
    ✓ vpcCidr: a wrong or missing value fails with the field named (case 4)
    ✓ vpcCidr: a wrong or missing value fails with the field named (case 5)
    ✓ vpcCidr: a wrong or missing value fails with the field named (case 6)
    ✓ network.s3PrefixListId: a wrong or missing value fails with the field named (case 7)
    ✓ cdkQualifier: a wrong or missing value fails with the field named (case 8) (1 ms)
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
    ✓ logs.retentionDays: a wrong or missing value fails with the field named (case 19)
    ✓ athena.bytesScannedCutoffGb: a wrong or missing value fails with the field named (case 20)
    ✓ athena.resultsExpiryDays: a wrong or missing value fails with the field named (case 21)
    ✓ budget.limitsUsd: a wrong or missing value fails with the field named (case 22) (1 ms)
    ✓ budget.email: a wrong or missing value fails with the field named (case 23)
    ✓ smoke.egressPort: a wrong or missing value fails with the field named (case 24)
    ✓ an unknown field: a wrong or missing value fails with the field named (case 25) (1 ms)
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
    ✓ refuses a margin over half the timeout (1 ms)
    ✓ refuses a tolerance over 100
    ✓ refuses six Spot retries (1 ms)
    ✓ refuses a retention CloudWatch lacks
    ✓ refuses a zero cap (1 ms)
    ✓ refuses an unknown workflow field
    ✓ refuses no workflow block (1 ms)
    ✓ refuses a bad alert address
    ✓ alerts.email and budget.email both null are refused: no one would get the alerts (1 ms)
    ✓ MaxConcurrency: the smaller quota while Spot is on, the on-demand quota while off, ÷ task vCPU, capped (R5.2) (1 ms)
PASS test/jsonata.test.ts
  the Spot path (P12)
    ✓ Catch output: StopCode SpotInterruption (5 ms)
    ✓ Catch output: stopCode SpotInterruption (1 ms)
    ✓ Catch output: EssentialContainerExited (exit 7) (2 ms)
    ✓ Catch output: States.Timeout (1 ms)
    ✓ Catch output: AmazonECS.Unknown with no Cause (1 ms)
    ✓ Catch output: a Cause that is not JSON (1 ms)
    ✓ the Catch keeps spot_attempt from the input (1 ms)
    ✓ AfterSpotFailure sends work back to Spot until SpotRetries (2) (2 ms)
    ✓ WaitBeforeSpot gives whole seconds in [1, 0] (484 ms)
    ✓ WaitBeforeSpot gives whole seconds in [1, 1] (572 ms)
    ✓ WaitBeforeSpot raises spot_attempt by one (1 ms)
    ✓ under repeated interruptions a child goes Spot, Spot, then on-demand (2 ms)
    ✓ the first child state follows SpotEnabled
  Mode (D8, R1.3, R7.7)
    ✓ start (5 ms)
    ✓ rerun -a2 (3 ms)
    ✓ rerun -a12 (6 ms)
    ✓ publish -a3 (1 ms)
    ✓ publish -a10 (3 ms)
    ✓ id ending in -a with no digits (1 ms)
    ✓ 64-character id (2 ms)
    ✓ missing id
    ✓ null id (1 ms)
    ✓ numeric id
    ✓ id ending in -a2 (1 ms)
    ✓ id with a quote
    ✓ upper-case id (1 ms)
    ✓ 65-character id
    ✓ another name (1 ms)
    ✓ name <id>-a (4 ms)
    ✓ name <id>-a2x (1 ms)
    ✓ name of a longer id
    ✓ name shorter than the id (1 ms)
    ✓ name <id>-a0 (1 ms)
    ✓ name <id>-a1
    ✓ name <id>-a01 (3 ms)
    ✓ publish_only "true" (1 ms)
    ✓ publish_only false (1 ms)
    ✓ publish_only with variants_key (1 ms)
    ✓ bare name with variants_key (1 ms)
    ✓ bare name with publish_only (1 ms)
    ✓ -a7 with a start input (2 ms)
    ✓ -a2 with the -a3 list (4 ms)
    ✓ -a2 with the full list (1 ms)
    ✓ -a2 with another study's list (1 ms)
    ✓ -a2 with a null variants_key (2 ms)
    ✓ -a2 with a numeric variants_key (2 ms)
  KpiQuery, the partitions and the events
    ✓ ExecutionParameters are N quoted copies of the study id, taken from the execution context (2 ms)
    ✓ the map reads the execution study id and writes its results under studies/<id>/map-results
    ✓ a partition takes the table's storage descriptor with Location + study_id=<id>/ (D4) (1 ms)
    ✓ PartitionErrors?: no Errors
    ✓ PartitionErrors?: empty Errors (1 ms)
    ✓ PartitionErrors?: AlreadyExists only
    ✓ PartitionErrors?: another code (1 ms)
    ✓ PartitionErrors?: both
    ✓ Announce turns $summary into the event detail with numeric counts and the right status (2 ms)
    ✓ AnnounceRefused turns $audit into the same detail with status refused and no late runs (1 ms)
PASS test/compute.test.ts
  compute stack
    ✓ every guardrail passes: the task role writes only under its four prefixes (R9.1) (8 ms)
    ✓ one cluster named sumo-sim-<stage>-cluster with Container Insights off (R5.1) (8 ms)
    ✓ the task log group keeps 14 days (R5.1)
    ✓ only this account’s ECS tasks may assume the task and execution roles
    ✓ the task role has exactly the three statements of design §7, and nothing else (R6.1) (1 ms)
    ✓ the execution role can only pull this qualifier’s asset images and write the task log group (R6.2) (1 ms)
    ✓ no other IAM policy is attached anywhere in the stack (no construct added its own grant)
    ✓ the smoke task definition: smallest size, x86_64, both roles, logs to the task log group, its settings in env (R5.7, R5.8) (4 ms)
    ✓ session and world are absent while sim/Dockerfile does not exist (D5) (187 ms)
    ✓ with sim/Dockerfile, the session task runs the sim image at the session size, with no command (R5.4, R5.6) (1 ms)
    ✓ the world task is absent while tasks.world is null (R5.5, OQ-9)
    ✓ with a world size, the world task exists, is tagged launch=on-demand and uses that size (R5.5) (209 ms)
    ✓ ARM64 in config makes every task definition ARM64 (R5.8) (236 ms)
    ✓ M4: the session container's SIMKIT_DEADLINE_S is childTimeoutSeconds - deadlineMarginSeconds; the world's has none (R3.5) (194 ms)
    ✓ outputs give the cluster, log group and task definitions (1 ms)
  console.log
    lambdas/expand/Dockerfile: 104 files, 567681 bytes staged
      at Object.<anonymous> (test/workflow.test.ts:292:17)
  console.log
    lambdas/summary/Dockerfile: 104 files, 567681 bytes staged
      at Object.<anonymous> (test/workflow.test.ts:292:17)
PASS test/workflow.test.ts
  the workflow stack
    ✓ DefinitionSubstitutions supply exactly the template placeholders (11 ms)
    ✓ child timeout, Spot settings, tolerance and KpiParameterCount come from config and kpi.sql (5 ms)
    ✓ the values design §6 takes from config follow config, away from their defaults (421 ms)
    ✓ MaxConcurrency follows R5.2: the smaller quota while Spot is on, the on-demand quota off, ÷ task vCPU, capped (1064 ms)
    ✓ names start with the project prefix (R8.6) (1 ms)
    ✓ log groups: the state machine at ERROR without execution data; each Lambda its own (R8.3, R8.6, OQ-21) (3 ms)
    ✓ the state machine role holds exactly the statements of design §8 (R8.4, P13) (1 ms)
    ✓ every state machine role statement has exactly the actions and resources of design §8 (7 ms)
    ✓ every Lambda role statement has exactly the actions and resources of design §8 (R8.5) (2 ms)
    ✓ each rule targets the alerts topic, and the topic policy names exactly those three rules
    ✓ the Lambda roles reach only the keys their Lambdas read and write (R8.5) (8 ms)
    ✓ the three rules: failed executions of this state machine, zero valid runs with none late, late runs (R9) (1 ms)
    ✓ the topic emails the alert address, and only the three rules may publish to it
    ✓ M1's guardrails pass on the workflow stack, and every resource carries the project tags (1 ms)
    ✓ each Lambda image asset stages only the paths the root .dockerignore keeps (design §5, task 11) (405 ms)
    ✓ the outputs the sim command reads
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
      at Object.<anonymous> (test/glue-table.test.ts:162:13)
PASS test/glue-table.test.ts
  Glue tables from schema files
    ✓ the fixture schema becomes a Parquet table partitioned by study_id, with every type mapped (R4.5) (1125 ms)
    ✓ an unknown type fails synthesis with the file and the column named (35 ms)
    ✓ a table file must be partitioned by study_id only, and may not carry study_id as a column (2 ms)
    ✓ no schema files and no run-record schema → no tables (19 ms)
    ✓ the runs table reads JSON run records under runs/ with the OpenX JSON SerDe (OQ-6) (18 ms)
    ✓ a schema construct with no obvious Glue type fails with its path named: two non-null alternatives (1 ms)
    ✓ a schema construct with no obvious Glue type fails with its path named: a free-form object (1 ms)
    ✓ a schema construct with no obvious Glue type fails with its path named: a tuple of mixed types
    ✓ a schema construct with no obvious Glue type fails with its path named: an array without items (1 ms)
    ✓ a schema construct with no obvious Glue type fails with its path named: a missing $ref
    ✓ a schema construct with no obvious Glue type fails with its path named: allOf (1 ms)
    ✓ a schema construct with no obvious Glue type fails with its path named: null alone
    ✓ a recursive $ref fails instead of looping
    ✓ the repository's own schemas give the five Parquet tables plus runs, generated from M2's files (3 ms)
    ✓ every runs column type in the real run record, printed for review (12 ms)
PASS test/asl.test.ts
  the study-runner template
    ✓ every placeholder has a test value, and the substituted file parses with QueryLanguage JSONata (2 ms)
    ✓ AGENTS §7: every Task has TimeoutSeconds and a full-jitter Retry; every Map has MaxConcurrency (6 ms)
    ✓ the Distributed Map: tolerated failures, results to S3, STANDARD children, no Retry (R5.1) (1 ms)
    ✓ only two states have a Catch: the Spot task (States.ALL) and batchCreatePartition (AlreadyExists only) (2 ms)
    ✓ Mode: seven BadInput rules first, then publish to Audit, a variants_key to RunVariants, else Expand (D8, R7.7)
    ✓ no top-level state after Mode reads $states.input.study_id (1 ms)
    ✓ Refused? sends $audit.refused to AnnounceRefused and then a Fail; anything else to RegisterPartitions
    ✓ both Announce states write the counts the alert rules read (R6.6) (1 ms)
    ✓ KpiQuery binds ${KpiParameterCount} copies of the quoted study id, in the database context (R6.8) (1 ms)
    ✓ both RunTask states propagate tags, pass only the two ids, and never retry States.TaskFailed (1 ms)
    ✓ the only way back to Spot tests spot_interrupted and spot_attempt, through WaitBeforeSpot (P12)
    ✓ the child holds no variable, so a redrive has nothing to restore beyond state data
    ✓ the file holds no account id, Region or account-bearing ARN (2 ms)
PASS test/network.test.ts
  network stack
    ✓ every guardrail passes; the task group has no ingress and no default allow-all egress (R9.1) (2 ms)
    ✓ no NAT gateway, internet gateway, gateway attachment or egress-only gateway (R3.2)
    ✓ one VPC with the configured CIDR and two isolated subnets in the configured zones (R3.1) (7 ms)
    ✓ no route anywhere, so nothing reaches 0.0.0.0/0 or ::/0 (R3.2)
    ✓ the S3 gateway endpoint is on every route table (R3.3) (1 ms)
    ✓ three interface endpoints with private DNS: ecr.api, ecr.dkr and logs (R3.3)
    ✓ the task security group has no ingress and exactly two egress rules: 443 to the endpoints and to S3 (R3.4) (1 ms)
    ✓ the endpoint security group allows only 443 from the task security group (R3.5)
    ✓ the default security group loses its rules (restrictDefaultSecurityGroup)
    ✓ outputs give the subnet ids and the task security group for RunTask (1 ms)
    ✓ nothing in the stack needs a context lookup (R1.5) (92 ms)
PASS test/guardrails.test.ts
  guardrails
    ✓ every template of the dev app passes every guard (with the bootstrap stack too) (1702 ms)
    ✓ a NAT gateway is caught (1 ms)
    ✓ an internet gateway, its attachment and an egress-only gateway are caught
    ✓ a public subnet is caught (1 ms)
    ✓ a default route, IPv4 or IPv6, is caught
    ✓ a bucket with a Block Public Access flag off, a public ACL, or an open Allow is caught (1 ms)
    ✓ a bucket whose policy does not deny non-TLS requests is caught (1 ms)
    ✓ a task role that can write to inputs/* is caught, and so is s3:* or a write on the whole bucket (1 ms)
    ✓ ingress into the task security group is caught, inline or as its own resource
    ✓ endpoint ingress other than 443 from a security group is caught (1 ms)
    ✓ a security group with no inline egress (AWS default allow-all stays) is caught
    ✓ egress to 0.0.0.0/0 or ::/0 is caught
    ✓ a Glue crawler is caught (1 ms)
    ✓ checkTemplate runs every guard and labels each violation
PASS test/bootstrap.test.ts
  bootstrap stack
    ✓ "create" makes the GitHub OIDC provider for sts.amazonaws.com, with no thumbprint (R6.6, OQ-3) (1105 ms)
    ✓ "import" creates no provider and trusts the one in the deploying account, with no ARN in config (OQ-3) (24 ms)
    ✓ the deploy role trusts exactly aud = sts.amazonaws.com and sub = repo:<owner>/<repo>:environment:dev (R6.3) (13 ms)
    ✓ the deploy role may only assume this qualifier’s CDK roles in this account (R6.4) (25 ms)
    ✓ the stack holds only the provider and the role, and outputs the role ARN (8 ms)
PASS test/data.test.ts
  data stack
    ✓ every guardrail passes: no public bucket, TLS enforced, no crawler (R9.1) (2 ms)
    ✓ the bucket is named sumo-sim-<account>-<region> (R4.1) (2 ms)
    ✓ with no account in config, the bucket name takes the deploying account (87 ms)
    ✓ versioning on, all four public access blocks on, SSE-S3, owner-enforced objects (R4.1) (1 ms)
    ✓ the bucket policy denies every request that is not TLS (R4.1) (1 ms)
    ✓ noncurrent versions expire after 30 days, and no other expiry unless configured (R4.1, OQ-5) (53 ms)
    ✓ the bucket is kept when the stack is deleted, and nothing empties it (R4.2, D3)
    ✓ the Glue database is sumo_sim, and there is no crawler (R4.3)
    ✓ the Athena workgroup enforces its settings, writes results under athena-results/, and cuts off at 10 GB (R4.4) (1 ms)
    ✓ outputs name the bucket, database and workgroup
PASS test/app.test.ts (6.702 s)
  the dev app
    ✓ every stack synthesizes without the bootstrap context: network, data, compute, capacity, cost (R9.2) (207 ms)
    ✓ with -c bootstrap=true the bootstrap stack is added, and only then (R6.5, R9.2) (1 ms)
    ✓ every stack passes every guardrail (R9.1) (3 ms)
    ✓ no stack needs a context lookup (R1.5)
    ✓ every stack uses the project qualifier sumosim (OQ-2)
    ✓ every stack is in the stage Region except the cost stack, which is in budget.region; none in us-east-1 (R1.6, OQ-10) (2 ms)
    ✓ every taggable resource carries project, stage and owner, raw CfnResources included (R2.2) (1 ms)
    ✓ every stack name, and every physical name M1 sets, starts with the sumo-sim prefix (R2.1) (1 ms)
    ✓ the prefix allowance accepts exactly the Step Functions log group path, and nothing else new (OQ-21, P8) (12 ms)
    ✓ the Glue tables are the five Parquet result tables plus runs, inside the sumo_sim database (1 ms)
    ✓ no account id, ARN or Region literal in lib/ or bin/ (R1.3) (3 ms)
    ✓ bin/sumo-sim.ts synthesizes the dev app as cdk synth runs it, and a bad stage fails with the file named (R1.4) (4094 ms)
PASS test/cost.test.ts
  cost stack
    ✓ the cost stack deploys to budget.region, the nearest Region that has AWS::Budgets::Budget (OQ-10) (1 ms)
    ✓ one monthly COST budget named sumo-sim-<stage>-monthly, limit = the largest configured amount (R7.1) (2 ms)
    ✓ the budget is filtered on the project tag (R7.1)
    ✓ two ACTUAL notifications, at USD 100 and 200, to the configured email (R7.1) (1 ms)
    ✓ the budget is the only resource in its stack (R7.2, D4)
    ✓ no cost stack is wanted when the email is null or the budget is disabled (design §9) (5 ms)
PASS test/naming.test.ts
  names and tags
    ✓ prefixes follow sumo-sim-<stage> (1 ms)
    ✓ a name part with upper case, spaces or underscores is refused (11 ms)
    ✓ the Glue database uses an underscore, because Glue forbids hyphens
    ✓ the bucket name is sumo-sim-<account>-<region> (1 ms)
    ✓ project tags carry project, stage and owner from config (1 ms)
    ✓ applyTags reaches a resource deep in the tree (655 ms)
PASS test/capacity.test.ts
  capacity stack
    ✓ fargateSpot: true associates FARGATE and FARGATE_SPOT (R5.2) (945 ms)
    ✓ fargateSpot: false associates FARGATE only (R5.2, OQ-14) (146 ms)
    ✓ the default strategy is empty, so every RunTask must name its capacity (design §8) (76 ms)
    ✓ the association is the only resource in its stack, so a Spot failure rolls back nothing else (R5.3, D4) (75 ms)
Test Suites: 14 passed, 14 total
Tests:       233 passed, 233 total
Snapshots:   0 total
Time:        9.546 s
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

## Extra: the pop unit tests inside the image (scenarios/ and sim/tools absent, so those tests skip)

```
$ docker run --rm simkit:ci pytest tests/unit/pop -q -p no:cacheprovider
.............s...........ss..................s.......................... [ 29%]
........................................................................ [ 58%]
.............................s.......................................... [ 87%]
..s....sssssssssssssssssssssssss                                         [100%]
217 passed, 31 skipped in 22.26s
[exit 0]
```

## Task 12: the Klang Valley sources (24 Dec 2026)

Run on Ahmad's laptop in Docker 29.9.3, on commit `00ab130`, which this section was then added to. The three parts of task 12's verify line ran as separate commands. `MSYS_NO_PATHCONV=1` was set for Git Bash.

### Lint and the population tests

```
$ bash sim/tools/host_checks.sh sim/tests/unit/pop

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
All checks passed!
........................................................................ [ 29%]
........................................................................ [ 58%]
........................................................................ [ 87%]
................................                                         [100%]
248 passed in 39.32s
[exit 0]
```

### The image

```
$ docker build -q -t simkit:dev sim
sha256:0de91c3dc4a05b14fc551003d578d1efdee3ee50277bbc58343852f88ec05c76
[exit 0]
```

### `check-sources`

One line for each of the twelve sources, then the result. It exits 0, finds the eight districts, drops only `ethnicity`, and uses the state tables only for Kuala Lumpur and Putrajaya.

<details><summary>The whole output</summary>

```
$ docker run --rm --network none -v F:/Testing-construction/sumo-sim-kit:/w:ro -w /w simkit:dev simkit pop check-sources --settings scenarios/population/klang-valley.yaml
{"columns":["district","measure","unit","value"],"district":["Gombak","Klang","Kuala Langat","Kuala Lumpur","Petaling","Putrajaya","Sepang","Ulu Langat"],"dropped":[],"event":"source","file":"amenities_2024_t3_8.csv","id":"amenities_2024_t3_8","measure":["households_owning_car","households_owning_motorcycle"],"rows":16,"sha256":"f0664163b1b9c8ae6577b9f54bb1333c5e9b2c51ac153dfe3781a7842bf493c6"}
{"columns":["date","proportion","sector","sex"],"dropped":[],"event":"source","file":"employment_sector.parquet","id":"employment_sector","rows":225,"sector":["agriculture","industry","services"],"sex":["both","female","male"],"sha256":"854d80b58d53fd20ade20c3823a3671b541378a0f6ec2e63f418e65a0ebf6f10","years":[2001,2002,2003,2004,2005,2006,2007,2008,2009,2010,2011,2012,2013,2014,2015,2016,2017,2018,2019,2020,2021,2022,2023,2024,2025]}
{"columns":["date","income_mean","income_median"],"dropped":[],"event":"source","file":"hh_income.parquet","id":"hh_income","rows":22,"sha256":"242b10795ba4eeb77f0eb01db447662199886c97d078389cbfb8eae1d05d4c81","years":[1970,1974,1976,1979,1984,1987,1989,1992,1995,1997,1999,2002,2004,2007,2009,2012,2014,2016,2019,2020,2022,2024]}
{"columns":["date","district","income_mean","income_median","state"],"district":["Alor Gajah","Asajaya","Bachok","Bagan Datuk","Baling","Bandar Baharu","Barat Daya","Batang Padang","Batu Pahat","Bau","Beaufort","Belaga","Beluran","Beluru","Bentong","Bera","Besut","Betong","Bintulu","Bukit Mabong","Cameron Highlands","Dalat","Daro","Dungun","Gedong","Gombak","Gua Musang","Hilir Perak","Hulu","Hulu Perak","Hulu Terengganu","Jasin","Jelebu","Jeli","Jempol","Jerantut","Johor Bahru","Julau","Kabong","Kalabakan","Kampar","Kanowit","Kapit","Kecil Lojing","Kemaman","Keningau","Kerian","Kinabatangan","Kinta","Klang","Kluang","Kota Belud","Kota Bharu","Kota Kinabalu","Kota Marudu","Kota Setar","Kota Tinggi","Kuala Kangsar","Kuala Krai","Kuala Langat","Kuala Muda","Kuala Nerus","Kuala Penyu","Kuala Pilah","Kuala Selangor","Kuala Terengganu","Kuantan","Kubang Pasu","Kuching","Kudat","Kulai","Kulim","Kunak","Lahad Datu","Langkawi","Larut & Matang","Larut dan Matang","Lawas","Limbang","Lingga","Lipis","Lubok Antu","Lubok antu","Lundu","Machang","Manjung","Maradong","Maran","Marang","Marudi","Matu","Melaka Tengah","Membakut","Mersing","Miri","Muallim","Muar","Mukah","Nabawan","Padang Terap","Pakan","Pantu","Papar","Pasir Mas","Pasir Puteh","Pekan","Penampang","Pendang","Perak Tengah","Perlis","Petaling","Pitas","Pokok Sena","Pontian","Port Dickson","Pusa","Putatan","Ranau","Raub","Rembau","Rompin","S.P. Selatan","S.P.Tengah","S.P.Utara","Sabak Bernam","Samarahan","Sandakan","Saratok","Sarikei","Sebauh","Seberang Perai Selatan","Seberang Perai Tengah","Seberang Perai Utara","Sebuyau","Segamat","Selama","Selangau","Semporna","Sepang","Seremban","Serian","Setiu","Sibu","Siburan","Sik","Simunjan","Sipitang","Song","Sri Aman","Subis","Tambunan","Tampin","Tanah Merah","Tangkak","Tanjung Manis","Tatau","Tawau","Tebedu","Telang Usan","Telupid","Temerloh","Tenom","Timur Laut","Tongod","Tuaran","Tumpat","Ulu Langat","Ulu Selangor","W.P. Kuala Lumpur","W.P. Labuan","W.P. Putrajaya","Yan"],"dropped":[],"event":"source","file":"hh_income_district.parquet","id":"hh_income_district","rows":480,"sha256":"f43ee8dcf7ae13343483bb19abcdf63e4517126b2b149ea3456670ac75673104","state":["Johor","Kedah","Kelantan","Melaka","Negeri Sembilan","Pahang","Perak","Perlis","Pulau Pinang","Sabah","Sarawak","Selangor","Terengganu","W.P. Kuala Lumpur","W.P. Labuan","W.P. Putrajaya"],"years":[2019,2022,2024]}
{"columns":["date","income_mean","income_median","state"],"dropped":[],"event":"source","file":"hh_income_state.parquet","id":"hh_income_state","rows":319,"sha256":"606ad545aa8d0f4b4e590bffa28a84a9fc79091b1bbb0f66e1779ec9c1dc7e8f","state":["Johor","Kedah","Kelantan","Melaka","Negeri Sembilan","Pahang","Perak","Perlis","Pulau Pinang","Sabah","Sarawak","Selangor","Terengganu","W.P. Kuala Lumpur","W.P. Labuan","W.P. Putrajaya"],"years":[1970,1974,1976,1979,1984,1987,1989,1992,1995,1997,1999,2002,2004,2007,2009,2012,2014,2016,2019,2020,2022,2024]}
{"columns":["date","district","poverty_absolute","poverty_relative","state"],"district":["Alor Gajah","Asajaya","Bachok","Bagan Datuk","Baling","Bandar Baharu","Barat Daya","Batang Padang","Batu Pahat","Bau","Beaufort","Belaga","Beluran","Beluru","Bentong","Bera","Besut","Betong","Bintulu","Bukit Mabong","Cameron Highlands","Dalat","Daro","Dungun","Gedong","Gombak","Gua Musang","Hilir Perak","Hulu","Hulu Perak","Hulu Terengganu","Jasin","Jelebu","Jeli","Jempol","Jerantut","Johor Bahru","Julau","Kabong","Kalabakan","Kampar","Kanowit","Kapit","Kecil Lojing","Kemaman","Keningau","Kerian","Kinabatangan","Kinta","Klang","Kluang","Kota Belud","Kota Bharu","Kota Kinabalu","Kota Marudu","Kota Setar","Kota Tinggi","Kuala Kangsar","Kuala Krai","Kuala Langat","Kuala Muda","Kuala Nerus","Kuala Penyu","Kuala Pilah","Kuala Selangor","Kuala Terengganu","Kuantan","Kubang Pasu","Kuching","Kudat","Kulai","Kulim","Kunak","Lahad Datu","Langkawi","Larut & Matang","Larut dan Matang","Lawas","Limbang","Lingga","Lipis","Lubok Antu","Lubok antu","Lundu","Machang","Manjung","Maradong","Maran","Marang","Marudi","Matu","Melaka Tengah","Membakut","Mersing","Miri","Muallim","Muar","Mukah","Nabawan","Padang Terap","Pakan","Pantu","Papar","Pasir Mas","Pasir Puteh","Pekan","Penampang","Pendang","Perak Tengah","Perlis","Petaling","Pitas","Pokok Sena","Pontian","Port Dickson","Pusa","Putatan","Ranau","Raub","Rembau","Rompin","S.P. Selatan","S.P.Tengah","S.P.Utara","Sabak Bernam","Samarahan","Sandakan","Saratok","Sarikei","Sebauh","Seberang Perai Selatan","Seberang Perai Tengah","Seberang Perai Utara","Sebuyau","Segamat","Selama","Selangau","Semporna","Sepang","Seremban","Serian","Setiu","Sibu","Siburan","Sik","Simunjan","Sipitang","Song","Sri Aman","Subis","Tambunan","Tampin","Tanah Merah","Tangkak","Tanjung Manis","Tatau","Tawau","Tebedu","Telang Usan","Telupid","Temerloh","Tenom","Timur Laut","Tongod","Tuaran","Tumpat","Ulu Langat","Ulu Selangor","W.P. Kuala Lumpur","W.P. Labuan","W.P. Putrajaya","Yan"],"dropped":[],"event":"source","file":"hh_poverty_district.parquet","id":"hh_poverty_district","rows":480,"sha256":"9e9269ad507395eb2bb0be58855641b45ca106fb5ae2dab91fc258a598f42e4e","state":["Johor","Kedah","Kelantan","Melaka","Negeri Sembilan","Pahang","Perak","Perlis","Pulau Pinang","Sabah","Sarawak","Selangor","Terengganu","W.P. Kuala Lumpur","W.P. Labuan","W.P. Putrajaya"],"years":[2019,2022,2024]}
{"columns":["date","poverty_absolute","poverty_hardcore","poverty_relative","state"],"dropped":[],"event":"source","file":"hh_poverty_state.parquet","id":"hh_poverty_state","rows":310,"sha256":"af3fd822ba0fcecce1a74c990e061ffcff35555605125f3b1e33338fe4e2d9c7","state":["Johor","Kedah","Kelantan","Melaka","Negeri Sembilan","Pahang","Perak","Perlis","Pulau Pinang","Sabah","Sarawak","Selangor","Terengganu","W.P. Kuala Lumpur","W.P. Labuan","W.P. Putrajaya"],"years":[1970,1976,1979,1984,1987,1989,1992,1995,1997,1999,2002,2004,2007,2009,2012,2014,2016,2019,2020,2022,2024]}
{"columns":["date","district","ep_ratio","lf","lf_employed","lf_outside","lf_unemployed","p_rate","state","u_rate"],"district":["Alor Gajah","Asajaya","Bachok","Bagan Datuk","Baling","Bandar Baharu","Barat Daya","Batang Padang","Batu Pahat","Bau","Beaufort","Belaga","Beluran","Beluru","Bentong","Bera","Besut","Betong","Bintulu","Bukit Mabong","Cameron Highland","Cameron Highlands","Dalat","Daro","Dungun","Gedong","Gombak","Gua Musang","Hilir Perak","Hulu Langat","Hulu Perak","Hulu Selangor","Hulu Terengganu","Jasin","Jelebu","Jeli","Jempol","Jerantut","Johor Bahru","Julau","Kabong","Kalabakan","Kampar","Kanowit","Kapit","Kecil Lojing","Kemaman","Keningau","Kerian","Kinabatangan","Kinta","Klang","Kluang","Kota Belud","Kota Bharu","Kota Kinabalu","Kota Marudu","Kota Setar","Kota Tinggi","Kuala Kangsar","Kuala Krai","Kuala Langat","Kuala Muda","Kuala Nerus","Kuala Penyu","Kuala Pilah","Kuala Selangor","Kuala Terengganu","Kuantan","Kubang Pasu","Kuching","Kudat","Kulai","Kulim","Kunak","Lahad Datu","Langkawi","Larut & Matang","Lawas","Limbang","Lingga","Lipis","Lubok Antu","Lundu","Machang","Manjung","Manjung (Dinding)","Maradong","Maran","Marang","Marudi","Matu","Melaka Tengah","Membakut","Mersing","Miri","Muallim","Muar","Mukah","Nabawan","Padang Terap","Pakan","Pantu","Papar","Pasir Mas","Pasir Puteh","Pekan","Penampang","Pendang","Perak Tengah","Petaling","Pitas","Pokok Sena","Pontian","Port Dickson","Pusa","Putatan","Ranau","Raub","Rembau","Rompin","Sabak Bernam","Samarahan","Sandakan","Saratok","Sarikei","Sebauh","Seberang Perai Selatan","Seberang Perai Tengah","Seberang Perai Utara","Sebuyau","Segamat","Selama","Selangau","Semporna","Sepang","Seremban","Serian","Setiu","Sibu","Siburan","Sik","Simunjan","Sipitang","Song","Sri Aman","Subis","Tambunan","Tampin","Tanah Merah","Tangkak","Tanjong Manis","Tanjung Manis","Tatau","Tawau","Tebedu","Telang Usan","Telupid","Temerloh","Tenom","Timur Laut","Tongod","Tuaran","Tumpat","Ulu Langat","Ulu Selangor","Yan"],"dropped":[],"event":"source","file":"lfs_district.parquet","id":"lfs_district","rows":1116,"sha256":"7a356c0c86280f6c53cfe636834bf23fa780be3b66fa6cc3f7cecfab74c0a895","state":["Johor","Kedah","Kelantan","Melaka","Negeri Sembilan","Pahang","Perak","Pulau Pinang","Sabah","Sarawak","Selangor","Terengganu"],"years":[2018,2019,2020,2021,2022,2023,2024]}
{"columns":["date","ep_ratio","lf","lf_employed","lf_outside","lf_unemployed","p_rate","sex","state","u_rate"],"dropped":[],"event":"source","file":"lfs_state_sex.parquet","id":"lfs_state_sex","rows":1908,"sex":["both","female","male"],"sha256":"86f5d3ae0bc78f070f9f93da19863e7ef3e327393b30916d02a29c4e71baf23d","state":["Johor","Kedah","Kelantan","Melaka","Negeri Sembilan","Pahang","Perak","Perlis","Pulau Pinang","Sabah","Sarawak","Selangor","Terengganu","W.P. Kuala Lumpur","W.P. Labuan","W.P. Putrajaya"],"years":[1982,1983,1984,1985,1986,1987,1988,1989,1990,1992,1993,1995,1996,1997,1998,1999,2000,2001,2002,2003,2004,2005,2006,2007,2008,2009,2010,2011,2012,2013,2014,2015,2016,2017,2018,2019,2020,2021,2022,2023,2024,2025]}
{"columns":["district","measure","unit","value"],"district":["Gombak","Klang","Kuala Langat","Petaling","Sepang","Ulu Langat","W.P. KUALA LUMPUR","W.P. PUTRAJAYA"],"dropped":[],"event":"source","file":"living_quarters_2020_t3.csv","id":"living_quarters_2020_t3","measure":["average_household_size"],"rows":8,"sha256":"add66d7541503609aa49d9bdde860bddeed9bfd9559e78d6dbc4f4914a173002"}
{"age":["0-4","10-14","15-19","20-24","25-29","30-34","35-39","40-44","45-49","5-9","50-54","55-59","60-64","65-69","70-74","75-79","80-84","85+","overall"],"columns":["age","date","district","ethnicity","population","sex","state"],"district":["Alor Gajah","Asajaya","Bachok","Bagan Datuk","Baling","Bandar Baharu","Barat Daya","Batang Padang","Batu Pahat","Bau","Beaufort","Belaga","Beluran","Beluru","Bentong","Bera","Besut","Betong","Bintulu","Bukit Mabong","Cameron Highlands","Dalat","Daro","Dungun","Gedong","Gombak","Gua Musang","Hilir Perak","Hulu Perak","Hulu Terengganu","Jasin","Jelebu","Jeli","Jempol","Jerantut","Johor Bahru","Julau","Kabong","Kalabakan","Kampar","Kanowit","Kapit","Kecil Lojing","Kemaman","Keningau","Kerian","Kinabatangan","Kinta","Klang","Kluang","Kota Belud","Kota Bharu","Kota Kinabalu","Kota Marudu","Kota Setar","Kota Tinggi","Kuala Kangsar","Kuala Krai","Kuala Langat","Kuala Muda","Kuala Nerus","Kuala Penyu","Kuala Pilah","Kuala Selangor","Kuala Terengganu","Kuantan","Kubang Pasu","Kuching","Kudat","Kulai","Kulim","Kunak","Lahad Datu","Langkawi","Larut Dan Matang","Lawas","Limbang","Lingga","Lipis","Lubok Antu","Lundu","Machang","Manjung","Maradong","Maran","Marang","Marudi","Matu","Melaka Tengah","Membakut","Mersing","Miri","Muallim","Muar","Mukah","Nabawan","Padang Terap","Pakan","Pantu","Papar","Pasir Mas","Pasir Puteh","Pekan","Penampang","Pendang","Perak Tengah","Perlis","Petaling","Pitas","Pokok Sena","Pontian","Port Dickson","Pusa","Putatan","Ranau","Raub","Rembau","Rompin","Sabak Bernam","Samarahan","Sandakan","Saratok","Sarikei","Sebauh","Seberang Perai Selatan","Seberang Perai Tengah","Seberang Perai Utara","Sebuyau","Segamat","Selama","Selangau","Semporna","Sepang","Seremban","Serian","Setiu","Sibu","Siburan","Sik","Simunjan","Sipitang","Song","Sri Aman","Subis","Tambunan","Tampin","Tanah Merah","Tangkak","Tanjung Manis","Tatau","Tawau","Tebedu","Telang Usan","Telupid","Temerloh","Tenom","Timur Laut","Tongod","Tuaran","Tumpat","Ulu Langat","Ulu Selangor","W.P. Kuala Lumpur","W.P. Labuan","W.P. Putrajaya","Yan"],"dropped":["ethnicity"],"event":"source","file":"population_district.parquet","id":"population_district","rows":451668,"sex":["both","female","male"],"sha256":"456bca234306c740c523753c62630d409c8713c82cd94b596074a7ca3a024742","state":["Johor","Kedah","Kelantan","Melaka","Negeri Sembilan","Pahang","Perak","Perlis","Pulau Pinang","Sabah","Sarawak","Selangor","Terengganu","W.P. Kuala Lumpur","W.P. Labuan","W.P. Putrajaya"],"years":[2020,2021,2022,2023,2024,2025,2026]}
{"columns":["date","occupation","recipients","sex","wages_mean","wages_median"],"dropped":[],"event":"source","file":"wages_occupation.parquet","id":"wages_occupation","occupation":["agriculture","clerical","craft","elementary","managers","operators","overall","professionals","service_sales","technicians"],"rows":480,"sex":["both","female","male"],"sha256":"f3530e5abe5ed500df0dea377b00bc8a181e515b660d766a453346dca64ced37","years":[2010,2011,2012,2013,2014,2015,2016,2017,2018,2019,2020,2021,2022,2023,2024,2025]}
{"districts":["Gombak","Hulu Langat","Klang","Kuala Langat","Kuala Lumpur","Petaling","Putrajaya","Sepang"],"dropped":{"population_district":["ethnicity"]},"event":"sources_ok","substitutions":{"income":{"Kuala Lumpur":"hh_income_state","Putrajaya":"hh_income_state"},"labour":{"Kuala Lumpur":"lfs_state_sex","Putrajaya":"lfs_state_sex"},"poverty":{"Kuala Lumpur":"hh_poverty_state","Putrajaya":"hh_poverty_state"}}}
[exit 0]
```

</details>

### Spellings, years and state tables, as read

For each district: the spelling and year used in the persons, vehicles and household-size tables, the three figures imported, and the attributes taken from a state table. `sources.load` stops on a district or year it cannot find, so every row here was read from the files. Run in the image with `docker run --rm -i --network none -v "$(pwd -W):/w:ro" -w /w simkit:dev python - < values.py`:

```
Gombak: {'persons': 'Gombak 2024', 'vehicles': 'Gombak 2024', 'household_size': 'Gombak 2020'}; size 4.2428, car 0.977, motorcycle 0.763, state tables []
Hulu Langat: {'persons': 'Ulu Langat 2024', 'vehicles': 'Ulu Langat 2024', 'household_size': 'Ulu Langat 2020'}; size 3.6283, car 0.995, motorcycle 0.746, state tables []
Klang: {'persons': 'Klang 2024', 'vehicles': 'Klang 2024', 'household_size': 'Klang 2020'}; size 4.0665, car 0.967, motorcycle 0.795, state tables []
Kuala Langat: {'persons': 'Kuala Langat 2024', 'vehicles': 'Kuala Langat 2024', 'household_size': 'Kuala Langat 2020'}; size 3.7251, car 0.989, motorcycle 0.85, state tables []
Kuala Lumpur: {'persons': 'W.P. Kuala Lumpur 2024', 'vehicles': 'Kuala Lumpur 2024', 'household_size': 'W.P. KUALA LUMPUR 2020'}; size 3.3213, car 0.979, motorcycle 0.623, state tables ['labour', 'income', 'poverty']
Petaling: {'persons': 'Petaling 2024', 'vehicles': 'Petaling 2024', 'household_size': 'Petaling 2020'}; size 3.7601, car 0.976, motorcycle 0.668, state tables []
Putrajaya: {'persons': 'W.P. Putrajaya 2024', 'vehicles': 'Putrajaya 2024', 'household_size': 'W.P. PUTRAJAYA 2020'}; size 3.6804, car 0.996, motorcycle 0.62, state tables ['labour', 'income', 'poverty']
Sepang: {'persons': 'Sepang 2024', 'vehicles': 'Sepang 2024', 'household_size': 'Sepang 2020'}; size 3.1417, car 0.988, motorcycle 0.829, state tables []
[exit 0]
```

```python
from pathlib import Path
from simkit.pop import config, sources
base = Path("scenarios/population")
settings, listed = config.load_settings(base / "klang-valley.yaml"), config.load_sources(base / "sources.yaml")
got = sources.load(settings, listed, base)
for d in settings.districts_by_code():
    used = {a: f"{d.spelling(v.source, v.year)} {v.year}" for a, v in settings.attributes.items() if a in ("persons", "vehicles", "household_size")}
    car, moto = got.vehicles[d.name]
    print(f"{d.name}: {used}; size {got.household_size[d.name]}, car {car}, motorcycle {moto}, state tables {d.state_tables}")
```

### The rest of CI's simkit steps

The other tests, run in a second clone of the same commit so that the two containers did not share a folder:

```
$ bash sim/tools/host_checks.sh sim/tests -m not\ golden --ignore=sim/tests/unit/pop

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
All checks passed!
........................................................................ [ 12%]
........................................................................ [ 24%]
........................................................................ [ 36%]
........................................................................ [ 48%]
........................................................................ [ 60%]
........................................................................ [ 72%]
........................................................................ [ 84%]
........................................................................ [ 96%]
....................                                                     [100%]
596 passed, 49 deselected in 54.05s
[exit 0]
```

The golden tests inside the image, first and last lines (the lines between list each golden run's vehicle counts):

```
$ docker run --rm simkit:dev pytest -q -m golden
...
..................                        [100%]
49 passed, 844 deselected in 51.66s
[exit 0]
```

### The transcribed values, checked again

The three report files were fetched again from `https://www.dosm.gov.my/uploads/release-content/`, each with `curl -sS --fail --max-time 80 <url> | sha256sum`. The hashes are the ones pinned in `sources.yaml`:

```
file_20260330112356.xlsx f995890dd2dd7e1b798869b675f23a9493ea6ec1aeb89b08f517554946c1631a
file_20260330113350.pdf ff1e2fd64146da3f0daa2c3f6baa363e0e884398ec099b098dbfcaa0500b790d
file_20260423103829.pdf 05b27ba13afc1a5a8be86ec61c4c487513ee2437c8d44eb92fd0264b13cb53ff
```

Then the two scripts in `kiro-42.md` ran in a scratch folder on local copies with those hashes. `cmp` found both CSV files identical to the ones committed here. The last line of each script:

```
wrote kiro-runs/42/sources/amenities_2024_t3_8.csv 16 rows f0664163b1b9c8ae6577b9f54bb1333c5e9b2c51ac153dfe3781a7842bf493c6
wrote kiro-runs/42/sources/living_quarters_2020_t3.csv 8 rows add66d7541503609aa49d9bdde860bddeed9bfd9559e78d6dbc4f4914a173002
```

## Task 15: `code_sha256` covers the four files design §9 adds (28 Dec 2026)

Run on 28 Dec 2026 (UTC) by Kiro's agents in the AIOps loop on the agent host (ticket #82), in the worktree of branch `aiops/m5a-task15` at commit `c19e29a`, with the task's changes uncommitted. Each command ran as one shell call from the worktree's root, and that call wrote the output and the exit code to a file. Each block below is such a file, after `$ ` and the command. The commands are the ticket's, so `pytest` runs with `-q` and names only the tests that fail. Nothing is removed, pip's notices and blank lines included. One thing is cut: pytest ends five lines of its failure reports with blanks (`E` and nine blanks, before a diff), one line in step A and four in step B. Here those lines read `E`, so that no line of this file ends in a blank.

### Before any edit

```
$ date -u
Mon Dec 28 20:13:51 UTC 2026
[exit 0]
```

```
$ git rev-parse HEAD
c19e29a07af47c9ccbf7d79d14ed79205b506b50
[exit 0]
```

The worktree was clean:

```
$ git status --short --untracked-files=all
[exit 0]
```

### The search for committed values

Task 15's search, repeated before building. It finds the name on 28 lines of seven files: the spec's `design.md` and `tasks.md`, `bundle.py`, the test file, `upload_population.sh`, and these two reports as they were. No line holds a value: each is prose, the function or a call of it, a test or its name, a comment, or the manifest's shape, which lists the key with no value.

```
$ grep -rn code_sha256 --exclude-dir=.git --exclude-dir=node_modules .
./.kiro/specs/m5a-population/design.md:7:- **§9 changes the design:** `code_sha256` covers four more files. The code does not do this yet. Task 15 builds it, and task 13 waits for task 15.
./.kiro/specs/m5a-population/design.md:381:  manifest.json     {"region", "version", "data_year", "seed", "sample_fraction", "simkit_version", "code_sha256",
./.kiro/specs/m5a-population/design.md:393:  - `code_sha256` hashes the simkit code that shapes the bundle: every `*.py` file of `simkit/pop`, plus `simkit/rng.py`, `simkit/timewin.py`, `simkit/outputs/rowhash.py`, `simkit/models.py`, `simkit/errors.py` and `simkit/__init__.py`, sorted by POSIX path relative to the `simkit` package, in code-point order, each contributing that path in UTF-8, a newline, its length in bytes as a decimal number, a newline, then its bytes. Compiled `.pyc` files are never included: their headers carry timestamps.
./.kiro/specs/m5a-population/design.md:395:    - **Why**, in the completion report's words: "Today a change there would alter `row_hashes` or behaviour without changing `code_sha256`. The manifest would still differ, so D14's check holds; only the diagnosis is weaker."
./.kiro/specs/m5a-population/design.md:396:    - **The cost:** `simkit/models.py` and `simkit/errors.py` are shared files that other modules edit (by `git log`, M2 wrote both; since then M5b has changed the first, and M3 and M4 the second, as has M5a), so once task 15 is built, any edit to them changes `code_sha256`, and with it the manifest's SHA-256, even an edit that leaves the population as it was; D14's rebuild from the same commit still matches.
./.kiro/specs/m5a-population/design.md:398:    - **The code follows in task 15.** Until that task is built, `bundle.code_sha256` hashes only the first definition's files: every `*.py` file of `simkit/pop`, `simkit/rng.py` and `simkit/timewin.py`. Task 13 waits for task 15, so that the first real manifest carries the value defined here (R4.3).
./.kiro/specs/m5a-population/design.md:407:  3. reads only the manifest's top-level `sha256` object, never `row_hashes`, `code_sha256` or `polygons`, and refuses unless every file it lists is present with that hash;
./.kiro/specs/m5a-population/design.md:498:| Unit | CI host | Each module, on the synthetic region (D7):<br>- readers check their columns, keep `overall` rows and drop forbidden columns, including `religion` and `nama` planted in test copies, but not `trace`;<br>- name keys by source id and year range, and an unknown key refused;<br>- state substitutions;<br>- `Decimal` cell rounding where float rounding would differ;<br>- the zero-truncated Poisson solve, its inversion draws, and both stops;<br>- the log-normal fit and its stop;<br>- exact vehicle counts;<br>- band-indexed point-in-polygon against a plain ray cast;<br>- IPF margins and its stop;<br>- style draws that see no attribute;<br>- the gate (§7), one failing case each: a missing `approval.by`, an invalid `day_start`, a `TODO(calibration)`, a value that is not a number, shares that do not sum to 1, a source that is unknown or incomplete, `assumption` on a block keyed on `labour_status` and on the rule `employed_only`, an unknown `who_travels.rule`, a `destination.rule` the build refuses (the case is `gravity`: completion report, deviation 4), a straddling bin, an overlap, a gap, a second depart profile for a purpose, `destination.parameters` and `who_travels.age_bands` that would be ignored, a zero-width bin, and mistyped blocks;<br>- the synthetic fixture refused without `SIMKIT_ALLOW_SYNTHETIC_TRIP_MODEL=1`;<br>- a bin that ends at `day_start` passes the gate, and its departures fall before the mapped end;<br>- the three outcomes of §7: no trip model gives no trips and the reason `no trip model given`; a misspelt or extra key raises `InvalidInput` (exit 2), also when other rules fail; a named file that does not exist raises `MissingInput` (exit 3);<br>- known from the code only, with no test yet: a trip-model file that is not YAML (exit 2), a trip model that is not a mapping (one reason, a failed gate), and a model that meets every gate rule but not the model's shape (exit 2);<br>- `day_start` mapping;<br>- ids usable in SUMO;<br>- lineage for every column;<br>- the streamed row hash equal to M2's;<br>- the rounding bound at fractions 1 and 0.01;<br>- bias-corrected Cramér's V on hand-computed tables: 0 for an independent table, about 1 for a perfectly associated one;<br>- the relative-poverty share against the analytic Φ(ln(threshold / median) / σ);<br>- feasibility and diversity on a toy table, including a combination that rounds to zero;<br>- `code_sha256` ignores `.pyc` files (task 15 adds the cases for the four files §9 adds);<br>- `--version` of the wrong form refused;<br>- refusal of an existing version. |
./.kiro/specs/m5a-population/tasks.md:117:      - the manifest has no timestamps or paths, and `code_sha256` ignores `.pyc` files;
./.kiro/specs/m5a-population/tasks.md:203:  - Depends on: 12; M3 task 14; 15, because a version is never rewritten (R4.3), so the first real manifest must carry `code_sha256` as design §9 now defines it, not the narrower hash
./.kiro/specs/m5a-population/tasks.md:222:- [ ] 15. **`code_sha256` covers the four files design §9 adds** (added by the revision of 10 Dec 2026; runs before task 13)
./.kiro/specs/m5a-population/tasks.md:224:    - In `bundle.code_sha256`, hash the seven items of design §9: every `*.py` file of `simkit/pop`, `simkit/rng.py` and `simkit/timewin.py`, as today, and now also `simkit/outputs/rowhash.py`, `simkit/models.py`, `simkit/errors.py` and `simkit/__init__.py`. The sort order and what each file contributes stay as they are. Bring the function's docstring into line.
./.kiro/specs/m5a-population/tasks.md:226:      - the scratch package of `test_code_sha256_ignores_pyc` holds all seven items, and its hash still equals the installed package's. The test keeps its present assertions: `.pyc` files leave the hash unchanged, and a byte added to a file of `simkit/pop` changes it;
./.kiro/specs/m5a-population/tasks.md:230:    - Committed values: none to update. On 10 Dec 2026 a search of the whole repository, `sim/tests`, `scenarios` and `docs` included, found the name `code_sha256` only in this spec, `bundle.py`, the test file, a comment in `sim/tools/upload_population.sh`, docs/50 (prose) and docs/60 (a test name), and no committed population manifest. Repeat the search (`grep -rn code_sha256 --exclude-dir=.git --exclude-dir=node_modules .`) before building; if a file now holds a value, stop and ask.
./.kiro/specs/m5a-population/tasks.md:231:    - Record in docs/50 that design §9's change is built and that the value of `code_sha256` changed with it. Paste the verification's output into docs/60. CI fails a code change that does not carry both files.
./sim/simkit/pop/bundle.py:65:def code_sha256(package: Path | None = None) -> str:
./sim/simkit/pop/bundle.py:159:            "sample_fraction": settings.sample_fraction, "simkit_version": __version__, "code_sha256": code_sha256(),
./sim/tools/upload_population.sh:8:# 3. Reads only the manifest's top-level "sha256" object (never row_hashes, code_sha256 or polygons) and refuses
./sim/tests/unit/pop/test_pop_bundle_checks.py:129:def test_code_sha256_ignores_pyc(tmp_path):
./sim/tests/unit/pop/test_pop_bundle_checks.py:135:    before = bundle.code_sha256(pkg)
./sim/tests/unit/pop/test_pop_bundle_checks.py:136:    assert before == bundle.code_sha256()
./sim/tests/unit/pop/test_pop_bundle_checks.py:140:    assert bundle.code_sha256(pkg) == before
./sim/tests/unit/pop/test_pop_bundle_checks.py:142:    assert bundle.code_sha256(pkg) != before
./sim/tests/unit/pop/test_pop_bundle_checks.py:167:    assert man["code_sha256"] == bundle.code_sha256() and man["trips"] == {"written": True, "reasons": []}
./docs/60-evidence/m5a-population.md:317:sim/tests/unit/pop/test_pop_bundle_checks.py::test_code_sha256_ignores_pyc PASSED [ 44%]
./docs/50-implementations/m5a-population.md:53:    - `code_sha256` hashes each file as its path, a newline, its length, a newline, then its bytes;
./docs/50-implementations/m5a-population.md:88:  - design §9: widen `code_sha256` to the other simkit code that shapes the bundle: `simkit/outputs/rowhash.py` (its `_clean` is part of the row hash), `simkit/models.py`, `simkit/errors.py` and `simkit/__init__.py`. Today a change there would alter `row_hashes` or behaviour without changing `code_sha256`. The manifest would still differ, so D14's check holds; only the diagnosis is weaker.
./docs/50-implementations/m5a-population.md:109:- `code_sha256` changes with this task, because three files of `simkit/pop` change. No population has been built from real data yet, so no committed manifest is affected. Task 15 changes it again, before task 13.
[exit 0]
```

### Step A: the new tests on the function as it was

Only the test file is changed, so `bundle.py` is as on `c19e29a`:

```
$ git status --short --untracked-files=all
 M sim/tests/unit/pop/test_pop_bundle_checks.py
[exit 0]
```

```
$ sha256sum sim/simkit/pop/bundle.py sim/tests/unit/pop/test_pop_bundle_checks.py
f3b9175d60e7658c454a325ea81784ca6d481d9605662a5851e1661eac1d0a67  sim/simkit/pop/bundle.py
c73510d19a5d449757334f17f427051eecebf9dcd7d0b338995b5235b72ec094  sim/tests/unit/pop/test_pop_bundle_checks.py
[exit 0]
```

5 tests fail, each of them a new case: the test that computes the hash itself, and the four that add a byte to one of the four files design §9 adds. The other 27 pass, among them the two cases for a file outside the seven and `test_code_sha256_ignores_pyc`.

```
$ bash sim/tools/host_checks.sh sim/tests/unit/pop/test_pop_bundle_checks.py

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
All checks passed!
...........FFFFF................                                         [100%]
=================================== FAILURES ===================================
______ test_code_sha256_is_each_files_path_length_and_bytes_in_path_order ______

tmp_path = PosixPath('/tmp/pytest-of-root/pytest-0/test_code_sha256_is_each_files0')

    def test_code_sha256_is_each_files_path_length_and_bytes_in_path_order(tmp_path):
        pkg = _scratch_package(tmp_path)
        names = sorted([p.relative_to(pkg).as_posix() for p in (pkg / "pop").rglob("*.py")]
                       + ["rng.py", "timewin.py", "outputs/rowhash.py", "models.py", "errors.py", "__init__.py"])
        h = hashlib.sha256()
        for name in names:
            data = (pkg / name).read_bytes()
            h.update(name.encode("utf-8") + b"\n" + str(len(data)).encode("ascii") + b"\n" + data)
>       assert bundle.code_sha256(pkg) == h.hexdigest()
E       AssertionError: assert '6603d5b8e572...acd8a4f133c09' == 'bc236e6eeb79...77aa4c043c879'
E
E         - bc236e6eeb79ecf40c54822033cf38cebdc92bb15299272164577aa4c043c879
E         + 6603d5b8e57268edc6b7a8c21eb02963f4885b16fe3b46549afacd8a4f133c09

sim/tests/unit/pop/test_pop_bundle_checks.py:161: AssertionError
_ test_code_sha256_changes_with_each_file_design_9_adds[simkit/outputs/rowhash.py] _

tmp_path = PosixPath('/tmp/pytest-of-root/pytest-0/test_code_sha256_changes_with_0')
name = 'outputs/rowhash.py'

    @pytest.mark.parametrize("name", ["outputs/rowhash.py", "models.py", "errors.py", "__init__.py"],
                             ids=lambda name: f"simkit/{name}")
    def test_code_sha256_changes_with_each_file_design_9_adds(tmp_path, name):
        pkg = _scratch_package(tmp_path)
        before = bundle.code_sha256(pkg)
        (pkg / name).write_bytes((pkg / name).read_bytes() + b"\n")
>       assert bundle.code_sha256(pkg) != before
E       AssertionError: assert '6603d5b8e57268edc6b7a8c21eb02963f4885b16fe3b46549afacd8a4f133c09' != '6603d5b8e57268edc6b7a8c21eb02963f4885b16fe3b46549afacd8a4f133c09'
E        +  where '6603d5b8e57268edc6b7a8c21eb02963f4885b16fe3b46549afacd8a4f133c09' = <function code_sha256 at 0x7362609b7600>(PosixPath('/tmp/pytest-of-root/pytest-0/test_code_sha256_changes_with_0/simkit'))
E        +    where <function code_sha256 at 0x7362609b7600> = bundle.code_sha256

sim/tests/unit/pop/test_pop_bundle_checks.py:170: AssertionError
___ test_code_sha256_changes_with_each_file_design_9_adds[simkit/models.py] ____

tmp_path = PosixPath('/tmp/pytest-of-root/pytest-0/test_code_sha256_changes_with_1')
name = 'models.py'

    @pytest.mark.parametrize("name", ["outputs/rowhash.py", "models.py", "errors.py", "__init__.py"],
                             ids=lambda name: f"simkit/{name}")
    def test_code_sha256_changes_with_each_file_design_9_adds(tmp_path, name):
        pkg = _scratch_package(tmp_path)
        before = bundle.code_sha256(pkg)
        (pkg / name).write_bytes((pkg / name).read_bytes() + b"\n")
>       assert bundle.code_sha256(pkg) != before
E       AssertionError: assert '6603d5b8e57268edc6b7a8c21eb02963f4885b16fe3b46549afacd8a4f133c09' != '6603d5b8e57268edc6b7a8c21eb02963f4885b16fe3b46549afacd8a4f133c09'
E        +  where '6603d5b8e57268edc6b7a8c21eb02963f4885b16fe3b46549afacd8a4f133c09' = <function code_sha256 at 0x7362609b7600>(PosixPath('/tmp/pytest-of-root/pytest-0/test_code_sha256_changes_with_1/simkit'))
E        +    where <function code_sha256 at 0x7362609b7600> = bundle.code_sha256

sim/tests/unit/pop/test_pop_bundle_checks.py:170: AssertionError
___ test_code_sha256_changes_with_each_file_design_9_adds[simkit/errors.py] ____

tmp_path = PosixPath('/tmp/pytest-of-root/pytest-0/test_code_sha256_changes_with_2')
name = 'errors.py'

    @pytest.mark.parametrize("name", ["outputs/rowhash.py", "models.py", "errors.py", "__init__.py"],
                             ids=lambda name: f"simkit/{name}")
    def test_code_sha256_changes_with_each_file_design_9_adds(tmp_path, name):
        pkg = _scratch_package(tmp_path)
        before = bundle.code_sha256(pkg)
        (pkg / name).write_bytes((pkg / name).read_bytes() + b"\n")
>       assert bundle.code_sha256(pkg) != before
E       AssertionError: assert '6603d5b8e57268edc6b7a8c21eb02963f4885b16fe3b46549afacd8a4f133c09' != '6603d5b8e57268edc6b7a8c21eb02963f4885b16fe3b46549afacd8a4f133c09'
E        +  where '6603d5b8e57268edc6b7a8c21eb02963f4885b16fe3b46549afacd8a4f133c09' = <function code_sha256 at 0x7362609b7600>(PosixPath('/tmp/pytest-of-root/pytest-0/test_code_sha256_changes_with_2/simkit'))
E        +    where <function code_sha256 at 0x7362609b7600> = bundle.code_sha256

sim/tests/unit/pop/test_pop_bundle_checks.py:170: AssertionError
__ test_code_sha256_changes_with_each_file_design_9_adds[simkit/__init__.py] ___

tmp_path = PosixPath('/tmp/pytest-of-root/pytest-0/test_code_sha256_changes_with_3')
name = '__init__.py'

    @pytest.mark.parametrize("name", ["outputs/rowhash.py", "models.py", "errors.py", "__init__.py"],
                             ids=lambda name: f"simkit/{name}")
    def test_code_sha256_changes_with_each_file_design_9_adds(tmp_path, name):
        pkg = _scratch_package(tmp_path)
        before = bundle.code_sha256(pkg)
        (pkg / name).write_bytes((pkg / name).read_bytes() + b"\n")
>       assert bundle.code_sha256(pkg) != before
E       AssertionError: assert '6603d5b8e57268edc6b7a8c21eb02963f4885b16fe3b46549afacd8a4f133c09' != '6603d5b8e57268edc6b7a8c21eb02963f4885b16fe3b46549afacd8a4f133c09'
E        +  where '6603d5b8e57268edc6b7a8c21eb02963f4885b16fe3b46549afacd8a4f133c09' = <function code_sha256 at 0x7362609b7600>(PosixPath('/tmp/pytest-of-root/pytest-0/test_code_sha256_changes_with_3/simkit'))
E        +    where <function code_sha256 at 0x7362609b7600> = bundle.code_sha256

sim/tests/unit/pop/test_pop_bundle_checks.py:170: AssertionError
=========================== short test summary info ============================
FAILED sim/tests/unit/pop/test_pop_bundle_checks.py::test_code_sha256_is_each_files_path_length_and_bytes_in_path_order
FAILED sim/tests/unit/pop/test_pop_bundle_checks.py::test_code_sha256_changes_with_each_file_design_9_adds[simkit/outputs/rowhash.py]
FAILED sim/tests/unit/pop/test_pop_bundle_checks.py::test_code_sha256_changes_with_each_file_design_9_adds[simkit/models.py]
FAILED sim/tests/unit/pop/test_pop_bundle_checks.py::test_code_sha256_changes_with_each_file_design_9_adds[simkit/errors.py]
FAILED sim/tests/unit/pop/test_pop_bundle_checks.py::test_code_sha256_changes_with_each_file_design_9_adds[simkit/__init__.py]
5 failed, 27 passed in 2.90s
[exit 1]
```

### Step B: the same tests on a function that hashes too much

For this run only, `code_sha256` hashed every `*.py` file of the whole `simkit` package. The function, from a copy of the step's `bundle.py`, and the copy's hash:

```
$ sed -n '65,75p' /tmp/aiops-82/bundle.step-b.py
def code_sha256(package: Path | None = None) -> str:
    """Step B's version, for one recorded test run only: every *.py of the whole simkit package, by relative path.
    This is wider than design §9's seven items, on purpose; task 15's final version replaces it."""
    root = package or Path(__file__).resolve().parents[1]  # the simkit package
    files = sorted(root.rglob("*.py"), key=lambda p: p.relative_to(root).as_posix())
    h = hashlib.sha256()
    for p in files:
        data = p.read_bytes()
        h.update(p.relative_to(root).as_posix().encode("utf-8") + b"\n" + str(len(data)).encode("ascii") + b"\n")
        h.update(data)
    return h.hexdigest()
[exit 0]
```

```
$ sha256sum /tmp/aiops-82/bundle.step-b.py
a3f487b83380d445082271e16fef8567c775c5a1ea16e8feed70dd04da187962  /tmp/aiops-82/bundle.step-b.py
[exit 0]
```

The worktree's `bundle.py` just before the run, against `c19e29a`, and its hash, which is the copy's:

```
$ git diff -U0 -- sim/simkit/pop/bundle.py
diff --git a/sim/simkit/pop/bundle.py b/sim/simkit/pop/bundle.py
index f1c61c6..f6f6c8b 100644
--- a/sim/simkit/pop/bundle.py
+++ b/sim/simkit/pop/bundle.py
@@ -66,2 +66,2 @@ def code_sha256(package: Path | None = None) -> str:
-    """The generator's code: every *.py of simkit/pop, plus simkit/rng.py and simkit/timewin.py, by relative path.
-    Compiled .pyc files never count: their headers carry timestamps (design §9)."""
+    """Step B's version, for one recorded test run only: every *.py of the whole simkit package, by relative path.
+    This is wider than design §9's seven items, on purpose; task 15's final version replaces it."""
@@ -69,2 +69 @@ def code_sha256(package: Path | None = None) -> str:
-    files = sorted([p for p in (root / "pop").rglob("*.py")] + [root / "rng.py", root / "timewin.py"],
-                   key=lambda p: p.relative_to(root).as_posix())
+    files = sorted(root.rglob("*.py"), key=lambda p: p.relative_to(root).as_posix())
[exit 0]
```

```
$ sha256sum sim/simkit/pop/bundle.py sim/tests/unit/pop/test_pop_bundle_checks.py
a3f487b83380d445082271e16fef8567c775c5a1ea16e8feed70dd04da187962  sim/simkit/pop/bundle.py
c73510d19a5d449757334f17f427051eecebf9dcd7d0b338995b5235b72ec094  sim/tests/unit/pop/test_pop_bundle_checks.py
[exit 0]
```

4 tests fail: the two cases for a file outside the seven; `test_code_sha256_ignores_pyc`, at its first assertion, because the scratch copy is not the whole package; and the test that computes the hash itself, because the scratch copy holds `outputs/__init__.py`. The four cases that add a byte pass, with the other 24.

```
$ bash sim/tools/host_checks.sh sim/tests/unit/pop/test_pop_bundle_checks.py

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
All checks passed!
..........FF....FF..............                                         [100%]
=================================== FAILURES ===================================
_________________________ test_code_sha256_ignores_pyc _________________________

tmp_path = PosixPath('/tmp/pytest-of-root/pytest-0/test_code_sha256_ignores_pyc0')

    def test_code_sha256_ignores_pyc(tmp_path):
        pkg = _scratch_package(tmp_path)
        before = bundle.code_sha256(pkg)
>       assert before == bundle.code_sha256()
E       AssertionError: assert 'e746b7c59a07...8ed1e0a34c941' == '52f29ec987c7...e048da759fc0c'
E
E         - 52f29ec987c7130c1a25cfe6b18a675c1bf219e6be0df4144f7e048da759fc0c
E         + e746b7c59a074d652d12496009fae9a9593b99c295b66ab7ab28ed1e0a34c941

sim/tests/unit/pop/test_pop_bundle_checks.py:144: AssertionError
______ test_code_sha256_is_each_files_path_length_and_bytes_in_path_order ______

tmp_path = PosixPath('/tmp/pytest-of-root/pytest-0/test_code_sha256_is_each_files0')

    def test_code_sha256_is_each_files_path_length_and_bytes_in_path_order(tmp_path):
        pkg = _scratch_package(tmp_path)
        names = sorted([p.relative_to(pkg).as_posix() for p in (pkg / "pop").rglob("*.py")]
                       + ["rng.py", "timewin.py", "outputs/rowhash.py", "models.py", "errors.py", "__init__.py"])
        h = hashlib.sha256()
        for name in names:
            data = (pkg / name).read_bytes()
            h.update(name.encode("utf-8") + b"\n" + str(len(data)).encode("ascii") + b"\n" + data)
>       assert bundle.code_sha256(pkg) == h.hexdigest()
E       AssertionError: assert 'e746b7c59a07...8ed1e0a34c941' == 'd1556cc2af68...13970b786038c'
E
E         - d1556cc2af68a5d0f57c8a46da9ca72c9fb40f31bac7fb2c1e613970b786038c
E         + e746b7c59a074d652d12496009fae9a9593b99c295b66ab7ab28ed1e0a34c941

sim/tests/unit/pop/test_pop_bundle_checks.py:161: AssertionError
_ test_code_sha256_ignores_a_py_file_outside_the_seven[simkit/outputs/__init__.py] _

tmp_path = PosixPath('/tmp/pytest-of-root/pytest-0/test_code_sha256_ignores_a_py_0')
name = 'outputs/__init__.py', in_scratch = True

    @pytest.mark.parametrize(("name", "in_scratch"), [("outputs/__init__.py", True), ("not_in_design_9.py", False)],
                             ids=["simkit/outputs/__init__.py", "simkit/not_in_design_9.py"])
    def test_code_sha256_ignores_a_py_file_outside_the_seven(tmp_path, name, in_scratch):
        """The list is exact: outputs/__init__.py, which design §9 names as not hashed, gains a byte; the other is new."""
        pkg = _scratch_package(tmp_path)
        before = bundle.code_sha256(pkg)
        assert (pkg / name).is_file() == in_scratch
        with (pkg / name).open("ab") as f:
            f.write(b"\n")
>       assert bundle.code_sha256(pkg) == before
E       AssertionError: assert '36fb1f2b19a3...d5c06606be036' == 'e746b7c59a07...8ed1e0a34c941'
E
E         - e746b7c59a074d652d12496009fae9a9593b99c295b66ab7ab28ed1e0a34c941
E         + 36fb1f2b19a38174afd9504f18c4bc20e9e82e5e4c46f48586ed5c06606be036

sim/tests/unit/pop/test_pop_bundle_checks.py:182: AssertionError
_ test_code_sha256_ignores_a_py_file_outside_the_seven[simkit/not_in_design_9.py] _

tmp_path = PosixPath('/tmp/pytest-of-root/pytest-0/test_code_sha256_ignores_a_py_1')
name = 'not_in_design_9.py', in_scratch = False

    @pytest.mark.parametrize(("name", "in_scratch"), [("outputs/__init__.py", True), ("not_in_design_9.py", False)],
                             ids=["simkit/outputs/__init__.py", "simkit/not_in_design_9.py"])
    def test_code_sha256_ignores_a_py_file_outside_the_seven(tmp_path, name, in_scratch):
        """The list is exact: outputs/__init__.py, which design §9 names as not hashed, gains a byte; the other is new."""
        pkg = _scratch_package(tmp_path)
        before = bundle.code_sha256(pkg)
        assert (pkg / name).is_file() == in_scratch
        with (pkg / name).open("ab") as f:
            f.write(b"\n")
>       assert bundle.code_sha256(pkg) == before
E       AssertionError: assert '35fd90641992...2b9ee190e1782' == 'e746b7c59a07...8ed1e0a34c941'
E
E         - e746b7c59a074d652d12496009fae9a9593b99c295b66ab7ab28ed1e0a34c941
E         + 35fd90641992484139fc3462e64499759acc02201592dbb6de62b9ee190e1782

sim/tests/unit/pop/test_pop_bundle_checks.py:182: AssertionError
=========================== short test summary info ============================
FAILED sim/tests/unit/pop/test_pop_bundle_checks.py::test_code_sha256_ignores_pyc
FAILED sim/tests/unit/pop/test_pop_bundle_checks.py::test_code_sha256_is_each_files_path_length_and_bytes_in_path_order
FAILED sim/tests/unit/pop/test_pop_bundle_checks.py::test_code_sha256_ignores_a_py_file_outside_the_seven[simkit/outputs/__init__.py]
FAILED sim/tests/unit/pop/test_pop_bundle_checks.py::test_code_sha256_ignores_a_py_file_outside_the_seven[simkit/not_in_design_9.py]
4 failed, 28 passed in 2.90s
[exit 1]
```

### Step C: the task's verification on the final function

`bundle.py` holds the final code. The test file has the same hash as in steps A and B:

```
$ sha256sum sim/simkit/pop/bundle.py sim/tests/unit/pop/test_pop_bundle_checks.py
47e92c308dbee21b386af07658e7de14e44339f2c0a9e5c8053795a0cd2cfa93  sim/simkit/pop/bundle.py
c73510d19a5d449757334f17f427051eecebf9dcd7d0b338995b5235b72ec094  sim/tests/unit/pop/test_pop_bundle_checks.py
[exit 0]
```

```
$ bash sim/tools/host_checks.sh sim/tests/unit/pop/test_pop_bundle_checks.py sim/tests/unit/pop/test_pop_end_to_end.py

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
All checks passed!
....................................                                     [100%]
36 passed in 7.22s
[exit 0]
```

### The full host run

CI's host step: lint, then every test that is not marked `golden`.

```
$ bash sim/tools/host_checks.sh

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
All checks passed!
........................................................................ [  8%]
........................................................................ [ 16%]
........................................................................ [ 25%]
........................................................................ [ 33%]
........................................................................ [ 42%]
........................................................................ [ 50%]
........................................................................ [ 59%]
........................................................................ [ 67%]
........................................................................ [ 76%]
........................................................................ [ 84%]
........................................................................ [ 93%]
...........................................................              [100%]
851 passed, 49 deselected in 51.79s
[exit 0]
```

### The closing `git` commands

Run when both reports were written. `git diff --stat` and the last command count the lines of this section, their own blocks included. They were run again after their output was pasted, and gave the same output.

```
$ git status --short --untracked-files=all
 M docs/50-implementations/m5a-population.md
 M docs/60-evidence/m5a-population.md
 M sim/simkit/pop/bundle.py
 M sim/tests/unit/pop/test_pop_bundle_checks.py
[exit 0]
```

```
$ git diff --stat
 docs/50-implementations/m5a-population.md    |  35 +++
 docs/60-evidence/m5a-population.md           | 442 ++++++++++++++++++++++++++-
 sim/simkit/pop/bundle.py                     |  10 +-
 sim/tests/unit/pop/test_pop_bundle_checks.py |  50 ++-
 4 files changed, 528 insertions(+), 9 deletions(-)
[exit 0]
```

```
$ git diff --check
[exit 0]
```

```
$ git diff -U0 -- sim/simkit/pop/bundle.py
diff --git a/sim/simkit/pop/bundle.py b/sim/simkit/pop/bundle.py
index f1c61c6..9a6b0fd 100644
--- a/sim/simkit/pop/bundle.py
+++ b/sim/simkit/pop/bundle.py
@@ -66,2 +66,5 @@ def code_sha256(package: Path | None = None) -> str:
-    """The generator's code: every *.py of simkit/pop, plus simkit/rng.py and simkit/timewin.py, by relative path.
-    Compiled .pyc files never count: their headers carry timestamps (design §9)."""
+    """The simkit code that shapes the bundle (design §9): every *.py file of simkit/pop, plus simkit/rng.py,
+    simkit/timewin.py, simkit/outputs/rowhash.py, simkit/models.py, simkit/errors.py and simkit/__init__.py, and no
+    other file. They are sorted by POSIX path relative to the simkit package, in code-point order; each adds that path
+    in UTF-8, a newline, its length in bytes as a decimal number, a newline, then its bytes. Compiled .pyc files never
+    count: their headers carry timestamps."""
@@ -69 +72,2 @@ def code_sha256(package: Path | None = None) -> str:
-    files = sorted([p for p in (root / "pop").rglob("*.py")] + [root / "rng.py", root / "timewin.py"],
+    singles = ("rng.py", "timewin.py", "outputs/rowhash.py", "models.py", "errors.py", "__init__.py")
+    files = sorted([*(root / "pop").rglob("*.py"), *(root / name for name in singles)],
[exit 0]
```

```
$ git diff -U0 -- docs/50-implementations/m5a-population.md docs/60-evidence/m5a-population.md | grep -n -e "^@@" -e "^diff "
1:diff --git a/docs/50-implementations/m5a-population.md b/docs/50-implementations/m5a-population.md
5:@@ -111,0 +112,35 @@ Built on `main` at `6e80d42`, after the spec revision that answers OQ-15 (PR #80
41:diff --git a/docs/60-evidence/m5a-population.md b/docs/60-evidence/m5a-population.md
45:@@ -5 +5 @@ Real output of every task's verification command from `.kiro/specs/m5a-populatio
48:@@ -955,0 +956,440 @@ wrote kiro-runs/42/sources/living_quarters_2020_t3.csv 8 rows add66d7541503609aa
[exit 0]
```

## Ticket #51: the upload script checks and uploads one resolved folder (29 Dec 2026)

Run on 29 Dec 2026 (UTC) by Kiro's agents in the AIOps loop on the agent host (ticket #51), in the worktree of branch `aiops/m5a-fix` at commit `77dffde`, which is also `origin/main`, with the ticket's changes uncommitted. Every run was made by `kiro-verifier`, except the two closing git commands at the end, which `kiro-doc-writer` ran.
- **How each block was made.** Each command ran as one shell call from the worktree's root, and that call wrote the output and the exit code to a file under `/tmp/aiops-51-r1/`, on the agent host and outside the repository. Each block below that starts with `$ ` is such a file, after `$ ` and the command. Its last line is the exit code.
- **When.** The blocks of "Before any edit" were captured from 18:27 to 18:31 UTC. The blocks of the four parts after it, up to "The script as it ends", were captured from 21:44 to 21:53 UTC, after the last edit of the script and of the test file.
- **Two earlier sets, not shown.** A first set of these runs was captured from 19:43 to 20:00 UTC. A review inside Kiro then led to three changes: a comment in the script, a comment in the test file, and a sixth new case. A second set was captured from 20:57 to 21:06 UTC. A further review then changed six lines of the test file, all in the sixth case: three of its comment, and its last three, where it now asserts that stderr ends with the refusal; the script did not change. Each set was made on the two files as they were before a review's fixes, so both are superseded. They are kept on the agent host, under `/tmp/aiops-51-r1/final/` and `/tmp/aiops-51-r1/final2/`, and are not shown here.
- **One thing is cut.** pytest ends 24 lines of its failure reports with blanks, in two blocks. 20 are in the run of HEAD's script against the tests as they end: 14 lines that read `E` and then blanks, 3 rules of `_ _ _`, and 3 lines that give a file and a line number. 4 are in the run on the mutant, each a line that reads `E` and then blanks. Here those lines have no blank at their end, so that no line of this file ends in one. The count was taken by the script that put this section together, over all 56 files. Nothing else is removed, pip's notices and blank lines included.
- **`-vv`.** The commands that name the upload test file carry `-vv`, as the ticket writes them, so every case is named. The full host run is CI's command and prints dots.
- **Runs in a scratch tree** are written `cd <tree> && bash sim/tools/host_checks.sh ...`. The ticket writes `bash /tmp/aiops-51-r1/before/sim/tools/host_checks.sh ...`. The shell of the agents' jobs refused that form: it runs a script of `sim/tools/` only when the command starts `bash sim/tools/`. `host_checks.sh` takes the tree it mounts from its own path (its line 7), so both forms run the same script on the same tree.
- **Two files that are not part of the repository.** The control file and the mutant, a copy of the script with one refusal taken off, lie under `/tmp/aiops-51-r1/controls/`. Both were copied into scratch trees only. The `git status` blocks of this section show no untracked file in the worktree.
- **Nothing ran against AWS.** The upload script, and the mutant in its place, ran only inside pytest cases, in `host_checks.sh`'s container, under the test module's stub `aws` with the environment sealed: the cases of `test_pop_upload.py`, and the cases of the control file, which go through the same `run`.
- **Real figures.** The two full host runs of this section include `test_klang_valley_settings_and_sources_load_and_agree` (`sim/tests/unit/pop/test_pop_config.py`), which checks the committed source files against their pinned hashes. The introduction of this document (line 5) names this section among the exceptions to "no real figure was read" since ticket #65 corrected it; as this section was first written, the introduction named Tasks 12 and 15 only. The upload script's tests and the controls use only the invented synthetic region.

### Before any edit

The time and the commit. `HEAD` and `origin/main` are the same commit.

```
$ date -u
Tue Dec 29 18:27:45 UTC 2026
[exit 0]
```

```
$ git rev-parse HEAD origin/main
77dffded5f682c60cf4453e20f64bd92be7acada
77dffded5f682c60cf4453e20f64bd92be7acada
[exit 0]
```

The worktree was clean and held nothing ignored, so its files are HEAD's tracked files and no others:

```
$ git status --short --untracked-files=all --ignored
[exit 0]
```

A copy of those files, for the runs on HEAD's script further down. The list of tracked files goes to a file, `tar` packs the files it names, and the archive is unpacked into `/tmp/aiops-51-r1/before/`. `diff -r` then prints nothing: the copy holds the worktree's files, byte for byte.

```
$ git ls-files -z > /tmp/aiops-51-r1/tracked.list
[exit 0]
```

```
$ tar --null --no-recursion -T /tmp/aiops-51-r1/tracked.list -cf /tmp/aiops-51-r1/head-tree.tar
[exit 0]
```

```
$ tar -xf /tmp/aiops-51-r1/head-tree.tar -C /tmp/aiops-51-r1/before
[exit 0]
```

```
$ diff -r --exclude=.git . /tmp/aiops-51-r1/before
[exit 0]
```

560 tracked files, and 560 entries in the copy that are not folders:

```
$ git ls-files | wc -l
560
[exit 0]
```

```
$ find /tmp/aiops-51-r1/before ! -type d | wc -l
560
[exit 0]
```

The script and the test file have the same hashes in the worktree, in the copy and in `git show HEAD:...`:

```
$ sha256sum sim/tools/upload_population.sh /tmp/aiops-51-r1/before/sim/tools/upload_population.sh sim/tests/unit/pop/test_pop_upload.py /tmp/aiops-51-r1/before/sim/tests/unit/pop/test_pop_upload.py
6ff02892cab635deb2a198a0d1480a107ba2c1e6cdf8ce06fc59a299efed7b5d  sim/tools/upload_population.sh
6ff02892cab635deb2a198a0d1480a107ba2c1e6cdf8ce06fc59a299efed7b5d  /tmp/aiops-51-r1/before/sim/tools/upload_population.sh
a54069f3a9c46c97b5d54c61eef4e80b6f72d1a443a8f47ea7772aea60498004  sim/tests/unit/pop/test_pop_upload.py
a54069f3a9c46c97b5d54c61eef4e80b6f72d1a443a8f47ea7772aea60498004  /tmp/aiops-51-r1/before/sim/tests/unit/pop/test_pop_upload.py
[exit 0]
```

```
$ git show HEAD:sim/tools/upload_population.sh | sha256sum
6ff02892cab635deb2a198a0d1480a107ba2c1e6cdf8ce06fc59a299efed7b5d  -
[exit 0]
```

```
$ git show HEAD:sim/tests/unit/pop/test_pop_upload.py | sha256sum
a54069f3a9c46c97b5d54c61eef4e80b6f72d1a443a8f47ea7772aea60498004  -
[exit 0]
```

The upload script's tests as they were: 25 cases, all passed.

```
$ bash sim/tools/host_checks.sh sim/tests/unit/pop/test_pop_upload.py -vv

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
All checks passed!
============================= test session starts ==============================
platform linux -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0 -- /usr/local/bin/python3.12
cachedir: .pytest_cache
rootdir: /w/sim
configfile: pyproject.toml
collecting ... collected 25 items

sim/tests/unit/pop/test_pop_upload.py::test_a_404_uploads_every_file_with_the_manifest_last PASSED [  4%]
sim/tests/unit/pop/test_pop_upload.py::test_a_rerun_skips_keys_that_hold_the_same_bytes PASSED [  8%]
sim/tests/unit/pop/test_pop_upload.py::test_a_key_with_other_bytes_stops_the_upload PASSED [ 12%]
sim/tests/unit/pop/test_pop_upload.py::test_a_wrong_manifest_hash_stops_before_any_aws_call PASSED [ 16%]
sim/tests/unit/pop/test_pop_upload.py::test_a_bad_version_name_stops_before_any_aws_call[syn-2024-v01] PASSED [ 20%]
sim/tests/unit/pop/test_pop_upload.py::test_a_bad_version_name_stops_before_any_aws_call[syn-2024-v0] PASSED [ 24%]
sim/tests/unit/pop/test_pop_upload.py::test_a_bad_version_name_stops_before_any_aws_call[SYN-2024-v1] PASSED [ 28%]
sim/tests/unit/pop/test_pop_upload.py::test_a_bad_version_name_stops_before_any_aws_call[syn-24-v1] PASSED [ 32%]
sim/tests/unit/pop/test_pop_upload.py::test_a_bad_version_name_stops_before_any_aws_call[v1] PASSED [ 36%]
sim/tests/unit/pop/test_pop_upload.py::test_a_bundle_that_is_not_intact_stops_before_any_aws_call[<lambda>-checks.json does not match] PASSED [ 40%]
sim/tests/unit/pop/test_pop_upload.py::test_a_bundle_that_is_not_intact_stops_before_any_aws_call[<lambda>-inputs/settings.yaml does not match] PASSED [ 44%]
sim/tests/unit/pop/test_pop_upload.py::test_a_bundle_that_is_not_intact_stops_before_any_aws_call[<lambda>-stray.txt is in the bundle folder] PASSED [ 48%]
sim/tests/unit/pop/test_pop_upload.py::test_a_bundle_that_is_not_intact_stops_before_any_aws_call[<lambda>-persons.parquet, which is not in] PASSED [ 52%]
sim/tests/unit/pop/test_pop_upload.py::test_only_the_top_level_sha256_object_is_read PASSED [ 56%]
sim/tests/unit/pop/test_pop_upload.py::test_a_repinned_manifest_that_is_wrong_stops_before_any_aws_call[<lambda>-the manifest names another region] PASSED [ 60%]
sim/tests/unit/pop/test_pop_upload.py::test_a_repinned_manifest_that_is_wrong_stops_before_any_aws_call[<lambda>-the manifest names another version] PASSED [ 64%]
sim/tests/unit/pop/test_pop_upload.py::test_a_repinned_manifest_that_is_wrong_stops_before_any_aws_call[<lambda>-is not a plain relative path0] PASSED [ 68%]
sim/tests/unit/pop/test_pop_upload.py::test_a_repinned_manifest_that_is_wrong_stops_before_any_aws_call[<lambda>-is not a plain relative path1] PASSED [ 72%]
sim/tests/unit/pop/test_pop_upload.py::test_a_repinned_manifest_that_is_wrong_stops_before_any_aws_call[<lambda>-lists no files] PASSED [ 76%]
sim/tests/unit/pop/test_pop_upload.py::test_a_symlink_in_the_bundle_stops_before_any_aws_call PASSED [ 80%]
sim/tests/unit/pop/test_pop_upload.py::test_a_network_error_is_not_taken_as_absent PASSED [ 84%]
sim/tests/unit/pop/test_pop_upload.py::test_a_refused_conditional_put_stops_before_the_manifest PASSED [ 88%]
sim/tests/unit/pop/test_pop_upload.py::test_an_existing_version_stops_before_any_upload PASSED [ 92%]
sim/tests/unit/pop/test_pop_upload.py::test_a_403_is_not_taken_as_absent PASSED [ 96%]
sim/tests/unit/pop/test_pop_upload.py::test_header_says_agents_never_run_it PASSED [100%]

============================== 25 passed in 1.19s ==============================
[exit 0]
```

CI's host step as it was: lint, then every test that is not marked `golden`. `1040 passed, 125 deselected`.

```
$ bash sim/tools/host_checks.sh

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
All checks passed!
........................................................................ [  6%]
........................................................................ [ 13%]
........................................................................ [ 20%]
........................................................................ [ 27%]
........................................................................ [ 34%]
........................................................................ [ 41%]
........................................................................ [ 48%]
........................................................................ [ 55%]
........................................................................ [ 62%]
........................................................................ [ 69%]
........................................................................ [ 76%]
........................................................................ [ 83%]
........................................................................ [ 90%]
........................................................................ [ 96%]
................................                                         [100%]
1040 passed, 125 deselected in 51.93s
[exit 0]
```

After the two runs `git status` prints nothing: the runs changed no tracked file and left no file that git does not ignore.

```
$ git status --short --untracked-files=all
[exit 0]
```

```
$ date -u
Tue Dec 29 18:31:33 UTC 2026
[exit 0]
```

### The script at HEAD against the tests as they end

Made after the last edit of the script and of the test file. `git status` shows four files at this point: the two documents then held the earlier round's text, and both were written anew after these runs. The two hashes are the ones the script and the test file have at the end of this section.

```
$ date -u
Tue Dec 29 21:44:59 UTC 2026
[exit 0]
```

```
$ git rev-parse HEAD origin/main
77dffded5f682c60cf4453e20f64bd92be7acada
77dffded5f682c60cf4453e20f64bd92be7acada
[exit 0]
```

```
$ git status --short --untracked-files=all
 M docs/50-implementations/m5a-population.md
 M docs/60-evidence/m5a-population.md
 M sim/tests/unit/pop/test_pop_upload.py
 M sim/tools/upload_population.sh
[exit 0]
```

```
$ sha256sum sim/tools/upload_population.sh sim/tests/unit/pop/test_pop_upload.py
5d91a77604a09df3f2b53fb8aadd16d941b743fd46b85db125f2b3561a622724  sim/tools/upload_population.sh
807692d013792ce6d4421111383e822a711d0c4a2eeb7216dbf06aff6d4dd901  sim/tests/unit/pop/test_pop_upload.py
[exit 0]
```

The worktree's test file is copied over the copy's:

```
$ cp sim/tests/unit/pop/test_pop_upload.py /tmp/aiops-51-r1/before/sim/tests/unit/pop/test_pop_upload.py
[exit 0]
```

`tar --compare` sets the copy against the archive of HEAD's files. It exits 1 because it finds differences, and it names only the test file. So every other tracked file of the copy still has HEAD's bytes.

```
$ tar --compare --file=/tmp/aiops-51-r1/head-tree.tar -C /tmp/aiops-51-r1/before
sim/tests/unit/pop/test_pop_upload.py: Mod time differs
sim/tests/unit/pop/test_pop_upload.py: Size differs
[exit 1]
```

The copy's script has HEAD's hash, and the copy's test file has the worktree's:

```
$ sha256sum /tmp/aiops-51-r1/before/sim/tools/upload_population.sh
6ff02892cab635deb2a198a0d1480a107ba2c1e6cdf8ce06fc59a299efed7b5d  /tmp/aiops-51-r1/before/sim/tools/upload_population.sh
[exit 0]
```

```
$ git show HEAD:sim/tools/upload_population.sh | sha256sum
6ff02892cab635deb2a198a0d1480a107ba2c1e6cdf8ce06fc59a299efed7b5d  -
[exit 0]
```

```
$ sha256sum /tmp/aiops-51-r1/before/sim/tests/unit/pop/test_pop_upload.py sim/tests/unit/pop/test_pop_upload.py
807692d013792ce6d4421111383e822a711d0c4a2eeb7216dbf06aff6d4dd901  /tmp/aiops-51-r1/before/sim/tests/unit/pop/test_pop_upload.py
807692d013792ce6d4421111383e822a711d0c4a2eeb7216dbf06aff6d4dd901  sim/tests/unit/pop/test_pop_upload.py
[exit 0]
```

The run. 31 cases are collected. The 25 older cases pass. Of the six new cases five fail: the three route cases and the two skip-rule cases. Exit 1, `5 failed, 26 passed`. Each failure's message gives the script's exit code and, for each key that was put, whose bytes went up: `checked`, `decoy`, or `both` where the two bundles hold the same bytes.
- **The three route cases:** HEAD's script exits 0 and puts the decoy's bytes for four data files and for the manifest. On R1 its stdout begins with the folder that `cd` printed.
- **The skip rule, the bucket holding the checked bundle:** it exits 1 and refuses `checks.json`, after one key skipped. Nothing is put.
- **The skip rule, the bucket holding the decoy:** it exits 0, skips all seven data keys and puts the decoy's manifest.
- **The sixth new case passes on HEAD's script.** It is `test_a_store_that_is_not_there_stops_even_when_started_inside_a_bundle`, the last case of the list. The ticket asks that each new test fail on the script at HEAD. This one does not, so this run cannot show that it can fail. The next part runs it on a script on which it does fail.

```
$ cd /tmp/aiops-51-r1/before && bash sim/tools/host_checks.sh sim/tests/unit/pop/test_pop_upload.py -vv

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
All checks passed!
============================= test session starts ==============================
platform linux -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0 -- /usr/local/bin/python3.12
cachedir: .pytest_cache
rootdir: /w/sim
configfile: pyproject.toml
collecting ... collected 31 items

sim/tests/unit/pop/test_pop_upload.py::test_a_404_uploads_every_file_with_the_manifest_last PASSED [  3%]
sim/tests/unit/pop/test_pop_upload.py::test_a_rerun_skips_keys_that_hold_the_same_bytes PASSED [  6%]
sim/tests/unit/pop/test_pop_upload.py::test_a_key_with_other_bytes_stops_the_upload PASSED [  9%]
sim/tests/unit/pop/test_pop_upload.py::test_a_wrong_manifest_hash_stops_before_any_aws_call PASSED [ 12%]
sim/tests/unit/pop/test_pop_upload.py::test_a_bad_version_name_stops_before_any_aws_call[syn-2024-v01] PASSED [ 16%]
sim/tests/unit/pop/test_pop_upload.py::test_a_bad_version_name_stops_before_any_aws_call[syn-2024-v0] PASSED [ 19%]
sim/tests/unit/pop/test_pop_upload.py::test_a_bad_version_name_stops_before_any_aws_call[SYN-2024-v1] PASSED [ 22%]
sim/tests/unit/pop/test_pop_upload.py::test_a_bad_version_name_stops_before_any_aws_call[syn-24-v1] PASSED [ 25%]
sim/tests/unit/pop/test_pop_upload.py::test_a_bad_version_name_stops_before_any_aws_call[v1] PASSED [ 29%]
sim/tests/unit/pop/test_pop_upload.py::test_a_bundle_that_is_not_intact_stops_before_any_aws_call[<lambda>-checks.json does not match] PASSED [ 32%]
sim/tests/unit/pop/test_pop_upload.py::test_a_bundle_that_is_not_intact_stops_before_any_aws_call[<lambda>-inputs/settings.yaml does not match] PASSED [ 35%]
sim/tests/unit/pop/test_pop_upload.py::test_a_bundle_that_is_not_intact_stops_before_any_aws_call[<lambda>-stray.txt is in the bundle folder] PASSED [ 38%]
sim/tests/unit/pop/test_pop_upload.py::test_a_bundle_that_is_not_intact_stops_before_any_aws_call[<lambda>-persons.parquet, which is not in] PASSED [ 41%]
sim/tests/unit/pop/test_pop_upload.py::test_only_the_top_level_sha256_object_is_read PASSED [ 45%]
sim/tests/unit/pop/test_pop_upload.py::test_a_repinned_manifest_that_is_wrong_stops_before_any_aws_call[<lambda>-the manifest names another region] PASSED [ 48%]
sim/tests/unit/pop/test_pop_upload.py::test_a_repinned_manifest_that_is_wrong_stops_before_any_aws_call[<lambda>-the manifest names another version] PASSED [ 51%]
sim/tests/unit/pop/test_pop_upload.py::test_a_repinned_manifest_that_is_wrong_stops_before_any_aws_call[<lambda>-is not a plain relative path0] PASSED [ 54%]
sim/tests/unit/pop/test_pop_upload.py::test_a_repinned_manifest_that_is_wrong_stops_before_any_aws_call[<lambda>-is not a plain relative path1] PASSED [ 58%]
sim/tests/unit/pop/test_pop_upload.py::test_a_repinned_manifest_that_is_wrong_stops_before_any_aws_call[<lambda>-lists no files] PASSED [ 61%]
sim/tests/unit/pop/test_pop_upload.py::test_a_symlink_in_the_bundle_stops_before_any_aws_call PASSED [ 64%]
sim/tests/unit/pop/test_pop_upload.py::test_a_network_error_is_not_taken_as_absent PASSED [ 67%]
sim/tests/unit/pop/test_pop_upload.py::test_a_refused_conditional_put_stops_before_the_manifest PASSED [ 70%]
sim/tests/unit/pop/test_pop_upload.py::test_an_existing_version_stops_before_any_upload PASSED [ 74%]
sim/tests/unit/pop/test_pop_upload.py::test_a_403_is_not_taken_as_absent PASSED [ 77%]
sim/tests/unit/pop/test_pop_upload.py::test_header_says_agents_never_run_it PASSED [ 80%]
sim/tests/unit/pop/test_pop_upload.py::test_r1_an_exported_cdpath_cannot_swap_the_bundle FAILED [ 83%]
sim/tests/unit/pop/test_pop_upload.py::test_r2_a_symlinked_current_folder_cannot_swap_the_bundle FAILED [ 87%]
sim/tests/unit/pop/test_pop_upload.py::test_r3_a_dotdot_after_a_symlink_in_the_store_cannot_swap_the_bundle FAILED [ 90%]
sim/tests/unit/pop/test_pop_upload.py::test_the_skip_rule_compares_the_checked_bundles_bytes[bucket-holds-checked] FAILED [ 93%]
sim/tests/unit/pop/test_pop_upload.py::test_the_skip_rule_compares_the_checked_bundles_bytes[bucket-holds-decoy] FAILED [ 96%]
sim/tests/unit/pop/test_pop_upload.py::test_a_store_that_is_not_there_stops_even_when_started_inside_a_bundle PASSED [100%]

=================================== FAILURES ===================================
______________ test_r1_an_exported_cdpath_cannot_swap_the_bundle _______________

tmp_path = PosixPath('/tmp/pytest-of-root/pytest-0/test_r1_an_exported_cdpath_can0')
built = PosixPath('/tmp/pytest-of-root/pytest-0/built0/store')
decoy_built = PosixPath('/tmp/pytest-of-root/pytest-0/decoy0/store')

    def test_r1_an_exported_cdpath_cannot_swap_the_bundle(tmp_path, built, decoy_built):
>       _assert_the_checked_bundle_goes_up(tmp_path, _r1(tmp_path, built, decoy_built))

sim/tests/unit/pop/test_pop_upload.py:428:
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

tmp_path = PosixPath('/tmp/pytest-of-root/pytest-0/test_r1_an_exported_cdpath_can0')
route = (PosixPath('/tmp/pytest-of-root/pytest-0/test_r1_an_exported_cdpath_can0/work/store'), PosixPath('/tmp/pytest-of-root/...test-0/test_r1_an_exported_cdpath_can0/cdpath'}, 'check_route': <function _r1.<locals>.check_route at 0x7ac659c8eca0>})

    def _assert_the_checked_bundle_goes_up(tmp_path, route):
        checked_root, decoy_root, how = route
        checked, decoy = checked_root / PREFIX, decoy_root / PREFIX
        out, calls = run(tmp_path, checked_root, _sha(checked / "manifest.json"), **how)
        assert out.args[3] == how["store_arg"]  # the script got <store> as the route writes it, any `..` still in it
        # One assertion, so the story shows whichever part fails: the exit code, whose bytes each key got (every file,
        # the manifest too, with the checked bytes), the manifest last, and no line on stdout but the script's own
        # (under an exported CDPATH a plain cd prints the folder it went to).
        stray = [ln for ln in out.stdout.splitlines() if not ln.startswith("uploaded s3://")]
        got = (out.returncode, _went_up(tmp_path, checked, decoy), puts(calls)[-1:], stray)
        want = (0, _checked_up(checked, decoy), [f"{PREFIX}/manifest.json"], [])
>       assert got == want, _story(tmp_path, out, checked, decoy)
E       AssertionError: exit 0; whose bytes went up: {'inputs/population/synthland/syn-2024-v1/ATTRIBUTION.txt': 'both', 'inputs/population/synthland/syn-2024-v1/checks.json': 'decoy', 'inputs/population/synthland/syn-2024-v1/households.parquet': 'decoy', 'inputs/population/synthland/syn-2024-v1/inputs/settings.yaml': 'decoy', 'inputs/population/synthland/syn-2024-v1/inputs/sources.yaml': 'both', 'inputs/population/synthland/syn-2024-v1/lineage.json': 'both', 'inputs/population/synthland/syn-2024-v1/persons.parquet': 'decoy', 'inputs/population/synthland/syn-2024-v1/manifest.json': 'decoy'}
E         --- stdout
E         /tmp/pytest-of-root/pytest-0/test_r1_an_exported_cdpath_can0/cdpath/store/inputs/population/synthland/syn-2024-v1
E         uploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/population/synthland/syn-2024-v1/ATTRIBUTION.txt
E         uploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/population/synthland/syn-2024-v1/checks.json
E         uploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/population/synthland/syn-2024-v1/households.parquet
E         uploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/population/synthland/syn-2024-v1/inputs/settings.yaml
E         uploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/population/synthland/syn-2024-v1/inputs/sources.yaml
E         uploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/population/synthland/syn-2024-v1/lineage.json
E         uploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/population/synthland/syn-2024-v1/persons.parquet
E         uploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/population/synthland/syn-2024-v1/manifest.json (last)
E         --- stderr
E
E       assert (0, {'inputs/...syn-2024-v1']) == (0, {'inputs/...st.json'], [])
E
E         At index 1 diff: {'inputs/population/synthland/syn-2024-v1/ATTRIBUTION.txt': 'both', 'inputs/population/synthland/syn-2024-v1/checks.json': 'decoy', 'inputs/population/synthland/syn-2024-v1/households.parquet': 'decoy', 'inputs/population/synthland/syn-2024-v1/inputs/settings.yaml': 'decoy', 'inputs/population/synthland/syn-2024-v1/inputs/sources.yaml': 'both', 'inputs/population/synthland/syn-2024-v1/lineage.json': 'both', 'inputs/population/synthland/syn-2024-v1/persons.parquet': 'decoy', 'inputs/population/synthland/syn-2024-v1/manifest.json': 'decoy'} != {'inputs/po...
E
E         ...Full output truncated, use '-vv' to show

sim/tests/unit/pop/test_pop_upload.py:424: AssertionError
---------------------------- Captured stdout setup -----------------------------
{"event":"build_started","trips":false,"version":"syn-2024-v1","work":"/tmp/simkit-pop-syn-2024-v1-vyxzl50k"}
__________ test_r2_a_symlinked_current_folder_cannot_swap_the_bundle ___________

tmp_path = PosixPath('/tmp/pytest-of-root/pytest-0/test_r2_a_symlinked_current_fo0')
built = PosixPath('/tmp/pytest-of-root/pytest-0/built0/store')
decoy_built = PosixPath('/tmp/pytest-of-root/pytest-0/decoy0/store')

    def test_r2_a_symlinked_current_folder_cannot_swap_the_bundle(tmp_path, built, decoy_built):
>       _assert_the_checked_bundle_goes_up(tmp_path, _r2(tmp_path, built, decoy_built))

sim/tests/unit/pop/test_pop_upload.py:432:
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

tmp_path = PosixPath('/tmp/pytest-of-root/pytest-0/test_r2_a_symlinked_current_fo0')
route = (PosixPath('/tmp/pytest-of-root/pytest-0/test_r2_a_symlinked_current_fo0/phys/deep/store'), PosixPath('/tmp/pytest-of-...pytest-0/test_r2_a_symlinked_current_fo0/link'}, 'check_route': <function _r2.<locals>.check_route at 0x7ac659be77e0>})

    def _assert_the_checked_bundle_goes_up(tmp_path, route):
        checked_root, decoy_root, how = route
        checked, decoy = checked_root / PREFIX, decoy_root / PREFIX
        out, calls = run(tmp_path, checked_root, _sha(checked / "manifest.json"), **how)
        assert out.args[3] == how["store_arg"]  # the script got <store> as the route writes it, any `..` still in it
        # One assertion, so the story shows whichever part fails: the exit code, whose bytes each key got (every file,
        # the manifest too, with the checked bytes), the manifest last, and no line on stdout but the script's own
        # (under an exported CDPATH a plain cd prints the folder it went to).
        stray = [ln for ln in out.stdout.splitlines() if not ln.startswith("uploaded s3://")]
        got = (out.returncode, _went_up(tmp_path, checked, decoy), puts(calls)[-1:], stray)
        want = (0, _checked_up(checked, decoy), [f"{PREFIX}/manifest.json"], [])
>       assert got == want, _story(tmp_path, out, checked, decoy)
E       AssertionError: exit 0; whose bytes went up: {'inputs/population/synthland/syn-2024-v1/ATTRIBUTION.txt': 'both', 'inputs/population/synthland/syn-2024-v1/checks.json': 'decoy', 'inputs/population/synthland/syn-2024-v1/households.parquet': 'decoy', 'inputs/population/synthland/syn-2024-v1/inputs/settings.yaml': 'decoy', 'inputs/population/synthland/syn-2024-v1/inputs/sources.yaml': 'both', 'inputs/population/synthland/syn-2024-v1/lineage.json': 'both', 'inputs/population/synthland/syn-2024-v1/persons.parquet': 'decoy', 'inputs/population/synthland/syn-2024-v1/manifest.json': 'decoy'}
E         --- stdout
E         uploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/population/synthland/syn-2024-v1/ATTRIBUTION.txt
E         uploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/population/synthland/syn-2024-v1/checks.json
E         uploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/population/synthland/syn-2024-v1/households.parquet
E         uploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/population/synthland/syn-2024-v1/inputs/settings.yaml
E         uploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/population/synthland/syn-2024-v1/inputs/sources.yaml
E         uploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/population/synthland/syn-2024-v1/lineage.json
E         uploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/population/synthland/syn-2024-v1/persons.parquet
E         uploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/population/synthland/syn-2024-v1/manifest.json (last)
E         --- stderr
E
E       assert (0, {'inputs/...st.json'], []) == (0, {'inputs/...st.json'], [])
E
E         At index 1 diff: {'inputs/population/synthland/syn-2024-v1/ATTRIBUTION.txt': 'both', 'inputs/population/synthland/syn-2024-v1/checks.json': 'decoy', 'inputs/population/synthland/syn-2024-v1/households.parquet': 'decoy', 'inputs/population/synthland/syn-2024-v1/inputs/settings.yaml': 'decoy', 'inputs/population/synthland/syn-2024-v1/inputs/sources.yaml': 'both', 'inputs/population/synthland/syn-2024-v1/lineage.json': 'both', 'inputs/population/synthland/syn-2024-v1/persons.parquet': 'decoy', 'inputs/population/synthland/syn-2024-v1/manifest.json': 'decoy'} != {'inputs/po...
E
E         ...Full output truncated, use '-vv' to show

sim/tests/unit/pop/test_pop_upload.py:424: AssertionError
_____ test_r3_a_dotdot_after_a_symlink_in_the_store_cannot_swap_the_bundle _____

tmp_path = PosixPath('/tmp/pytest-of-root/pytest-0/test_r3_a_dotdot_after_a_symli0')
built = PosixPath('/tmp/pytest-of-root/pytest-0/built0/store')
decoy_built = PosixPath('/tmp/pytest-of-root/pytest-0/decoy0/store')

    def test_r3_a_dotdot_after_a_symlink_in_the_store_cannot_swap_the_bundle(tmp_path, built, decoy_built):
>       _assert_the_checked_bundle_goes_up(tmp_path, _r3(tmp_path, built, decoy_built))

sim/tests/unit/pop/test_pop_upload.py:436:
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

tmp_path = PosixPath('/tmp/pytest-of-root/pytest-0/test_r3_a_dotdot_after_a_symli0')
route = (PosixPath('/tmp/pytest-of-root/pytest-0/test_r3_a_dotdot_after_a_symli0/elsewhere/store'), PosixPath('/tmp/pytest-of-...pytest-0/test_r3_a_dotdot_after_a_symli0/work'), 'check_route': <function _r3.<locals>.check_route at 0x7ac659be7b00>})

    def _assert_the_checked_bundle_goes_up(tmp_path, route):
        checked_root, decoy_root, how = route
        checked, decoy = checked_root / PREFIX, decoy_root / PREFIX
        out, calls = run(tmp_path, checked_root, _sha(checked / "manifest.json"), **how)
        assert out.args[3] == how["store_arg"]  # the script got <store> as the route writes it, any `..` still in it
        # One assertion, so the story shows whichever part fails: the exit code, whose bytes each key got (every file,
        # the manifest too, with the checked bytes), the manifest last, and no line on stdout but the script's own
        # (under an exported CDPATH a plain cd prints the folder it went to).
        stray = [ln for ln in out.stdout.splitlines() if not ln.startswith("uploaded s3://")]
        got = (out.returncode, _went_up(tmp_path, checked, decoy), puts(calls)[-1:], stray)
        want = (0, _checked_up(checked, decoy), [f"{PREFIX}/manifest.json"], [])
>       assert got == want, _story(tmp_path, out, checked, decoy)
E       AssertionError: exit 0; whose bytes went up: {'inputs/population/synthland/syn-2024-v1/ATTRIBUTION.txt': 'both', 'inputs/population/synthland/syn-2024-v1/checks.json': 'decoy', 'inputs/population/synthland/syn-2024-v1/households.parquet': 'decoy', 'inputs/population/synthland/syn-2024-v1/inputs/settings.yaml': 'decoy', 'inputs/population/synthland/syn-2024-v1/inputs/sources.yaml': 'both', 'inputs/population/synthland/syn-2024-v1/lineage.json': 'both', 'inputs/population/synthland/syn-2024-v1/persons.parquet': 'decoy', 'inputs/population/synthland/syn-2024-v1/manifest.json': 'decoy'}
E         --- stdout
E         uploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/population/synthland/syn-2024-v1/ATTRIBUTION.txt
E         uploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/population/synthland/syn-2024-v1/checks.json
E         uploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/population/synthland/syn-2024-v1/households.parquet
E         uploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/population/synthland/syn-2024-v1/inputs/settings.yaml
E         uploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/population/synthland/syn-2024-v1/inputs/sources.yaml
E         uploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/population/synthland/syn-2024-v1/lineage.json
E         uploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/population/synthland/syn-2024-v1/persons.parquet
E         uploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/population/synthland/syn-2024-v1/manifest.json (last)
E         --- stderr
E
E       assert (0, {'inputs/...st.json'], []) == (0, {'inputs/...st.json'], [])
E
E         At index 1 diff: {'inputs/population/synthland/syn-2024-v1/ATTRIBUTION.txt': 'both', 'inputs/population/synthland/syn-2024-v1/checks.json': 'decoy', 'inputs/population/synthland/syn-2024-v1/households.parquet': 'decoy', 'inputs/population/synthland/syn-2024-v1/inputs/settings.yaml': 'decoy', 'inputs/population/synthland/syn-2024-v1/inputs/sources.yaml': 'both', 'inputs/population/synthland/syn-2024-v1/lineage.json': 'both', 'inputs/population/synthland/syn-2024-v1/persons.parquet': 'decoy', 'inputs/population/synthland/syn-2024-v1/manifest.json': 'decoy'} != {'inputs/po...
E
E         ...Full output truncated, use '-vv' to show

sim/tests/unit/pop/test_pop_upload.py:424: AssertionError
_ test_the_skip_rule_compares_the_checked_bundles_bytes[bucket-holds-checked] __

tmp_path = PosixPath('/tmp/pytest-of-root/pytest-0/test_the_skip_rule_compares_th0')
built = PosixPath('/tmp/pytest-of-root/pytest-0/built0/store')
decoy_built = PosixPath('/tmp/pytest-of-root/pytest-0/decoy0/store')
holder = 'checked'

    @pytest.mark.parametrize("holder", ["checked", "decoy"], ids=["bucket-holds-checked", "bucket-holds-decoy"])
    def test_the_skip_rule_compares_the_checked_bundles_bytes(tmp_path, built, decoy_built, holder):
        # On R3, which needs no special environment. The bucket answers every data key's ETag from one of the two
        # bundles; the MD5 the script sets against it must be the checked file's, whichever bundle the bucket holds.
        checked_root, decoy_root, how = _r3(tmp_path, built, decoy_built)
        checked, decoy = checked_root / PREFIX, decoy_root / PREFIX
        out, calls = run(tmp_path, checked_root if holder == "checked" else decoy_root, _sha(checked / "manifest.json"),
                         data_head="same", **how)
        assert out.args[3] == how["store_arg"]  # <store> as R3 writes it, the `..` still in its text
        story = _story(tmp_path, out, checked, decoy)
        skipped, up = out.stdout.count("already there, same bytes"), _went_up(tmp_path, checked, decoy)
        if holder == "checked":
            # Every data key is there with the checked bytes: all are skipped, and only the checked manifest goes up.
            want = (0, len(listed(checked)), {f"{PREFIX}/manifest.json": "checked"}, [f"{PREFIX}/manifest.json"])
>           assert (out.returncode, skipped, up, puts(calls)) == want, story
E           AssertionError: exit 1; whose bytes went up: {}
E             --- stdout
E             already there, same bytes: s3://sumo-sim-123456789012-ap-southeast-5/inputs/population/synthland/syn-2024-v1/ATTRIBUTION.txt
E             --- stderr
E             refusing: s3://sumo-sim-123456789012-ap-southeast-5/inputs/population/synthland/syn-2024-v1/checks.json already holds other bytes
E
E           assert (1, 1, {}, []) == (0, 7, {'inpu...nifest.json'])
E
E             At index 0 diff: 1 != 0
E
E             Full diff: (-: missing in left side, +: extra in left side)
E               (
E             -     0,
E             ?     ^...
E
E             ...Full output truncated, use '-vv' to show

sim/tests/unit/pop/test_pop_upload.py:453: AssertionError
__ test_the_skip_rule_compares_the_checked_bundles_bytes[bucket-holds-decoy] ___

tmp_path = PosixPath('/tmp/pytest-of-root/pytest-0/test_the_skip_rule_compares_th1')
built = PosixPath('/tmp/pytest-of-root/pytest-0/built0/store')
decoy_built = PosixPath('/tmp/pytest-of-root/pytest-0/decoy0/store')
holder = 'decoy'

    @pytest.mark.parametrize("holder", ["checked", "decoy"], ids=["bucket-holds-checked", "bucket-holds-decoy"])
    def test_the_skip_rule_compares_the_checked_bundles_bytes(tmp_path, built, decoy_built, holder):
        # On R3, which needs no special environment. The bucket answers every data key's ETag from one of the two
        # bundles; the MD5 the script sets against it must be the checked file's, whichever bundle the bucket holds.
        checked_root, decoy_root, how = _r3(tmp_path, built, decoy_built)
        checked, decoy = checked_root / PREFIX, decoy_root / PREFIX
        out, calls = run(tmp_path, checked_root if holder == "checked" else decoy_root, _sha(checked / "manifest.json"),
                         data_head="same", **how)
        assert out.args[3] == how["store_arg"]  # <store> as R3 writes it, the `..` still in its text
        story = _story(tmp_path, out, checked, decoy)
        skipped, up = out.stdout.count("already there, same bytes"), _went_up(tmp_path, checked, decoy)
        if holder == "checked":
            # Every data key is there with the checked bytes: all are skipped, and only the checked manifest goes up.
            want = (0, len(listed(checked)), {f"{PREFIX}/manifest.json": "checked"}, [f"{PREFIX}/manifest.json"])
            assert (out.returncode, skipped, up, puts(calls)) == want, story
        else:
            # The mirror: the bucket holds the decoy's bytes, so the first key that differs (in the script's order,
            # LC_ALL=C sort, which sorted() gives for these ASCII names) stops the script, and nothing is put.
            first = next(rel for rel in listed(checked) if _sha(checked / rel) != _sha(decoy / rel))
>           assert out.returncode == 1 and f"/{PREFIX}/{first} already holds other bytes" in out.stderr, story
E           AssertionError: exit 0; whose bytes went up: {'inputs/population/synthland/syn-2024-v1/manifest.json': 'decoy'}
E             --- stdout
E             already there, same bytes: s3://sumo-sim-123456789012-ap-southeast-5/inputs/population/synthland/syn-2024-v1/ATTRIBUTION.txt
E             already there, same bytes: s3://sumo-sim-123456789012-ap-southeast-5/inputs/population/synthland/syn-2024-v1/checks.json
E             already there, same bytes: s3://sumo-sim-123456789012-ap-southeast-5/inputs/population/synthland/syn-2024-v1/households.parquet
E             already there, same bytes: s3://sumo-sim-123456789012-ap-southeast-5/inputs/population/synthland/syn-2024-v1/inputs/settings.yaml
E             already there, same bytes: s3://sumo-sim-123456789012-ap-southeast-5/inputs/population/synthland/syn-2024-v1/inputs/sources.yaml
E             already there, same bytes: s3://sumo-sim-123456789012-ap-southeast-5/inputs/population/synthland/syn-2024-v1/lineage.json
E             already there, same bytes: s3://sumo-sim-123456789012-ap-southeast-5/inputs/population/synthland/syn-2024-v1/persons.parquet
E             uploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/population/synthland/syn-2024-v1/manifest.json (last)
E             --- stderr
E
E           assert (0 == 1)
E            +  where 0 = CompletedProcess(args=['bash', '/w/sim/tools/upload_population.sh', 'dev', '/tmp/pytest-of-root/pytest-0/test_the_skip_rule_compares_th1/data/current/../store', 'synthland', 'syn-2024-v1', 'fe690ecb39e8face2e3c4ebdec940fdbd672e96c7f57bc52cfdc896049ff01b9'], returncode=0, stdout='already there, same bytes: s3://sumo-sim-123456789012-ap-southeast-5/inputs/population/synthland/syn-2024-v1/ATTRIBUTION.txt\nalready there, same bytes: s3://sumo-sim-123456789012-ap-southeast-5/inputs/population/synthland/syn-2024-v1/checks.json\nalready there, same bytes: s3://sumo-sim-123456789012-ap-southeast-5/inputs/population/synthland/syn-2024-v1/households.parquet\nalready there, same bytes: s3://sumo-sim-123456789012-ap-southeast-5/inputs/population/synthland/syn-2024-v1/inputs/settings.yaml\nalready there, same bytes: s3://sumo-sim-123456789012-ap-southeast-5/inputs/population/synthland/syn-2024-v1/inputs/sources.yaml\nalready there, same bytes: s3://sumo-sim-123456789012-ap-southeast-5/inputs/population/synthland/syn-2024-v1/lineage.json\nalready there, same bytes: s3://sumo-sim-123456789012-ap-southeast-5/inputs/population/synthland/syn-2024-v1/persons.parquet\nuploaded s3://sumo-sim-123456789012-ap-southeast-5/inputs/population/synthland/syn-2024-v1/manifest.json (last)\n', stderr='').returncode

sim/tests/unit/pop/test_pop_upload.py:458: AssertionError
=========================== short test summary info ============================
FAILED sim/tests/unit/pop/test_pop_upload.py::test_r1_an_exported_cdpath_cannot_swap_the_bundle
FAILED sim/tests/unit/pop/test_pop_upload.py::test_r2_a_symlinked_current_folder_cannot_swap_the_bundle
FAILED sim/tests/unit/pop/test_pop_upload.py::test_r3_a_dotdot_after_a_symlink_in_the_store_cannot_swap_the_bundle
FAILED sim/tests/unit/pop/test_pop_upload.py::test_the_skip_rule_compares_the_checked_bundles_bytes[bucket-holds-checked]
FAILED sim/tests/unit/pop/test_pop_upload.py::test_the_skip_rule_compares_the_checked_bundles_bytes[bucket-holds-decoy]
========================= 5 failed, 26 passed in 2.03s =========================
[exit 1]
```

### The sixth case on a script without the refusal

The sixth case passes on HEAD's script, as the run above shows. It is in the suite to guard the refusal at the end of line 49 of the script as it ends: with that refusal gone, a script whose `cd` failed would go on and read the folder it was started in. So the case is run here on a mutant: the script as it ends, with ` || die "$dir/manifest.json not found"` taken off line 49. `diff` exits 1 because the two files differ, and it shows that one line. The mutant is not part of the repository.

```
$ diff sim/tools/upload_population.sh /tmp/aiops-51-r1/controls/upload_population.mutant.sh
49c49
< CDPATH= cd -P "$dir" 2>/dev/null && [ -f manifest.json ] || die "$dir/manifest.json not found"
---
> CDPATH= cd -P "$dir" 2>/dev/null && [ -f manifest.json ]
[exit 1]
```

A tree for the mutant, `/tmp/aiops-51-r1/c3-mutant/`. The archive of HEAD's files is unpacked into it. Then the worktree's test file is copied over the tree's, and the mutant is copied into the script's place.

```
$ tar -xf /tmp/aiops-51-r1/head-tree.tar -C /tmp/aiops-51-r1/c3-mutant
[exit 0]
```

```
$ cp sim/tests/unit/pop/test_pop_upload.py /tmp/aiops-51-r1/c3-mutant/sim/tests/unit/pop/test_pop_upload.py
[exit 0]
```

```
$ cp /tmp/aiops-51-r1/controls/upload_population.mutant.sh /tmp/aiops-51-r1/c3-mutant/sim/tools/upload_population.sh
[exit 0]
```

`tar --compare` exits 1 and names only those two files. So every other tracked file of the tree has HEAD's bytes. The hashes: the tree's script is the mutant, and the tree's test file is the worktree's.

```
$ tar --compare --file=/tmp/aiops-51-r1/head-tree.tar -C /tmp/aiops-51-r1/c3-mutant
sim/tests/unit/pop/test_pop_upload.py: Mod time differs
sim/tests/unit/pop/test_pop_upload.py: Size differs
sim/tools/upload_population.sh: Mod time differs
sim/tools/upload_population.sh: Size differs
[exit 1]
```

```
$ sha256sum /tmp/aiops-51-r1/controls/upload_population.mutant.sh /tmp/aiops-51-r1/c3-mutant/sim/tools/upload_population.sh sim/tests/unit/pop/test_pop_upload.py /tmp/aiops-51-r1/c3-mutant/sim/tests/unit/pop/test_pop_upload.py
fd762393f61dc064e8329d4a6a6f9528eccdce910aadcb99e9cf540163a91ad3  /tmp/aiops-51-r1/controls/upload_population.mutant.sh
fd762393f61dc064e8329d4a6a6f9528eccdce910aadcb99e9cf540163a91ad3  /tmp/aiops-51-r1/c3-mutant/sim/tools/upload_population.sh
807692d013792ce6d4421111383e822a711d0c4a2eeb7216dbf06aff6d4dd901  sim/tests/unit/pop/test_pop_upload.py
807692d013792ce6d4421111383e822a711d0c4a2eeb7216dbf06aff6d4dd901  /tmp/aiops-51-r1/c3-mutant/sim/tests/unit/pop/test_pop_upload.py
[exit 0]
```

The run. 31 cases are collected. Exit 1, `1 failed, 30 passed`. The one that fails is the sixth case. Its message shows what the mutant did: it exits 0 and puts the eight keys of the bundle it was started in, the manifest last, with nothing on stderr. So stderr does not end with the refusal, and the assertion that fails begins `assert (0, False,` and ends `== (1, True, [], {})`. The other 30 cases pass on the mutant. That they must is read from the test file and the script, not measured: none of them brings the script to line 49 with a folder that is not there. The five bad-version cases name a folder that is not there, but they stop at the version's form (lines 37 and 38), before line 49. `test_header_says_agents_never_run_it` does not run the script, and every other case gives the script a bundle folder that exists.

```
$ cd /tmp/aiops-51-r1/c3-mutant && bash sim/tools/host_checks.sh sim/tests/unit/pop/test_pop_upload.py -vv

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
All checks passed!
============================= test session starts ==============================
platform linux -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0 -- /usr/local/bin/python3.12
cachedir: .pytest_cache
rootdir: /w/sim
configfile: pyproject.toml
collecting ... collected 31 items

sim/tests/unit/pop/test_pop_upload.py::test_a_404_uploads_every_file_with_the_manifest_last PASSED [  3%]
sim/tests/unit/pop/test_pop_upload.py::test_a_rerun_skips_keys_that_hold_the_same_bytes PASSED [  6%]
sim/tests/unit/pop/test_pop_upload.py::test_a_key_with_other_bytes_stops_the_upload PASSED [  9%]
sim/tests/unit/pop/test_pop_upload.py::test_a_wrong_manifest_hash_stops_before_any_aws_call PASSED [ 12%]
sim/tests/unit/pop/test_pop_upload.py::test_a_bad_version_name_stops_before_any_aws_call[syn-2024-v01] PASSED [ 16%]
sim/tests/unit/pop/test_pop_upload.py::test_a_bad_version_name_stops_before_any_aws_call[syn-2024-v0] PASSED [ 19%]
sim/tests/unit/pop/test_pop_upload.py::test_a_bad_version_name_stops_before_any_aws_call[SYN-2024-v1] PASSED [ 22%]
sim/tests/unit/pop/test_pop_upload.py::test_a_bad_version_name_stops_before_any_aws_call[syn-24-v1] PASSED [ 25%]
sim/tests/unit/pop/test_pop_upload.py::test_a_bad_version_name_stops_before_any_aws_call[v1] PASSED [ 29%]
sim/tests/unit/pop/test_pop_upload.py::test_a_bundle_that_is_not_intact_stops_before_any_aws_call[<lambda>-checks.json does not match] PASSED [ 32%]
sim/tests/unit/pop/test_pop_upload.py::test_a_bundle_that_is_not_intact_stops_before_any_aws_call[<lambda>-inputs/settings.yaml does not match] PASSED [ 35%]
sim/tests/unit/pop/test_pop_upload.py::test_a_bundle_that_is_not_intact_stops_before_any_aws_call[<lambda>-stray.txt is in the bundle folder] PASSED [ 38%]
sim/tests/unit/pop/test_pop_upload.py::test_a_bundle_that_is_not_intact_stops_before_any_aws_call[<lambda>-persons.parquet, which is not in] PASSED [ 41%]
sim/tests/unit/pop/test_pop_upload.py::test_only_the_top_level_sha256_object_is_read PASSED [ 45%]
sim/tests/unit/pop/test_pop_upload.py::test_a_repinned_manifest_that_is_wrong_stops_before_any_aws_call[<lambda>-the manifest names another region] PASSED [ 48%]
sim/tests/unit/pop/test_pop_upload.py::test_a_repinned_manifest_that_is_wrong_stops_before_any_aws_call[<lambda>-the manifest names another version] PASSED [ 51%]
sim/tests/unit/pop/test_pop_upload.py::test_a_repinned_manifest_that_is_wrong_stops_before_any_aws_call[<lambda>-is not a plain relative path0] PASSED [ 54%]
sim/tests/unit/pop/test_pop_upload.py::test_a_repinned_manifest_that_is_wrong_stops_before_any_aws_call[<lambda>-is not a plain relative path1] PASSED [ 58%]
sim/tests/unit/pop/test_pop_upload.py::test_a_repinned_manifest_that_is_wrong_stops_before_any_aws_call[<lambda>-lists no files] PASSED [ 61%]
sim/tests/unit/pop/test_pop_upload.py::test_a_symlink_in_the_bundle_stops_before_any_aws_call PASSED [ 64%]
sim/tests/unit/pop/test_pop_upload.py::test_a_network_error_is_not_taken_as_absent PASSED [ 67%]
sim/tests/unit/pop/test_pop_upload.py::test_a_refused_conditional_put_stops_before_the_manifest PASSED [ 70%]
sim/tests/unit/pop/test_pop_upload.py::test_an_existing_version_stops_before_any_upload PASSED [ 74%]
sim/tests/unit/pop/test_pop_upload.py::test_a_403_is_not_taken_as_absent PASSED [ 77%]
sim/tests/unit/pop/test_pop_upload.py::test_header_says_agents_never_run_it PASSED [ 80%]
sim/tests/unit/pop/test_pop_upload.py::test_r1_an_exported_cdpath_cannot_swap_the_bundle PASSED [ 83%]
sim/tests/unit/pop/test_pop_upload.py::test_r2_a_symlinked_current_folder_cannot_swap_the_bundle PASSED [ 87%]
sim/tests/unit/pop/test_pop_upload.py::test_r3_a_dotdot_after_a_symlink_in_the_store_cannot_swap_the_bundle PASSED [ 90%]
sim/tests/unit/pop/test_pop_upload.py::test_the_skip_rule_compares_the_checked_bundles_bytes[bucket-holds-checked] PASSED [ 93%]
sim/tests/unit/pop/test_pop_upload.py::test_the_skip_rule_compares_the_checked_bundles_bytes[bucket-holds-decoy] PASSED [ 96%]
sim/tests/unit/pop/test_pop_upload.py::test_a_store_that_is_not_there_stops_even_when_started_inside_a_bundle FAILED [100%]

=================================== FAILURES ===================================
____ test_a_store_that_is_not_there_stops_even_when_started_inside_a_bundle ____

tmp_path = PosixPath('/tmp/pytest-of-root/pytest-0/test_a_store_that_is_not_there0')
store = (PosixPath('/tmp/pytest-of-root/pytest-0/test_a_store_that_is_not_there0/store'), PosixPath('/tmp/pytest-of-root/pytest-0/test_a_store_that_is_not_there0/store/inputs/population/synthland/syn-2024-v1'))

    def test_a_store_that_is_not_there_stops_even_when_started_inside_a_bundle(tmp_path, store):
        root, d = store
        store_arg = "no-such-store"
        # The trap is armed: the name is not there, and the current folder is a whole bundle with its own manifest.
        assert not os.path.lexists(d / store_arg) and (d / "manifest.json").is_file()
        assert _files(d) == sorted([*listed(d), "manifest.json"])
        man = json.loads((d / "manifest.json").read_text(encoding="utf-8"))
        assert man["sha256"] == {rel: _sha(d / rel) for rel in listed(d)}  # each listed file has its listed hash
        out, calls = run(tmp_path, root, _sha(d / "manifest.json"), store_arg=store_arg, cwd=d)
        assert out.args[3] == store_arg  # <store> went in as the relative name
        refusal = f"refusing: {store_arg}/{PREFIX}/manifest.json not found\n"
        got = (out.returncode, out.stderr.endswith(refusal), calls, _bodies(tmp_path))
>       assert got == (1, True, [], {}), f"exit {out.returncode}; keys put: {puts(calls)}\n--- stderr\n{out.stderr}"
E       AssertionError: exit 0; keys put: ['inputs/population/synthland/syn-2024-v1/ATTRIBUTION.txt', 'inputs/population/synthland/syn-2024-v1/checks.json', 'inputs/population/synthland/syn-2024-v1/households.parquet', 'inputs/population/synthland/syn-2024-v1/inputs/settings.yaml', 'inputs/population/synthland/syn-2024-v1/inputs/sources.yaml', 'inputs/population/synthland/syn-2024-v1/lineage.json', 'inputs/population/synthland/syn-2024-v1/persons.parquet', 'inputs/population/synthland/syn-2024-v1/manifest.json']
E         --- stderr
E
E       assert (0, False, ['...0441d'], ...}) == (1, True, [], {})
E
E         At index 0 diff: 0 != 1
E
E         Full diff: (-: missing in left side, +: extra in left side)
E           (
E         -     1,
E         ?     ^...
E
E         ...Full output truncated, use '-vv' to show

sim/tests/unit/pop/test_pop_upload.py:482: AssertionError
=========================== short test summary info ============================
FAILED sim/tests/unit/pop/test_pop_upload.py::test_a_store_that_is_not_there_stops_even_when_started_inside_a_bundle
========================= 1 failed, 30 passed in 2.10s =========================
[exit 1]
```

### Controls: what did not move

The control file is not part of the repository. It lies under `/tmp/aiops-51-r1/controls/` and was copied into two scratch trees only. Every case of it passes on both scripts. The ticket's rule is that each new test fails on HEAD's script, so these are not tests of the ticket. They put runs behind "what the script accepts and refuses otherwise stays". Each case prints a story: the SHA-256 of the script that ran, the exit code, the number of calls the stub saw, the keys put, and stderr. `-rP` shows it for a case that passes. Control C3 has the same setup as the suite's sixth case. The file, whole (194 lines):

```python
"""Controls for ticket #51 (upload_population.sh must check and upload one resolved folder).

Evidence scaffolding, not part of the repository. The ticket changes how the script reaches the bundle folder, and
says that what the script accepts and refuses otherwise stays as it was. These cases put runs behind that: the file
is run once against the script as it was before the fix and once against the fixed script, and every case passes on
both. Each case prints one story of what the script did (the SHA-256 of the script that ran, the exit code, the calls
the stub saw, the keys put, and stderr in full), so the two captures can be read side by side. A case asserts only
what holds on both scripts. Where the two differ only in the words on stderr (C6), the story shows the words and the
case does not assert them.

How it is run: copied beside test_pop_upload.py (sim/tests/unit/pop/) in a scratch copy of the repository's tree, then
`bash sim/tools/host_checks.sh sim/tests/unit/pop/test_controls_51.py -vv -rP` from that tree's root.

Every run of the script goes through test_pop_upload.run, with its seal as it is: the stub `aws` first on PATH, every
AWS_* variable removed, the AWS config and credentials files pointed at an empty file, AWS_EC2_METADATA_DISABLED=true
and HOME a temporary folder. Nothing here reaches AWS, and no case is skipped.
"""

import json
import shutil

import pytest
import test_pop_upload as up

# The two fixtures of test_pop_upload that the cases use, registered here under their own names.
built = up.built
store = up.store

MANIFEST_KEY = f"{up.PREFIX}/manifest.json"


def _story(label: str, out, calls) -> None:
    """Print what the script did. Called before the case's assertions, so it shows whether the case passes or not."""
    print(f"[{label}]")
    print(f"script sha256: {up._sha(up.SCRIPT)}")
    print(f"exit code: {out.returncode}")
    print(f"calls the stub saw: {len(calls)}")
    print(f"keys put: {up.puts(calls)}")
    print("--- stderr begins")
    print(out.stderr, end="" if out.stderr.endswith("\n") or not out.stderr else "\n(no newline at its end)\n")
    print("--- stderr ends")


def _assert_intact(d) -> None:
    """The folder is a whole bundle of this region and version: a script that read it would find nothing to refuse."""
    man = json.loads((d / "manifest.json").read_text(encoding="utf-8"))
    assert (man["region"], man["version"]) == ("synthland", up.VERSION)
    assert man["sha256"] == {rel: up._sha(d / rel) for rel in up.listed(d)} and len(man["sha256"]) >= 2
    assert sorted(p.relative_to(d).as_posix() for p in d.rglob("*") if not p.is_dir()) == sorted(
        [*man["sha256"], "manifest.json"])


def _assert_the_whole_bundle_went_up(tmp_path, out, calls, bundle) -> None:
    """Exit 0; every listed file and the manifest put, each once, each with the bundle's bytes; the manifest last."""
    names = [*up.listed(bundle), "manifest.json"]
    keys = up.puts(calls)
    assert out.returncode == 0
    assert "inputs/settings.yaml" in names  # a file in a sub-folder is among them
    assert sorted(keys) == sorted(f"{up.PREFIX}/{rel}" for rel in names)
    assert keys[-1] == MANIFEST_KEY
    assert up._bodies(tmp_path) == {f"{up.PREFIX}/{rel}": [up._sha(bundle / rel)] for rel in names}


def _assert_refused_before_any_call(tmp_path, out, calls) -> None:
    """Exit 1, and the stub was never called: nothing asked of AWS, nothing put."""
    assert out.returncode == 1
    assert calls == []
    assert up._bodies(tmp_path) == {}


# C1: the store exists, the version's folder does not. The script names the manifest it did not find and stops.
def test_ctl_c1_a_folder_that_is_not_there(tmp_path, store):
    root, d = store
    version = "syn-2024-v2"
    assert root.is_dir() and not (root / "inputs" / "population" / "synthland" / version).exists()
    out, calls = up.run(tmp_path, root, up._sha(d / "manifest.json"), version=version)
    _story("C1, a folder that is not there", out, calls)
    _assert_refused_before_any_call(tmp_path, out, calls)
    assert out.stderr == f"refusing: {root}/inputs/population/synthland/{version}/manifest.json not found\n"


# C2: the bundle folder is there, its manifest.json is not. The same refusal, naming the folder as it was given.
def test_ctl_c2_a_folder_with_no_manifest(tmp_path, store):
    root, d = store
    sha = up._sha(d / "manifest.json")
    (d / "manifest.json").unlink()
    assert d.is_dir() and not (d / "manifest.json").exists()
    out, calls = up.run(tmp_path, root, sha)
    _story("C2, a folder with no manifest", out, calls)
    _assert_refused_before_any_call(tmp_path, out, calls)
    assert out.stderr == f"refusing: {d}/manifest.json not found\n"


# C3: the script's current folder is itself a whole bundle with the manifest hash given, and <store> is a relative
# name that does not exist under it. A script that went on after a failed cd would find that bundle and upload it.
def test_ctl_c3_a_failed_cd_cannot_leave_the_script_reading_the_folder_it_was_started_in(tmp_path, store):
    root, d = store
    store_arg = "no-such-store"
    assert not (d / store_arg).exists() and not (d / store_arg).is_symlink()
    # The trap is armed: the current folder holds a manifest.json, the hash given is that file's, and the bundle
    # around it is whole.
    assert (d / "manifest.json").is_file()
    sha = up._sha(d / "manifest.json")
    _assert_intact(d)
    out, calls = up.run(tmp_path, root, sha, store_arg=store_arg, cwd=d)
    _story("C3, a failed cd cannot leave the script reading the folder it was started in", out, calls)
    assert out.args[3] == store_arg  # the script got <store> as the relative name
    _assert_refused_before_any_call(tmp_path, out, calls)
    assert out.stderr == f"refusing: {store_arg}/{up.PREFIX}/manifest.json not found\n"


# C4: the bundle folder is a symlink to the real folder. The script follows it and uploads the bundle.
def test_ctl_c4_a_bundle_folder_that_is_a_symlink_to_the_real_folder(tmp_path, store):
    root, d = store
    real = tmp_path / "moved" / "bundle"
    real.parent.mkdir()
    d.rename(real)
    d.symlink_to(real, target_is_directory=True)
    assert d.is_symlink() and real.is_dir() and not real.is_symlink()
    _assert_intact(real)
    out, calls = up.run(tmp_path, root, up._sha(real / "manifest.json"))
    _story("C4, a bundle folder that is itself a symlink to the real folder", out, calls)
    _assert_the_whole_bundle_went_up(tmp_path, out, calls, real)


# C5: <store> is a symlink to the real store. The script follows it and uploads the bundle.
def test_ctl_c5_a_store_that_is_a_symlink_to_the_real_store(tmp_path, store):
    root, d = store
    link = tmp_path / "store-link"
    link.symlink_to(root, target_is_directory=True)
    assert link.is_symlink() and root.is_dir() and not root.is_symlink()
    _assert_intact(d)
    out, calls = up.run(tmp_path, root, up._sha(d / "manifest.json"), store_arg=str(link))
    _story("C5, a <store> that is itself a symlink to the real store", out, calls)
    assert out.args[3] == str(link)  # the script got the symlink as <store>
    _assert_the_whole_bundle_went_up(tmp_path, out, calls, d)


# C6: <store> starts with `-`. The current folder holds a whole store under that very name, so a script that got
# past the dash would upload it. Both scripts refuse, in different words, so the words are printed and not asserted.
# `-s` is the case that must be there. The others are extra: -P is a real option of cd, and -- and - are special words.
@pytest.mark.parametrize("name", ["-s", "-P", "--", "-"], ids=["dash-s", "dash-P", "dashdash", "dash"])
def test_ctl_c6_a_store_that_starts_with_a_dash(tmp_path, built, name):
    work = tmp_path / "work"
    work.mkdir()
    shutil.copytree(built, work / name)
    # The trap is armed: from the current folder, <name>/<PREFIX>/manifest.json is a file, the hash given is that
    # file's, and the bundle around it is whole.
    manifest = work / f"{name}/{up.PREFIX}/manifest.json"
    assert manifest.is_file()
    sha = up._sha(manifest)
    _assert_intact(manifest.parent)
    out, calls = up.run(tmp_path, work / name, sha, store_arg=name, cwd=work)
    _story(f"C6, a <store> that starts with a dash: {name}", out, calls)
    assert out.args[3] == name  # the script got the dash name as <store>
    _assert_refused_before_any_call(tmp_path, out, calls)


def _add_a_listed_file_that_starts_with_a_dash(d) -> str:
    """Add -x.txt to the bundle and to the manifest's sha256 object; return the manifest's new SHA-256."""
    extra = d / "-x.txt"
    extra.write_text("a listed file whose name starts with a dash\n", encoding="utf-8")
    sha = up._repin(d, lambda m: m["sha256"].update({"-x.txt": up._sha(extra)}))
    assert "-x.txt" in up.listed(d)
    _assert_intact(d)
    return sha


# C7: a listed file whose name starts with `-`. Under the stub, the script uploads it with the rest of the bundle.
def test_ctl_c7_a_listed_name_that_starts_with_a_dash(tmp_path, store):
    root, d = store
    sha = _add_a_listed_file_that_starts_with_a_dash(d)
    out, calls = up.run(tmp_path, root, sha)
    _story("C7, a listed name that starts with a dash", out, calls)
    assert f"{up.PREFIX}/-x.txt" in up.puts(calls)
    assert up._bodies(tmp_path).get(f"{up.PREFIX}/-x.txt") == [up._sha(d / "-x.txt")]
    _assert_the_whole_bundle_went_up(tmp_path, out, calls, d)


# C7b (extra): the same bundle on a rerun, where the bucket already holds every data key with the same bytes. This
# documents a fault that both scripts share and that ticket #51 does not fix: the skip rule's `md5 "$rel"` hands
# -x.txt to md5sum as an option, so the script takes the key to hold other bytes and stops. It errs on the safe side.
def test_ctl_c7b_a_rerun_with_a_listed_name_that_starts_with_a_dash(tmp_path, store):
    root, d = store
    sha = _add_a_listed_file_that_starts_with_a_dash(d)
    out, calls = up.run(tmp_path, root, sha, data_head="same")
    _story("C7b, a rerun (the bucket holds every data key) with a listed name that starts with a dash", out, calls)
    assert out.returncode == 1
    assert up.puts(calls) == [] and up._bodies(tmp_path) == {}
    # It stopped at the first data key, -x.txt (the stack, the manifest's head-object, that key's head-object), with
    # md5sum's complaint about the option before its own refusal.
    assert len(calls) == 3 and calls[-1].startswith("s3api head-object") and f"{up.PREFIX}/-x.txt" in calls[-1]
    assert "md5sum: invalid option -- 'x'" in out.stderr
    assert f"/{up.PREFIX}/-x.txt already holds other bytes" in out.stderr
```

Two more trees, `c3-head/` and `c3-final/`, each unpacked from the archive of HEAD's files:

```
$ tar -xf /tmp/aiops-51-r1/head-tree.tar -C /tmp/aiops-51-r1/c3-head
[exit 0]
```

```
$ tar -xf /tmp/aiops-51-r1/head-tree.tar -C /tmp/aiops-51-r1/c3-final
[exit 0]
```

The worktree's test file and the control file are copied into both, and the worktree's script into `c3-final/` only:

```
$ cp sim/tests/unit/pop/test_pop_upload.py /tmp/aiops-51-r1/controls/test_controls_51.py /tmp/aiops-51-r1/c3-head/sim/tests/unit/pop/
[exit 0]
```

```
$ cp sim/tests/unit/pop/test_pop_upload.py /tmp/aiops-51-r1/controls/test_controls_51.py /tmp/aiops-51-r1/c3-final/sim/tests/unit/pop/
[exit 0]
```

```
$ cp sim/tools/upload_population.sh /tmp/aiops-51-r1/c3-final/sim/tools/upload_population.sh
[exit 0]
```

`tar --compare` names only the tracked files that were copied over: the test file in both trees, and the script in `c3-final/`. The control file is not in the archive, so `tar` says nothing about it; its hash is in the block after these two.

```
$ tar --compare --file=/tmp/aiops-51-r1/head-tree.tar -C /tmp/aiops-51-r1/c3-head
sim/tests/unit/pop/test_pop_upload.py: Mod time differs
sim/tests/unit/pop/test_pop_upload.py: Size differs
[exit 1]
```

```
$ tar --compare --file=/tmp/aiops-51-r1/head-tree.tar -C /tmp/aiops-51-r1/c3-final
sim/tests/unit/pop/test_pop_upload.py: Mod time differs
sim/tests/unit/pop/test_pop_upload.py: Size differs
sim/tools/upload_population.sh: Mod time differs
sim/tools/upload_population.sh: Size differs
[exit 1]
```

The hashes. `c3-head/` holds HEAD's script and `c3-final/` the script as it ends. The test file is the worktree's in both trees, and the control file is the same in its three places.

```
$ sha256sum /tmp/aiops-51-r1/c3-head/sim/tools/upload_population.sh /tmp/aiops-51-r1/c3-final/sim/tools/upload_population.sh /tmp/aiops-51-r1/c3-head/sim/tests/unit/pop/test_pop_upload.py /tmp/aiops-51-r1/c3-final/sim/tests/unit/pop/test_pop_upload.py /tmp/aiops-51-r1/controls/test_controls_51.py /tmp/aiops-51-r1/c3-head/sim/tests/unit/pop/test_controls_51.py /tmp/aiops-51-r1/c3-final/sim/tests/unit/pop/test_controls_51.py
6ff02892cab635deb2a198a0d1480a107ba2c1e6cdf8ce06fc59a299efed7b5d  /tmp/aiops-51-r1/c3-head/sim/tools/upload_population.sh
5d91a77604a09df3f2b53fb8aadd16d941b743fd46b85db125f2b3561a622724  /tmp/aiops-51-r1/c3-final/sim/tools/upload_population.sh
807692d013792ce6d4421111383e822a711d0c4a2eeb7216dbf06aff6d4dd901  /tmp/aiops-51-r1/c3-head/sim/tests/unit/pop/test_pop_upload.py
807692d013792ce6d4421111383e822a711d0c4a2eeb7216dbf06aff6d4dd901  /tmp/aiops-51-r1/c3-final/sim/tests/unit/pop/test_pop_upload.py
d1f8bc3c74163d86878f199e39bb07791888ff7fcfd9b7ff65e7ca800c664763  /tmp/aiops-51-r1/controls/test_controls_51.py
d1f8bc3c74163d86878f199e39bb07791888ff7fcfd9b7ff65e7ca800c664763  /tmp/aiops-51-r1/c3-head/sim/tests/unit/pop/test_controls_51.py
d1f8bc3c74163d86878f199e39bb07791888ff7fcfd9b7ff65e7ca800c664763  /tmp/aiops-51-r1/c3-final/sim/tests/unit/pop/test_controls_51.py
[exit 0]
```

The controls on HEAD's script: 11 cases, all passed.

```
$ cd /tmp/aiops-51-r1/c3-head && bash sim/tools/host_checks.sh sim/tests/unit/pop/test_controls_51.py -vv -rP

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
All checks passed!
============================= test session starts ==============================
platform linux -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0 -- /usr/local/bin/python3.12
cachedir: .pytest_cache
rootdir: /w/sim
configfile: pyproject.toml
collecting ... collected 11 items

sim/tests/unit/pop/test_controls_51.py::test_ctl_c1_a_folder_that_is_not_there PASSED [  9%]
sim/tests/unit/pop/test_controls_51.py::test_ctl_c2_a_folder_with_no_manifest PASSED [ 18%]
sim/tests/unit/pop/test_controls_51.py::test_ctl_c3_a_failed_cd_cannot_leave_the_script_reading_the_folder_it_was_started_in PASSED [ 27%]
sim/tests/unit/pop/test_controls_51.py::test_ctl_c4_a_bundle_folder_that_is_a_symlink_to_the_real_folder PASSED [ 36%]
sim/tests/unit/pop/test_controls_51.py::test_ctl_c5_a_store_that_is_a_symlink_to_the_real_store PASSED [ 45%]
sim/tests/unit/pop/test_controls_51.py::test_ctl_c6_a_store_that_starts_with_a_dash[dash-s] PASSED [ 54%]
sim/tests/unit/pop/test_controls_51.py::test_ctl_c6_a_store_that_starts_with_a_dash[dash-P] PASSED [ 63%]
sim/tests/unit/pop/test_controls_51.py::test_ctl_c6_a_store_that_starts_with_a_dash[dashdash] PASSED [ 72%]
sim/tests/unit/pop/test_controls_51.py::test_ctl_c6_a_store_that_starts_with_a_dash[dash] PASSED [ 81%]
sim/tests/unit/pop/test_controls_51.py::test_ctl_c7_a_listed_name_that_starts_with_a_dash PASSED [ 90%]
sim/tests/unit/pop/test_controls_51.py::test_ctl_c7b_a_rerun_with_a_listed_name_that_starts_with_a_dash PASSED [100%]

==================================== PASSES ====================================
____________________ test_ctl_c1_a_folder_that_is_not_there ____________________
---------------------------- Captured stdout setup -----------------------------
{"event":"build_started","trips":false,"version":"syn-2024-v1","work":"/tmp/simkit-pop-syn-2024-v1-ao2ltes0"}
----------------------------- Captured stdout call -----------------------------
[C1, a folder that is not there]
script sha256: 6ff02892cab635deb2a198a0d1480a107ba2c1e6cdf8ce06fc59a299efed7b5d
exit code: 1
calls the stub saw: 0
keys put: []
--- stderr begins
refusing: /tmp/pytest-of-root/pytest-0/test_ctl_c1_a_folder_that_is_n0/store/inputs/population/synthland/syn-2024-v2/manifest.json not found
--- stderr ends
____________________ test_ctl_c2_a_folder_with_no_manifest _____________________
----------------------------- Captured stdout call -----------------------------
[C2, a folder with no manifest]
script sha256: 6ff02892cab635deb2a198a0d1480a107ba2c1e6cdf8ce06fc59a299efed7b5d
exit code: 1
calls the stub saw: 0
keys put: []
--- stderr begins
refusing: /tmp/pytest-of-root/pytest-0/test_ctl_c2_a_folder_with_no_m0/store/inputs/population/synthland/syn-2024-v1/manifest.json not found
--- stderr ends
_ test_ctl_c3_a_failed_cd_cannot_leave_the_script_reading_the_folder_it_was_started_in _
----------------------------- Captured stdout call -----------------------------
[C3, a failed cd cannot leave the script reading the folder it was started in]
script sha256: 6ff02892cab635deb2a198a0d1480a107ba2c1e6cdf8ce06fc59a299efed7b5d
exit code: 1
calls the stub saw: 0
keys put: []
--- stderr begins
refusing: no-such-store/inputs/population/synthland/syn-2024-v1/manifest.json not found
--- stderr ends
_______ test_ctl_c4_a_bundle_folder_that_is_a_symlink_to_the_real_folder _______
----------------------------- Captured stdout call -----------------------------
[C4, a bundle folder that is itself a symlink to the real folder]
script sha256: 6ff02892cab635deb2a198a0d1480a107ba2c1e6cdf8ce06fc59a299efed7b5d
exit code: 0
calls the stub saw: 17
keys put: ['inputs/population/synthland/syn-2024-v1/ATTRIBUTION.txt', 'inputs/population/synthland/syn-2024-v1/checks.json', 'inputs/population/synthland/syn-2024-v1/households.parquet', 'inputs/population/synthland/syn-2024-v1/inputs/settings.yaml', 'inputs/population/synthland/syn-2024-v1/inputs/sources.yaml', 'inputs/population/synthland/syn-2024-v1/lineage.json', 'inputs/population/synthland/syn-2024-v1/persons.parquet', 'inputs/population/synthland/syn-2024-v1/manifest.json']
--- stderr begins
--- stderr ends
___________ test_ctl_c5_a_store_that_is_a_symlink_to_the_real_store ____________
----------------------------- Captured stdout call -----------------------------
[C5, a <store> that is itself a symlink to the real store]
script sha256: 6ff02892cab635deb2a198a0d1480a107ba2c1e6cdf8ce06fc59a299efed7b5d
exit code: 0
calls the stub saw: 17
keys put: ['inputs/population/synthland/syn-2024-v1/ATTRIBUTION.txt', 'inputs/population/synthland/syn-2024-v1/checks.json', 'inputs/population/synthland/syn-2024-v1/households.parquet', 'inputs/population/synthland/syn-2024-v1/inputs/settings.yaml', 'inputs/population/synthland/syn-2024-v1/inputs/sources.yaml', 'inputs/population/synthland/syn-2024-v1/lineage.json', 'inputs/population/synthland/syn-2024-v1/persons.parquet', 'inputs/population/synthland/syn-2024-v1/manifest.json']
--- stderr begins
--- stderr ends
_____________ test_ctl_c6_a_store_that_starts_with_a_dash[dash-s] ______________
----------------------------- Captured stdout call -----------------------------
[C6, a <store> that starts with a dash: -s]
script sha256: 6ff02892cab635deb2a198a0d1480a107ba2c1e6cdf8ce06fc59a299efed7b5d
exit code: 1
calls the stub saw: 0
keys put: []
--- stderr begins
sha256sum: invalid option -- 's'
Try 'sha256sum --help' for more information.
--- stderr ends
_____________ test_ctl_c6_a_store_that_starts_with_a_dash[dash-P] ______________
----------------------------- Captured stdout call -----------------------------
[C6, a <store> that starts with a dash: -P]
script sha256: 6ff02892cab635deb2a198a0d1480a107ba2c1e6cdf8ce06fc59a299efed7b5d
exit code: 1
calls the stub saw: 0
keys put: []
--- stderr begins
sha256sum: invalid option -- 'P'
Try 'sha256sum --help' for more information.
--- stderr ends
____________ test_ctl_c6_a_store_that_starts_with_a_dash[dashdash] _____________
----------------------------- Captured stdout call -----------------------------
[C6, a <store> that starts with a dash: --]
script sha256: 6ff02892cab635deb2a198a0d1480a107ba2c1e6cdf8ce06fc59a299efed7b5d
exit code: 1
calls the stub saw: 0
keys put: []
--- stderr begins
sha256sum: unrecognized option '--/inputs/population/synthland/syn-2024-v1/manifest.json'
Try 'sha256sum --help' for more information.
--- stderr ends
______________ test_ctl_c6_a_store_that_starts_with_a_dash[dash] _______________
----------------------------- Captured stdout call -----------------------------
[C6, a <store> that starts with a dash: -]
script sha256: 6ff02892cab635deb2a198a0d1480a107ba2c1e6cdf8ce06fc59a299efed7b5d
exit code: 1
calls the stub saw: 0
keys put: []
--- stderr begins
sha256sum: invalid option -- '/'
Try 'sha256sum --help' for more information.
--- stderr ends
______________ test_ctl_c7_a_listed_name_that_starts_with_a_dash _______________
----------------------------- Captured stdout call -----------------------------
[C7, a listed name that starts with a dash]
script sha256: 6ff02892cab635deb2a198a0d1480a107ba2c1e6cdf8ce06fc59a299efed7b5d
exit code: 0
calls the stub saw: 19
keys put: ['inputs/population/synthland/syn-2024-v1/-x.txt', 'inputs/population/synthland/syn-2024-v1/ATTRIBUTION.txt', 'inputs/population/synthland/syn-2024-v1/checks.json', 'inputs/population/synthland/syn-2024-v1/households.parquet', 'inputs/population/synthland/syn-2024-v1/inputs/settings.yaml', 'inputs/population/synthland/syn-2024-v1/inputs/sources.yaml', 'inputs/population/synthland/syn-2024-v1/lineage.json', 'inputs/population/synthland/syn-2024-v1/persons.parquet', 'inputs/population/synthland/syn-2024-v1/manifest.json']
--- stderr begins
--- stderr ends
_______ test_ctl_c7b_a_rerun_with_a_listed_name_that_starts_with_a_dash ________
----------------------------- Captured stdout call -----------------------------
[C7b, a rerun (the bucket holds every data key) with a listed name that starts with a dash]
script sha256: 6ff02892cab635deb2a198a0d1480a107ba2c1e6cdf8ce06fc59a299efed7b5d
exit code: 1
calls the stub saw: 3
keys put: []
--- stderr begins
md5sum: invalid option -- 'x'
Try 'md5sum --help' for more information.
refusing: s3://sumo-sim-123456789012-ap-southeast-5/inputs/population/synthland/syn-2024-v1/-x.txt already holds other bytes
--- stderr ends
============================== 11 passed in 0.90s ==============================
[exit 0]
```

The controls on the script as it ends: 11 cases, all passed.

```
$ cd /tmp/aiops-51-r1/c3-final && bash sim/tools/host_checks.sh sim/tests/unit/pop/test_controls_51.py -vv -rP

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
All checks passed!
============================= test session starts ==============================
platform linux -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0 -- /usr/local/bin/python3.12
cachedir: .pytest_cache
rootdir: /w/sim
configfile: pyproject.toml
collecting ... collected 11 items

sim/tests/unit/pop/test_controls_51.py::test_ctl_c1_a_folder_that_is_not_there PASSED [  9%]
sim/tests/unit/pop/test_controls_51.py::test_ctl_c2_a_folder_with_no_manifest PASSED [ 18%]
sim/tests/unit/pop/test_controls_51.py::test_ctl_c3_a_failed_cd_cannot_leave_the_script_reading_the_folder_it_was_started_in PASSED [ 27%]
sim/tests/unit/pop/test_controls_51.py::test_ctl_c4_a_bundle_folder_that_is_a_symlink_to_the_real_folder PASSED [ 36%]
sim/tests/unit/pop/test_controls_51.py::test_ctl_c5_a_store_that_is_a_symlink_to_the_real_store PASSED [ 45%]
sim/tests/unit/pop/test_controls_51.py::test_ctl_c6_a_store_that_starts_with_a_dash[dash-s] PASSED [ 54%]
sim/tests/unit/pop/test_controls_51.py::test_ctl_c6_a_store_that_starts_with_a_dash[dash-P] PASSED [ 63%]
sim/tests/unit/pop/test_controls_51.py::test_ctl_c6_a_store_that_starts_with_a_dash[dashdash] PASSED [ 72%]
sim/tests/unit/pop/test_controls_51.py::test_ctl_c6_a_store_that_starts_with_a_dash[dash] PASSED [ 81%]
sim/tests/unit/pop/test_controls_51.py::test_ctl_c7_a_listed_name_that_starts_with_a_dash PASSED [ 90%]
sim/tests/unit/pop/test_controls_51.py::test_ctl_c7b_a_rerun_with_a_listed_name_that_starts_with_a_dash PASSED [100%]

==================================== PASSES ====================================
____________________ test_ctl_c1_a_folder_that_is_not_there ____________________
---------------------------- Captured stdout setup -----------------------------
{"event":"build_started","trips":false,"version":"syn-2024-v1","work":"/tmp/simkit-pop-syn-2024-v1-a7f6um1d"}
----------------------------- Captured stdout call -----------------------------
[C1, a folder that is not there]
script sha256: 5d91a77604a09df3f2b53fb8aadd16d941b743fd46b85db125f2b3561a622724
exit code: 1
calls the stub saw: 0
keys put: []
--- stderr begins
refusing: /tmp/pytest-of-root/pytest-0/test_ctl_c1_a_folder_that_is_n0/store/inputs/population/synthland/syn-2024-v2/manifest.json not found
--- stderr ends
____________________ test_ctl_c2_a_folder_with_no_manifest _____________________
----------------------------- Captured stdout call -----------------------------
[C2, a folder with no manifest]
script sha256: 5d91a77604a09df3f2b53fb8aadd16d941b743fd46b85db125f2b3561a622724
exit code: 1
calls the stub saw: 0
keys put: []
--- stderr begins
refusing: /tmp/pytest-of-root/pytest-0/test_ctl_c2_a_folder_with_no_m0/store/inputs/population/synthland/syn-2024-v1/manifest.json not found
--- stderr ends
_ test_ctl_c3_a_failed_cd_cannot_leave_the_script_reading_the_folder_it_was_started_in _
----------------------------- Captured stdout call -----------------------------
[C3, a failed cd cannot leave the script reading the folder it was started in]
script sha256: 5d91a77604a09df3f2b53fb8aadd16d941b743fd46b85db125f2b3561a622724
exit code: 1
calls the stub saw: 0
keys put: []
--- stderr begins
refusing: no-such-store/inputs/population/synthland/syn-2024-v1/manifest.json not found
--- stderr ends
_______ test_ctl_c4_a_bundle_folder_that_is_a_symlink_to_the_real_folder _______
----------------------------- Captured stdout call -----------------------------
[C4, a bundle folder that is itself a symlink to the real folder]
script sha256: 5d91a77604a09df3f2b53fb8aadd16d941b743fd46b85db125f2b3561a622724
exit code: 0
calls the stub saw: 17
keys put: ['inputs/population/synthland/syn-2024-v1/ATTRIBUTION.txt', 'inputs/population/synthland/syn-2024-v1/checks.json', 'inputs/population/synthland/syn-2024-v1/households.parquet', 'inputs/population/synthland/syn-2024-v1/inputs/settings.yaml', 'inputs/population/synthland/syn-2024-v1/inputs/sources.yaml', 'inputs/population/synthland/syn-2024-v1/lineage.json', 'inputs/population/synthland/syn-2024-v1/persons.parquet', 'inputs/population/synthland/syn-2024-v1/manifest.json']
--- stderr begins
--- stderr ends
___________ test_ctl_c5_a_store_that_is_a_symlink_to_the_real_store ____________
----------------------------- Captured stdout call -----------------------------
[C5, a <store> that is itself a symlink to the real store]
script sha256: 5d91a77604a09df3f2b53fb8aadd16d941b743fd46b85db125f2b3561a622724
exit code: 0
calls the stub saw: 17
keys put: ['inputs/population/synthland/syn-2024-v1/ATTRIBUTION.txt', 'inputs/population/synthland/syn-2024-v1/checks.json', 'inputs/population/synthland/syn-2024-v1/households.parquet', 'inputs/population/synthland/syn-2024-v1/inputs/settings.yaml', 'inputs/population/synthland/syn-2024-v1/inputs/sources.yaml', 'inputs/population/synthland/syn-2024-v1/lineage.json', 'inputs/population/synthland/syn-2024-v1/persons.parquet', 'inputs/population/synthland/syn-2024-v1/manifest.json']
--- stderr begins
--- stderr ends
_____________ test_ctl_c6_a_store_that_starts_with_a_dash[dash-s] ______________
----------------------------- Captured stdout call -----------------------------
[C6, a <store> that starts with a dash: -s]
script sha256: 5d91a77604a09df3f2b53fb8aadd16d941b743fd46b85db125f2b3561a622724
exit code: 1
calls the stub saw: 0
keys put: []
--- stderr begins
refusing: -s/inputs/population/synthland/syn-2024-v1/manifest.json not found
--- stderr ends
_____________ test_ctl_c6_a_store_that_starts_with_a_dash[dash-P] ______________
----------------------------- Captured stdout call -----------------------------
[C6, a <store> that starts with a dash: -P]
script sha256: 5d91a77604a09df3f2b53fb8aadd16d941b743fd46b85db125f2b3561a622724
exit code: 1
calls the stub saw: 0
keys put: []
--- stderr begins
refusing: -P/inputs/population/synthland/syn-2024-v1/manifest.json not found
--- stderr ends
____________ test_ctl_c6_a_store_that_starts_with_a_dash[dashdash] _____________
----------------------------- Captured stdout call -----------------------------
[C6, a <store> that starts with a dash: --]
script sha256: 5d91a77604a09df3f2b53fb8aadd16d941b743fd46b85db125f2b3561a622724
exit code: 1
calls the stub saw: 0
keys put: []
--- stderr begins
refusing: --/inputs/population/synthland/syn-2024-v1/manifest.json not found
--- stderr ends
______________ test_ctl_c6_a_store_that_starts_with_a_dash[dash] _______________
----------------------------- Captured stdout call -----------------------------
[C6, a <store> that starts with a dash: -]
script sha256: 5d91a77604a09df3f2b53fb8aadd16d941b743fd46b85db125f2b3561a622724
exit code: 1
calls the stub saw: 0
keys put: []
--- stderr begins
refusing: -/inputs/population/synthland/syn-2024-v1/manifest.json not found
--- stderr ends
______________ test_ctl_c7_a_listed_name_that_starts_with_a_dash _______________
----------------------------- Captured stdout call -----------------------------
[C7, a listed name that starts with a dash]
script sha256: 5d91a77604a09df3f2b53fb8aadd16d941b743fd46b85db125f2b3561a622724
exit code: 0
calls the stub saw: 19
keys put: ['inputs/population/synthland/syn-2024-v1/-x.txt', 'inputs/population/synthland/syn-2024-v1/ATTRIBUTION.txt', 'inputs/population/synthland/syn-2024-v1/checks.json', 'inputs/population/synthland/syn-2024-v1/households.parquet', 'inputs/population/synthland/syn-2024-v1/inputs/settings.yaml', 'inputs/population/synthland/syn-2024-v1/inputs/sources.yaml', 'inputs/population/synthland/syn-2024-v1/lineage.json', 'inputs/population/synthland/syn-2024-v1/persons.parquet', 'inputs/population/synthland/syn-2024-v1/manifest.json']
--- stderr begins
--- stderr ends
_______ test_ctl_c7b_a_rerun_with_a_listed_name_that_starts_with_a_dash ________
----------------------------- Captured stdout call -----------------------------
[C7b, a rerun (the bucket holds every data key) with a listed name that starts with a dash]
script sha256: 5d91a77604a09df3f2b53fb8aadd16d941b743fd46b85db125f2b3561a622724
exit code: 1
calls the stub saw: 3
keys put: []
--- stderr begins
md5sum: invalid option -- 'x'
Try 'md5sum --help' for more information.
refusing: s3://sumo-sim-123456789012-ap-southeast-5/inputs/population/synthland/syn-2024-v1/-x.txt already holds other bytes
--- stderr ends
============================== 11 passed in 0.88s ==============================
[exit 0]
```

The two outputs, set against each other. `diff` exits 1 because they differ. The only differences are the script's hash in each of the 11 stories, the words on stderr of the four C6 cases, the name of one temporary build folder, and the timing line. Every exit code, every count of calls and every list of keys is the same.

```
$ diff /tmp/aiops-51-r1/final3/f27-controls-head.out /tmp/aiops-51-r1/final3/f28-controls-final.out
27c27
< {"event":"build_started","trips":false,"version":"syn-2024-v1","work":"/tmp/simkit-pop-syn-2024-v1-ao2ltes0"}
---
> {"event":"build_started","trips":false,"version":"syn-2024-v1","work":"/tmp/simkit-pop-syn-2024-v1-a7f6um1d"}
30c30
< script sha256: 6ff02892cab635deb2a198a0d1480a107ba2c1e6cdf8ce06fc59a299efed7b5d
---
> script sha256: 5d91a77604a09df3f2b53fb8aadd16d941b743fd46b85db125f2b3561a622724
40c40
< script sha256: 6ff02892cab635deb2a198a0d1480a107ba2c1e6cdf8ce06fc59a299efed7b5d
---
> script sha256: 5d91a77604a09df3f2b53fb8aadd16d941b743fd46b85db125f2b3561a622724
50c50
< script sha256: 6ff02892cab635deb2a198a0d1480a107ba2c1e6cdf8ce06fc59a299efed7b5d
---
> script sha256: 5d91a77604a09df3f2b53fb8aadd16d941b743fd46b85db125f2b3561a622724
60c60
< script sha256: 6ff02892cab635deb2a198a0d1480a107ba2c1e6cdf8ce06fc59a299efed7b5d
---
> script sha256: 5d91a77604a09df3f2b53fb8aadd16d941b743fd46b85db125f2b3561a622724
69c69
< script sha256: 6ff02892cab635deb2a198a0d1480a107ba2c1e6cdf8ce06fc59a299efed7b5d
---
> script sha256: 5d91a77604a09df3f2b53fb8aadd16d941b743fd46b85db125f2b3561a622724
78c78
< script sha256: 6ff02892cab635deb2a198a0d1480a107ba2c1e6cdf8ce06fc59a299efed7b5d
---
> script sha256: 5d91a77604a09df3f2b53fb8aadd16d941b743fd46b85db125f2b3561a622724
83,84c83
< sha256sum: invalid option -- 's'
< Try 'sha256sum --help' for more information.
---
> refusing: -s/inputs/population/synthland/syn-2024-v1/manifest.json not found
89c88
< script sha256: 6ff02892cab635deb2a198a0d1480a107ba2c1e6cdf8ce06fc59a299efed7b5d
---
> script sha256: 5d91a77604a09df3f2b53fb8aadd16d941b743fd46b85db125f2b3561a622724
94,95c93
< sha256sum: invalid option -- 'P'
< Try 'sha256sum --help' for more information.
---
> refusing: -P/inputs/population/synthland/syn-2024-v1/manifest.json not found
100c98
< script sha256: 6ff02892cab635deb2a198a0d1480a107ba2c1e6cdf8ce06fc59a299efed7b5d
---
> script sha256: 5d91a77604a09df3f2b53fb8aadd16d941b743fd46b85db125f2b3561a622724
105,106c103
< sha256sum: unrecognized option '--/inputs/population/synthland/syn-2024-v1/manifest.json'
< Try 'sha256sum --help' for more information.
---
> refusing: --/inputs/population/synthland/syn-2024-v1/manifest.json not found
111c108
< script sha256: 6ff02892cab635deb2a198a0d1480a107ba2c1e6cdf8ce06fc59a299efed7b5d
---
> script sha256: 5d91a77604a09df3f2b53fb8aadd16d941b743fd46b85db125f2b3561a622724
116,117c113
< sha256sum: invalid option -- '/'
< Try 'sha256sum --help' for more information.
---
> refusing: -/inputs/population/synthland/syn-2024-v1/manifest.json not found
122c118
< script sha256: 6ff02892cab635deb2a198a0d1480a107ba2c1e6cdf8ce06fc59a299efed7b5d
---
> script sha256: 5d91a77604a09df3f2b53fb8aadd16d941b743fd46b85db125f2b3561a622724
131c127
< script sha256: 6ff02892cab635deb2a198a0d1480a107ba2c1e6cdf8ce06fc59a299efed7b5d
---
> script sha256: 5d91a77604a09df3f2b53fb8aadd16d941b743fd46b85db125f2b3561a622724
140c136
< ============================== 11 passed in 0.90s ==============================
---
> ============================== 11 passed in 0.88s ==============================
[exit 1]
```

### The script as it ends

`bash -n` is the first half of task 9's Verify line:

```
$ bash -n sim/tools/upload_population.sh
[exit 0]
```

The second half, with `-vv`. 31 cases pass: the 25 older ones and the six new ones. None is skipped.

```
$ bash sim/tools/host_checks.sh sim/tests/unit/pop/test_pop_upload.py -vv

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
All checks passed!
============================= test session starts ==============================
platform linux -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0 -- /usr/local/bin/python3.12
cachedir: .pytest_cache
rootdir: /w/sim
configfile: pyproject.toml
collecting ... collected 31 items

sim/tests/unit/pop/test_pop_upload.py::test_a_404_uploads_every_file_with_the_manifest_last PASSED [  3%]
sim/tests/unit/pop/test_pop_upload.py::test_a_rerun_skips_keys_that_hold_the_same_bytes PASSED [  6%]
sim/tests/unit/pop/test_pop_upload.py::test_a_key_with_other_bytes_stops_the_upload PASSED [  9%]
sim/tests/unit/pop/test_pop_upload.py::test_a_wrong_manifest_hash_stops_before_any_aws_call PASSED [ 12%]
sim/tests/unit/pop/test_pop_upload.py::test_a_bad_version_name_stops_before_any_aws_call[syn-2024-v01] PASSED [ 16%]
sim/tests/unit/pop/test_pop_upload.py::test_a_bad_version_name_stops_before_any_aws_call[syn-2024-v0] PASSED [ 19%]
sim/tests/unit/pop/test_pop_upload.py::test_a_bad_version_name_stops_before_any_aws_call[SYN-2024-v1] PASSED [ 22%]
sim/tests/unit/pop/test_pop_upload.py::test_a_bad_version_name_stops_before_any_aws_call[syn-24-v1] PASSED [ 25%]
sim/tests/unit/pop/test_pop_upload.py::test_a_bad_version_name_stops_before_any_aws_call[v1] PASSED [ 29%]
sim/tests/unit/pop/test_pop_upload.py::test_a_bundle_that_is_not_intact_stops_before_any_aws_call[<lambda>-checks.json does not match] PASSED [ 32%]
sim/tests/unit/pop/test_pop_upload.py::test_a_bundle_that_is_not_intact_stops_before_any_aws_call[<lambda>-inputs/settings.yaml does not match] PASSED [ 35%]
sim/tests/unit/pop/test_pop_upload.py::test_a_bundle_that_is_not_intact_stops_before_any_aws_call[<lambda>-stray.txt is in the bundle folder] PASSED [ 38%]
sim/tests/unit/pop/test_pop_upload.py::test_a_bundle_that_is_not_intact_stops_before_any_aws_call[<lambda>-persons.parquet, which is not in] PASSED [ 41%]
sim/tests/unit/pop/test_pop_upload.py::test_only_the_top_level_sha256_object_is_read PASSED [ 45%]
sim/tests/unit/pop/test_pop_upload.py::test_a_repinned_manifest_that_is_wrong_stops_before_any_aws_call[<lambda>-the manifest names another region] PASSED [ 48%]
sim/tests/unit/pop/test_pop_upload.py::test_a_repinned_manifest_that_is_wrong_stops_before_any_aws_call[<lambda>-the manifest names another version] PASSED [ 51%]
sim/tests/unit/pop/test_pop_upload.py::test_a_repinned_manifest_that_is_wrong_stops_before_any_aws_call[<lambda>-is not a plain relative path0] PASSED [ 54%]
sim/tests/unit/pop/test_pop_upload.py::test_a_repinned_manifest_that_is_wrong_stops_before_any_aws_call[<lambda>-is not a plain relative path1] PASSED [ 58%]
sim/tests/unit/pop/test_pop_upload.py::test_a_repinned_manifest_that_is_wrong_stops_before_any_aws_call[<lambda>-lists no files] PASSED [ 61%]
sim/tests/unit/pop/test_pop_upload.py::test_a_symlink_in_the_bundle_stops_before_any_aws_call PASSED [ 64%]
sim/tests/unit/pop/test_pop_upload.py::test_a_network_error_is_not_taken_as_absent PASSED [ 67%]
sim/tests/unit/pop/test_pop_upload.py::test_a_refused_conditional_put_stops_before_the_manifest PASSED [ 70%]
sim/tests/unit/pop/test_pop_upload.py::test_an_existing_version_stops_before_any_upload PASSED [ 74%]
sim/tests/unit/pop/test_pop_upload.py::test_a_403_is_not_taken_as_absent PASSED [ 77%]
sim/tests/unit/pop/test_pop_upload.py::test_header_says_agents_never_run_it PASSED [ 80%]
sim/tests/unit/pop/test_pop_upload.py::test_r1_an_exported_cdpath_cannot_swap_the_bundle PASSED [ 83%]
sim/tests/unit/pop/test_pop_upload.py::test_r2_a_symlinked_current_folder_cannot_swap_the_bundle PASSED [ 87%]
sim/tests/unit/pop/test_pop_upload.py::test_r3_a_dotdot_after_a_symlink_in_the_store_cannot_swap_the_bundle PASSED [ 90%]
sim/tests/unit/pop/test_pop_upload.py::test_the_skip_rule_compares_the_checked_bundles_bytes[bucket-holds-checked] PASSED [ 93%]
sim/tests/unit/pop/test_pop_upload.py::test_the_skip_rule_compares_the_checked_bundles_bytes[bucket-holds-decoy] PASSED [ 96%]
sim/tests/unit/pop/test_pop_upload.py::test_a_store_that_is_not_there_stops_even_when_started_inside_a_bundle PASSED [100%]

============================== 31 passed in 1.95s ==============================
[exit 0]
```

CI's host step: `1046 passed, 125 deselected`. That is six more passed than before any edit, and the same number deselected.

```
$ bash sim/tools/host_checks.sh

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
All checks passed!
........................................................................ [  6%]
........................................................................ [ 13%]
........................................................................ [ 20%]
........................................................................ [ 27%]
........................................................................ [ 34%]
........................................................................ [ 41%]
........................................................................ [ 48%]
........................................................................ [ 55%]
........................................................................ [ 61%]
........................................................................ [ 68%]
........................................................................ [ 75%]
........................................................................ [ 82%]
........................................................................ [ 89%]
........................................................................ [ 96%]
......................................                                   [100%]
1046 passed, 125 deselected in 51.17s
[exit 0]
```

`git diff --check` prints nothing. The hashes and the status after the runs are those before them, in the blocks at the start of "The script at HEAD against the tests as they end".

```
$ git diff --check
[exit 0]
```

```
$ sha256sum sim/tools/upload_population.sh sim/tests/unit/pop/test_pop_upload.py
5d91a77604a09df3f2b53fb8aadd16d941b743fd46b85db125f2b3561a622724  sim/tools/upload_population.sh
807692d013792ce6d4421111383e822a711d0c4a2eeb7216dbf06aff6d4dd901  sim/tests/unit/pop/test_pop_upload.py
[exit 0]
```

```
$ git status --short --untracked-files=all
 M docs/50-implementations/m5a-population.md
 M docs/60-evidence/m5a-population.md
 M sim/tests/unit/pop/test_pop_upload.py
 M sim/tools/upload_population.sh
[exit 0]
```

The rest is for reading the change. First, the lines of the script that hold the word `cd`. Lines 5, 44, 47 and 48 are comments. Line 49 is the one command, and it is not inside `$(...)`.

```
$ grep -nw cd sim/tools/upload_population.sh
5:# The bundle folder, <store>/inputs/population/<region>/<version>, is resolved once, by one `cd -P` with CDPATH
44:# folder, by names relative to it. CDPATH= (for this one command) so that cd cannot go to a folder of the same
47:# refused before this line existed (sha256sum took it for an option), and with -- it would start to pass; cd refuses
48:# it here. There is no other cd, and nothing below reads "$dir/...": $dir is for messages only.
49:CDPATH= cd -P "$dir" 2>/dev/null && [ -f manifest.json ] || die "$dir/manifest.json not found"
[exit 0]
```

The lines that hold `$dir`: a comment (line 48), the `cd` and its message (line 49), and the message of line 62.

```
$ grep -n -F '$dir' sim/tools/upload_population.sh
48:# it here. There is no other cd, and nothing below reads "$dir/...": $dir is for messages only.
49:CDPATH= cd -P "$dir" 2>/dev/null && [ -f manifest.json ] || die "$dir/manifest.json not found"
62:  [ -f "./$rel" ] || die "the manifest lists $rel, which is not in $dir"
[exit 0]
```

The line counts of the script, the test file, the control file and the mutant:

```
$ wc -l sim/tools/upload_population.sh sim/tests/unit/pop/test_pop_upload.py /tmp/aiops-51-r1/controls/test_controls_51.py /tmp/aiops-51-r1/controls/upload_population.mutant.sh
  116 sim/tools/upload_population.sh
  482 sim/tests/unit/pop/test_pop_upload.py
  194 /tmp/aiops-51-r1/controls/test_controls_51.py
  116 /tmp/aiops-51-r1/controls/upload_population.mutant.sh
  908 total
[exit 0]
```

The script's whole change. The last hunk removes HEAD's line 61, the `cd "$dir"`, and no hunk comes after it.

```
$ git diff -U0 -- sim/tools/upload_population.sh
diff --git a/sim/tools/upload_population.sh b/sim/tools/upload_population.sh
index 32c79e0..67a1815 100755
--- a/sim/tools/upload_population.sh
+++ b/sim/tools/upload_population.sh
@@ -4,0 +5,2 @@
+# The bundle folder, <store>/inputs/population/<region>/<version>, is resolved once, by one `cd -P` with CDPATH
+# emptied, before any file in it is read; every check and every upload below reads that one folder.
@@ -41 +43,7 @@ dir="$store/$prefix"
-[ -f "$dir/manifest.json" ] || die "$dir/manifest.json not found"
+# The bundle folder, resolved once, before any file in it is read: every check and every upload below reads this one
+# folder, by names relative to it. CDPATH= (for this one command) so that cd cannot go to a folder of the same
+# relative name under an exported CDPATH, nor print it; -P so that the kernel resolves the path, `..` and symlinks
+# included, and not bash from the text of the path or of $PWD. No --, on purpose: a <store> that starts with - was
+# refused before this line existed (sha256sum took it for an option), and with -- it would start to pass; cd refuses
+# it here. There is no other cd, and nothing below reads "$dir/...": $dir is for messages only.
+CDPATH= cd -P "$dir" 2>/dev/null && [ -f manifest.json ] || die "$dir/manifest.json not found"
@@ -44 +52 @@ dir="$store/$prefix"
-got_manifest="$(sha256 "$dir/manifest.json")"
+got_manifest="$(sha256 manifest.json)"
@@ -46,2 +54,2 @@ got_manifest="$(sha256 "$dir/manifest.json")"
-[ "$(field region "$dir/manifest.json")" = "$region" ] || die "the manifest names another region"
-[ "$(field version "$dir/manifest.json")" = "$version" ] || die "the manifest names another version"
+[ "$(field region manifest.json)" = "$region" ] || die "the manifest names another region"
+[ "$(field version manifest.json)" = "$version" ] || die "the manifest names another version"
@@ -53,2 +61,3 @@ while read -r rel hash; do
-  [ -f "$dir/$rel" ] || die "the manifest lists $rel, which is not in $dir"
-  [ "$(sha256 "$dir/$rel")" = "$hash" ] || die "$rel does not match its manifest hash"
+  # ./ before the name, so that a listed name starting with - is never an option to sha256sum or shasum here.
+  [ -f "./$rel" ] || die "the manifest lists $rel, which is not in $dir"
+  [ "$(sha256 "./$rel")" = "$hash" ] || die "$rel does not match its manifest hash"
@@ -56 +65 @@ while read -r rel hash; do
-done < <(sed -n '/^  "sha256": {$/,/^  }/p' "$dir/manifest.json" \
+done < <(sed -n '/^  "sha256": {$/,/^  }/p' manifest.json \
@@ -61 +69,0 @@ done < <(sed -n '/^  "sha256": {$/,/^  }/p' "$dir/manifest.json" \
-cd "$dir"
[exit 0]
```

The hunk headers of the test file's change. At HEAD the first test begins at line 112 and the last one ends at line 246, the file's last line (`git show HEAD:sim/tests/unit/pop/test_pop_upload.py`). The first nine hunks lie in HEAD's lines 3 to 99: the docstring, the stub, one new fixture and `run`. The tenth adds 208 lines after line 246. No hunk lies inside an existing test.

```
$ git diff -U0 -- sim/tests/unit/pop/test_pop_upload.py | grep -n -e "^@@"
5:@@ -3 +3,2 @@
9:@@ -6,0 +8,2 @@ credentials files pointed at an empty file, AWS_EC2_METADATA_DISABLED=true, HOME
12:@@ -56,0 +60,7 @@ case "$1 $2" in
20:@@ -74,0 +85,8 @@ def built(tmp_path_factory):
29:@@ -82 +100,5 @@ def store(tmp_path, built):
36:@@ -89,0 +112,2 @@ def run(tmp_path, store_root, manifest_sha, version=VERSION, manifest_head="404"
39:@@ -92 +116 @@ def run(tmp_path, store_root, manifest_sha, version=VERSION, manifest_head="404"
42:@@ -95 +119,2 @@ def run(tmp_path, store_root, manifest_sha, version=VERSION, manifest_head="404"
46:@@ -98,2 +123,5 @@ def run(tmp_path, store_root, manifest_sha, version=VERSION, manifest_head="404"
54:@@ -246,0 +275,208 @@ def test_header_says_agents_never_run_it():
[exit 0]
```

```
$ date -u
Tue Dec 29 21:53:58 UTC 2026
[exit 0]
```

### The closing git commands

Run by `kiro-doc-writer` when both documents were written, each as one shell call from the worktree's root that wrote its output and exit code to a file, as above. The status shows the two documents, the test file and the script, and no other line. `git diff --check` prints nothing. Both were run again after their blocks were pasted here, and gave the same output. The ticket's verification commands are run once more after this, by `kiro-verifier`; that last run is in the ticket's report, not in this file.

```
$ git status --short --untracked-files=all
 M docs/50-implementations/m5a-population.md
 M docs/60-evidence/m5a-population.md
 M sim/tests/unit/pop/test_pop_upload.py
 M sim/tools/upload_population.sh
[exit 0]
```

```
$ git diff --check
[exit 0]
```

## Task 16: the cross-check tool and its tests (1 Jan 2027)

Recorded by `ops/aiops/evidence.sh` on 1 Jan 2027 (UTC) on the agent host, in the worktree of ticket #141 at commit `756ee82`, with the task's five files uncommitted. Every table the tests read is invented by the tests themselves; no file of the dataset was on the host, and nothing was fetched. The entries follow the order of the ticket's verification: the worktree's state, the task's verification, CI's host step and the three files' hashes; the unchanged copy and the two copies that show the skips; for each of the ticket's twelve wrong builds the `diff -r` that ties its copy to the worktree, then its run; beyond the ticket's list, the `diff -r` of each of the two copies that show the skips, and two more wrong builds and, in the third pass, a third, `m15`; and the closing hashes. `docs/50-implementations/m5a-population.md`, section "Task 16", says what each entry shows.

<!-- evidence E1 -->
**E1: exit 0** · 2027-01-01 19:30:29 UTC · 0 s · commit `756ee8279d57` · code `62f7cb35c1da` · 6 lines · SHA-256 `fbd50829c4809e3120b6d14a7cff3fb9540b7d25c2b7676e04e7dcb1214b8ae3`

```
$ git rev-parse HEAD && git status --short --untracked-files=all
756ee8279d57f74f2bb5e7923dca433162f222c6
 M docs/50-implementations/m5a-population.md
 M docs/60-evidence/m5a-population.md
?? sim/tests/unit/pop/test_pop_crosscheck.py
?? sim/tools/pop_crosscheck.py
?? sim/tools/pop_crosscheck.yaml
```
<!-- /evidence E1 -->

<!-- evidence E2 -->
**E2: exit 0** · 2027-01-01 19:30:33 UTC · 18 s · commit `756ee8279d57` · code `62f7cb35c1da` · 10 lines · SHA-256 `6de211489aa4cdbd913f0a30e026319c61e4e86c11bf5ebba4116f6379bc4c36`

```
$ bash sim/tools/host_checks.sh sim/tests/unit/pop/test_pop_crosscheck.py

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
All checks passed!
........................................................................ [ 20%]
........................................................................ [ 41%]
........................................................................ [ 61%]
........................................................................ [ 82%]
...............................................................          [100%]
351 passed in 8.86s
```
<!-- /evidence E2 -->

<!-- evidence E3 -->
**E3: exit 0** · 2027-01-01 19:30:56 UTC · 82 s · commit `756ee8279d57` · code `62f7cb35c1da` · 27 lines, the last 20 shown · SHA-256 `65dc85f5387431c3847c356da5d00c52aa1bb005ddd4415a4a92ea353ef4d8e0`

```
$ bash sim/tools/host_checks.sh
........................................................................ [ 18%]
........................................................................ [ 22%]
........................................................................ [ 27%]
........................................................................ [ 32%]
........................................................................ [ 36%]
........................................................................ [ 41%]
........................................................................ [ 45%]
........................................................................ [ 50%]
........................................................................ [ 54%]
........................................................................ [ 59%]
........................................................................ [ 64%]
........................................................................ [ 68%]
........................................................................ [ 73%]
........................................................................ [ 77%]
........................................................................ [ 82%]
........................................................................ [ 86%]
........................................................................ [ 91%]
........................................................................ [ 96%]
...............................................................          [100%]
1575 passed, 126 deselected in 72.90s (0:01:12)
```
<!-- /evidence E3 -->

<!-- evidence E4 -->
**E4: exit 0** · 2027-01-01 19:32:36 UTC · 0 s · commit `756ee8279d57` · code `62f7cb35c1da` · 3 lines · SHA-256 `1b2fe60d5c61733a486bb189feb5e92c6b36b46ee0e620b59b4c3e1b3920f032`

```
$ sha256sum sim/tools/pop_crosscheck.py sim/tools/pop_crosscheck.yaml sim/tests/unit/pop/test_pop_crosscheck.py && ! grep -rn -e pop_crosscheck -e Nemotron sim/simkit
4e56cda725a31e63df321f2baa1b2084bcf8981e5da37b16b19fa9aab3a37060  sim/tools/pop_crosscheck.py
e7cb44acce097f1bccaf87b58a14e1fbc4c5b5c2156a1ce5835820e8d9224709  sim/tools/pop_crosscheck.yaml
dfbfcbe7f65fd90616b37417d760e3d9ab73371b10c36144de441d3340057789  sim/tests/unit/pop/test_pop_crosscheck.py
```
<!-- /evidence E4 -->

<!-- evidence E5 -->
**E5: exit 0** · 2027-01-01 19:32:42 UTC · 0 s · commit `756ee8279d57` · code `62f7cb35c1da` · no output · SHA-256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`

```
$ diff -r -x __pycache__ -x .pytest_cache -x .ruff_cache -x simkit.egg-info sim /tmp/aiops-141-r1/copies/c0/sim
```
<!-- /evidence E5 -->

<!-- evidence E6 -->
**E6: exit 0** · 2027-01-01 19:32:49 UTC · 18 s · commit `756ee8279d57` · code `62f7cb35c1da` · 10 lines · SHA-256 `4250ed4e27702a1e8bd4d2ac60ee5e71d50043ccc7f47cc88559ba7e8d852589`

```
$ cd /tmp/aiops-141-r1/copies/c0 && bash sim/tools/host_checks.sh sim/tests/unit/pop/test_pop_crosscheck.py --tb=no -rf

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
All checks passed!
........................................................................ [ 20%]
........................................................................ [ 41%]
........................................................................ [ 61%]
........................................................................ [ 82%]
...............................................................          [100%]
351 passed in 8.78s
```
<!-- /evidence E6 -->

<!-- evidence E7 -->
**E7: exit 0** · 2027-01-01 19:33:12 UTC · 9 s · commit `756ee8279d57` · code `62f7cb35c1da` · 121 lines, the last 20 shown · SHA-256 `5977427993bbfbae25e25af46c7372a68306513371ff1c0d997546368764e81d`

```
$ cd /tmp/aiops-141-r1/copies/s1 && bash sim/tools/host_checks.sh sim/tests/unit/pop/test_pop_crosscheck.py --tb=no -rs
SKIPPED [1] sim/tests/unit/pop/test_pop_crosscheck.py:2602: needs the repository's sim/tools/pop_crosscheck.py
SKIPPED [2] sim/tests/unit/pop/test_pop_crosscheck.py:2610: needs the repository's sim/tools/pop_crosscheck.py
SKIPPED [9] sim/tests/unit/pop/test_pop_crosscheck.py:2621: needs the repository's sim/tools/pop_crosscheck.py
SKIPPED [1] sim/tests/unit/pop/test_pop_crosscheck.py:2634: needs the repository's sim/tools/pop_crosscheck.py
SKIPPED [19] sim/tests/unit/pop/test_pop_crosscheck.py:2670: needs the repository's sim/tools/pop_crosscheck.py
SKIPPED [3] sim/tests/unit/pop/test_pop_crosscheck.py:2678: needs the repository's sim/tools/pop_crosscheck.py
SKIPPED [10] sim/tests/unit/pop/test_pop_crosscheck.py:2701: needs the repository's sim/tools/pop_crosscheck.py
SKIPPED [6] sim/tests/unit/pop/test_pop_crosscheck.py:2710: needs the repository's sim/tools/pop_crosscheck.py
SKIPPED [4] sim/tests/unit/pop/test_pop_crosscheck.py:2726: needs the repository's sim/tools/pop_crosscheck.py
SKIPPED [6] sim/tests/unit/pop/test_pop_crosscheck.py:2756: needs the repository's sim/tools/pop_crosscheck.py
SKIPPED [9] sim/tests/unit/pop/test_pop_crosscheck.py:2791: needs the repository's sim/tools/pop_crosscheck.py
SKIPPED [13] sim/tests/unit/pop/test_pop_crosscheck.py:2816: needs the repository's sim/tools/pop_crosscheck.py
SKIPPED [1] sim/tests/unit/pop/test_pop_crosscheck.py:2840: needs the repository's sim/tools/pop_crosscheck.py
SKIPPED [1] sim/tests/unit/pop/test_pop_crosscheck.py:2855: needs the repository's sim/tools/pop_crosscheck.py
SKIPPED [1] sim/tests/unit/pop/test_pop_crosscheck.py:2872: needs the repository's sim/tools/pop_crosscheck.py
SKIPPED [1] sim/tests/unit/pop/test_pop_crosscheck.py:2880: needs the repository's sim/tools/pop_crosscheck.py
SKIPPED [1] sim/tests/unit/pop/test_pop_crosscheck.py:2892: needs the repository's sim/tools/pop_crosscheck.py
SKIPPED [1] sim/tests/unit/pop/test_pop_crosscheck.py:2902: needs the repository's sim/tools/pop_crosscheck.py
SKIPPED [1] sim/tests/unit/pop/test_pop_crosscheck.py:2912: needs the repository's sim/tools/pop_crosscheck.py
351 skipped in 0.19s
```
<!-- /evidence E7 -->

<!-- evidence E8 -->
**E8: exit 0** · 2027-01-01 19:33:26 UTC · 18 s · commit `756ee8279d57` · code `62f7cb35c1da` · 12 lines · SHA-256 `2f1538aaeb1b4a0e18408f762b1265f315f726f43738fd3620c09af0962afbb4`

```
$ cd /tmp/aiops-141-r1/copies/s2 && bash sim/tools/host_checks.sh sim/tests/unit/pop/test_pop_crosscheck.py --tb=no -rs

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
All checks passed!
........................................................................ [ 20%]
........................................................................ [ 41%]
........................................................................ [ 61%]
........................................................................ [ 82%]
............................................................s..          [100%]
=========================== short test summary info ============================
SKIPPED [1] sim/tests/unit/pop/test_pop_crosscheck.py:2894: needs the repository's scenarios/ (the image has sim/ only)
350 passed, 1 skipped in 8.93s
```
<!-- /evidence E8 -->

<!-- evidence E9 -->
**E9: exit 1** · 2027-01-01 19:33:49 UTC · 0 s · commit `756ee8279d57` · code `62f7cb35c1da` · 3 lines · SHA-256 `331f388b08ad1a031a975aa395d594d893881454b594ab9693066d4e2e97772c`

```
$ diff -r -x __pycache__ -x .pytest_cache -x .ruff_cache -x simkit.egg-info sim /tmp/aiops-141-r1/copies/m1/sim
diff -r -x __pycache__ -x .pytest_cache -x .ruff_cache -x simkit.egg-info sim/tools/pop_crosscheck.py /tmp/aiops-141-r1/copies/m1/sim/tools/pop_crosscheck.py
369a370
>         pq.ParquetFile(path).close()
```
<!-- /evidence E9 -->

<!-- evidence E10 -->
**E10: exit 1** · 2027-01-01 19:33:55 UTC · 17 s · commit `756ee8279d57` · code `62f7cb35c1da` · 39 lines · SHA-256 `6ba8e82d6e0f079adcde0d6173e896ba99b61826366c3867e0bd7dc7a6bf8bb0`

```
$ cd /tmp/aiops-141-r1/copies/m1 && bash sim/tools/host_checks.sh sim/tests/unit/pop/test_pop_crosscheck.py --tb=no -rf

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
All checks passed!
...........F.FFFFFFFF.....F........................................FFFFF [ 20%]
FFFFFFFFFFFFF........................................................... [ 41%]
........................................................................ [ 61%]
........................................................................ [ 82%]
...............................................................          [100%]
=========================== short test summary info ============================
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_the_source_imports_only_the_standard_library_pyarrow_and_yaml_and_takes_no_other_reading_route
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_hashes_first_no_parquet_reader_is_called_and_nothing_is_written_when[third_file_is_missing-values]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_hashes_first_no_parquet_reader_is_called_and_nothing_is_written_when[third_file_is_missing-compare]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_hashes_first_no_parquet_reader_is_called_and_nothing_is_written_when[third_file_is_a_folder-values]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_hashes_first_no_parquet_reader_is_called_and_nothing_is_written_when[third_file_is_a_folder-compare]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_hashes_first_no_parquet_reader_is_called_and_nothing_is_written_when[third_file_has_another_size-values]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_hashes_first_no_parquet_reader_is_called_and_nothing_is_written_when[third_file_has_another_size-compare]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_hashes_first_no_parquet_reader_is_called_and_nothing_is_written_when[third_file_has_another_sha256-values]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_hashes_first_no_parquet_reader_is_called_and_nothing_is_written_when[third_file_has_another_sha256-compare]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_every_reading_call_names_its_columns_the_six_for_the_dataset_and_the_five_for_persons
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_a_file_with_the_pinned_hash_that_is_no_parquet_file_exits_2[values]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_a_file_with_the_pinned_hash_that_is_no_parquet_file_exits_2[compare]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_a_file_with_the_pinned_hash_whose_end_is_not_a_parquet_files_exits_2_and_is_named_without_its_bytes[another_magic-values]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_a_file_with_the_pinned_hash_whose_end_is_not_a_parquet_files_exits_2_and_is_named_without_its_bytes[another_magic-compare]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_a_file_with_the_pinned_hash_whose_end_is_not_a_parquet_files_exits_2_and_is_named_without_its_bytes[an_encrypted_footers_magic-values]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_a_file_with_the_pinned_hash_whose_end_is_not_a_parquet_files_exits_2_and_is_named_without_its_bytes[an_encrypted_footers_magic-compare]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_a_file_with_the_pinned_hash_whose_end_is_not_a_parquet_files_exits_2_and_is_named_without_its_bytes[9_bytes-values]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_a_file_with_the_pinned_hash_whose_end_is_not_a_parquet_files_exits_2_and_is_named_without_its_bytes[9_bytes-compare]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_a_file_with_the_pinned_hash_whose_end_is_not_a_parquet_files_exits_2_and_is_named_without_its_bytes[11_bytes_that_begin_and_end_with_par1-values]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_a_file_with_the_pinned_hash_whose_end_is_not_a_parquet_files_exits_2_and_is_named_without_its_bytes[11_bytes_that_begin_and_end_with_par1-compare]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_a_file_with_the_pinned_hash_whose_end_is_not_a_parquet_files_exits_2_and_is_named_without_its_bytes[12_bytes_and_a_footer_of_no_byte-values]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_a_file_with_the_pinned_hash_whose_end_is_not_a_parquet_files_exits_2_and_is_named_without_its_bytes[12_bytes_and_a_footer_of_no_byte-compare]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_a_file_with_the_pinned_hash_whose_end_is_not_a_parquet_files_exits_2_and_is_named_without_its_bytes[a_footer_length_one_byte_too_long-values]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_a_file_with_the_pinned_hash_whose_end_is_not_a_parquet_files_exits_2_and_is_named_without_its_bytes[a_footer_length_one_byte_too_long-compare]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_a_file_with_the_pinned_hash_whose_end_is_not_a_parquet_files_exits_2_and_is_named_without_its_bytes[a_footer_length_of_4_gib_less_1-values]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_a_file_with_the_pinned_hash_whose_end_is_not_a_parquet_files_exits_2_and_is_named_without_its_bytes[a_footer_length_of_4_gib_less_1-compare]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_a_file_with_the_pinned_hash_whose_end_is_not_a_parquet_files_exits_2_and_is_named_without_its_bytes[a_footer_of_garbage-values]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_a_file_with_the_pinned_hash_whose_end_is_not_a_parquet_files_exits_2_and_is_named_without_its_bytes[a_footer_of_garbage-compare]
28 failed, 323 passed in 8.86s
```
<!-- /evidence E10 -->

<!-- evidence E11 -->
**E11: exit 1** · 2027-01-01 19:34:18 UTC · 0 s · commit `756ee8279d57` · code `62f7cb35c1da` · 5 lines · SHA-256 `5370df251e29b63945a477cd5ae4153fe5257075aa879a6bd674d5507e66fdb4`

```
$ diff -r -x __pycache__ -x .pytest_cache -x .ruff_cache -x simkit.egg-info sim /tmp/aiops-141-r1/copies/m2/sim
diff -r -x __pycache__ -x .pytest_cache -x .ruff_cache -x simkit.egg-info sim/tools/pop_crosscheck.py /tmp/aiops-141-r1/copies/m2/sim/tools/pop_crosscheck.py
513c513
<             read = parquet.read(columns=list(DATASET_COLUMNS), use_threads=False)
---
>             read = parquet.read()
```
<!-- /evidence E11 -->

<!-- evidence E12 -->
**E12: exit 1** · 2027-01-01 19:34:23 UTC · 17 s · commit `756ee8279d57` · code `62f7cb35c1da` · 24 lines · SHA-256 `b069debe921e55bccfcbbc60b1cfa39a5d08851ba25b6cc5667dd5af9cd22132`

```
$ cd /tmp/aiops-141-r1/copies/m2 && bash sim/tools/host_checks.sh sim/tests/unit/pop/test_pop_crosscheck.py --tb=no -rf

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
All checks passed!
...........F..............F.......................FF.....FFFFFFFFF...... [ 20%]
........................................................................ [ 41%]
........................................................................ [ 61%]
........................................................................ [ 82%]
...............................................................          [100%]
=========================== short test summary info ============================
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_the_source_imports_only_the_standard_library_pyarrow_and_yaml_and_takes_no_other_reading_route
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_every_reading_call_names_its_columns_the_six_for_the_dataset_and_the_five_for_persons
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_a_file_whose_marker_column_cannot_be_decoded_is_still_read_for_its_six
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_measured_which_bytes_an_open_and_a_read_of_the_six_ask_for
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_the_tools_own_reads_are_the_last_8_bytes_the_footer_and_the_six_columns_pages[a-file-shorter-than-64-kib]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_the_tools_own_reads_are_the_last_8_bytes_the_footer_and_the_six_columns_pages[b-markers-between-two-of-the-six]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_the_tools_own_reads_are_the_last_8_bytes_the_footer_and_the_six_columns_pages[c-markers-last-and-the-64-kib-before-the-footer-are-theirs]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_through_a_step_the_tools_own_reads_of_each_of_the_three_files_are_the_last_8_bytes_the_footer_and_the_six[a-file-shorter-than-64-kib-values]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_through_a_step_the_tools_own_reads_of_each_of_the_three_files_are_the_last_8_bytes_the_footer_and_the_six[a-file-shorter-than-64-kib-compare]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_through_a_step_the_tools_own_reads_of_each_of_the_three_files_are_the_last_8_bytes_the_footer_and_the_six[b-markers-between-two-of-the-six-values]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_through_a_step_the_tools_own_reads_of_each_of_the_three_files_are_the_last_8_bytes_the_footer_and_the_six[b-markers-between-two-of-the-six-compare]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_through_a_step_the_tools_own_reads_of_each_of_the_three_files_are_the_last_8_bytes_the_footer_and_the_six[c-markers-last-and-the-64-kib-before-the-footer-are-theirs-values]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_through_a_step_the_tools_own_reads_of_each_of_the_three_files_are_the_last_8_bytes_the_footer_and_the_six[c-markers-last-and-the-64-kib-before-the-footer-are-theirs-compare]
13 failed, 338 passed in 8.88s
```
<!-- /evidence E12 -->

<!-- evidence E13 -->
**E13: exit 1** · 2027-01-01 19:34:47 UTC · 0 s · commit `756ee8279d57` · code `62f7cb35c1da` · 5 lines · SHA-256 `6f4480cf10d397309f72e1cf2e2c1d02ba77823dac61bc5d49ab8df9696a5c3b`

```
$ diff -r -x __pycache__ -x .pytest_cache -x .ruff_cache -x simkit.egg-info sim /tmp/aiops-141-r1/copies/m3/sim
diff -r -x __pycache__ -x .pytest_cache -x .ruff_cache -x simkit.egg-info sim/tools/pop_crosscheck.py /tmp/aiops-141-r1/copies/m3/sim/tools/pop_crosscheck.py
513c513
<             read = parquet.read(columns=list(DATASET_COLUMNS), use_threads=False)
---
>             read = parquet.read(columns=[*DATASET_COLUMNS, "uuid"], use_threads=False)
```
<!-- /evidence E13 -->

<!-- evidence E14 -->
**E14: exit 1** · 2027-01-01 19:34:52 UTC · 18 s · commit `756ee8279d57` · code `62f7cb35c1da` · 12 lines · SHA-256 `9c00ef8bd8c4fad24a378ab6f0389c26261dee73178314f74627eccb000163f7`

```
$ cd /tmp/aiops-141-r1/copies/m3 && bash sim/tools/host_checks.sh sim/tests/unit/pop/test_pop_crosscheck.py --tb=no -rf

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
All checks passed!
..........................F............................................. [ 20%]
........................................................................ [ 41%]
........................................................................ [ 61%]
........................................................................ [ 82%]
...............................................................          [100%]
=========================== short test summary info ============================
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_every_reading_call_names_its_columns_the_six_for_the_dataset_and_the_five_for_persons
1 failed, 350 passed in 8.85s
```
<!-- /evidence E14 -->

<!-- evidence E15 -->
**E15: exit 1** · 2027-01-01 19:35:15 UTC · 0 s · commit `756ee8279d57` · code `62f7cb35c1da` · 5 lines · SHA-256 `82155e11bc315b8ab8f5fb9a789752a69281944f3c09ec634981f45630cfa88c`

```
$ diff -r -x __pycache__ -x .pytest_cache -x .ruff_cache -x simkit.egg-info sim /tmp/aiops-141-r1/copies/m4/sim
diff -r -x __pycache__ -x .pytest_cache -x .ruff_cache -x simkit.egg-info sim/tools/pop_crosscheck.py /tmp/aiops-141-r1/copies/m4/sim/tools/pop_crosscheck.py
129c129
<     return entries.get(value, _NO_ENTRY)
---
>     return entries.get(value.strip() if isinstance(value, str) else value, _NO_ENTRY)
```
<!-- /evidence E15 -->

<!-- evidence E16 -->
**E16: exit 1** · 2027-01-01 19:35:20 UTC · 18 s · commit `756ee8279d57` · code `62f7cb35c1da` · 13 lines · SHA-256 `3eb2551917b5a28c02ff2d1e6b8c54e0594d2fe513ae1c153a7a64b06308c636`

```
$ cd /tmp/aiops-141-r1/copies/m4 && bash sim/tools/host_checks.sh sim/tests/unit/pop/test_pop_crosscheck.py --tb=no -rf

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
All checks passed!
........................................................................ [ 20%]
........................................................................ [ 41%]
.........................................FF............................. [ 61%]
........................................................................ [ 82%]
...............................................................          [100%]
=========================== short test summary info ============================
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_a_value_that_differs_only_by_case_or_by_a_blank_is_another_value[check-maps]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_a_value_that_differs_only_by_case_or_by_a_blank_is_another_value[compare]
2 failed, 349 passed in 8.81s
```
<!-- /evidence E16 -->

<!-- evidence E17 -->
**E17: exit 1** · 2027-01-01 19:35:43 UTC · 0 s · commit `756ee8279d57` · code `62f7cb35c1da` · 9 lines · SHA-256 `fc9e76fd0cf0c99e84806022da03f428ca734fdec31c8845b84c46d3237fb0f9`

```
$ diff -r -x __pycache__ -x .pytest_cache -x .ruff_cache -x simkit.egg-info sim /tmp/aiops-141-r1/copies/m5/sim
diff -r -x __pycache__ -x .pytest_cache -x .ruff_cache -x simkit.egg-info sim/tools/pop_crosscheck.py /tmp/aiops-141-r1/copies/m5/sim/tools/pop_crosscheck.py
37c37
< from decimal import ROUND_HALF_UP, Decimal
---
> from decimal import ROUND_HALF_EVEN, Decimal
113c113
<     return str((Decimal(count) * 100 / Decimal(of)).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))
---
>     return str((Decimal(count) * 100 / Decimal(of)).quantize(Decimal("0.1"), rounding=ROUND_HALF_EVEN))
```
<!-- /evidence E17 -->

<!-- evidence E18 -->
**E18: exit 1** · 2027-01-01 19:35:49 UTC · 17 s · commit `756ee8279d57` · code `62f7cb35c1da` · 14 lines · SHA-256 `c876377b9cf49d803a196563d90a8d5a824302d2c7188f61452bc31b0028a547`

```
$ cd /tmp/aiops-141-r1/copies/m5 && bash sim/tools/host_checks.sh sim/tests/unit/pop/test_pop_crosscheck.py --tb=no -rf

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
All checks passed!
..FF.................................................................... [ 20%]
........................................................................ [ 41%]
...........................................................F............ [ 61%]
........................................................................ [ 82%]
...............................................................          [100%]
=========================== short test summary info ============================
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_a_share_is_a_percentage_with_one_decimal_rounded_half_up[1-400-0.3]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_a_share_is_a_percentage_with_one_decimal_rounded_half_up[1-2000-0.1]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_1_of_400_is_printed_as_0_3_in_both_files
3 failed, 348 passed in 8.80s
```
<!-- /evidence E18 -->

<!-- evidence E19 -->
**E19: exit 1** · 2027-01-01 19:36:11 UTC · 0 s · commit `756ee8279d57` · code `62f7cb35c1da` · 4 lines · SHA-256 `fbd2e75fecb763e3cf772bbd08de433145d8269d0c0d4f2aa0e10e6959091455`

```
$ diff -r -x __pycache__ -x .pytest_cache -x .ruff_cache -x simkit.egg-info sim /tmp/aiops-141-r1/copies/m6/sim
diff -r -x __pycache__ -x .pytest_cache -x .ruff_cache -x simkit.egg-info sim/tools/pop_crosscheck.py /tmp/aiops-141-r1/copies/m6/sim/tools/pop_crosscheck.py
646a647,648
>                 if group == LEFT_OUT_GROUPS[0]:
>                     self.job_of[line] += rows
```
<!-- /evidence E19 -->

<!-- evidence E20 -->
**E20: exit 1** · 2027-01-01 19:36:16 UTC · 17 s · commit `756ee8279d57` · code `62f7cb35c1da` · 15 lines · SHA-256 `0cd801d456a16bf247ebdc584bf3856c9a9a28b78634dc59bdb21485ea8f7031`

```
$ cd /tmp/aiops-141-r1/copies/m6 && bash sim/tools/host_checks.sh sim/tests/unit/pop/test_pop_crosscheck.py --tb=no -rf

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
All checks passed!
..............................................FF........................ [ 20%]
........................................................................ [ 41%]
...........................................F..........F................. [ 61%]
........................................................................ [ 82%]
...............................................................          [100%]
=========================== short test summary info ============================
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_both_text_types_a_dictionary_of_text_and_every_integer_type_pass_and_are_listed_as_the_file_gives_them
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_files_whose_name_columns_differ_in_type_count_together_one_value_with_the_sum_of_its_rows
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_an_entry_that_matches_no_row_is_printed_in_both_report_files_and_not_refused
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_the_report_of_the_hand_counted_tables_is_exactly_this
4 failed, 347 passed in 8.83s
```
<!-- /evidence E20 -->

<!-- evidence E21 -->
**E21: exit 1** · 2027-01-01 19:36:39 UTC · 0 s · commit `756ee8279d57` · code `62f7cb35c1da` · 5 lines · SHA-256 `0bf10a33452ba717c4ecab2c3fa93e2a623855e7a511973ff20aff48c89cabca`

```
$ diff -r -x __pycache__ -x .pytest_cache -x .ruff_cache -x simkit.egg-info sim /tmp/aiops-141-r1/copies/m7/sim
diff -r -x __pycache__ -x .pytest_cache -x .ruff_cache -x simkit.egg-info sim/tools/pop_crosscheck.py /tmp/aiops-141-r1/copies/m7/sim/tools/pop_crosscheck.py
123c123
<     return AGE_BANDS[(age - AGE_FIRST) // 5]
---
>     return AGE_BANDS[min((age - AGE_FIRST + 1) // 5, len(AGE_BANDS) - 1)]
```
<!-- /evidence E21 -->

<!-- evidence E22 -->
**E22: exit 1** · 2027-01-01 19:36:46 UTC · 18 s · commit `756ee8279d57` · code `62f7cb35c1da` · 20 lines · SHA-256 `9ce5f2e1977fbadcb274440229f5f8accf1b865a5842ef17dc825d93e6c145f0`

```
$ cd /tmp/aiops-141-r1/copies/m7 && bash sim/tools/host_checks.sh sim/tests/unit/pop/test_pop_crosscheck.py --tb=no -rf

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
All checks passed!
..............................................FF..F..................... [ 20%]
.........................F.............................................. [ 41%]
...........................................F..........F.F............... [ 61%]
..........F............................................................. [ 82%]
........................................................F......          [100%]
=========================== short test summary info ============================
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_both_text_types_a_dictionary_of_text_and_every_integer_type_pass_and_are_listed_as_the_file_gives_them
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_files_whose_name_columns_differ_in_type_count_together_one_value_with_the_sum_of_its_rows
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_a_file_whose_marker_column_cannot_be_decoded_is_still_read_for_its_six
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_19_and_20_24_and_25_64_and_65_fall_on_different_sides
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_an_entry_that_matches_no_row_is_printed_in_both_report_files_and_not_refused
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_the_report_of_the_hand_counted_tables_is_exactly_this
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_crosscheck_md_has_the_sentences_the_counts_and_the_same_numbers_as_the_json
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_end_to_end_on_the_synthetic_region_our_side_equals_persons_parquet_as_the_test_reads_it
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_the_command_line_runs_the_three_steps_and_exits_0
9 failed, 342 passed in 8.81s
```
<!-- /evidence E22 -->

<!-- evidence E23 -->
**E23: exit 1** · 2027-01-01 19:37:09 UTC · 0 s · commit `756ee8279d57` · code `62f7cb35c1da` · 5 lines · SHA-256 `74eea2aedf0c34a50fe1bc97f269088885832ec73517c8b7ff685e8fe70359f8`

```
$ diff -r -x __pycache__ -x .pytest_cache -x .ruff_cache -x simkit.egg-info sim /tmp/aiops-141-r1/copies/m8/sim
diff -r -x __pycache__ -x .pytest_cache -x .ruff_cache -x simkit.egg-info sim/tools/pop_crosscheck.py /tmp/aiops-141-r1/copies/m8/sim/tools/pop_crosscheck.py
985c985
<     return 0  # THE exit code of `compare` (R7.5; D22): 0 whatever the two sides show
---
>     return int(any(item["population"]["share_percent"] != item["dataset"]["share_percent"] for item in report["job_mix"]))
```
<!-- /evidence E23 -->

<!-- evidence E24 -->
**E24: exit 1** · 2027-01-01 19:37:15 UTC · 17 s · commit `756ee8279d57` · code `62f7cb35c1da` · 41 lines · SHA-256 `0b5c8d143c123718da31f9a9c8860c05da01c033563d307319ca7a9d8ea1bb19`

```
$ cd /tmp/aiops-141-r1/copies/m8 && bash sim/tools/host_checks.sh sim/tests/unit/pop/test_pop_crosscheck.py --tb=no -rf

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
All checks passed!
......................F...FF..................FF.FF..........F.F.F...... [ 20%]
.........................F.............................................. [ 41%]
..............................F.F.F.F.F....F..........FFFFFFFFF......... [ 61%]
.......F..F..................F.......................................... [ 82%]
........................................................F......          [100%]
=========================== short test summary info ============================
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_on_a_good_run_each_file_is_opened_once_and_only_after_the_third_files_hash[compare]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_every_reading_call_names_its_columns_the_six_for_the_dataset_and_the_five_for_persons
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_the_marker_columns_reach_no_table_no_listing_no_report_and_no_output
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_both_text_types_a_dictionary_of_text_and_every_integer_type_pass_and_are_listed_as_the_file_gives_them
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_files_whose_name_columns_differ_in_type_count_together_one_value_with_the_sum_of_its_rows
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_a_marker_text_and_the_marker_columns_names_in_the_footer_reach_no_table_file_message_or_output
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_a_file_whose_marker_column_cannot_be_decoded_is_still_read_for_its_six
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_through_a_step_the_tools_own_reads_of_each_of_the_three_files_are_the_last_8_bytes_the_footer_and_the_six[a-file-shorter-than-64-kib-compare]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_through_a_step_the_tools_own_reads_of_each_of_the_three_files_are_the_last_8_bytes_the_footer_and_the_six[b-markers-between-two-of-the-six-compare]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_through_a_step_the_tools_own_reads_of_each_of_the_three_files_are_the_last_8_bytes_the_footer_and_the_six[c-markers-last-and-the-64-kib-before-the-footer-are-theirs-compare]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_19_and_20_24_and_25_64_and_65_fall_on_different_sides
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_an_occupation_that_occurs_only_in_rows_that_are_not_employed_needs_no_entry[compare]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_a_null_needs_an_entry_of_its_own[sex-null_row0-entry0-null (1 rows)-compare]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_a_null_needs_an_entry_of_its_own[labour_status-null_row1-entry1-null (1 rows)-compare]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_a_null_needs_an_entry_of_its_own[occupation-null_row2-entry2-null (1 rows)-compare]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_a_null_needs_an_entry_of_its_own[places-null_row3-entry3-state="INVENTED State A", district=null (1 rows)-compare]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_an_entry_that_matches_no_row_is_printed_in_both_report_files_and_not_refused
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_the_report_of_the_hand_counted_tables_is_exactly_this
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_every_share_stands_beside_both_counts_and_is_the_one_functions
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_crosscheck_md_has_the_sentences_the_counts_and_the_same_numbers_as_the_json
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_no_key_and_no_column_is_named_for_a_verdict_or_a_threshold
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_a_bar_in_a_value_is_escaped_in_crosscheck_md_and_every_row_of_a_table_keeps_its_cells
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_1_of_400_is_printed_as_0_3_in_both_files
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_two_runs_of_compare_write_the_same_bytes
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_two_sides_that_differ_in_every_share_exit_0
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_a_run_changes_no_file_of_the_bundle_and_none_of_the_dataset
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_the_unchanged_bad_row_is_fine
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_end_to_end_on_the_synthetic_region_our_side_equals_persons_parquet_as_the_test_reads_it
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_an_out_that_is_an_empty_folder_or_a_deep_absent_one_is_used[compare]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_the_command_line_runs_the_three_steps_and_exits_0
30 failed, 321 passed in 8.75s
```
<!-- /evidence E24 -->

<!-- evidence E25 -->
**E25: exit 1** · 2027-01-01 19:37:38 UTC · 0 s · commit `756ee8279d57` · code `62f7cb35c1da` · 4 lines · SHA-256 `19f170aaf4f3cb26a02967cb98fbb7f4512b573f32f084a07257783de45d5165`

```
$ diff -r -x __pycache__ -x .pytest_cache -x .ruff_cache -x simkit.egg-info sim /tmp/aiops-141-r1/copies/m9/sim
diff -r -x __pycache__ -x .pytest_cache -x .ruff_cache -x simkit.egg-info sim/tools/pop_crosscheck.py /tmp/aiops-141-r1/copies/m9/sim/tools/pop_crosscheck.py
388,389d387
<             if any(resolved.iterdir()):  # THE --out emptiness check
<                 raise Stop(2, f"--out {out_text}: is not empty; the tool never overwrites, name another folder")
```
<!-- /evidence E25 -->

<!-- evidence E26 -->
**E26: exit 1** · 2027-01-01 19:37:43 UTC · 17 s · commit `756ee8279d57` · code `62f7cb35c1da` · 14 lines · SHA-256 `d3ca150a765041148b1303fcfedf8c4e0fc1ae3321d53a0aed7f97a1b58f7cd4`

```
$ cd /tmp/aiops-141-r1/copies/m9 && bash sim/tools/host_checks.sh sim/tests/unit/pop/test_pop_crosscheck.py --tb=no -rf

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
All checks passed!
.......................F................................................ [ 20%]
........................................................................ [ 41%]
........................................................................ [ 61%]
..........................FF............................................ [ 82%]
...............................................................          [100%]
=========================== short test summary info ============================
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_the_settings_file_is_checked_before_the_files_and_the_files_before_the_rest[values]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_an_out_that_is_not_empty_is_refused[values]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_an_out_that_is_not_empty_is_refused[compare]
3 failed, 348 passed in 8.77s
```
<!-- /evidence E26 -->

<!-- evidence E27 -->
**E27: exit 1** · 2027-01-01 19:38:05 UTC · 0 s · commit `756ee8279d57` · code `62f7cb35c1da` · 5 lines · SHA-256 `6f1d8bac702e3b440a2ca7818f44561203b8bb6fc671a634e632729bcca4da6d`

```
$ diff -r -x __pycache__ -x .pytest_cache -x .ruff_cache -x simkit.egg-info sim /tmp/aiops-141-r1/copies/m10/sim
diff -r -x __pycache__ -x .pytest_cache -x .ruff_cache -x simkit.egg-info sim/tools/pop_crosscheck.py /tmp/aiops-141-r1/copies/m10/sim/tools/pop_crosscheck.py
717c717
<         if sha != recorded[name]:
---
>         if sha != recorded[name] and name != "persons.parquet":
```
<!-- /evidence E27 -->

<!-- evidence E28 -->
**E28: exit 1** · 2027-01-01 19:38:11 UTC · 18 s · commit `756ee8279d57` · code `62f7cb35c1da` · 12 lines · SHA-256 `b27ce901611c8d0242860440cfd90d97004cb8643ecbb8d9426f88a7ae2b1f2a`

```
$ cd /tmp/aiops-141-r1/copies/m10 && bash sim/tools/host_checks.sh sim/tests/unit/pop/test_pop_crosscheck.py --tb=no -rf

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
All checks passed!
........................................................................ [ 20%]
........................................................................ [ 41%]
...............................................................F........ [ 61%]
........................................................................ [ 82%]
...............................................................          [100%]
=========================== short test summary info ============================
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_a_persons_parquet_that_does_not_match_its_manifest_is_refused_with_both_hashes
1 failed, 350 passed in 8.84s
```
<!-- /evidence E28 -->

<!-- evidence E29 -->
**E29: exit 1** · 2027-01-01 19:38:34 UTC · 0 s · commit `756ee8279d57` · code `62f7cb35c1da` · 5 lines · SHA-256 `7b86c42b303c3b74f48d903e147c6b11b2c5e18a4410b0db2f505c0d88018a51`

```
$ diff -r -x __pycache__ -x .pytest_cache -x .ruff_cache -x simkit.egg-info sim /tmp/aiops-141-r1/copies/m11/sim
diff -r -x __pycache__ -x .pytest_cache -x .ruff_cache -x simkit.egg-info sim/tools/pop_crosscheck.py /tmp/aiops-141-r1/copies/m11/sim/tools/pop_crosscheck.py
976c976
<         raise Stop(2, _listed("rows of the dataset have no age:", without_age))
---
>         dataset.groups = Counter({key: rows for key, rows in dataset.groups.items() if key[1] is not None})
```
<!-- /evidence E29 -->

<!-- evidence E30 -->
**E30: exit 1** · 2027-01-01 19:38:40 UTC · 17 s · commit `756ee8279d57` · code `62f7cb35c1da` · 12 lines · SHA-256 `d2d272ded72db10656f784a11cfadd05075c619979af6100c9dbd7f1696126e5`

```
$ cd /tmp/aiops-141-r1/copies/m11 && bash sim/tools/host_checks.sh sim/tests/unit/pop/test_pop_crosscheck.py --tb=no -rf

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
All checks passed!
........................................................................ [ 20%]
.......................F................................................ [ 41%]
........................................................................ [ 61%]
........................................................................ [ 82%]
...............................................................          [100%]
=========================== short test summary info ============================
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_a_null_age_stops_compare_and_names_each_file_and_its_number_of_rows
1 failed, 350 passed in 8.84s
```
<!-- /evidence E30 -->

<!-- evidence E31 -->
**E31: exit 1** · 2027-01-01 19:39:02 UTC · 0 s · commit `756ee8279d57` · code `62f7cb35c1da` · 3 lines · SHA-256 `461f282e72e5eef02d3e70116f719eef05c2b6d40810d2312c2f4bf233fed8a1`

```
$ diff -r -x __pycache__ -x .pytest_cache -x .ruff_cache -x simkit.egg-info sim /tmp/aiops-141-r1/copies/m12/sim
diff -r -x __pycache__ -x .pytest_cache -x .ruff_cache -x simkit.egg-info sim/tools/pop_crosscheck.py /tmp/aiops-141-r1/copies/m12/sim/tools/pop_crosscheck.py
813a814
>         "difference": [],
```
<!-- /evidence E31 -->

<!-- evidence E32 -->
**E32: exit 1** · 2027-01-01 19:39:07 UTC · 18 s · commit `756ee8279d57` · code `62f7cb35c1da` · 13 lines · SHA-256 `76dde063baf725bf5012d3e09f149a313c11558ae0635e7f26dfcdb93c5d826c`

```
$ cd /tmp/aiops-141-r1/copies/m12 && bash sim/tools/host_checks.sh sim/tests/unit/pop/test_pop_crosscheck.py --tb=no -rf

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
All checks passed!
........................................................................ [ 20%]
........................................................................ [ 41%]
......................................................F..F.............. [ 61%]
........................................................................ [ 82%]
...............................................................          [100%]
=========================== short test summary info ============================
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_the_report_of_the_hand_counted_tables_is_exactly_this
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_no_key_and_no_column_is_named_for_a_verdict_or_a_threshold
2 failed, 349 passed in 8.84s
```
<!-- /evidence E32 -->

<!-- evidence E33 -->
**E33: exit 1** · 2027-01-01 19:39:31 UTC · 0 s · commit `756ee8279d57` · code `62f7cb35c1da` · 1 line · SHA-256 `d2895ff6b00a83ffcacf9359c6e1b41ea4184c366651a73fe878768de711ec72`

```
$ diff -r -x __pycache__ -x .pytest_cache -x .ruff_cache -x simkit.egg-info sim /tmp/aiops-141-r1/copies/s1/sim
Only in sim/tools: pop_crosscheck.py
```
<!-- /evidence E33 -->

<!-- evidence E34 -->
**E34: exit 0** · 2027-01-01 19:39:36 UTC · 0 s · commit `756ee8279d57` · code `62f7cb35c1da` · 1 line · SHA-256 `95ff8959f8869c1d1967549df5fcfc661f51e4c0aea5ec69731a60db5ce29f3b`

```
$ diff -r -x __pycache__ -x .pytest_cache -x .ruff_cache -x simkit.egg-info sim /tmp/aiops-141-r1/copies/s2/sim && ls /tmp/aiops-141-r1/copies/s2
sim
```
<!-- /evidence E34 -->

<!-- evidence E35 -->
**E35: exit 1** · 2027-01-01 19:39:42 UTC · 0 s · commit `756ee8279d57` · code `62f7cb35c1da` · 5 lines · SHA-256 `388418cb9ac69d19cec6657a60f509ebf33689e982791486d7cb3cab9f02082c`

```
$ diff -r -x __pycache__ -x .pytest_cache -x .ruff_cache -x simkit.egg-info sim /tmp/aiops-141-r1/copies/m13/sim
diff -r -x __pycache__ -x .pytest_cache -x .ruff_cache -x simkit.egg-info sim/tools/pop_crosscheck.py /tmp/aiops-141-r1/copies/m13/sim/tools/pop_crosscheck.py
494c494
<             parquet = pq.ParquetFile(file, metadata=metadata, pre_buffer=False)
---
>             parquet = pq.ParquetFile(file, metadata=metadata)
```
<!-- /evidence E35 -->

<!-- evidence E36 -->
**E36: exit 1** · 2027-01-01 19:39:49 UTC · 18 s · commit `756ee8279d57` · code `62f7cb35c1da` · 23 lines · SHA-256 `7ac9697303e953cf58e24d598ed169f570c39235f27b4abe1174bc051f2ede7b`

```
$ cd /tmp/aiops-141-r1/copies/m13 && bash sim/tools/host_checks.sh sim/tests/unit/pop/test_pop_crosscheck.py --tb=no -rf

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
All checks passed!
...........F..............F........................F.....FFFFFFFFF...... [ 20%]
........................................................................ [ 41%]
........................................................................ [ 61%]
........................................................................ [ 82%]
...............................................................          [100%]
=========================== short test summary info ============================
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_the_source_imports_only_the_standard_library_pyarrow_and_yaml_and_takes_no_other_reading_route
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_every_reading_call_names_its_columns_the_six_for_the_dataset_and_the_five_for_persons
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_measured_which_bytes_an_open_and_a_read_of_the_six_ask_for
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_the_tools_own_reads_are_the_last_8_bytes_the_footer_and_the_six_columns_pages[a-file-shorter-than-64-kib]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_the_tools_own_reads_are_the_last_8_bytes_the_footer_and_the_six_columns_pages[b-markers-between-two-of-the-six]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_the_tools_own_reads_are_the_last_8_bytes_the_footer_and_the_six_columns_pages[c-markers-last-and-the-64-kib-before-the-footer-are-theirs]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_through_a_step_the_tools_own_reads_of_each_of_the_three_files_are_the_last_8_bytes_the_footer_and_the_six[a-file-shorter-than-64-kib-values]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_through_a_step_the_tools_own_reads_of_each_of_the_three_files_are_the_last_8_bytes_the_footer_and_the_six[a-file-shorter-than-64-kib-compare]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_through_a_step_the_tools_own_reads_of_each_of_the_three_files_are_the_last_8_bytes_the_footer_and_the_six[b-markers-between-two-of-the-six-values]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_through_a_step_the_tools_own_reads_of_each_of_the_three_files_are_the_last_8_bytes_the_footer_and_the_six[b-markers-between-two-of-the-six-compare]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_through_a_step_the_tools_own_reads_of_each_of_the_three_files_are_the_last_8_bytes_the_footer_and_the_six[c-markers-last-and-the-64-kib-before-the-footer-are-theirs-values]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_through_a_step_the_tools_own_reads_of_each_of_the_three_files_are_the_last_8_bytes_the_footer_and_the_six[c-markers-last-and-the-64-kib-before-the-footer-are-theirs-compare]
12 failed, 339 passed in 8.90s
```
<!-- /evidence E36 -->

<!-- evidence E37 -->
**E37: exit 1** · 2027-01-01 19:40:12 UTC · 0 s · commit `756ee8279d57` · code `62f7cb35c1da` · 9 lines · SHA-256 `17abbb700dbbe6b4dc2ec82b310754874e0842503424d90fcc7fd8c4371cd118`

```
$ diff -r -x __pycache__ -x .pytest_cache -x .ruff_cache -x simkit.egg-info sim /tmp/aiops-141-r1/copies/m14b/sim
diff -r -x __pycache__ -x .pytest_cache -x .ruff_cache -x simkit.egg-info sim/tools/pop_crosscheck.py /tmp/aiops-141-r1/copies/m14b/sim/tools/pop_crosscheck.py
492c492
<             metadata = pq.read_metadata(pa.BufferReader(footer + last))
---
>             pq.read_metadata(pa.BufferReader(footer + last))
494c494
<             parquet = pq.ParquetFile(file, metadata=metadata, pre_buffer=False)
---
>             parquet = pq.ParquetFile(file, pre_buffer=False)
```
<!-- /evidence E37 -->

<!-- evidence E38 -->
**E38: exit 1** · 2027-01-01 19:40:20 UTC · 18 s · commit `756ee8279d57` · code `62f7cb35c1da` · 23 lines · SHA-256 `6dfd177b0452fb945159849b53a8be0937fa43ebc85c0e970491e6901f01195c`

```
$ cd /tmp/aiops-141-r1/copies/m14b && bash sim/tools/host_checks.sh sim/tests/unit/pop/test_pop_crosscheck.py --tb=no -rf

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
All checks passed!
...........F..............F........................F.....FFFFFFFFF...... [ 20%]
........................................................................ [ 41%]
........................................................................ [ 61%]
........................................................................ [ 82%]
...............................................................          [100%]
=========================== short test summary info ============================
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_the_source_imports_only_the_standard_library_pyarrow_and_yaml_and_takes_no_other_reading_route
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_every_reading_call_names_its_columns_the_six_for_the_dataset_and_the_five_for_persons
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_measured_which_bytes_an_open_and_a_read_of_the_six_ask_for
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_the_tools_own_reads_are_the_last_8_bytes_the_footer_and_the_six_columns_pages[a-file-shorter-than-64-kib]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_the_tools_own_reads_are_the_last_8_bytes_the_footer_and_the_six_columns_pages[b-markers-between-two-of-the-six]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_the_tools_own_reads_are_the_last_8_bytes_the_footer_and_the_six_columns_pages[c-markers-last-and-the-64-kib-before-the-footer-are-theirs]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_through_a_step_the_tools_own_reads_of_each_of_the_three_files_are_the_last_8_bytes_the_footer_and_the_six[a-file-shorter-than-64-kib-values]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_through_a_step_the_tools_own_reads_of_each_of_the_three_files_are_the_last_8_bytes_the_footer_and_the_six[a-file-shorter-than-64-kib-compare]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_through_a_step_the_tools_own_reads_of_each_of_the_three_files_are_the_last_8_bytes_the_footer_and_the_six[b-markers-between-two-of-the-six-values]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_through_a_step_the_tools_own_reads_of_each_of_the_three_files_are_the_last_8_bytes_the_footer_and_the_six[b-markers-between-two-of-the-six-compare]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_through_a_step_the_tools_own_reads_of_each_of_the_three_files_are_the_last_8_bytes_the_footer_and_the_six[c-markers-last-and-the-64-kib-before-the-footer-are-theirs-values]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_through_a_step_the_tools_own_reads_of_each_of_the_three_files_are_the_last_8_bytes_the_footer_and_the_six[c-markers-last-and-the-64-kib-before-the-footer-are-theirs-compare]
12 failed, 339 passed in 8.82s
```
<!-- /evidence E38 -->

<!-- evidence E39 -->
**E39: exit 0** · 2027-01-01 19:40:44 UTC · 0 s · commit `756ee8279d57` · code `62f7cb35c1da` · 8 lines · SHA-256 `498fb40a6e00c52b91b7e01362154d96868f4cc9200a1f535aefd5ffb0566570`

```
$ sha256sum sim/tools/pop_crosscheck.py sim/tools/pop_crosscheck.yaml sim/tests/unit/pop/test_pop_crosscheck.py && git status --short --untracked-files=all
4e56cda725a31e63df321f2baa1b2084bcf8981e5da37b16b19fa9aab3a37060  sim/tools/pop_crosscheck.py
e7cb44acce097f1bccaf87b58a14e1fbc4c5b5c2156a1ce5835820e8d9224709  sim/tools/pop_crosscheck.yaml
dfbfcbe7f65fd90616b37417d760e3d9ab73371b10c36144de441d3340057789  sim/tests/unit/pop/test_pop_crosscheck.py
 M docs/50-implementations/m5a-population.md
 M docs/60-evidence/m5a-population.md
?? sim/tests/unit/pop/test_pop_crosscheck.py
?? sim/tools/pop_crosscheck.py
?? sim/tools/pop_crosscheck.yaml
```
<!-- /evidence E39 -->

The 39 commands above were then run again, in the same order, as the entries that follow. One result of the first pass had come out differently from what `docs/50-implementations/m5a-population.md`, section "Task 16", said beforehand: the run in the copy `m2` showed 13 failed tests where a dry run had shown 14. That section was corrected and says why, the copy `m2` was made again with one change, and by the ticket's rule every command was run again. The section names the entries of this second pass.

<!-- evidence E40 -->
**E40: exit 0** · 2027-01-01 19:51:24 UTC · 0 s · commit `756ee8279d57` · code `62f7cb35c1da` · 6 lines · SHA-256 `fbd50829c4809e3120b6d14a7cff3fb9540b7d25c2b7676e04e7dcb1214b8ae3`

```
$ git rev-parse HEAD && git status --short --untracked-files=all
756ee8279d57f74f2bb5e7923dca433162f222c6
 M docs/50-implementations/m5a-population.md
 M docs/60-evidence/m5a-population.md
?? sim/tests/unit/pop/test_pop_crosscheck.py
?? sim/tools/pop_crosscheck.py
?? sim/tools/pop_crosscheck.yaml
```
<!-- /evidence E40 -->

<!-- evidence E41 -->
**E41: exit 0** · 2027-01-01 19:51:28 UTC · 18 s · commit `756ee8279d57` · code `62f7cb35c1da` · 10 lines · SHA-256 `b506d54b815ed93cb4c2c47b9fff41eadc1353c5653e7fbd988ef53f4930442c`

```
$ bash sim/tools/host_checks.sh sim/tests/unit/pop/test_pop_crosscheck.py

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
All checks passed!
........................................................................ [ 20%]
........................................................................ [ 41%]
........................................................................ [ 61%]
........................................................................ [ 82%]
...............................................................          [100%]
351 passed in 8.80s
```
<!-- /evidence E41 -->

<!-- evidence E42 -->
**E42: exit 0** · 2027-01-01 19:51:51 UTC · 82 s · commit `756ee8279d57` · code `62f7cb35c1da` · 27 lines, the last 20 shown · SHA-256 `945762e4828de45c404457bb933e79449bafcb813bcb52c7988cb4f4e6d8eccd`

```
$ bash sim/tools/host_checks.sh
........................................................................ [ 18%]
........................................................................ [ 22%]
........................................................................ [ 27%]
........................................................................ [ 32%]
........................................................................ [ 36%]
........................................................................ [ 41%]
........................................................................ [ 45%]
........................................................................ [ 50%]
........................................................................ [ 54%]
........................................................................ [ 59%]
........................................................................ [ 64%]
........................................................................ [ 68%]
........................................................................ [ 73%]
........................................................................ [ 77%]
........................................................................ [ 82%]
........................................................................ [ 86%]
........................................................................ [ 91%]
........................................................................ [ 96%]
...............................................................          [100%]
1575 passed, 126 deselected in 72.88s (0:01:12)
```
<!-- /evidence E42 -->

<!-- evidence E43 -->
**E43: exit 0** · 2027-01-01 19:53:19 UTC · 0 s · commit `756ee8279d57` · code `62f7cb35c1da` · 3 lines · SHA-256 `1b2fe60d5c61733a486bb189feb5e92c6b36b46ee0e620b59b4c3e1b3920f032`

```
$ sha256sum sim/tools/pop_crosscheck.py sim/tools/pop_crosscheck.yaml sim/tests/unit/pop/test_pop_crosscheck.py && ! grep -rn -e pop_crosscheck -e Nemotron sim/simkit
4e56cda725a31e63df321f2baa1b2084bcf8981e5da37b16b19fa9aab3a37060  sim/tools/pop_crosscheck.py
e7cb44acce097f1bccaf87b58a14e1fbc4c5b5c2156a1ce5835820e8d9224709  sim/tools/pop_crosscheck.yaml
dfbfcbe7f65fd90616b37417d760e3d9ab73371b10c36144de441d3340057789  sim/tests/unit/pop/test_pop_crosscheck.py
```
<!-- /evidence E43 -->

<!-- evidence E44 -->
**E44: exit 0** · 2027-01-01 19:53:25 UTC · 0 s · commit `756ee8279d57` · code `62f7cb35c1da` · no output · SHA-256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`

```
$ diff -r -x __pycache__ -x .pytest_cache -x .ruff_cache -x simkit.egg-info sim /tmp/aiops-141-r1/copies/c0/sim
```
<!-- /evidence E44 -->

<!-- evidence E45 -->
**E45: exit 0** · 2027-01-01 19:53:29 UTC · 18 s · commit `756ee8279d57` · code `62f7cb35c1da` · 10 lines · SHA-256 `1382aee4e6d179971ac2f6cc3fc4742d92ae8f7006470b80f48f4ed1b784210c`

```
$ cd /tmp/aiops-141-r1/copies/c0 && bash sim/tools/host_checks.sh sim/tests/unit/pop/test_pop_crosscheck.py --tb=no -rf

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
All checks passed!
........................................................................ [ 20%]
........................................................................ [ 41%]
........................................................................ [ 61%]
........................................................................ [ 82%]
...............................................................          [100%]
351 passed in 8.81s
```
<!-- /evidence E45 -->

<!-- evidence E46 -->
**E46: exit 0** · 2027-01-01 19:53:52 UTC · 9 s · commit `756ee8279d57` · code `62f7cb35c1da` · 121 lines, the last 20 shown · SHA-256 `bf688d0f5d97fd58ee07d69eada0a4ef04fab87b3f0114fb7da6a3a4fe8830ff`

```
$ cd /tmp/aiops-141-r1/copies/s1 && bash sim/tools/host_checks.sh sim/tests/unit/pop/test_pop_crosscheck.py --tb=no -rs
SKIPPED [1] sim/tests/unit/pop/test_pop_crosscheck.py:2602: needs the repository's sim/tools/pop_crosscheck.py
SKIPPED [2] sim/tests/unit/pop/test_pop_crosscheck.py:2610: needs the repository's sim/tools/pop_crosscheck.py
SKIPPED [9] sim/tests/unit/pop/test_pop_crosscheck.py:2621: needs the repository's sim/tools/pop_crosscheck.py
SKIPPED [1] sim/tests/unit/pop/test_pop_crosscheck.py:2634: needs the repository's sim/tools/pop_crosscheck.py
SKIPPED [19] sim/tests/unit/pop/test_pop_crosscheck.py:2670: needs the repository's sim/tools/pop_crosscheck.py
SKIPPED [3] sim/tests/unit/pop/test_pop_crosscheck.py:2678: needs the repository's sim/tools/pop_crosscheck.py
SKIPPED [10] sim/tests/unit/pop/test_pop_crosscheck.py:2701: needs the repository's sim/tools/pop_crosscheck.py
SKIPPED [6] sim/tests/unit/pop/test_pop_crosscheck.py:2710: needs the repository's sim/tools/pop_crosscheck.py
SKIPPED [4] sim/tests/unit/pop/test_pop_crosscheck.py:2726: needs the repository's sim/tools/pop_crosscheck.py
SKIPPED [6] sim/tests/unit/pop/test_pop_crosscheck.py:2756: needs the repository's sim/tools/pop_crosscheck.py
SKIPPED [9] sim/tests/unit/pop/test_pop_crosscheck.py:2791: needs the repository's sim/tools/pop_crosscheck.py
SKIPPED [13] sim/tests/unit/pop/test_pop_crosscheck.py:2816: needs the repository's sim/tools/pop_crosscheck.py
SKIPPED [1] sim/tests/unit/pop/test_pop_crosscheck.py:2840: needs the repository's sim/tools/pop_crosscheck.py
SKIPPED [1] sim/tests/unit/pop/test_pop_crosscheck.py:2855: needs the repository's sim/tools/pop_crosscheck.py
SKIPPED [1] sim/tests/unit/pop/test_pop_crosscheck.py:2872: needs the repository's sim/tools/pop_crosscheck.py
SKIPPED [1] sim/tests/unit/pop/test_pop_crosscheck.py:2880: needs the repository's sim/tools/pop_crosscheck.py
SKIPPED [1] sim/tests/unit/pop/test_pop_crosscheck.py:2892: needs the repository's sim/tools/pop_crosscheck.py
SKIPPED [1] sim/tests/unit/pop/test_pop_crosscheck.py:2902: needs the repository's sim/tools/pop_crosscheck.py
SKIPPED [1] sim/tests/unit/pop/test_pop_crosscheck.py:2912: needs the repository's sim/tools/pop_crosscheck.py
351 skipped in 0.18s
```
<!-- /evidence E46 -->

<!-- evidence E47 -->
**E47: exit 0** · 2027-01-01 19:54:06 UTC · 18 s · commit `756ee8279d57` · code `62f7cb35c1da` · 12 lines · SHA-256 `7e48a61800f333a2a70ab3146242a93fb210e06bf404e8e48de2bb033d7ddb35`

```
$ cd /tmp/aiops-141-r1/copies/s2 && bash sim/tools/host_checks.sh sim/tests/unit/pop/test_pop_crosscheck.py --tb=no -rs

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
All checks passed!
........................................................................ [ 20%]
........................................................................ [ 41%]
........................................................................ [ 61%]
........................................................................ [ 82%]
............................................................s..          [100%]
=========================== short test summary info ============================
SKIPPED [1] sim/tests/unit/pop/test_pop_crosscheck.py:2894: needs the repository's scenarios/ (the image has sim/ only)
350 passed, 1 skipped in 8.87s
```
<!-- /evidence E47 -->

<!-- evidence E48 -->
**E48: exit 1** · 2027-01-01 19:54:30 UTC · 0 s · commit `756ee8279d57` · code `62f7cb35c1da` · 3 lines · SHA-256 `331f388b08ad1a031a975aa395d594d893881454b594ab9693066d4e2e97772c`

```
$ diff -r -x __pycache__ -x .pytest_cache -x .ruff_cache -x simkit.egg-info sim /tmp/aiops-141-r1/copies/m1/sim
diff -r -x __pycache__ -x .pytest_cache -x .ruff_cache -x simkit.egg-info sim/tools/pop_crosscheck.py /tmp/aiops-141-r1/copies/m1/sim/tools/pop_crosscheck.py
369a370
>         pq.ParquetFile(path).close()
```
<!-- /evidence E48 -->

<!-- evidence E49 -->
**E49: exit 1** · 2027-01-01 19:54:35 UTC · 17 s · commit `756ee8279d57` · code `62f7cb35c1da` · 39 lines · SHA-256 `f3092c65ec1f4b507c1e231ddb2371af777ec75109ebd631368a5b52329030a9`

```
$ cd /tmp/aiops-141-r1/copies/m1 && bash sim/tools/host_checks.sh sim/tests/unit/pop/test_pop_crosscheck.py --tb=no -rf

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
All checks passed!
...........F.FFFFFFFF.....F........................................FFFFF [ 20%]
FFFFFFFFFFFFF........................................................... [ 41%]
........................................................................ [ 61%]
........................................................................ [ 82%]
...............................................................          [100%]
=========================== short test summary info ============================
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_the_source_imports_only_the_standard_library_pyarrow_and_yaml_and_takes_no_other_reading_route
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_hashes_first_no_parquet_reader_is_called_and_nothing_is_written_when[third_file_is_missing-values]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_hashes_first_no_parquet_reader_is_called_and_nothing_is_written_when[third_file_is_missing-compare]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_hashes_first_no_parquet_reader_is_called_and_nothing_is_written_when[third_file_is_a_folder-values]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_hashes_first_no_parquet_reader_is_called_and_nothing_is_written_when[third_file_is_a_folder-compare]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_hashes_first_no_parquet_reader_is_called_and_nothing_is_written_when[third_file_has_another_size-values]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_hashes_first_no_parquet_reader_is_called_and_nothing_is_written_when[third_file_has_another_size-compare]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_hashes_first_no_parquet_reader_is_called_and_nothing_is_written_when[third_file_has_another_sha256-values]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_hashes_first_no_parquet_reader_is_called_and_nothing_is_written_when[third_file_has_another_sha256-compare]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_every_reading_call_names_its_columns_the_six_for_the_dataset_and_the_five_for_persons
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_a_file_with_the_pinned_hash_that_is_no_parquet_file_exits_2[values]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_a_file_with_the_pinned_hash_that_is_no_parquet_file_exits_2[compare]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_a_file_with_the_pinned_hash_whose_end_is_not_a_parquet_files_exits_2_and_is_named_without_its_bytes[another_magic-values]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_a_file_with_the_pinned_hash_whose_end_is_not_a_parquet_files_exits_2_and_is_named_without_its_bytes[another_magic-compare]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_a_file_with_the_pinned_hash_whose_end_is_not_a_parquet_files_exits_2_and_is_named_without_its_bytes[an_encrypted_footers_magic-values]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_a_file_with_the_pinned_hash_whose_end_is_not_a_parquet_files_exits_2_and_is_named_without_its_bytes[an_encrypted_footers_magic-compare]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_a_file_with_the_pinned_hash_whose_end_is_not_a_parquet_files_exits_2_and_is_named_without_its_bytes[9_bytes-values]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_a_file_with_the_pinned_hash_whose_end_is_not_a_parquet_files_exits_2_and_is_named_without_its_bytes[9_bytes-compare]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_a_file_with_the_pinned_hash_whose_end_is_not_a_parquet_files_exits_2_and_is_named_without_its_bytes[11_bytes_that_begin_and_end_with_par1-values]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_a_file_with_the_pinned_hash_whose_end_is_not_a_parquet_files_exits_2_and_is_named_without_its_bytes[11_bytes_that_begin_and_end_with_par1-compare]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_a_file_with_the_pinned_hash_whose_end_is_not_a_parquet_files_exits_2_and_is_named_without_its_bytes[12_bytes_and_a_footer_of_no_byte-values]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_a_file_with_the_pinned_hash_whose_end_is_not_a_parquet_files_exits_2_and_is_named_without_its_bytes[12_bytes_and_a_footer_of_no_byte-compare]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_a_file_with_the_pinned_hash_whose_end_is_not_a_parquet_files_exits_2_and_is_named_without_its_bytes[a_footer_length_one_byte_too_long-values]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_a_file_with_the_pinned_hash_whose_end_is_not_a_parquet_files_exits_2_and_is_named_without_its_bytes[a_footer_length_one_byte_too_long-compare]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_a_file_with_the_pinned_hash_whose_end_is_not_a_parquet_files_exits_2_and_is_named_without_its_bytes[a_footer_length_of_4_gib_less_1-values]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_a_file_with_the_pinned_hash_whose_end_is_not_a_parquet_files_exits_2_and_is_named_without_its_bytes[a_footer_length_of_4_gib_less_1-compare]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_a_file_with_the_pinned_hash_whose_end_is_not_a_parquet_files_exits_2_and_is_named_without_its_bytes[a_footer_of_garbage-values]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_a_file_with_the_pinned_hash_whose_end_is_not_a_parquet_files_exits_2_and_is_named_without_its_bytes[a_footer_of_garbage-compare]
28 failed, 323 passed in 8.92s
```
<!-- /evidence E49 -->

<!-- evidence E50 -->
**E50: exit 1** · 2027-01-01 19:54:58 UTC · 0 s · commit `756ee8279d57` · code `62f7cb35c1da` · 5 lines · SHA-256 `4ed20500b3fc8fee11333afe7315ac5db864f55bc69e2dd113d561661e24768b`

```
$ diff -r -x __pycache__ -x .pytest_cache -x .ruff_cache -x simkit.egg-info sim /tmp/aiops-141-r1/copies/m2/sim
diff -r -x __pycache__ -x .pytest_cache -x .ruff_cache -x simkit.egg-info sim/tools/pop_crosscheck.py /tmp/aiops-141-r1/copies/m2/sim/tools/pop_crosscheck.py
513c513
<             read = parquet.read(columns=list(DATASET_COLUMNS), use_threads=False)
---
>             read = parquet.read(use_threads=False)
```
<!-- /evidence E50 -->

<!-- evidence E51 -->
**E51: exit 1** · 2027-01-01 19:55:03 UTC · 17 s · commit `756ee8279d57` · code `62f7cb35c1da` · 24 lines · SHA-256 `90b663c0eff842e41456dc05924e12a053c84a729decce4c63d4af955335f28c`

```
$ cd /tmp/aiops-141-r1/copies/m2 && bash sim/tools/host_checks.sh sim/tests/unit/pop/test_pop_crosscheck.py --tb=no -rf

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
All checks passed!
...........F..............F.......................FF.....FFFFFFFFF...... [ 20%]
........................................................................ [ 41%]
........................................................................ [ 61%]
........................................................................ [ 82%]
...............................................................          [100%]
=========================== short test summary info ============================
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_the_source_imports_only_the_standard_library_pyarrow_and_yaml_and_takes_no_other_reading_route
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_every_reading_call_names_its_columns_the_six_for_the_dataset_and_the_five_for_persons
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_a_file_whose_marker_column_cannot_be_decoded_is_still_read_for_its_six
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_measured_which_bytes_an_open_and_a_read_of_the_six_ask_for
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_the_tools_own_reads_are_the_last_8_bytes_the_footer_and_the_six_columns_pages[a-file-shorter-than-64-kib]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_the_tools_own_reads_are_the_last_8_bytes_the_footer_and_the_six_columns_pages[b-markers-between-two-of-the-six]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_the_tools_own_reads_are_the_last_8_bytes_the_footer_and_the_six_columns_pages[c-markers-last-and-the-64-kib-before-the-footer-are-theirs]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_through_a_step_the_tools_own_reads_of_each_of_the_three_files_are_the_last_8_bytes_the_footer_and_the_six[a-file-shorter-than-64-kib-values]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_through_a_step_the_tools_own_reads_of_each_of_the_three_files_are_the_last_8_bytes_the_footer_and_the_six[a-file-shorter-than-64-kib-compare]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_through_a_step_the_tools_own_reads_of_each_of_the_three_files_are_the_last_8_bytes_the_footer_and_the_six[b-markers-between-two-of-the-six-values]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_through_a_step_the_tools_own_reads_of_each_of_the_three_files_are_the_last_8_bytes_the_footer_and_the_six[b-markers-between-two-of-the-six-compare]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_through_a_step_the_tools_own_reads_of_each_of_the_three_files_are_the_last_8_bytes_the_footer_and_the_six[c-markers-last-and-the-64-kib-before-the-footer-are-theirs-values]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_through_a_step_the_tools_own_reads_of_each_of_the_three_files_are_the_last_8_bytes_the_footer_and_the_six[c-markers-last-and-the-64-kib-before-the-footer-are-theirs-compare]
13 failed, 338 passed in 8.85s
```
<!-- /evidence E51 -->

<!-- evidence E52 -->
**E52: exit 1** · 2027-01-01 19:55:26 UTC · 0 s · commit `756ee8279d57` · code `62f7cb35c1da` · 5 lines · SHA-256 `6f4480cf10d397309f72e1cf2e2c1d02ba77823dac61bc5d49ab8df9696a5c3b`

```
$ diff -r -x __pycache__ -x .pytest_cache -x .ruff_cache -x simkit.egg-info sim /tmp/aiops-141-r1/copies/m3/sim
diff -r -x __pycache__ -x .pytest_cache -x .ruff_cache -x simkit.egg-info sim/tools/pop_crosscheck.py /tmp/aiops-141-r1/copies/m3/sim/tools/pop_crosscheck.py
513c513
<             read = parquet.read(columns=list(DATASET_COLUMNS), use_threads=False)
---
>             read = parquet.read(columns=[*DATASET_COLUMNS, "uuid"], use_threads=False)
```
<!-- /evidence E52 -->

<!-- evidence E53 -->
**E53: exit 1** · 2027-01-01 19:55:34 UTC · 17 s · commit `756ee8279d57` · code `62f7cb35c1da` · 12 lines · SHA-256 `8e4d4805f44512137465fd94fe2d57063e599b31aea44dd09f32e1d28399c02a`

```
$ cd /tmp/aiops-141-r1/copies/m3 && bash sim/tools/host_checks.sh sim/tests/unit/pop/test_pop_crosscheck.py --tb=no -rf

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
All checks passed!
..........................F............................................. [ 20%]
........................................................................ [ 41%]
........................................................................ [ 61%]
........................................................................ [ 82%]
...............................................................          [100%]
=========================== short test summary info ============================
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_every_reading_call_names_its_columns_the_six_for_the_dataset_and_the_five_for_persons
1 failed, 350 passed in 8.84s
```
<!-- /evidence E53 -->

<!-- evidence E54 -->
**E54: exit 1** · 2027-01-01 19:55:57 UTC · 0 s · commit `756ee8279d57` · code `62f7cb35c1da` · 5 lines · SHA-256 `82155e11bc315b8ab8f5fb9a789752a69281944f3c09ec634981f45630cfa88c`

```
$ diff -r -x __pycache__ -x .pytest_cache -x .ruff_cache -x simkit.egg-info sim /tmp/aiops-141-r1/copies/m4/sim
diff -r -x __pycache__ -x .pytest_cache -x .ruff_cache -x simkit.egg-info sim/tools/pop_crosscheck.py /tmp/aiops-141-r1/copies/m4/sim/tools/pop_crosscheck.py
129c129
<     return entries.get(value, _NO_ENTRY)
---
>     return entries.get(value.strip() if isinstance(value, str) else value, _NO_ENTRY)
```
<!-- /evidence E54 -->

<!-- evidence E55 -->
**E55: exit 1** · 2027-01-01 19:56:02 UTC · 17 s · commit `756ee8279d57` · code `62f7cb35c1da` · 13 lines · SHA-256 `66590d5df6dcb73b1555cf617e97cd59b74a08c6a785709e8be4dadfdd7f7178`

```
$ cd /tmp/aiops-141-r1/copies/m4 && bash sim/tools/host_checks.sh sim/tests/unit/pop/test_pop_crosscheck.py --tb=no -rf

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
All checks passed!
........................................................................ [ 20%]
........................................................................ [ 41%]
.........................................FF............................. [ 61%]
........................................................................ [ 82%]
...............................................................          [100%]
=========================== short test summary info ============================
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_a_value_that_differs_only_by_case_or_by_a_blank_is_another_value[check-maps]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_a_value_that_differs_only_by_case_or_by_a_blank_is_another_value[compare]
2 failed, 349 passed in 8.78s
```
<!-- /evidence E55 -->

<!-- evidence E56 -->
**E56: exit 1** · 2027-01-01 19:56:24 UTC · 0 s · commit `756ee8279d57` · code `62f7cb35c1da` · 9 lines · SHA-256 `fc9e76fd0cf0c99e84806022da03f428ca734fdec31c8845b84c46d3237fb0f9`

```
$ diff -r -x __pycache__ -x .pytest_cache -x .ruff_cache -x simkit.egg-info sim /tmp/aiops-141-r1/copies/m5/sim
diff -r -x __pycache__ -x .pytest_cache -x .ruff_cache -x simkit.egg-info sim/tools/pop_crosscheck.py /tmp/aiops-141-r1/copies/m5/sim/tools/pop_crosscheck.py
37c37
< from decimal import ROUND_HALF_UP, Decimal
---
> from decimal import ROUND_HALF_EVEN, Decimal
113c113
<     return str((Decimal(count) * 100 / Decimal(of)).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))
---
>     return str((Decimal(count) * 100 / Decimal(of)).quantize(Decimal("0.1"), rounding=ROUND_HALF_EVEN))
```
<!-- /evidence E56 -->

<!-- evidence E57 -->
**E57: exit 1** · 2027-01-01 19:56:30 UTC · 18 s · commit `756ee8279d57` · code `62f7cb35c1da` · 14 lines · SHA-256 `c876377b9cf49d803a196563d90a8d5a824302d2c7188f61452bc31b0028a547`

```
$ cd /tmp/aiops-141-r1/copies/m5 && bash sim/tools/host_checks.sh sim/tests/unit/pop/test_pop_crosscheck.py --tb=no -rf

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
All checks passed!
..FF.................................................................... [ 20%]
........................................................................ [ 41%]
...........................................................F............ [ 61%]
........................................................................ [ 82%]
...............................................................          [100%]
=========================== short test summary info ============================
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_a_share_is_a_percentage_with_one_decimal_rounded_half_up[1-400-0.3]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_a_share_is_a_percentage_with_one_decimal_rounded_half_up[1-2000-0.1]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_1_of_400_is_printed_as_0_3_in_both_files
3 failed, 348 passed in 8.80s
```
<!-- /evidence E57 -->

<!-- evidence E58 -->
**E58: exit 1** · 2027-01-01 19:56:56 UTC · 0 s · commit `756ee8279d57` · code `62f7cb35c1da` · 4 lines · SHA-256 `fbd2e75fecb763e3cf772bbd08de433145d8269d0c0d4f2aa0e10e6959091455`

```
$ diff -r -x __pycache__ -x .pytest_cache -x .ruff_cache -x simkit.egg-info sim /tmp/aiops-141-r1/copies/m6/sim
diff -r -x __pycache__ -x .pytest_cache -x .ruff_cache -x simkit.egg-info sim/tools/pop_crosscheck.py /tmp/aiops-141-r1/copies/m6/sim/tools/pop_crosscheck.py
646a647,648
>                 if group == LEFT_OUT_GROUPS[0]:
>                     self.job_of[line] += rows
```
<!-- /evidence E58 -->

<!-- evidence E59 -->
**E59: exit 1** · 2027-01-01 19:57:01 UTC · 17 s · commit `756ee8279d57` · code `62f7cb35c1da` · 15 lines · SHA-256 `ec622e209bdfd38937a5667c63e1bd83e360b1e1f1b90cb2405f918f9b732ff7`

```
$ cd /tmp/aiops-141-r1/copies/m6 && bash sim/tools/host_checks.sh sim/tests/unit/pop/test_pop_crosscheck.py --tb=no -rf

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
All checks passed!
..............................................FF........................ [ 20%]
........................................................................ [ 41%]
...........................................F..........F................. [ 61%]
........................................................................ [ 82%]
...............................................................          [100%]
=========================== short test summary info ============================
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_both_text_types_a_dictionary_of_text_and_every_integer_type_pass_and_are_listed_as_the_file_gives_them
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_files_whose_name_columns_differ_in_type_count_together_one_value_with_the_sum_of_its_rows
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_an_entry_that_matches_no_row_is_printed_in_both_report_files_and_not_refused
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_the_report_of_the_hand_counted_tables_is_exactly_this
4 failed, 347 passed in 8.86s
```
<!-- /evidence E59 -->

<!-- evidence E60 -->
**E60: exit 1** · 2027-01-01 19:57:23 UTC · 0 s · commit `756ee8279d57` · code `62f7cb35c1da` · 5 lines · SHA-256 `0bf10a33452ba717c4ecab2c3fa93e2a623855e7a511973ff20aff48c89cabca`

```
$ diff -r -x __pycache__ -x .pytest_cache -x .ruff_cache -x simkit.egg-info sim /tmp/aiops-141-r1/copies/m7/sim
diff -r -x __pycache__ -x .pytest_cache -x .ruff_cache -x simkit.egg-info sim/tools/pop_crosscheck.py /tmp/aiops-141-r1/copies/m7/sim/tools/pop_crosscheck.py
123c123
<     return AGE_BANDS[(age - AGE_FIRST) // 5]
---
>     return AGE_BANDS[min((age - AGE_FIRST + 1) // 5, len(AGE_BANDS) - 1)]
```
<!-- /evidence E60 -->

<!-- evidence E61 -->
**E61: exit 1** · 2027-01-01 19:57:31 UTC · 17 s · commit `756ee8279d57` · code `62f7cb35c1da` · 20 lines · SHA-256 `a3c57dac6e7635a6345677519f8c0e6d4c2747a2b45fa594902a9079dac327b9`

```
$ cd /tmp/aiops-141-r1/copies/m7 && bash sim/tools/host_checks.sh sim/tests/unit/pop/test_pop_crosscheck.py --tb=no -rf

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
All checks passed!
..............................................FF..F..................... [ 20%]
.........................F.............................................. [ 41%]
...........................................F..........F.F............... [ 61%]
..........F............................................................. [ 82%]
........................................................F......          [100%]
=========================== short test summary info ============================
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_both_text_types_a_dictionary_of_text_and_every_integer_type_pass_and_are_listed_as_the_file_gives_them
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_files_whose_name_columns_differ_in_type_count_together_one_value_with_the_sum_of_its_rows
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_a_file_whose_marker_column_cannot_be_decoded_is_still_read_for_its_six
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_19_and_20_24_and_25_64_and_65_fall_on_different_sides
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_an_entry_that_matches_no_row_is_printed_in_both_report_files_and_not_refused
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_the_report_of_the_hand_counted_tables_is_exactly_this
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_crosscheck_md_has_the_sentences_the_counts_and_the_same_numbers_as_the_json
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_end_to_end_on_the_synthetic_region_our_side_equals_persons_parquet_as_the_test_reads_it
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_the_command_line_runs_the_three_steps_and_exits_0
9 failed, 342 passed in 8.84s
```
<!-- /evidence E61 -->

<!-- evidence E62 -->
**E62: exit 1** · 2027-01-01 19:57:54 UTC · 0 s · commit `756ee8279d57` · code `62f7cb35c1da` · 5 lines · SHA-256 `74eea2aedf0c34a50fe1bc97f269088885832ec73517c8b7ff685e8fe70359f8`

```
$ diff -r -x __pycache__ -x .pytest_cache -x .ruff_cache -x simkit.egg-info sim /tmp/aiops-141-r1/copies/m8/sim
diff -r -x __pycache__ -x .pytest_cache -x .ruff_cache -x simkit.egg-info sim/tools/pop_crosscheck.py /tmp/aiops-141-r1/copies/m8/sim/tools/pop_crosscheck.py
985c985
<     return 0  # THE exit code of `compare` (R7.5; D22): 0 whatever the two sides show
---
>     return int(any(item["population"]["share_percent"] != item["dataset"]["share_percent"] for item in report["job_mix"]))
```
<!-- /evidence E62 -->

<!-- evidence E63 -->
**E63: exit 1** · 2027-01-01 19:58:00 UTC · 17 s · commit `756ee8279d57` · code `62f7cb35c1da` · 41 lines · SHA-256 `0b5c8d143c123718da31f9a9c8860c05da01c033563d307319ca7a9d8ea1bb19`

```
$ cd /tmp/aiops-141-r1/copies/m8 && bash sim/tools/host_checks.sh sim/tests/unit/pop/test_pop_crosscheck.py --tb=no -rf

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
All checks passed!
......................F...FF..................FF.FF..........F.F.F...... [ 20%]
.........................F.............................................. [ 41%]
..............................F.F.F.F.F....F..........FFFFFFFFF......... [ 61%]
.......F..F..................F.......................................... [ 82%]
........................................................F......          [100%]
=========================== short test summary info ============================
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_on_a_good_run_each_file_is_opened_once_and_only_after_the_third_files_hash[compare]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_every_reading_call_names_its_columns_the_six_for_the_dataset_and_the_five_for_persons
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_the_marker_columns_reach_no_table_no_listing_no_report_and_no_output
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_both_text_types_a_dictionary_of_text_and_every_integer_type_pass_and_are_listed_as_the_file_gives_them
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_files_whose_name_columns_differ_in_type_count_together_one_value_with_the_sum_of_its_rows
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_a_marker_text_and_the_marker_columns_names_in_the_footer_reach_no_table_file_message_or_output
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_a_file_whose_marker_column_cannot_be_decoded_is_still_read_for_its_six
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_through_a_step_the_tools_own_reads_of_each_of_the_three_files_are_the_last_8_bytes_the_footer_and_the_six[a-file-shorter-than-64-kib-compare]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_through_a_step_the_tools_own_reads_of_each_of_the_three_files_are_the_last_8_bytes_the_footer_and_the_six[b-markers-between-two-of-the-six-compare]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_through_a_step_the_tools_own_reads_of_each_of_the_three_files_are_the_last_8_bytes_the_footer_and_the_six[c-markers-last-and-the-64-kib-before-the-footer-are-theirs-compare]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_19_and_20_24_and_25_64_and_65_fall_on_different_sides
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_an_occupation_that_occurs_only_in_rows_that_are_not_employed_needs_no_entry[compare]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_a_null_needs_an_entry_of_its_own[sex-null_row0-entry0-null (1 rows)-compare]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_a_null_needs_an_entry_of_its_own[labour_status-null_row1-entry1-null (1 rows)-compare]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_a_null_needs_an_entry_of_its_own[occupation-null_row2-entry2-null (1 rows)-compare]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_a_null_needs_an_entry_of_its_own[places-null_row3-entry3-state="INVENTED State A", district=null (1 rows)-compare]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_an_entry_that_matches_no_row_is_printed_in_both_report_files_and_not_refused
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_the_report_of_the_hand_counted_tables_is_exactly_this
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_every_share_stands_beside_both_counts_and_is_the_one_functions
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_crosscheck_md_has_the_sentences_the_counts_and_the_same_numbers_as_the_json
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_no_key_and_no_column_is_named_for_a_verdict_or_a_threshold
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_a_bar_in_a_value_is_escaped_in_crosscheck_md_and_every_row_of_a_table_keeps_its_cells
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_1_of_400_is_printed_as_0_3_in_both_files
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_two_runs_of_compare_write_the_same_bytes
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_two_sides_that_differ_in_every_share_exit_0
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_a_run_changes_no_file_of_the_bundle_and_none_of_the_dataset
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_the_unchanged_bad_row_is_fine
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_end_to_end_on_the_synthetic_region_our_side_equals_persons_parquet_as_the_test_reads_it
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_an_out_that_is_an_empty_folder_or_a_deep_absent_one_is_used[compare]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_the_command_line_runs_the_three_steps_and_exits_0
30 failed, 321 passed in 8.75s
```
<!-- /evidence E63 -->

<!-- evidence E64 -->
**E64: exit 1** · 2027-01-01 19:58:24 UTC · 0 s · commit `756ee8279d57` · code `62f7cb35c1da` · 4 lines · SHA-256 `19f170aaf4f3cb26a02967cb98fbb7f4512b573f32f084a07257783de45d5165`

```
$ diff -r -x __pycache__ -x .pytest_cache -x .ruff_cache -x simkit.egg-info sim /tmp/aiops-141-r1/copies/m9/sim
diff -r -x __pycache__ -x .pytest_cache -x .ruff_cache -x simkit.egg-info sim/tools/pop_crosscheck.py /tmp/aiops-141-r1/copies/m9/sim/tools/pop_crosscheck.py
388,389d387
<             if any(resolved.iterdir()):  # THE --out emptiness check
<                 raise Stop(2, f"--out {out_text}: is not empty; the tool never overwrites, name another folder")
```
<!-- /evidence E64 -->

<!-- evidence E65 -->
**E65: exit 1** · 2027-01-01 19:58:29 UTC · 18 s · commit `756ee8279d57` · code `62f7cb35c1da` · 14 lines · SHA-256 `8effd00d67ff22f0faf1d0296cf65672afa535aa5e5df2acdb7d52c2c69ba3c1`

```
$ cd /tmp/aiops-141-r1/copies/m9 && bash sim/tools/host_checks.sh sim/tests/unit/pop/test_pop_crosscheck.py --tb=no -rf

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
All checks passed!
.......................F................................................ [ 20%]
........................................................................ [ 41%]
........................................................................ [ 61%]
..........................FF............................................ [ 82%]
...............................................................          [100%]
=========================== short test summary info ============================
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_the_settings_file_is_checked_before_the_files_and_the_files_before_the_rest[values]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_an_out_that_is_not_empty_is_refused[values]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_an_out_that_is_not_empty_is_refused[compare]
3 failed, 348 passed in 8.79s
```
<!-- /evidence E65 -->

<!-- evidence E66 -->
**E66: exit 1** · 2027-01-01 19:58:52 UTC · 0 s · commit `756ee8279d57` · code `62f7cb35c1da` · 5 lines · SHA-256 `6f1d8bac702e3b440a2ca7818f44561203b8bb6fc671a634e632729bcca4da6d`

```
$ diff -r -x __pycache__ -x .pytest_cache -x .ruff_cache -x simkit.egg-info sim /tmp/aiops-141-r1/copies/m10/sim
diff -r -x __pycache__ -x .pytest_cache -x .ruff_cache -x simkit.egg-info sim/tools/pop_crosscheck.py /tmp/aiops-141-r1/copies/m10/sim/tools/pop_crosscheck.py
717c717
<         if sha != recorded[name]:
---
>         if sha != recorded[name] and name != "persons.parquet":
```
<!-- /evidence E66 -->

<!-- evidence E67 -->
**E67: exit 1** · 2027-01-01 19:58:59 UTC · 18 s · commit `756ee8279d57` · code `62f7cb35c1da` · 12 lines · SHA-256 `9653913b148700a44e761beb30eeb5818c83cb67b77b6c71d4f0de337385f670`

```
$ cd /tmp/aiops-141-r1/copies/m10 && bash sim/tools/host_checks.sh sim/tests/unit/pop/test_pop_crosscheck.py --tb=no -rf

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
All checks passed!
........................................................................ [ 20%]
........................................................................ [ 41%]
...............................................................F........ [ 61%]
........................................................................ [ 82%]
...............................................................          [100%]
=========================== short test summary info ============================
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_a_persons_parquet_that_does_not_match_its_manifest_is_refused_with_both_hashes
1 failed, 350 passed in 8.83s
```
<!-- /evidence E67 -->

<!-- evidence E68 -->
**E68: exit 1** · 2027-01-01 19:59:22 UTC · 0 s · commit `756ee8279d57` · code `62f7cb35c1da` · 5 lines · SHA-256 `7b86c42b303c3b74f48d903e147c6b11b2c5e18a4410b0db2f505c0d88018a51`

```
$ diff -r -x __pycache__ -x .pytest_cache -x .ruff_cache -x simkit.egg-info sim /tmp/aiops-141-r1/copies/m11/sim
diff -r -x __pycache__ -x .pytest_cache -x .ruff_cache -x simkit.egg-info sim/tools/pop_crosscheck.py /tmp/aiops-141-r1/copies/m11/sim/tools/pop_crosscheck.py
976c976
<         raise Stop(2, _listed("rows of the dataset have no age:", without_age))
---
>         dataset.groups = Counter({key: rows for key, rows in dataset.groups.items() if key[1] is not None})
```
<!-- /evidence E68 -->

<!-- evidence E69 -->
**E69: exit 1** · 2027-01-01 19:59:27 UTC · 18 s · commit `756ee8279d57` · code `62f7cb35c1da` · 12 lines · SHA-256 `d2d272ded72db10656f784a11cfadd05075c619979af6100c9dbd7f1696126e5`

```
$ cd /tmp/aiops-141-r1/copies/m11 && bash sim/tools/host_checks.sh sim/tests/unit/pop/test_pop_crosscheck.py --tb=no -rf

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
All checks passed!
........................................................................ [ 20%]
.......................F................................................ [ 41%]
........................................................................ [ 61%]
........................................................................ [ 82%]
...............................................................          [100%]
=========================== short test summary info ============================
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_a_null_age_stops_compare_and_names_each_file_and_its_number_of_rows
1 failed, 350 passed in 8.84s
```
<!-- /evidence E69 -->

<!-- evidence E70 -->
**E70: exit 1** · 2027-01-01 19:59:51 UTC · 0 s · commit `756ee8279d57` · code `62f7cb35c1da` · 3 lines · SHA-256 `461f282e72e5eef02d3e70116f719eef05c2b6d40810d2312c2f4bf233fed8a1`

```
$ diff -r -x __pycache__ -x .pytest_cache -x .ruff_cache -x simkit.egg-info sim /tmp/aiops-141-r1/copies/m12/sim
diff -r -x __pycache__ -x .pytest_cache -x .ruff_cache -x simkit.egg-info sim/tools/pop_crosscheck.py /tmp/aiops-141-r1/copies/m12/sim/tools/pop_crosscheck.py
813a814
>         "difference": [],
```
<!-- /evidence E70 -->

<!-- evidence E71 -->
**E71: exit 1** · 2027-01-01 19:59:57 UTC · 17 s · commit `756ee8279d57` · code `62f7cb35c1da` · 13 lines · SHA-256 `9315debf741e0508e4db6236fecede791128a3bc8864fab65336180ff5b32c97`

```
$ cd /tmp/aiops-141-r1/copies/m12 && bash sim/tools/host_checks.sh sim/tests/unit/pop/test_pop_crosscheck.py --tb=no -rf

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
All checks passed!
........................................................................ [ 20%]
........................................................................ [ 41%]
......................................................F..F.............. [ 61%]
........................................................................ [ 82%]
...............................................................          [100%]
=========================== short test summary info ============================
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_the_report_of_the_hand_counted_tables_is_exactly_this
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_no_key_and_no_column_is_named_for_a_verdict_or_a_threshold
2 failed, 349 passed in 8.81s
```
<!-- /evidence E71 -->

<!-- evidence E72 -->
**E72: exit 1** · 2027-01-01 20:00:20 UTC · 0 s · commit `756ee8279d57` · code `62f7cb35c1da` · 1 line · SHA-256 `d2895ff6b00a83ffcacf9359c6e1b41ea4184c366651a73fe878768de711ec72`

```
$ diff -r -x __pycache__ -x .pytest_cache -x .ruff_cache -x simkit.egg-info sim /tmp/aiops-141-r1/copies/s1/sim
Only in sim/tools: pop_crosscheck.py
```
<!-- /evidence E72 -->

<!-- evidence E73 -->
**E73: exit 0** · 2027-01-01 20:00:25 UTC · 0 s · commit `756ee8279d57` · code `62f7cb35c1da` · 1 line · SHA-256 `95ff8959f8869c1d1967549df5fcfc661f51e4c0aea5ec69731a60db5ce29f3b`

```
$ diff -r -x __pycache__ -x .pytest_cache -x .ruff_cache -x simkit.egg-info sim /tmp/aiops-141-r1/copies/s2/sim && ls /tmp/aiops-141-r1/copies/s2
sim
```
<!-- /evidence E73 -->

<!-- evidence E74 -->
**E74: exit 1** · 2027-01-01 20:00:32 UTC · 0 s · commit `756ee8279d57` · code `62f7cb35c1da` · 5 lines · SHA-256 `388418cb9ac69d19cec6657a60f509ebf33689e982791486d7cb3cab9f02082c`

```
$ diff -r -x __pycache__ -x .pytest_cache -x .ruff_cache -x simkit.egg-info sim /tmp/aiops-141-r1/copies/m13/sim
diff -r -x __pycache__ -x .pytest_cache -x .ruff_cache -x simkit.egg-info sim/tools/pop_crosscheck.py /tmp/aiops-141-r1/copies/m13/sim/tools/pop_crosscheck.py
494c494
<             parquet = pq.ParquetFile(file, metadata=metadata, pre_buffer=False)
---
>             parquet = pq.ParquetFile(file, metadata=metadata)
```
<!-- /evidence E74 -->

<!-- evidence E75 -->
**E75: exit 1** · 2027-01-01 20:00:38 UTC · 18 s · commit `756ee8279d57` · code `62f7cb35c1da` · 23 lines · SHA-256 `7be8c3b6a565f2853985203da2c36e90848c0c194ab738f6e10a0029915ef6a4`

```
$ cd /tmp/aiops-141-r1/copies/m13 && bash sim/tools/host_checks.sh sim/tests/unit/pop/test_pop_crosscheck.py --tb=no -rf

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
All checks passed!
...........F..............F........................F.....FFFFFFFFF...... [ 20%]
........................................................................ [ 41%]
........................................................................ [ 61%]
........................................................................ [ 82%]
...............................................................          [100%]
=========================== short test summary info ============================
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_the_source_imports_only_the_standard_library_pyarrow_and_yaml_and_takes_no_other_reading_route
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_every_reading_call_names_its_columns_the_six_for_the_dataset_and_the_five_for_persons
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_measured_which_bytes_an_open_and_a_read_of_the_six_ask_for
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_the_tools_own_reads_are_the_last_8_bytes_the_footer_and_the_six_columns_pages[a-file-shorter-than-64-kib]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_the_tools_own_reads_are_the_last_8_bytes_the_footer_and_the_six_columns_pages[b-markers-between-two-of-the-six]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_the_tools_own_reads_are_the_last_8_bytes_the_footer_and_the_six_columns_pages[c-markers-last-and-the-64-kib-before-the-footer-are-theirs]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_through_a_step_the_tools_own_reads_of_each_of_the_three_files_are_the_last_8_bytes_the_footer_and_the_six[a-file-shorter-than-64-kib-values]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_through_a_step_the_tools_own_reads_of_each_of_the_three_files_are_the_last_8_bytes_the_footer_and_the_six[a-file-shorter-than-64-kib-compare]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_through_a_step_the_tools_own_reads_of_each_of_the_three_files_are_the_last_8_bytes_the_footer_and_the_six[b-markers-between-two-of-the-six-values]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_through_a_step_the_tools_own_reads_of_each_of_the_three_files_are_the_last_8_bytes_the_footer_and_the_six[b-markers-between-two-of-the-six-compare]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_through_a_step_the_tools_own_reads_of_each_of_the_three_files_are_the_last_8_bytes_the_footer_and_the_six[c-markers-last-and-the-64-kib-before-the-footer-are-theirs-values]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_through_a_step_the_tools_own_reads_of_each_of_the_three_files_are_the_last_8_bytes_the_footer_and_the_six[c-markers-last-and-the-64-kib-before-the-footer-are-theirs-compare]
12 failed, 339 passed in 8.95s
```
<!-- /evidence E75 -->

<!-- evidence E76 -->
**E76: exit 1** · 2027-01-01 20:01:01 UTC · 0 s · commit `756ee8279d57` · code `62f7cb35c1da` · 9 lines · SHA-256 `17abbb700dbbe6b4dc2ec82b310754874e0842503424d90fcc7fd8c4371cd118`

```
$ diff -r -x __pycache__ -x .pytest_cache -x .ruff_cache -x simkit.egg-info sim /tmp/aiops-141-r1/copies/m14b/sim
diff -r -x __pycache__ -x .pytest_cache -x .ruff_cache -x simkit.egg-info sim/tools/pop_crosscheck.py /tmp/aiops-141-r1/copies/m14b/sim/tools/pop_crosscheck.py
492c492
<             metadata = pq.read_metadata(pa.BufferReader(footer + last))
---
>             pq.read_metadata(pa.BufferReader(footer + last))
494c494
<             parquet = pq.ParquetFile(file, metadata=metadata, pre_buffer=False)
---
>             parquet = pq.ParquetFile(file, pre_buffer=False)
```
<!-- /evidence E76 -->

<!-- evidence E77 -->
**E77: exit 1** · 2027-01-01 20:01:06 UTC · 17 s · commit `756ee8279d57` · code `62f7cb35c1da` · 23 lines · SHA-256 `517c39bffb4dc89aed8bb2fd283ff096e362b5ffcd0b0c8ea0c0df7358f9fbdd`

```
$ cd /tmp/aiops-141-r1/copies/m14b && bash sim/tools/host_checks.sh sim/tests/unit/pop/test_pop_crosscheck.py --tb=no -rf

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
All checks passed!
...........F..............F........................F.....FFFFFFFFF...... [ 20%]
........................................................................ [ 41%]
........................................................................ [ 61%]
........................................................................ [ 82%]
...............................................................          [100%]
=========================== short test summary info ============================
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_the_source_imports_only_the_standard_library_pyarrow_and_yaml_and_takes_no_other_reading_route
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_every_reading_call_names_its_columns_the_six_for_the_dataset_and_the_five_for_persons
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_measured_which_bytes_an_open_and_a_read_of_the_six_ask_for
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_the_tools_own_reads_are_the_last_8_bytes_the_footer_and_the_six_columns_pages[a-file-shorter-than-64-kib]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_the_tools_own_reads_are_the_last_8_bytes_the_footer_and_the_six_columns_pages[b-markers-between-two-of-the-six]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_the_tools_own_reads_are_the_last_8_bytes_the_footer_and_the_six_columns_pages[c-markers-last-and-the-64-kib-before-the-footer-are-theirs]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_through_a_step_the_tools_own_reads_of_each_of_the_three_files_are_the_last_8_bytes_the_footer_and_the_six[a-file-shorter-than-64-kib-values]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_through_a_step_the_tools_own_reads_of_each_of_the_three_files_are_the_last_8_bytes_the_footer_and_the_six[a-file-shorter-than-64-kib-compare]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_through_a_step_the_tools_own_reads_of_each_of_the_three_files_are_the_last_8_bytes_the_footer_and_the_six[b-markers-between-two-of-the-six-values]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_through_a_step_the_tools_own_reads_of_each_of_the_three_files_are_the_last_8_bytes_the_footer_and_the_six[b-markers-between-two-of-the-six-compare]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_through_a_step_the_tools_own_reads_of_each_of_the_three_files_are_the_last_8_bytes_the_footer_and_the_six[c-markers-last-and-the-64-kib-before-the-footer-are-theirs-values]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_through_a_step_the_tools_own_reads_of_each_of_the_three_files_are_the_last_8_bytes_the_footer_and_the_six[c-markers-last-and-the-64-kib-before-the-footer-are-theirs-compare]
12 failed, 339 passed in 8.81s
```
<!-- /evidence E77 -->

<!-- evidence E78 -->
**E78: exit 0** · 2027-01-01 20:01:29 UTC · 0 s · commit `756ee8279d57` · code `62f7cb35c1da` · 8 lines · SHA-256 `498fb40a6e00c52b91b7e01362154d96868f4cc9200a1f535aefd5ffb0566570`

```
$ sha256sum sim/tools/pop_crosscheck.py sim/tools/pop_crosscheck.yaml sim/tests/unit/pop/test_pop_crosscheck.py && git status --short --untracked-files=all
4e56cda725a31e63df321f2baa1b2084bcf8981e5da37b16b19fa9aab3a37060  sim/tools/pop_crosscheck.py
e7cb44acce097f1bccaf87b58a14e1fbc4c5b5c2156a1ce5835820e8d9224709  sim/tools/pop_crosscheck.yaml
dfbfcbe7f65fd90616b37417d760e3d9ab73371b10c36144de441d3340057789  sim/tests/unit/pop/test_pop_crosscheck.py
 M docs/50-implementations/m5a-population.md
 M docs/60-evidence/m5a-population.md
?? sim/tests/unit/pop/test_pop_crosscheck.py
?? sim/tools/pop_crosscheck.py
?? sim/tools/pop_crosscheck.yaml
```
<!-- /evidence E78 -->

The 39 commands above were then run again, in the same order, as the entries that follow, with the copies made anew under `/tmp/aiops-141-r2/copies/` and with two more commands, for an added wrong build `m15`, before the closing one. This is round 2 of ticket #141. The independent review of round 1 found that `docs/50-implementations/m5a-population.md`, section "Task 16", said "and no other byte" of reads that had been shown only for what the tool and `pyarrow` ask of the file object, and that object was Python's buffered reader. The tool now opens a file of the dataset unbuffered, and the test file gained two test functions, four tests in all. The entries above were recorded on 1 Jan 2027 (UTC), on the tool before that change, and those that follow on 2 Jan 2027 (UTC). That section names the entries of this third pass.

<!-- evidence E79 -->
**E79: exit 0** · 2027-01-02 01:21:24 UTC · 0 s · commit `756ee8279d57` · code `1d3c93e6b4a4` · 6 lines · SHA-256 `fbd50829c4809e3120b6d14a7cff3fb9540b7d25c2b7676e04e7dcb1214b8ae3`

```
$ git rev-parse HEAD && git status --short --untracked-files=all
756ee8279d57f74f2bb5e7923dca433162f222c6
 M docs/50-implementations/m5a-population.md
 M docs/60-evidence/m5a-population.md
?? sim/tests/unit/pop/test_pop_crosscheck.py
?? sim/tools/pop_crosscheck.py
?? sim/tools/pop_crosscheck.yaml
```
<!-- /evidence E79 -->

<!-- evidence E80 -->
**E80: exit 0** · 2027-01-02 01:21:30 UTC · 17 s · commit `756ee8279d57` · code `1d3c93e6b4a4` · 10 lines · SHA-256 `c00655dd4fa66d521b6d1b159aff17859d5ec768c0ebad580a92cbeabf296693`

```
$ bash sim/tools/host_checks.sh sim/tests/unit/pop/test_pop_crosscheck.py

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
All checks passed!
........................................................................ [ 20%]
........................................................................ [ 40%]
........................................................................ [ 60%]
........................................................................ [ 81%]
...................................................................      [100%]
355 passed in 8.95s
```
<!-- /evidence E80 -->

<!-- evidence E81 -->
**E81: exit 0** · 2027-01-02 01:21:53 UTC · 81 s · commit `756ee8279d57` · code `1d3c93e6b4a4` · 27 lines, the last 20 shown · SHA-256 `9914467e38aaed05f6a7e013b5a2533a967b594f73865a81c6a893d9a4cc68ca`

```
$ bash sim/tools/host_checks.sh
........................................................................ [ 18%]
........................................................................ [ 22%]
........................................................................ [ 27%]
........................................................................ [ 31%]
........................................................................ [ 36%]
........................................................................ [ 41%]
........................................................................ [ 45%]
........................................................................ [ 50%]
........................................................................ [ 54%]
........................................................................ [ 59%]
........................................................................ [ 63%]
........................................................................ [ 68%]
........................................................................ [ 72%]
........................................................................ [ 77%]
........................................................................ [ 82%]
........................................................................ [ 86%]
........................................................................ [ 91%]
........................................................................ [ 95%]
...................................................................      [100%]
1579 passed, 126 deselected in 72.84s (0:01:12)
```
<!-- /evidence E81 -->

<!-- evidence E82 -->
**E82: exit 0** · 2027-01-02 01:23:22 UTC · 0 s · commit `756ee8279d57` · code `1d3c93e6b4a4` · 3 lines · SHA-256 `0768212dd4828ae8bad05019a18bf5bfc70ff3db0ef3e835f984aaa9c1ff5805`

```
$ sha256sum sim/tools/pop_crosscheck.py sim/tools/pop_crosscheck.yaml sim/tests/unit/pop/test_pop_crosscheck.py && ! grep -rn -e pop_crosscheck -e Nemotron sim/simkit
9a30e4fd67c28a675513410ce704e29ac2955d27d34e9c64e1f14b1cd13e0e8d  sim/tools/pop_crosscheck.py
e7cb44acce097f1bccaf87b58a14e1fbc4c5b5c2156a1ce5835820e8d9224709  sim/tools/pop_crosscheck.yaml
b385425b9cb38b1e2c3b531c2f29780a2b621c8dd75c835bb855450e7ffebaa5  sim/tests/unit/pop/test_pop_crosscheck.py
```
<!-- /evidence E82 -->

<!-- evidence E83 -->
**E83: exit 0** · 2027-01-02 01:23:27 UTC · 0 s · commit `756ee8279d57` · code `1d3c93e6b4a4` · no output · SHA-256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`

```
$ diff -r -x __pycache__ -x .pytest_cache -x .ruff_cache -x simkit.egg-info sim /tmp/aiops-141-r2/copies/c0/sim
```
<!-- /evidence E83 -->

<!-- evidence E84 -->
**E84: exit 0** · 2027-01-02 01:23:32 UTC · 17 s · commit `756ee8279d57` · code `1d3c93e6b4a4` · 10 lines · SHA-256 `611eb48215ba4d27f66f5da6736afab81dbfe505556ebf1f5d2af081a222d2a6`

```
$ cd /tmp/aiops-141-r2/copies/c0 && bash sim/tools/host_checks.sh sim/tests/unit/pop/test_pop_crosscheck.py --tb=no -rf

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
All checks passed!
........................................................................ [ 20%]
........................................................................ [ 40%]
........................................................................ [ 60%]
........................................................................ [ 81%]
...................................................................      [100%]
355 passed in 8.92s
```
<!-- /evidence E84 -->

<!-- evidence E85 -->
**E85: exit 0** · 2027-01-02 01:23:56 UTC · 9 s · commit `756ee8279d57` · code `1d3c93e6b4a4` · 123 lines, the last 20 shown · SHA-256 `62d0f730e3361190889a5404de8bbe3b89b3e75809839e97eee704bb5a2ba256`

```
$ cd /tmp/aiops-141-r2/copies/s1 && bash sim/tools/host_checks.sh sim/tests/unit/pop/test_pop_crosscheck.py --tb=no -rs
SKIPPED [1] sim/tests/unit/pop/test_pop_crosscheck.py:2791: needs the repository's sim/tools/pop_crosscheck.py
SKIPPED [2] sim/tests/unit/pop/test_pop_crosscheck.py:2799: needs the repository's sim/tools/pop_crosscheck.py
SKIPPED [9] sim/tests/unit/pop/test_pop_crosscheck.py:2810: needs the repository's sim/tools/pop_crosscheck.py
SKIPPED [1] sim/tests/unit/pop/test_pop_crosscheck.py:2823: needs the repository's sim/tools/pop_crosscheck.py
SKIPPED [19] sim/tests/unit/pop/test_pop_crosscheck.py:2859: needs the repository's sim/tools/pop_crosscheck.py
SKIPPED [3] sim/tests/unit/pop/test_pop_crosscheck.py:2867: needs the repository's sim/tools/pop_crosscheck.py
SKIPPED [10] sim/tests/unit/pop/test_pop_crosscheck.py:2890: needs the repository's sim/tools/pop_crosscheck.py
SKIPPED [6] sim/tests/unit/pop/test_pop_crosscheck.py:2899: needs the repository's sim/tools/pop_crosscheck.py
SKIPPED [4] sim/tests/unit/pop/test_pop_crosscheck.py:2915: needs the repository's sim/tools/pop_crosscheck.py
SKIPPED [6] sim/tests/unit/pop/test_pop_crosscheck.py:2945: needs the repository's sim/tools/pop_crosscheck.py
SKIPPED [9] sim/tests/unit/pop/test_pop_crosscheck.py:2980: needs the repository's sim/tools/pop_crosscheck.py
SKIPPED [13] sim/tests/unit/pop/test_pop_crosscheck.py:3005: needs the repository's sim/tools/pop_crosscheck.py
SKIPPED [1] sim/tests/unit/pop/test_pop_crosscheck.py:3029: needs the repository's sim/tools/pop_crosscheck.py
SKIPPED [1] sim/tests/unit/pop/test_pop_crosscheck.py:3044: needs the repository's sim/tools/pop_crosscheck.py
SKIPPED [1] sim/tests/unit/pop/test_pop_crosscheck.py:3061: needs the repository's sim/tools/pop_crosscheck.py
SKIPPED [1] sim/tests/unit/pop/test_pop_crosscheck.py:3069: needs the repository's sim/tools/pop_crosscheck.py
SKIPPED [1] sim/tests/unit/pop/test_pop_crosscheck.py:3081: needs the repository's sim/tools/pop_crosscheck.py
SKIPPED [1] sim/tests/unit/pop/test_pop_crosscheck.py:3091: needs the repository's sim/tools/pop_crosscheck.py
SKIPPED [1] sim/tests/unit/pop/test_pop_crosscheck.py:3101: needs the repository's sim/tools/pop_crosscheck.py
355 skipped in 0.18s
```
<!-- /evidence E85 -->

<!-- evidence E86 -->
**E86: exit 0** · 2027-01-02 01:24:11 UTC · 17 s · commit `756ee8279d57` · code `1d3c93e6b4a4` · 12 lines · SHA-256 `1f2711d32198758d689f0ee7301f9f7506d9777cbd20efeb1281c3c783dadf5d`

```
$ cd /tmp/aiops-141-r2/copies/s2 && bash sim/tools/host_checks.sh sim/tests/unit/pop/test_pop_crosscheck.py --tb=no -rs

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
All checks passed!
........................................................................ [ 20%]
........................................................................ [ 40%]
........................................................................ [ 60%]
........................................................................ [ 81%]
................................................................s..      [100%]
=========================== short test summary info ============================
SKIPPED [1] sim/tests/unit/pop/test_pop_crosscheck.py:3083: needs the repository's scenarios/ (the image has sim/ only)
354 passed, 1 skipped in 8.83s
```
<!-- /evidence E86 -->

<!-- evidence E87 -->
**E87: exit 1** · 2027-01-02 01:24:34 UTC · 0 s · commit `756ee8279d57` · code `1d3c93e6b4a4` · 3 lines · SHA-256 `18e44ae836cc946cd768efaf8e1795a99eb3b3060efd21009d44d7e65ef11106`

```
$ diff -r -x __pycache__ -x .pytest_cache -x .ruff_cache -x simkit.egg-info sim /tmp/aiops-141-r2/copies/m1/sim
diff -r -x __pycache__ -x .pytest_cache -x .ruff_cache -x simkit.egg-info sim/tools/pop_crosscheck.py /tmp/aiops-141-r2/copies/m1/sim/tools/pop_crosscheck.py
376a377
>         pq.ParquetFile(path).close()
```
<!-- /evidence E87 -->

<!-- evidence E88 -->
**E88: exit 1** · 2027-01-02 01:24:40 UTC · 17 s · commit `756ee8279d57` · code `1d3c93e6b4a4` · 39 lines · SHA-256 `a088c7f2cf0af0fac71c920fd008888212f1692a4524ae904c1fffec3b5de462`

```
$ cd /tmp/aiops-141-r2/copies/m1 && bash sim/tools/host_checks.sh sim/tests/unit/pop/test_pop_crosscheck.py --tb=no -rf

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
All checks passed!
...........F.FFFFFFFF.....F............................................F [ 20%]
FFFFFFFFFFFFFFFFF....................................................... [ 40%]
........................................................................ [ 60%]
........................................................................ [ 81%]
...................................................................      [100%]
=========================== short test summary info ============================
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_the_source_imports_only_the_standard_library_pyarrow_and_yaml_and_takes_no_other_reading_route
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_hashes_first_no_parquet_reader_is_called_and_nothing_is_written_when[third_file_is_missing-values]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_hashes_first_no_parquet_reader_is_called_and_nothing_is_written_when[third_file_is_missing-compare]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_hashes_first_no_parquet_reader_is_called_and_nothing_is_written_when[third_file_is_a_folder-values]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_hashes_first_no_parquet_reader_is_called_and_nothing_is_written_when[third_file_is_a_folder-compare]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_hashes_first_no_parquet_reader_is_called_and_nothing_is_written_when[third_file_has_another_size-values]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_hashes_first_no_parquet_reader_is_called_and_nothing_is_written_when[third_file_has_another_size-compare]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_hashes_first_no_parquet_reader_is_called_and_nothing_is_written_when[third_file_has_another_sha256-values]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_hashes_first_no_parquet_reader_is_called_and_nothing_is_written_when[third_file_has_another_sha256-compare]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_every_reading_call_names_its_columns_the_six_for_the_dataset_and_the_five_for_persons
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_a_file_with_the_pinned_hash_that_is_no_parquet_file_exits_2[values]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_a_file_with_the_pinned_hash_that_is_no_parquet_file_exits_2[compare]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_a_file_with_the_pinned_hash_whose_end_is_not_a_parquet_files_exits_2_and_is_named_without_its_bytes[another_magic-values]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_a_file_with_the_pinned_hash_whose_end_is_not_a_parquet_files_exits_2_and_is_named_without_its_bytes[another_magic-compare]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_a_file_with_the_pinned_hash_whose_end_is_not_a_parquet_files_exits_2_and_is_named_without_its_bytes[an_encrypted_footers_magic-values]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_a_file_with_the_pinned_hash_whose_end_is_not_a_parquet_files_exits_2_and_is_named_without_its_bytes[an_encrypted_footers_magic-compare]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_a_file_with_the_pinned_hash_whose_end_is_not_a_parquet_files_exits_2_and_is_named_without_its_bytes[9_bytes-values]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_a_file_with_the_pinned_hash_whose_end_is_not_a_parquet_files_exits_2_and_is_named_without_its_bytes[9_bytes-compare]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_a_file_with_the_pinned_hash_whose_end_is_not_a_parquet_files_exits_2_and_is_named_without_its_bytes[11_bytes_that_begin_and_end_with_par1-values]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_a_file_with_the_pinned_hash_whose_end_is_not_a_parquet_files_exits_2_and_is_named_without_its_bytes[11_bytes_that_begin_and_end_with_par1-compare]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_a_file_with_the_pinned_hash_whose_end_is_not_a_parquet_files_exits_2_and_is_named_without_its_bytes[12_bytes_and_a_footer_of_no_byte-values]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_a_file_with_the_pinned_hash_whose_end_is_not_a_parquet_files_exits_2_and_is_named_without_its_bytes[12_bytes_and_a_footer_of_no_byte-compare]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_a_file_with_the_pinned_hash_whose_end_is_not_a_parquet_files_exits_2_and_is_named_without_its_bytes[a_footer_length_one_byte_too_long-values]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_a_file_with_the_pinned_hash_whose_end_is_not_a_parquet_files_exits_2_and_is_named_without_its_bytes[a_footer_length_one_byte_too_long-compare]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_a_file_with_the_pinned_hash_whose_end_is_not_a_parquet_files_exits_2_and_is_named_without_its_bytes[a_footer_length_of_4_gib_less_1-values]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_a_file_with_the_pinned_hash_whose_end_is_not_a_parquet_files_exits_2_and_is_named_without_its_bytes[a_footer_length_of_4_gib_less_1-compare]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_a_file_with_the_pinned_hash_whose_end_is_not_a_parquet_files_exits_2_and_is_named_without_its_bytes[a_footer_of_garbage-values]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_a_file_with_the_pinned_hash_whose_end_is_not_a_parquet_files_exits_2_and_is_named_without_its_bytes[a_footer_of_garbage-compare]
28 failed, 327 passed in 8.91s
```
<!-- /evidence E88 -->

<!-- evidence E89 -->
**E89: exit 1** · 2027-01-02 01:25:02 UTC · 0 s · commit `756ee8279d57` · code `1d3c93e6b4a4` · 5 lines · SHA-256 `637b2ad22b9fcf971dfaf7256d625b2609f6f31527e5047710fdf341e5594663`

```
$ diff -r -x __pycache__ -x .pytest_cache -x .ruff_cache -x simkit.egg-info sim /tmp/aiops-141-r2/copies/m2/sim
diff -r -x __pycache__ -x .pytest_cache -x .ruff_cache -x simkit.egg-info sim/tools/pop_crosscheck.py /tmp/aiops-141-r2/copies/m2/sim/tools/pop_crosscheck.py
536c536
<             read = parquet.read(columns=list(DATASET_COLUMNS), use_threads=False)
---
>             read = parquet.read(use_threads=False)
```
<!-- /evidence E89 -->

<!-- evidence E90 -->
**E90: exit 1** · 2027-01-02 01:25:08 UTC · 18 s · commit `756ee8279d57` · code `1d3c93e6b4a4` · 28 lines · SHA-256 `284f67afc420d2b4157e9706a97e4f0e9cb8ef6271986932eff169b331f821f3`

```
$ cd /tmp/aiops-141-r2/copies/m2 && bash sim/tools/host_checks.sh sim/tests/unit/pop/test_pop_crosscheck.py --tb=no -rf

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
All checks passed!
...........F..............F.......................FF.....FFFFFFFFFFFFF.. [ 20%]
........................................................................ [ 40%]
........................................................................ [ 60%]
........................................................................ [ 81%]
...................................................................      [100%]
=========================== short test summary info ============================
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_the_source_imports_only_the_standard_library_pyarrow_and_yaml_and_takes_no_other_reading_route
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_every_reading_call_names_its_columns_the_six_for_the_dataset_and_the_five_for_persons
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_a_file_whose_marker_column_cannot_be_decoded_is_still_read_for_its_six
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_measured_which_bytes_an_open_and_a_read_of_the_six_ask_for
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_the_tools_own_reads_are_the_last_8_bytes_the_footer_and_the_six_columns_pages[a-file-shorter-than-64-kib]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_the_tools_own_reads_are_the_last_8_bytes_the_footer_and_the_six_columns_pages[b-markers-between-two-of-the-six]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_the_tools_own_reads_are_the_last_8_bytes_the_footer_and_the_six_columns_pages[c-markers-last-and-the-64-kib-before-the-footer-are-theirs]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_through_a_step_the_tools_own_reads_of_each_of_the_three_files_are_the_last_8_bytes_the_footer_and_the_six[a-file-shorter-than-64-kib-values]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_through_a_step_the_tools_own_reads_of_each_of_the_three_files_are_the_last_8_bytes_the_footer_and_the_six[a-file-shorter-than-64-kib-compare]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_through_a_step_the_tools_own_reads_of_each_of_the_three_files_are_the_last_8_bytes_the_footer_and_the_six[b-markers-between-two-of-the-six-values]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_through_a_step_the_tools_own_reads_of_each_of_the_three_files_are_the_last_8_bytes_the_footer_and_the_six[b-markers-between-two-of-the-six-compare]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_through_a_step_the_tools_own_reads_of_each_of_the_three_files_are_the_last_8_bytes_the_footer_and_the_six[c-markers-last-and-the-64-kib-before-the-footer-are-theirs-values]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_through_a_step_the_tools_own_reads_of_each_of_the_three_files_are_the_last_8_bytes_the_footer_and_the_six[c-markers-last-and-the-64-kib-before-the-footer-are-theirs-compare]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_measured_beneath_pythons_buffered_reader_a_raw_request_takes_in_every_byte_of_the_marker_columns_pages
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_the_requests_that_reach_the_raw_file_the_tools_real_open_gives_are_the_eight_each_for_the_bytes_it_got[a-file-shorter-than-64-kib]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_the_requests_that_reach_the_raw_file_the_tools_real_open_gives_are_the_eight_each_for_the_bytes_it_got[b-markers-between-two-of-the-six]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_the_requests_that_reach_the_raw_file_the_tools_real_open_gives_are_the_eight_each_for_the_bytes_it_got[c-markers-last-and-the-64-kib-before-the-footer-are-theirs]
17 failed, 338 passed in 8.82s
```
<!-- /evidence E90 -->

<!-- evidence E91 -->
**E91: exit 1** · 2027-01-02 01:25:31 UTC · 0 s · commit `756ee8279d57` · code `1d3c93e6b4a4` · 5 lines · SHA-256 `6aa49c6b7d48382bacd135445e3b76c5c9c9d835001171a6ed6adea0fd22e06a`

```
$ diff -r -x __pycache__ -x .pytest_cache -x .ruff_cache -x simkit.egg-info sim /tmp/aiops-141-r2/copies/m3/sim
diff -r -x __pycache__ -x .pytest_cache -x .ruff_cache -x simkit.egg-info sim/tools/pop_crosscheck.py /tmp/aiops-141-r2/copies/m3/sim/tools/pop_crosscheck.py
536c536
<             read = parquet.read(columns=list(DATASET_COLUMNS), use_threads=False)
---
>             read = parquet.read(columns=[*DATASET_COLUMNS, "uuid"], use_threads=False)
```
<!-- /evidence E91 -->

<!-- evidence E92 -->
**E92: exit 1** · 2027-01-02 01:25:37 UTC · 18 s · commit `756ee8279d57` · code `1d3c93e6b4a4` · 12 lines · SHA-256 `64bb75879120198d91730479f482f2c6c5566b0908bb14ef3227d953cfe454c9`

```
$ cd /tmp/aiops-141-r2/copies/m3 && bash sim/tools/host_checks.sh sim/tests/unit/pop/test_pop_crosscheck.py --tb=no -rf

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
All checks passed!
..........................F............................................. [ 20%]
........................................................................ [ 40%]
........................................................................ [ 60%]
........................................................................ [ 81%]
...................................................................      [100%]
=========================== short test summary info ============================
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_every_reading_call_names_its_columns_the_six_for_the_dataset_and_the_five_for_persons
1 failed, 354 passed in 8.92s
```
<!-- /evidence E92 -->

<!-- evidence E93 -->
**E93: exit 1** · 2027-01-02 01:26:00 UTC · 0 s · commit `756ee8279d57` · code `1d3c93e6b4a4` · 5 lines · SHA-256 `52ef262227652f5325efb81fb74e0f500469331c02ea9c8a3325c80915658fb2`

```
$ diff -r -x __pycache__ -x .pytest_cache -x .ruff_cache -x simkit.egg-info sim /tmp/aiops-141-r2/copies/m4/sim
diff -r -x __pycache__ -x .pytest_cache -x .ruff_cache -x simkit.egg-info sim/tools/pop_crosscheck.py /tmp/aiops-141-r2/copies/m4/sim/tools/pop_crosscheck.py
133c133
<     return entries.get(value, _NO_ENTRY)
---
>     return entries.get(value.strip() if isinstance(value, str) else value, _NO_ENTRY)
```
<!-- /evidence E93 -->

<!-- evidence E94 -->
**E94: exit 1** · 2027-01-02 01:26:05 UTC · 18 s · commit `756ee8279d57` · code `1d3c93e6b4a4` · 13 lines · SHA-256 `b3536daf227b8cb0ae5f4dcd5ef55066cdd87ce66457cff2652d989f2fa15902`

```
$ cd /tmp/aiops-141-r2/copies/m4 && bash sim/tools/host_checks.sh sim/tests/unit/pop/test_pop_crosscheck.py --tb=no -rf

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
All checks passed!
........................................................................ [ 20%]
........................................................................ [ 40%]
.............................................FF......................... [ 60%]
........................................................................ [ 81%]
...................................................................      [100%]
=========================== short test summary info ============================
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_a_value_that_differs_only_by_case_or_by_a_blank_is_another_value[check-maps]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_a_value_that_differs_only_by_case_or_by_a_blank_is_another_value[compare]
2 failed, 353 passed in 8.87s
```
<!-- /evidence E94 -->

<!-- evidence E95 -->
**E95: exit 1** · 2027-01-02 01:26:28 UTC · 0 s · commit `756ee8279d57` · code `1d3c93e6b4a4` · 9 lines · SHA-256 `be94678087e4e2a64135fff85a14e61affbbf5ce5fb72277b0bfeee4195e84aa`

```
$ diff -r -x __pycache__ -x .pytest_cache -x .ruff_cache -x simkit.egg-info sim /tmp/aiops-141-r2/copies/m5/sim
diff -r -x __pycache__ -x .pytest_cache -x .ruff_cache -x simkit.egg-info sim/tools/pop_crosscheck.py /tmp/aiops-141-r2/copies/m5/sim/tools/pop_crosscheck.py
41c41
< from decimal import ROUND_HALF_UP, Decimal
---
> from decimal import ROUND_HALF_EVEN, Decimal
117c117
<     return str((Decimal(count) * 100 / Decimal(of)).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))
---
>     return str((Decimal(count) * 100 / Decimal(of)).quantize(Decimal("0.1"), rounding=ROUND_HALF_EVEN))
```
<!-- /evidence E95 -->

<!-- evidence E96 -->
**E96: exit 1** · 2027-01-02 01:26:36 UTC · 18 s · commit `756ee8279d57` · code `1d3c93e6b4a4` · 14 lines · SHA-256 `f12e19334cdc5cd5f26ed4123c601c53deb5072ce7119f74155c6f636d35adac`

```
$ cd /tmp/aiops-141-r2/copies/m5 && bash sim/tools/host_checks.sh sim/tests/unit/pop/test_pop_crosscheck.py --tb=no -rf

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
All checks passed!
..FF.................................................................... [ 20%]
........................................................................ [ 40%]
...............................................................F........ [ 60%]
........................................................................ [ 81%]
...................................................................      [100%]
=========================== short test summary info ============================
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_a_share_is_a_percentage_with_one_decimal_rounded_half_up[1-400-0.3]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_a_share_is_a_percentage_with_one_decimal_rounded_half_up[1-2000-0.1]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_1_of_400_is_printed_as_0_3_in_both_files
3 failed, 352 passed in 8.91s
```
<!-- /evidence E96 -->

<!-- evidence E97 -->
**E97: exit 1** · 2027-01-02 01:27:00 UTC · 0 s · commit `756ee8279d57` · code `1d3c93e6b4a4` · 4 lines · SHA-256 `d999b1b1ea4773697a9eb1eecff5832f03756a9fb0baefbb11629295cabfc7ab`

```
$ diff -r -x __pycache__ -x .pytest_cache -x .ruff_cache -x simkit.egg-info sim /tmp/aiops-141-r2/copies/m6/sim
diff -r -x __pycache__ -x .pytest_cache -x .ruff_cache -x simkit.egg-info sim/tools/pop_crosscheck.py /tmp/aiops-141-r2/copies/m6/sim/tools/pop_crosscheck.py
669a670,671
>                 if group == LEFT_OUT_GROUPS[0]:
>                     self.job_of[line] += rows
```
<!-- /evidence E97 -->

<!-- evidence E98 -->
**E98: exit 1** · 2027-01-02 01:27:06 UTC · 17 s · commit `756ee8279d57` · code `1d3c93e6b4a4` · 15 lines · SHA-256 `4653072c29560dbc828cc24b70271eb21bc08524af1fdee13c593c38aa2b6273`

```
$ cd /tmp/aiops-141-r2/copies/m6 && bash sim/tools/host_checks.sh sim/tests/unit/pop/test_pop_crosscheck.py --tb=no -rf

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
All checks passed!
..............................................FF........................ [ 20%]
........................................................................ [ 40%]
...............................................F..........F............. [ 60%]
........................................................................ [ 81%]
...................................................................      [100%]
=========================== short test summary info ============================
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_both_text_types_a_dictionary_of_text_and_every_integer_type_pass_and_are_listed_as_the_file_gives_them
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_files_whose_name_columns_differ_in_type_count_together_one_value_with_the_sum_of_its_rows
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_an_entry_that_matches_no_row_is_printed_in_both_report_files_and_not_refused
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_the_report_of_the_hand_counted_tables_is_exactly_this
4 failed, 351 passed in 8.88s
```
<!-- /evidence E98 -->

<!-- evidence E99 -->
**E99: exit 1** · 2027-01-02 01:27:29 UTC · 0 s · commit `756ee8279d57` · code `1d3c93e6b4a4` · 5 lines · SHA-256 `f78be1d6abaed3fadea48a4b01c61e8bf7287d954909486700e6ef3ee66c74bb`

```
$ diff -r -x __pycache__ -x .pytest_cache -x .ruff_cache -x simkit.egg-info sim /tmp/aiops-141-r2/copies/m7/sim
diff -r -x __pycache__ -x .pytest_cache -x .ruff_cache -x simkit.egg-info sim/tools/pop_crosscheck.py /tmp/aiops-141-r2/copies/m7/sim/tools/pop_crosscheck.py
127c127
<     return AGE_BANDS[(age - AGE_FIRST) // 5]
---
>     return AGE_BANDS[min((age - AGE_FIRST + 1) // 5, len(AGE_BANDS) - 1)]
```
<!-- /evidence E99 -->

<!-- evidence E100 -->
**E100: exit 1** · 2027-01-02 01:27:34 UTC · 18 s · commit `756ee8279d57` · code `1d3c93e6b4a4` · 20 lines · SHA-256 `82cec496401e39bddeef0b76ddf1b00a1917a1193a6e86ce76287649543fb419`

```
$ cd /tmp/aiops-141-r2/copies/m7 && bash sim/tools/host_checks.sh sim/tests/unit/pop/test_pop_crosscheck.py --tb=no -rf

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
All checks passed!
..............................................FF..F..................... [ 20%]
.............................F.......................................... [ 40%]
...............................................F..........F.F........... [ 60%]
..............F......................................................... [ 81%]
............................................................F......      [100%]
=========================== short test summary info ============================
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_both_text_types_a_dictionary_of_text_and_every_integer_type_pass_and_are_listed_as_the_file_gives_them
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_files_whose_name_columns_differ_in_type_count_together_one_value_with_the_sum_of_its_rows
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_a_file_whose_marker_column_cannot_be_decoded_is_still_read_for_its_six
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_19_and_20_24_and_25_64_and_65_fall_on_different_sides
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_an_entry_that_matches_no_row_is_printed_in_both_report_files_and_not_refused
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_the_report_of_the_hand_counted_tables_is_exactly_this
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_crosscheck_md_has_the_sentences_the_counts_and_the_same_numbers_as_the_json
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_end_to_end_on_the_synthetic_region_our_side_equals_persons_parquet_as_the_test_reads_it
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_the_command_line_runs_the_three_steps_and_exits_0
9 failed, 346 passed in 8.86s
```
<!-- /evidence E100 -->

<!-- evidence E101 -->
**E101: exit 1** · 2027-01-02 01:27:57 UTC · 0 s · commit `756ee8279d57` · code `1d3c93e6b4a4` · 5 lines · SHA-256 `c4497fbbe6503dcbe4cdffd863e8cc28daf4762d004a41a113af2a90c7ba8560`

```
$ diff -r -x __pycache__ -x .pytest_cache -x .ruff_cache -x simkit.egg-info sim /tmp/aiops-141-r2/copies/m8/sim
diff -r -x __pycache__ -x .pytest_cache -x .ruff_cache -x simkit.egg-info sim/tools/pop_crosscheck.py /tmp/aiops-141-r2/copies/m8/sim/tools/pop_crosscheck.py
1008c1008
<     return 0  # THE exit code of `compare` (R7.5; D22): 0 whatever the two sides show
---
>     return int(any(item["population"]["share_percent"] != item["dataset"]["share_percent"] for item in report["job_mix"]))
```
<!-- /evidence E101 -->

<!-- evidence E102 -->
**E102: exit 1** · 2027-01-02 01:28:04 UTC · 17 s · commit `756ee8279d57` · code `1d3c93e6b4a4` · 41 lines · SHA-256 `22ab5eeb09cd35bca180da2b06d66d6aaa3e9357bf084f333fac470767b22583`

```
$ cd /tmp/aiops-141-r2/copies/m8 && bash sim/tools/host_checks.sh sim/tests/unit/pop/test_pop_crosscheck.py --tb=no -rf

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
All checks passed!
......................F...FF..................FF.FF..........F.F.F...... [ 20%]
.............................F.......................................... [ 40%]
..................................F.F.F.F.F....F..........FFFFFFFFF..... [ 60%]
...........F..F..................F...................................... [ 81%]
............................................................F......      [100%]
=========================== short test summary info ============================
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_on_a_good_run_each_file_is_opened_once_and_only_after_the_third_files_hash[compare]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_every_reading_call_names_its_columns_the_six_for_the_dataset_and_the_five_for_persons
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_the_marker_columns_reach_no_table_no_listing_no_report_and_no_output
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_both_text_types_a_dictionary_of_text_and_every_integer_type_pass_and_are_listed_as_the_file_gives_them
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_files_whose_name_columns_differ_in_type_count_together_one_value_with_the_sum_of_its_rows
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_a_marker_text_and_the_marker_columns_names_in_the_footer_reach_no_table_file_message_or_output
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_a_file_whose_marker_column_cannot_be_decoded_is_still_read_for_its_six
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_through_a_step_the_tools_own_reads_of_each_of_the_three_files_are_the_last_8_bytes_the_footer_and_the_six[a-file-shorter-than-64-kib-compare]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_through_a_step_the_tools_own_reads_of_each_of_the_three_files_are_the_last_8_bytes_the_footer_and_the_six[b-markers-between-two-of-the-six-compare]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_through_a_step_the_tools_own_reads_of_each_of_the_three_files_are_the_last_8_bytes_the_footer_and_the_six[c-markers-last-and-the-64-kib-before-the-footer-are-theirs-compare]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_19_and_20_24_and_25_64_and_65_fall_on_different_sides
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_an_occupation_that_occurs_only_in_rows_that_are_not_employed_needs_no_entry[compare]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_a_null_needs_an_entry_of_its_own[sex-null_row0-entry0-null (1 rows)-compare]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_a_null_needs_an_entry_of_its_own[labour_status-null_row1-entry1-null (1 rows)-compare]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_a_null_needs_an_entry_of_its_own[occupation-null_row2-entry2-null (1 rows)-compare]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_a_null_needs_an_entry_of_its_own[places-null_row3-entry3-state="INVENTED State A", district=null (1 rows)-compare]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_an_entry_that_matches_no_row_is_printed_in_both_report_files_and_not_refused
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_the_report_of_the_hand_counted_tables_is_exactly_this
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_every_share_stands_beside_both_counts_and_is_the_one_functions
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_crosscheck_md_has_the_sentences_the_counts_and_the_same_numbers_as_the_json
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_no_key_and_no_column_is_named_for_a_verdict_or_a_threshold
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_a_bar_in_a_value_is_escaped_in_crosscheck_md_and_every_row_of_a_table_keeps_its_cells
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_1_of_400_is_printed_as_0_3_in_both_files
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_two_runs_of_compare_write_the_same_bytes
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_two_sides_that_differ_in_every_share_exit_0
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_a_run_changes_no_file_of_the_bundle_and_none_of_the_dataset
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_the_unchanged_bad_row_is_fine
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_end_to_end_on_the_synthetic_region_our_side_equals_persons_parquet_as_the_test_reads_it
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_an_out_that_is_an_empty_folder_or_a_deep_absent_one_is_used[compare]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_the_command_line_runs_the_three_steps_and_exits_0
30 failed, 325 passed in 8.79s
```
<!-- /evidence E102 -->

<!-- evidence E103 -->
**E103: exit 1** · 2027-01-02 01:28:27 UTC · 0 s · commit `756ee8279d57` · code `1d3c93e6b4a4` · 4 lines · SHA-256 `1a2113593329f0c53351da03c7169781e244d46384a94ba1fde7334456c34a11`

```
$ diff -r -x __pycache__ -x .pytest_cache -x .ruff_cache -x simkit.egg-info sim /tmp/aiops-141-r2/copies/m9/sim
diff -r -x __pycache__ -x .pytest_cache -x .ruff_cache -x simkit.egg-info sim/tools/pop_crosscheck.py /tmp/aiops-141-r2/copies/m9/sim/tools/pop_crosscheck.py
395,396d394
<             if any(resolved.iterdir()):  # THE --out emptiness check
<                 raise Stop(2, f"--out {out_text}: is not empty; the tool never overwrites, name another folder")
```
<!-- /evidence E103 -->

<!-- evidence E104 -->
**E104: exit 1** · 2027-01-02 01:28:32 UTC · 18 s · commit `756ee8279d57` · code `1d3c93e6b4a4` · 14 lines · SHA-256 `979e75cfde9bc815267b49a760b0ad066e7dfa153a63d4d7c03ca444f09de8f8`

```
$ cd /tmp/aiops-141-r2/copies/m9 && bash sim/tools/host_checks.sh sim/tests/unit/pop/test_pop_crosscheck.py --tb=no -rf

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
All checks passed!
.......................F................................................ [ 20%]
........................................................................ [ 40%]
........................................................................ [ 60%]
..............................FF........................................ [ 81%]
...................................................................      [100%]
=========================== short test summary info ============================
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_the_settings_file_is_checked_before_the_files_and_the_files_before_the_rest[values]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_an_out_that_is_not_empty_is_refused[values]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_an_out_that_is_not_empty_is_refused[compare]
3 failed, 352 passed in 8.90s
```
<!-- /evidence E104 -->

<!-- evidence E105 -->
**E105: exit 1** · 2027-01-02 01:28:55 UTC · 0 s · commit `756ee8279d57` · code `1d3c93e6b4a4` · 5 lines · SHA-256 `3783ec47ece1a4e1ca18b3505376fb80c3ca35e09e442a6360095c6bcd6feba9`

```
$ diff -r -x __pycache__ -x .pytest_cache -x .ruff_cache -x simkit.egg-info sim /tmp/aiops-141-r2/copies/m10/sim
diff -r -x __pycache__ -x .pytest_cache -x .ruff_cache -x simkit.egg-info sim/tools/pop_crosscheck.py /tmp/aiops-141-r2/copies/m10/sim/tools/pop_crosscheck.py
740c740
<         if sha != recorded[name]:
---
>         if sha != recorded[name] and name != "persons.parquet":
```
<!-- /evidence E105 -->

<!-- evidence E106 -->
**E106: exit 1** · 2027-01-02 01:29:02 UTC · 17 s · commit `756ee8279d57` · code `1d3c93e6b4a4` · 12 lines · SHA-256 `2d1478fe2a5aa933e6debac77cc28891a4d6712fc8c2d8b7bc59b91f926fb585`

```
$ cd /tmp/aiops-141-r2/copies/m10 && bash sim/tools/host_checks.sh sim/tests/unit/pop/test_pop_crosscheck.py --tb=no -rf

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
All checks passed!
........................................................................ [ 20%]
........................................................................ [ 40%]
...................................................................F.... [ 60%]
........................................................................ [ 81%]
...................................................................      [100%]
=========================== short test summary info ============================
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_a_persons_parquet_that_does_not_match_its_manifest_is_refused_with_both_hashes
1 failed, 354 passed in 8.91s
```
<!-- /evidence E106 -->

<!-- evidence E107 -->
**E107: exit 1** · 2027-01-02 01:29:26 UTC · 0 s · commit `756ee8279d57` · code `1d3c93e6b4a4` · 5 lines · SHA-256 `3fa659098e823d82fb910011bac59634be2aeb5f9a4c6d8274b8d88c52c0a06a`

```
$ diff -r -x __pycache__ -x .pytest_cache -x .ruff_cache -x simkit.egg-info sim /tmp/aiops-141-r2/copies/m11/sim
diff -r -x __pycache__ -x .pytest_cache -x .ruff_cache -x simkit.egg-info sim/tools/pop_crosscheck.py /tmp/aiops-141-r2/copies/m11/sim/tools/pop_crosscheck.py
999c999
<         raise Stop(2, _listed("rows of the dataset have no age:", without_age))
---
>         dataset.groups = Counter({key: rows for key, rows in dataset.groups.items() if key[1] is not None})
```
<!-- /evidence E107 -->

<!-- evidence E108 -->
**E108: exit 1** · 2027-01-02 01:29:31 UTC · 17 s · commit `756ee8279d57` · code `1d3c93e6b4a4` · 12 lines · SHA-256 `453ad1632b0b925f1a2087edcc23be57783a8dd2bc7812ec2bb3003d057bd3bb`

```
$ cd /tmp/aiops-141-r2/copies/m11 && bash sim/tools/host_checks.sh sim/tests/unit/pop/test_pop_crosscheck.py --tb=no -rf

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
All checks passed!
........................................................................ [ 20%]
...........................F............................................ [ 40%]
........................................................................ [ 60%]
........................................................................ [ 81%]
...................................................................      [100%]
=========================== short test summary info ============================
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_a_null_age_stops_compare_and_names_each_file_and_its_number_of_rows
1 failed, 354 passed in 8.95s
```
<!-- /evidence E108 -->

<!-- evidence E109 -->
**E109: exit 1** · 2027-01-02 01:29:53 UTC · 0 s · commit `756ee8279d57` · code `1d3c93e6b4a4` · 3 lines · SHA-256 `37553be75379560c6b9b8c5ee8b8eadd229c4512bf75bf138590cf4172d9a734`

```
$ diff -r -x __pycache__ -x .pytest_cache -x .ruff_cache -x simkit.egg-info sim /tmp/aiops-141-r2/copies/m12/sim
diff -r -x __pycache__ -x .pytest_cache -x .ruff_cache -x simkit.egg-info sim/tools/pop_crosscheck.py /tmp/aiops-141-r2/copies/m12/sim/tools/pop_crosscheck.py
836a837
>         "difference": [],
```
<!-- /evidence E109 -->

<!-- evidence E110 -->
**E110: exit 1** · 2027-01-02 01:29:59 UTC · 18 s · commit `756ee8279d57` · code `1d3c93e6b4a4` · 13 lines · SHA-256 `b16b9be693e39f34b15af9652d08cbbef9051aef20858fcc4ce8a2df781af87a`

```
$ cd /tmp/aiops-141-r2/copies/m12 && bash sim/tools/host_checks.sh sim/tests/unit/pop/test_pop_crosscheck.py --tb=no -rf

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
All checks passed!
........................................................................ [ 20%]
........................................................................ [ 40%]
..........................................................F..F.......... [ 60%]
........................................................................ [ 81%]
...................................................................      [100%]
=========================== short test summary info ============================
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_the_report_of_the_hand_counted_tables_is_exactly_this
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_no_key_and_no_column_is_named_for_a_verdict_or_a_threshold
2 failed, 353 passed in 8.92s
```
<!-- /evidence E110 -->

<!-- evidence E111 -->
**E111: exit 1** · 2027-01-02 01:30:22 UTC · 0 s · commit `756ee8279d57` · code `1d3c93e6b4a4` · 1 line · SHA-256 `d2895ff6b00a83ffcacf9359c6e1b41ea4184c366651a73fe878768de711ec72`

```
$ diff -r -x __pycache__ -x .pytest_cache -x .ruff_cache -x simkit.egg-info sim /tmp/aiops-141-r2/copies/s1/sim
Only in sim/tools: pop_crosscheck.py
```
<!-- /evidence E111 -->

<!-- evidence E112 -->
**E112: exit 0** · 2027-01-02 01:30:29 UTC · 0 s · commit `756ee8279d57` · code `1d3c93e6b4a4` · 1 line · SHA-256 `95ff8959f8869c1d1967549df5fcfc661f51e4c0aea5ec69731a60db5ce29f3b`

```
$ diff -r -x __pycache__ -x .pytest_cache -x .ruff_cache -x simkit.egg-info sim /tmp/aiops-141-r2/copies/s2/sim && ls /tmp/aiops-141-r2/copies/s2
sim
```
<!-- /evidence E112 -->

<!-- evidence E113 -->
**E113: exit 1** · 2027-01-02 01:30:34 UTC · 0 s · commit `756ee8279d57` · code `1d3c93e6b4a4` · 5 lines · SHA-256 `656ed95458af427115b8482ec526b7b9b591caefa519b31dd5e9f57ce8442da4`

```
$ diff -r -x __pycache__ -x .pytest_cache -x .ruff_cache -x simkit.egg-info sim /tmp/aiops-141-r2/copies/m13/sim
diff -r -x __pycache__ -x .pytest_cache -x .ruff_cache -x simkit.egg-info sim/tools/pop_crosscheck.py /tmp/aiops-141-r2/copies/m13/sim/tools/pop_crosscheck.py
517c517
<             parquet = pq.ParquetFile(file, metadata=metadata, pre_buffer=False)
---
>             parquet = pq.ParquetFile(file, metadata=metadata)
```
<!-- /evidence E113 -->

<!-- evidence E114 -->
**E114: exit 1** · 2027-01-02 01:30:39 UTC · 17 s · commit `756ee8279d57` · code `1d3c93e6b4a4` · 27 lines · SHA-256 `5477044ab4f2f1fe3ed57e2b48d318b4b325544c73b6f0ebac2988c1c2c3a47d`

```
$ cd /tmp/aiops-141-r2/copies/m13 && bash sim/tools/host_checks.sh sim/tests/unit/pop/test_pop_crosscheck.py --tb=no -rf

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
All checks passed!
...........F..............F........................F.....FFFFFFFFFFFFF.. [ 20%]
........................................................................ [ 40%]
........................................................................ [ 60%]
........................................................................ [ 81%]
...................................................................      [100%]
=========================== short test summary info ============================
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_the_source_imports_only_the_standard_library_pyarrow_and_yaml_and_takes_no_other_reading_route
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_every_reading_call_names_its_columns_the_six_for_the_dataset_and_the_five_for_persons
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_measured_which_bytes_an_open_and_a_read_of_the_six_ask_for
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_the_tools_own_reads_are_the_last_8_bytes_the_footer_and_the_six_columns_pages[a-file-shorter-than-64-kib]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_the_tools_own_reads_are_the_last_8_bytes_the_footer_and_the_six_columns_pages[b-markers-between-two-of-the-six]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_the_tools_own_reads_are_the_last_8_bytes_the_footer_and_the_six_columns_pages[c-markers-last-and-the-64-kib-before-the-footer-are-theirs]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_through_a_step_the_tools_own_reads_of_each_of_the_three_files_are_the_last_8_bytes_the_footer_and_the_six[a-file-shorter-than-64-kib-values]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_through_a_step_the_tools_own_reads_of_each_of_the_three_files_are_the_last_8_bytes_the_footer_and_the_six[a-file-shorter-than-64-kib-compare]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_through_a_step_the_tools_own_reads_of_each_of_the_three_files_are_the_last_8_bytes_the_footer_and_the_six[b-markers-between-two-of-the-six-values]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_through_a_step_the_tools_own_reads_of_each_of_the_three_files_are_the_last_8_bytes_the_footer_and_the_six[b-markers-between-two-of-the-six-compare]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_through_a_step_the_tools_own_reads_of_each_of_the_three_files_are_the_last_8_bytes_the_footer_and_the_six[c-markers-last-and-the-64-kib-before-the-footer-are-theirs-values]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_through_a_step_the_tools_own_reads_of_each_of_the_three_files_are_the_last_8_bytes_the_footer_and_the_six[c-markers-last-and-the-64-kib-before-the-footer-are-theirs-compare]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_measured_beneath_pythons_buffered_reader_a_raw_request_takes_in_every_byte_of_the_marker_columns_pages
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_the_requests_that_reach_the_raw_file_the_tools_real_open_gives_are_the_eight_each_for_the_bytes_it_got[a-file-shorter-than-64-kib]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_the_requests_that_reach_the_raw_file_the_tools_real_open_gives_are_the_eight_each_for_the_bytes_it_got[b-markers-between-two-of-the-six]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_the_requests_that_reach_the_raw_file_the_tools_real_open_gives_are_the_eight_each_for_the_bytes_it_got[c-markers-last-and-the-64-kib-before-the-footer-are-theirs]
16 failed, 339 passed in 9.00s
```
<!-- /evidence E114 -->

<!-- evidence E115 -->
**E115: exit 1** · 2027-01-02 01:31:01 UTC · 0 s · commit `756ee8279d57` · code `1d3c93e6b4a4` · 9 lines · SHA-256 `5494ff90a185e8ff0bb86e905ca1e1f70b0c9d8d278e29f043cea6e4201b004b`

```
$ diff -r -x __pycache__ -x .pytest_cache -x .ruff_cache -x simkit.egg-info sim /tmp/aiops-141-r2/copies/m14b/sim
diff -r -x __pycache__ -x .pytest_cache -x .ruff_cache -x simkit.egg-info sim/tools/pop_crosscheck.py /tmp/aiops-141-r2/copies/m14b/sim/tools/pop_crosscheck.py
515c515
<             metadata = pq.read_metadata(pa.BufferReader(footer + last))
---
>             pq.read_metadata(pa.BufferReader(footer + last))
517c517
<             parquet = pq.ParquetFile(file, metadata=metadata, pre_buffer=False)
---
>             parquet = pq.ParquetFile(file, pre_buffer=False)
```
<!-- /evidence E115 -->

<!-- evidence E116 -->
**E116: exit 1** · 2027-01-02 01:31:07 UTC · 17 s · commit `756ee8279d57` · code `1d3c93e6b4a4` · 27 lines · SHA-256 `efbb8e83b102bb258f9ab591ea497cf8df43e14e98638b79a4775d46346f9198`

```
$ cd /tmp/aiops-141-r2/copies/m14b && bash sim/tools/host_checks.sh sim/tests/unit/pop/test_pop_crosscheck.py --tb=no -rf

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
All checks passed!
...........F..............F........................F.....FFFFFFFFFFFFF.. [ 20%]
........................................................................ [ 40%]
........................................................................ [ 60%]
........................................................................ [ 81%]
...................................................................      [100%]
=========================== short test summary info ============================
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_the_source_imports_only_the_standard_library_pyarrow_and_yaml_and_takes_no_other_reading_route
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_every_reading_call_names_its_columns_the_six_for_the_dataset_and_the_five_for_persons
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_measured_which_bytes_an_open_and_a_read_of_the_six_ask_for
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_the_tools_own_reads_are_the_last_8_bytes_the_footer_and_the_six_columns_pages[a-file-shorter-than-64-kib]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_the_tools_own_reads_are_the_last_8_bytes_the_footer_and_the_six_columns_pages[b-markers-between-two-of-the-six]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_the_tools_own_reads_are_the_last_8_bytes_the_footer_and_the_six_columns_pages[c-markers-last-and-the-64-kib-before-the-footer-are-theirs]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_through_a_step_the_tools_own_reads_of_each_of_the_three_files_are_the_last_8_bytes_the_footer_and_the_six[a-file-shorter-than-64-kib-values]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_through_a_step_the_tools_own_reads_of_each_of_the_three_files_are_the_last_8_bytes_the_footer_and_the_six[a-file-shorter-than-64-kib-compare]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_through_a_step_the_tools_own_reads_of_each_of_the_three_files_are_the_last_8_bytes_the_footer_and_the_six[b-markers-between-two-of-the-six-values]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_through_a_step_the_tools_own_reads_of_each_of_the_three_files_are_the_last_8_bytes_the_footer_and_the_six[b-markers-between-two-of-the-six-compare]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_through_a_step_the_tools_own_reads_of_each_of_the_three_files_are_the_last_8_bytes_the_footer_and_the_six[c-markers-last-and-the-64-kib-before-the-footer-are-theirs-values]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_through_a_step_the_tools_own_reads_of_each_of_the_three_files_are_the_last_8_bytes_the_footer_and_the_six[c-markers-last-and-the-64-kib-before-the-footer-are-theirs-compare]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_measured_beneath_pythons_buffered_reader_a_raw_request_takes_in_every_byte_of_the_marker_columns_pages
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_the_requests_that_reach_the_raw_file_the_tools_real_open_gives_are_the_eight_each_for_the_bytes_it_got[a-file-shorter-than-64-kib]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_the_requests_that_reach_the_raw_file_the_tools_real_open_gives_are_the_eight_each_for_the_bytes_it_got[b-markers-between-two-of-the-six]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_the_requests_that_reach_the_raw_file_the_tools_real_open_gives_are_the_eight_each_for_the_bytes_it_got[c-markers-last-and-the-64-kib-before-the-footer-are-theirs]
16 failed, 339 passed in 8.85s
```
<!-- /evidence E116 -->

<!-- evidence E117 -->
**E117: exit 1** · 2027-01-02 01:31:31 UTC · 0 s · commit `756ee8279d57` · code `1d3c93e6b4a4` · 5 lines · SHA-256 `b1dbb8f13bd8b32f53c8891d3778c3d7c24f8826a570e5c4f5a39b5d49fd7ef2`

```
$ diff -r -x __pycache__ -x .pytest_cache -x .ruff_cache -x simkit.egg-info sim /tmp/aiops-141-r2/copies/m15/sim
diff -r -x __pycache__ -x .pytest_cache -x .ruff_cache -x simkit.egg-info sim/tools/pop_crosscheck.py /tmp/aiops-141-r2/copies/m15/sim/tools/pop_crosscheck.py
187c187
<     return open(path, "rb", buffering=0)
---
>     return open(path, "rb")
```
<!-- /evidence E117 -->

<!-- evidence E118 -->
**E118: exit 1** · 2027-01-02 01:31:36 UTC · 18 s · commit `756ee8279d57` · code `1d3c93e6b4a4` · 15 lines · SHA-256 `329c045bcbfdc67501dccf650604af2ada468098d090dbc10692438dc9a80ec8`

```
$ cd /tmp/aiops-141-r2/copies/m15 && bash sim/tools/host_checks.sh sim/tests/unit/pop/test_pop_crosscheck.py --tb=no -rf

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
All checks passed!
...........F.......................................................FFF.. [ 20%]
........................................................................ [ 40%]
........................................................................ [ 60%]
........................................................................ [ 81%]
...................................................................      [100%]
=========================== short test summary info ============================
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_the_source_imports_only_the_standard_library_pyarrow_and_yaml_and_takes_no_other_reading_route
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_the_requests_that_reach_the_raw_file_the_tools_real_open_gives_are_the_eight_each_for_the_bytes_it_got[a-file-shorter-than-64-kib]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_the_requests_that_reach_the_raw_file_the_tools_real_open_gives_are_the_eight_each_for_the_bytes_it_got[b-markers-between-two-of-the-six]
FAILED sim/tests/unit/pop/test_pop_crosscheck.py::test_the_requests_that_reach_the_raw_file_the_tools_real_open_gives_are_the_eight_each_for_the_bytes_it_got[c-markers-last-and-the-64-kib-before-the-footer-are-theirs]
4 failed, 351 passed in 8.88s
```
<!-- /evidence E118 -->

<!-- evidence E119 -->
**E119: exit 0** · 2027-01-02 01:31:59 UTC · 0 s · commit `756ee8279d57` · code `1d3c93e6b4a4` · 8 lines · SHA-256 `ee09bce271ce30304b17ff8a47cbafbc2263ef3fa8df0221d6ed0f0c4a66f1f0`

```
$ sha256sum sim/tools/pop_crosscheck.py sim/tools/pop_crosscheck.yaml sim/tests/unit/pop/test_pop_crosscheck.py && git status --short --untracked-files=all
9a30e4fd67c28a675513410ce704e29ac2955d27d34e9c64e1f14b1cd13e0e8d  sim/tools/pop_crosscheck.py
e7cb44acce097f1bccaf87b58a14e1fbc4c5b5c2156a1ce5835820e8d9224709  sim/tools/pop_crosscheck.yaml
b385425b9cb38b1e2c3b531c2f29780a2b621c8dd75c835bb855450e7ffebaa5  sim/tests/unit/pop/test_pop_crosscheck.py
 M docs/50-implementations/m5a-population.md
 M docs/60-evidence/m5a-population.md
?? sim/tests/unit/pop/test_pop_crosscheck.py
?? sim/tools/pop_crosscheck.py
?? sim/tools/pop_crosscheck.yaml
```
<!-- /evidence E119 -->

### After the commit: the task's verification and CI's steps

The entries from here on were recorded after the task's five files were committed as `c74435138697b9735e8a690a965a2bbb40ce3218`, and ran on that commit, which was the branch's head when they ran. They show what the commit holds, the task's verification again, and the steps that CI runs. This paragraph and these entries are not in that commit: they are committed after it. The entries above this heading were recorded before that commit, with the five files uncommitted. Each entry's first line gives its own time and commit.

<!-- evidence E120 -->
**E120: exit 0** · 2027-01-02 04:37:05 UTC · 0 s · commit `c74435138697` · code `1d3c93e6b4a4` · 1 line · SHA-256 `782a82f7c57f8324d01fb961d30e1f64d0a27d4c93f4cbde18c3365fa5197377`

```
$ git rev-parse HEAD
c74435138697b9735e8a690a965a2bbb40ce3218
```
<!-- /evidence E120 -->

<!-- evidence E121 -->
**E121: exit 0** · 2027-01-02 04:37:09 UTC · 0 s · commit `c74435138697` · code `1d3c93e6b4a4` · 1 line · SHA-256 `b1909632e09881becbf53d4fb601254e1a06b590ffd312d5779df39df8a54a68`

```
$ git status --short --untracked-files=all
 M docs/60-evidence/m5a-population.md
```
<!-- /evidence E121 -->

<!-- evidence E122 -->
**E122: exit 0** · 2027-01-02 04:37:13 UTC · 0 s · commit `c74435138697` · code `1d3c93e6b4a4` · 5 lines · SHA-256 `318113d7d4d95e62efba254fea8824550b3a5595b935a0bb8bce1da6a05fc63c`

```
$ git diff --name-only origin/main...HEAD
docs/50-implementations/m5a-population.md
docs/60-evidence/m5a-population.md
sim/tests/unit/pop/test_pop_crosscheck.py
sim/tools/pop_crosscheck.py
sim/tools/pop_crosscheck.yaml
```
<!-- /evidence E122 -->

<!-- evidence E123 -->
**E123: exit 0** · 2027-01-02 04:37:18 UTC · 0 s · commit `c74435138697` · code `1d3c93e6b4a4` · no output · SHA-256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`

```
$ git diff --check origin/main...HEAD
```
<!-- /evidence E123 -->

<!-- evidence E124 -->
**E124: exit 0** · 2027-01-02 04:37:24 UTC · 0 s · commit `c74435138697` · code `1d3c93e6b4a4` · 1 line · SHA-256 `b32e86d9ca60d82b48d8d37999fe22d029681fa0970d637928693346efa49ece`

```
$ git log --format="%H %P %s" origin/main..HEAD
c74435138697b9735e8a690a965a2bbb40ce3218 756ee8279d57f74f2bb5e7923dca433162f222c6 build(m5a): task 16, the cross-check tool and its tests (#141)
```
<!-- /evidence E124 -->

<!-- evidence E125 -->
**E125: exit 0** · 2027-01-02 04:37:28 UTC · 0 s · commit `c74435138697` · code `1d3c93e6b4a4` · 1 line · SHA-256 `5a44d06d8ebb36c6dd9109c4d0fcd62b8c52229d65ef34cde0d5c7058e0e6b0b`

```
$ git rev-parse --abbrev-ref HEAD
aiops/m5a-task16
```
<!-- /evidence E125 -->

<!-- evidence E126 -->
**E126: exit 0** · 2027-01-02 04:37:33 UTC · 0 s · commit `c74435138697` · code `1d3c93e6b4a4` · 4 lines · SHA-256 `99c442647f0aece4f5d43c00986d60e308e05182d736819ecfef8e01de390c1c`

```
$ sha256sum sim/tools/pop_crosscheck.py sim/tools/pop_crosscheck.yaml sim/tests/unit/pop/test_pop_crosscheck.py docs/50-implementations/m5a-population.md
9a30e4fd67c28a675513410ce704e29ac2955d27d34e9c64e1f14b1cd13e0e8d  sim/tools/pop_crosscheck.py
e7cb44acce097f1bccaf87b58a14e1fbc4c5b5c2156a1ce5835820e8d9224709  sim/tools/pop_crosscheck.yaml
b385425b9cb38b1e2c3b531c2f29780a2b621c8dd75c835bb855450e7ffebaa5  sim/tests/unit/pop/test_pop_crosscheck.py
22355ca2f59afab32e518bf5cf970408325d28ce587002864548215fafffcd25  docs/50-implementations/m5a-population.md
```
<!-- /evidence E126 -->

<!-- evidence E127 -->
**E127: exit 0** · 2027-01-02 04:37:38 UTC · 17 s · commit `c74435138697` · code `1d3c93e6b4a4` · 10 lines · SHA-256 `988f8261d3dd4080ef16bc1a4850b196b8dae8e9a9dd5dff2319da575566e093`

```
$ bash sim/tools/host_checks.sh sim/tests/unit/pop/test_pop_crosscheck.py

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
All checks passed!
........................................................................ [ 20%]
........................................................................ [ 40%]
........................................................................ [ 60%]
........................................................................ [ 81%]
...................................................................      [100%]
355 passed in 8.90s
```
<!-- /evidence E127 -->

<!-- evidence E128 -->
**E128: exit 0** · 2027-01-02 04:38:06 UTC · 81 s · commit `c74435138697` · code `1d3c93e6b4a4` · 27 lines, the last 20 shown · SHA-256 `e313478c642985da403f2f5b8066bc3bb713e8b34874fd6dba3f2d1dc7e05b8d`

```
$ bash sim/tools/host_checks.sh
........................................................................ [ 18%]
........................................................................ [ 22%]
........................................................................ [ 27%]
........................................................................ [ 31%]
........................................................................ [ 36%]
........................................................................ [ 41%]
........................................................................ [ 45%]
........................................................................ [ 50%]
........................................................................ [ 54%]
........................................................................ [ 59%]
........................................................................ [ 63%]
........................................................................ [ 68%]
........................................................................ [ 72%]
........................................................................ [ 77%]
........................................................................ [ 82%]
........................................................................ [ 86%]
........................................................................ [ 91%]
........................................................................ [ 95%]
...................................................................      [100%]
1579 passed, 126 deselected in 72.47s (0:01:12)
```
<!-- /evidence E128 -->

<!-- evidence E129 -->
**E129: exit 0** · 2027-01-02 04:39:31 UTC · 17 s · commit `c74435138697` · code `1d3c93e6b4a4` · 22 lines, the last 20 shown · SHA-256 `442d21ed844fc1df5ba49c1ada797923e3d470581465fd99cc48e2040179209f`

```
$ bash lambdas/checks.sh lambdas/expand lambdas/summary cli
[notice] To update, run: pip install --upgrade pip
== lambdas/expand

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
..............................                                           [100%]
30 passed in 0.18s
== lambdas/summary

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
........................................................................ [ 64%]
.......................................                                  [100%]
111 passed in 0.54s
== cli

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
.............................................                            [100%]
45 passed in 0.80s
```
<!-- /evidence E129 -->

<!-- evidence E130 -->
**E130: exit 0** · 2027-01-02 04:39:53 UTC · 32 s · commit `c74435138697` · code `1d3c93e6b4a4` · 437 lines, the last 20 shown · SHA-256 `f78046861017abaa35bd0543a5446e2b800a25629c8bf099573b30b0f99f33f5`

```
$ bash infra/scripts/ci-local.sh
+ npx cdk synth --quiet -c stage=dev
WARNING No cross-stack-reference strength configured, defaulting to "strong". We recommend you set feature flag "@aws-cdk/core:defaultCrossStackReferences" to "both", then deploy everywhere, then set it to "weak". Alternatively, set it to "strong" explicitly to lock in the current producer-protecting behavior. (See: https://github.com/aws/aws-cdk/blob/main/packages/aws-cdk-lib/README.md#reference- [line cut]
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
```
<!-- /evidence E130 -->

<!-- evidence E131 -->
**E131: exit 0** · 2027-01-02 04:40:30 UTC · 151 s · commit `c74435138697` · code `1d3c93e6b4a4` · image `simkit:dev 779c31f134f6` built · 154 lines, the last 20 shown · SHA-256 `70c067386ac503702f5a92a828d0a98b600a09764d276a6b7a94bfd89a3cc1f5`

```
$ docker build -q -t simkit:dev sim && docker run --memory 8g --rm --network none simkit:dev pytest -m golden -v
PASSED                  [ 86%]
tests/golden/test_m5b.py::test_world_routes_are_sorted_and_hold_no_types PASSED [ 87%]
tests/golden/test_m5b.py::test_same_routes_in_both_worlds PASSED         [ 88%]
tests/golden/test_m5b_defaults.py::test_m5b_defaults_packaged_file_equals_the_image PASSED [ 88%]
tests/golden/test_m5b_defaults.py::test_m5b_defaults_regenerate_byte_identical PASSED [ 89%]
tests/golden/test_m5b_sumo.py::test_m5b_sumo_distribution_members_seed_and_shared_stream PASSED [ 90%]
tests/golden/test_m5b_sumo.py::test_m5b_sumo_types_defined_twice_or_not_at_all_exit_1 PASSED [ 91%]
tests/golden/test_m5b_sumo.py::test_m5b_sumo_fractional_departures_and_run_edges PASSED [ 92%]
tests/golden/test_m5b_sumo.py::test_m5b_sumo_variable_speed_signs PASSED [ 92%]
tests/golden/test_m5b_sumo.py::test_m5b_sumo_rerouter_needs_edges_and_soft_closing PASSED [ 93%]
tests/golden/test_m5b_sumo.py::test_m5b_sumo_lane_closings PASSED        [ 94%]
tests/golden/test_m5b_sumo.py::test_m5b_sumo_lane_closing_cuts_a_kerb_lane_turn PASSED [ 95%]
tests/golden/test_m5b_sumo.py::test_m5b_sumo_delivery_trips PASSED       [ 96%]
tests/golden/test_m5b_sumo.py::test_m5b_sumo_delivery_on_service_roads[delivery pedestrian bicycle--truck-True-1-is not allowed on any lane of via edge] PASSED [ 96%]
tests/golden/test_m5b_sumo.py::test_m5b_sumo_delivery_on_service_roads[delivery pedestrian bicycle--truck-False-1-has no valid route] PASSED [ 97%]
tests/golden/test_m5b_sumo.py::test_m5b_sumo_delivery_on_service_roads[delivery pedestrian bicycle--delivery-True-0-] PASSED [ 98%]
tests/golden/test_m5b_sumo.py::test_m5b_sumo_delivery_on_service_roads[-delivery pedestrian bicycle-truck-False-1-is not allowed to depart] PASSED [ 99%]
tests/golden/test_m5b_sumo.py::test_m5b_sumo_traci_from_sumo_tools PASSED [100%]

=============== 126 passed, 1579 deselected in 143.53s (0:02:23) ===============
```
<!-- /evidence E131 -->

<!-- evidence E132 -->
**E132: exit 0** · 2027-01-02 04:43:11 UTC · 2 s · commit `c74435138697` · code `1d3c93e6b4a4` · image `simkit:dev 779c31f134f6` · 9 lines · SHA-256 `34b95bab3a1fce628ba99664f832177b9be2a759d96a5723f3765c4814169ba9`

```
$ docker run --memory 8g --rm --network none -v "$PWD/sim/tests:/s:ro" -v "$PWD/sim/tools:/t:ro" simkit:dev python /t/check_bundles.py /s/golden
net: 2 file hashes match
w1: 1 file hashes match
w1: begin 79200.0 end 80100.0; loaded 113 inserted 113 running 8 waiting 0; teleports 0; collisions 0; warnings 0
w1-overload: 1 file hashes match
w1-overload: begin 79200.0 end 80100.0; loaded 722 inserted 128 running 124 waiting 594; teleports 4; collisions 0; warnings 8
w2-dry: 1 file hashes match
w2-dry: begin 79200.0 end 80100.0; loaded 103 inserted 103 running 9 waiting 0; teleports 0; collisions 0; warnings 0
w2-storm: 1 file hashes match
w2-storm: begin 79200.0 end 80100.0; loaded 103 inserted 103 running 9 waiting 0; teleports 0; collisions 0; warnings 0
```
<!-- /evidence E132 -->

<!-- evidence E133 -->
**E133: exit 0** · 2027-01-02 04:43:17 UTC · 22 s · commit `c74435138697` · code `1d3c93e6b4a4` · 123 lines, the last 20 shown · SHA-256 `27415d94ec959d1a64dc50175ca02d6f629fba3653d142c2d2b7e8d042aeec26`

```
$ bash sim/tools/check_golden_m4.sh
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
```
<!-- /evidence E133 -->

<!-- evidence E134 -->
**E134: exit 0** · 2027-01-02 04:43:43 UTC · 0 s · commit `c74435138697` · code `1d3c93e6b4a4` · 1 line · SHA-256 `b1909632e09881becbf53d4fb601254e1a06b590ffd312d5779df39df8a54a68`

```
$ git status --short --untracked-files=all
 M docs/60-evidence/m5a-population.md
```
<!-- /evidence E134 -->

<!-- evidence E135 -->
**E135: exit 0** · 2027-01-02 04:43:47 UTC · 0 s · commit `c74435138697` · code `1d3c93e6b4a4` · 1 line · SHA-256 `514356c821cd51d58ea90cf8c3905f3f5ae7a802b5a1bb99e34c2fa6a2bdb78a`

```
$ git diff --numstat
257	0	docs/60-evidence/m5a-population.md
```
<!-- /evidence E135 -->
