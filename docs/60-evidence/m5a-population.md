# M5a Population generator: evidence (stage 60)

Real output of every task's verification command from `.kiro/specs/m5a-population/tasks.md`, tasks 1–10, run in order on 7 Dec 2026 on the build branch at commit `b665bfc`, on Windows 11 with Git Bash and Docker Desktop. Each block starts with the command as run and ends with its exit code. The pytest commands are tasks.md's with `-vv` added, so every test is named. Only pip upgrade notices and blank lines are removed.

Nothing ran against AWS. `cdk synth` ran only inside `infra/scripts/ci-local.sh`, in a container with no network and no credentials. The upload script ran only in its test, in a container, against a stub `aws` first on `PATH` with the environment sealed. Every table, polygon and trip model used here is the invented synthetic region (D7); no real figure was read. Task 12, at the end, is the exception: it was run on 24 Dec 2026 and reads the real sources.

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
