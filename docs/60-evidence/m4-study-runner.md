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
