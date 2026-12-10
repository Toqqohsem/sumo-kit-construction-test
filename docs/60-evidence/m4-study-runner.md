# M4 Study runner: evidence (stage 60)
Real output of every task's verification command from `.kiro/specs/m4-study-runner/tasks.md`, run in order on 7 Dec 2026 on the build branch, on Windows 11 with Git Bash and Docker Desktop. Each block starts with the command as tasks.md gives it and ends with its exit code. Only download progress bars, pip upgrade notices and blank lines are removed. Nothing ran against AWS: `cdk synth` ran only inside `infra/scripts/ci-local.sh`, in a container with no network and no credentials.

## Task 1: Study spec, expansion and plan id

```
$ bash sim/tools/host_checks.sh sim/tests/unit/test_study.py sim/tests/unit/test_schema_export.py -vv
All checks passed!
============================= test session starts ==============================
platform linux -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0 -- /usr/local/bin/python3.12
cachedir: .pytest_cache
rootdir: /w/sim
configfile: pyproject.toml
collecting ... collected 35 items
sim/tests/unit/test_study.py::test_model_accepts_the_full_spec_example_with_worlds PASSED [  2%]
sim/tests/unit/test_study.py::test_worlds_must_match_conditions_exactly PASSED [  5%]
sim/tests/unit/test_study.py::test_study_id_ending_in_execution_suffix_is_refused[s1-a2] PASSED [  8%]
sim/tests/unit/test_study.py::test_study_id_ending_in_execution_suffix_is_refused[klv-a10] PASSED [ 11%]
sim/tests/unit/test_study.py::test_study_id_ending_in_execution_suffix_is_refused[x-a0] PASSED [ 14%]
sim/tests/unit/test_study.py::test_study_ids_that_only_look_alike_pass[study-a] PASSED [ 17%]
sim/tests/unit/test_study.py::test_study_ids_that_only_look_alike_pass[klv-a1b] PASSED [ 20%]
sim/tests/unit/test_study.py::test_study_ids_that_only_look_alike_pass[a2] PASSED [ 22%]
sim/tests/unit/test_study.py::test_invalid_specs_are_refused[change0] PASSED [ 25%]
sim/tests/unit/test_study.py::test_invalid_specs_are_refused[change1] PASSED [ 28%]
sim/tests/unit/test_study.py::test_invalid_specs_are_refused[change2] PASSED [ 31%]
sim/tests/unit/test_study.py::test_invalid_specs_are_refused[change3] PASSED [ 34%]
sim/tests/unit/test_study.py::test_invalid_specs_are_refused[change4] PASSED [ 37%]
sim/tests/unit/test_study.py::test_invalid_specs_are_refused[change5] PASSED [ 40%]
sim/tests/unit/test_study.py::test_invalid_specs_are_refused[change6] PASSED [ 42%]
sim/tests/unit/test_study.py::test_invalid_specs_are_refused[change7] PASSED [ 45%]
sim/tests/unit/test_study.py::test_invalid_specs_are_refused[change8] PASSED [ 48%]
sim/tests/unit/test_study.py::test_invalid_specs_are_refused[change9] PASSED [ 51%]
sim/tests/unit/test_study.py::test_full_spec_example_expands_to_480_delivery_runs_and_40_baselines PASSED [ 54%]
sim/tests/unit/test_study.py::test_baselines_per_condition_closure_and_seed PASSED [ 57%]
sim/tests/unit/test_study.py::test_count_is_arithmetic_and_a_huge_seed_count_is_refused_fast PASSED [ 60%]
sim/tests/unit/test_study.py::test_cap_and_allow_large PASSED            [ 62%]
sim/tests/unit/test_study.py::test_runs_take_their_world_from_their_condition PASSED [ 65%]
sim/tests/unit/test_study.py::test_every_run_has_render_false_and_its_own_id PASSED [ 68%]
sim/tests/unit/test_study.py::test_seeds_n_means_one_to_n_and_a_list_is_exact PASSED [ 71%]
sim/tests/unit/test_study.py::test_duplicate_variant_ids_are_refused_naming_both PASSED [ 74%]
sim/tests/unit/test_study.py::test_two_expansions_are_byte_identical_and_sorted PASSED [ 77%]
sim/tests/unit/test_study.py::test_variant_id_vectors_round_trip_through_run_input PASSED [ 80%]
sim/tests/unit/test_study.py::test_delivery_grid_covers_every_combination_in_spec_order PASSED [ 82%]
sim/tests/unit/test_study.py::test_plan_id_ignores_seed_condition_and_world_and_nothing_else PASSED [ 85%]
sim/tests/unit/test_schema_export.py::test_committed_schemas_equal_fresh_export PASSED [ 88%]
sim/tests/unit/test_schema_export.py::test_column_types_are_m1_types PASSED [ 91%]
sim/tests/unit/test_schema_export.py::test_no_reserved_or_duplicate_column_names PASSED [ 94%]
sim/tests/unit/test_schema_export.py::test_sort_keys_are_columns PASSED  [ 97%]
sim/tests/unit/test_schema_export.py::test_every_table_has_variant_id_and_units_on_numbers PASSED [100%]
============================== 35 passed in 0.78s ==============================
exit 0
```

## Task 2: Summary contract

```
$ bash sim/tools/host_checks.sh sim/tests/unit/test_summary_model.py sim/tests/unit/test_schema_export.py -vv
All checks passed!
============================= test session starts ==============================
platform linux -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0 -- /usr/local/bin/python3.12
cachedir: .pytest_cache
rootdir: /w/sim
configfile: pyproject.toml
collecting ... collected 14 items
sim/tests/unit/test_summary_model.py::test_the_design_example_validates_and_round_trips PASSED [  7%]
sim/tests/unit/test_summary_model.py::test_kpi_order PASSED              [ 14%]
sim/tests/unit/test_summary_model.py::test_image_digest_is_nullable_for_a_study_with_no_record PASSED [ 21%]
sim/tests/unit/test_summary_model.py::test_a_null_statistic_needs_a_reason_and_values_need_none PASSED [ 28%]
sim/tests/unit/test_summary_model.py::test_lower_bound_and_null_reason_on_each_statistic PASSED [ 35%]
sim/tests/unit/test_summary_model.py::test_counts_must_add_up PASSED     [ 42%]
sim/tests/unit/test_summary_model.py::test_labels_are_an_enum PASSED     [ 50%]
sim/tests/unit/test_summary_model.py::test_unknown_fields_are_refused PASSED [ 57%]
sim/tests/unit/test_summary_model.py::test_schema_export_includes_the_summary_and_study_spec PASSED [ 64%]
sim/tests/unit/test_schema_export.py::test_committed_schemas_equal_fresh_export PASSED [ 71%]
sim/tests/unit/test_schema_export.py::test_column_types_are_m1_types PASSED [ 78%]
sim/tests/unit/test_schema_export.py::test_no_reserved_or_duplicate_column_names PASSED [ 85%]
sim/tests/unit/test_schema_export.py::test_sort_keys_are_columns PASSED  [ 92%]
sim/tests/unit/test_schema_export.py::test_every_table_has_variant_id_and_units_on_numbers PASSED [100%]
============================== 14 passed in 0.62s ==============================
exit 0
```

## Task 3: Light imports

```
$ bash sim/tools/host_checks.sh sim/tests/unit/test_import_light.py -vv
All checks passed!
============================= test session starts ==============================
platform linux -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0 -- /usr/local/bin/python3.12
cachedir: .pytest_cache
rootdir: /w/sim
configfile: pyproject.toml
collecting ... collected 2 items
sim/tests/unit/test_import_light.py::test_light_modules_import_without_pyarrow_or_sumolib PASSED [ 50%]
sim/tests/unit/test_import_light.py::test_the_blocker_really_blocks PASSED [100%]
============================== 2 passed in 0.49s ===============================
exit 0
```

## Task 4: S3 store (CI's simkit steps, the image with boto3, the golden test)

```
$ bash sim/tools/host_checks.sh && docker build -t simkit:ci sim && docker run --rm --network none simkit:ci pytest -m golden -q
All checks passed!
........................................................................ [ 25%]
........................................................................ [ 50%]
........................................................................ [ 75%]
........................................................................ [100%]
288 passed, 9 deselected in 33.53s
#0 building with "desktop-linux" instance using docker driver
#1 [internal] load build definition from Dockerfile
#1 transferring dockerfile: 1.37kB done
#1 DONE 0.3s
#2 [internal] load metadata for docker.io/library/python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016
#2 DONE 2.3s
#3 [internal] load .dockerignore
#3 transferring context: 136B done
#3 DONE 0.2s
#4 [1/9] FROM docker.io/library/python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016
#4 ...
#5 [internal] load build context
#5 DONE 0.0s
#4 [1/9] FROM docker.io/library/python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016
#4 resolve docker.io/library/python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016
#4 resolve docker.io/library/python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016 1.2s done
#4 DONE 1.3s
#5 [internal] load build context
#5 transferring context: 8.70kB done
#5 DONE 0.4s
#6 [3/9] WORKDIR /opt/simkit
#6 CACHED
#7 [4/9] COPY requirements.lock ./
#7 CACHED
#8 [5/9] RUN pip install --require-hashes --only-binary=:all: --no-deps -r requirements.lock
#8 CACHED
#9 [6/9] COPY pyproject.toml ./
#9 CACHED
#10 [7/9] COPY simkit ./simkit
#10 CACHED
#11 [8/9] COPY tests ./tests
#11 CACHED
#12 [2/9] RUN apt-get update  && apt-get install -y --no-install-recommends libx11-6 libxext6 libxrender1 libgl1 libatomic1 libexpat1  && rm -rf /var/lib/apt/lists/*
#12 CACHED
#13 [9/9] RUN pip install --no-deps --no-build-isolation .  && useradd --create-home --uid 10001 simkit
#13 CACHED
#14 exporting to image
#14 exporting layers done
#14 exporting manifest sha256:89092178ce81713c801e92f40cde91f11f514995f9479b5fc31e835c3bd12fa0 0.1s done
#14 exporting config sha256:0c8e2d86f4c28f06bd6f030dd7f240d5c35a7c510086d79af222b56f5297d7a0
#14 exporting config sha256:0c8e2d86f4c28f06bd6f030dd7f240d5c35a7c510086d79af222b56f5297d7a0 0.1s done
#14 exporting attestation manifest sha256:3e1bf37e50393227cafec94b4ec191afc3d11c0bc8c951f33b4c0f07a8269a06
#14 exporting attestation manifest sha256:3e1bf37e50393227cafec94b4ec191afc3d11c0bc8c951f33b4c0f07a8269a06 0.5s done
#14 exporting manifest list sha256:f145ef671139550d950c4af7dbe0bb47a246ce1c28bc2fe73ea158190e463086
#14 exporting manifest list sha256:f145ef671139550d950c4af7dbe0bb47a246ce1c28bc2fe73ea158190e463086 0.4s done
#14 naming to docker.io/library/simkit:ci
#14 naming to docker.io/library/simkit:ci 0.1s done
#14 unpacking to docker.io/library/simkit:ci 0.1s done
#14 DONE 1.9s
 1 warning found (use docker --debug to expand):
 - FromPlatformFlagConstDisallowed: FROM --platform flag should not use constant value "linux/amd64" (line 4)
View build details: docker-desktop://dashboard/build/desktop-linux/desktop-linux/gplbxa96yu83pguu0ve66jwh8
..
[golden 3] XML vs Parquet: 4 differing values [('edgedata', 'distance', 2436.09, 2436.08), ('gate_queue', 'max_jam_length_in_meters', 49.5, 49.51), ('gate_queue', 'jam_length_in_meters_sum', 9563.45, 9563.46), ('gate_queue', 'max_jam_length_in_meters', 50.8, 50.81)]
.......                                                                [100%]
9 passed, 288 deselected in 7.38s
exit 0
```

## Task 5: simkit expand and the run deadline

```
$ bash sim/tools/host_checks.sh sim/tests/unit/test_cli_expand.py sim/tests/unit/test_deadline.py sim/tests/unit/test_runner.py -vv
All checks passed!
============================= test session starts ==============================
platform linux -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0 -- /usr/local/bin/python3.12
cachedir: .pytest_cache
rootdir: /w/sim
configfile: pyproject.toml
collecting ... collected 22 items
sim/tests/unit/test_cli_expand.py::test_expand_prints_variants_jsonl PASSED [  4%]
sim/tests/unit/test_cli_expand.py::test_expand_writes_out_file_with_lf_endings PASSED [  9%]
sim/tests/unit/test_cli_expand.py::test_invalid_field_exits_2_naming_the_field PASSED [ 13%]
sim/tests/unit/test_cli_expand.py::test_missing_world_exits_2 PASSED     [ 18%]
sim/tests/unit/test_cli_expand.py::test_over_the_cap_exits_2_naming_the_count PASSED [ 22%]
sim/tests/unit/test_cli_expand.py::test_not_yaml_exits_2_and_missing_file_exits_3 PASSED [ 27%]
sim/tests/unit/test_deadline.py::test_flag_then_environment_then_none PASSED [ 31%]
sim/tests/unit/test_deadline.py::test_a_bad_deadline_is_invalid_input[0.0-None] PASSED [ 36%]
sim/tests/unit/test_deadline.py::test_a_bad_deadline_is_invalid_input[-1.0-None] PASSED [ 40%]
sim/tests/unit/test_deadline.py::test_a_bad_deadline_is_invalid_input[None-abc] PASSED [ 45%]
sim/tests/unit/test_deadline.py::test_a_bad_deadline_is_invalid_input[None-0] PASSED [ 50%]
sim/tests/unit/test_deadline.py::test_deadline_flag_stops_a_slow_sumo_writes_nothing_and_exits_7 PASSED [ 54%]
sim/tests/unit/test_deadline.py::test_environment_deadline_does_the_same_without_the_flag PASSED [ 59%]
sim/tests/unit/test_deadline.py::test_a_deadline_already_passed_exits_7_without_starting_sumo PASSED [ 63%]
sim/tests/unit/test_deadline.py::test_a_deadline_that_passes_after_sumo_exited_still_uploads_everything PASSED [ 68%]
sim/tests/unit/test_deadline.py::test_with_neither_flag_nor_variable_the_run_completes PASSED [ 72%]
sim/tests/unit/test_deadline.py::test_a_sumo_that_ignores_sigterm_is_killed_after_the_grace_period PASSED [ 77%]
sim/tests/unit/test_deadline.py::test_sigterm_with_a_stubborn_sumo_is_bounded_too PASSED [ 81%]
sim/tests/unit/test_runner.py::test_success_writes_outputs_and_log PASSED [ 86%]
sim/tests/unit/test_runner.py::test_sumo_error_maps_to_exit_4_with_bounded_tail PASSED [ 90%]
sim/tests/unit/test_runner.py::test_missing_binary_is_a_sumo_error PASSED [ 95%]
sim/tests/unit/test_runner.py::test_sigterm_stops_sumo_and_exits_143 PASSED [100%]
============================= 22 passed in 16.60s ==============================
exit 0
```

## Task 6: Expand Lambda

```
$ bash lambdas/checks.sh lambdas/expand && docker build -f lambdas/expand/Dockerfile -t sumo-sim-expand . && docker run --rm --entrypoint python sumo-sim-expand -c "import boto3, sumo_expand.handler, simkit.study; print('ok, boto3', boto3.__version__)"
== lambdas/expand
...................                                                      [100%]
19 passed in 0.43s
#0 building with "desktop-linux" instance using docker driver
#1 [internal] load build definition from Dockerfile
#1 transferring dockerfile:
#1 transferring dockerfile: 1.03kB done
#1 DONE 0.3s
#2 [internal] load metadata for public.ecr.aws/lambda/python:3.12@sha256:755c7aa5c7c491065fbf1cef5521f2af6bda776b0e26711641b25e315d6d693f
#2 DONE 0.6s
#3 [internal] load .dockerignore
#3 transferring context: 340B done
#3 DONE 0.2s
#4 [internal] load build context
#4 DONE 0.0s
#5 [1/7] FROM public.ecr.aws/lambda/python:3.12@sha256:755c7aa5c7c491065fbf1cef5521f2af6bda776b0e26711641b25e315d6d693f
#5 resolve public.ecr.aws/lambda/python:3.12@sha256:755c7aa5c7c491065fbf1cef5521f2af6bda776b0e26711641b25e315d6d693f
#5 resolve public.ecr.aws/lambda/python:3.12@sha256:755c7aa5c7c491065fbf1cef5521f2af6bda776b0e26711641b25e315d6d693f 0.5s done
#5 DONE 0.5s
#4 [internal] load build context
#4 transferring context: 15.71kB done
#4 DONE 0.3s
#6 [2/7] COPY lambdas/requirements.lock /tmp/requirements.lock
#6 CACHED
#7 [3/7] RUN pip install --no-cache-dir --require-hashes --only-binary=:all: --no-deps -r /tmp/requirements.lock
#7 CACHED
#8 [4/7] COPY sim/pyproject.toml /opt/simkit/pyproject.toml
#8 CACHED
#9 [5/7] COPY sim/simkit /opt/simkit/simkit
#9 CACHED
#10 [6/7] COPY lambdas/expand /opt/sumo_expand
#10 CACHED
#11 [7/7] RUN pip install --no-cache-dir --no-deps --no-build-isolation /opt/simkit /opt/sumo_expand  && rm -rf /opt/simkit /opt/sumo_expand
#11 CACHED
#12 exporting to image
#12 exporting layers done
#12 exporting manifest sha256:f2df58c621e39826a967e52918959cd8e80e43fe29514bcc3de6136fe505c59d 0.1s done
#12 exporting config sha256:dc7e396e74ceca8e4dc5789c0bab6ffd28801689a57779de94fa6a3e3fe33b1f
#12 exporting config sha256:dc7e396e74ceca8e4dc5789c0bab6ffd28801689a57779de94fa6a3e3fe33b1f 0.1s done
#12 exporting attestation manifest sha256:332eade6004ba0fc7069c7a4812cfb5d3227e560aca9c10e565cc732687f3674
#12 exporting attestation manifest sha256:332eade6004ba0fc7069c7a4812cfb5d3227e560aca9c10e565cc732687f3674 0.5s done
#12 exporting manifest list sha256:c87cb55e8ef0776dc515352763748b433847fd9cca274f68f2a4fc0cb53473fb
#12 exporting manifest list sha256:c87cb55e8ef0776dc515352763748b433847fd9cca274f68f2a4fc0cb53473fb 0.3s done
#12 naming to docker.io/library/sumo-sim-expand:latest
#12 naming to docker.io/library/sumo-sim-expand:latest 0.1s done
#12 unpacking to docker.io/library/sumo-sim-expand:latest 0.1s done
#12 DONE 1.7s
View build details: docker-desktop://dashboard/build/desktop-linux/desktop-linux/jytoyr1tkpeuw8tas4nzhv050
ok, boto3 1.43.127
exit 0
```

## Task 7: Summary Lambda

```
$ bash lambdas/checks.sh lambdas/summary && docker build -f lambdas/summary/Dockerfile -t sumo-sim-summary .
== lambdas/summary
..................................................                       [100%]
50 passed in 0.53s
#0 building with "desktop-linux" instance using docker driver
#1 [internal] load build definition from Dockerfile
#1 transferring dockerfile: 30B
#1 transferring dockerfile: 1.05kB done
#1 DONE 0.3s
#2 [internal] load metadata for public.ecr.aws/lambda/python:3.12@sha256:755c7aa5c7c491065fbf1cef5521f2af6bda776b0e26711641b25e315d6d693f
#2 DONE 0.6s
#3 [internal] load .dockerignore
#3 transferring context: 340B done
#3 DONE 0.3s
#4 [internal] load build context
#4 DONE 0.0s
#5 [1/7] FROM public.ecr.aws/lambda/python:3.12@sha256:755c7aa5c7c491065fbf1cef5521f2af6bda776b0e26711641b25e315d6d693f
#5 resolve public.ecr.aws/lambda/python:3.12@sha256:755c7aa5c7c491065fbf1cef5521f2af6bda776b0e26711641b25e315d6d693f
#5 resolve public.ecr.aws/lambda/python:3.12@sha256:755c7aa5c7c491065fbf1cef5521f2af6bda776b0e26711641b25e315d6d693f 0.4s done
#5 DONE 0.5s
#4 [internal] load build context
#4 transferring context: 63.83kB 0.0s done
#4 DONE 0.3s
#6 [2/7] COPY lambdas/requirements.lock /tmp/requirements.lock
#6 CACHED
#7 [3/7] RUN pip install --no-cache-dir --require-hashes --only-binary=:all: --no-deps -r /tmp/requirements.lock
#7 CACHED
#8 [4/7] COPY sim/pyproject.toml /opt/simkit/pyproject.toml
#8 CACHED
#9 [5/7] COPY sim/simkit /opt/simkit/simkit
#9 CACHED
#10 [6/7] COPY lambdas/summary /opt/sumo_summary
#10 CACHED
#11 [7/7] RUN pip install --no-cache-dir --no-deps --no-build-isolation /opt/simkit /opt/sumo_summary  && rm -rf /opt/simkit /opt/sumo_summary
#11 CACHED
#12 exporting to image
#12 exporting layers
#12 exporting layers done
#12 exporting manifest sha256:9cb2746191099dc54f2122c266e07c78d7b8fdef77020007ac5c9cb6aafea826 0.1s done
#12 exporting config sha256:51d5db9751bb87af00797dfe34ee9c2728f08600391d232dd36e27391d1ca094 0.1s done
#12 exporting attestation manifest sha256:44eca9925dc3194a1e3a95246a2e8d861c3bb9d9085abf695fddb6a124faa639
#12 exporting attestation manifest sha256:44eca9925dc3194a1e3a95246a2e8d861c3bb9d9085abf695fddb6a124faa639 0.4s done
#12 exporting manifest list sha256:a2b245b259159f4297f427412ef92ab6e3893c27f4d329acb802b45f195bb552
#12 exporting manifest list sha256:a2b245b259159f4297f427412ef92ab6e3893c27f4d329acb802b45f195bb552 0.4s done
#12 naming to docker.io/library/sumo-sim-summary:latest
#12 naming to docker.io/library/sumo-sim-summary:latest 0.1s done
#12 unpacking to docker.io/library/sumo-sim-summary:latest 0.1s done
#12 DONE 1.6s
View build details: docker-desktop://dashboard/build/desktop-linux/desktop-linux/kem1nozlgu9g8ldovsvfeogu3
exit 0
```

## Task 8: KPI query

```
$ bash lambdas/checks.sh lambdas/summary
== lambdas/summary
..................................................                       [100%]
50 passed in 0.49s
exit 0
```

## Task 9: State machine template

```
$ CLAUDECODE= AI_AGENT= npm --prefix infra test -- asl.test.ts jsonata.test.ts
> sumo-sim-infra@0.1.0 test
> jest asl.test.ts jsonata.test.ts
PASS test/asl.test.ts
  the study-runner template
    √ every placeholder has a test value, and the substituted file parses with QueryLanguage JSONata (2 ms)
    √ AGENTS §7: every Task has TimeoutSeconds and a full-jitter Retry; every Map has MaxConcurrency (2 ms)
    √ the Distributed Map: tolerated failures, results to S3, STANDARD children, no Retry (R5.1)
    √ only two states have a Catch: the Spot task (States.ALL) and batchCreatePartition (AlreadyExists only) (2 ms)
    √ Mode: seven BadInput rules first, then publish to Audit, a variants_key to RunVariants, else Expand (D8, R7.7)
    √ no top-level state after Mode reads $states.input.study_id (1 ms)
    √ Refused? sends $audit.refused to AnnounceRefused and then a Fail; anything else to RegisterPartitions
    √ both Announce states write the counts the alert rules read (R6.6)
    √ KpiQuery binds ${KpiParameterCount} copies of the quoted study id, in the database context (R6.8)
    √ both RunTask states propagate tags, pass only the two ids, and never retry States.TaskFailed (1 ms)
    √ the only way back to Spot tests spot_interrupted and spot_attempt, through WaitBeforeSpot (P12)
    √ the child holds no variable, so a redrive has nothing to restore beyond state data
    √ the file holds no account id, Region or account-bearing ARN (1 ms)
PASS test/jsonata.test.ts
  the Spot path (P12)
    √ Catch output: StopCode SpotInterruption (5 ms)
    √ Catch output: stopCode SpotInterruption
    √ Catch output: EssentialContainerExited (exit 7) (1 ms)
    √ Catch output: States.Timeout
    √ Catch output: AmazonECS.Unknown with no Cause (1 ms)
    √ Catch output: a Cause that is not JSON
    √ the Catch keeps spot_attempt from the input
    √ AfterSpotFailure sends work back to Spot until SpotRetries (2) (2 ms)
    √ WaitBeforeSpot gives whole seconds in [1, 0] (241 ms)
    √ WaitBeforeSpot gives whole seconds in [1, 1] (234 ms)
    √ WaitBeforeSpot raises spot_attempt by one (1 ms)
    √ under repeated interruptions a child goes Spot, Spot, then on-demand (2 ms)
    √ the first child state follows SpotEnabled
  Mode (D8, R1.3, R7.7)
    √ start (1 ms)
    √ rerun -a2 (2 ms)
    √ rerun -a12 (1 ms)
    √ publish -a3 (1 ms)
    √ publish -a10 (1 ms)
    √ id ending in -a with no digits
    √ 64-character id
    √ missing id (1 ms)
    √ null id
    √ numeric id
    √ id ending in -a2
    √ id with a quote
    √ upper-case id
    √ 65-character id
    √ another name (1 ms)
    √ name <id>-a
    √ name <id>-a2x (1 ms)
    √ name of a longer id
    √ name shorter than the id (1 ms)
    √ name <id>-a0
    √ name <id>-a1 (1 ms)
    √ name <id>-a01 (1 ms)
    √ publish_only "true"
    √ publish_only false (1 ms)
    √ publish_only with variants_key (1 ms)
    √ bare name with variants_key
    √ bare name with publish_only
    √ -a7 with a start input (1 ms)
    √ -a2 with the -a3 list (1 ms)
    √ -a2 with the full list (1 ms)
    √ -a2 with another study's list (1 ms)
    √ -a2 with a null variants_key (1 ms)
    √ -a2 with a numeric variants_key
  KpiQuery, the partitions and the events
    √ ExecutionParameters are N quoted copies of the study id, taken from the execution context (2 ms)
    √ the map reads the execution study id and writes its results under studies/<id>/map-results
    √ a partition takes the table's storage descriptor with Location + study_id=<id>/ (D4)
    √ PartitionErrors?: no Errors (1 ms)
    √ PartitionErrors?: empty Errors
    √ PartitionErrors?: AlreadyExists only
    √ PartitionErrors?: another code
    √ PartitionErrors?: both
    √ Announce turns $summary into the event detail with numeric counts and the right status (1 ms)
    √ AnnounceRefused turns $audit into the same detail with status refused and no late runs
Test Suites: 2 passed, 2 total
Tests:       69 passed, 69 total
Snapshots:   0 total
Time:        1.018 s, estimated 2 s
Ran all test suites matching asl.test.ts|jsonata.test.ts.
exit 0
```

## Task 10: Config additions

```
$ CLAUDECODE= AI_AGENT= npm --prefix infra test -- config.test.ts
> sumo-sim-infra@0.1.0 test
> jest config.test.ts
PASS test/config.test.ts
  stage config
    √ the fixture validates (3 ms)
    √ the committed dev config validates and carries the answers from the spec review (1 ms)
    √ budget.region defaults to the stage Region, and may not be us-east-1 (OQ-10, AGENTS §1) (1 ms)
    √ Region defaults to ap-southeast-5 when omitted (R1.2) (1 ms)
    √ us-east-1 is refused (R1.6)
    √ account: a wrong or missing value fails with the field named (case 0)
    √ account: a wrong or missing value fails with the field named (case 1)
    √ availabilityZones: a wrong or missing value fails with the field named (case 2) (2 ms)
    √ availabilityZones[1]: a wrong or missing value fails with the field named (case 3)
    √ vpcCidr: a wrong or missing value fails with the field named (case 4)
    √ vpcCidr: a wrong or missing value fails with the field named (case 5)
    √ vpcCidr: a wrong or missing value fails with the field named (case 6)
    √ network.s3PrefixListId: a wrong or missing value fails with the field named (case 7)
    √ cdkQualifier: a wrong or missing value fails with the field named (case 8) (1 ms)
    √ tags.owner: a wrong or missing value fails with the field named (case 9)
    √ github.oidcProvider: a wrong or missing value fails with the field named (case 10)
    √ github.oidcProvider: a wrong or missing value fails with the field named (case 11)
    √ fargateSpot: a wrong or missing value fails with the field named (case 12) (1 ms)
    √ tasks.architecture: a wrong or missing value fails with the field named (case 13)
    √ tasks.session: a wrong or missing value fails with the field named (case 14)
    √ tasks.session.cpu: a wrong or missing value fails with the field named (case 15)
    √ tasks.world: a wrong or missing value fails with the field named (case 16) (1 ms)
    √ tasks.smoke: a wrong or missing value fails with the field named (case 17)
    √ quotas.fargateSpotVcpu: a wrong or missing value fails with the field named (case 18)
    √ logs.retentionDays: a wrong or missing value fails with the field named (case 19)
    √ athena.bytesScannedCutoffGb: a wrong or missing value fails with the field named (case 20) (1 ms)
    √ athena.resultsExpiryDays: a wrong or missing value fails with the field named (case 21)
    √ budget.limitsUsd: a wrong or missing value fails with the field named (case 22)
    √ budget.email: a wrong or missing value fails with the field named (case 23)
    √ smoke.egressPort: a wrong or missing value fails with the field named (case 24)
    √ an unknown field: a wrong or missing value fails with the field named (case 25)
    √ an unknown nested field: a wrong or missing value fails with the field named (case 26)
    √ a missing S3 prefix-list id fails and names the README §5 lookup command (OQ-17)
    √ null is allowed for account, world size, budget email and Athena expiry (1 ms)
    √ every valid Fargate size used by the spec is accepted, including the 32 vCPU sizes
    √ every problem is reported at once, not only the first (1 ms)
    √ loadConfig refuses a file whose stage field differs from its name (13 ms)
  the study runner config (M4 design §8)
    √ dev carries the workflow defaults and no separate alert address
    √ childTimeoutSeconds 119 is refused; 120 accepts a margin of 60
    √ refuses a margin under 60 s
    √ refuses a margin over half the timeout (1 ms)
    √ refuses a tolerance over 100
    √ refuses six Spot retries
    √ refuses a retention CloudWatch lacks (1 ms)
    √ refuses a zero cap
    √ refuses an unknown workflow field
    √ refuses no workflow block
    √ refuses a bad alert address (1 ms)
    √ alerts.email and budget.email both null are refused: no one would get the alerts
    √ MaxConcurrency: the smaller quota while Spot is on, the on-demand quota while off, ÷ task vCPU, capped (R5.2) (1 ms)
Test Suites: 1 passed, 1 total
Tests:       50 passed, 50 total
Snapshots:   0 total
Time:        0.259 s, estimated 1 s
Ran all test suites matching config.test.ts.
exit 0
```

## Task 11: Workflow stack (all CDK tests, then ci-local.sh: npm test and cdk synth with no network)

```
$ CLAUDECODE= AI_AGENT= npm --prefix infra test && bash infra/scripts/ci-local.sh
> sumo-sim-infra@0.1.0 test
> jest
PASS test/naming.test.ts
  names and tags
    √ prefixes follow sumo-sim-<stage> (4 ms)
    √ a name part with upper case, spaces or underscores is refused (14 ms)
    √ the Glue database uses an underscore, because Glue forbids hyphens
    √ the bucket name is sumo-sim-<account>-<region>
    √ project tags carry project, stage and owner from config (2 ms)
    √ applyTags reaches a resource deep in the tree (1560 ms)
PASS test/cost.test.ts
  cost stack
    √ the cost stack deploys to budget.region, the nearest Region that has AWS::Budgets::Budget (OQ-10) (3 ms)
    √ one monthly COST budget named sumo-sim-<stage>-monthly, limit = the largest configured amount (R7.1) (6 ms)
    √ the budget is filtered on the project tag (R7.1)
    √ two ACTUAL notifications, at USD 100 and 200, to the configured email (R7.1) (14 ms)
    √ the budget is the only resource in its stack (R7.2, D4)
    √ no cost stack is wanted when the email is null or the budget is disabled (design §9) (10 ms)
PASS test/config.test.ts
  stage config
    √ the fixture validates (1 ms)
    √ the committed dev config validates and carries the answers from the spec review (2 ms)
    √ budget.region defaults to the stage Region, and may not be us-east-1 (OQ-10, AGENTS §1) (5 ms)
    √ Region defaults to ap-southeast-5 when omitted (R1.2)
    √ us-east-1 is refused (R1.6)
    √ account: a wrong or missing value fails with the field named (case 0)
    √ account: a wrong or missing value fails with the field named (case 1) (1 ms)
    √ availabilityZones: a wrong or missing value fails with the field named (case 2)
    √ availabilityZones[1]: a wrong or missing value fails with the field named (case 3)
    √ vpcCidr: a wrong or missing value fails with the field named (case 4) (1 ms)
    √ vpcCidr: a wrong or missing value fails with the field named (case 5)
    √ vpcCidr: a wrong or missing value fails with the field named (case 6)
    √ network.s3PrefixListId: a wrong or missing value fails with the field named (case 7)
    √ cdkQualifier: a wrong or missing value fails with the field named (case 8) (1 ms)
    √ tags.owner: a wrong or missing value fails with the field named (case 9)
    √ github.oidcProvider: a wrong or missing value fails with the field named (case 10)
    √ github.oidcProvider: a wrong or missing value fails with the field named (case 11) (1 ms)
    √ fargateSpot: a wrong or missing value fails with the field named (case 12)
    √ tasks.architecture: a wrong or missing value fails with the field named (case 13) (1 ms)
    √ tasks.session: a wrong or missing value fails with the field named (case 14)
    √ tasks.session.cpu: a wrong or missing value fails with the field named (case 15) (1 ms)
    √ tasks.world: a wrong or missing value fails with the field named (case 16)
    √ tasks.smoke: a wrong or missing value fails with the field named (case 17) (1 ms)
    √ quotas.fargateSpotVcpu: a wrong or missing value fails with the field named (case 18)
    √ logs.retentionDays: a wrong or missing value fails with the field named (case 19) (1 ms)
    √ athena.bytesScannedCutoffGb: a wrong or missing value fails with the field named (case 20)
    √ athena.resultsExpiryDays: a wrong or missing value fails with the field named (case 21)
    √ budget.limitsUsd: a wrong or missing value fails with the field named (case 22)
    √ budget.email: a wrong or missing value fails with the field named (case 23)
    √ smoke.egressPort: a wrong or missing value fails with the field named (case 24) (1 ms)
    √ an unknown field: a wrong or missing value fails with the field named (case 25)
    √ an unknown nested field: a wrong or missing value fails with the field named (case 26) (1 ms)
    √ a missing S3 prefix-list id fails and names the README §5 lookup command (OQ-17) (53 ms)
    √ null is allowed for account, world size, budget email and Athena expiry (2 ms)
    √ every valid Fargate size used by the spec is accepted, including the 32 vCPU sizes (1 ms)
    √ every problem is reported at once, not only the first
    √ loadConfig refuses a file whose stage field differs from its name (13 ms)
  the study runner config (M4 design §8)
    √ dev carries the workflow defaults and no separate alert address (1 ms)
    √ childTimeoutSeconds 119 is refused; 120 accepts a margin of 60
    √ refuses a margin under 60 s (1 ms)
    √ refuses a margin over half the timeout
    √ refuses a tolerance over 100
    √ refuses six Spot retries (1 ms)
    √ refuses a retention CloudWatch lacks
    √ refuses a zero cap
    √ refuses an unknown workflow field (1 ms)
    √ refuses no workflow block
    √ refuses a bad alert address
    √ alerts.email and budget.email both null are refused: no one would get the alerts (1 ms)
    √ MaxConcurrency: the smaller quota while Spot is on, the on-demand quota while off, ÷ task vCPU, capped (R5.2) (1 ms)
PASS test/asl.test.ts
  the study-runner template
    √ every placeholder has a test value, and the substituted file parses with QueryLanguage JSONata (1 ms)
    √ AGENTS §7: every Task has TimeoutSeconds and a full-jitter Retry; every Map has MaxConcurrency (2 ms)
    √ the Distributed Map: tolerated failures, results to S3, STANDARD children, no Retry (R5.1)
    √ only two states have a Catch: the Spot task (States.ALL) and batchCreatePartition (AlreadyExists only) (1 ms)
    √ Mode: seven BadInput rules first, then publish to Audit, a variants_key to RunVariants, else Expand (D8, R7.7) (1 ms)
    √ no top-level state after Mode reads $states.input.study_id
    √ Refused? sends $audit.refused to AnnounceRefused and then a Fail; anything else to RegisterPartitions (1 ms)
    √ both Announce states write the counts the alert rules read (R6.6)
    √ KpiQuery binds ${KpiParameterCount} copies of the quoted study id, in the database context (R6.8) (3 ms)
    √ both RunTask states propagate tags, pass only the two ids, and never retry States.TaskFailed
    √ the only way back to Spot tests spot_interrupted and spot_attempt, through WaitBeforeSpot (P12)
    √ the child holds no variable, so a redrive has nothing to restore beyond state data
    √ the file holds no account id, Region or account-bearing ARN (1 ms)
PASS test/bootstrap.test.ts
  bootstrap stack
    √ "create" makes the GitHub OIDC provider for sts.amazonaws.com, with no thumbprint (R6.6, OQ-3) (2027 ms)
    √ "import" creates no provider and trusts the one in the deploying account, with no ARN in config (OQ-3) (47 ms)
    √ the deploy role trusts exactly aud = sts.amazonaws.com and sub = repo:<owner>/<repo>:environment:dev (R6.3) (37 ms)
    √ the deploy role may only assume this qualifier’s CDK roles in this account (R6.4) (29 ms)
    √ the stack holds only the provider and the role, and outputs the role ARN (20 ms)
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
    √ the fixture schema becomes a Parquet table partitioned by study_id, with every type mapped (R4.5) (2069 ms)
    √ an unknown type fails synthesis with the file and the column named (7 ms)
    √ a table file must be partitioned by study_id only, and may not carry study_id as a column (14 ms)
    √ no schema files and no run-record schema → no tables (48 ms)
    √ the runs table reads JSON run records under runs/ with the OpenX JSON SerDe (OQ-6) (35 ms)
    √ a schema construct with no obvious Glue type fails with its path named: two non-null alternatives (2 ms)
    √ a schema construct with no obvious Glue type fails with its path named: a free-form object (1 ms)
    √ a schema construct with no obvious Glue type fails with its path named: a tuple of mixed types
    √ a schema construct with no obvious Glue type fails with its path named: an array without items (1 ms)
    √ a schema construct with no obvious Glue type fails with its path named: a missing $ref (1 ms)
    √ a schema construct with no obvious Glue type fails with its path named: allOf
    √ a schema construct with no obvious Glue type fails with its path named: null alone (1 ms)
    √ a recursive $ref fails instead of looping
    √ the repository's own schemas give the five Parquet tables plus runs, generated from M2's files (4 ms)
    √ every runs column type in the real run record, printed for review (40 ms)
PASS test/data.test.ts
  data stack
    √ every guardrail passes: no public bucket, TLS enforced, no crawler (R9.1) (7 ms)
    √ the bucket is named sumo-sim-<account>-<region> (R4.1) (43 ms)
    √ with no account in config, the bucket name takes the deploying account (165 ms)
    √ versioning on, all four public access blocks on, SSE-S3, owner-enforced objects (R4.1)
    √ the bucket policy denies every request that is not TLS (R4.1) (1 ms)
    √ noncurrent versions expire after 30 days, and no other expiry unless configured (R4.1, OQ-5) (102 ms)
    √ the bucket is kept when the stack is deleted, and nothing empties it (R4.2, D3)
    √ the Glue database is sumo_sim, and there is no crawler (R4.3)
    √ the Athena workgroup enforces its settings, writes results under athena-results/, and cuts off at 10 GB (R4.4)
    √ outputs name the bucket, database and workgroup (1 ms)
PASS test/network.test.ts
  network stack
    √ every guardrail passes; the task group has no ingress and no default allow-all egress (R9.1) (7 ms)
    √ no NAT gateway, internet gateway, gateway attachment or egress-only gateway (R3.2) (4 ms)
    √ one VPC with the configured CIDR and two isolated subnets in the configured zones (R3.1) (10 ms)
    √ no route anywhere, so nothing reaches 0.0.0.0/0 or ::/0 (R3.2)
    √ the S3 gateway endpoint is on every route table (R3.3) (1 ms)
    √ three interface endpoints with private DNS: ecr.api, ecr.dkr and logs (R3.3) (3 ms)
    √ the task security group has no ingress and exactly two egress rules: 443 to the endpoints and to S3 (R3.4) (1 ms)
    √ the endpoint security group allows only 443 from the task security group (R3.5)
    √ the default security group loses its rules (restrictDefaultSecurityGroup)
    √ outputs give the subnet ids and the task security group for RunTask (2 ms)
    √ nothing in the stack needs a context lookup (R1.5) (64 ms)
PASS test/jsonata.test.ts
  the Spot path (P12)
    √ Catch output: StopCode SpotInterruption (3 ms)
    √ Catch output: stopCode SpotInterruption (1 ms)
    √ Catch output: EssentialContainerExited (exit 7) (1 ms)
    √ Catch output: States.Timeout
    √ Catch output: AmazonECS.Unknown with no Cause (1 ms)
    √ Catch output: a Cause that is not JSON
    √ the Catch keeps spot_attempt from the input (1 ms)
    √ AfterSpotFailure sends work back to Spot until SpotRetries (2) (2 ms)
    √ WaitBeforeSpot gives whole seconds in [1, 0] (608 ms)
    √ WaitBeforeSpot gives whole seconds in [1, 1] (647 ms)
    √ WaitBeforeSpot raises spot_attempt by one (1 ms)
    √ under repeated interruptions a child goes Spot, Spot, then on-demand (2 ms)
    √ the first child state follows SpotEnabled (1 ms)
  Mode (D8, R1.3, R7.7)
    √ start (1 ms)
    √ rerun -a2 (2 ms)
    √ rerun -a12 (2 ms)
    √ publish -a3 (2 ms)
    √ publish -a10 (6 ms)
    √ id ending in -a with no digits (3 ms)
    √ 64-character id (2 ms)
    √ missing id
    √ null id (3 ms)
    √ numeric id
    √ id ending in -a2
    √ id with a quote
    √ upper-case id (1 ms)
    √ 65-character id
    √ another name (1 ms)
    √ name <id>-a (1 ms)
    √ name <id>-a2x
    √ name of a longer id (1 ms)
    √ name shorter than the id (1 ms)
    √ name <id>-a0 (1 ms)
    √ name <id>-a1 (1 ms)
    √ name <id>-a01 (1 ms)
    √ publish_only "true" (1 ms)
    √ publish_only false (1 ms)
    √ publish_only with variants_key (1 ms)
    √ bare name with variants_key
    √ bare name with publish_only (1 ms)
    √ -a7 with a start input (1 ms)
    √ -a2 with the -a3 list (3 ms)
    √ -a2 with the full list (4 ms)
    √ -a2 with another study's list (1 ms)
    √ -a2 with a null variants_key (2 ms)
    √ -a2 with a numeric variants_key (2 ms)
  KpiQuery, the partitions and the events
    √ ExecutionParameters are N quoted copies of the study id, taken from the execution context (1 ms)
    √ the map reads the execution study id and writes its results under studies/<id>/map-results
    √ a partition takes the table's storage descriptor with Location + study_id=<id>/ (D4) (1 ms)
    √ PartitionErrors?: no Errors
    √ PartitionErrors?: empty Errors
    √ PartitionErrors?: AlreadyExists only (1 ms)
    √ PartitionErrors?: another code
    √ PartitionErrors?: both (1 ms)
    √ Announce turns $summary into the event detail with numeric counts and the right status (1 ms)
    √ AnnounceRefused turns $audit into the same detail with status refused and no late runs (1 ms)
PASS test/capacity.test.ts
  capacity stack
    √ fargateSpot: true associates FARGATE and FARGATE_SPOT (R5.2) (2861 ms)
    √ fargateSpot: false associates FARGATE only (R5.2, OQ-14) (338 ms)
    √ the default strategy is empty, so every RunTask must name its capacity (design §8) (242 ms)
    √ the association is the only resource in its stack, so a Spot failure rolls back nothing else (R5.3, D4) (233 ms)
PASS test/guardrails.test.ts
  guardrails
    √ every template of the dev app passes every guard (with the bootstrap stack too) (3749 ms)
    √ a NAT gateway is caught
    √ an internet gateway, its attachment and an egress-only gateway are caught (1 ms)
    √ a public subnet is caught
    √ a default route, IPv4 or IPv6, is caught
    √ a bucket with a Block Public Access flag off, a public ACL, or an open Allow is caught
    √ a bucket whose policy does not deny non-TLS requests is caught
    √ a task role that can write to inputs/* is caught, and so is s3:* or a write on the whole bucket (1 ms)
    √ ingress into the task security group is caught, inline or as its own resource
    √ endpoint ingress other than 443 from a security group is caught (1 ms)
    √ a security group with no inline egress (AWS default allow-all stays) is caught
    √ egress to 0.0.0.0/0 or ::/0 is caught
    √ a Glue crawler is caught
    √ checkTemplate runs every guard and labels each violation (1 ms)
PASS test/compute.test.ts
  compute stack
    √ every guardrail passes: the task role writes only under its four prefixes (R9.1) (7 ms)
    √ one cluster named sumo-sim-<stage>-cluster with Container Insights off (R5.1) (16 ms)
    √ the task log group keeps 14 days (R5.1) (1 ms)
    √ only this account’s ECS tasks may assume the task and execution roles
    √ the task role has exactly the three statements of design §7, and nothing else (R6.1) (1 ms)
    √ the execution role can only pull this qualifier’s asset images and write the task log group (R6.2) (1 ms)
    √ no other IAM policy is attached anywhere in the stack (no construct added its own grant) (1 ms)
    √ the smoke task definition: smallest size, x86_64, both roles, logs to the task log group, its settings in env (R5.7, R5.8) (1 ms)
    √ session and world are absent while sim/Dockerfile does not exist (D5) (170 ms)
    √ with sim/Dockerfile, the session task runs the sim image at the session size, with no command (R5.4, R5.6) (2 ms)
    √ the world task is absent while tasks.world is null (R5.5, OQ-9)
    √ with a world size, the world task exists, is tagged launch=on-demand and uses that size (R5.5) (236 ms)
    √ ARM64 in config makes every task definition ARM64 (R5.8) (166 ms)
    √ M4: the session container's SIMKIT_DEADLINE_S is childTimeoutSeconds - deadlineMarginSeconds; the world's has none (R3.5) (134 ms)
    √ outputs give the cluster, log group and task definitions (2 ms)
  console.log
    lambdas\expand\Dockerfile: 65 files, 306358 bytes staged
      at Object.<anonymous> (test/workflow.test.ts:292:17)
  console.log
    lambdas\summary\Dockerfile: 65 files, 306358 bytes staged
      at Object.<anonymous> (test/workflow.test.ts:292:17)
PASS test/workflow.test.ts (5.471 s)
  the workflow stack
    √ DefinitionSubstitutions supply exactly the template placeholders (4 ms)
    √ child timeout, Spot settings, tolerance and KpiParameterCount come from config and kpi.sql (1 ms)
    √ the values design §6 takes from config follow config, away from their defaults (380 ms)
    √ MaxConcurrency follows R5.2: the smaller quota while Spot is on, the on-demand quota off, ÷ task vCPU, capped (864 ms)
    √ names start with the project prefix (R8.6)
    √ log groups: the state machine at ERROR without execution data; each Lambda its own (R8.3, R8.6, OQ-21) (1 ms)
    √ the state machine role holds exactly the statements of design §8 (R8.4, P13)
    √ every state machine role statement has exactly the actions and resources of design §8 (5 ms)
    √ every Lambda role statement has exactly the actions and resources of design §8 (R8.5) (2 ms)
    √ each rule targets the alerts topic, and the topic policy names exactly those three rules
    √ the Lambda roles reach only the keys their Lambdas read and write (R8.5) (1 ms)
    √ the three rules: failed executions of this state machine, zero valid runs with none late, late runs (R9)
    √ the topic emails the alert address, and only the three rules may publish to it
    √ M1's guardrails pass on the workflow stack, and every resource carries the project tags (1 ms)
    √ each Lambda image asset stages only the paths the root .dockerignore keeps (design §5, task 11) (282 ms)
    √ the outputs the sim command reads
PASS test/app.test.ts (6.919 s)
  the dev app
    √ every stack synthesizes without the bootstrap context: network, data, compute, capacity, cost (R9.2) (161 ms)
    √ with -c bootstrap=true the bootstrap stack is added, and only then (R6.5, R9.2) (1 ms)
    √ every stack passes every guardrail (R9.1) (5 ms)
    √ no stack needs a context lookup (R1.5)
    √ every stack uses the project qualifier sumosim (OQ-2) (1 ms)
    √ every stack is in the stage Region except the cost stack, which is in budget.region; none in us-east-1 (R1.6, OQ-10) (1 ms)
    √ every taggable resource carries project, stage and owner, raw CfnResources included (R2.2) (1 ms)
    √ every stack name, and every physical name M1 sets, starts with the sumo-sim prefix (R2.1)
    √ the prefix allowance accepts exactly the Step Functions log group path, and nothing else new (OQ-21, P8) (1 ms)
    √ the Glue tables are the five Parquet result tables plus runs, inside the sumo_sim database
    √ no account id, ARN or Region literal in lib/ or bin/ (R1.3) (3 ms)
    √ bin/sumo-sim.ts synthesizes the dev app as cdk synth runs it, and a bad stage fails with the file named (R1.4) (2254 ms)
Test Suites: 14 passed, 14 total
Tests:       233 passed, 233 total
Snapshots:   0 total
Time:        7.529 s, estimated 8 s
Ran all test suites.
$ docker pull -q node:24-bookworm-slim
docker.io/library/node:24-bookworm-slim
image digest: node@sha256:f3690d9da7fcdea20facb2f14f08cbd0f6e442164d8b4bae44f11e850597b48f
$ docker run --rm -v F:\Testing-construction\sumo-sim-kit:/src:ro -v sumo-sim-ci-local-138:/w node:24-bookworm-slim sh -ec
  cd /src
  tar --exclude=./.git --exclude=./infra/node_modules --exclude=./infra/cdk.out -cf - . | (cd /w && tar -xf -)
  cd /w/infra
  npm ci --no-audit --no-fund
npm warn deprecated glob@10.5.0: Old versions of glob are not supported, and contain widely publicized security vulnerabilities, which have been fixed in the current version. Please update. Support for old versions may be purchased (at exorbitant rates) by contacting i@izs.me
added 313 packages in 11s
npm warn install-scripts 1 package has install scripts not yet covered by allowScripts:
npm warn install-scripts   @parcel/watcher@2.6.0 (install: node scripts/build-from-source.js)
npm warn install-scripts
npm warn install-scripts Run `npm install-scripts ls` to review, or `npm install-scripts approve <pkg>` to allow.
npm notice
npm notice New major version of npm available! 11.21.3 -> 12.2.3
npm notice Changelog: https://github.com/npm/cli/releases/tag/v12.2.3
npm notice To update run: npm install -g npm@12.2.3
npm notice
$ docker run --rm --network none -e CDK_DISABLE_CLI_TELEMETRY=true -e NO_COLOR=1 -v sumo-sim-ci-local-138:/w -w /w/infra node:24-bookworm-slim sh -exc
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
    ✓ account: a wrong or missing value fails with the field named (case 1)
    ✓ availabilityZones: a wrong or missing value fails with the field named (case 2) (1 ms)
    ✓ availabilityZones[1]: a wrong or missing value fails with the field named (case 3)
    ✓ vpcCidr: a wrong or missing value fails with the field named (case 4) (1 ms)
    ✓ vpcCidr: a wrong or missing value fails with the field named (case 5)
    ✓ vpcCidr: a wrong or missing value fails with the field named (case 6) (1 ms)
    ✓ network.s3PrefixListId: a wrong or missing value fails with the field named (case 7)
    ✓ cdkQualifier: a wrong or missing value fails with the field named (case 8)
    ✓ tags.owner: a wrong or missing value fails with the field named (case 9) (1 ms)
    ✓ github.oidcProvider: a wrong or missing value fails with the field named (case 10)
    ✓ github.oidcProvider: a wrong or missing value fails with the field named (case 11)
    ✓ fargateSpot: a wrong or missing value fails with the field named (case 12) (1 ms)
    ✓ tasks.architecture: a wrong or missing value fails with the field named (case 13)
    ✓ tasks.session: a wrong or missing value fails with the field named (case 14)
    ✓ tasks.session.cpu: a wrong or missing value fails with the field named (case 15)
    ✓ tasks.world: a wrong or missing value fails with the field named (case 16)
    ✓ tasks.smoke: a wrong or missing value fails with the field named (case 17) (1 ms)
    ✓ quotas.fargateSpotVcpu: a wrong or missing value fails with the field named (case 18)
    ✓ logs.retentionDays: a wrong or missing value fails with the field named (case 19)
    ✓ athena.bytesScannedCutoffGb: a wrong or missing value fails with the field named (case 20) (1 ms)
    ✓ athena.resultsExpiryDays: a wrong or missing value fails with the field named (case 21)
    ✓ budget.limitsUsd: a wrong or missing value fails with the field named (case 22)
    ✓ budget.email: a wrong or missing value fails with the field named (case 23) (1 ms)
    ✓ smoke.egressPort: a wrong or missing value fails with the field named (case 24)
    ✓ an unknown field: a wrong or missing value fails with the field named (case 25)
    ✓ an unknown nested field: a wrong or missing value fails with the field named (case 26) (1 ms)
    ✓ a missing S3 prefix-list id fails and names the README §5 lookup command (OQ-17)
    ✓ null is allowed for account, world size, budget email and Athena expiry
    ✓ every valid Fargate size used by the spec is accepted, including the 32 vCPU sizes (1 ms)
    ✓ every problem is reported at once, not only the first (1 ms)
    ✓ loadConfig refuses a file whose stage field differs from its name (19 ms)
  the study runner config (M4 design §8)
    ✓ dev carries the workflow defaults and no separate alert address
    ✓ childTimeoutSeconds 119 is refused; 120 accepts a margin of 60 (3 ms)
    ✓ refuses a margin under 60 s
    ✓ refuses a margin over half the timeout (1 ms)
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
    ✓ Catch output: StopCode SpotInterruption (5 ms)
    ✓ Catch output: stopCode SpotInterruption (1 ms)
    ✓ Catch output: EssentialContainerExited (exit 7) (2 ms)
    ✓ Catch output: States.Timeout (1 ms)
    ✓ Catch output: AmazonECS.Unknown with no Cause
    ✓ Catch output: a Cause that is not JSON (1 ms)
    ✓ the Catch keeps spot_attempt from the input (1 ms)
    ✓ AfterSpotFailure sends work back to Spot until SpotRetries (2) (2 ms)
    ✓ WaitBeforeSpot gives whole seconds in [1, 0] (513 ms)
    ✓ WaitBeforeSpot gives whole seconds in [1, 1] (637 ms)
    ✓ WaitBeforeSpot raises spot_attempt by one (7 ms)
    ✓ under repeated interruptions a child goes Spot, Spot, then on-demand (2 ms)
    ✓ the first child state follows SpotEnabled
  Mode (D8, R1.3, R7.7)
    ✓ start (7 ms)
    ✓ rerun -a2 (4 ms)
    ✓ rerun -a12 (2 ms)
    ✓ publish -a3 (2 ms)
    ✓ publish -a10 (2 ms)
    ✓ id ending in -a with no digits (2 ms)
    ✓ 64-character id (2 ms)
    ✓ missing id (1 ms)
    ✓ null id
    ✓ numeric id
    ✓ id ending in -a2 (1 ms)
    ✓ id with a quote
    ✓ upper-case id (1 ms)
    ✓ 65-character id
    ✓ another name (1 ms)
    ✓ name <id>-a (1 ms)
    ✓ name <id>-a2x (1 ms)
    ✓ name of a longer id (1 ms)
    ✓ name shorter than the id (1 ms)
    ✓ name <id>-a0
    ✓ name <id>-a1 (1 ms)
    ✓ name <id>-a01 (1 ms)
    ✓ publish_only "true" (1 ms)
    ✓ publish_only false (1 ms)
    ✓ publish_only with variants_key (1 ms)
    ✓ bare name with variants_key (1 ms)
    ✓ bare name with publish_only
    ✓ -a7 with a start input (1 ms)
    ✓ -a2 with the -a3 list (1 ms)
    ✓ -a2 with the full list (1 ms)
    ✓ -a2 with another study's list (2 ms)
    ✓ -a2 with a null variants_key (1 ms)
    ✓ -a2 with a numeric variants_key (2 ms)
  KpiQuery, the partitions and the events
    ✓ ExecutionParameters are N quoted copies of the study id, taken from the execution context (1 ms)
    ✓ the map reads the execution study id and writes its results under studies/<id>/map-results (1 ms)
    ✓ a partition takes the table's storage descriptor with Location + study_id=<id>/ (D4)
    ✓ PartitionErrors?: no Errors
    ✓ PartitionErrors?: empty Errors
    ✓ PartitionErrors?: AlreadyExists only (1 ms)
    ✓ PartitionErrors?: another code (1 ms)
    ✓ PartitionErrors?: both
    ✓ Announce turns $summary into the event detail with numeric counts and the right status (2 ms)
    ✓ AnnounceRefused turns $audit into the same detail with status refused and no late runs
PASS test/compute.test.ts
  compute stack
    ✓ every guardrail passes: the task role writes only under its four prefixes (R9.1) (2 ms)
    ✓ one cluster named sumo-sim-<stage>-cluster with Container Insights off (R5.1) (2 ms)
    ✓ the task log group keeps 14 days (R5.1)
    ✓ only this account’s ECS tasks may assume the task and execution roles
    ✓ the task role has exactly the three statements of design §7, and nothing else (R6.1) (1 ms)
    ✓ the execution role can only pull this qualifier’s asset images and write the task log group (R6.2) (1 ms)
    ✓ no other IAM policy is attached anywhere in the stack (no construct added its own grant)
    ✓ the smoke task definition: smallest size, x86_64, both roles, logs to the task log group, its settings in env (R5.7, R5.8) (1 ms)
    ✓ session and world are absent while sim/Dockerfile does not exist (D5) (171 ms)
    ✓ with sim/Dockerfile, the session task runs the sim image at the session size, with no command (R5.4, R5.6) (1 ms)
    ✓ the world task is absent while tasks.world is null (R5.5, OQ-9)
    ✓ with a world size, the world task exists, is tagged launch=on-demand and uses that size (R5.5) (167 ms)
    ✓ ARM64 in config makes every task definition ARM64 (R5.8) (149 ms)
    ✓ M4: the session container's SIMKIT_DEADLINE_S is childTimeoutSeconds - deadlineMarginSeconds; the world's has none (R3.5) (187 ms)
    ✓ outputs give the cluster, log group and task definitions (1 ms)
  console.log
    lambdas/expand/Dockerfile: 65 files, 306358 bytes staged
      at Object.<anonymous> (test/workflow.test.ts:292:17)
  console.log
    lambdas/summary/Dockerfile: 65 files, 306358 bytes staged
      at Object.<anonymous> (test/workflow.test.ts:292:17)
PASS test/workflow.test.ts
  the workflow stack
    ✓ DefinitionSubstitutions supply exactly the template placeholders (4 ms)
    ✓ child timeout, Spot settings, tolerance and KpiParameterCount come from config and kpi.sql (9 ms)
    ✓ the values design §6 takes from config follow config, away from their defaults (460 ms)
    ✓ MaxConcurrency follows R5.2: the smaller quota while Spot is on, the on-demand quota off, ÷ task vCPU, capped (876 ms)
    ✓ names start with the project prefix (R8.6) (1 ms)
    ✓ log groups: the state machine at ERROR without execution data; each Lambda its own (R8.3, R8.6, OQ-21) (1 ms)
    ✓ the state machine role holds exactly the statements of design §8 (R8.4, P13) (7 ms)
    ✓ every state machine role statement has exactly the actions and resources of design §8 (10 ms)
    ✓ every Lambda role statement has exactly the actions and resources of design §8 (R8.5) (12 ms)
    ✓ each rule targets the alerts topic, and the topic policy names exactly those three rules
    ✓ the Lambda roles reach only the keys their Lambdas read and write (R8.5) (1 ms)
    ✓ the three rules: failed executions of this state machine, zero valid runs with none late, late runs (R9)
    ✓ the topic emails the alert address, and only the three rules may publish to it (1 ms)
    ✓ M1's guardrails pass on the workflow stack, and every resource carries the project tags (1 ms)
    ✓ each Lambda image asset stages only the paths the root .dockerignore keeps (design §5, task 11) (359 ms)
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
    ✓ the fixture schema becomes a Parquet table partitioned by study_id, with every type mapped (R4.5) (1349 ms)
    ✓ an unknown type fails synthesis with the file and the column named (17 ms)
    ✓ a table file must be partitioned by study_id only, and may not carry study_id as a column (10 ms)
    ✓ no schema files and no run-record schema → no tables (17 ms)
    ✓ the runs table reads JSON run records under runs/ with the OpenX JSON SerDe (OQ-6) (26 ms)
    ✓ a schema construct with no obvious Glue type fails with its path named: two non-null alternatives (1 ms)
    ✓ a schema construct with no obvious Glue type fails with its path named: a free-form object (3 ms)
    ✓ a schema construct with no obvious Glue type fails with its path named: a tuple of mixed types
    ✓ a schema construct with no obvious Glue type fails with its path named: an array without items (1 ms)
    ✓ a schema construct with no obvious Glue type fails with its path named: a missing $ref
    ✓ a schema construct with no obvious Glue type fails with its path named: allOf (1 ms)
    ✓ a schema construct with no obvious Glue type fails with its path named: null alone
    ✓ a recursive $ref fails instead of looping
    ✓ the repository's own schemas give the five Parquet tables plus runs, generated from M2's files (3 ms)
    ✓ every runs column type in the real run record, printed for review (17 ms)
PASS test/asl.test.ts
  the study-runner template
    ✓ every placeholder has a test value, and the substituted file parses with QueryLanguage JSONata (2 ms)
    ✓ AGENTS §7: every Task has TimeoutSeconds and a full-jitter Retry; every Map has MaxConcurrency (2 ms)
    ✓ the Distributed Map: tolerated failures, results to S3, STANDARD children, no Retry (R5.1)
    ✓ only two states have a Catch: the Spot task (States.ALL) and batchCreatePartition (AlreadyExists only) (1 ms)
    ✓ Mode: seven BadInput rules first, then publish to Audit, a variants_key to RunVariants, else Expand (D8, R7.7) (1 ms)
    ✓ no top-level state after Mode reads $states.input.study_id (1 ms)
    ✓ Refused? sends $audit.refused to AnnounceRefused and then a Fail; anything else to RegisterPartitions (1 ms)
    ✓ both Announce states write the counts the alert rules read (R6.6) (1 ms)
    ✓ KpiQuery binds ${KpiParameterCount} copies of the quoted study id, in the database context (R6.8) (1 ms)
    ✓ both RunTask states propagate tags, pass only the two ids, and never retry States.TaskFailed (2 ms)
    ✓ the only way back to Spot tests spot_interrupted and spot_attempt, through WaitBeforeSpot (P12)
    ✓ the child holds no variable, so a redrive has nothing to restore beyond state data
    ✓ the file holds no account id, Region or account-bearing ARN (2 ms)
PASS test/guardrails.test.ts
  guardrails
    ✓ every template of the dev app passes every guard (with the bootstrap stack too) (1329 ms)
    ✓ a NAT gateway is caught
    ✓ an internet gateway, its attachment and an egress-only gateway are caught
    ✓ a public subnet is caught
    ✓ a default route, IPv4 or IPv6, is caught (1 ms)
    ✓ a bucket with a Block Public Access flag off, a public ACL, or an open Allow is caught (7 ms)
    ✓ a bucket whose policy does not deny non-TLS requests is caught (1 ms)
    ✓ a task role that can write to inputs/* is caught, and so is s3:* or a write on the whole bucket (1 ms)
    ✓ ingress into the task security group is caught, inline or as its own resource
    ✓ endpoint ingress other than 443 from a security group is caught (5 ms)
    ✓ a security group with no inline egress (AWS default allow-all stays) is caught
    ✓ egress to 0.0.0.0/0 or ::/0 is caught (1 ms)
    ✓ a Glue crawler is caught
    ✓ checkTemplate runs every guard and labels each violation
PASS test/network.test.ts
  network stack
    ✓ every guardrail passes; the task group has no ingress and no default allow-all egress (R9.1) (4 ms)
    ✓ no NAT gateway, internet gateway, gateway attachment or egress-only gateway (R3.2) (1 ms)
    ✓ one VPC with the configured CIDR and two isolated subnets in the configured zones (R3.1) (2 ms)
    ✓ no route anywhere, so nothing reaches 0.0.0.0/0 or ::/0 (R3.2)
    ✓ the S3 gateway endpoint is on every route table (R3.3) (1 ms)
    ✓ three interface endpoints with private DNS: ecr.api, ecr.dkr and logs (R3.3)
    ✓ the task security group has no ingress and exactly two egress rules: 443 to the endpoints and to S3 (R3.4) (1 ms)
    ✓ the endpoint security group allows only 443 from the task security group (R3.5)
    ✓ the default security group loses its rules (restrictDefaultSecurityGroup)
    ✓ outputs give the subnet ids and the task security group for RunTask (1 ms)
    ✓ nothing in the stack needs a context lookup (R1.5) (65 ms)
PASS test/data.test.ts
  data stack
    ✓ every guardrail passes: no public bucket, TLS enforced, no crawler (R9.1) (3 ms)
    ✓ the bucket is named sumo-sim-<account>-<region> (R4.1) (3 ms)
    ✓ with no account in config, the bucket name takes the deploying account (92 ms)
    ✓ versioning on, all four public access blocks on, SSE-S3, owner-enforced objects (R4.1) (1 ms)
    ✓ the bucket policy denies every request that is not TLS (R4.1) (1 ms)
    ✓ noncurrent versions expire after 30 days, and no other expiry unless configured (R4.1, OQ-5) (55 ms)
    ✓ the bucket is kept when the stack is deleted, and nothing empties it (R4.2, D3)
    ✓ the Glue database is sumo_sim, and there is no crawler (R4.3) (1 ms)
    ✓ the Athena workgroup enforces its settings, writes results under athena-results/, and cuts off at 10 GB (R4.4)
    ✓ outputs name the bucket, database and workgroup
PASS test/bootstrap.test.ts
  bootstrap stack
    ✓ "create" makes the GitHub OIDC provider for sts.amazonaws.com, with no thumbprint (R6.6, OQ-3) (1182 ms)
    ✓ "import" creates no provider and trusts the one in the deploying account, with no ARN in config (OQ-3) (31 ms)
    ✓ the deploy role trusts exactly aud = sts.amazonaws.com and sub = repo:<owner>/<repo>:environment:dev (R6.3) (8 ms)
    ✓ the deploy role may only assume this qualifier’s CDK roles in this account (R6.4) (10 ms)
    ✓ the stack holds only the provider and the role, and outputs the role ARN (13 ms)
PASS test/cost.test.ts
  cost stack
    ✓ the cost stack deploys to budget.region, the nearest Region that has AWS::Budgets::Budget (OQ-10) (2 ms)
    ✓ one monthly COST budget named sumo-sim-<stage>-monthly, limit = the largest configured amount (R7.1) (2 ms)
    ✓ the budget is filtered on the project tag (R7.1)
    ✓ two ACTUAL notifications, at USD 100 and 200, to the configured email (R7.1)
    ✓ the budget is the only resource in its stack (R7.2, D4)
    ✓ no cost stack is wanted when the email is null or the budget is disabled (design §9) (5 ms)
PASS test/app.test.ts (6.194 s)
  the dev app
    ✓ every stack synthesizes without the bootstrap context: network, data, compute, capacity, cost (R9.2) (210 ms)
    ✓ with -c bootstrap=true the bootstrap stack is added, and only then (R6.5, R9.2)
    ✓ every stack passes every guardrail (R9.1) (3 ms)
    ✓ no stack needs a context lookup (R1.5)
    ✓ every stack uses the project qualifier sumosim (OQ-2) (1 ms)
    ✓ every stack is in the stage Region except the cost stack, which is in budget.region; none in us-east-1 (R1.6, OQ-10)
    ✓ every taggable resource carries project, stage and owner, raw CfnResources included (R2.2) (2 ms)
    ✓ every stack name, and every physical name M1 sets, starts with the sumo-sim prefix (R2.1) (1 ms)
    ✓ the prefix allowance accepts exactly the Step Functions log group path, and nothing else new (OQ-21, P8)
    ✓ the Glue tables are the five Parquet result tables plus runs, inside the sumo_sim database
    ✓ no account id, ARN or Region literal in lib/ or bin/ (R1.3) (3 ms)
    ✓ bin/sumo-sim.ts synthesizes the dev app as cdk synth runs it, and a bad stage fails with the file named (R1.4) (3424 ms)
PASS test/naming.test.ts
  names and tags
    ✓ prefixes follow sumo-sim-<stage> (2 ms)
    ✓ a name part with upper case, spaces or underscores is refused (2 ms)
    ✓ the Glue database uses an underscore, because Glue forbids hyphens
    ✓ the bucket name is sumo-sim-<account>-<region> (1 ms)
    ✓ project tags carry project, stage and owner from config (1 ms)
    ✓ applyTags reaches a resource deep in the tree (556 ms)
PASS test/capacity.test.ts
  capacity stack
    ✓ fargateSpot: true associates FARGATE and FARGATE_SPOT (R5.2) (958 ms)
    ✓ fargateSpot: false associates FARGATE only (R5.2, OQ-14) (154 ms)
    ✓ the default strategy is empty, so every RunTask must name its capacity (design §8) (96 ms)
    ✓ the association is the only resource in its stack, so a Spot failure rolls back nothing else (R5.3, D4) (79 ms)
Test Suites: 14 passed, 14 total
Tests:       233 passed, 233 total
Snapshots:   0 total
Time:        8.822 s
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
exit 0
```

## Task 12: The sim command

```
$ bash lambdas/checks.sh cli
== cli
..............................                                           [100%]
30 passed in 0.72s
exit 0
```

## Task 13: Golden studies, the upload script's syntax, check_golden_m4.sh

```
$ bash sim/tools/host_checks.sh sim/tests/unit/test_golden_studies.py -vv && bash -n infra/scripts/upload-golden-inputs.sh && bash sim/tools/check_golden_m4.sh
All checks passed!
============================= test session starts ==============================
platform linux -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0 -- /usr/local/bin/python3.12
cachedir: .pytest_cache
rootdir: /w/sim
configfile: pyproject.toml
collecting ... collected 10 items
sim/tests/unit/test_golden_studies.py::test_run_counts[golden-m4-3] PASSED [ 10%]
sim/tests/unit/test_golden_studies.py::test_run_counts[golden-m4-twin-3] PASSED [ 20%]
sim/tests/unit/test_golden_studies.py::test_run_counts[golden-m4-redrive-6] PASSED [ 30%]
sim/tests/unit/test_golden_studies.py::test_run_counts[golden-m4-overload-3] PASSED [ 40%]
sim/tests/unit/test_golden_studies.py::test_run_counts[golden-m4-spot-6] PASSED [ 50%]
sim/tests/unit/test_golden_studies.py::test_the_twin_has_the_same_variant_ids PASSED [ 60%]
sim/tests/unit/test_golden_studies.py::test_spot_equals_redrive_apart_from_its_study_id PASSED [ 70%]
sim/tests/unit/test_golden_studies.py::test_redrive_has_three_runs_with_the_closure_on PASSED [ 80%]
sim/tests/unit/test_golden_studies.py::test_overload_uses_seeds_1_2_3_on_the_overload_world PASSED [ 90%]
sim/tests/unit/test_golden_studies.py::test_golden_m4_runs_are_the_golden_worlds_baselines PASSED [100%]
============================== 10 passed in 0.38s ==============================
$ docker build -t simkit:ci sim
sha256:5d6b466c273501f476c329b762e0bcb86d465abb1ec0397695829b6e78b67b18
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
exit 0
```

## Task 14: CI-equivalent run

```
$ bash sim/tools/host_checks.sh && docker build -t simkit:ci sim && docker run --rm --network none simkit:ci pytest -m golden -q && bash lambdas/checks.sh lambdas/expand lambdas/summary cli && bash infra/scripts/ci-local.sh
All checks passed!
........................................................................ [ 25%]
........................................................................ [ 50%]
........................................................................ [ 75%]
........................................................................ [100%]
288 passed, 9 deselected in 34.44s
#0 building with "desktop-linux" instance using docker driver
#1 [internal] load build definition from Dockerfile
#1 transferring dockerfile: 1.37kB done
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
#5 resolve docker.io/library/python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016 0.4s done
#5 DONE 0.5s
#4 [internal] load build context
#4 transferring context: 8.70kB done
#4 DONE 0.2s
#6 [3/9] WORKDIR /opt/simkit
#6 CACHED
#7 [4/9] COPY requirements.lock ./
#7 CACHED
#8 [6/9] COPY pyproject.toml ./
#8 CACHED
#9 [7/9] COPY simkit ./simkit
#9 CACHED
#10 [2/9] RUN apt-get update  && apt-get install -y --no-install-recommends libx11-6 libxext6 libxrender1 libgl1 libatomic1 libexpat1  && rm -rf /var/lib/apt/lists/*
#10 CACHED
#11 [5/9] RUN pip install --require-hashes --only-binary=:all: --no-deps -r requirements.lock
#11 CACHED
#12 [8/9] COPY tests ./tests
#12 CACHED
#13 [9/9] RUN pip install --no-deps --no-build-isolation .  && useradd --create-home --uid 10001 simkit
#13 CACHED
#14 exporting to image
#14 exporting layers done
#14 exporting manifest sha256:89092178ce81713c801e92f40cde91f11f514995f9479b5fc31e835c3bd12fa0 0.1s done
#14 exporting config sha256:0c8e2d86f4c28f06bd6f030dd7f240d5c35a7c510086d79af222b56f5297d7a0 0.1s done
#14 exporting attestation manifest sha256:db5a8eff217e5e2a49933484289fbcfcd4504d0dd3037d02e1e92e0c542268c3
#14 exporting attestation manifest sha256:db5a8eff217e5e2a49933484289fbcfcd4504d0dd3037d02e1e92e0c542268c3 0.5s done
#14 exporting manifest list sha256:b731542d5743206994b6050fd5b3f09b272db289c493bbee131ebbaea57c7fae
#14 exporting manifest list sha256:b731542d5743206994b6050fd5b3f09b272db289c493bbee131ebbaea57c7fae 0.4s done
#14 naming to docker.io/library/simkit:ci
#14 naming to docker.io/library/simkit:ci 0.1s done
#14 unpacking to docker.io/library/simkit:ci 0.1s done
#14 DONE 1.8s
 1 warning found (use docker --debug to expand):
 - FromPlatformFlagConstDisallowed: FROM --platform flag should not use constant value "linux/amd64" (line 4)
View build details: docker-desktop://dashboard/build/desktop-linux/desktop-linux/nvev9l3xtmjcpofawxtywjhnj
..
[golden 3] XML vs Parquet: 4 differing values [('edgedata', 'distance', 2436.09, 2436.08), ('gate_queue', 'max_jam_length_in_meters', 49.5, 49.51), ('gate_queue', 'jam_length_in_meters_sum', 9563.45, 9563.46), ('gate_queue', 'max_jam_length_in_meters', 50.8, 50.81)]
.......                                                                [100%]
9 passed, 288 deselected in 7.56s
== lambdas/expand
...................                                                      [100%]
19 passed in 0.45s
== lambdas/summary
..................................................                       [100%]
50 passed in 0.51s
== cli
..............................                                           [100%]
30 passed in 0.70s
$ docker pull -q node:24-bookworm-slim
docker.io/library/node:24-bookworm-slim
image digest: node@sha256:f3690d9da7fcdea20facb2f14f08cbd0f6e442164d8b4bae44f11e850597b48f
$ docker run --rm -v F:\Testing-construction\sumo-sim-kit:/src:ro -v sumo-sim-ci-local-198:/w node:24-bookworm-slim sh -ec
  cd /src
  tar --exclude=./.git --exclude=./infra/node_modules --exclude=./infra/cdk.out -cf - . | (cd /w && tar -xf -)
  cd /w/infra
  npm ci --no-audit --no-fund
npm warn deprecated glob@10.5.0: Old versions of glob are not supported, and contain widely publicized security vulnerabilities, which have been fixed in the current version. Please update. Support for old versions may be purchased (at exorbitant rates) by contacting i@izs.me
added 313 packages in 11s
npm warn install-scripts 1 package has install scripts not yet covered by allowScripts:
npm warn install-scripts   @parcel/watcher@2.6.0 (install: node scripts/build-from-source.js)
npm warn install-scripts
npm warn install-scripts Run `npm install-scripts ls` to review, or `npm install-scripts approve <pkg>` to allow.
npm notice
npm notice New major version of npm available! 11.21.3 -> 12.2.3
npm notice Changelog: https://github.com/npm/cli/releases/tag/v12.2.3
npm notice To update run: npm install -g npm@12.2.3
npm notice
$ docker run --rm --network none -e CDK_DISABLE_CLI_TELEMETRY=true -e NO_COLOR=1 -v sumo-sim-ci-local-198:/w -w /w/infra node:24-bookworm-slim sh -exc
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
    ✓ the committed dev config validates and carries the answers from the spec review (2 ms)
    ✓ budget.region defaults to the stage Region, and may not be us-east-1 (OQ-10, AGENTS §1) (1 ms)
    ✓ Region defaults to ap-southeast-5 when omitted (R1.2) (1 ms)
    ✓ us-east-1 is refused (R1.6)
    ✓ account: a wrong or missing value fails with the field named (case 0) (1 ms)
    ✓ account: a wrong or missing value fails with the field named (case 1)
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
    ✓ tasks.architecture: a wrong or missing value fails with the field named (case 13) (1 ms)
    ✓ tasks.session: a wrong or missing value fails with the field named (case 14)
    ✓ tasks.session.cpu: a wrong or missing value fails with the field named (case 15)
    ✓ tasks.world: a wrong or missing value fails with the field named (case 16) (1 ms)
    ✓ tasks.smoke: a wrong or missing value fails with the field named (case 17)
    ✓ quotas.fargateSpotVcpu: a wrong or missing value fails with the field named (case 18) (1 ms)
    ✓ logs.retentionDays: a wrong or missing value fails with the field named (case 19)
    ✓ athena.bytesScannedCutoffGb: a wrong or missing value fails with the field named (case 20)
    ✓ athena.resultsExpiryDays: a wrong or missing value fails with the field named (case 21)
    ✓ budget.limitsUsd: a wrong or missing value fails with the field named (case 22)
    ✓ budget.email: a wrong or missing value fails with the field named (case 23)
    ✓ smoke.egressPort: a wrong or missing value fails with the field named (case 24)
    ✓ an unknown field: a wrong or missing value fails with the field named (case 25) (1 ms)
    ✓ an unknown nested field: a wrong or missing value fails with the field named (case 26)
    ✓ a missing S3 prefix-list id fails and names the README §5 lookup command (OQ-17)
    ✓ null is allowed for account, world size, budget email and Athena expiry
    ✓ every valid Fargate size used by the spec is accepted, including the 32 vCPU sizes (1 ms)
    ✓ every problem is reported at once, not only the first (1 ms)
    ✓ loadConfig refuses a file whose stage field differs from its name (17 ms)
  the study runner config (M4 design §8)
    ✓ dev carries the workflow defaults and no separate alert address
    ✓ childTimeoutSeconds 119 is refused; 120 accepts a margin of 60 (1 ms)
    ✓ refuses a margin under 60 s (1 ms)
    ✓ refuses a margin over half the timeout
    ✓ refuses a tolerance over 100 (1 ms)
    ✓ refuses six Spot retries
    ✓ refuses a retention CloudWatch lacks
    ✓ refuses a zero cap (1 ms)
    ✓ refuses an unknown workflow field (1 ms)
    ✓ refuses no workflow block
    ✓ refuses a bad alert address (1 ms)
    ✓ alerts.email and budget.email both null are refused: no one would get the alerts (1 ms)
    ✓ MaxConcurrency: the smaller quota while Spot is on, the on-demand quota while off, ÷ task vCPU, capped (R5.2) (2 ms)
PASS test/jsonata.test.ts
  the Spot path (P12)
    ✓ Catch output: StopCode SpotInterruption (5 ms)
    ✓ Catch output: stopCode SpotInterruption (1 ms)
    ✓ Catch output: EssentialContainerExited (exit 7) (1 ms)
    ✓ Catch output: States.Timeout (1 ms)
    ✓ Catch output: AmazonECS.Unknown with no Cause (1 ms)
    ✓ Catch output: a Cause that is not JSON (3 ms)
    ✓ the Catch keeps spot_attempt from the input (1 ms)
    ✓ AfterSpotFailure sends work back to Spot until SpotRetries (2) (2 ms)
    ✓ WaitBeforeSpot gives whole seconds in [1, 0] (435 ms)
    ✓ WaitBeforeSpot gives whole seconds in [1, 1] (517 ms)
    ✓ WaitBeforeSpot raises spot_attempt by one (1 ms)
    ✓ under repeated interruptions a child goes Spot, Spot, then on-demand (2 ms)
    ✓ the first child state follows SpotEnabled
  Mode (D8, R1.3, R7.7)
    ✓ start (2 ms)
    ✓ rerun -a2 (3 ms)
    ✓ rerun -a12 (2 ms)
    ✓ publish -a3 (1 ms)
    ✓ publish -a10 (2 ms)
    ✓ id ending in -a with no digits (1 ms)
    ✓ 64-character id (1 ms)
    ✓ missing id
    ✓ null id (1 ms)
    ✓ numeric id
    ✓ id ending in -a2
    ✓ id with a quote
    ✓ upper-case id (1 ms)
    ✓ 65-character id
    ✓ another name
    ✓ name <id>-a (1 ms)
    ✓ name <id>-a2x
    ✓ name of a longer id (1 ms)
    ✓ name shorter than the id
    ✓ name <id>-a0
    ✓ name <id>-a1 (1 ms)
    ✓ name <id>-a01
    ✓ publish_only "true"
    ✓ publish_only false (1 ms)
    ✓ publish_only with variants_key
    ✓ bare name with variants_key
    ✓ bare name with publish_only (1 ms)
    ✓ -a7 with a start input (1 ms)
    ✓ -a2 with the -a3 list (1 ms)
    ✓ -a2 with the full list (1 ms)
    ✓ -a2 with another study's list (2 ms)
    ✓ -a2 with a null variants_key (1 ms)
    ✓ -a2 with a numeric variants_key (2 ms)
  KpiQuery, the partitions and the events
    ✓ ExecutionParameters are N quoted copies of the study id, taken from the execution context (1 ms)
    ✓ the map reads the execution study id and writes its results under studies/<id>/map-results (1 ms)
    ✓ a partition takes the table's storage descriptor with Location + study_id=<id>/ (D4)
    ✓ PartitionErrors?: no Errors (1 ms)
    ✓ PartitionErrors?: empty Errors
    ✓ PartitionErrors?: AlreadyExists only (1 ms)
    ✓ PartitionErrors?: another code
    ✓ PartitionErrors?: both
    ✓ Announce turns $summary into the event detail with numeric counts and the right status (1 ms)
    ✓ AnnounceRefused turns $audit into the same detail with status refused and no late runs
PASS test/compute.test.ts
  compute stack
    ✓ every guardrail passes: the task role writes only under its four prefixes (R9.1) (7 ms)
    ✓ one cluster named sumo-sim-<stage>-cluster with Container Insights off (R5.1) (3 ms)
    ✓ the task log group keeps 14 days (R5.1) (1 ms)
    ✓ only this account’s ECS tasks may assume the task and execution roles (1 ms)
    ✓ the task role has exactly the three statements of design §7, and nothing else (R6.1) (3 ms)
    ✓ the execution role can only pull this qualifier’s asset images and write the task log group (R6.2) (1 ms)
    ✓ no other IAM policy is attached anywhere in the stack (no construct added its own grant)
    ✓ the smoke task definition: smallest size, x86_64, both roles, logs to the task log group, its settings in env (R5.7, R5.8) (1 ms)
    ✓ session and world are absent while sim/Dockerfile does not exist (D5) (152 ms)
    ✓ with sim/Dockerfile, the session task runs the sim image at the session size, with no command (R5.4, R5.6)
    ✓ the world task is absent while tasks.world is null (R5.5, OQ-9) (5 ms)
    ✓ with a world size, the world task exists, is tagged launch=on-demand and uses that size (R5.5) (165 ms)
    ✓ ARM64 in config makes every task definition ARM64 (R5.8) (149 ms)
    ✓ M4: the session container's SIMKIT_DEADLINE_S is childTimeoutSeconds - deadlineMarginSeconds; the world's has none (R3.5) (150 ms)
    ✓ outputs give the cluster, log group and task definitions (1 ms)
  console.log
    lambdas/expand/Dockerfile: 65 files, 306358 bytes staged
      at Object.<anonymous> (test/workflow.test.ts:292:17)
  console.log
    lambdas/summary/Dockerfile: 65 files, 306358 bytes staged
      at Object.<anonymous> (test/workflow.test.ts:292:17)
PASS test/workflow.test.ts
  the workflow stack
    ✓ DefinitionSubstitutions supply exactly the template placeholders (7 ms)
    ✓ child timeout, Spot settings, tolerance and KpiParameterCount come from config and kpi.sql (1 ms)
    ✓ the values design §6 takes from config follow config, away from their defaults (377 ms)
    ✓ MaxConcurrency follows R5.2: the smaller quota while Spot is on, the on-demand quota off, ÷ task vCPU, capped (1020 ms)
    ✓ names start with the project prefix (R8.6)
    ✓ log groups: the state machine at ERROR without execution data; each Lambda its own (R8.3, R8.6, OQ-21) (8 ms)
    ✓ the state machine role holds exactly the statements of design §8 (R8.4, P13) (1 ms)
    ✓ every state machine role statement has exactly the actions and resources of design §8 (14 ms)
    ✓ every Lambda role statement has exactly the actions and resources of design §8 (R8.5) (6 ms)
    ✓ each rule targets the alerts topic, and the topic policy names exactly those three rules
    ✓ the Lambda roles reach only the keys their Lambdas read and write (R8.5) (1 ms)
    ✓ the three rules: failed executions of this state machine, zero valid runs with none late, late runs (R9)
    ✓ the topic emails the alert address, and only the three rules may publish to it
    ✓ M1's guardrails pass on the workflow stack, and every resource carries the project tags (1 ms)
    ✓ each Lambda image asset stages only the paths the root .dockerignore keeps (design §5, task 11) (377 ms)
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
    ✓ the fixture schema becomes a Parquet table partitioned by study_id, with every type mapped (R4.5) (1088 ms)
    ✓ an unknown type fails synthesis with the file and the column named (10 ms)
    ✓ a table file must be partitioned by study_id only, and may not carry study_id as a column (2 ms)
    ✓ no schema files and no run-record schema → no tables (25 ms)
    ✓ the runs table reads JSON run records under runs/ with the OpenX JSON SerDe (OQ-6) (58 ms)
    ✓ a schema construct with no obvious Glue type fails with its path named: two non-null alternatives (1 ms)
    ✓ a schema construct with no obvious Glue type fails with its path named: a free-form object
    ✓ a schema construct with no obvious Glue type fails with its path named: a tuple of mixed types (1 ms)
    ✓ a schema construct with no obvious Glue type fails with its path named: an array without items (1 ms)
    ✓ a schema construct with no obvious Glue type fails with its path named: a missing $ref
    ✓ a schema construct with no obvious Glue type fails with its path named: allOf
    ✓ a schema construct with no obvious Glue type fails with its path named: null alone (1 ms)
    ✓ a recursive $ref fails instead of looping (1 ms)
    ✓ the repository's own schemas give the five Parquet tables plus runs, generated from M2's files (2 ms)
    ✓ every runs column type in the real run record, printed for review (16 ms)
PASS test/asl.test.ts
  the study-runner template
    ✓ every placeholder has a test value, and the substituted file parses with QueryLanguage JSONata (2 ms)
    ✓ AGENTS §7: every Task has TimeoutSeconds and a full-jitter Retry; every Map has MaxConcurrency (2 ms)
    ✓ the Distributed Map: tolerated failures, results to S3, STANDARD children, no Retry (R5.1) (1 ms)
    ✓ only two states have a Catch: the Spot task (States.ALL) and batchCreatePartition (AlreadyExists only) (1 ms)
    ✓ Mode: seven BadInput rules first, then publish to Audit, a variants_key to RunVariants, else Expand (D8, R7.7)
    ✓ no top-level state after Mode reads $states.input.study_id (1 ms)
    ✓ Refused? sends $audit.refused to AnnounceRefused and then a Fail; anything else to RegisterPartitions (2 ms)
    ✓ both Announce states write the counts the alert rules read (R6.6) (1 ms)
    ✓ KpiQuery binds ${KpiParameterCount} copies of the quoted study id, in the database context (R6.8)
    ✓ both RunTask states propagate tags, pass only the two ids, and never retry States.TaskFailed
    ✓ the only way back to Spot tests spot_interrupted and spot_attempt, through WaitBeforeSpot (P12) (1 ms)
    ✓ the child holds no variable, so a redrive has nothing to restore beyond state data
    ✓ the file holds no account id, Region or account-bearing ARN (1 ms)
PASS test/network.test.ts
  network stack
    ✓ every guardrail passes; the task group has no ingress and no default allow-all egress (R9.1) (2 ms)
    ✓ no NAT gateway, internet gateway, gateway attachment or egress-only gateway (R3.2)
    ✓ one VPC with the configured CIDR and two isolated subnets in the configured zones (R3.1) (2 ms)
    ✓ no route anywhere, so nothing reaches 0.0.0.0/0 or ::/0 (R3.2) (1 ms)
    ✓ the S3 gateway endpoint is on every route table (R3.3)
    ✓ three interface endpoints with private DNS: ecr.api, ecr.dkr and logs (R3.3) (2 ms)
    ✓ the task security group has no ingress and exactly two egress rules: 443 to the endpoints and to S3 (R3.4)
    ✓ the endpoint security group allows only 443 from the task security group (R3.5) (1 ms)
    ✓ the default security group loses its rules (restrictDefaultSecurityGroup)
    ✓ outputs give the subnet ids and the task security group for RunTask (1 ms)
    ✓ nothing in the stack needs a context lookup (R1.5) (77 ms)
PASS test/guardrails.test.ts
  guardrails
    ✓ every template of the dev app passes every guard (with the bootstrap stack too) (1410 ms)
    ✓ a NAT gateway is caught
    ✓ an internet gateway, its attachment and an egress-only gateway are caught
    ✓ a public subnet is caught (1 ms)
    ✓ a default route, IPv4 or IPv6, is caught
    ✓ a bucket with a Block Public Access flag off, a public ACL, or an open Allow is caught (1 ms)
    ✓ a bucket whose policy does not deny non-TLS requests is caught
    ✓ a task role that can write to inputs/* is caught, and so is s3:* or a write on the whole bucket (2 ms)
    ✓ ingress into the task security group is caught, inline or as its own resource
    ✓ endpoint ingress other than 443 from a security group is caught
    ✓ a security group with no inline egress (AWS default allow-all stays) is caught
    ✓ egress to 0.0.0.0/0 or ::/0 is caught (1 ms)
    ✓ a Glue crawler is caught (1 ms)
    ✓ checkTemplate runs every guard and labels each violation
PASS test/bootstrap.test.ts
  bootstrap stack
    ✓ "create" makes the GitHub OIDC provider for sts.amazonaws.com, with no thumbprint (R6.6, OQ-3) (1058 ms)
    ✓ "import" creates no provider and trusts the one in the deploying account, with no ARN in config (OQ-3) (21 ms)
    ✓ the deploy role trusts exactly aud = sts.amazonaws.com and sub = repo:<owner>/<repo>:environment:dev (R6.3) (9 ms)
    ✓ the deploy role may only assume this qualifier’s CDK roles in this account (R6.4) (9 ms)
    ✓ the stack holds only the provider and the role, and outputs the role ARN (7 ms)
PASS test/data.test.ts
  data stack
    ✓ every guardrail passes: no public bucket, TLS enforced, no crawler (R9.1) (1 ms)
    ✓ the bucket is named sumo-sim-<account>-<region> (R4.1) (2 ms)
    ✓ with no account in config, the bucket name takes the deploying account (85 ms)
    ✓ versioning on, all four public access blocks on, SSE-S3, owner-enforced objects (R4.1) (1 ms)
    ✓ the bucket policy denies every request that is not TLS (R4.1) (7 ms)
    ✓ noncurrent versions expire after 30 days, and no other expiry unless configured (R4.1, OQ-5) (53 ms)
    ✓ the bucket is kept when the stack is deleted, and nothing empties it (R4.2, D3)
    ✓ the Glue database is sumo_sim, and there is no crawler (R4.3)
    ✓ the Athena workgroup enforces its settings, writes results under athena-results/, and cuts off at 10 GB (R4.4) (1 ms)
    ✓ outputs name the bucket, database and workgroup
PASS test/app.test.ts (5.786 s)
  the dev app
    ✓ every stack synthesizes without the bootstrap context: network, data, compute, capacity, cost (R9.2) (337 ms)
    ✓ with -c bootstrap=true the bootstrap stack is added, and only then (R6.5, R9.2)
    ✓ every stack passes every guardrail (R9.1) (3 ms)
    ✓ no stack needs a context lookup (R1.5)
    ✓ every stack uses the project qualifier sumosim (OQ-2) (9 ms)
    ✓ every stack is in the stage Region except the cost stack, which is in budget.region; none in us-east-1 (R1.6, OQ-10) (1 ms)
    ✓ every taggable resource carries project, stage and owner, raw CfnResources included (R2.2) (1 ms)
    ✓ every stack name, and every physical name M1 sets, starts with the sumo-sim prefix (R2.1) (1 ms)
    ✓ the prefix allowance accepts exactly the Step Functions log group path, and nothing else new (OQ-21, P8)
    ✓ the Glue tables are the five Parquet result tables plus runs, inside the sumo_sim database (1 ms)
    ✓ no account id, ARN or Region literal in lib/ or bin/ (R1.3) (2 ms)
    ✓ bin/sumo-sim.ts synthesizes the dev app as cdk synth runs it, and a bad stage fails with the file named (R1.4) (3049 ms)
PASS test/cost.test.ts
  cost stack
    ✓ the cost stack deploys to budget.region, the nearest Region that has AWS::Budgets::Budget (OQ-10) (1 ms)
    ✓ one monthly COST budget named sumo-sim-<stage>-monthly, limit = the largest configured amount (R7.1) (2 ms)
    ✓ the budget is filtered on the project tag (R7.1)
    ✓ two ACTUAL notifications, at USD 100 and 200, to the configured email (R7.1) (7 ms)
    ✓ the budget is the only resource in its stack (R7.2, D4)
    ✓ no cost stack is wanted when the email is null or the budget is disabled (design §9) (16 ms)
PASS test/naming.test.ts
  names and tags
    ✓ prefixes follow sumo-sim-<stage> (1 ms)
    ✓ a name part with upper case, spaces or underscores is refused (8 ms)
    ✓ the Glue database uses an underscore, because Glue forbids hyphens
    ✓ the bucket name is sumo-sim-<account>-<region> (5 ms)
    ✓ project tags carry project, stage and owner from config (2 ms)
    ✓ applyTags reaches a resource deep in the tree (926 ms)
PASS test/capacity.test.ts
  capacity stack
    ✓ fargateSpot: true associates FARGATE and FARGATE_SPOT (R5.2) (1147 ms)
    ✓ fargateSpot: false associates FARGATE only (R5.2, OQ-14) (99 ms)
    ✓ the default strategy is empty, so every RunTask must name its capacity (design §8) (76 ms)
    ✓ the association is the only resource in its stack, so a Spot failure rolls back nothing else (R5.3, D4) (80 ms)
Test Suites: 14 passed, 14 total
Tests:       233 passed, 233 total
Snapshots:   0 total
Time:        8.783 s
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
exit 0
```

## Image sizes (docker image inspect)

```
simkit:ci sha256:b731542d5743206994b6050fd5b3f09b272db289c493bbee131ebbaea57c7fae 1506661093 bytes
sumo-sim-expand 787356910 bytes
sumo-sim-summary 787489126 bytes
simkit:ci before boto3 (M2's image): 1448833444 bytes
public.ecr.aws/lambda/python:3.12@sha256:755c7aa5... (the Lambda base): 757752710 bytes
```

## Post-merge checks on AWS (design §13, 9 Dec 2026)

Ahmad ran every command below on the agent host (`ip-172-31-12-177`) as the Linux user `sumo-deploy`, signed in with his own `aws login --remote`. Each block is his pasted output; where a command's own lines were not pasted, the text says so. Claude Code ran no AWS, only the read-only `gh` commands shown.

The CLI ran on `main` at `a4818ee`, from a Python 3.12.3 venv made with `pip install -e sim -e cli` (step 3). These are its versions, read after the checks:

```
sumo-deploy@ip-172-31-12-177:~/sumo-sim-kit$ git -C ~/sumo-sim-kit log -1 --format='%h %s'; python3 --version
~/.venvs/sim/bin/pip list 2>/dev/null | grep -iE '^(boto3|botocore|awscrt) '
a4818ee Merge pull request #52 from Toqqohsem/fix/m1-oidc-immutable-subject
Python 3.12.3
awscrt            0.38.0
boto3             1.44.18
botocore          1.44.21
```

`deploy-dev` deployed once, before step 3, and not again during these checks. Every study ran on the image that one deploy built (step 3's records). Read from GitHub on Ahmad's laptop:

```
$ gh run list --repo Toqqohsem/sumo-kit-construction-test --workflow deploy-dev.yml --limit 5 --json databaseId,event,createdAt,conclusion --jq '.[] | "\(.databaseId) \(.event) \(.createdAt) \(.conclusion)"'
48268291077 workflow_dispatch 2026-12-09T09:12:05Z success
48251145803 push 2026-12-09T07:20:18Z failure
48246808982 workflow_dispatch 2026-12-09T06:49:30Z failure
48212285302 push 2026-12-09T02:20:35Z skipped
48212254784 push 2026-12-09T02:20:23Z skipped
exit 0
```

The variables the blocks use:

```
sumo-deploy@ip-172-31-12-177:~/sumo-sim-kit$ cd ~/sumo-sim-kit && export PATH="$HOME/.venvs/sim/bin:$PATH" AWS_REGION=ap-southeast-5
B=sumo-sim-614817374855-ap-southeast-5
SM=arn:aws:states:ap-southeast-5:614817374855:stateMachine:sumo-sim-dev-study-runner
X=arn:aws:states:ap-southeast-5:614817374855:execution:sumo-sim-dev-study-runner:golden-m4
```

### Step 1: deploy and the SNS subscription

`deploy-dev` run 48268291077 (above) deployed the workflow stack with the other five. The SNS subscription and the alert emails: see "The alert emails", below.

### Step 2: the golden inputs

`infra/scripts/upload-golden-inputs.sh dev`, pasted with M1's smoke task:

```
uploaded s3://sumo-sim-614817374855-ap-southeast-5/inputs/net/golden/v1/manifest.json
uploaded s3://sumo-sim-614817374855-ap-southeast-5/inputs/net/golden/v1/net.net.xml.gz
uploaded s3://sumo-sim-614817374855-ap-southeast-5/inputs/net/golden/v1/sites/golden/gates.json
uploaded s3://sumo-sim-614817374855-ap-southeast-5/worlds/golden-w1-overload/manifest.json
uploaded s3://sumo-sim-614817374855-ap-southeast-5/worlds/golden-w1-overload/routes.rou.xml.gz
uploaded s3://sumo-sim-614817374855-ap-southeast-5/worlds/golden-w1/manifest.json
uploaded s3://sumo-sim-614817374855-ap-southeast-5/worlds/golden-w1/routes.rou.xml.gz
uploaded s3://sumo-sim-614817374855-ap-southeast-5/worlds/golden-w2-dry/manifest.json
uploaded s3://sumo-sim-614817374855-ap-southeast-5/worlds/golden-w2-dry/routes.rou.xml.gz
uploaded s3://sumo-sim-614817374855-ap-southeast-5/worlds/golden-w2-storm/manifest.json
uploaded s3://sumo-sim-614817374855-ap-southeast-5/worlds/golden-w2-storm/routes.rou.xml.gz
```

### Step 3: the first study, `golden-m4`

The CLI's install, and the first start, which stopped before it reached AWS. The first line is as pasted: its `umo-`/`ccd` typos come from copying, because the output shows `git pull` ran ("Already up to date.").

```
umo-deploy@ip-172-31-12-177:~/sumo-sim-kit$ ccd ~/sumo-sim-kit && git pull
python3 --version
python3 -m venv ~/.venvs/sim
~/.venvs/sim/bin/pip install -q -e sim -e cli
export PATH="$HOME/.venvs/sim/bin:$PATH"
sim --stage dev study start scenarios/studies/golden-m4.yaml
Already up to date.
Python 3.12.3
Traceback (most recent call last):
  File "/home/sumo-deploy/.venvs/sim/bin/sim", line 8, in <module>
    sys.exit(main())
             ^^^^^^
  File "/home/sumo-deploy/sumo-sim-kit/cli/simcli/__main__.py", line 42, in main
    c = make_clients(args.stage)
        ^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/sumo-deploy/sumo-sim-kit/cli/simcli/__main__.py", line 19, in clients
    t = config.targets(session.client("cloudformation"), stage)
                       ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/sumo-deploy/.venvs/sim/lib/python3.12/site-packages/boto3/session.py", line 337, in client
    return self._session.create_client(
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/sumo-deploy/.venvs/sim/lib/python3.12/site-packages/botocore/context.py", line 123, in wrapper
    return func(*args, **kwargs)
           ^^^^^^^^^^^^^^^^^^^^^
  File "/home/sumo-deploy/.venvs/sim/lib/python3.12/site-packages/botocore/session.py", line 986, in create_client
    credentials = self.get_credentials()
                  ^^^^^^^^^^^^^^^^^^^^^^
  File "/home/sumo-deploy/.venvs/sim/lib/python3.12/site-packages/botocore/session.py", line 522, in get_credentials
    ).load_credentials()
      ^^^^^^^^^^^^^^^^^^
  File "/home/sumo-deploy/.venvs/sim/lib/python3.12/site-packages/botocore/credentials.py", line 2272, in load_credentials
    creds = provider.load()
            ^^^^^^^^^^^^^^^
  File "/home/sumo-deploy/.venvs/sim/lib/python3.12/site-packages/botocore/credentials.py", line 2786, in load
    raise MissingDependencyException(
botocore.exceptions.MissingDependencyException: Missing Dependency: Using the login credential provider requires an additional dependency. You will need to pip install "botocore[crt]" before proceeding.
```

Ahmad then followed his instructions: `~/.venvs/sim/bin/pip install -q "botocore[crt]==$(~/.venvs/sim/bin/python -c 'import botocore; print(botocore.__version__)')"`, then the start again. Neither command was pasted. The versions above show the result: `awscrt` 0.38.0 beside botocore 1.44.21. That output was not pasted, but the status below shows the execution. See docs/50, finding 1.

```
sumo-deploy@ip-172-31-12-177:~/sumo-sim-kit$ sim --stage dev study status golden-m4
aws s3 cp s3://$B/viewer-data/golden-m4/summary.json - | jq -c .counts
aws s3 ls s3://$B/studies/golden-m4/ --recursive
for t in $(aws glue get-tables --database-name sumo_sim --query 'TableList[].Name' --output text); do echo "$t: $(aws glue get-partitions --database-name sumo_sim --table-name $t --expression "study_id='golden-m4'" --query 'length(Partitions)' --output text)"; done
aws stepfunctions get-execution-history --execution-arn $X --query "events[?type=='TaskSucceeded'].taskSucceededEventDetails | [?resourceType=='athena'].output" --output text | jq -c '.QueryExecution | {id: .QueryExecutionId, state: .Status.State, scanned_bytes: .Statistics.DataScannedInBytes, engine_ms: .Statistics.EngineExecutionTimeInMillis}'
MR=$(aws stepfunctions list-map-runs --execution-arn $X --query 'mapRuns[0].mapRunArn' --output text)
for c in $(aws stepfunctions list-executions --map-run-arn $MR --query 'executions[].executionArn' --output text); do aws stepfunctions get-execution-history --execution-arn $c --query "events[?type=='TaskSucceeded'].taskSucceededEventDetails | [?resourceType=='ecs'].output" --output text | jq -c 'with_entries(select(.key | test("At$")))'; done
execution golden-m4: SUCCEEDED
  map run: total 3, succeeded 3, failed 0, aborted 0, running 0, pending 0
run records: 3
summary: s3://sumo-sim-614817374855-ap-southeast-5/viewer-data/golden-m4/summary.json (valid 3, late 0)
{"planned":3,"completed":3,"valid":3,"invalid":0,"failed":0,"late":0}
2026-12-09 09:35:40       2182 studies/golden-m4/map-results/ffcbbe35-2568-4db0-9077-c3e24bbe3883/SUCCEEDED_0.json
2026-12-09 09:35:41        385 studies/golden-m4/map-results/ffcbbe35-2568-4db0-9077-c3e24bbe3883/manifest.json
2026-12-09 09:34:20        434 studies/golden-m4/spec.yaml
2026-12-09 09:34:23        969 studies/golden-m4/variants.jsonl
conflicts: 1
0
edgedata: 1
0
gate_queue: 1
0
runs: 1
0
stats: 1
0
tripinfo: 1
0
{"id":"20acf802-a7ed-405a-8d26-0a477ae86e63","state":"SUCCEEDED","scanned_bytes":17300,"engine_ms":987}
{"ConnectivityAt":1796808879232,"CreatedAt":1796808865410,"ExecutionStoppedAt":1796808910675,"PullStartedAt":1796808890601,"PullStoppedAt":1796808903879,"StartedAt":1796808907421,"StoppedAt":1796808937986,"StoppingAt":1796808920699}
{"ConnectivityAt":1796808878595,"CreatedAt":1796808865454,"ExecutionStoppedAt":1796808908818,"PullStartedAt":1796808889060,"PullStoppedAt":1796808902237,"StartedAt":1796808905654,"StoppedAt":1796808931515,"StoppingAt":1796808918843}
{"ConnectivityAt":1796808878568,"CreatedAt":1796808865409,"ExecutionStoppedAt":1796808908503,"PullStartedAt":1796808887570,"PullStoppedAt":1796808901310,"StartedAt":1796808905188,"StoppedAt":1796808931205,"StoppingAt":1796808918527}
```

The three run records, read after the checks:

```
sumo-deploy@ip-172-31-12-177:~/sumo-sim-kit$ for k in $(aws s3 ls s3://$B/runs/study_id=golden-m4/ | awk '{print $4}'); do aws s3 cp s3://$B/runs/study_id=golden-m4/$k - | jq -c '{v: .variant_id, seed, build, counts: (.counts | {loaded, inserted, teleports, collisions}), valid: .quality_gate.valid, rows: (.tables | map_values(.rows))}'; done
{"v":"266e04d88cf1","seed":1,"build":{"sumo_version":"1.28.0","image_digest":"sha256:f2fa81f9f0736110c73edbc59956c7a75839ef7faef5eff6daebd4ab4a7939d9","image_digest_source":"ecs-metadata","simkit_version":"0.1.0"},"counts":{"loaded":113,"inserted":113,"teleports":0,"collisions":0},"valid":true,"rows":{"tripinfo":113,"edgedata":36,"gate_queue":3,"stats":1}}
{"v":"bf4ed23afb8a","seed":3,"build":{"sumo_version":"1.28.0","image_digest":"sha256:f2fa81f9f0736110c73edbc59956c7a75839ef7faef5eff6daebd4ab4a7939d9","image_digest_source":"ecs-metadata","simkit_version":"0.1.0"},"counts":{"loaded":113,"inserted":113,"teleports":0,"collisions":0},"valid":true,"rows":{"tripinfo":113,"edgedata":36,"gate_queue":3,"stats":1}}
{"v":"e80119dedb04","seed":2,"build":{"sumo_version":"1.28.0","image_digest":"sha256:f2fa81f9f0736110c73edbc59956c7a75839ef7faef5eff6daebd4ab4a7939d9","image_digest_source":"ecs-metadata","simkit_version":"0.1.0"},"counts":{"loaded":113,"inserted":113,"teleports":0,"collisions":0},"valid":true,"rows":{"tripinfo":113,"edgedata":36,"gate_queue":3,"stats":1}}
```

Against step 3's list:
- **SUCCEEDED and 3 valid runs**, a results list under `studies/golden-m4/map-results/`, and `counts.late` 0.
- **The runs:** SUMO 1.28.0, 113 vehicles loaded and inserted, 0 teleports, 0 collisions, on image `sha256:f2fa81f9…` from ECS metadata. The variant ids, the seeds and the row counts (113, 36, 3 and 1) equal task 13's local run ("Task 13" above). The local run also had all three seeds valid.
- **Six partitions,** one in each of `conflicts`, `edgedata`, `gate_queue`, `runs`, `stats` and `tripinfo`. The `0` lines are probably the AWS CLI applying `length(Partitions)` to an empty second page of `get-partitions`.
- **Athena reads the registered partitions (OQ-13, first point):**
  - the KPI query (`KpiQuery`) succeeded;
  - `Summarize` then passed its row checks (R6.7, `check_rows` in `lambdas/summary/sumo_summary/kpi.py`): one KPI row per run record, with each `rows_<table>` equal to the record's row count;
  - a failed row check fails the execution, because `Summarize` has no `Catch`;
  - so Athena returned all three runs' rows from the partitions the state machine created.
- **Bytes scanned: 17,300**, with an engine time of 987 ms. When this query ran, `golden-m4` was the only study registered, so the figure cannot show pruning on its own. Step 5 settles it.
- **Task timing against the 300-second margin (§4.1).** The ECS timestamps are epoch milliseconds; all three tasks were created at 09:34:25 UTC.

  | Task | RunTask to running (`CreatedAt` → `StartedAt`) | of which image pull | container ran (`StartedAt` → `ExecutionStoppedAt`) | container exit to stopped (`ExecutionStoppedAt` → `StoppedAt`) | overhead, start + stop |
  | --- | --- | --- | --- | --- | --- |
  | 1 | 42.0 s | 13.3 s | 3.3 s | 27.3 s | 69.3 s |
  | 2 | 40.2 s | 13.2 s | 3.2 s | 22.7 s | 62.9 s |
  | 3 | 39.8 s | 13.7 s | 3.3 s | 22.7 s | 62.5 s |

  - The design times the stop "from SUMO's end". These timestamps start from the container's exit, which comes after SUMO and simkit's uploads; those two together fit inside the container's 3.2–3.3 s.
  - The overhead is 62.5 to 69.3 s, inside the 300 s margin.
- **`Mode`:** the service evaluated it as the `jsonata` package did; the execution passed it and succeeded.

### Step 4: duplicate start

```
sumo-deploy@ip-172-31-12-177:~/sumo-sim-kit$ sim --stage dev study start scenarios/studies/golden-m4.yaml
aws stepfunctions list-executions --state-machine-arn $SM --query "executions[?starts_with(name, 'golden-m4')].[name,status]" --output text
aws s3api list-object-versions --bucket $B --prefix studies/golden-m4/spec.yaml --query 'length(Versions)'
spec studies/golden-m4/spec.yaml: unchanged
execution golden-m4 already exists: SUCCEEDED (no second execution started)
golden-m4       SUCCEEDED
1
```

At that moment the only execution named `golden-m4…` was `golden-m4`, and `spec.yaml` had one object version (R7.1).

### Step 5: repeated run, `golden-m4-twin`

```
sumo-deploy@ip-172-31-12-177:~/sumo-sim-kit$ sim --stage dev study start scenarios/studies/golden-m4-twin.yaml
sim --stage dev study status golden-m4-twin
spec studies/golden-m4-twin/spec.yaml: uploaded
started arn:aws:states:ap-southeast-5:614817374855:execution:sumo-sim-dev-study-runner:golden-m4-twin
execution golden-m4-twin: RUNNING
run records: 0
summary: none yet
```

A first comparison ran while the twin was still running. Each twin record was a 404, so `diff` printed the whole `golden-m4` record and the loop reported `DIFFERENT`. That output is not a result and is not reproduced here. After the twin had finished:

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
sumo-deploy@ip-172-31-12-177:~/sumo-sim-kit$ norm='del(.study_id, .variant.study_id, .timing) | .tables |= map_values(del(.key))'
for k in $(aws s3 ls s3://$B/runs/study_id=golden-m4/ | awk '{print $4}'); do
  if diff <(aws s3 cp s3://$B/runs/study_id=golden-m4/$k - | jq -S "$norm") <(aws s3 cp s3://$B/runs/study_id=golden-m4-twin/$k - | jq -S "$norm"); then echo "$k: same"; else echo "$k: DIFFERENT"; fi
done
aws s3 cp s3://$B/viewer-data/golden-m4-twin/summary.json - | jq -c .counts
266e04d88cf1.json: same
bf4ed23afb8a.json: same
e80119dedb04.json: same
{"planned":3,"completed":3,"valid":3,"invalid":0,"failed":0,"late":0}
```

The bytes each later KPI query scanned, read after the checks:

```
sumo-deploy@ip-172-31-12-177:~/sumo-sim-kit$ for s in golden-m4-twin golden-m4-overload golden-m5b golden-m4-redrive-a3; do echo "$s $(aws stepfunctions get-execution-history --execution-arn ${SM/stateMachine/execution}:$s --query "events[?type=='TaskSucceeded'].taskSucceededEventDetails | [?resourceType=='athena'].output" --output text | jq -c '.QueryExecution.Statistics.DataScannedInBytes')"; done
golden-m4-twin 17390
golden-m4-overload 17882
golden-m5b 26127
golden-m4-redrive-a3 17565
```

- **Byte-identical runs (R7.5).** The twin's variant ids equal `golden-m4`'s. Remove `study_id`, `variant.study_id`, `timing` and each `tables.<t>.key`, and each pair of records is identical. That covers `build.image_digest` and every table's `sha256`, `row_hash` and `rows`, so each table's Parquet object is byte-identical across the two studies.
- **Each KPI query reads only its own study (R6.8):**
  - the twin's runs share `golden-m4`'s variant ids;
  - a query that also read `golden-m4` would return two KPI rows per variant, and twice the row counts;
  - `check_rows` would then fail `Summarize`, and with it the execution;
  - the twin's execution succeeded, and its summary counts 3 runs.
- **Athena prunes on the `?` predicate (§6, step 3).**
  - The twin's tables are the same size as `golden-m4`'s: the same bytes apart from the study id.
  - Its query scanned 17,390 bytes, about `golden-m4`'s 17,300, not about twice that.
  - The 90-byte difference matches the twin's study id being 5 characters longer, in the 6 places each of its 3 run records holds it.
  - The queries of `golden-m4-overload`, `golden-m5b` and `golden-m4-redrive-a3` each scanned a single study's worth too, although by then several studies were registered.

### Step 6: redrive and the failure alarm, `golden-m4-redrive`

The start and the first `FAILED` status were not pasted. The six children after the first failure:

```
sumo-deploy@ip-172-31-12-177:~/sumo-sim-kit$ XR=arn:aws:states:ap-southeast-5:614817374855:execution:sumo-sim-dev-study-runner:golden-m4-redrive
MR=$(aws stepfunctions list-map-runs --execution-arn $XR --query 'mapRuns[0].mapRunArn' --output text)
for c in $(aws stepfunctions list-executions --map-run-arn $MR --query 'executions[].executionArn' --output text); do aws stepfunctions describe-execution --execution-arn $c --output json | jq -c '{name, status, variant: (.input | fromjson | .variant_id), start: .startDate, stop: .stopDate}'; done
for k in $(aws s3 ls s3://$B/runs/study_id=golden-m4-redrive/ | awk '{print $4}'); do echo "$k $(aws s3 cp s3://$B/runs/study_id=golden-m4-redrive/$k - | jq -c .timing)"; done
c=$(aws stepfunctions list-executions --map-run-arn $MR --status-filter FAILED --max-items 1 --query 'executions[0].executionArn' --output text | head -1)
aws stepfunctions get-execution-history --execution-arn $c --query "events[?stateEnteredEventDetails].[timestamp, stateEnteredEventDetails.name]" --output text
aws stepfunctions get-execution-history --execution-arn $c --query "events[?type=='TaskFailed'].taskFailedEventDetails.cause" --output text | jq -c '{StopCode, StoppedReason, exit: [.Containers[].ExitCode]}'
{"name":"055a91f8-91c3-34f4-ae4f-b8da38edaf84","status":"SUCCEEDED","variant":"f9d12e5d7c37","start":"2026-12-09T09:57:26.033000+00:00","stop":"2026-12-09T09:58:31.860000+00:00"}
{"name":"82cf2910-7285-3fc5-a56d-f48ea6a657f8","status":"ABORTED","variant":"e76b07157b00","start":"2026-12-09T09:57:26.020000+00:00","stop":"2026-12-09T09:58:32.228000+00:00"}
{"name":"088cfc8c-8c88-38f2-877b-001eb3398185","status":"ABORTED","variant":"f135d53b41b8","start":"2026-12-09T09:57:25.999000+00:00","stop":"2026-12-09T09:58:32.232000+00:00"}
{"name":"5d7d894c-8abf-33fd-bd50-ce0d5f6fb7dc","status":"ABORTED","variant":"81446bd6b0cd","start":"2026-12-09T09:57:25.997000+00:00","stop":"2026-12-09T09:58:32.226000+00:00"}
{"name":"824ee036-7c78-3ffb-9af9-c6de71e3cad5","status":"ABORTED","variant":"138081d54ad0","start":"2026-12-09T09:57:25.997000+00:00","stop":"2026-12-09T09:58:32.219000+00:00"}
{"name":"16f557b2-cd81-39fb-a404-9a3ca7dbc227","status":"FAILED","variant":"b2ad0a0f2c40","start":"2026-12-09T09:57:25.996000+00:00","stop":"2026-12-09T09:58:31.830000+00:00"}
81446bd6b0cd.json {"started_at_utc":"2026-12-09T09:58:12Z","finished_at_utc":"2026-12-09T09:58:14Z","sumo_wall_s":0.766,"total_wall_s":2.023,"real_time_factor":4639.18,"peak_rss_mb":96.7}
e76b07157b00.json {"started_at_utc":"2026-12-09T09:58:08Z","finished_at_utc":"2026-12-09T09:58:10Z","sumo_wall_s":0.715,"total_wall_s":1.966,"real_time_factor":4639.18,"peak_rss_mb":96.3}
f9d12e5d7c37.json {"started_at_utc":"2026-12-09T09:58:05Z","finished_at_utc":"2026-12-09T09:58:07Z","sumo_wall_s":0.715,"total_wall_s":1.933,"real_time_factor":4761.9,"peak_rss_mb":96.5}
2026-12-09T09:57:26.012000+00:00        SpotOrOnDemand
2026-12-09T09:57:26.012000+00:00        RunOnDemand
{"StopCode":"EssentialContainerExited","StoppedReason":"Essential container in task exited","exit":[2]}
```

- **The Map Run failed at its first failure.** A tolerance of 5% of 6 runs allows none. The closure-on run `b2ad0a0f2c40` exited 2 and its child failed at 09:58:31.830. `f9d12e5d7c37` succeeded 30 ms after that, and Step Functions stopped the four children still running. The children ended 1 SUCCEEDED, 1 FAILED and 4 ABORTED. The Map Run's own counts for that moment were not pasted.
- **The three closure-off runs** are the three variants with a run record: `f9d12e5d7c37`, `e76b07157b00` and `81446bd6b0cd`.
  - `e76b07157b00` and `81446bd6b0cd` wrote their records at 09:58:10 and 09:58:14, and their executions were aborted at 09:58:32.
  - Step 3 measured 23 to 27 s from container exit to task stop, so their tasks were probably still stopping when the abort came. No `StoppedAt` was read for them.
  - See docs/50, finding 2.
- **Two closure-on runs ended ABORTED, not FAILED.** `f135d53b41b8` and `138081d54ad0` were aborted with no record. The design says "The closure-on runs end FAILED". Only the first one to fail does; the Map Run stops the rest.
- **The failed child ran on demand with no Spot attempt** (Spot off in `dev`; P12). `SpotOrOnDemand` went straight to `RunOnDemand`. Its `Cause` carries `StopCode` `EssentialContainerExited` and exit code 2, which confirms where `<SpotInterrupted>` looks (§6).

**The redrive.** The redrive command and the snapshot taken before it were not pasted. The execution was redriven twice, at 10:00:28 and at 10:04:26 (the attempt history below). The state after the second redrive:

```
sumo-deploy@ip-172-31-12-177:~/sumo-sim-kit$ sim --stage dev study status golden-m4-redrive
for c in $(aws stepfunctions list-executions --map-run-arn $MR --query 'executions[].executionArn' --output text); do aws stepfunctions describe-execution --execution-arn $c --output json | jq -c '{status, variant: (.input | fromjson | .variant_id), redrives: .redriveCount, start: .startDate, stop: .stopDate}'; done
snap
execution golden-m4-redrive: FAILED
  map run: total 6, succeeded 2, failed 1, aborted 3, running 0, pending 0
run records: 3
summary: none yet
{"status":"SUCCEEDED","variant":"f9d12e5d7c37","redrives":0,"start":"2026-12-09T09:57:26.033000+00:00","stop":"2026-12-09T09:58:31.860000+00:00"}
{"status":"SUCCEEDED","variant":"e76b07157b00","redrives":2,"start":"2026-12-09T09:57:26.020000+00:00","stop":"2026-12-09T10:05:28.968000+00:00"}
{"status":"ABORTED","variant":"f135d53b41b8","redrives":2,"start":"2026-12-09T09:57:25.999000+00:00","stop":"2026-12-09T10:05:31.279000+00:00"}
{"status":"ABORTED","variant":"81446bd6b0cd","redrives":2,"start":"2026-12-09T09:57:25.997000+00:00","stop":"2026-12-09T10:05:31.274000+00:00"}
{"status":"FAILED","variant":"138081d54ad0","redrives":2,"start":"2026-12-09T09:57:25.997000+00:00","stop":"2026-12-09T10:05:30.702000+00:00"}
{"status":"ABORTED","variant":"b2ad0a0f2c40","redrives":2,"start":"2026-12-09T09:57:25.996000+00:00","stop":"2026-12-09T10:05:31.280000+00:00"}
81446bd6b0cd.json {"started":"2026-12-09T10:05:06Z","tables":{"tripinfo":"84f377b25ae7","edgedata":"3f28edca1335","gate_queue":"9179b169437f","stats":"dd4cb7bb7762"}}
e76b07157b00.json {"started":"2026-12-09T10:05:03Z","tables":{"tripinfo":"19d193a26fab","edgedata":"75c9546de438","gate_queue":"36891c0d150a","stats":"684faffd0250"}}
f9d12e5d7c37.json {"started":"2026-12-09T09:58:05Z","tables":{"tripinfo":"68ecfb3312eb","edgedata":"ae8e09535a52","gate_queue":"bab985af10da","stats":"a38a4e462748"}}
```

`snap` is the shell function from the instructions Ahmad followed; its definition was not pasted. It prints each record's `timing.started_at_utc` and the first 12 hex characters of each table's `sha256`:
`snap() { for k in $(aws s3 ls s3://$B/runs/study_id=golden-m4-redrive/ | awk '{print $4}'); do echo "$k $(aws s3 cp s3://$B/runs/study_id=golden-m4-redrive/$k - | jq -c '{started: .timing.started_at_utc, tables: (.tables | map_values(.sha256[0:12]))}')"; done; }`

- **No succeeded child ran again.** `f9d12e5d7c37` shows `redrives: 0`, and its record keeps `started_at_utc` 09:58:05.
- **The failed and aborted children ran again.** In each redrive, one closure-on run failed (`138081d54ad0` both times), and the Map Run stopped the rest. Only the first run's `Cause` was read, so the redrives' exit codes are not shown.
  - In the first redrive, `e76b07157b00` and `81446bd6b0cd` wrote their tables at 10:01:09–10 and were aborted at 10:01:25.
  - After the second redrive, `e76b07157b00` had succeeded.
  - `81446bd6b0cd` was aborted again, at 10:05:31. Its tables were written at 10:05:08, and simkit writes the record after the tables.
  - The Map Run's counts after the second redrive: 2 succeeded, 1 failed, 3 aborted.

**A re-run writes the same bytes.** S3 versioning kept every write. The `rerun-failed` line was pasted together with this loop and ran after it:

```
sumo-deploy@ip-172-31-12-177:~/sumo-sim-kit$ for v in e76b07157b00 81446bd6b0cd f9d12e5d7c37; do for t in tripinfo edgedata gate_queue stats; do aws s3api list-object-versions --bucket $B --prefix "results/$t/study_id=golden-m4-redrive/$v.parquet" --query 'Versions[].[LastModified,ETag]' --output text | sed "s|^|$v $t |"; done; done
sim --stage dev study rerun-failed golden-m4-redrive
e76b07157b00 tripinfo 2026-12-09T10:05:05+00:00 "3f24316bfae0132c1c5a3385c63b6cdf"
e76b07157b00 tripinfo 2026-12-09T10:01:09+00:00 "3f24316bfae0132c1c5a3385c63b6cdf"
e76b07157b00 tripinfo 2026-12-09T09:58:11+00:00 "3f24316bfae0132c1c5a3385c63b6cdf"
e76b07157b00 edgedata 2026-12-09T10:05:05+00:00 "2ab12ca4819d7b6b093cbba77cd80f3a"
e76b07157b00 edgedata 2026-12-09T10:01:09+00:00 "2ab12ca4819d7b6b093cbba77cd80f3a"
e76b07157b00 edgedata 2026-12-09T09:58:11+00:00 "2ab12ca4819d7b6b093cbba77cd80f3a"
e76b07157b00 gate_queue 2026-12-09T10:05:05+00:00       "b6e07762be106769998437bde5f70513"
e76b07157b00 gate_queue 2026-12-09T10:01:09+00:00       "b6e07762be106769998437bde5f70513"
e76b07157b00 gate_queue 2026-12-09T09:58:11+00:00       "b6e07762be106769998437bde5f70513"
e76b07157b00 stats 2026-12-09T10:05:05+00:00    "5aed85ce9563594313a67317ab8082ca"
e76b07157b00 stats 2026-12-09T10:01:09+00:00    "5aed85ce9563594313a67317ab8082ca"
e76b07157b00 stats 2026-12-09T09:58:11+00:00    "5aed85ce9563594313a67317ab8082ca"
81446bd6b0cd tripinfo 2026-12-09T10:05:08+00:00 "90121fa8d96e6fa39cb10fc17ed9ffb9"
81446bd6b0cd tripinfo 2026-12-09T10:01:10+00:00 "90121fa8d96e6fa39cb10fc17ed9ffb9"
81446bd6b0cd tripinfo 2026-12-09T09:58:14+00:00 "90121fa8d96e6fa39cb10fc17ed9ffb9"
81446bd6b0cd edgedata 2026-12-09T10:05:08+00:00 "47a63fbfc15f46b97fbd0793b3d50e1d"
81446bd6b0cd edgedata 2026-12-09T10:01:10+00:00 "47a63fbfc15f46b97fbd0793b3d50e1d"
81446bd6b0cd edgedata 2026-12-09T09:58:14+00:00 "47a63fbfc15f46b97fbd0793b3d50e1d"
81446bd6b0cd gate_queue 2026-12-09T10:05:08+00:00       "91294c53375c6bc7ef8726a62ba49989"
81446bd6b0cd gate_queue 2026-12-09T10:01:10+00:00       "91294c53375c6bc7ef8726a62ba49989"
81446bd6b0cd gate_queue 2026-12-09T09:58:14+00:00       "91294c53375c6bc7ef8726a62ba49989"
81446bd6b0cd stats 2026-12-09T10:05:08+00:00    "aebcfcff6d4d62f79543a4eb0bda0a3d"
81446bd6b0cd stats 2026-12-09T10:01:10+00:00    "aebcfcff6d4d62f79543a4eb0bda0a3d"
81446bd6b0cd stats 2026-12-09T09:58:15+00:00    "aebcfcff6d4d62f79543a4eb0bda0a3d"
f9d12e5d7c37 tripinfo 2026-12-09T09:58:08+00:00 "3042af8893950adc5d01a7fdc176c796"
f9d12e5d7c37 edgedata 2026-12-09T09:58:08+00:00 "81be2b63a54b17e424fb8133fc2e4e42"
f9d12e5d7c37 gate_queue 2026-12-09T09:58:08+00:00       "2e1d54f89a9d24846d586a97ddf403ca"
f9d12e5d7c37 stats 2026-12-09T09:58:08+00:00    "b3250d62c99dd031db60c4a2652aee55"
started arn:aws:states:ap-southeast-5:614817374855:execution:sumo-sim-dev-study-runner:golden-m4-redrive-a2: 3 variants without a run record (studies/golden-m4-redrive/variants-a2.jsonl)
sumo-deploy@ip-172-31-12-177:~/sumo-sim-kit$ sim --stage dev study publish golden-m4-redrive
sim: execution golden-m4-redrive-a2 of study golden-m4-redrive is still running: runs in flight have no record yet and would start twice. Wait for it to end.
sumo-deploy@ip-172-31-12-177:~/sumo-sim-kit$ sim --stage dev study status golden-m4-redrive
execution golden-m4-redrive: FAILED
  map run: total 6, succeeded 2, failed 1, aborted 3, running 0, pending 0
execution golden-m4-redrive-a2: RUNNING
  map run: total 3, succeeded 0, failed 0, aborted 0, running 3, pending 0
run records: 3
summary: none yet
sumo-deploy@ip-172-31-12-177:~/sumo-sim-kit$ sim --stage dev study status golden-m4-redrive
execution golden-m4-redrive: FAILED
  map run: total 6, succeeded 2, failed 1, aborted 3, running 0, pending 0
execution golden-m4-redrive-a2: FAILED
  map run: total 3, succeeded 0, failed 1, aborted 2, running 0, pending 0
run records: 3
summary: none yet
```

- **One ETag per table.** Each variant's table has one ETag across its three writes (09:58, 10:01 and 10:05). simkit writes each table with one `PutObject` (`S3Store`, `sim/simkit/store.py`), and the bucket uses SSE-S3, so each ETag is the MD5 of the object's bytes: every re-run wrote the same bytes (AGENTS §4). `f9d12e5d7c37` has a single version of each table.
- **`rerun-failed`** started `-a2` with the three variants that had no record, all closure-on. As before, the Map Run failed at the first failure (1 failed, 2 aborted), and `-a2` wrote no summary.
- **`publish` refused while `-a2` was running.**

The second `publish`, after `-a2` ended, was not pasted. Its result:

```
sumo-deploy@ip-172-31-12-177:~/sumo-sim-kit$ sim --stage dev study status golden-m4-redrive
aws s3 cp s3://$B/viewer-data/golden-m4-redrive/summary.json - | jq -c .counts
execution golden-m4-redrive: FAILED
  map run: total 6, succeeded 2, failed 1, aborted 3, running 0, pending 0
execution golden-m4-redrive-a2: FAILED
  map run: total 3, succeeded 0, failed 1, aborted 2, running 0, pending 0
execution golden-m4-redrive-a3: SUCCEEDED
run records: 3
summary: s3://sumo-sim-614817374855-ap-southeast-5/viewer-data/golden-m4-redrive/summary.json (valid 3, late 0)
{"planned":6,"completed":3,"valid":3,"invalid":0,"failed":3,"late":0}
```

`-a3`, publish-only, wrote `summary.json` for the whole study. Its failed count, 3, equals the variants with no record (D3, R7.6).

**Every attempt's time (OQ-11),** read after the checks from each child's history:

```
sumo-deploy@ip-172-31-12-177:~/sumo-sim-kit$ for x in golden-m4-redrive golden-m4-redrive-a2; do for mr in $(aws stepfunctions list-map-runs --execution-arn ${SM/stateMachine/execution}:$x --query 'mapRuns[].mapRunArn' --output text); do for c in $(aws stepfunctions list-executions --map-run-arn $mr --query 'executions[].executionArn' --output text); do v=$(aws stepfunctions describe-execution --execution-arn $c --query input --output text | jq -r .variant_id); aws stepfunctions get-execution-history --execution-arn $c --query "events[?type=='TaskScheduled' || type=='TaskFailed' || type=='TaskSucceeded' || type=='ExecutionRedriven' || type=='ExecutionAborted' || type=='ExecutionFailed'].[timestamp,type]" --output text | sed "s|^|$x $v |"; done; done; done
golden-m4-redrive f9d12e5d7c37 2026-12-09T09:57:26.049000+00:00 TaskScheduled
golden-m4-redrive f9d12e5d7c37 2026-12-09T09:58:31.818000+00:00 TaskSucceeded
golden-m4-redrive e76b07157b00 2026-12-09T09:57:26.034000+00:00 TaskScheduled
golden-m4-redrive e76b07157b00 2026-12-09T09:58:32.228000+00:00 ExecutionAborted
golden-m4-redrive e76b07157b00 2026-12-09T10:00:28.203000+00:00 ExecutionRedriven
golden-m4-redrive e76b07157b00 2026-12-09T10:00:28.214000+00:00 TaskScheduled
golden-m4-redrive e76b07157b00 2026-12-09T10:01:25.671000+00:00 ExecutionAborted
golden-m4-redrive e76b07157b00 2026-12-09T10:04:26.719000+00:00 ExecutionRedriven
golden-m4-redrive e76b07157b00 2026-12-09T10:04:26.737000+00:00 TaskScheduled
golden-m4-redrive e76b07157b00 2026-12-09T10:05:28.934000+00:00 TaskSucceeded
golden-m4-redrive f135d53b41b8 2026-12-09T09:57:26.019000+00:00 TaskScheduled
golden-m4-redrive f135d53b41b8 2026-12-09T09:58:32.232000+00:00 ExecutionAborted
golden-m4-redrive f135d53b41b8 2026-12-09T10:00:28.203000+00:00 ExecutionRedriven
golden-m4-redrive f135d53b41b8 2026-12-09T10:00:28.221000+00:00 TaskScheduled
golden-m4-redrive f135d53b41b8 2026-12-09T10:01:25.681000+00:00 ExecutionAborted
golden-m4-redrive f135d53b41b8 2026-12-09T10:04:26.742000+00:00 ExecutionRedriven
golden-m4-redrive f135d53b41b8 2026-12-09T10:04:26.757000+00:00 TaskScheduled
golden-m4-redrive f135d53b41b8 2026-12-09T10:05:31.279000+00:00 ExecutionAborted
golden-m4-redrive 81446bd6b0cd 2026-12-09T09:57:26.012000+00:00 TaskScheduled
golden-m4-redrive 81446bd6b0cd 2026-12-09T09:58:32.226000+00:00 ExecutionAborted
golden-m4-redrive 81446bd6b0cd 2026-12-09T10:00:28.205000+00:00 ExecutionRedriven
golden-m4-redrive 81446bd6b0cd 2026-12-09T10:00:28.218000+00:00 TaskScheduled
golden-m4-redrive 81446bd6b0cd 2026-12-09T10:01:25.668000+00:00 ExecutionAborted
golden-m4-redrive 81446bd6b0cd 2026-12-09T10:04:26.712000+00:00 ExecutionRedriven
golden-m4-redrive 81446bd6b0cd 2026-12-09T10:04:26.726000+00:00 TaskScheduled
golden-m4-redrive 81446bd6b0cd 2026-12-09T10:05:31.274000+00:00 ExecutionAborted
golden-m4-redrive 138081d54ad0 2026-12-09T09:57:26.012000+00:00 TaskScheduled
golden-m4-redrive 138081d54ad0 2026-12-09T09:58:32.219000+00:00 ExecutionAborted
golden-m4-redrive 138081d54ad0 2026-12-09T10:00:28.205000+00:00 ExecutionRedriven
golden-m4-redrive 138081d54ad0 2026-12-09T10:00:28.220000+00:00 TaskScheduled
golden-m4-redrive 138081d54ad0 2026-12-09T10:01:25.073000+00:00 TaskFailed
golden-m4-redrive 138081d54ad0 2026-12-09T10:01:25.104000+00:00 ExecutionFailed
golden-m4-redrive 138081d54ad0 2026-12-09T10:04:26.708000+00:00 ExecutionRedriven
golden-m4-redrive 138081d54ad0 2026-12-09T10:04:26.726000+00:00 TaskScheduled
golden-m4-redrive 138081d54ad0 2026-12-09T10:05:30.663000+00:00 TaskFailed
golden-m4-redrive 138081d54ad0 2026-12-09T10:05:30.702000+00:00 ExecutionFailed
golden-m4-redrive b2ad0a0f2c40 2026-12-09T09:57:26.012000+00:00 TaskScheduled
golden-m4-redrive b2ad0a0f2c40 2026-12-09T09:58:31.794000+00:00 TaskFailed
golden-m4-redrive b2ad0a0f2c40 2026-12-09T09:58:31.830000+00:00 ExecutionFailed
golden-m4-redrive b2ad0a0f2c40 2026-12-09T10:00:28.205000+00:00 ExecutionRedriven
golden-m4-redrive b2ad0a0f2c40 2026-12-09T10:00:28.216000+00:00 TaskScheduled
golden-m4-redrive b2ad0a0f2c40 2026-12-09T10:01:25.667000+00:00 ExecutionAborted
golden-m4-redrive b2ad0a0f2c40 2026-12-09T10:04:26.717000+00:00 ExecutionRedriven
golden-m4-redrive b2ad0a0f2c40 2026-12-09T10:04:26.730000+00:00 TaskScheduled
golden-m4-redrive b2ad0a0f2c40 2026-12-09T10:05:31.280000+00:00 ExecutionAborted
golden-m4-redrive-a2 138081d54ad0 2026-12-09T10:09:39.117000+00:00      TaskScheduled
golden-m4-redrive-a2 138081d54ad0 2026-12-09T10:10:39.911000+00:00      TaskFailed
golden-m4-redrive-a2 138081d54ad0 2026-12-09T10:10:39.952000+00:00      ExecutionFailed
golden-m4-redrive-a2 b2ad0a0f2c40 2026-12-09T10:09:39.117000+00:00      TaskScheduled
golden-m4-redrive-a2 b2ad0a0f2c40 2026-12-09T10:10:41.050000+00:00      ExecutionAborted
golden-m4-redrive-a2 f135d53b41b8 2026-12-09T10:09:39.118000+00:00      TaskScheduled
golden-m4-redrive-a2 f135d53b41b8 2026-12-09T10:10:41.049000+00:00      ExecutionAborted
```

The four failed attempts, timed from `TaskScheduled` to `TaskFailed`:

| Execution | Variant | Attempt | Time |
| --- | --- | --- | --- |
| `golden-m4-redrive` | `b2ad0a0f2c40` | first run | 65.8 s |
| `golden-m4-redrive` | `138081d54ad0` | first redrive | 56.9 s |
| `golden-m4-redrive` | `138081d54ad0` | second redrive | 63.9 s |
| `golden-m4-redrive-a2` | `138081d54ad0` | `rerun-failed` | 60.8 s |

A failed attempt costs about a minute, about as long as a successful one: 65.8 s for `f9d12e5d7c37` and 62.2 s for `e76b07157b00`'s last attempt. Most of that minute is Fargate's start and stop, not the run. Every other attempt was aborted by its Map Run.

**The failure emails:** see "The alert emails", below.

### Step 7: zero-valid alarm, `golden-m4-overload`, and the late-runs alarm

The start was not pasted. The status is in step 5's block: SUCCEEDED, 3 runs completed, `valid 0`. All three runs are invalid, as in M2's evidence for this world, so `study.completed` went out with `valid_runs: 0`.

The late-runs alarm. The design names the EventBridge console's "Send events"; `aws events put-events` sends the same event:

```
sumo-deploy@ip-172-31-12-177:~/sumo-sim-kit$ aws events put-events --entries '[{"Source":"sumo-sim.dev","DetailType":"study.completed","EventBusName":"default","Detail":"{\"study_id\":\"golden-m4\",\"execution\":\"golden-m4\",\"status\":\"completed\",\"valid_runs\":3,\"invalid_runs\":0,\"failed_runs\":0,\"late_runs\":1}"}]'
{
    "FailedEntryCount": 0,
    "Entries": [
        {
            "EventId": "5781ac18-f3ce-9981-d94b-502c3dd0834f"
        }
    ]
}
```

EventBridge accepted the event. The zero-valid and late-runs emails: see "The alert emails", below.

### Step 8: Spot

Not run on 9 Dec: `fargateSpot` was `false` in `infra/config/dev.json`. It ran on 10 Dec: see "Step 8: Spot", below.

### OQ-13, second point: registering a study's partitions again

No step above registered one study twice. The redrive and `-a2` both failed at the Map, before `RegisterPartitions`, and `-a3` was `golden-m4-redrive`'s first registration. So after the checks Ahmad published `golden-m4` again, which registers its six partitions a second time:

```
sumo-deploy@ip-172-31-12-177:~/sumo-sim-kit$ sim --stage dev study publish golden-m4
started arn:aws:states:ap-southeast-5:614817374855:execution:sumo-sim-dev-study-runner:golden-m4-a2: audit, partitions, KPI query and summary for the whole study
sumo-deploy@ip-172-31-12-177:~/sumo-sim-kit$ sim --stage dev study status golden-m4
execution golden-m4: SUCCEEDED
  map run: total 3, succeeded 3, failed 0, aborted 0, running 0, pending 0
execution golden-m4-a2: RUNNING
run records: 3
summary: s3://sumo-sim-614817374855-ap-southeast-5/viewer-data/golden-m4/summary.json (valid 3, late 0)
sumo-deploy@ip-172-31-12-177:~/sumo-sim-kit$ sim --stage dev study status golden-m4
execution golden-m4: SUCCEEDED
  map run: total 3, succeeded 3, failed 0, aborted 0, running 0, pending 0
execution golden-m4-a2: SUCCEEDED
run records: 3
summary: s3://sumo-sim-614817374855-ap-southeast-5/viewer-data/golden-m4/summary.json (valid 3, late 0)
sumo-deploy@ip-172-31-12-177:~/sumo-sim-kit$ sim --stage dev study status golden-m4
for x in golden-m4 golden-m4-a2; do echo "$x $(aws stepfunctions get-execution-history --execution-arn ${SM/stateMachine/execution}:$x --query "events[?type=='TaskSucceeded'].taskSucceededEventDetails | [?contains(resource, 'CreatePartition')].output" --output text | jq -c '[.Errors[].ErrorDetail.ErrorCode]' | tr '\n' ' ')"; done
execution golden-m4: SUCCEEDED
  map run: total 3, succeeded 3, failed 0, aborted 0, running 0, pending 0
execution golden-m4-a2: SUCCEEDED
run records: 3
summary: s3://sumo-sim-614817374855-ap-southeast-5/viewer-data/golden-m4/summary.json (valid 3, late 0)
golden-m4 [] [] [] [] [] []
golden-m4-a2 ["AlreadyExistsException"] ["AlreadyExistsException"] ["AlreadyExistsException"] ["AlreadyExistsException"] ["AlreadyExistsException"] ["AlreadyExistsException"]
```

- **The first registration** (`golden-m4`) returned no errors for any of the six tables.
- **The second** (`golden-m4-a2`) returned one `AlreadyExistsException` per table. `batchCreatePartition` reports it in its `Errors` list, not as a task failure. `PartitionErrors?` accepted it, and the execution succeeded with the same summary counts.
- **OQ-13's second point is confirmed,** with no fallback needed.

## Post-merge fix: `botocore[crt]` for `aws login` (9 Dec 2026)

Docs/50, post-merge finding 1:
- **The cause.** botocore's login credential provider raises `MissingDependencyException` when `botocore.compat.EC` is None. `EC` is set only when awscrt 0.28.4 or later imports and `BOTO_DISABLE_CRT` is not `true`. The CLI did not install awscrt.
- **The fix.** `cli/pyproject.toml` pins `botocore[crt]==1.44.21`, the version the agent host resolved for `boto3==1.44.18`, and `cli/tests/test_credentials.py` asserts `EC is not None`.

Every block ran on Ahmad's laptop (Windows 11, Git Bash), in a new Python 3.12 venv under the session's scratch folder, with `pip install -e "sim[dev]" -e "cli[dev]"`. No AWS call ran.

**Before the pin** (the test added, `cli/pyproject.toml` as on `main`):

```
$ python -m pip list | grep -iE "^(boto3|botocore|awscrt) "
boto3             1.44.18
botocore          1.44.21
$ python -m pytest cli -q
================================== FAILURES ===================================
___________________ test_aws_login_credentials_have_the_crt ___________________

    def test_aws_login_credentials_have_the_crt():
>       assert EC is not None, (
            "botocore.compat.EC is None: install botocore[crt] (pinned in cli/pyproject.toml), "
            "or `sim` cannot read aws login credentials"
        )
E       AssertionError: botocore.compat.EC is None: install botocore[crt] (pinned in cli/pyproject.toml), or `sim` cannot read aws login credentials
E       assert None is not None

cli\tests\test_credentials.py:12: AssertionError
=========================== short test summary info ===========================
FAILED cli\tests\test_credentials.py::test_aws_login_credentials_have_the_crt
1 failed, 44 passed in 1.92s
exit 1
```

**After the pin:**

```
$ python -m pip install -q -e "cli[dev]"

exit 0
$ python -m pip list | grep -iE "^(boto3|botocore|awscrt) "
awscrt            0.38.0
boto3             1.44.18
botocore          1.44.21
$ python -m pytest cli -q
.............................................                            [100%]
45 passed in 0.91s
exit 0
$ python -m pip check
No broken requirements found.
exit 0
```

**The pin resolves on Linux** (CI and the agent host) to the same versions the agent host used, with wheels only, and the new test passes lint:

```
$ python -m pip install --dry-run --ignore-installed --target <tmp> --platform manylinux2014_x86_64 --python-version 3.12 --only-binary=:all: ./cli | grep "Would install"
Would install PyYAML-6.0.4 annotated-types-0.8.0 awscrt-0.38.0 boto3-1.44.18 botocore-1.44.21 jmespath-1.1.0 pydantic-2.14.4 pydantic_core-2.50.5 python-dateutil-2.9.0.post0 s3transfer-0.19.3 six-1.17.0 sumo-sim-cli-0.1.0 typing-inspection-0.4.5 typing_extensions-4.16.0 urllib3-2.8.0
exit 0
$ ruff check cli/tests/test_credentials.py
All checks passed!
exit 0
```

## Step 8: Spot, `golden-m4-spot` (design §13, 10 Dec 2026)

PR #60 turned `fargateSpot` on in `dev`. `deploy-dev` run 48458245017 deployed it, and the Spot smoke task passed. Ahmad then ran this on the agent host as `sumo-deploy`, with his own sign-in. The block is his pasted output. The start's output was not pasted, nor was `XS`, the ARN of the execution `golden-m4-spot`.

```
sumo-deploy@ip-172-31-12-177:~/sumo-sim-kit$ sim --stage dev study status golden-m4-spot
execution golden-m4-spot: FAILED
  map run: total 6, succeeded 3, failed 1, aborted 2, running 0, pending 0
run records: 3
summary: none yet
sumo-deploy@ip-172-31-12-177:~/sumo-sim-kit$ hist() { jq -r --arg v "$1" '.events[] | if .stateEnteredEventDetails then [$v, .timestamp, "entered", .stateEnteredEventDetails.name] elif (.type == "TaskSucceeded" or .type == "TaskFailed") then ((.taskSucceededEventDetails.output // .taskFailedEventDetails.cause) | (. as $r | try fromjson catch {StopCode: $r})) as $t | [$v, .timestamp, .type, $t.CapacityProviderName, $t.StopCode, "exit \($t.Containers[0].ExitCode)"] elif (.type == "ExecutionAborted" or .type == "ExecutionFailed" or .type == "ExecutionSucceeded") then [$v, .timestamp, .type] else empty end | @tsv'; }
MS=$(aws stepfunctions list-map-runs --execution-arn $XS --query 'mapRuns[0].mapRunArn' --output text)
for c in $(aws stepfunctions list-executions --map-run-arn $MS --query 'executions[].executionArn' --output text); do v=$(aws stepfunctions describe-execution --execution-arn $c --query input --output text | jq -r .variant_id); aws stepfunctions get-execution-history --execution-arn $c --output json | hist $v; done
f9d12e5d7c37    2026-12-10T02:53:27.574000+00:00        entered SpotOrOnDemand
f9d12e5d7c37    2026-12-10T02:53:27.574000+00:00        entered RunOnSpot
f9d12e5d7c37    2026-12-10T02:54:26.936000+00:00        TaskSucceeded   FARGATE_SPOT    EssentialContainerExited        exit 0
f9d12e5d7c37    2026-12-10T02:54:26.945000+00:00        entered Done
f9d12e5d7c37    2026-12-10T02:54:26.974000+00:00        ExecutionSucceeded
f135d53b41b8    2026-12-10T02:53:27.570000+00:00        entered SpotOrOnDemand
f135d53b41b8    2026-12-10T02:53:27.570000+00:00        entered RunOnSpot
f135d53b41b8    2026-12-10T02:54:26.044000+00:00        TaskFailed      FARGATE_SPOT    EssentialContainerExited        exit 2
f135d53b41b8    2026-12-10T02:54:26.056000+00:00        entered AfterSpotFailure
f135d53b41b8    2026-12-10T02:54:26.056000+00:00        entered RunOnDemand
f135d53b41b8    2026-12-10T02:55:33.237000+00:00        TaskFailed      FARGATE EssentialContainerExited        exit 2
f135d53b41b8    2026-12-10T02:55:33.280000+00:00        ExecutionFailed
81446bd6b0cd    2026-12-10T02:53:27.568000+00:00        entered SpotOrOnDemand
81446bd6b0cd    2026-12-10T02:53:27.568000+00:00        entered RunOnSpot
81446bd6b0cd    2026-12-10T02:54:29.557000+00:00        TaskSucceeded   FARGATE_SPOT    EssentialContainerExited        exit 0
81446bd6b0cd    2026-12-10T02:54:29.566000+00:00        entered Done
81446bd6b0cd    2026-12-10T02:54:29.596000+00:00        ExecutionSucceeded
b2ad0a0f2c40    2026-12-10T02:53:27.560000+00:00        entered SpotOrOnDemand
b2ad0a0f2c40    2026-12-10T02:53:27.560000+00:00        entered RunOnSpot
b2ad0a0f2c40    2026-12-10T02:54:31.057000+00:00        TaskFailed      FARGATE_SPOT    EssentialContainerExited        exit 2
b2ad0a0f2c40    2026-12-10T02:54:31.067000+00:00        entered AfterSpotFailure
b2ad0a0f2c40    2026-12-10T02:54:31.067000+00:00        entered RunOnDemand
b2ad0a0f2c40    2026-12-10T02:55:33.660000+00:00        ExecutionAborted
e76b07157b00    2026-12-10T02:53:27.560000+00:00        entered SpotOrOnDemand
e76b07157b00    2026-12-10T02:53:27.560000+00:00        entered RunOnSpot
e76b07157b00    2026-12-10T02:54:21.124000+00:00        TaskSucceeded   FARGATE_SPOT    EssentialContainerExited        exit 0
e76b07157b00    2026-12-10T02:54:21.134000+00:00        entered Done
e76b07157b00    2026-12-10T02:54:21.169000+00:00        ExecutionSucceeded
138081d54ad0    2026-12-10T02:53:27.562000+00:00        entered SpotOrOnDemand
138081d54ad0    2026-12-10T02:53:27.562000+00:00        entered RunOnSpot
138081d54ad0    2026-12-10T02:54:25.947000+00:00        TaskFailed      FARGATE_SPOT    EssentialContainerExited        exit 2
138081d54ad0    2026-12-10T02:54:25.959000+00:00        entered AfterSpotFailure
138081d54ad0    2026-12-10T02:54:25.959000+00:00        entered RunOnDemand
138081d54ad0    2026-12-10T02:55:33.661000+00:00        ExecutionAborted
```

The variant ids are `golden-m4-redrive`'s, because it is the same spec under another study id. There, `f9d12e5d7c37`, `e76b07157b00` and `81446bd6b0cd` are the closure-off runs, and the other three are closure-on.

- **Every child tried Spot first.** `SpotOrOnDemand` went to `RunOnSpot` in all six.
- **The three closure-off runs succeeded on `FARGATE_SPOT`,** in 53.6 to 62.0 s each. They are the first study runs to complete on Spot.
- **The three closure-on runs went `RunOnSpot` → `AfterSpotFailure` → `RunOnDemand`, with no wait (P12).** Each exited 2 on `FARGATE_SPOT` after 58.4 to 63.5 s. None entered `WaitBeforeSpot`, because the stop code was `EssentialContainerExited`, not `SpotInterruption`.
- **The Map Run failed at the first child to fail.** `f135d53b41b8` exited 2 again on `FARGATE`, after another 67.2 s. The other two were aborted during their on-demand attempts. The counts are 3 succeeded, 1 failed, 2 aborted.
- **The Spot states' JSONata ran in AWS for the first time:** the `Catch` output on `RunOnSpot` and the condition in `AfterSpotFailure`.
- **Not exercised:** `WaitBeforeSpot` and the Spot retries. They need a real interruption, which cannot be forced (design §13 step 8).
- **The failure email:** see the next section.

## The alert emails (steps 1, 6, 7 and 8; 10 Dec 2026)

On 10 Dec 2026, after `golden-m4-spot`, Ahmad was asked in chat whether any of the AWS alert emails had reached the budget address. He answered: "Yes, they arrived". The question had listed these alerts:
- the failure alerts for `golden-m4-redrive` and `golden-m4-spot`;
- the zero-valid alert for `golden-m4-overload`;
- the late-runs alert from the test event.

This is his report, not command output. He then sent a screenshot of one of them, the failure alert for `golden-m4-spot`:

```
AWS Notification Message
From: sumo-sim dev alerts <no-reply@sns.amazonaws.com>
Thu 2026-12-10 10:55 AM

"sumo-sim dev: study execution golden-m4-spot ended FAILED. Look at it in the Step Functions console, then redrive it, or run sim study rerun-failed or sim study publish."
```

The block is typed from the screenshot. It leaves out the recipient and the standard footer, whose unsubscribe link would let anyone switch the alerts off.

- **The failure alarm works from end to end.** The first child failed at 02:55:33 UTC, which is 10:55:33 in Malaysia, and the email is stamped 10:55. It names the execution and the commands to use next.
- **The SNS subscription is confirmed,** because SNS sends no alerts to an unconfirmed email address.
- **The zero-valid, late-runs and `golden-m4-redrive` alerts** rest on Ahmad's answer alone. Their text was not recorded.

## Post-merge fix: retry ECS throttling at RunTask (11 Dec 2026)

Docs/50, same heading. Every block below ran on Ahmad's laptop on branch `fix/m4-ecs-throttling-retry`, with no AWS call, except the scan, which Ahmad ran on the agent host.

**The scan for throttling in `golden-m5b-seeds10`** (agent host, `sumo-deploy`, his own sign-in). It was given to Ahmad as:

```
cd ~/sumo-sim-kit && export AWS_REGION=ap-southeast-5
X=arn:aws:states:ap-southeast-5:614817374855:execution:sumo-sim-dev-study-runner:golden-m5b-seeds10
scan() { jq -r '.events[] | if .type == "TaskFailed" then "TaskFailed\t\(.taskFailedEventDetails.error)\t\((.taskFailedEventDetails.cause // "")[0:150])" elif (.stateEnteredEventDetails.name // "") == "RunOnDemand" then "entered\tRunOnDemand" else empty end' | sed -E 's/Request ID: [^;)]*//g; s/(arn:aws:ecs:[^"]*task\/[^/"]*\/)[0-9a-f]{32}/\1<id>/g'; }
for mr in $(aws stepfunctions list-map-runs --execution-arn $X --query 'mapRuns[].mapRunArn' --output text); do for c in $(aws stepfunctions list-executions --map-run-arn $mr --query 'executions[].executionArn' --output text); do aws stepfunctions get-execution-history --execution-arn $c --output json | scan; done; done | sort | uniq -c | sort -rn
```

Ahmad reported "No output". His terminal output was not pasted. Docs/50 explains why this settles nothing.

**The new test fails before the fix** (the test added, the template as on `main`). The script:

```
#!/usr/bin/env bash
# Run one jest file of infra/ in WSL Ubuntu 22.04 with Node 24 from nvm (Docker Desktop is down on this laptop).
# Step 1 copies the repository and runs npm ci with network; step 2 runs jest with no network (unshare -rn),
# an empty HOME and a clean environment, so no AWS credentials and no route to AWS exist.
set -euo pipefail
src="$1"; shift
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
export NVM_DIR="$HOME/.nvm"
. "$NVM_DIR/nvm.sh" >/dev/null
nvm use 24 >/dev/null
nodebin="$(dirname "$(command -v node)")"
(cd "$src" && tar --exclude=./.git --exclude=./.claude --exclude=./infra/node_modules --exclude=./infra/cdk.out -cf - .) | (cd "$work" && tar -xf -)
mkdir "$work/home"
cd "$work/infra"
env -i HOME="$work/home" PATH="$nodebin:/usr/bin:/bin" npm ci --no-audit --no-fund >/dev/null 2>&1
echo "\$ npx jest $*"
set +e
unshare -rn env -i HOME="$work/home" PATH="$nodebin:/usr/bin:/bin" CI=true NO_COLOR=1 npx jest "$@" 2>&1
code=$?
echo "exit $code"
```

```
$ MSYS_NO_PATHCONV=1 wsl.exe -d Ubuntu-22.04 -- bash <the script> /mnt/f/Testing-construction/sumo-sim-kit test/asl.test.ts
$ npx jest test/asl.test.ts
FAIL test/asl.test.ts
  the study-runner template
    ✓ every placeholder has a test value, and the substituted file parses with QueryLanguage JSONata (2 ms)
    ✓ AGENTS §7: every Task has TimeoutSeconds and a full-jitter Retry; every Map has MaxConcurrency (2 ms)
    ✓ the Distributed Map: tolerated failures, results to S3, STANDARD children, no Retry (R5.1)
    ✓ only two states have a Catch: the Spot task (States.ALL) and batchCreatePartition (AlreadyExists only) (1 ms)
    ✓ Mode: seven BadInput rules first, then publish to Audit, a variants_key to RunVariants, else Expand (D8, R7.7)
    ✓ no top-level state after Mode reads $states.input.study_id (1 ms)
    ✓ Refused? sends $audit.refused to AnnounceRefused and then a Fail; anything else to RegisterPartitions (1 ms)
    ✓ both Announce states write the counts the alert rules read (R6.6) (1 ms)
    ✓ KpiQuery binds ${KpiParameterCount} copies of the quoted study id, in the database context (R6.8)
    ✓ both RunTask states propagate tags, pass only the two ids, and never retry States.TaskFailed (1 ms)
    ✕ both RunTask states retry the RunTask call errors, ECS throttling included (R8.2; design §6) (2 ms)
    ✓ the only way back to Spot tests spot_interrupted and spot_attempt, through WaitBeforeSpot (P12)
    ✓ the child holds no variable, so a redrive has nothing to restore beyond state data (1 ms)
    ✓ the file holds no account id, Region or account-bearing ARN

  ● the study-runner template › both RunTask states retry the RunTask call errors, ECS throttling included (R8.2; design §6)

    expect(received).toEqual(expected) // deep equality

    - Expected  - 1
    + Received  + 0

      Array [
        "AmazonECS.Unknown",
        "ECS.AmazonECSException",
        "ECS.ServerException",
    -   "ECS.ThrottlingException",
      ]

      126 |     for (const name of ['RunOnSpot', 'RunOnDemand']) {
      127 |       expect(child[name].Retry).toHaveLength(1);
    > 128 |       expect(child[name].Retry[0].ErrorEquals).toEqual(
          |                                                ^
      129 |         ['AmazonECS.Unknown', 'ECS.AmazonECSException', 'ECS.ServerException', 'ECS.ThrottlingException']);
      130 |     }
      131 |   });

      at Object.<anonymous> (test/asl.test.ts:128:48)

Test Suites: 1 failed, 1 total
Tests:       1 failed, 13 passed, 14 total
Snapshots:   0 total
Time:        0.471 s
Ran all test suites matching test/asl.test.ts.
exit 1
```

**The fix:**

```
$ git diff -- workflows/study-runner.asl.json
diff --git a/workflows/study-runner.asl.json b/workflows/study-runner.asl.json
index 9e74bef..667b562 100644
--- a/workflows/study-runner.asl.json
+++ b/workflows/study-runner.asl.json
@@ -169,7 +169,8 @@
                 "ErrorEquals": [
                   "AmazonECS.Unknown",
                   "ECS.AmazonECSException",
-                  "ECS.ServerException"
+                  "ECS.ServerException",
+                  "ECS.ThrottlingException"
                 ],
                 "IntervalSeconds": 5,
                 "MaxAttempts": 6,
@@ -251,7 +252,8 @@
                 "ErrorEquals": [
                   "AmazonECS.Unknown",
                   "ECS.AmazonECSException",
-                  "ECS.ServerException"
+                  "ECS.ServerException",
+                  "ECS.ThrottlingException"
                 ],
                 "IntervalSeconds": 5,
                 "MaxAttempts": 6,
```

**After the fix:** every infra test, `cdk synth`, and a second synth with `main`'s template, to compare. The script:

```
#!/usr/bin/env bash
# infra/scripts/ci-local.sh's steps without Docker (Docker Desktop is down on this laptop), in WSL Ubuntu 22.04 with
# Node 24 from nvm, plus a second synth with main's study-runner template, to show what the change does to the
# templates. Step 2 has no network (unshare -rn), an empty HOME and a clean environment: no AWS credentials.
set -euo pipefail
src="$1"; mainasl="$2"
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
export NVM_DIR="$HOME/.nvm"
. "$NVM_DIR/nvm.sh" >/dev/null
nvm use 24 >/dev/null
nodebin="$(dirname "$(command -v node)")"
echo "== step 1: copy the repository and npm ci (network; no AWS variables, empty HOME)"
(cd "$src" && tar --exclude=./.git --exclude=./.claude --exclude=./infra/node_modules --exclude=./infra/cdk.out -cf - .) | (cd "$work" && tar -xf -)
cp "$mainasl" "$work/main.asl.json"
mkdir "$work/home"
cd "$work/infra"
env -i HOME="$work/home" PATH="$nodebin:/usr/bin:/bin" npm ci --no-audit --no-fund 2>&1 | tail -3
echo "== step 2: no network (unshare -rn), empty HOME, clean environment"
unshare -rn env -i HOME="$work/home" PATH="$nodebin:/usr/bin:/bin" CDK_DISABLE_CLI_TELEMETRY=true NO_COLOR=1 sh -exc '
  node --version
  env | grep -c "^AWS_" || true
  npm test
  npx cdk synth --quiet -c stage=dev
  node scripts/synth-summary.js cdk.out
  cp ../main.asl.json ../workflows/study-runner.asl.json
  npx cdk synth --quiet -c stage=dev -o cdk.off
  for t in cdk.off/*.template.json; do n=$(basename $t); cmp -s $t cdk.out/$n && echo "same: $n" || { echo "differs: $n"; diff $t cdk.out/$n || true; }; done'
echo "exit $?"
```

```
$ MSYS_NO_PATHCONV=1 wsl.exe -d Ubuntu-22.04 -- bash <the script> /mnt/f/Testing-construction/sumo-sim-kit <main's study-runner.asl.json>
== step 1: copy the repository and npm ci (network; no AWS variables, empty HOME)
npm notice Changelog: https://github.com/npm/cli/releases/tag/v12.2.3
npm notice To update run: npm install -g npm@12.2.3
npm notice
== step 2: no network (unshare -rn), empty HOME, clean environment
+ node --version
v24.22.2
+ env
+ grep -c ^AWS_
0
+ true
+ npm test

> sumo-sim-infra@0.1.0 test
> jest
[316 lines left out: each test file and test name, all passing, and the tests' console output]
Test Suites: 14 passed, 14 total
Tests:       242 passed, 242 total
Snapshots:   0 total
Time:        22.523 s
Ran all test suites.
+ npx cdk synth --quiet -c stage=dev
WARNING No cross-stack-reference strength configured, defaulting to "strong". We recommend you set feature flag "@aws-cdk/core:defaultCrossStackReferences" to "both", then deploy everywhere, then set it to "weak". Alternatively, set it to "strong" explicitly to lock in the current producer-protecting behavior. (See: https://github.com/aws/aws-cdk/blob/main/packages/aws-cdk-lib/README.md#reference-strength) (Construct Annotations)
   Compute
   Acknowledge with 'Annotation::@aws-cdk/core:crossStackReferencesDefaultStrong'
Successfully synthesized to /tmp/tmp.9xvwn3CSRS/infra/cdk.out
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
+ cp ../main.asl.json ../workflows/study-runner.asl.json
+ npx cdk synth --quiet -c stage=dev -o cdk.off
WARNING No cross-stack-reference strength configured, defaulting to "strong". We recommend you set feature flag "@aws-cdk/core:defaultCrossStackReferences" to "both", then deploy everywhere, then set it to "weak". Alternatively, set it to "strong" explicitly to lock in the current producer-protecting behavior. (See: https://github.com/aws/aws-cdk/blob/main/packages/aws-cdk-lib/README.md#reference-strength) (Construct Annotations)
   Compute
   Acknowledge with 'Annotation::@aws-cdk/core:crossStackReferencesDefaultStrong'
Successfully synthesized to /tmp/tmp.9xvwn3CSRS/infra/cdk.off
Supply a stack id (Network, Data, Compute, Capacity, Workflow, Cost) to display its template.
86 feature flags are not configured. Run 'cdk flags --unstable=flags' to learn more.
+ basename cdk.off/Capacity.template.json
+ n=Capacity.template.json
+ cmp -s cdk.off/Capacity.template.json cdk.out/Capacity.template.json
same: Capacity.template.json
+ echo same: Capacity.template.json
+ basename cdk.off/Compute.template.json
+ n=Compute.template.json
+ cmp -s cdk.off/Compute.template.json cdk.out/Compute.template.json
same: Compute.template.json
+ echo same: Compute.template.json
+ basename cdk.off/Cost.template.json
+ n=Cost.template.json
+ cmp -s cdk.off/Cost.template.json cdk.out/Cost.template.json
same: Cost.template.json
+ echo same: Cost.template.json
+ basename cdk.off/Data.template.json
+ n=Data.template.json
+ cmp -s cdk.off/Data.template.json cdk.out/Data.template.json
same: Data.template.json
+ echo same: Data.template.json
+ basename cdk.off/Network.template.json
+ n=Network.template.json
+ cmp -s cdk.off/Network.template.json cdk.out/Network.template.json
same: Network.template.json
+ echo same: Network.template.json
+ basename cdk.off/Workflow.template.json
+ n=Workflow.template.json
+ cmp -s cdk.off/Workflow.template.json cdk.out/Workflow.template.json
differs: Workflow.template.json
+ echo differs: Workflow.template.json
+ diff cdk.off/Workflow.template.json cdk.out/Workflow.template.json
992c992
<      "Key": "42e09b4e48a8e3e7570118d6a2c3378287031e042da0b95f93582b2b723998a3.json"
---
>      "Key": "2cb9ca6c7ebc1f4abac1a33d3a69a56cfa1c63762abf0d8bdde810c7c7d6d63b.json"
+ true
exit 0
```

Only `Workflow` differs: the state machine's definition is a CDK asset, so its S3 key changes with the template. The template's own change is the `git diff` above.
