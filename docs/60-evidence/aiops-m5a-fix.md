# aiops-m5a-fix: evidence (stage 60)

`ops/aiops/evidence.sh` ran every command below and wrote its entry. Do not edit an entry: `jobs.sh commit` compares each one with its record.

- **Exit code:** the command's own. A pipeline's is that of the last part that failed.
- **Code:** a fingerprint of every file outside `docs/` and `kiro-runs/`, with uncommitted changes. Two entries with the same one ran on the same code.
- **Image:** the ID that a `simkit` tag in the command had after the run, since the fingerprint does not cover images. `built` means that the command built it.
- **Output:** whole up to 20 lines, else the last 20 (60 after a failure). Colour codes and blanks at line ends are left out, and a line over 400 characters is cut. The SHA-256 is of the full log, kept on the host that ran it.

Ticket #65, S1: the code and the tests at the head, before any edit.

<!-- evidence E1 -->
**E1: exit 0** · 2026-12-30 01:14:54 UTC · 34 s · commit `1635e80dd384` · code `c21012c768da` · 274 lines, the last 20 shown · SHA-256 `26b159217f8400579b7c7f176439633295181cdd023e97521f90d01c398e46cb`

```
$ bash sim/tools/host_checks.sh sim/tests/unit/pop -vv
sim/tests/unit/pop/test_pop_upload.py::test_only_the_top_level_sha256_object_is_read PASSED [ 93%]
sim/tests/unit/pop/test_pop_upload.py::test_a_repinned_manifest_that_is_wrong_stops_before_any_aws_call[<lambda>-the manifest names another region] PASSED [ 93%]
sim/tests/unit/pop/test_pop_upload.py::test_a_repinned_manifest_that_is_wrong_stops_before_any_aws_call[<lambda>-the manifest names another version] PASSED [ 94%]
sim/tests/unit/pop/test_pop_upload.py::test_a_repinned_manifest_that_is_wrong_stops_before_any_aws_call[<lambda>-is not a plain relative path0] PASSED [ 94%]
sim/tests/unit/pop/test_pop_upload.py::test_a_repinned_manifest_that_is_wrong_stops_before_any_aws_call[<lambda>-is not a plain relative path1] PASSED [ 95%]
sim/tests/unit/pop/test_pop_upload.py::test_a_repinned_manifest_that_is_wrong_stops_before_any_aws_call[<lambda>-lists no files] PASSED [ 95%]
sim/tests/unit/pop/test_pop_upload.py::test_a_symlink_in_the_bundle_stops_before_any_aws_call PASSED [ 95%]
sim/tests/unit/pop/test_pop_upload.py::test_a_network_error_is_not_taken_as_absent PASSED [ 96%]
sim/tests/unit/pop/test_pop_upload.py::test_a_refused_conditional_put_stops_before_the_manifest PASSED [ 96%]
sim/tests/unit/pop/test_pop_upload.py::test_an_existing_version_stops_before_any_upload PASSED [ 96%]
sim/tests/unit/pop/test_pop_upload.py::test_a_403_is_not_taken_as_absent PASSED [ 97%]
sim/tests/unit/pop/test_pop_upload.py::test_header_says_agents_never_run_it PASSED [ 97%]
sim/tests/unit/pop/test_pop_upload.py::test_r1_an_exported_cdpath_cannot_swap_the_bundle PASSED [ 98%]
sim/tests/unit/pop/test_pop_upload.py::test_r2_a_symlinked_current_folder_cannot_swap_the_bundle PASSED [ 98%]
sim/tests/unit/pop/test_pop_upload.py::test_r3_a_dotdot_after_a_symlink_in_the_store_cannot_swap_the_bundle PASSED [ 98%]
sim/tests/unit/pop/test_pop_upload.py::test_the_skip_rule_compares_the_checked_bundles_bytes[bucket-holds-checked] PASSED [ 99%]
sim/tests/unit/pop/test_pop_upload.py::test_the_skip_rule_compares_the_checked_bundles_bytes[bucket-holds-decoy] PASSED [ 99%]
sim/tests/unit/pop/test_pop_upload.py::test_a_store_that_is_not_there_stops_even_when_started_inside_a_bundle PASSED [100%]

============================= 261 passed in 24.82s =============================
```
<!-- /evidence E1 -->

<!-- evidence E2 -->
**E2: exit 0** · 2026-12-30 01:15:58 UTC · 60 s · commit `1635e80dd384` · code `c21012c768da` · 20 lines · SHA-256 `68ff53e75f68f381434b0b6072b7bc97fbde60382399ff43e204052424690462`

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
1046 passed, 125 deselected in 51.23s
```
<!-- /evidence E2 -->

Ticket #65, S2: the code at the head against the tests as they end. A command that starts with cd /tmp/aiops-65-r1/before ran on that copy of the tree (the head's tracked files plus the two new test files), whatever its code fingerprint says.

<!-- evidence E3 -->
**E3: exit 0** · 2026-12-30 02:12:53 UTC · 0 s · commit `1635e80dd384` · code `4a6a4be768bb` · 6 lines · SHA-256 `2ac9609921fd020289f211039cfb390f27cd893f48af5c6e037cb8208790b398`

```
$ sha256sum /tmp/aiops-65-r1/before/sim/simkit/pop/config.py && git show HEAD:sim/simkit/pop/config.py | sha256sum && sha256sum sim/tests/unit/pop/test_pop_yaml_loader.py /tmp/aiops-65-r1/before/sim/tests/unit/pop/test_pop_yaml_loader.py sim/tests/unit/pop/test_pop_gate_numbers.py /tmp/aiops-65-r1/before/sim/tests/unit/pop/test_pop_gate_numbers.py
9a12ef74bc1cadd43a855dc7a3e31f705b91ed08fb760e07de7b4b1ffb508eac  /tmp/aiops-65-r1/before/sim/simkit/pop/config.py
9a12ef74bc1cadd43a855dc7a3e31f705b91ed08fb760e07de7b4b1ffb508eac  -
ab581ad2dddedfdbb7b81397e0c14d0e76b1f0fdad29f0565a30058c69306507  sim/tests/unit/pop/test_pop_yaml_loader.py
ab581ad2dddedfdbb7b81397e0c14d0e76b1f0fdad29f0565a30058c69306507  /tmp/aiops-65-r1/before/sim/tests/unit/pop/test_pop_yaml_loader.py
cee5c8c1381ef6d80596e27faf62d789265d65eb2a2edd112948a3e028ad184c  sim/tests/unit/pop/test_pop_gate_numbers.py
cee5c8c1381ef6d80596e27faf62d789265d65eb2a2edd112948a3e028ad184c  /tmp/aiops-65-r1/before/sim/tests/unit/pop/test_pop_gate_numbers.py
```
<!-- /evidence E3 -->

<!-- evidence E4 -->
**E4: exit 1** · 2026-12-30 02:13:00 UTC · 0 s · commit `1635e80dd384` · code `4a6a4be768bb` · 1 line · SHA-256 `fb1965a652223867026f30a2525e539325ad2a8171e3a68b4f7a7749d8a78193`

```
$ diff -rq --exclude=__pycache__ --exclude=.pytest_cache --exclude=.ruff_cache --exclude=simkit.egg-info sim /tmp/aiops-65-r1/before/sim
Files sim/simkit/pop/config.py and /tmp/aiops-65-r1/before/sim/simkit/pop/config.py differ
```
<!-- /evidence E4 -->

<!-- evidence E5 -->
**E5: exit 1** · 2026-12-30 02:13:11 UTC · 41 s · commit `1635e80dd384` · code `4a6a4be768bb` · 1807 lines, the last 60 shown · SHA-256 `2d3a85ef36ab8cc4459cf568249aadc059f709b8ef853306bcf7e6ebe1f88a8c`

```
$ cd /tmp/aiops-65-r1/before && bash sim/tools/host_checks.sh sim/tests/unit/pop -vv

sim/tests/unit/pop/test_pop_yaml_loader.py:293:
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

r = CompletedProcess(args=['/usr/local/bin/python3.12', '-m', 'simkit.cli', 'pop', 'build', '--settings', '/tmp/pytest-of-...^^^^^^^^^^^^^^^^^^^^^^\n  [Previous line repeated 988 more times]\nRecursionError: maximum recursion depth exceeded\n')
store = PosixPath('/tmp/pytest-of-root/pytest-0/test_a_build_with_an_alias_tha0/store')
exit_code = 2, error_class = 'invalid_input'

    def _refused(r, store: Path, exit_code: int, error_class: str) -> str:
        """The build ended with that exit code and one `command_failed` line, and wrote nothing; return its reason."""
        last = (r.stderr.strip().splitlines() or [""])[-1]
        if r.returncode != exit_code:
>           pytest.fail(f"exit {r.returncode}, not {exit_code}; stderr ends: {last[:200] or '(nothing on stderr)'}")
E           Failed: exit 1, not 2; stderr ends: RecursionError: maximum recursion depth exceeded

sim/tests/unit/pop/test_pop_yaml_loader.py:77: Failed
=========================== short test summary info ============================
FAILED sim/tests/unit/pop/test_pop_gate_numbers.py::test_a_nan_share_is_a_gate_reason[trips_per_day]
FAILED sim/tests/unit/pop/test_pop_gate_numbers.py::test_a_nan_share_is_a_gate_reason[purposes]
FAILED sim/tests/unit/pop/test_pop_gate_numbers.py::test_a_nan_share_is_a_gate_reason[modes]
FAILED sim/tests/unit/pop/test_pop_gate_numbers.py::test_a_nan_share_is_a_gate_reason[depart-bin]
FAILED sim/tests/unit/pop/test_pop_gate_numbers.py::test_a_nan_share_written_in_yaml_is_a_gate_reason
FAILED sim/tests/unit/pop/test_pop_gate_numbers.py::test_a_build_with_a_nan_share_writes_no_trips
FAILED sim/tests/unit/pop/test_pop_gate_numbers.py::test_an_integer_beyond_the_float_range_is_a_gate_reason[positive]
FAILED sim/tests/unit/pop/test_pop_gate_numbers.py::test_an_integer_beyond_the_float_range_is_a_gate_reason[negative]
FAILED sim/tests/unit/pop/test_pop_gate_numbers.py::test_an_integer_beyond_the_float_range_written_in_yaml_is_a_gate_reason
FAILED sim/tests/unit/pop/test_pop_gate_numbers.py::test_a_build_with_an_integer_beyond_the_float_range_writes_no_trips
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_file_that_is_not_utf8_is_invalid_input[settings]
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_file_that_is_not_utf8_is_invalid_input[sources]
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_file_that_is_not_utf8_is_invalid_input[trip-model]
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_build_with_a_file_that_is_not_utf8_exits_2[settings]
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_build_with_a_file_that_is_not_utf8_exits_2[sources]
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_build_with_a_file_that_is_not_utf8_exits_2[trip-model]
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_folder_is_input_unreadable[settings]
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_folder_is_input_unreadable[sources]
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_folder_is_input_unreadable[trip-model]
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_build_with_a_folder_exits_3[settings]
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_build_with_a_folder_exits_3[sources]
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_build_with_a_folder_exits_3[trip-model]
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_file_that_cannot_be_read_is_access_denied[settings]
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_file_that_cannot_be_read_is_access_denied[sources]
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_file_that_cannot_be_read_is_access_denied[trip-model]
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_build_with_a_file_that_cannot_be_read_exits_3[settings]
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_build_with_a_file_that_cannot_be_read_exits_3[sources]
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_build_with_a_file_that_cannot_be_read_exits_3[trip-model]
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_repeated_key_is_refused[settings]
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_repeated_key_is_refused[sources]
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_repeated_key_is_refused[trip-model]
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_repeated_key_is_refused_at_any_depth[top]
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_repeated_key_is_refused_at_any_depth[nested]
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_repeated_key_is_refused_at_any_depth[in-a-list]
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_two_spellings_that_load_as_one_key_are_refused[1-and-1.0]
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_two_spellings_that_load_as_one_key_are_refused[yes-and-true]
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_two_spellings_that_load_as_one_key_are_refused[a-and-quoted-a]
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_build_with_a_repeated_key_in_the_trip_model_exits_2
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_an_alias_that_refers_to_itself_is_refused[settings]
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_an_alias_that_refers_to_itself_is_refused[sources]
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_an_alias_that_refers_to_itself_is_refused[trip-model]
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_build_with_an_alias_that_refers_to_itself_exits_2
======================= 42 failed, 283 passed in 32.64s ========================
```
<!-- /evidence E5 -->

<!-- evidence E6 -->
**E6: exit 1** · 2026-12-30 02:14:00 UTC · 13 s · commit `1635e80dd384` · code `4a6a4be768bb` · 87 lines, the last 60 shown · SHA-256 `8ad3c5571283cdab31c9c2ee4c2a08f062f449dc444081b653e2500901a8799f`

```
$ cd /tmp/aiops-65-r1/before && bash sim/tools/host_checks.sh sim/tests/unit/pop/test_pop_yaml_loader.py -vvv --tb=no
sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_build_with_a_file_that_cannot_be_read_exits_3[sources] FAILED [ 41%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_build_with_a_file_that_cannot_be_read_exits_3[trip-model] FAILED [ 43%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_repeated_key_is_refused[settings] FAILED [ 46%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_repeated_key_is_refused[sources] FAILED [ 48%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_repeated_key_is_refused[trip-model] FAILED [ 51%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_repeated_key_is_refused_at_any_depth[top] FAILED [ 53%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_repeated_key_is_refused_at_any_depth[nested] FAILED [ 56%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_repeated_key_is_refused_at_any_depth[in-a-list] FAILED [ 58%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_two_spellings_that_load_as_one_key_are_refused[1-and-1.0] FAILED [ 60%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_two_spellings_that_load_as_one_key_are_refused[yes-and-true] FAILED [ 63%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_two_spellings_that_load_as_one_key_are_refused[a-and-quoted-a] FAILED [ 65%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_two_keys_that_stay_apart_as_loaded_are_not_a_repeated_key PASSED [ 68%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_the_committed_files_still_load[klang-valley] PASSED [ 70%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_the_committed_files_still_load[sources] PASSED [ 73%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_the_committed_files_still_load[trip-model-template] PASSED [ 75%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_the_committed_files_still_load[fixture-settings] PASSED [ 78%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_the_committed_files_still_load[fixture-trip-model] PASSED [ 80%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_build_with_a_repeated_key_in_the_trip_model_exits_2 FAILED [ 82%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_an_alias_that_refers_to_itself_is_refused[settings] FAILED [ 85%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_an_alias_that_refers_to_itself_is_refused[sources] FAILED [ 87%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_an_alias_that_refers_to_itself_is_refused[trip-model] FAILED [ 90%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_build_with_an_alias_that_refers_to_itself_exits_2 FAILED [ 92%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_trip_model_that_is_not_yaml_is_invalid_input[open-bracket] PASSED [ 95%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_trip_model_that_is_not_yaml_is_invalid_input[unhashable-key] PASSED [ 97%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_build_with_a_trip_model_that_is_not_yaml_exits_2 PASSED [100%]

=========================== short test summary info ============================
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_file_that_is_not_utf8_is_invalid_input[settings] - UnicodeDecodeError: 'utf-8' codec can't decode byte 0xe9 in position 1548: invalid continuation byte
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_file_that_is_not_utf8_is_invalid_input[sources] - UnicodeDecodeError: 'utf-8' codec can't decode byte 0xe9 in position 3632: invalid continuation byte
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_file_that_is_not_utf8_is_invalid_input[trip-model] - UnicodeDecodeError: 'utf-8' codec can't decode byte 0xe9 in position 1506: invalid continuation byte
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_build_with_a_file_that_is_not_utf8_exits_2[settings] - Failed: exit 1, not 2; stderr ends: UnicodeDecodeError: 'utf-8' codec can't decode byte 0xe9 in position 1548: invalid continuation byte
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_build_with_a_file_that_is_not_utf8_exits_2[sources] - Failed: exit 1, not 2; stderr ends: UnicodeDecodeError: 'utf-8' codec can't decode byte 0xe9 in position 3632: invalid continuation byte
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_build_with_a_file_that_is_not_utf8_exits_2[trip-model] - Failed: exit 1, not 2; stderr ends: UnicodeDecodeError: 'utf-8' codec can't decode byte 0xe9 in position 1506: invalid continuation byte
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_folder_is_input_unreadable[settings] - IsADirectoryError: [Errno 21] Is a directory: '/tmp/pytest-of-root/pytest-0/test_a_folder_is_input_unreada0/region/settings.yaml'
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_folder_is_input_unreadable[sources] - IsADirectoryError: [Errno 21] Is a directory: '/tmp/pytest-of-root/pytest-0/test_a_folder_is_input_unreada1/region/sources.yaml'
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_folder_is_input_unreadable[trip-model] - IsADirectoryError: [Errno 21] Is a directory: '/tmp/pytest-of-root/pytest-0/test_a_folder_is_input_unreada2/trip-model.yaml'
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_build_with_a_folder_exits_3[settings] - Failed: exit 1, not 3; stderr ends: IsADirectoryError: [Errno 21] Is a directory: '/tmp/pytest-of-root/pytest-0/test_a_build_with_a_folder_exi0/region/settings.yaml'
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_build_with_a_folder_exits_3[sources] - Failed: exit 1, not 3; stderr ends: IsADirectoryError: [Errno 21] Is a directory: '/tmp/pytest-of-root/pytest-0/test_a_build_with_a_folder_exi1/region/sources.yaml'
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_build_with_a_folder_exits_3[trip-model] - Failed: exit 1, not 3; stderr ends: IsADirectoryError: [Errno 21] Is a directory: '/tmp/pytest-of-root/pytest-0/test_a_build_with_a_folder_exi2/trip-model.yaml'
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_file_that_cannot_be_read_is_access_denied[settings] - PermissionError: [Errno 13] Permission denied: '/tmp/simkit-pop-65-72n4he_r/region/settings.yaml'
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_file_that_cannot_be_read_is_access_denied[sources] - PermissionError: [Errno 13] Permission denied: '/tmp/simkit-pop-65-6ntntqrn/region/sources.yaml'
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_file_that_cannot_be_read_is_access_denied[trip-model] - PermissionError: [Errno 13] Permission denied: '/tmp/simkit-pop-65-hje46rh8/trip-model.yaml'
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_build_with_a_file_that_cannot_be_read_exits_3[settings] - Failed: exit 1, not 3; stderr ends: PermissionError: [Errno 13] Permission denied: '/tmp/simkit-pop-65-20owtjtd/region/settings.yaml'
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_build_with_a_file_that_cannot_be_read_exits_3[sources] - Failed: exit 1, not 3; stderr ends: PermissionError: [Errno 13] Permission denied: '/tmp/simkit-pop-65-tlutyfvr/region/sources.yaml'
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_build_with_a_file_that_cannot_be_read_exits_3[trip-model] - Failed: exit 1, not 3; stderr ends: PermissionError: [Errno 13] Permission denied: '/tmp/simkit-pop-65-_g5jlrjc/trip-model.yaml'
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_repeated_key_is_refused[settings] - Failed: loaded with no refusal: the last value won
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_repeated_key_is_refused[sources] - Failed: loaded with no refusal: the last value won
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_repeated_key_is_refused[trip-model] - Failed: loaded with no refusal: the last value won
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_repeated_key_is_refused_at_any_depth[top] - Failed: loaded with no refusal: the last value won
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_repeated_key_is_refused_at_any_depth[nested] - Failed: loaded with no refusal: the last value won
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_repeated_key_is_refused_at_any_depth[in-a-list] - Failed: loaded with no refusal: the last value won
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_two_spellings_that_load_as_one_key_are_refused[1-and-1.0] - Failed: loaded with no refusal: the last value won
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_two_spellings_that_load_as_one_key_are_refused[yes-and-true] - Failed: loaded with no refusal: the last value won
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_two_spellings_that_load_as_one_key_are_refused[a-and-quoted-a] - Failed: loaded with no refusal: the last value won
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_build_with_a_repeated_key_in_the_trip_model_exits_2 - Failed: exit 0, not 2; stderr ends: (nothing on stderr)
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_an_alias_that_refers_to_itself_is_refused[settings] - Failed: refused, but not for the alias: settings file /tmp/pytest-of-root/pytest-0/test_an_alias_that_refers_to_i0/file.yaml is invalid: 12 validation errors for Settings
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_an_alias_that_refers_to_itself_is_refused[sources] - Failed: refused, but not for the alias: sources file /tmp/pytest-of-root/pytest-0/test_an_alias_that_refers_to_i1/file.yaml is invalid: 2 validation errors for SourcesFile
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_an_alias_that_refers_to_itself_is_refused[trip-model] - Failed: loaded with no refusal: the value holds itself
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_build_with_an_alias_that_refers_to_itself_exits_2 - Failed: exit 1, not 2; stderr ends: RecursionError: maximum recursion depth exceeded
========================= 32 failed, 9 passed in 4.44s =========================
```
<!-- /evidence E6 -->

<!-- evidence E7 -->
**E7: exit 1** · 2026-12-30 02:14:19 UTC · 11 s · commit `1635e80dd384` · code `4a6a4be768bb` · 47 lines · SHA-256 `550986d6dfe4d8ecd603e504351ba0bd9c6bc762718eff36d425f0587e2d70d6`

```
$ cd /tmp/aiops-65-r1/before && bash sim/tools/host_checks.sh sim/tests/unit/pop/test_pop_gate_numbers.py -vvv --tb=no

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
All checks passed!
============================= test session starts ==============================
platform linux -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0 -- /usr/local/bin/python3.12
cachedir: .pytest_cache
rootdir: /w/sim
configfile: pyproject.toml
collecting ... collected 23 items

sim/tests/unit/pop/test_pop_gate_numbers.py::test_a_nan_share_is_a_gate_reason[trips_per_day] FAILED [  4%]
sim/tests/unit/pop/test_pop_gate_numbers.py::test_a_nan_share_is_a_gate_reason[purposes] FAILED [  8%]
sim/tests/unit/pop/test_pop_gate_numbers.py::test_a_nan_share_is_a_gate_reason[modes] FAILED [ 13%]
sim/tests/unit/pop/test_pop_gate_numbers.py::test_a_nan_share_is_a_gate_reason[depart-bin] FAILED [ 17%]
sim/tests/unit/pop/test_pop_gate_numbers.py::test_a_nan_share_written_in_yaml_is_a_gate_reason FAILED [ 21%]
sim/tests/unit/pop/test_pop_gate_numbers.py::test_a_build_with_a_nan_share_writes_no_trips FAILED [ 26%]
sim/tests/unit/pop/test_pop_gate_numbers.py::test_infinity_alone_is_still_refused_through_the_sum PASSED [ 30%]
sim/tests/unit/pop/test_pop_gate_numbers.py::test_infinity_beside_minus_infinity_is_still_refused_as_negative PASSED [ 34%]
sim/tests/unit/pop/test_pop_gate_numbers.py::test_an_integer_beyond_the_float_range_is_a_gate_reason[positive] FAILED [ 39%]
sim/tests/unit/pop/test_pop_gate_numbers.py::test_an_integer_beyond_the_float_range_is_a_gate_reason[negative] FAILED [ 43%]
sim/tests/unit/pop/test_pop_gate_numbers.py::test_an_integer_beyond_the_float_range_written_in_yaml_is_a_gate_reason FAILED [ 47%]
sim/tests/unit/pop/test_pop_gate_numbers.py::test_a_build_with_an_integer_beyond_the_float_range_writes_no_trips FAILED [ 52%]
sim/tests/unit/pop/test_pop_gate_numbers.py::test_an_integer_a_float_can_hold_is_refused_through_the_sum PASSED [ 56%]
sim/tests/unit/pop/test_pop_gate_numbers.py::test_1_0e309_loads_as_infinity_and_is_refused_through_the_sum PASSED [ 60%]
sim/tests/unit/pop/test_pop_gate_numbers.py::test_1e309_loads_as_text_and_is_refused_as_not_a_number PASSED [ 65%]
sim/tests/unit/pop/test_pop_gate_numbers.py::test_a_trip_model_that_is_not_a_mapping_fails_the_gate[list] PASSED [ 69%]
sim/tests/unit/pop/test_pop_gate_numbers.py::test_a_trip_model_that_is_not_a_mapping_fails_the_gate[number] PASSED [ 73%]
sim/tests/unit/pop/test_pop_gate_numbers.py::test_a_trip_model_that_is_not_a_mapping_fails_the_gate[text] PASSED [ 78%]
sim/tests/unit/pop/test_pop_gate_numbers.py::test_a_trip_model_that_is_not_a_mapping_fails_the_gate[empty] PASSED [ 82%]
sim/tests/unit/pop/test_pop_gate_numbers.py::test_a_build_with_a_trip_model_that_is_not_a_mapping_writes_no_trips[list] PASSED [ 86%]
sim/tests/unit/pop/test_pop_gate_numbers.py::test_a_build_with_a_trip_model_that_is_not_a_mapping_writes_no_trips[empty] PASSED [ 91%]
sim/tests/unit/pop/test_pop_gate_numbers.py::test_a_model_that_meets_every_gate_rule_but_not_the_shape_is_invalid_input PASSED [ 95%]
sim/tests/unit/pop/test_pop_gate_numbers.py::test_a_build_with_a_model_that_misses_the_shape_exits_2 PASSED [100%]

=========================== short test summary info ============================
FAILED sim/tests/unit/pop/test_pop_gate_numbers.py::test_a_nan_share_is_a_gate_reason[trips_per_day] - Failed: gate gave []
FAILED sim/tests/unit/pop/test_pop_gate_numbers.py::test_a_nan_share_is_a_gate_reason[purposes] - Failed: gate gave []
FAILED sim/tests/unit/pop/test_pop_gate_numbers.py::test_a_nan_share_is_a_gate_reason[modes] - Failed: gate gave []
FAILED sim/tests/unit/pop/test_pop_gate_numbers.py::test_a_nan_share_is_a_gate_reason[depart-bin] - Failed: gate gave []
FAILED sim/tests/unit/pop/test_pop_gate_numbers.py::test_a_nan_share_written_in_yaml_is_a_gate_reason - Failed: gate gave []
FAILED sim/tests/unit/pop/test_pop_gate_numbers.py::test_a_build_with_a_nan_share_writes_no_trips - Failed: exit 0; trips.parquet written; trips reasons []
FAILED sim/tests/unit/pop/test_pop_gate_numbers.py::test_an_integer_beyond_the_float_range_is_a_gate_reason[positive] - OverflowError: int too large to convert to float
FAILED sim/tests/unit/pop/test_pop_gate_numbers.py::test_an_integer_beyond_the_float_range_is_a_gate_reason[negative] - OverflowError: int too large to convert to float
FAILED sim/tests/unit/pop/test_pop_gate_numbers.py::test_an_integer_beyond_the_float_range_written_in_yaml_is_a_gate_reason - OverflowError: int too large to convert to float
FAILED sim/tests/unit/pop/test_pop_gate_numbers.py::test_a_build_with_an_integer_beyond_the_float_range_writes_no_trips - Failed: exit 1; stderr ends: OverflowError: int too large to convert to float
======================== 10 failed, 13 passed in 2.96s =========================
```
<!-- /evidence E7 -->

Ticket #65, S3: the three outcome tests of criterion 5 against changed copies of the tree as it ends. c0 is the unchanged control; c1, c2 and c3 each change one outcome in config.py. A command that starts with cd /tmp/aiops-65-r1/c ran on that copy, whatever its code fingerprint says.

<!-- evidence E8 -->
**E8: exit 0** · 2026-12-30 02:16:20 UTC · 0 s · commit `1635e80dd384` · code `4a6a4be768bb` · 8 lines · SHA-256 `5122b6cf4b875ecd73fd367ed20eb1e751ca64c2b60ba13e0dfd1d818e39c4f5`

```
$ sha256sum sim/simkit/pop/config.py /tmp/aiops-65-r1/c0/sim/simkit/pop/config.py sim/simkit/pop/trips.py /tmp/aiops-65-r1/c0/sim/simkit/pop/trips.py sim/tests/unit/pop/test_pop_yaml_loader.py /tmp/aiops-65-r1/c0/sim/tests/unit/pop/test_pop_yaml_loader.py sim/tests/unit/pop/test_pop_gate_numbers.py /tmp/aiops-65-r1/c0/sim/tests/unit/pop/test_pop_gate_numbers.py && diff -rq --exclude=__pycache__ --exclude=.pytest_cache --exclude=.ruff_cache --exclude=simkit.egg-info sim /tmp/aiops-65-r1/c0/sim
b0d45c8824f518c0d9edc5e2616b0ec7092652dec9ba77415376077b3b7ef4c5  sim/simkit/pop/config.py
b0d45c8824f518c0d9edc5e2616b0ec7092652dec9ba77415376077b3b7ef4c5  /tmp/aiops-65-r1/c0/sim/simkit/pop/config.py
11a0c481a4b4aea90afc92a20df3326171e1bb75feeb33de0a55f19e75d91014  sim/simkit/pop/trips.py
11a0c481a4b4aea90afc92a20df3326171e1bb75feeb33de0a55f19e75d91014  /tmp/aiops-65-r1/c0/sim/simkit/pop/trips.py
ab581ad2dddedfdbb7b81397e0c14d0e76b1f0fdad29f0565a30058c69306507  sim/tests/unit/pop/test_pop_yaml_loader.py
ab581ad2dddedfdbb7b81397e0c14d0e76b1f0fdad29f0565a30058c69306507  /tmp/aiops-65-r1/c0/sim/tests/unit/pop/test_pop_yaml_loader.py
cee5c8c1381ef6d80596e27faf62d789265d65eb2a2edd112948a3e028ad184c  sim/tests/unit/pop/test_pop_gate_numbers.py
cee5c8c1381ef6d80596e27faf62d789265d65eb2a2edd112948a3e028ad184c  /tmp/aiops-65-r1/c0/sim/tests/unit/pop/test_pop_gate_numbers.py
```
<!-- /evidence E8 -->

<!-- evidence E9 -->
**E9: exit 0** · 2026-12-30 02:16:26 UTC · 12 s · commit `1635e80dd384` · code `4a6a4be768bb` · 54 lines, the last 20 shown · SHA-256 `706206dc75895c157aa2f196201aa99b4620f8690ff5ca2033c20d160286fdfe`

```
$ cd /tmp/aiops-65-r1/c0 && bash sim/tools/host_checks.sh sim/tests/unit/pop/test_pop_yaml_loader.py -vv
sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_repeated_key_is_refused_at_any_depth[in-a-list] PASSED [ 58%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_two_spellings_that_load_as_one_key_are_refused[1-and-1.0] PASSED [ 60%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_two_spellings_that_load_as_one_key_are_refused[yes-and-true] PASSED [ 63%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_two_spellings_that_load_as_one_key_are_refused[a-and-quoted-a] PASSED [ 65%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_two_keys_that_stay_apart_as_loaded_are_not_a_repeated_key PASSED [ 68%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_the_committed_files_still_load[klang-valley] PASSED [ 70%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_the_committed_files_still_load[sources] PASSED [ 73%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_the_committed_files_still_load[trip-model-template] PASSED [ 75%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_the_committed_files_still_load[fixture-settings] PASSED [ 78%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_the_committed_files_still_load[fixture-trip-model] PASSED [ 80%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_build_with_a_repeated_key_in_the_trip_model_exits_2 PASSED [ 82%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_an_alias_that_refers_to_itself_is_refused[settings] PASSED [ 85%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_an_alias_that_refers_to_itself_is_refused[sources] PASSED [ 87%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_an_alias_that_refers_to_itself_is_refused[trip-model] PASSED [ 90%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_build_with_an_alias_that_refers_to_itself_exits_2 PASSED [ 92%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_trip_model_that_is_not_yaml_is_invalid_input[open-bracket] PASSED [ 95%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_trip_model_that_is_not_yaml_is_invalid_input[unhashable-key] PASSED [ 97%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_build_with_a_trip_model_that_is_not_yaml_exits_2 PASSED [100%]

============================== 41 passed in 3.60s ==============================
```
<!-- /evidence E9 -->

<!-- evidence E10 -->
**E10: exit 0** · 2026-12-30 02:16:43 UTC · 11 s · commit `1635e80dd384` · code `4a6a4be768bb` · 36 lines, the last 20 shown · SHA-256 `5168b65b9a46ad517a1cc593c7ecd1d643b1b0af2930acfede4a50c5dbc987c4`

```
$ cd /tmp/aiops-65-r1/c0 && bash sim/tools/host_checks.sh sim/tests/unit/pop/test_pop_gate_numbers.py -vv
sim/tests/unit/pop/test_pop_gate_numbers.py::test_a_build_with_a_nan_share_writes_no_trips PASSED [ 26%]
sim/tests/unit/pop/test_pop_gate_numbers.py::test_infinity_alone_is_still_refused_through_the_sum PASSED [ 30%]
sim/tests/unit/pop/test_pop_gate_numbers.py::test_infinity_beside_minus_infinity_is_still_refused_as_negative PASSED [ 34%]
sim/tests/unit/pop/test_pop_gate_numbers.py::test_an_integer_beyond_the_float_range_is_a_gate_reason[positive] PASSED [ 39%]
sim/tests/unit/pop/test_pop_gate_numbers.py::test_an_integer_beyond_the_float_range_is_a_gate_reason[negative] PASSED [ 43%]
sim/tests/unit/pop/test_pop_gate_numbers.py::test_an_integer_beyond_the_float_range_written_in_yaml_is_a_gate_reason PASSED [ 47%]
sim/tests/unit/pop/test_pop_gate_numbers.py::test_a_build_with_an_integer_beyond_the_float_range_writes_no_trips PASSED [ 52%]
sim/tests/unit/pop/test_pop_gate_numbers.py::test_an_integer_a_float_can_hold_is_refused_through_the_sum PASSED [ 56%]
sim/tests/unit/pop/test_pop_gate_numbers.py::test_1_0e309_loads_as_infinity_and_is_refused_through_the_sum PASSED [ 60%]
sim/tests/unit/pop/test_pop_gate_numbers.py::test_1e309_loads_as_text_and_is_refused_as_not_a_number PASSED [ 65%]
sim/tests/unit/pop/test_pop_gate_numbers.py::test_a_trip_model_that_is_not_a_mapping_fails_the_gate[list] PASSED [ 69%]
sim/tests/unit/pop/test_pop_gate_numbers.py::test_a_trip_model_that_is_not_a_mapping_fails_the_gate[number] PASSED [ 73%]
sim/tests/unit/pop/test_pop_gate_numbers.py::test_a_trip_model_that_is_not_a_mapping_fails_the_gate[text] PASSED [ 78%]
sim/tests/unit/pop/test_pop_gate_numbers.py::test_a_trip_model_that_is_not_a_mapping_fails_the_gate[empty] PASSED [ 82%]
sim/tests/unit/pop/test_pop_gate_numbers.py::test_a_build_with_a_trip_model_that_is_not_a_mapping_writes_no_trips[list] PASSED [ 86%]
sim/tests/unit/pop/test_pop_gate_numbers.py::test_a_build_with_a_trip_model_that_is_not_a_mapping_writes_no_trips[empty] PASSED [ 91%]
sim/tests/unit/pop/test_pop_gate_numbers.py::test_a_model_that_meets_every_gate_rule_but_not_the_shape_is_invalid_input PASSED [ 95%]
sim/tests/unit/pop/test_pop_gate_numbers.py::test_a_build_with_a_model_that_misses_the_shape_exits_2 PASSED [100%]

============================== 23 passed in 2.70s ==============================
```
<!-- /evidence E10 -->

<!-- evidence E11 -->
**E11: exit 1** · 2026-12-30 02:17:00 UTC · 0 s · commit `1635e80dd384` · code `4a6a4be768bb` · 5 lines · SHA-256 `3971bce3f8910cd7bff141f53cbb3cd5559cfbdea91c281cf0fe764b25b83004`

```
$ diff -rq --exclude=__pycache__ --exclude=.pytest_cache --exclude=.ruff_cache --exclude=simkit.egg-info sim /tmp/aiops-65-r1/c1/sim; diff sim/simkit/pop/config.py /tmp/aiops-65-r1/c1/sim/simkit/pop/config.py
Files sim/simkit/pop/config.py and /tmp/aiops-65-r1/c1/sim/simkit/pop/config.py differ
177c177
<         raise InvalidInput(f"{what} {path} is not YAML: {exc}") from exc
---
>         raise MissingInput(f"{what} {path} is not YAML: {exc}") from exc
```
<!-- /evidence E11 -->

<!-- evidence E12 -->
**E12: exit 1** · 2026-12-30 02:17:05 UTC · 12 s · commit `1635e80dd384` · code `4a6a4be768bb` · 381 lines, the last 60 shown · SHA-256 `eed22a75d3900a194299ee95d7a60bb7bb54e9f453bae0189c1a06a3f2de1ac6`

```
$ cd /tmp/aiops-65-r1/c1 && bash sim/tools/host_checks.sh sim/tests/unit/pop/test_pop_yaml_loader.py -vv
            try:
                node = loader.get_single_node()
                if node is None:
                    return None
                # Before construction: a mapping that merges itself (`&a {<<: *a}`) would recurse without end in
                # `flatten_mapping`.
                loop = _self_reference(node)
                if loop is not None:
                    raise InvalidInput(f"{what} {path} holds an alias that refers to itself: the value that starts at "
                                       f"line {loop.start_mark.line + 1} contains itself")
                return loader.construct_document(node)
            finally:
                loader.dispose()
        except _RepeatedKey as exc:
            raise InvalidInput(f"{what} {path} repeats a key: {exc.second!r} at line {exc.second_line} is the same key "
                               f"as {exc.first!r} at line {exc.first_line}; a mapping may write each key once") from exc
        except yaml.YAMLError as exc:
>           raise MissingInput(f"{what} {path} is not YAML: {exc}") from exc
E           simkit.errors.MissingInput: trip model /tmp/pytest-of-root/pytest-0/test_a_trip_model_that_is_not_1/model.yaml is not YAML: while constructing a mapping
E             in "<unicode string>", line 1, column 1:
E               ? [a, b]
E               ^
E           found unhashable key
E             in "<unicode string>", line 1, column 3:
E               ? [a, b]
E                 ^

sim/simkit/pop/config.py:177: MissingInput
___________ test_a_build_with_a_trip_model_that_is_not_yaml_exits_2 ____________

tmp_path = PosixPath('/tmp/pytest-of-root/pytest-0/test_a_build_with_a_trip_model0')

    def test_a_build_with_a_trip_model_that_is_not_yaml_exits_2(tmp_path):
        settings = popfix.region(tmp_path / "region")
        model = tmp_path / "model.yaml"
        model.write_text("a: [1\n", encoding="utf-8")
        r = _build(settings, tmp_path / "store", model)
>       reason = _refused(r, tmp_path / "store", 2, "invalid_input")
                 ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

sim/tests/unit/pop/test_pop_yaml_loader.py:319:
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

r = CompletedProcess(args=['/usr/local/bin/python3.12', '-m', 'simkit.cli', 'pop', 'build', '--settings', '/tmp/pytest-of-...expected \',\' or \']\', but got \'<stream end>\'\\n  in \\"<unicode string>\\", line 2, column 1:\\n    \\n    ^"}\n')
store = PosixPath('/tmp/pytest-of-root/pytest-0/test_a_build_with_a_trip_model0/store')
exit_code = 2, error_class = 'invalid_input'

    def _refused(r, store: Path, exit_code: int, error_class: str) -> str:
        """The build ended with that exit code and one `command_failed` line, and wrote nothing; return its reason."""
        last = (r.stderr.strip().splitlines() or [""])[-1]
        if r.returncode != exit_code:
>           pytest.fail(f"exit {r.returncode}, not {exit_code}; stderr ends: {last[:200] or '(nothing on stderr)'}")
E           Failed: exit 3, not 2; stderr ends: {"event": "command_failed", "command": "pop build", "exit_code": 3, "class": "missing_input", "reason": "trip model /tmp/pytest-of-root/pytest-0/test_a_build_with_a_trip_model0/model.yaml is not YAML:

sim/tests/unit/pop/test_pop_yaml_loader.py:77: Failed
=========================== short test summary info ============================
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_trip_model_that_is_not_yaml_is_invalid_input[open-bracket]
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_trip_model_that_is_not_yaml_is_invalid_input[unhashable-key]
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_build_with_a_trip_model_that_is_not_yaml_exits_2
========================= 3 failed, 38 passed in 3.70s =========================
```
<!-- /evidence E12 -->

<!-- evidence E13 -->
**E13: exit 1** · 2026-12-30 02:17:23 UTC · 0 s · commit `1635e80dd384` · code `4a6a4be768bb` · 5 lines · SHA-256 `7a981e8b3ea79e68944693b281365ebdc00cbeaf35c52d780ddfef46db63edc1`

```
$ diff -rq --exclude=__pycache__ --exclude=.pytest_cache --exclude=.ruff_cache --exclude=simkit.egg-info sim /tmp/aiops-65-r1/c2/sim; diff sim/simkit/pop/config.py /tmp/aiops-65-r1/c2/sim/simkit/pop/config.py
Files sim/simkit/pop/config.py and /tmp/aiops-65-r1/c2/sim/simkit/pop/config.py differ
524c524
<         return ["the trip model is not a mapping"]
---
>         return []
```
<!-- /evidence E13 -->

<!-- evidence E14 -->
**E14: exit 1** · 2026-12-30 02:17:29 UTC · 11 s · commit `1635e80dd384` · code `4a6a4be768bb` · 208 lines, the last 60 shown · SHA-256 `5a2b351b71f7e566f2066144c770bdbb8e8ad6a89c6a782d57c7d82e0a38faca`

```
$ cd /tmp/aiops-65-r1/c2 && bash sim/tools/host_checks.sh sim/tests/unit/pop/test_pop_gate_numbers.py -vv

    @pytest.mark.parametrize("text", [
        pytest.param("- 1\n", id="list"),
        pytest.param("", id="empty"),
    ])
    def test_a_build_with_a_trip_model_that_is_not_a_mapping_writes_no_trips(tmp_path, text):
        settings = popfix.region(tmp_path / "region")
        r = _build(settings, tmp_path / "store", _written(tmp_path, text))
>       _no_trips(r, tmp_path / "store", NOT_A_MAPPING)

sim/tests/unit/pop/test_pop_gate_numbers.py:205:
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

r = CompletedProcess(args=['/usr/local/bin/python3.12', '-m', 'simkit.cli', 'pop', 'build', '--settings', '/tmp/pytest-of-... input_value=[1], input_type=list]\n    For further information visit https://errors.pydantic.dev/2.14/v/model_type\n')
store = PosixPath('/tmp/pytest-of-root/pytest-0/test_a_build_with_a_trip_model0/store')
reason = 'the trip model is not a mapping'

    def _no_trips(r, store: Path, reason: str) -> None:
        """The build completed without trips, and its manifest and its checks report both give the reason."""
        if r.returncode != 0:
>           pytest.fail(f"exit {r.returncode}; stderr ends: {_last_line(r.stderr)[:200]}")
E           Failed: exit 1; stderr ends:     For further information visit https://errors.pydantic.dev/2.14/v/model_type

sim/tests/unit/pop/test_pop_gate_numbers.py:69: Failed
_ test_a_build_with_a_trip_model_that_is_not_a_mapping_writes_no_trips[empty] __

tmp_path = PosixPath('/tmp/pytest-of-root/pytest-0/test_a_build_with_a_trip_model1')
text = ''

    @pytest.mark.parametrize("text", [
        pytest.param("- 1\n", id="list"),
        pytest.param("", id="empty"),
    ])
    def test_a_build_with_a_trip_model_that_is_not_a_mapping_writes_no_trips(tmp_path, text):
        settings = popfix.region(tmp_path / "region")
        r = _build(settings, tmp_path / "store", _written(tmp_path, text))
>       _no_trips(r, tmp_path / "store", NOT_A_MAPPING)

sim/tests/unit/pop/test_pop_gate_numbers.py:205:
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

r = CompletedProcess(args=['/usr/local/bin/python3.12', '-m', 'simkit.cli', 'pop', 'build', '--settings', '/tmp/pytest-of-...t_value=None, input_type=NoneType]\n    For further information visit https://errors.pydantic.dev/2.14/v/model_type\n')
store = PosixPath('/tmp/pytest-of-root/pytest-0/test_a_build_with_a_trip_model1/store')
reason = 'the trip model is not a mapping'

    def _no_trips(r, store: Path, reason: str) -> None:
        """The build completed without trips, and its manifest and its checks report both give the reason."""
        if r.returncode != 0:
>           pytest.fail(f"exit {r.returncode}; stderr ends: {_last_line(r.stderr)[:200]}")
E           Failed: exit 1; stderr ends:     For further information visit https://errors.pydantic.dev/2.14/v/model_type

sim/tests/unit/pop/test_pop_gate_numbers.py:69: Failed
=========================== short test summary info ============================
FAILED sim/tests/unit/pop/test_pop_gate_numbers.py::test_a_trip_model_that_is_not_a_mapping_fails_the_gate[list]
FAILED sim/tests/unit/pop/test_pop_gate_numbers.py::test_a_trip_model_that_is_not_a_mapping_fails_the_gate[number]
FAILED sim/tests/unit/pop/test_pop_gate_numbers.py::test_a_trip_model_that_is_not_a_mapping_fails_the_gate[text]
FAILED sim/tests/unit/pop/test_pop_gate_numbers.py::test_a_trip_model_that_is_not_a_mapping_fails_the_gate[empty]
FAILED sim/tests/unit/pop/test_pop_gate_numbers.py::test_a_build_with_a_trip_model_that_is_not_a_mapping_writes_no_trips[list]
FAILED sim/tests/unit/pop/test_pop_gate_numbers.py::test_a_build_with_a_trip_model_that_is_not_a_mapping_writes_no_trips[empty]
========================= 6 failed, 17 passed in 2.26s =========================
```
<!-- /evidence E14 -->

<!-- evidence E15 -->
**E15: exit 1** · 2026-12-30 02:17:45 UTC · 0 s · commit `1635e80dd384` · code `4a6a4be768bb` · 7 lines · SHA-256 `13e20598bfe08ee3859642b8825696230d471d790fd62d0f8b2a13df252e21f8`

```
$ diff -rq --exclude=__pycache__ --exclude=.pytest_cache --exclude=.ruff_cache --exclude=simkit.egg-info sim /tmp/aiops-65-r1/c3/sim; diff sim/simkit/pop/config.py /tmp/aiops-65-r1/c3/sim/simkit/pop/config.py
Files sim/simkit/pop/config.py and /tmp/aiops-65-r1/c3/sim/simkit/pop/config.py differ
738,742d737
<     if not reasons:
<         try:
<             TripModel.model_validate(raw)
<         except ValidationError as exc:
<             reasons.append(f"{SHAPE_REASON}{exc}")
```
<!-- /evidence E15 -->

<!-- evidence E16 -->
**E16: exit 1** · 2026-12-30 02:17:53 UTC · 11 s · commit `1635e80dd384` · code `4a6a4be768bb` · 66 lines, the last 60 shown · SHA-256 `74b027fe039e396006b774c8cd04d97cce6d3a60a88a6a730ec49606df7f331d`

```
$ cd /tmp/aiops-65-r1/c3 && bash sim/tools/host_checks.sh sim/tests/unit/pop/test_pop_gate_numbers.py -vv
cachedir: .pytest_cache
rootdir: /w/sim
configfile: pyproject.toml
collecting ... collected 23 items

sim/tests/unit/pop/test_pop_gate_numbers.py::test_a_nan_share_is_a_gate_reason[trips_per_day] PASSED [  4%]
sim/tests/unit/pop/test_pop_gate_numbers.py::test_a_nan_share_is_a_gate_reason[purposes] PASSED [  8%]
sim/tests/unit/pop/test_pop_gate_numbers.py::test_a_nan_share_is_a_gate_reason[modes] PASSED [ 13%]
sim/tests/unit/pop/test_pop_gate_numbers.py::test_a_nan_share_is_a_gate_reason[depart-bin] PASSED [ 17%]
sim/tests/unit/pop/test_pop_gate_numbers.py::test_a_nan_share_written_in_yaml_is_a_gate_reason PASSED [ 21%]
sim/tests/unit/pop/test_pop_gate_numbers.py::test_a_build_with_a_nan_share_writes_no_trips PASSED [ 26%]
sim/tests/unit/pop/test_pop_gate_numbers.py::test_infinity_alone_is_still_refused_through_the_sum PASSED [ 30%]
sim/tests/unit/pop/test_pop_gate_numbers.py::test_infinity_beside_minus_infinity_is_still_refused_as_negative PASSED [ 34%]
sim/tests/unit/pop/test_pop_gate_numbers.py::test_an_integer_beyond_the_float_range_is_a_gate_reason[positive] PASSED [ 39%]
sim/tests/unit/pop/test_pop_gate_numbers.py::test_an_integer_beyond_the_float_range_is_a_gate_reason[negative] PASSED [ 43%]
sim/tests/unit/pop/test_pop_gate_numbers.py::test_an_integer_beyond_the_float_range_written_in_yaml_is_a_gate_reason PASSED [ 47%]
sim/tests/unit/pop/test_pop_gate_numbers.py::test_a_build_with_an_integer_beyond_the_float_range_writes_no_trips PASSED [ 52%]
sim/tests/unit/pop/test_pop_gate_numbers.py::test_an_integer_a_float_can_hold_is_refused_through_the_sum PASSED [ 56%]
sim/tests/unit/pop/test_pop_gate_numbers.py::test_1_0e309_loads_as_infinity_and_is_refused_through_the_sum PASSED [ 60%]
sim/tests/unit/pop/test_pop_gate_numbers.py::test_1e309_loads_as_text_and_is_refused_as_not_a_number PASSED [ 65%]
sim/tests/unit/pop/test_pop_gate_numbers.py::test_a_trip_model_that_is_not_a_mapping_fails_the_gate[list] PASSED [ 69%]
sim/tests/unit/pop/test_pop_gate_numbers.py::test_a_trip_model_that_is_not_a_mapping_fails_the_gate[number] PASSED [ 73%]
sim/tests/unit/pop/test_pop_gate_numbers.py::test_a_trip_model_that_is_not_a_mapping_fails_the_gate[text] PASSED [ 78%]
sim/tests/unit/pop/test_pop_gate_numbers.py::test_a_trip_model_that_is_not_a_mapping_fails_the_gate[empty] PASSED [ 82%]
sim/tests/unit/pop/test_pop_gate_numbers.py::test_a_build_with_a_trip_model_that_is_not_a_mapping_writes_no_trips[list] PASSED [ 86%]
sim/tests/unit/pop/test_pop_gate_numbers.py::test_a_build_with_a_trip_model_that_is_not_a_mapping_writes_no_trips[empty] PASSED [ 91%]
sim/tests/unit/pop/test_pop_gate_numbers.py::test_a_model_that_meets_every_gate_rule_but_not_the_shape_is_invalid_input FAILED [ 95%]
sim/tests/unit/pop/test_pop_gate_numbers.py::test_a_build_with_a_model_that_misses_the_shape_exits_2 FAILED [100%]

=================================== FAILURES ===================================
__ test_a_model_that_meets_every_gate_rule_but_not_the_shape_is_invalid_input __

tmp_path = PosixPath('/tmp/pytest-of-root/pytest-0/test_a_model_that_meets_every_0')

    def test_a_model_that_meets_every_gate_rule_but_not_the_shape_is_invalid_input(tmp_path):
        raw = _raw()
        raw["who_travels"] = {"source": "assumption"}  # no rule: the gate has no rule about it, the typed model does
        reasons = config.gate(raw, ENV)
        if len(reasons) != 1 or not reasons[0].startswith(config.SHAPE_REASON):
>           pytest.fail(f"gate gave {len(reasons)} reasons; the first starts: {str(reasons[:1])[:150].splitlines()[0]}")
E           Failed: gate gave 0 reasons; the first starts: []

sim/tests/unit/pop/test_pop_gate_numbers.py:213: Failed
___________ test_a_build_with_a_model_that_misses_the_shape_exits_2 ____________

tmp_path = PosixPath('/tmp/pytest-of-root/pytest-0/test_a_build_with_a_model_that0')

    def test_a_build_with_a_model_that_misses_the_shape_exits_2(tmp_path):
        settings = popfix.region(tmp_path / "region")
        r = _build(settings, tmp_path / "store", popfix.trip_model(tmp_path, {"who_travels": {"source": "assumption"}}))
        last = _last_line(r.stderr)
        if r.returncode != 2:
>           pytest.fail(f"exit {r.returncode}, not 2; stderr ends: {last[:200]}")
E           Failed: exit 1, not 2; stderr ends:     For further information visit https://errors.pydantic.dev/2.14/v/missing

sim/tests/unit/pop/test_pop_gate_numbers.py:233: Failed
=========================== short test summary info ============================
FAILED sim/tests/unit/pop/test_pop_gate_numbers.py::test_a_model_that_meets_every_gate_rule_but_not_the_shape_is_invalid_input
FAILED sim/tests/unit/pop/test_pop_gate_numbers.py::test_a_build_with_a_model_that_misses_the_shape_exits_2
========================= 2 failed, 21 passed in 2.75s =========================
```
<!-- /evidence E16 -->

Ticket #65, S3b: the other new cases that pass on the head's code, each against a changed copy of the tree as it ends (c4 to c8, one change in config.py each; c0 above is their control). A command that starts with cd /tmp/aiops-65-r1/c ran on that copy, whatever its code fingerprint says.

<!-- evidence E17 -->
**E17: exit 1** · 2026-12-30 02:19:35 UTC · 0 s · commit `1635e80dd384` · code `4a6a4be768bb` · 5 lines · SHA-256 `66031f9657fb7cd4451ac4c609dfe19efa25ed5305847e830ace9b88c62ad47e`

```
$ diff -rq --exclude=__pycache__ --exclude=.pytest_cache --exclude=.ruff_cache --exclude=simkit.egg-info sim /tmp/aiops-65-r1/c4/sim; diff sim/simkit/pop/config.py /tmp/aiops-65-r1/c4/sim/simkit/pop/config.py
Files sim/simkit/pop/config.py and /tmp/aiops-65-r1/c4/sim/simkit/pop/config.py differ
590c590
<         if summable and abs(sum(vals) - 1.0) > 1e-9:
---
>         if summable and abs(sum(vals) - 1.0) > float("inf"):
```
<!-- /evidence E17 -->

<!-- evidence E18 -->
**E18: exit 1** · 2026-12-30 02:19:40 UTC · 11 s · commit `1635e80dd384` · code `4a6a4be768bb` · 105 lines, the last 60 shown · SHA-256 `1abd8fa641746b28a5921340f24b51819b013f7febc748eda596559e83dd5b31`

```
$ cd /tmp/aiops-65-r1/c4 && bash sim/tools/host_checks.sh sim/tests/unit/pop/test_pop_gate_numbers.py -vv

raw = {'note': 'INVENTED test trip model (M5a D7, design §7): every value is made up, so the build can be tested end to end...., 'citation': 'Synthetic fixture, invented values', 'url': 'https://example.invalid/synthetic', 'where': 'none'}], ...}
expected = ['purposes[0].shares: shares sum to inf, not 1']

    def _gate_gives(raw, expected: list[str]) -> None:
        reasons = config.gate(raw, ENV)
        if reasons != expected:
>           pytest.fail(f"gate gave {str(reasons)[:300]}")
E           Failed: gate gave []

sim/tests/unit/pop/test_pop_gate_numbers.py:51: Failed
_________ test_an_integer_a_float_can_hold_is_refused_through_the_sum __________

tmp_path = PosixPath('/tmp/pytest-of-root/pytest-0/test_an_integer_a_float_can_ho0')

    def test_an_integer_a_float_can_hold_is_refused_through_the_sum(tmp_path):
        raw = config.load_trip_model(_written(tmp_path, _text_with_share(str(10**308))))
        assert raw["purposes"][0]["shares"]["leisure"] == 10**308
>       _gate_gives(raw, ["purposes[0].shares: shares sum to 1e+308, not 1"])

sim/tests/unit/pop/test_pop_gate_numbers.py:168:
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

raw = {'note': 'INVENTED test trip model (M5a D7, design §7): every value is made up, so the build can be tested end to end...., 'citation': 'Synthetic fixture, invented values', 'url': 'https://example.invalid/synthetic', 'where': 'none'}], ...}
expected = ['purposes[0].shares: shares sum to 1e+308, not 1']

    def _gate_gives(raw, expected: list[str]) -> None:
        reasons = config.gate(raw, ENV)
        if reasons != expected:
>           pytest.fail(f"gate gave {str(reasons)[:300]}")
E           Failed: gate gave []

sim/tests/unit/pop/test_pop_gate_numbers.py:51: Failed
________ test_1_0e309_loads_as_infinity_and_is_refused_through_the_sum _________

tmp_path = PosixPath('/tmp/pytest-of-root/pytest-0/test_1_0e309_loads_as_infinity0')

    def test_1_0e309_loads_as_infinity_and_is_refused_through_the_sum(tmp_path):
        raw = config.load_trip_model(_written(tmp_path, _text_with_share("1.0e+309")))
        assert raw["purposes"][0]["shares"]["leisure"] == float("inf")
>       _gate_gives(raw, ["purposes[0].shares: shares sum to inf, not 1"])

sim/tests/unit/pop/test_pop_gate_numbers.py:174:
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

raw = {'note': 'INVENTED test trip model (M5a D7, design §7): every value is made up, so the build can be tested end to end...., 'citation': 'Synthetic fixture, invented values', 'url': 'https://example.invalid/synthetic', 'where': 'none'}], ...}
expected = ['purposes[0].shares: shares sum to inf, not 1']

    def _gate_gives(raw, expected: list[str]) -> None:
        reasons = config.gate(raw, ENV)
        if reasons != expected:
>           pytest.fail(f"gate gave {str(reasons)[:300]}")
E           Failed: gate gave []

sim/tests/unit/pop/test_pop_gate_numbers.py:51: Failed
=========================== short test summary info ============================
FAILED sim/tests/unit/pop/test_pop_gate_numbers.py::test_infinity_alone_is_still_refused_through_the_sum
FAILED sim/tests/unit/pop/test_pop_gate_numbers.py::test_an_integer_a_float_can_hold_is_refused_through_the_sum
FAILED sim/tests/unit/pop/test_pop_gate_numbers.py::test_1_0e309_loads_as_infinity_and_is_refused_through_the_sum
========================= 3 failed, 20 passed in 2.78s =========================
```
<!-- /evidence E18 -->

<!-- evidence E19 -->
**E19: exit 1** · 2026-12-30 02:19:57 UTC · 0 s · commit `1635e80dd384` · code `4a6a4be768bb` · 4 lines · SHA-256 `ea56a7ae86771dde78028608994b7763f58776bebf18980b955fb3e635f5ef55`

```
$ diff -rq --exclude=__pycache__ --exclude=.pytest_cache --exclude=.ruff_cache --exclude=simkit.egg-info sim /tmp/aiops-65-r1/c5/sim; diff sim/simkit/pop/config.py /tmp/aiops-65-r1/c5/sim/simkit/pop/config.py
Files sim/simkit/pop/config.py and /tmp/aiops-65-r1/c5/sim/simkit/pop/config.py differ
583,584d582
<             if v < 0:
<                 reasons.append(f"{block_name}.{k}: negative")
```
<!-- /evidence E19 -->

<!-- evidence E20 -->
**E20: exit 1** · 2026-12-30 02:20:02 UTC · 11 s · commit `1635e80dd384` · code `4a6a4be768bb` · 80 lines, the last 60 shown · SHA-256 `4218bf5aea1e8c28bd5e817f0bfad25a677a51609ac31b373977faa79185401f`

```
$ cd /tmp/aiops-65-r1/c5 && bash sim/tools/host_checks.sh sim/tests/unit/pop/test_pop_gate_numbers.py -vv
sim/tests/unit/pop/test_pop_gate_numbers.py::test_an_integer_beyond_the_float_range_is_a_gate_reason[negative] FAILED [ 43%]
sim/tests/unit/pop/test_pop_gate_numbers.py::test_an_integer_beyond_the_float_range_written_in_yaml_is_a_gate_reason PASSED [ 47%]
sim/tests/unit/pop/test_pop_gate_numbers.py::test_a_build_with_an_integer_beyond_the_float_range_writes_no_trips PASSED [ 52%]
sim/tests/unit/pop/test_pop_gate_numbers.py::test_an_integer_a_float_can_hold_is_refused_through_the_sum PASSED [ 56%]
sim/tests/unit/pop/test_pop_gate_numbers.py::test_1_0e309_loads_as_infinity_and_is_refused_through_the_sum PASSED [ 60%]
sim/tests/unit/pop/test_pop_gate_numbers.py::test_1e309_loads_as_text_and_is_refused_as_not_a_number PASSED [ 65%]
sim/tests/unit/pop/test_pop_gate_numbers.py::test_a_trip_model_that_is_not_a_mapping_fails_the_gate[list] PASSED [ 69%]
sim/tests/unit/pop/test_pop_gate_numbers.py::test_a_trip_model_that_is_not_a_mapping_fails_the_gate[number] PASSED [ 73%]
sim/tests/unit/pop/test_pop_gate_numbers.py::test_a_trip_model_that_is_not_a_mapping_fails_the_gate[text] PASSED [ 78%]
sim/tests/unit/pop/test_pop_gate_numbers.py::test_a_trip_model_that_is_not_a_mapping_fails_the_gate[empty] PASSED [ 82%]
sim/tests/unit/pop/test_pop_gate_numbers.py::test_a_build_with_a_trip_model_that_is_not_a_mapping_writes_no_trips[list] PASSED [ 86%]
sim/tests/unit/pop/test_pop_gate_numbers.py::test_a_build_with_a_trip_model_that_is_not_a_mapping_writes_no_trips[empty] PASSED [ 91%]
sim/tests/unit/pop/test_pop_gate_numbers.py::test_a_model_that_meets_every_gate_rule_but_not_the_shape_is_invalid_input PASSED [ 95%]
sim/tests/unit/pop/test_pop_gate_numbers.py::test_a_build_with_a_model_that_misses_the_shape_exits_2 PASSED [100%]

=================================== FAILURES ===================================
_______ test_infinity_beside_minus_infinity_is_still_refused_as_negative _______

    def test_infinity_beside_minus_infinity_is_still_refused_as_negative():
        raw = _raw()
        raw["purposes"][0]["shares"] = {"leisure": float("inf"), "work": float("-inf")}  # their sum is NaN
>       _gate_gives(raw, ["purposes[0].shares.work: negative"])

sim/tests/unit/pop/test_pop_gate_numbers.py:134:
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

raw = {'note': 'INVENTED test trip model (M5a D7, design §7): every value is made up, so the build can be tested end to end...., 'citation': 'Synthetic fixture, invented values', 'url': 'https://example.invalid/synthetic', 'where': 'none'}], ...}
expected = ['purposes[0].shares.work: negative']

    def _gate_gives(raw, expected: list[str]) -> None:
        reasons = config.gate(raw, ENV)
        if reasons != expected:
>           pytest.fail(f"gate gave {str(reasons)[:300]}")
E           Failed: gate gave []

sim/tests/unit/pop/test_pop_gate_numbers.py:51: Failed
______ test_an_integer_beyond_the_float_range_is_a_gate_reason[negative] _______

value = -10000000000000000...0000000000000000000
expected = ['purposes[0].shares.leisure: an integer beyond the float range is not a share', 'purposes[0].shares.leisure: negative']

    @pytest.mark.parametrize(("value", "expected"), [
        pytest.param(10**309, [BEYOND], id="positive"),
        pytest.param(-10**309, [BEYOND, f"{LEISURE}: negative"], id="negative"),
    ])
    def test_an_integer_beyond_the_float_range_is_a_gate_reason(value, expected):
        raw = _raw()
        raw["purposes"][0]["shares"]["leisure"] = value
        reasons = config.gate(raw, ENV)
        if any("0000000000" in r for r in reasons):
            pytest.fail(f"a gate reason prints the integer's digits: {str(reasons)[:150]}")
        if reasons != expected:
>           pytest.fail(f"gate gave {str(reasons)[:300]}")
E           Failed: gate gave ['purposes[0].shares.leisure: an integer beyond the float range is not a share']

sim/tests/unit/pop/test_pop_gate_numbers.py:151: Failed
=========================== short test summary info ============================
FAILED sim/tests/unit/pop/test_pop_gate_numbers.py::test_infinity_beside_minus_infinity_is_still_refused_as_negative
FAILED sim/tests/unit/pop/test_pop_gate_numbers.py::test_an_integer_beyond_the_float_range_is_a_gate_reason[negative]
========================= 2 failed, 21 passed in 2.77s =========================
```
<!-- /evidence E20 -->

<!-- evidence E21 -->
**E21: exit 1** · 2026-12-30 02:20:20 UTC · 0 s · commit `1635e80dd384` · code `4a6a4be768bb` · 5 lines · SHA-256 `32f2bd79462f64ee7f9ada4d8f45731c9fbb4d29b6117879928bafa40c25a18f`

```
$ diff -rq --exclude=__pycache__ --exclude=.pytest_cache --exclude=.ruff_cache --exclude=simkit.egg-info sim /tmp/aiops-65-r1/c6/sim; diff sim/simkit/pop/config.py /tmp/aiops-65-r1/c6/sim/simkit/pop/config.py
Files sim/simkit/pop/config.py and /tmp/aiops-65-r1/c6/sim/simkit/pop/config.py differ
577c577
<                     reasons.append(f"{block_name}.{k}: {v!r} is not a number")
---
>                     pass
```
<!-- /evidence E21 -->

<!-- evidence E22 -->
**E22: exit 1** · 2026-12-30 02:20:26 UTC · 12 s · commit `1635e80dd384` · code `4a6a4be768bb` · 61 lines, the last 60 shown · SHA-256 `210cf409c6018be0dbc552f4ebbaddda7a446517c0bdf7b68d91ed898e24a8b8`

```
$ cd /tmp/aiops-65-r1/c6 && bash sim/tools/host_checks.sh sim/tests/unit/pop/test_pop_gate_numbers.py -vv
[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
All checks passed!
============================= test session starts ==============================
platform linux -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0 -- /usr/local/bin/python3.12
cachedir: .pytest_cache
rootdir: /w/sim
configfile: pyproject.toml
collecting ... collected 23 items

sim/tests/unit/pop/test_pop_gate_numbers.py::test_a_nan_share_is_a_gate_reason[trips_per_day] PASSED [  4%]
sim/tests/unit/pop/test_pop_gate_numbers.py::test_a_nan_share_is_a_gate_reason[purposes] PASSED [  8%]
sim/tests/unit/pop/test_pop_gate_numbers.py::test_a_nan_share_is_a_gate_reason[modes] PASSED [ 13%]
sim/tests/unit/pop/test_pop_gate_numbers.py::test_a_nan_share_is_a_gate_reason[depart-bin] PASSED [ 17%]
sim/tests/unit/pop/test_pop_gate_numbers.py::test_a_nan_share_written_in_yaml_is_a_gate_reason PASSED [ 21%]
sim/tests/unit/pop/test_pop_gate_numbers.py::test_a_build_with_a_nan_share_writes_no_trips PASSED [ 26%]
sim/tests/unit/pop/test_pop_gate_numbers.py::test_infinity_alone_is_still_refused_through_the_sum PASSED [ 30%]
sim/tests/unit/pop/test_pop_gate_numbers.py::test_infinity_beside_minus_infinity_is_still_refused_as_negative PASSED [ 34%]
sim/tests/unit/pop/test_pop_gate_numbers.py::test_an_integer_beyond_the_float_range_is_a_gate_reason[positive] PASSED [ 39%]
sim/tests/unit/pop/test_pop_gate_numbers.py::test_an_integer_beyond_the_float_range_is_a_gate_reason[negative] PASSED [ 43%]
sim/tests/unit/pop/test_pop_gate_numbers.py::test_an_integer_beyond_the_float_range_written_in_yaml_is_a_gate_reason PASSED [ 47%]
sim/tests/unit/pop/test_pop_gate_numbers.py::test_a_build_with_an_integer_beyond_the_float_range_writes_no_trips PASSED [ 52%]
sim/tests/unit/pop/test_pop_gate_numbers.py::test_an_integer_a_float_can_hold_is_refused_through_the_sum PASSED [ 56%]
sim/tests/unit/pop/test_pop_gate_numbers.py::test_1_0e309_loads_as_infinity_and_is_refused_through_the_sum PASSED [ 60%]
sim/tests/unit/pop/test_pop_gate_numbers.py::test_1e309_loads_as_text_and_is_refused_as_not_a_number FAILED [ 65%]
sim/tests/unit/pop/test_pop_gate_numbers.py::test_a_trip_model_that_is_not_a_mapping_fails_the_gate[list] PASSED [ 69%]
sim/tests/unit/pop/test_pop_gate_numbers.py::test_a_trip_model_that_is_not_a_mapping_fails_the_gate[number] PASSED [ 73%]
sim/tests/unit/pop/test_pop_gate_numbers.py::test_a_trip_model_that_is_not_a_mapping_fails_the_gate[text] PASSED [ 78%]
sim/tests/unit/pop/test_pop_gate_numbers.py::test_a_trip_model_that_is_not_a_mapping_fails_the_gate[empty] PASSED [ 82%]
sim/tests/unit/pop/test_pop_gate_numbers.py::test_a_build_with_a_trip_model_that_is_not_a_mapping_writes_no_trips[list] PASSED [ 86%]
sim/tests/unit/pop/test_pop_gate_numbers.py::test_a_build_with_a_trip_model_that_is_not_a_mapping_writes_no_trips[empty] PASSED [ 91%]
sim/tests/unit/pop/test_pop_gate_numbers.py::test_a_model_that_meets_every_gate_rule_but_not_the_shape_is_invalid_input PASSED [ 95%]
sim/tests/unit/pop/test_pop_gate_numbers.py::test_a_build_with_a_model_that_misses_the_shape_exits_2 PASSED [100%]

=================================== FAILURES ===================================
___________ test_1e309_loads_as_text_and_is_refused_as_not_a_number ____________

tmp_path = PosixPath('/tmp/pytest-of-root/pytest-0/test_1e309_loads_as_text_and_i0')

    def test_1e309_loads_as_text_and_is_refused_as_not_a_number(tmp_path):
        raw = config.load_trip_model(_written(tmp_path, _text_with_share("1e309")))  # no dot: YAML 1.1 reads it as text
        assert raw["purposes"][0]["shares"]["leisure"] == "1e309"
>       _gate_gives(raw, [f"{LEISURE}: '1e309' is not a number"])

sim/tests/unit/pop/test_pop_gate_numbers.py:180:
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

raw = {'note': 'INVENTED test trip model (M5a D7, design §7): every value is made up, so the build can be tested end to end...., 'citation': 'Synthetic fixture, invented values', 'url': 'https://example.invalid/synthetic', 'where': 'none'}], ...}
expected = ["purposes[0].shares.leisure: '1e309' is not a number"]

    def _gate_gives(raw, expected: list[str]) -> None:
        reasons = config.gate(raw, ENV)
        if reasons != expected:
>           pytest.fail(f"gate gave {str(reasons)[:300]}")
E           Failed: gate gave []

sim/tests/unit/pop/test_pop_gate_numbers.py:51: Failed
=========================== short test summary info ============================
FAILED sim/tests/unit/pop/test_pop_gate_numbers.py::test_1e309_loads_as_text_and_is_refused_as_not_a_number
========================= 1 failed, 22 passed in 2.76s =========================
```
<!-- /evidence E22 -->

<!-- evidence E23 -->
**E23: exit 1** · 2026-12-30 02:20:44 UTC · 0 s · commit `1635e80dd384` · code `4a6a4be768bb` · 5 lines · SHA-256 `be6d2f5de37a2a6b16e043f9f876dbc25087b902b28874f1fd431865c92d6223`

```
$ diff -rq --exclude=__pycache__ --exclude=.pytest_cache --exclude=.ruff_cache --exclude=simkit.egg-info sim /tmp/aiops-65-r1/c7/sim; diff sim/simkit/pop/config.py /tmp/aiops-65-r1/c7/sim/simkit/pop/config.py
Files sim/simkit/pop/config.py and /tmp/aiops-65-r1/c7/sim/simkit/pop/config.py differ
90c90
<                 key = self.construct_object(key_node, deep=True)  # cached per node: built once
---
>                 key = str(self.construct_object(key_node, deep=True))  # cached per node: built once
```
<!-- /evidence E23 -->

<!-- evidence E24 -->
**E24: exit 1** · 2026-12-30 02:20:50 UTC · 12 s · commit `1635e80dd384` · code `4a6a4be768bb` · 226 lines, the last 60 shown · SHA-256 `fb478663f202ff90fcb26da564ff7f66b244088eb5ea0b70f3f76d51e2f709bf`

```
$ cd /tmp/aiops-65-r1/c7 && bash sim/tools/host_checks.sh sim/tests/unit/pop/test_pop_yaml_loader.py -vv

tmp_path = PosixPath('/tmp/pytest-of-root/pytest-0/test_two_keys_that_stay_apart_0')

    def test_two_keys_that_stay_apart_as_loaded_are_not_a_repeated_key(tmp_path):
        path = tmp_path / "model.yaml"
        path.write_text('0: x\n"0": y\n', encoding="utf-8")
>       assert config.load_trip_model(path) == {0: "x", "0": "y"}
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^

sim/tests/unit/pop/test_pop_yaml_loader.py:249:
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
sim/simkit/pop/config.py:794: in load_trip_model
    return _load_yaml(path, "trip model")
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

path = PosixPath('/tmp/pytest-of-root/pytest-0/test_two_keys_that_stay_apart_0/model.yaml')
what = 'trip model'

    def _load_yaml(path: Path, what: str):
        # The classes below are the known ways a read fails, not all of them: a path that holds a NUL byte, for one,
        # raises ValueError and is not caught.
        try:
            text = path.read_text(encoding="utf-8")
        except FileNotFoundError as exc:
            raise MissingInput(f"{what} {path} not found") from exc
        except PermissionError as exc:
            raise InputAccessDenied(f"{what} {path} cannot be read: {exc.strerror or exc}") from exc
        except OSError as exc:  # a folder, a path under a file, a symlink loop, an I/O error
            raise InputUnreadable(f"{what} {path} cannot be read: {exc.strerror or exc}") from exc
        except UnicodeDecodeError as exc:
            raise InvalidInput(f"{what} {path} is not UTF-8 text: {exc}") from exc
        # An exception of the load that is not a `yaml.YAMLError` is not handled here. The known ones, not all: ValueError
        # (an unquoted date that does not exist, 2026-02-30; `0x_`; an integer of more than 4300 digits), KeyError,
        # IndexError or AttributeError (`!!bool`, `!!int`, `!!timestamp` on text that is not one), RecursionError (depth).
        try:
            loader = _UniqueKeyLoader(text)  # inside the try: the reader refuses unprintable characters here
            try:
                node = loader.get_single_node()
                if node is None:
                    return None
                # Before construction: a mapping that merges itself (`&a {<<: *a}`) would recurse without end in
                # `flatten_mapping`.
                loop = _self_reference(node)
                if loop is not None:
                    raise InvalidInput(f"{what} {path} holds an alias that refers to itself: the value that starts at "
                                       f"line {loop.start_mark.line + 1} contains itself")
                return loader.construct_document(node)
            finally:
                loader.dispose()
        except _RepeatedKey as exc:
>           raise InvalidInput(f"{what} {path} repeats a key: {exc.second!r} at line {exc.second_line} is the same key "
                               f"as {exc.first!r} at line {exc.first_line}; a mapping may write each key once") from exc
E           simkit.errors.InvalidInput: trip model /tmp/pytest-of-root/pytest-0/test_two_keys_that_stay_apart_0/model.yaml repeats a key: '0' at line 2 is the same key as '0' at line 1; a mapping may write each key once

sim/simkit/pop/config.py:174: InvalidInput
=========================== short test summary info ============================
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_two_spellings_that_load_as_one_key_are_refused[1-and-1.0]
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_two_keys_that_stay_apart_as_loaded_are_not_a_repeated_key
========================= 2 failed, 39 passed in 3.64s =========================
```
<!-- /evidence E24 -->

<!-- evidence E25 -->
**E25: exit 1** · 2026-12-30 02:21:09 UTC · 0 s · commit `1635e80dd384` · code `4a6a4be768bb` · 5 lines · SHA-256 `69bb88d7cb4ae1d2f37ea53450b35949faf975ec7e642d81968958e98ffc4de2`

```
$ diff -rq --exclude=__pycache__ --exclude=.pytest_cache --exclude=.ruff_cache --exclude=simkit.egg-info sim /tmp/aiops-65-r1/c8/sim; diff sim/simkit/pop/config.py /tmp/aiops-65-r1/c8/sim/simkit/pop/config.py
Files sim/simkit/pop/config.py and /tmp/aiops-65-r1/c8/sim/simkit/pop/config.py differ
80c80
<         seen: dict = {}  # loaded key -> its key node, for this mapping only
---
>         seen = self.__dict__.setdefault("_seen", {})  # loaded key -> its key node, for the whole document
```
<!-- /evidence E25 -->

<!-- evidence E26 -->
**E26: exit 1** · 2026-12-30 02:21:19 UTC · 12 s · commit `1635e80dd384` · code `4a6a4be768bb` · 1483 lines, the last 60 shown · SHA-256 `b08b2e087cc2fe0d9d7408059a18eddb010984418d9c46a7a08ae3cda148f057`

```
$ cd /tmp/aiops-65-r1/c8 && bash sim/tools/host_checks.sh sim/tests/unit/pop/test_pop_yaml_loader.py -vv
message = "settings file /tmp/pytest-of-root/pytest-0/test_a_build_with_an_alias_tha0/region/settings.yaml repeats a key: 'household_size' at line 63 is the same key as 'household_size' at line 59; a mapping may write each key once"
topic = 'the alias', what = 'trip model'
path = PosixPath('/tmp/pytest-of-root/pytest-0/test_a_build_with_an_alias_tha0/model.yaml')
parts = ('an alias that refers to itself',)

    def _holds(message, topic: str, what: str, path: Path, *parts: str) -> None:
        """The message starts with which file it is and its path, and holds every part; else one line says what it was."""
        text = str(message)
        if not text.startswith(f"{what} {path} ") or any(part not in text for part in parts):
>           pytest.fail(f"refused, but not for {topic}: {_first_line(text)[:150]}")
E           Failed: refused, but not for the alias: settings file /tmp/pytest-of-root/pytest-0/test_a_build_with_an_alias_tha0/region/settings.yaml repeats a key: 'household_size' at line 63 is the same

sim/tests/unit/pop/test_pop_yaml_loader.py:61: Failed
___________ test_a_build_with_a_trip_model_that_is_not_yaml_exits_2 ____________

tmp_path = PosixPath('/tmp/pytest-of-root/pytest-0/test_a_build_with_a_trip_model0')

    def test_a_build_with_a_trip_model_that_is_not_yaml_exits_2(tmp_path):
        settings = popfix.region(tmp_path / "region")
        model = tmp_path / "model.yaml"
        model.write_text("a: [1\n", encoding="utf-8")
        r = _build(settings, tmp_path / "store", model)
        reason = _refused(r, tmp_path / "store", 2, "invalid_input")
>       _holds(reason, "the YAML error", "trip model", model, "is not YAML")

sim/tests/unit/pop/test_pop_yaml_loader.py:320:
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

message = "settings file /tmp/pytest-of-root/pytest-0/test_a_build_with_a_trip_model0/region/settings.yaml repeats a key: 'household_size' at line 63 is the same key as 'household_size' at line 59; a mapping may write each key once"
topic = 'the YAML error', what = 'trip model'
path = PosixPath('/tmp/pytest-of-root/pytest-0/test_a_build_with_a_trip_model0/model.yaml')
parts = ('is not YAML',)

    def _holds(message, topic: str, what: str, path: Path, *parts: str) -> None:
        """The message starts with which file it is and its path, and holds every part; else one line says what it was."""
        text = str(message)
        if not text.startswith(f"{what} {path} ") or any(part not in text for part in parts):
>           pytest.fail(f"refused, but not for {topic}: {_first_line(text)[:150]}")
E           Failed: refused, but not for the YAML error: settings file /tmp/pytest-of-root/pytest-0/test_a_build_with_a_trip_model0/region/settings.yaml repeats a key: 'household_size' at line 63 is the same

sim/tests/unit/pop/test_pop_yaml_loader.py:61: Failed
=========================== short test summary info ============================
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_build_with_a_file_that_is_not_utf8_exits_2[sources]
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_build_with_a_file_that_is_not_utf8_exits_2[trip-model]
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_build_with_a_folder_exits_3[sources]
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_build_with_a_folder_exits_3[trip-model]
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_file_that_cannot_be_read_is_access_denied[settings]
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_file_that_cannot_be_read_is_access_denied[sources]
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_file_that_cannot_be_read_is_access_denied[trip-model]
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_build_with_a_file_that_cannot_be_read_exits_3[sources]
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_build_with_a_file_that_cannot_be_read_exits_3[trip-model]
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_the_committed_files_still_load[klang-valley]
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_the_committed_files_still_load[sources]
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_the_committed_files_still_load[trip-model-template]
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_the_committed_files_still_load[fixture-settings]
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_the_committed_files_still_load[fixture-trip-model]
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_build_with_a_repeated_key_in_the_trip_model_exits_2
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_build_with_an_alias_that_refers_to_itself_exits_2
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_build_with_a_trip_model_that_is_not_yaml_exits_2
======================== 17 failed, 24 passed in 3.44s =========================
```
<!-- /evidence E26 -->

Ticket #65, S4: the code as it ends: the seven verification commands of the brief, after the last edit.

<!-- evidence E27 -->
**E27: exit 0** · 2026-12-30 02:39:55 UTC · 0 s · commit `1635e80dd384` · code `4a6a4be768bb` · 2 lines · SHA-256 `a307b28a0e6b4008e79c95f118a603bd920bdb1ea663f3d6929f56a951bab75b`

```
$ git rev-parse HEAD origin/main
1635e80dd384b921b817e461f0d5b35b589b6abe
deba315dad070cdc5824e9d1de0b4bda145789fc
```
<!-- /evidence E27 -->

<!-- evidence E28 -->
**E28: exit 0** · 2026-12-30 02:40:00 UTC · 0 s · commit `1635e80dd384` · code `4a6a4be768bb` · 6 lines · SHA-256 `eec7a7ad75c52af5f128a8f0bbd4f7a466fdbb8729231f9f3642a3a21c0c62e7`

```
$ git status --short --untracked-files=all
 M docs/50-implementations/m5a-population.md
 M docs/60-evidence/m5a-population.md
 M sim/simkit/pop/config.py
?? docs/60-evidence/aiops-m5a-fix.md
?? sim/tests/unit/pop/test_pop_gate_numbers.py
?? sim/tests/unit/pop/test_pop_yaml_loader.py
```
<!-- /evidence E28 -->

<!-- evidence E29 -->
**E29: exit 0** · 2026-12-30 02:40:04 UTC · 0 s · commit `1635e80dd384` · code `4a6a4be768bb` · no output · SHA-256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`

```
$ git diff --check
```
<!-- /evidence E29 -->

<!-- evidence E30 -->
**E30: exit 0** · 2026-12-30 02:40:08 UTC · 40 s · commit `1635e80dd384` · code `4a6a4be768bb` · 338 lines, the last 20 shown · SHA-256 `dcd4741f97cb0f9f118a9808e62aa16f74c52678307a412216efefeb309addf8`

```
$ bash sim/tools/host_checks.sh sim/tests/unit/pop -vv
sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_repeated_key_is_refused_at_any_depth[in-a-list] PASSED [ 94%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_two_spellings_that_load_as_one_key_are_refused[1-and-1.0] PASSED [ 95%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_two_spellings_that_load_as_one_key_are_refused[yes-and-true] PASSED [ 95%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_two_spellings_that_load_as_one_key_are_refused[a-and-quoted-a] PASSED [ 95%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_two_keys_that_stay_apart_as_loaded_are_not_a_repeated_key PASSED [ 96%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_the_committed_files_still_load[klang-valley] PASSED [ 96%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_the_committed_files_still_load[sources] PASSED [ 96%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_the_committed_files_still_load[trip-model-template] PASSED [ 96%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_the_committed_files_still_load[fixture-settings] PASSED [ 97%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_the_committed_files_still_load[fixture-trip-model] PASSED [ 97%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_build_with_a_repeated_key_in_the_trip_model_exits_2 PASSED [ 97%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_an_alias_that_refers_to_itself_is_refused[settings] PASSED [ 98%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_an_alias_that_refers_to_itself_is_refused[sources] PASSED [ 98%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_an_alias_that_refers_to_itself_is_refused[trip-model] PASSED [ 98%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_build_with_an_alias_that_refers_to_itself_exits_2 PASSED [ 99%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_trip_model_that_is_not_yaml_is_invalid_input[open-bracket] PASSED [ 99%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_trip_model_that_is_not_yaml_is_invalid_input[unhashable-key] PASSED [ 99%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_build_with_a_trip_model_that_is_not_yaml_exits_2 PASSED [100%]

============================= 325 passed in 30.95s =============================
```
<!-- /evidence E30 -->

<!-- evidence E31 -->
**E31: exit 0** · 2026-12-30 02:40:59 UTC · 65 s · commit `1635e80dd384` · code `4a6a4be768bb` · 21 lines, the last 20 shown · SHA-256 `c35b98fedc872bd28623655458ef54a2503c187d5b1ab13b408d1670101ac41a`

```
$ bash sim/tools/host_checks.sh
[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
All checks passed!
........................................................................ [  6%]
........................................................................ [ 12%]
........................................................................ [ 19%]
........................................................................ [ 25%]
........................................................................ [ 32%]
........................................................................ [ 38%]
........................................................................ [ 45%]
........................................................................ [ 51%]
........................................................................ [ 58%]
........................................................................ [ 64%]
........................................................................ [ 71%]
........................................................................ [ 77%]
........................................................................ [ 84%]
........................................................................ [ 90%]
........................................................................ [ 97%]
..............................                                           [100%]
1110 passed, 125 deselected in 56.84s
```
<!-- /evidence E31 -->

<!-- evidence E32 -->
**E32: exit 0** · 2026-12-30 02:42:10 UTC · 0 s · commit `1635e80dd384` · code `4a6a4be768bb` · no output · SHA-256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`

```
$ ! grep -rnE "code_sha256.{0,12}[0-9a-f]{64}" --exclude-dir=.git --exclude-dir=node_modules .
```
<!-- /evidence E32 -->

<!-- evidence E33 -->
**E33: exit 0** · 2026-12-30 02:42:15 UTC · 0 s · commit `1635e80dd384` · code `4a6a4be768bb` · 10 lines · SHA-256 `e090aecfdf0bf0320c03ca7bb100933a2eff402872d4ae39d2f0e56f9b3b6cc4`

```
$ git diff -U0 -- docs/60-evidence/m5a-population.md
diff --git a/docs/60-evidence/m5a-population.md b/docs/60-evidence/m5a-population.md
index 12c5877..5527538 100644
--- a/docs/60-evidence/m5a-population.md
+++ b/docs/60-evidence/m5a-population.md
@@ -5 +5 @@ Real output of every task's verification command from `.kiro/specs/m5a-populatio
-Nothing ran against AWS. `cdk synth` ran only inside `infra/scripts/ci-local.sh`, in a container with no network and no credentials. The upload script ran only in its test, in a container, against a stub `aws` first on `PATH` with the environment sealed. Every table, polygon and trip model used here is the invented synthetic region (D7); no real figure was read. Tasks 12 and 15, each in its own s [line cut]
+Nothing ran against AWS. `cdk synth` ran only inside `infra/scripts/ci-local.sh`, in a container with no network and no credentials. The upload script ran only inside pytest cases, in a container, against a stub `aws` first on `PATH` with the environment sealed; the section of ticket #51 says which cases, and which copies of the script. Every table, polygon and trip model used here is the invente [line cut]
@@ -1408 +1408 @@ Run on 29 Dec 2026 (UTC) by Kiro's agents in the AIOps loop on the agent host (t
-- **Real figures.** The introduction of this document (line 5) names Tasks 12 and 15 as the exceptions to "no real figure was read". The two full host runs of this section are a further one: they include `test_klang_valley_settings_and_sources_load_and_agree` (`sim/tests/unit/pop/test_pop_config.py`), which checks the committed source files against their pinned hashes. The ticket asks that nothin [line cut]
+- **Real figures.** The two full host runs of this section include `test_klang_valley_settings_and_sources_load_and_agree` (`sim/tests/unit/pop/test_pop_config.py`), which checks the committed source files against their pinned hashes. The introduction of this document (line 5) names this section among the exceptions to "no real figure was read" since ticket #65 corrected it; as this section was f [line cut]
```
<!-- /evidence E33 -->

Ticket #67, S1: the code and the tests at the head, before any edit.

<!-- evidence E34 -->
**E34: exit 0** · 2026-12-30 04:16:30 UTC · 39 s · commit `57f1eaef0c89` · code `4a6a4be768bb` · 338 lines, the last 20 shown · SHA-256 `98453b92f5752963ca40e856a9c353a6bce27fba4ba225be526039b7570c71c5`

```
$ bash sim/tools/host_checks.sh sim/tests/unit/pop -vv
sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_repeated_key_is_refused_at_any_depth[in-a-list] PASSED [ 94%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_two_spellings_that_load_as_one_key_are_refused[1-and-1.0] PASSED [ 95%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_two_spellings_that_load_as_one_key_are_refused[yes-and-true] PASSED [ 95%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_two_spellings_that_load_as_one_key_are_refused[a-and-quoted-a] PASSED [ 95%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_two_keys_that_stay_apart_as_loaded_are_not_a_repeated_key PASSED [ 96%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_the_committed_files_still_load[klang-valley] PASSED [ 96%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_the_committed_files_still_load[sources] PASSED [ 96%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_the_committed_files_still_load[trip-model-template] PASSED [ 96%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_the_committed_files_still_load[fixture-settings] PASSED [ 97%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_the_committed_files_still_load[fixture-trip-model] PASSED [ 97%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_build_with_a_repeated_key_in_the_trip_model_exits_2 PASSED [ 97%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_an_alias_that_refers_to_itself_is_refused[settings] PASSED [ 98%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_an_alias_that_refers_to_itself_is_refused[sources] PASSED [ 98%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_an_alias_that_refers_to_itself_is_refused[trip-model] PASSED [ 98%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_build_with_an_alias_that_refers_to_itself_exits_2 PASSED [ 99%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_trip_model_that_is_not_yaml_is_invalid_input[open-bracket] PASSED [ 99%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_trip_model_that_is_not_yaml_is_invalid_input[unhashable-key] PASSED [ 99%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_build_with_a_trip_model_that_is_not_yaml_exits_2 PASSED [100%]

============================= 325 passed in 30.88s =============================
```
<!-- /evidence E34 -->

<!-- evidence E35 -->
**E35: exit 0** · 2026-12-30 04:17:17 UTC · 65 s · commit `57f1eaef0c89` · code `4a6a4be768bb` · 21 lines, the last 20 shown · SHA-256 `5af72815d1145dee45d26b9e4aac612a451f7634121004d3e32af94821017fbb`

```
$ bash sim/tools/host_checks.sh
[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
All checks passed!
........................................................................ [  6%]
........................................................................ [ 12%]
........................................................................ [ 19%]
........................................................................ [ 25%]
........................................................................ [ 32%]
........................................................................ [ 38%]
........................................................................ [ 45%]
........................................................................ [ 51%]
........................................................................ [ 58%]
........................................................................ [ 64%]
........................................................................ [ 71%]
........................................................................ [ 77%]
........................................................................ [ 84%]
........................................................................ [ 90%]
........................................................................ [ 97%]
..............................                                           [100%]
1110 passed, 125 deselected in 56.31s
```
<!-- /evidence E35 -->

Ticket #67, S2: the code at the head against the tests as they end. A command that starts with cd /tmp/aiops-67-r1/before ran on that copy of the tree (the head's tracked files plus the new test file), whatever its code fingerprint says.

<!-- evidence E36 -->
**E36: exit 0** · 2026-12-30 04:35:34 UTC · 0 s · commit `57f1eaef0c89` · code `dbffa7438134` · 4 lines · SHA-256 `44ff481ac590c1a969eaf8ec3f82acddc2b81c55cabd94fbfc5ba9d40a842d50`

```
$ sha256sum /tmp/aiops-67-r1/before/sim/simkit/pop/config.py && git show HEAD:sim/simkit/pop/config.py | sha256sum && sha256sum sim/tests/unit/pop/test_pop_gate_approver.py /tmp/aiops-67-r1/before/sim/tests/unit/pop/test_pop_gate_approver.py
b0d45c8824f518c0d9edc5e2616b0ec7092652dec9ba77415376077b3b7ef4c5  /tmp/aiops-67-r1/before/sim/simkit/pop/config.py
b0d45c8824f518c0d9edc5e2616b0ec7092652dec9ba77415376077b3b7ef4c5  -
f4cf5cd0da51fa3b8294095c90f5cf7c404f3e49177a3eebc8d43d808a171096  sim/tests/unit/pop/test_pop_gate_approver.py
f4cf5cd0da51fa3b8294095c90f5cf7c404f3e49177a3eebc8d43d808a171096  /tmp/aiops-67-r1/before/sim/tests/unit/pop/test_pop_gate_approver.py
```
<!-- /evidence E36 -->

<!-- evidence E37 -->
**E37: exit 1** · 2026-12-30 04:35:39 UTC · 9 s · commit `57f1eaef0c89` · code `dbffa7438134` · 19 lines · SHA-256 `72b3a38d51a45f1dafb8e1cd0574a42e19440a2de7f0d1eff5faea089c51ab97`

```
$ cd /tmp/aiops-67-r1/before && bash sim/tools/host_checks.sh sim/tests/unit/pop/test_pop_gate_approver.py -vvv --tb=no

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
All checks passed!
============================= test session starts ==============================
platform linux -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0 -- /usr/local/bin/python3.12
cachedir: .pytest_cache
rootdir: /w/sim
configfile: pyproject.toml
collecting ... collected 3 items

sim/tests/unit/pop/test_pop_gate_approver.py::test_a_binary_approver_is_refused_at_the_gate FAILED [ 33%]
sim/tests/unit/pop/test_pop_gate_approver.py::test_a_build_with_a_binary_approver_writes_no_trips_without_the_variable FAILED [ 66%]
sim/tests/unit/pop/test_pop_gate_approver.py::test_a_binary_approver_is_accepted_with_the_variable_set_to_1 PASSED [100%]

=========================== short test summary info ============================
FAILED sim/tests/unit/pop/test_pop_gate_approver.py::test_a_binary_approver_is_refused_at_the_gate - Failed: the gate gave [] with the variable not set
FAILED sim/tests/unit/pop/test_pop_gate_approver.py::test_a_build_with_a_binary_approver_writes_no_trips_without_the_variable - Failed: exit 0; trips.parquet written; trips reasons []; the manifest's trips.written is True
========================= 2 failed, 1 passed in 1.23s ==========================
```
<!-- /evidence E37 -->

Ticket #67, S3: the acceptance case against two copies of the tree as it ends. c0 is the unchanged control; c1 changes one hunk of config.py so that the bytes form is refused whatever the variable says. A command that starts with cd /tmp/aiops-67-r1/c ran on that copy, whatever its code fingerprint says.

<!-- evidence E38 -->
**E38: exit 0** · 2026-12-30 04:37:07 UTC · 0 s · commit `57f1eaef0c89` · code `dbffa7438134` · 4 lines · SHA-256 `444a9ce48c0184e6880c6125a9986b549ac93bb9799c4074513497fabd834d06`

```
$ sha256sum sim/simkit/pop/config.py /tmp/aiops-67-r1/c0/sim/simkit/pop/config.py sim/tests/unit/pop/test_pop_gate_approver.py /tmp/aiops-67-r1/c0/sim/tests/unit/pop/test_pop_gate_approver.py
9484abeb7a1cd1e9040e17f7f097b60016fbe4677d40bd3591e7cf34f595412f  sim/simkit/pop/config.py
9484abeb7a1cd1e9040e17f7f097b60016fbe4677d40bd3591e7cf34f595412f  /tmp/aiops-67-r1/c0/sim/simkit/pop/config.py
f4cf5cd0da51fa3b8294095c90f5cf7c404f3e49177a3eebc8d43d808a171096  sim/tests/unit/pop/test_pop_gate_approver.py
f4cf5cd0da51fa3b8294095c90f5cf7c404f3e49177a3eebc8d43d808a171096  /tmp/aiops-67-r1/c0/sim/tests/unit/pop/test_pop_gate_approver.py
```
<!-- /evidence E38 -->

<!-- evidence E39 -->
**E39: exit 0** · 2026-12-30 04:37:13 UTC · 9 s · commit `57f1eaef0c89` · code `dbffa7438134` · 16 lines · SHA-256 `07cb098609d7b6b202c2264c924bca8119c0c9a32f112b389aabfd2fa8081dcd`

```
$ cd /tmp/aiops-67-r1/c0 && bash sim/tools/host_checks.sh sim/tests/unit/pop/test_pop_gate_approver.py -vv

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
All checks passed!
============================= test session starts ==============================
platform linux -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0 -- /usr/local/bin/python3.12
cachedir: .pytest_cache
rootdir: /w/sim
configfile: pyproject.toml
collecting ... collected 3 items

sim/tests/unit/pop/test_pop_gate_approver.py::test_a_binary_approver_is_refused_at_the_gate PASSED [ 33%]
sim/tests/unit/pop/test_pop_gate_approver.py::test_a_build_with_a_binary_approver_writes_no_trips_without_the_variable PASSED [ 66%]
sim/tests/unit/pop/test_pop_gate_approver.py::test_a_binary_approver_is_accepted_with_the_variable_set_to_1 PASSED [100%]

============================== 3 passed in 0.72s ===============================
```
<!-- /evidence E39 -->

<!-- evidence E40 -->
**E40: exit 1** · 2026-12-30 04:37:28 UTC · 0 s · commit `57f1eaef0c89` · code `dbffa7438134` · 5 lines · SHA-256 `c0586d6cbf1767b265ce3fadc1ec3f647cd22b2d5c0e9ff8619018c83f9df252`

```
$ diff sim/simkit/pop/config.py /tmp/aiops-67-r1/c1/sim/simkit/pop/config.py
537c537,538
<     elif _is_synthetic_approver(approval.get("by")) and environ.get(SYNTHETIC_ENV) != "1":
---
>     elif _is_synthetic_approver(approval.get("by")) and (isinstance(approval.get("by"), bytes)
>                                                          or environ.get(SYNTHETIC_ENV) != "1"):
```
<!-- /evidence E40 -->

<!-- evidence E41 -->
**E41: exit 1** · 2026-12-30 04:37:35 UTC · 9 s · commit `57f1eaef0c89` · code `dbffa7438134` · 31 lines · SHA-256 `237f1e06d6ddc043c801cbfcf4e792b80d78b495ed02a8a6c082ef839e3160c1`

```
$ cd /tmp/aiops-67-r1/c1 && bash sim/tools/host_checks.sh sim/tests/unit/pop/test_pop_gate_approver.py -vv

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
All checks passed!
============================= test session starts ==============================
platform linux -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0 -- /usr/local/bin/python3.12
cachedir: .pytest_cache
rootdir: /w/sim
configfile: pyproject.toml
collecting ... collected 3 items

sim/tests/unit/pop/test_pop_gate_approver.py::test_a_binary_approver_is_refused_at_the_gate PASSED [ 33%]
sim/tests/unit/pop/test_pop_gate_approver.py::test_a_build_with_a_binary_approver_writes_no_trips_without_the_variable PASSED [ 66%]
sim/tests/unit/pop/test_pop_gate_approver.py::test_a_binary_approver_is_accepted_with_the_variable_set_to_1 FAILED [100%]

=================================== FAILURES ===================================
________ test_a_binary_approver_is_accepted_with_the_variable_set_to_1 _________

tmp_path = PosixPath('/tmp/pytest-of-root/pytest-0/test_a_binary_approver_is_acce0')

    def test_a_binary_approver_is_accepted_with_the_variable_set_to_1(tmp_path):
        path, raw = _binary_model(tmp_path)
        reasons = config.gate(raw, ALLOWED)
        if reasons != []:
>           pytest.fail(f"the gate gave {str(reasons)[:300]} with the variable set to 1")
E           Failed: the gate gave ["approved by 'synthetic fixture': a test fixture, refused outside tests"] with the variable set to 1

sim/tests/unit/pop/test_pop_gate_approver.py:89: Failed
=========================== short test summary info ============================
FAILED sim/tests/unit/pop/test_pop_gate_approver.py::test_a_binary_approver_is_accepted_with_the_variable_set_to_1
========================= 1 failed, 2 passed in 0.72s ==========================
```
<!-- /evidence E41 -->

Ticket #67, S4: the code as it ends: the seven verification commands of the brief, after the last edit.

<!-- evidence E42 -->
**E42: exit 0** · 2026-12-30 04:58:22 UTC · 0 s · commit `57f1eaef0c89` · code `dbffa7438134` · 2 lines · SHA-256 `c783d8ae37982102e6faf56ada8ad5c1a0737a0be300d96bd1b78067ff7e321e`

```
$ git rev-parse HEAD origin/main
57f1eaef0c89ba58003a6f34026ebbfd3d73dc83
deba315dad070cdc5824e9d1de0b4bda145789fc
```
<!-- /evidence E42 -->

<!-- evidence E43 -->
**E43: exit 0** · 2026-12-30 04:58:27 UTC · 0 s · commit `57f1eaef0c89` · code `dbffa7438134` · 4 lines · SHA-256 `e34555f3098070c93eb080a8a7e989bfa69dc84a5564151f67fa6642d265e6b2`

```
$ git status --short --untracked-files=all
 M docs/50-implementations/m5a-population.md
 M docs/60-evidence/aiops-m5a-fix.md
 M sim/simkit/pop/config.py
?? sim/tests/unit/pop/test_pop_gate_approver.py
```
<!-- /evidence E43 -->

<!-- evidence E44 -->
**E44: exit 0** · 2026-12-30 04:58:28 UTC · 0 s · commit `57f1eaef0c89` · code `dbffa7438134` · no output · SHA-256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`

```
$ git diff --check
```
<!-- /evidence E44 -->

<!-- evidence E45 -->
**E45: exit 0** · 2026-12-30 04:58:34 UTC · 40 s · commit `57f1eaef0c89` · code `dbffa7438134` · 341 lines, the last 20 shown · SHA-256 `b046b95cb78f13feed683c85be1031ab6d12e4e9cc4c84d8b930c5b084f9e1a8`

```
$ bash sim/tools/host_checks.sh sim/tests/unit/pop -vv
sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_repeated_key_is_refused_at_any_depth[in-a-list] PASSED [ 94%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_two_spellings_that_load_as_one_key_are_refused[1-and-1.0] PASSED [ 95%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_two_spellings_that_load_as_one_key_are_refused[yes-and-true] PASSED [ 95%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_two_spellings_that_load_as_one_key_are_refused[a-and-quoted-a] PASSED [ 95%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_two_keys_that_stay_apart_as_loaded_are_not_a_repeated_key PASSED [ 96%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_the_committed_files_still_load[klang-valley] PASSED [ 96%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_the_committed_files_still_load[sources] PASSED [ 96%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_the_committed_files_still_load[trip-model-template] PASSED [ 96%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_the_committed_files_still_load[fixture-settings] PASSED [ 97%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_the_committed_files_still_load[fixture-trip-model] PASSED [ 97%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_build_with_a_repeated_key_in_the_trip_model_exits_2 PASSED [ 97%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_an_alias_that_refers_to_itself_is_refused[settings] PASSED [ 98%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_an_alias_that_refers_to_itself_is_refused[sources] PASSED [ 98%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_an_alias_that_refers_to_itself_is_refused[trip-model] PASSED [ 98%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_build_with_an_alias_that_refers_to_itself_exits_2 PASSED [ 99%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_trip_model_that_is_not_yaml_is_invalid_input[open-bracket] PASSED [ 99%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_trip_model_that_is_not_yaml_is_invalid_input[unhashable-key] PASSED [ 99%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_build_with_a_trip_model_that_is_not_yaml_exits_2 PASSED [100%]

============================= 328 passed in 31.78s =============================
```
<!-- /evidence E45 -->

<!-- evidence E46 -->
**E46: exit 0** · 2026-12-30 04:59:28 UTC · 67 s · commit `57f1eaef0c89` · code `dbffa7438134` · 21 lines, the last 20 shown · SHA-256 `48703ba61f7e1660051c2b1ee85e0f06b6aff6fe08192683266d50b703e71d78`

```
$ bash sim/tools/host_checks.sh
[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
All checks passed!
........................................................................ [  6%]
........................................................................ [ 12%]
........................................................................ [ 19%]
........................................................................ [ 25%]
........................................................................ [ 32%]
........................................................................ [ 38%]
........................................................................ [ 45%]
........................................................................ [ 51%]
........................................................................ [ 58%]
........................................................................ [ 64%]
........................................................................ [ 71%]
........................................................................ [ 77%]
........................................................................ [ 84%]
........................................................................ [ 90%]
........................................................................ [ 97%]
.................................                                        [100%]
1113 passed, 125 deselected in 58.27s
```
<!-- /evidence E46 -->

<!-- evidence E47 -->
**E47: exit 0** · 2026-12-30 05:00:41 UTC · 0 s · commit `57f1eaef0c89` · code `dbffa7438134` · no output · SHA-256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`

```
$ ! grep -rnE "code_sha256.{0,12}[0-9a-f]{64}" --exclude-dir=.git --exclude-dir=node_modules .
```
<!-- /evidence E47 -->

<!-- evidence E48 -->
**E48: exit 0** · 2026-12-30 05:00:45 UTC · 0 s · commit `57f1eaef0c89` · code `dbffa7438134` · 3 lines · SHA-256 `06488cc6f1e5e04d8406bd414232c0fd69c509c8cb83e5c44647fc427bbc1760`

```
$ git diff --numstat
60	0	docs/50-implementations/m5a-population.md
285	0	docs/60-evidence/aiops-m5a-fix.md
10	3	sim/simkit/pop/config.py
```
<!-- /evidence E48 -->

Ticket #97, S1: the code and the tests at the head, before any edit.

<!-- evidence E49 -->
**E49: exit 0** · 2026-12-30 06:45:32 UTC · 40 s · commit `39e8f7cbfc7a` · code `dbffa7438134` · 341 lines, the last 20 shown · SHA-256 `403f2c92b897be2f386b31ec071693a065fa8734d2e36f60c6bc997a1df6e753`

```
$ bash sim/tools/host_checks.sh sim/tests/unit/pop -vv
sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_repeated_key_is_refused_at_any_depth[in-a-list] PASSED [ 94%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_two_spellings_that_load_as_one_key_are_refused[1-and-1.0] PASSED [ 95%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_two_spellings_that_load_as_one_key_are_refused[yes-and-true] PASSED [ 95%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_two_spellings_that_load_as_one_key_are_refused[a-and-quoted-a] PASSED [ 95%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_two_keys_that_stay_apart_as_loaded_are_not_a_repeated_key PASSED [ 96%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_the_committed_files_still_load[klang-valley] PASSED [ 96%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_the_committed_files_still_load[sources] PASSED [ 96%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_the_committed_files_still_load[trip-model-template] PASSED [ 96%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_the_committed_files_still_load[fixture-settings] PASSED [ 97%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_the_committed_files_still_load[fixture-trip-model] PASSED [ 97%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_build_with_a_repeated_key_in_the_trip_model_exits_2 PASSED [ 97%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_an_alias_that_refers_to_itself_is_refused[settings] PASSED [ 98%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_an_alias_that_refers_to_itself_is_refused[sources] PASSED [ 98%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_an_alias_that_refers_to_itself_is_refused[trip-model] PASSED [ 98%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_build_with_an_alias_that_refers_to_itself_exits_2 PASSED [ 99%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_trip_model_that_is_not_yaml_is_invalid_input[open-bracket] PASSED [ 99%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_trip_model_that_is_not_yaml_is_invalid_input[unhashable-key] PASSED [ 99%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_build_with_a_trip_model_that_is_not_yaml_exits_2 PASSED [100%]

============================= 328 passed in 31.52s =============================
```
<!-- /evidence E49 -->

<!-- evidence E50 -->
**E50: exit 0** · 2026-12-30 06:46:20 UTC · 66 s · commit `39e8f7cbfc7a` · code `dbffa7438134` · 21 lines, the last 20 shown · SHA-256 `8a4643ee8dd9b69487b9bcce0367fa3f29997d96cece4f45f6b8162a58403c8b`

```
$ bash sim/tools/host_checks.sh
[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
All checks passed!
........................................................................ [  6%]
........................................................................ [ 12%]
........................................................................ [ 19%]
........................................................................ [ 25%]
........................................................................ [ 32%]
........................................................................ [ 38%]
........................................................................ [ 45%]
........................................................................ [ 51%]
........................................................................ [ 58%]
........................................................................ [ 64%]
........................................................................ [ 71%]
........................................................................ [ 77%]
........................................................................ [ 84%]
........................................................................ [ 90%]
........................................................................ [ 97%]
.................................                                        [100%]
1113 passed, 125 deselected in 57.60s
```
<!-- /evidence E50 -->

Ticket #97, S2: the code at the head against the tests as they end: every case that asserts a new reason fails, and the four cases of test_true_is_not_a_whole_number pass. A command that starts with cd /tmp/aiops-97-r1/before ran on that copy of the tree (the head's tracked files plus the new test file), whatever its code fingerprint says.

<!-- evidence E51 -->
**E51: exit 0** · 2026-12-30 07:48:33 UTC · 0 s · commit `39e8f7cbfc7a` · code `3b3f8f859f2d` · 4 lines · SHA-256 `c231629eb3c52c29466532c69a1746dcf2f7a73098528a4bdbf141d55239f865`

```
$ sha256sum /tmp/aiops-97-r1/before/sim/simkit/pop/config.py && git show HEAD:sim/simkit/pop/config.py | sha256sum && sha256sum sim/tests/unit/pop/test_pop_gate_quote_and_keys.py /tmp/aiops-97-r1/before/sim/tests/unit/pop/test_pop_gate_quote_and_keys.py
9484abeb7a1cd1e9040e17f7f097b60016fbe4677d40bd3591e7cf34f595412f  /tmp/aiops-97-r1/before/sim/simkit/pop/config.py
9484abeb7a1cd1e9040e17f7f097b60016fbe4677d40bd3591e7cf34f595412f  -
b7dd35b055ef5eafe2dc308b755bf7c16c6a9969de95e260ccf5eb8403c40535  sim/tests/unit/pop/test_pop_gate_quote_and_keys.py
b7dd35b055ef5eafe2dc308b755bf7c16c6a9969de95e260ccf5eb8403c40535  /tmp/aiops-97-r1/before/sim/tests/unit/pop/test_pop_gate_quote_and_keys.py
```
<!-- /evidence E51 -->

<!-- evidence E52 -->
**E52: exit 1** · 2026-12-30 07:48:38 UTC · 11 s · commit `39e8f7cbfc7a` · code `3b3f8f859f2d` · 70 lines, the last 60 shown · SHA-256 `0b8282bdf4d4f6f4b9706326d6cf3d345e87f768c6a6ebbd32a1b287d7bf3128`

```
$ cd /tmp/aiops-97-r1/before && bash sim/tools/host_checks.sh sim/tests/unit/pop/test_pop_gate_quote_and_keys.py -vvv --tb=no

sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_an_unquoted_date[alone] FAILED [  3%]
sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_an_unquoted_date[beside-another] FAILED [  6%]
sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_unquoted_trip_counts FAILED [ 10%]
sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_an_unquoted_bin[both] FAILED [ 13%]
sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_an_unquoted_bin[start] FAILED [ 16%]
sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_an_unquoted_bin[end] FAILED [ 20%]
sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_an_unquoted_time_beside_a_text_that_is_no_time[text-start] FAILED [ 23%]
sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_an_unquoted_time_beside_a_text_that_is_no_time[text-end] FAILED [ 26%]
sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_an_unquoted_day_start FAILED [ 30%]
sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_every_time_unquoted FAILED [ 33%]
sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_a_plain_number_where_a_time_belongs[bin] FAILED [ 36%]
sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_a_plain_number_where_a_time_belongs[day_start] FAILED [ 40%]
sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_true_is_not_a_whole_number[count] PASSED [ 43%]
sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_true_is_not_a_whole_number[day_start] PASSED [ 46%]
sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_true_is_not_a_whole_number[bin] PASSED [ 50%]
sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_true_is_not_a_whole_number[bin-end] PASSED [ 53%]
sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_a_build_with_an_unquoted_date_writes_no_trips FAILED [ 56%]
sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_a_key_value_that_names_nothing[femal] FAILED [ 60%]
sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_a_key_value_that_names_nothing[1] FAILED [ 63%]
sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_a_key_value_that_names_nothing[list] FAILED [ 66%]
sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_a_key_value_that_names_nothing[null] FAILED [ 70%]
sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_a_key_value_that_names_nothing[mapping] FAILED [ 73%]
sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_a_key_value_that_names_nothing[5] FAILED [ 76%]
sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_a_key_value_that_names_nothing[1.5] FAILED [ 80%]
sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_a_key_value_that_names_nothing[age-85] FAILED [ 83%]
sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_a_key_value_that_names_nothing[purposes] FAILED [ 86%]
sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_a_key_value_that_names_nothing[modes] FAILED [ 90%]
sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_a_key_value_that_names_nothing_where_no_row_covers FAILED [ 93%]
sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_a_binary_key_value_names_nothing FAILED [ 96%]
sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_a_build_with_a_key_value_that_names_nothing_writes_no_trips FAILED [100%]

=========================== short test summary info ============================
FAILED sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_an_unquoted_date[alone] - Failed: the gate gave ['trip model shape: 1 validation error for TripModel\napproval.date\n  Input should be a valid string [type=string_type, input_value=datetime.date(2026, 12, 20), input_type=date]\n    For further information visit https://errors.pydantic.de
FAILED sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_an_unquoted_date[beside-another] - Failed: the gate gave ['return_home must be true or false']
FAILED sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_unquoted_trip_counts - Failed: the gate gave ['trip model shape: 4 validation errors for TripModel\ntrips_per_day.0.distribution.0.[key]\n  Input should be a valid string [type=string_type, input_value=0, input_type=int]\n    For further information visit https://errors.pydantic.dev/2
FAILED sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_an_unquoted_bin[both] - Failed: a reason holds 'is not HH:MM': the gate gave ["depart_profiles[1].bins[0]: '1080' is not HH:MM"]
FAILED sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_an_unquoted_bin[start] - Failed: a reason holds 'is not HH:MM': the gate gave ["depart_profiles[1].bins[0]: '1080' is not HH:MM"]
FAILED sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_an_unquoted_bin[end] - Failed: a reason holds 'is not HH:MM': the gate gave ["depart_profiles[1].bins[0]: '1439' is not HH:MM"]
FAILED sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_an_unquoted_time_beside_a_text_that_is_no_time[text-start] - Failed: the gate gave ["depart_profiles[1].bins[0]: '25:00' is not HH:MM"]
FAILED sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_an_unquoted_time_beside_a_text_that_is_no_time[text-end] - Failed: the gate gave ["depart_profiles[1].bins[0]: '1080' is not HH:MM"]
FAILED sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_an_unquoted_day_start - Failed: a reason holds 'is not HH:MM': the gate gave ['day_start 600 is not HH:MM']
FAILED sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_every_time_unquoted - Failed: the gate gave ['day_start 600 is not HH:MM']
FAILED sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_a_plain_number_where_a_time_belongs[bin] - Failed: the gate gave ["depart_profiles[1].bins[0]: '1080' is not HH:MM"]
FAILED sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_a_plain_number_where_a_time_belongs[day_start] - Failed: the gate gave ['day_start 600 is not HH:MM']
FAILED sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_a_build_with_an_unquoted_date_writes_no_trips - Failed: exit 2; stderr ends: {"event": "command_failed", "command": "pop build", "exit_code": 2, "class": "invalid_input", "reason": "trip model /tmp/pytest-of-root/pytest-0/test_a_build_with_an_unquoted_0/model.yaml is invalid:
FAILED sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_a_key_value_that_names_nothing[femal] - Failed: the gate gave []
FAILED sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_a_key_value_that_names_nothing[1] - Failed: the gate gave []
FAILED sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_a_key_value_that_names_nothing[list] - Failed: the gate gave ["trip model shape: 2 validation errors for TripModel\ntrips_per_day.1.key.sex.str\n  Input should be a valid string [type=string_type, input_value=['female'], input_type=list]\n    For further information visit https://errors.pydantic.dev/
FAILED sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_a_key_value_that_names_nothing[null] - Failed: the gate gave ['trip model shape: 2 validation errors for TripModel\ntrips_per_day.1.key.sex.str\n  Input should be a valid string [type=string_type, input_value=None, input_type=NoneType]\n    For further information visit https://errors.pydantic.dev/2.
FAILED sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_a_key_value_that_names_nothing[mapping] - Failed: the gate gave ["trip model shape: 2 validation errors for TripModel\ntrips_per_day.1.key.sex.str\n  Input should be a valid string [type=string_type, input_value={'a': 1}, input_type=dict]\n    For further information visit https://errors.pydantic.dev/2.
FAILED sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_a_key_value_that_names_nothing[5] - Failed: the gate gave ['trip model shape: 2 validation errors for TripModel\ntrips_per_day.1.key.sex.str\n  Input should be a valid string [type=string_type, input_value=5, input_type=int]\n    For further information visit https://errors.pydantic.dev/2.14/v/str
FAILED sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_a_key_value_that_names_nothing[1.5] - Failed: the gate gave ['trip model shape: 2 validation errors for TripModel\ntrips_per_day.1.key.sex.str\n  Input should be a valid string [type=string_type, input_value=1.5, input_type=float]\n    For further information visit https://errors.pydantic.dev/2.14/v
FAILED sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_a_key_value_that_names_nothing[age-85] - Failed: the gate gave ['trip model shape: 2 validation errors for TripModel\ntrips_per_day.1.key.age_band.str\n  Input should be a valid string [type=string_type, input_value=85, input_type=int]\n    For further information visit https://errors.pydantic.dev/2.14
FAILED sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_a_key_value_that_names_nothing[purposes] - Failed: the gate gave []
FAILED sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_a_key_value_that_names_nothing[modes] - Failed: the gate gave []
FAILED sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_a_key_value_that_names_nothing_where_no_row_covers - Failed: the gate gave ["trips_per_day: no row matches {'age_band': '0-4', 'labour_status': 'employed', 'sex': 'female', 'owns_car': False, 'owns_motorcycle': False}; every person who travels needs one"]
FAILED sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_a_binary_key_value_names_nothing - Failed: the gate gave []
FAILED sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_a_build_with_a_key_value_that_names_nothing_writes_no_trips - Failed: exit 0; trips.parquet written; trips reasons []
========================= 26 failed, 4 passed in 1.79s =========================
```
<!-- /evidence E52 -->

Ticket #97, S3: the four cases that pass at the head (test_true_is_not_a_whole_number) against copies of the tree as it ends. c0 is the unchanged control; c1, c2 and c3 each change one line of config.py so that a bool is taken for a whole number at one place: c1 at a key of a distribution (line 709), c2 at day_start (line 569), c3 at the start and the end of a bin (line 763). A command that starts with cd /tmp/aiops-97-r1/c ran on that copy, whatever its code fingerprint says.

<!-- evidence E53 -->
**E53: exit 0** · 2026-12-30 07:49:47 UTC · 0 s · commit `39e8f7cbfc7a` · code `3b3f8f859f2d` · 4 lines · SHA-256 `9168de2df427dcd8c2e370ee64d25b22b9330eb3affd71053dafd301cf48e6a0`

```
$ sha256sum sim/simkit/pop/config.py /tmp/aiops-97-r1/c0/sim/simkit/pop/config.py sim/tests/unit/pop/test_pop_gate_quote_and_keys.py /tmp/aiops-97-r1/c0/sim/tests/unit/pop/test_pop_gate_quote_and_keys.py
d82869a5e67491ede5a92a29e0c4612ccb13c2af9eb21ca0fd08dd69331d7339  sim/simkit/pop/config.py
d82869a5e67491ede5a92a29e0c4612ccb13c2af9eb21ca0fd08dd69331d7339  /tmp/aiops-97-r1/c0/sim/simkit/pop/config.py
b7dd35b055ef5eafe2dc308b755bf7c16c6a9969de95e260ccf5eb8403c40535  sim/tests/unit/pop/test_pop_gate_quote_and_keys.py
b7dd35b055ef5eafe2dc308b755bf7c16c6a9969de95e260ccf5eb8403c40535  /tmp/aiops-97-r1/c0/sim/tests/unit/pop/test_pop_gate_quote_and_keys.py
```
<!-- /evidence E53 -->

<!-- evidence E54 -->
**E54: exit 0** · 2026-12-30 07:49:56 UTC · 10 s · commit `39e8f7cbfc7a` · code `3b3f8f859f2d` · 43 lines, the last 20 shown · SHA-256 `c09dbb3e323751593add37a255d81f1dcc6950e290387bf2c2d3ccea67b36548`

```
$ cd /tmp/aiops-97-r1/c0 && bash sim/tools/host_checks.sh sim/tests/unit/pop/test_pop_gate_quote_and_keys.py -vv
sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_true_is_not_a_whole_number[count] PASSED [ 43%]
sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_true_is_not_a_whole_number[day_start] PASSED [ 46%]
sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_true_is_not_a_whole_number[bin] PASSED [ 50%]
sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_true_is_not_a_whole_number[bin-end] PASSED [ 53%]
sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_a_build_with_an_unquoted_date_writes_no_trips PASSED [ 56%]
sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_a_key_value_that_names_nothing[femal] PASSED [ 60%]
sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_a_key_value_that_names_nothing[1] PASSED [ 63%]
sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_a_key_value_that_names_nothing[list] PASSED [ 66%]
sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_a_key_value_that_names_nothing[null] PASSED [ 70%]
sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_a_key_value_that_names_nothing[mapping] PASSED [ 73%]
sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_a_key_value_that_names_nothing[5] PASSED [ 76%]
sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_a_key_value_that_names_nothing[1.5] PASSED [ 80%]
sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_a_key_value_that_names_nothing[age-85] PASSED [ 83%]
sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_a_key_value_that_names_nothing[purposes] PASSED [ 86%]
sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_a_key_value_that_names_nothing[modes] PASSED [ 90%]
sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_a_key_value_that_names_nothing_where_no_row_covers PASSED [ 93%]
sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_a_binary_key_value_names_nothing PASSED [ 96%]
sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_a_build_with_a_key_value_that_names_nothing_writes_no_trips PASSED [100%]

============================== 30 passed in 1.52s ==============================
```
<!-- /evidence E54 -->

<!-- evidence E55 -->
**E55: exit 1** · 2026-12-30 07:50:12 UTC · 0 s · commit `39e8f7cbfc7a` · code `3b3f8f859f2d` · 4 lines · SHA-256 `d72cd7d73d172f8c40626e6b98c7c71c8f7a4904b8a2fa369097b14c074e809f`

```
$ diff sim/simkit/pop/config.py /tmp/aiops-97-r1/c1/sim/simkit/pop/config.py
709c709
<             if _is_whole_number(k):
---
>             if isinstance(k, int):
```
<!-- /evidence E55 -->

<!-- evidence E56 -->
**E56: exit 1** · 2026-12-30 07:50:17 UTC · 10 s · commit `39e8f7cbfc7a` · code `3b3f8f859f2d` · 82 lines, the last 60 shown · SHA-256 `943892083b661a553c16f1465ac0128ede510e9e0cd0fd497bc04484c67ff2eb`

```
$ cd /tmp/aiops-97-r1/c1 && bash sim/tools/host_checks.sh sim/tests/unit/pop/test_pop_gate_quote_and_keys.py -vv
sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_a_plain_number_where_a_time_belongs[day_start] PASSED [ 40%]
sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_true_is_not_a_whole_number[count] FAILED [ 43%]
sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_true_is_not_a_whole_number[day_start] PASSED [ 46%]
sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_true_is_not_a_whole_number[bin] PASSED [ 50%]
sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_true_is_not_a_whole_number[bin-end] PASSED [ 53%]
sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_a_build_with_an_unquoted_date_writes_no_trips PASSED [ 56%]
sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_a_key_value_that_names_nothing[femal] PASSED [ 60%]
sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_a_key_value_that_names_nothing[1] PASSED [ 63%]
sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_a_key_value_that_names_nothing[list] PASSED [ 66%]
sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_a_key_value_that_names_nothing[null] PASSED [ 70%]
sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_a_key_value_that_names_nothing[mapping] PASSED [ 73%]
sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_a_key_value_that_names_nothing[5] PASSED [ 76%]
sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_a_key_value_that_names_nothing[1.5] PASSED [ 80%]
sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_a_key_value_that_names_nothing[age-85] PASSED [ 83%]
sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_a_key_value_that_names_nothing[purposes] PASSED [ 86%]
sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_a_key_value_that_names_nothing[modes] PASSED [ 90%]
sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_a_key_value_that_names_nothing_where_no_row_covers PASSED [ 93%]
sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_a_binary_key_value_names_nothing PASSED [ 96%]
sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_a_build_with_a_key_value_that_names_nothing_writes_no_trips PASSED [100%]

=================================== FAILURES ===================================
____________________ test_true_is_not_a_whole_number[count] ____________________

tmp_path = PosixPath('/tmp/pytest-of-root/pytest-0/test_true_is_not_a_whole_numbe0')
swap = ('distribution: {"0": 0.2, "1": 0.3, "2": 0.4, "3": 0.1}', 'distribution: {true: 0.2, "1": 0.3, "2": 0.4, "3": 0.1}')
loaded_true = <function _true_count at 0x79e7f6e80d60>
expected = 'trips_per_day[0].distribution: True is not a trip count'

    @pytest.mark.parametrize(("swap", "loaded_true", "expected"), [
        # beside a quoted "1": the loader refuses `true` beside an unquoted 1 as a repeated key
        pytest.param((COUNTS, 'distribution: {true: 0.2, "1": 0.3, "2": 0.4, "3": 0.1}'), _true_count,
                     "trips_per_day[0].distribution: True is not a trip count", id="count"),
        pytest.param((DAY_START, "day_start: true"), _true_day_start, "day_start True is not HH:MM", id="day_start"),
        pytest.param((LEISURE_BIN, '[true, "23:59", 0.5]'), _true_bin_start,
                     "depart_profiles[1].bins[0]: 'True' is not HH:MM", id="bin"),
        pytest.param((LEISURE_BIN, '["18:00", true, 0.5]'), _true_bin_end,
                     "depart_profiles[1].bins[0]: 'True' is not HH:MM", id="bin-end"),
    ])
    def test_true_is_not_a_whole_number(tmp_path, swap, loaded_true, expected):
        """To Python `true` is an int. It is no unquoted count or time: it keeps its reason and is not told to quote."""
        _, raw = _model(tmp_path, swap)
        assert loaded_true(raw)
        reasons = config.gate(raw, ENV)
>       _none_holds(reasons, "quote")

sim/tests/unit/pop/test_pop_gate_quote_and_keys.py:271:
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

reasons = ['trips_per_day[0].distribution: True is not a trip count', 'trips_per_day[0].distribution: the trip count True is a number to YAML, not text; quote it ("True")']
words = 'quote'

    def _none_holds(reasons: list[str], words: str) -> None:
        if any(words in r for r in reasons):
>           pytest.fail(f"a reason holds {words!r}: the gate gave {str(reasons)[:200]}")
E           Failed: a reason holds 'quote': the gate gave ['trips_per_day[0].distribution: True is not a trip count', 'trips_per_day[0].distribution: the trip count True is a number to YAML, not text; quote it ("True")']

sim/tests/unit/pop/test_pop_gate_quote_and_keys.py:107: Failed
=========================== short test summary info ============================
FAILED sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_true_is_not_a_whole_number[count]
========================= 1 failed, 29 passed in 1.53s =========================
```
<!-- /evidence E56 -->

<!-- evidence E57 -->
**E57: exit 1** · 2026-12-30 07:50:37 UTC · 0 s · commit `39e8f7cbfc7a` · code `3b3f8f859f2d` · 4 lines · SHA-256 `0ddfeb2fce9bc43776de482c7c29698e1c53c41d2a083acae7844b1a4fd70004`

```
$ diff sim/simkit/pop/config.py /tmp/aiops-97-r1/c2/sim/simkit/pop/config.py
569c569
<     if _is_whole_number(raw.get("day_start")):
---
>     if isinstance(raw.get("day_start"), int):
```
<!-- /evidence E57 -->

<!-- evidence E58 -->
**E58: exit 1** · 2026-12-30 07:50:43 UTC · 10 s · commit `39e8f7cbfc7a` · code `3b3f8f859f2d` · 82 lines, the last 60 shown · SHA-256 `6a2992cfce7422d4ed3effd01577ccb2ebf983c449e91a57c3a8c285ab67cae6`

```
$ cd /tmp/aiops-97-r1/c2 && bash sim/tools/host_checks.sh sim/tests/unit/pop/test_pop_gate_quote_and_keys.py -vv
sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_a_plain_number_where_a_time_belongs[day_start] PASSED [ 40%]
sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_true_is_not_a_whole_number[count] PASSED [ 43%]
sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_true_is_not_a_whole_number[day_start] FAILED [ 46%]
sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_true_is_not_a_whole_number[bin] PASSED [ 50%]
sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_true_is_not_a_whole_number[bin-end] PASSED [ 53%]
sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_a_build_with_an_unquoted_date_writes_no_trips PASSED [ 56%]
sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_a_key_value_that_names_nothing[femal] PASSED [ 60%]
sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_a_key_value_that_names_nothing[1] PASSED [ 63%]
sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_a_key_value_that_names_nothing[list] PASSED [ 66%]
sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_a_key_value_that_names_nothing[null] PASSED [ 70%]
sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_a_key_value_that_names_nothing[mapping] PASSED [ 73%]
sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_a_key_value_that_names_nothing[5] PASSED [ 76%]
sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_a_key_value_that_names_nothing[1.5] PASSED [ 80%]
sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_a_key_value_that_names_nothing[age-85] PASSED [ 83%]
sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_a_key_value_that_names_nothing[purposes] PASSED [ 86%]
sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_a_key_value_that_names_nothing[modes] PASSED [ 90%]
sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_a_key_value_that_names_nothing_where_no_row_covers PASSED [ 93%]
sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_a_binary_key_value_names_nothing PASSED [ 96%]
sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_a_build_with_a_key_value_that_names_nothing_writes_no_trips PASSED [100%]

=================================== FAILURES ===================================
__________________ test_true_is_not_a_whole_number[day_start] __________________

tmp_path = PosixPath('/tmp/pytest-of-root/pytest-0/test_true_is_not_a_whole_numbe1')
swap = ('day_start: "04:00"', 'day_start: true')
loaded_true = <function _true_day_start at 0x71de41f70e00>
expected = 'day_start True is not HH:MM'

    @pytest.mark.parametrize(("swap", "loaded_true", "expected"), [
        # beside a quoted "1": the loader refuses `true` beside an unquoted 1 as a repeated key
        pytest.param((COUNTS, 'distribution: {true: 0.2, "1": 0.3, "2": 0.4, "3": 0.1}'), _true_count,
                     "trips_per_day[0].distribution: True is not a trip count", id="count"),
        pytest.param((DAY_START, "day_start: true"), _true_day_start, "day_start True is not HH:MM", id="day_start"),
        pytest.param((LEISURE_BIN, '[true, "23:59", 0.5]'), _true_bin_start,
                     "depart_profiles[1].bins[0]: 'True' is not HH:MM", id="bin"),
        pytest.param((LEISURE_BIN, '["18:00", true, 0.5]'), _true_bin_end,
                     "depart_profiles[1].bins[0]: 'True' is not HH:MM", id="bin-end"),
    ])
    def test_true_is_not_a_whole_number(tmp_path, swap, loaded_true, expected):
        """To Python `true` is an int. It is no unquoted count or time: it keeps its reason and is not told to quote."""
        _, raw = _model(tmp_path, swap)
        assert loaded_true(raw)
        reasons = config.gate(raw, ENV)
>       _none_holds(reasons, "quote")

sim/tests/unit/pop/test_pop_gate_quote_and_keys.py:271:
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

reasons = ['day_start: True is a number where a time belongs; YAML reads an unquoted time such as 18:00 as a number, so quote the time, as in "18:00"']
words = 'quote'

    def _none_holds(reasons: list[str], words: str) -> None:
        if any(words in r for r in reasons):
>           pytest.fail(f"a reason holds {words!r}: the gate gave {str(reasons)[:200]}")
E           Failed: a reason holds 'quote': the gate gave ['day_start: True is a number where a time belongs; YAML reads an unquoted time such as 18:00 as a number, so quote the time, as in "18:00"']

sim/tests/unit/pop/test_pop_gate_quote_and_keys.py:107: Failed
=========================== short test summary info ============================
FAILED sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_true_is_not_a_whole_number[day_start]
========================= 1 failed, 29 passed in 1.54s =========================
```
<!-- /evidence E58 -->

<!-- evidence E59 -->
**E59: exit 1** · 2026-12-30 07:50:59 UTC · 0 s · commit `39e8f7cbfc7a` · code `3b3f8f859f2d` · 4 lines · SHA-256 `ea507eb70b788f5cf605af952a4553c36bcc9e51e191867379a13014f0b78b9c`

```
$ diff sim/simkit/pop/config.py /tmp/aiops-97-r1/c3/sim/simkit/pop/config.py
763c763
<             if any(_is_whole_number(x) for x in b[:2]):
---
>             if any(isinstance(x, int) for x in b[:2]):
```
<!-- /evidence E59 -->

<!-- evidence E60 -->
**E60: exit 1** · 2026-12-30 07:51:04 UTC · 10 s · commit `39e8f7cbfc7a` · code `3b3f8f859f2d` · 119 lines, the last 60 shown · SHA-256 `59231eb49b2e415a48b40b58a3176795844c25e9309595d76727e6b797ae5b17`

```
$ cd /tmp/aiops-97-r1/c3 && bash sim/tools/host_checks.sh sim/tests/unit/pop/test_pop_gate_quote_and_keys.py -vv
    ])
    def test_true_is_not_a_whole_number(tmp_path, swap, loaded_true, expected):
        """To Python `true` is an int. It is no unquoted count or time: it keeps its reason and is not told to quote."""
        _, raw = _model(tmp_path, swap)
        assert loaded_true(raw)
        reasons = config.gate(raw, ENV)
>       _none_holds(reasons, "quote")

sim/tests/unit/pop/test_pop_gate_quote_and_keys.py:271:
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

reasons = ["depart_profiles[1].bins[0]: 'True' is not HH:MM", 'depart_profiles[1].bins[0]: [True, \'23:59\'] holds a number where a time belongs; YAML reads an unquoted time such as 18:00 as a number, so quote each time, as in "18:00"']
words = 'quote'

    def _none_holds(reasons: list[str], words: str) -> None:
        if any(words in r for r in reasons):
>           pytest.fail(f"a reason holds {words!r}: the gate gave {str(reasons)[:200]}")
E           Failed: a reason holds 'quote': the gate gave ["depart_profiles[1].bins[0]: 'True' is not HH:MM", 'depart_profiles[1].bins[0]: [True, \'23:59\'] holds a number where a time belongs; YAML reads an unquoted time such as 18:00 as a number, so quote

sim/tests/unit/pop/test_pop_gate_quote_and_keys.py:107: Failed
___________________ test_true_is_not_a_whole_number[bin-end] ___________________

tmp_path = PosixPath('/tmp/pytest-of-root/pytest-0/test_true_is_not_a_whole_numbe3')
swap = ('["18:00", "23:59", 0.5]', '["18:00", true, 0.5]')
loaded_true = <function _true_bin_end at 0x76fd3f79cf40>
expected = "depart_profiles[1].bins[0]: 'True' is not HH:MM"

    @pytest.mark.parametrize(("swap", "loaded_true", "expected"), [
        # beside a quoted "1": the loader refuses `true` beside an unquoted 1 as a repeated key
        pytest.param((COUNTS, 'distribution: {true: 0.2, "1": 0.3, "2": 0.4, "3": 0.1}'), _true_count,
                     "trips_per_day[0].distribution: True is not a trip count", id="count"),
        pytest.param((DAY_START, "day_start: true"), _true_day_start, "day_start True is not HH:MM", id="day_start"),
        pytest.param((LEISURE_BIN, '[true, "23:59", 0.5]'), _true_bin_start,
                     "depart_profiles[1].bins[0]: 'True' is not HH:MM", id="bin"),
        pytest.param((LEISURE_BIN, '["18:00", true, 0.5]'), _true_bin_end,
                     "depart_profiles[1].bins[0]: 'True' is not HH:MM", id="bin-end"),
    ])
    def test_true_is_not_a_whole_number(tmp_path, swap, loaded_true, expected):
        """To Python `true` is an int. It is no unquoted count or time: it keeps its reason and is not told to quote."""
        _, raw = _model(tmp_path, swap)
        assert loaded_true(raw)
        reasons = config.gate(raw, ENV)
>       _none_holds(reasons, "quote")

sim/tests/unit/pop/test_pop_gate_quote_and_keys.py:271:
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

reasons = ["depart_profiles[1].bins[0]: 'True' is not HH:MM", 'depart_profiles[1].bins[0]: [\'18:00\', True] holds a number where a time belongs; YAML reads an unquoted time such as 18:00 as a number, so quote each time, as in "18:00"']
words = 'quote'

    def _none_holds(reasons: list[str], words: str) -> None:
        if any(words in r for r in reasons):
>           pytest.fail(f"a reason holds {words!r}: the gate gave {str(reasons)[:200]}")
E           Failed: a reason holds 'quote': the gate gave ["depart_profiles[1].bins[0]: 'True' is not HH:MM", 'depart_profiles[1].bins[0]: [\'18:00\', True] holds a number where a time belongs; YAML reads an unquoted time such as 18:00 as a number, so quote

sim/tests/unit/pop/test_pop_gate_quote_and_keys.py:107: Failed
=========================== short test summary info ============================
FAILED sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_true_is_not_a_whole_number[bin]
FAILED sim/tests/unit/pop/test_pop_gate_quote_and_keys.py::test_true_is_not_a_whole_number[bin-end]
========================= 2 failed, 28 passed in 1.53s =========================
```
<!-- /evidence E60 -->

Ticket #97, S4: the code as it ends: the seven verification commands of the brief, after the last edit.

<!-- evidence E61 -->
**E61: exit 0** · 2026-12-30 08:22:18 UTC · 0 s · commit `39e8f7cbfc7a` · code `3b3f8f859f2d` · 2 lines · SHA-256 `0183ed2d3c4ffe923ff2a5206e5b4bef0988cafca6242912ed27398c537c8f71`

```
$ git rev-parse HEAD origin/main
39e8f7cbfc7a45f1caebb8297410f7d2718d0749
deba315dad070cdc5824e9d1de0b4bda145789fc
```
<!-- /evidence E61 -->

<!-- evidence E62 -->
**E62: exit 0** · 2026-12-30 08:22:22 UTC · 0 s · commit `39e8f7cbfc7a` · code `3b3f8f859f2d` · 4 lines · SHA-256 `59bf071b6e08e06fab93abfcd3df71310fec39c42e5438d9440c2070c7a05052`

```
$ git status --short --untracked-files=all
 M docs/50-implementations/m5a-population.md
 M docs/60-evidence/aiops-m5a-fix.md
 M sim/simkit/pop/config.py
?? sim/tests/unit/pop/test_pop_gate_quote_and_keys.py
```
<!-- /evidence E62 -->

<!-- evidence E63 -->
**E63: exit 0** · 2026-12-30 08:22:27 UTC · 0 s · commit `39e8f7cbfc7a` · code `3b3f8f859f2d` · no output · SHA-256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`

```
$ git diff --check
```
<!-- /evidence E63 -->

<!-- evidence E64 -->
**E64: exit 0** · 2026-12-30 08:22:32 UTC · 42 s · commit `39e8f7cbfc7a` · code `3b3f8f859f2d` · 371 lines, the last 20 shown · SHA-256 `00644dcf758f0a13973f887485e7cb316e6551664f3f695a20372cff4ce3caca`

```
$ bash sim/tools/host_checks.sh sim/tests/unit/pop -vv
sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_repeated_key_is_refused_at_any_depth[in-a-list] PASSED [ 95%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_two_spellings_that_load_as_one_key_are_refused[1-and-1.0] PASSED [ 95%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_two_spellings_that_load_as_one_key_are_refused[yes-and-true] PASSED [ 95%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_two_spellings_that_load_as_one_key_are_refused[a-and-quoted-a] PASSED [ 96%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_two_keys_that_stay_apart_as_loaded_are_not_a_repeated_key PASSED [ 96%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_the_committed_files_still_load[klang-valley] PASSED [ 96%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_the_committed_files_still_load[sources] PASSED [ 96%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_the_committed_files_still_load[trip-model-template] PASSED [ 97%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_the_committed_files_still_load[fixture-settings] PASSED [ 97%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_the_committed_files_still_load[fixture-trip-model] PASSED [ 97%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_build_with_a_repeated_key_in_the_trip_model_exits_2 PASSED [ 98%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_an_alias_that_refers_to_itself_is_refused[settings] PASSED [ 98%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_an_alias_that_refers_to_itself_is_refused[sources] PASSED [ 98%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_an_alias_that_refers_to_itself_is_refused[trip-model] PASSED [ 98%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_build_with_an_alias_that_refers_to_itself_exits_2 PASSED [ 99%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_trip_model_that_is_not_yaml_is_invalid_input[open-bracket] PASSED [ 99%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_trip_model_that_is_not_yaml_is_invalid_input[unhashable-key] PASSED [ 99%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_build_with_a_trip_model_that_is_not_yaml_exits_2 PASSED [100%]

============================= 358 passed in 33.03s =============================
```
<!-- /evidence E64 -->

<!-- evidence E65 -->
**E65: exit 0** · 2026-12-30 08:23:20 UTC · 68 s · commit `39e8f7cbfc7a` · code `3b3f8f859f2d` · 21 lines, the last 20 shown · SHA-256 `6e70e32ab06b80681a9e5c752469c15051d773e58fa5cb2d10d0525b588ecc1e`

```
$ bash sim/tools/host_checks.sh
[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
All checks passed!
........................................................................ [  6%]
........................................................................ [ 12%]
........................................................................ [ 18%]
........................................................................ [ 25%]
........................................................................ [ 31%]
........................................................................ [ 37%]
........................................................................ [ 44%]
........................................................................ [ 50%]
........................................................................ [ 56%]
........................................................................ [ 62%]
........................................................................ [ 69%]
........................................................................ [ 75%]
........................................................................ [ 81%]
........................................................................ [ 88%]
........................................................................ [ 94%]
...............................................................          [100%]
1143 passed, 125 deselected in 59.46s
```
<!-- /evidence E65 -->

<!-- evidence E66 -->
**E66: exit 0** · 2026-12-30 08:24:35 UTC · 0 s · commit `39e8f7cbfc7a` · code `3b3f8f859f2d` · no output · SHA-256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`

```
$ ! grep -rnE "code_sha256.{0,12}[0-9a-f]{64}" --exclude-dir=.git --exclude-dir=node_modules .
```
<!-- /evidence E66 -->

<!-- evidence E67 -->
**E67: exit 0** · 2026-12-30 08:24:40 UTC · 0 s · commit `39e8f7cbfc7a` · code `3b3f8f859f2d` · 3 lines · SHA-256 `bca5d5e5958f951c6f29581bac4938bc373870a49ff050ddfb936efffebf4329`

```
$ git diff --numstat
92	0	docs/50-implementations/m5a-population.md
518	0	docs/60-evidence/aiops-m5a-fix.md
59	6	sim/simkit/pop/config.py
```
<!-- /evidence E67 -->

Batch aiops/m5a-fix, verify: CI's steps on the commit that is pushed. The entries from here on ran on the branch's head when they ran; they are committed after it.

<!-- evidence E68 -->
**E68: exit 0** · 2026-12-30 09:23:41 UTC · 0 s · commit `b52bc715a47a` · code `3b3f8f859f2d` · 1 line · SHA-256 `f82bc592bd64d518fcefa7c842cc0da4e38717c70afc8577de419671e45880a6`

```
$ git rev-parse HEAD
b52bc715a47a54059a2eb78c2ff825e6a843cb6e
```
<!-- /evidence E68 -->

<!-- evidence E69 -->
**E69: exit 0** · 2026-12-30 09:23:46 UTC · 0 s · commit `b52bc715a47a` · code `3b3f8f859f2d` · 1 line · SHA-256 `d481648f5c73dab32cfa6d1cf51b6aa99ba37dabfca8523b6a7045edc8594f63`

```
$ git status --short --untracked-files=all
 M docs/60-evidence/aiops-m5a-fix.md
```
<!-- /evidence E69 -->

<!-- evidence E70 -->
**E70: exit 0** · 2026-12-30 09:23:50 UTC · 0 s · commit `b52bc715a47a` · code `3b3f8f859f2d` · 10 lines · SHA-256 `59714acfdab6bb92176b189ae596e2ebde5f95a495d9d4600a14b1d2530308f0`

```
$ git diff --name-only origin/main...HEAD
docs/50-implementations/m5a-population.md
docs/60-evidence/aiops-m5a-fix.md
docs/60-evidence/m5a-population.md
sim/simkit/pop/config.py
sim/tests/unit/pop/test_pop_gate_approver.py
sim/tests/unit/pop/test_pop_gate_numbers.py
sim/tests/unit/pop/test_pop_gate_quote_and_keys.py
sim/tests/unit/pop/test_pop_upload.py
sim/tests/unit/pop/test_pop_yaml_loader.py
sim/tools/upload_population.sh
```
<!-- /evidence E70 -->

<!-- evidence E71 -->
**E71: exit 0** · 2026-12-30 09:23:55 UTC · 0 s · commit `b52bc715a47a` · code `3b3f8f859f2d` · no output · SHA-256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`

```
$ git diff --check origin/main...HEAD
```
<!-- /evidence E71 -->

<!-- evidence E72 -->
**E72: exit 0** · 2026-12-30 09:24:00 UTC · 0 s · commit `b52bc715a47a` · code `3b3f8f859f2d` · 5 lines · SHA-256 `7dd72d6162a7191d072edf526f4cc3bfce8aa3b11bdea15ee73d24f9eeaeb616`

```
$ git log --format="%H %P %s" origin/main..HEAD
b52bc715a47a54059a2eb78c2ff825e6a843cb6e 39e8f7cbfc7a45f1caebb8297410f7d2718d0749 fix(m5a): the trip-model gate tells the author to quote YAML's own value forms, and refuses a key value that names nothing (#97)
39e8f7cbfc7a45f1caebb8297410f7d2718d0749 57f1eaef0c89ba58003a6f34026ebbfd3d73dc83 fix(m5a): the trip-model gate refuses the synthetic fixture's approver written as !!binary (#67)
57f1eaef0c89ba58003a6f34026ebbfd3d73dc83 1635e80dd384b921b817e461f0d5b35b589b6abe fix(m5a): simkit pop refuses an unreadable YAML file, a NaN share and a repeated key (#65)
1635e80dd384b921b817e461f0d5b35b589b6abe 170e61b92dfc456a9998133397245ecb45f307bc deba315dad070cdc5824e9d1de0b4bda145789fc Merge remote-tracking branch 'origin/main' into aiops/m5a-fix
170e61b92dfc456a9998133397245ecb45f307bc 77dffded5f682c60cf4453e20f64bd92be7acada fix(m5a): upload_population.sh checks and uploads one resolved folder (#51)
```
<!-- /evidence E72 -->

<!-- evidence E73 -->
**E73: exit 0** · 2026-12-30 09:24:06 UTC · 0 s · commit `b52bc715a47a` · code `3b3f8f859f2d` · 1 line · SHA-256 `d5a46aa21e6856e1fd4169abcabe34f0524c11ce98c6e33a6191f20c47c723a1`

```
$ git rev-parse --abbrev-ref HEAD
aiops/m5a-fix
```
<!-- /evidence E73 -->

<!-- evidence E74 -->
**E74: exit 0** · 2026-12-30 09:24:12 UTC · 0 s · commit `b52bc715a47a` · code `3b3f8f859f2d` · 9 lines · SHA-256 `df3d394e4470441100368a55d9986489d3b51a0110599cbd1bd347eaf1bfb2a6`

```
$ sha256sum sim/tools/upload_population.sh sim/tests/unit/pop/test_pop_upload.py sim/simkit/pop/config.py sim/tests/unit/pop/test_pop_yaml_loader.py sim/tests/unit/pop/test_pop_gate_numbers.py sim/tests/unit/pop/test_pop_gate_approver.py sim/tests/unit/pop/test_pop_gate_quote_and_keys.py docs/50-implementations/m5a-population.md docs/60-evidence/m5a-population.md
5d91a77604a09df3f2b53fb8aadd16d941b743fd46b85db125f2b3561a622724  sim/tools/upload_population.sh
807692d013792ce6d4421111383e822a711d0c4a2eeb7216dbf06aff6d4dd901  sim/tests/unit/pop/test_pop_upload.py
d82869a5e67491ede5a92a29e0c4612ccb13c2af9eb21ca0fd08dd69331d7339  sim/simkit/pop/config.py
ab581ad2dddedfdbb7b81397e0c14d0e76b1f0fdad29f0565a30058c69306507  sim/tests/unit/pop/test_pop_yaml_loader.py
cee5c8c1381ef6d80596e27faf62d789265d65eb2a2edd112948a3e028ad184c  sim/tests/unit/pop/test_pop_gate_numbers.py
f4cf5cd0da51fa3b8294095c90f5cf7c404f3e49177a3eebc8d43d808a171096  sim/tests/unit/pop/test_pop_gate_approver.py
b7dd35b055ef5eafe2dc308b755bf7c16c6a9969de95e260ccf5eb8403c40535  sim/tests/unit/pop/test_pop_gate_quote_and_keys.py
b8ffa49d02b52bbae796f8b89626d59b50b13f32caadf6baa57c804dc7f4320a  docs/50-implementations/m5a-population.md
540508702c66d3cdf34be6b4003d92a302fe07d07cfac4a400022ca489cb6967  docs/60-evidence/m5a-population.md
```
<!-- /evidence E74 -->

<!-- evidence E75 -->
**E75: exit 0** · 2026-12-30 09:24:18 UTC · 68 s · commit `b52bc715a47a` · code `3b3f8f859f2d` · 21 lines, the last 20 shown · SHA-256 `ba461d43536fad1d36796bbf6498553276b54f3d87f762895bfa91acc178d441`

```
$ bash sim/tools/host_checks.sh
[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
All checks passed!
........................................................................ [  6%]
........................................................................ [ 12%]
........................................................................ [ 18%]
........................................................................ [ 25%]
........................................................................ [ 31%]
........................................................................ [ 37%]
........................................................................ [ 44%]
........................................................................ [ 50%]
........................................................................ [ 56%]
........................................................................ [ 62%]
........................................................................ [ 69%]
........................................................................ [ 75%]
........................................................................ [ 81%]
........................................................................ [ 88%]
........................................................................ [ 94%]
...............................................................          [100%]
1143 passed, 125 deselected in 59.18s
```
<!-- /evidence E75 -->

<!-- evidence E76 -->
**E76: exit 0** · 2026-12-30 09:25:35 UTC · 16 s · commit `b52bc715a47a` · code `3b3f8f859f2d` · 21 lines, the last 20 shown · SHA-256 `e1dff9f1e622e257fd9f1f3a89fc2f0fcc0afb99256cafd4929a25c76eb15dbc`

```
$ bash lambdas/checks.sh lambdas/expand lambdas/summary cli
[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
== lambdas/expand

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
..............................                                           [100%]
30 passed in 0.19s
== lambdas/summary

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
............................................................             [100%]
60 passed in 0.26s
== cli

[notice] A new release of pip is available: 25.0.1 -> 26.3.1
[notice] To update, run: pip install --upgrade pip
.............................................                            [100%]
45 passed in 0.80s
```
<!-- /evidence E76 -->

<!-- evidence E77 -->
**E77: exit 0** · 2026-12-30 09:25:56 UTC · 32 s · commit `b52bc715a47a` · code `3b3f8f859f2d` · 420 lines, the last 20 shown · SHA-256 `0cb20f2585090abc4d03fea15a8f7cb8ddf11f762f52e8b2883913459b79ec05`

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
<!-- /evidence E77 -->

<!-- evidence E78 -->
**E78: exit 0** · 2026-12-30 09:26:35 UTC · 148 s · commit `b52bc715a47a` · code `3b3f8f859f2d` · image `simkit:dev 20c2adcfb3cf` built · 153 lines, the last 20 shown · SHA-256 `6b2ec101b94235bb5d741c5043016ae4003b769de27f17e12a309874cf952fec`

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

=============== 125 passed, 1143 deselected in 139.15s (0:02:19) ===============
```
<!-- /evidence E78 -->

<!-- evidence E79 -->
**E79: exit 0** · 2026-12-30 09:29:09 UTC · 2 s · commit `b52bc715a47a` · code `3b3f8f859f2d` · image `simkit:dev 20c2adcfb3cf` · 9 lines · SHA-256 `34b95bab3a1fce628ba99664f832177b9be2a759d96a5723f3765c4814169ba9`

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
<!-- /evidence E79 -->

<!-- evidence E80 -->
**E80: exit 0** · 2026-12-30 09:29:19 UTC · 21 s · commit `b52bc715a47a` · code `3b3f8f859f2d` · 123 lines, the last 20 shown · SHA-256 `db651fc5aaebb7db4ee44b6eed9cd31759f9f56f9c8ae2397b7361ebd04f4c5d`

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
<!-- /evidence E80 -->

<!-- evidence E81 -->
**E81: exit 0** · 2026-12-30 09:29:45 UTC · 0 s · commit `b52bc715a47a` · code `3b3f8f859f2d` · 1 line · SHA-256 `d481648f5c73dab32cfa6d1cf51b6aa99ba37dabfca8523b6a7045edc8594f63`

```
$ git status --short --untracked-files=all
 M docs/60-evidence/aiops-m5a-fix.md
```
<!-- /evidence E81 -->

<!-- evidence E82 -->
**E82: exit 0** · 2026-12-30 09:29:50 UTC · 0 s · commit `b52bc715a47a` · code `3b3f8f859f2d` · 1 line · SHA-256 `cf8f4f05c81af95961303d63f9f9b80258095d11f89abede343c5bb486425213`

```
$ git diff --numstat
251	0	docs/60-evidence/aiops-m5a-fix.md
```
<!-- /evidence E82 -->
