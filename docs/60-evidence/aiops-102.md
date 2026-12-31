# aiops-102: evidence (stage 60)

`ops/aiops/evidence.sh` ran every command below and wrote its entry. Do not edit an entry: `jobs.sh commit` compares each one with its record.

- **Exit code:** the command's own. A pipeline's is that of the last part that failed.
- **Code:** a fingerprint of every file outside `docs/` and `kiro-runs/`, with uncommitted changes. Two entries with the same one ran on the same code.
- **Image:** the ID that a `simkit` tag in the command had after the run, since the fingerprint does not cover images. `built` means that the command built it.
- **Output:** whole up to 20 lines, else the last 20 (60 after a failure). Colour codes and blanks at line ends are left out, and a line over 400 characters is cut. The SHA-256 is of the full log, kept on the host that ran it.

Ticket #102, group B (E1 and E2): the finished tests on the code before the change. E1 shows that the copy `/tmp/aiops-102-r1/before/` has the head's `config.py`, `polygons.py` and `sources.py` and the same tests as the worktree; E2 runs the tests on that copy, where 33 new cases fail and the 3 pins pass. An entry whose command starts `cd /tmp/aiops-102-r1/` ran on that copy of the tree, whatever its code fingerprint says: E2, E4 and E6.

<!-- evidence E1 -->
**E1: exit 0** · 2026-12-31 18:24:22 UTC · 0 s · commit `7f34ca8de3e6` · code `89c60fed675f` · 8 lines · SHA-256 `b366ae8291f3a0523b7bd454bf00588444ce0f80936f66d315256c05cd09707c`

```
$ sha256sum /tmp/aiops-102-r1/before/sim/simkit/pop/config.py /tmp/aiops-102-r1/before/sim/simkit/pop/polygons.py /tmp/aiops-102-r1/before/sim/simkit/pop/sources.py && git show HEAD:sim/simkit/pop/config.py | sha256sum && git show HEAD:sim/simkit/pop/polygons.py | sha256sum && git show HEAD:sim/simkit/pop/sources.py | sha256sum && sha256sum sim/tests/unit/pop/*.py | sha256sum && cd /tmp/aiops-102-r1/before && sha256sum sim/tests/unit/pop/*.py | sha256sum
d82869a5e67491ede5a92a29e0c4612ccb13c2af9eb21ca0fd08dd69331d7339  /tmp/aiops-102-r1/before/sim/simkit/pop/config.py
39e9c8aa66702a44fe3f419d6ff790863d7e2fe491c803e878b11843bc5858ed  /tmp/aiops-102-r1/before/sim/simkit/pop/polygons.py
27d6f8986bbd92de8f1d336e950c025f4dbbfb12615e3cff2642f4fc109dae21  /tmp/aiops-102-r1/before/sim/simkit/pop/sources.py
d82869a5e67491ede5a92a29e0c4612ccb13c2af9eb21ca0fd08dd69331d7339  -
39e9c8aa66702a44fe3f419d6ff790863d7e2fe491c803e878b11843bc5858ed  -
27d6f8986bbd92de8f1d336e950c025f4dbbfb12615e3cff2642f4fc109dae21  -
5cf82a203008d959205f5eae4c39113a97893efc512e32dccc7f5e3bfc4591eb  -
5cf82a203008d959205f5eae4c39113a97893efc512e32dccc7f5e3bfc4591eb  -
```
<!-- /evidence E1 -->

<!-- evidence E2 -->
**E2: exit 1** · 2026-12-31 18:24:26 UTC · 47 s · commit `7f34ca8de3e6` · code `89c60fed675f` · 1556 lines, the last 60 shown · SHA-256 `32ecab854b2431e3bc6213c76fd140789f303b6860e0dd1622e89a154a0b8fa5`

```
$ cd /tmp/aiops-102-r1/before && bash sim/tools/host_checks.sh sim/tests/unit/pop
        files = _files(tmp_path)
        settings = config.load_settings(files["settings"])
        assert _load_polygons(files, settings)[0]  # the file is there, with the pinned hash
        # As for a source file: no input of the ticket reaches this branch, so the hash is replaced by one that fails.
        monkeypatch.setattr(polygons, "sha256_file", _io_error)
        with pytest.raises(InputUnreadable) as e:
>           _load_polygons(files, settings)

sim/tests/unit/pop/test_pop_yaml_loader.py:704:
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
sim/tests/unit/pop/test_pop_yaml_loader.py:246: in _load_polygons
    return polygons.load(config.resolve(files["settings"], settings.polygons.file), settings.polygons.sha256,
sim/simkit/pop/polygons.py:110: in load
    got = sha256_file(path)
          ^^^^^^^^^^^^^^^^^
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

path = PosixPath('/tmp/pytest-of-root/pytest-0/test_a_polygons_file_with_anot0/region/polygons.geojson')

    def _io_error(path):
        """In the place of `sha256_file`: the read fails for a reason that is not the file's mode."""
>       raise OSError(errno.EIO, os.strerror(errno.EIO))
E       OSError: [Errno 5] Input/output error

sim/tests/unit/pop/test_pop_yaml_loader.py:275: OSError
=========================== short test summary info ============================
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_date_that_does_not_exist_is_invalid_input[settings]
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_date_that_does_not_exist_is_invalid_input[sources]
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_date_that_does_not_exist_is_invalid_input[trip-model]
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_build_with_a_date_that_does_not_exist_exits_2[settings]
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_build_with_a_date_that_does_not_exist_exits_2[sources]
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_build_with_a_date_that_does_not_exist_exits_2[trip-model]
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_value_yaml_cannot_build_is_invalid_input[date-as-a-key]
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_value_yaml_cannot_build_is_invalid_input[0x_]
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_value_yaml_cannot_build_is_invalid_input[int-of-4301-digits]
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_value_yaml_cannot_build_is_invalid_input[bool-tag]
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_value_yaml_cannot_build_is_invalid_input[int-tag]
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_value_yaml_cannot_build_is_invalid_input[int-tag-empty]
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_value_yaml_cannot_build_is_invalid_input[float-tag]
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_value_yaml_cannot_build_is_invalid_input[float-tag-empty]
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_value_yaml_cannot_build_is_invalid_input[timestamp-tag]
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_build_with_a_value_yaml_cannot_build_exits_2[0x_]
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_build_with_a_value_yaml_cannot_build_exits_2[int-of-4301-digits]
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_build_with_a_value_yaml_cannot_build_exits_2[bool-tag]
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_build_with_a_value_yaml_cannot_build_exits_2[int-tag-empty]
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_build_with_a_value_yaml_cannot_build_exits_2[timestamp-tag]
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_long_value_is_cut_in_the_message[int-of-4301-digits]
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_long_value_is_cut_in_the_message[float-tag-of-300-letters]
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_csv_source_that_is_not_utf8_is_invalid_input
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_inspect_of_a_csv_source_that_is_not_utf8_is_invalid_input
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_build_with_a_csv_source_that_is_not_utf8_exits_2
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_polygons_file_that_is_not_utf8_is_invalid_input
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_build_with_a_polygons_file_that_is_not_utf8_exits_2
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_source_file_that_cannot_be_read_is_access_denied
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_build_with_a_source_file_that_cannot_be_read_exits_3
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_source_file_with_another_read_error_is_input_unreadable
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_polygons_file_that_cannot_be_read_is_access_denied
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_build_with_a_polygons_file_that_cannot_be_read_exits_3
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_polygons_file_with_another_read_error_is_input_unreadable
33 failed, 361 passed in 38.46s
```
<!-- /evidence E2 -->

Ticket #102, group C (E3 to E6): the pins can fail. Each pin fails on a copy of the finished tree with one place changed. E3 shows the change of `m1`, and E4 the two cases of `test_an_error_of_our_own_code_in_the_load_stays_as_it_is` failing there. E5 shows the change of `m2`, and E6 `test_a_file_the_build_wrote_that_cannot_be_hashed_stays_a_plain_oserror` failing there; the four access-denied tests of a source file and a polygons file fail there too, because their messages lose their start when the handling stands inside `sha256_file`.

<!-- evidence E3 -->
**E3: exit 1** · 2026-12-31 18:25:22 UTC · 0 s · commit `7f34ca8de3e6` · code `89c60fed675f` · 4 lines · SHA-256 `2e418bab8fe921b219742a137737a8b0a919fb50ab1a99faac9bdf601c5320bf`

```
$ diff sim/simkit/pop/config.py /tmp/aiops-102-r1/m1/sim/simkit/pop/config.py
239c239
<     except yaml.YAMLError as exc:
---
>     except (yaml.YAMLError, ValueError, KeyError) as exc:
```
<!-- /evidence E3 -->

<!-- evidence E4 -->
**E4: exit 1** · 2026-12-31 18:25:27 UTC · 45 s · commit `7f34ca8de3e6` · code `89c60fed675f` · 205 lines, the last 60 shown · SHA-256 `fb1d0ef8781be187d3c21e20b08c371993b9baef7829ad6d672cce9e6fcad610`

```
$ cd /tmp/aiops-102-r1/m1 && bash sim/tools/host_checks.sh sim/tests/unit/pop

path = PosixPath('/tmp/pytest-of-root/pytest-0/test_an_error_of_our_own_code_1/model.yaml')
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
        # An exception of the load that is not a `yaml.YAMLError` is handled in one place only: where PyYAML builds a bool,
        # an int, a float or a timestamp from one scalar. `_UniqueKeyLoader` wraps those four constructors, and each turns
        # the classes measured for it (`_REFUSED_SCALARS`) into `_ValueNotBuilt`, which is refused below as InvalidInput.
        # The known ones, not all: KeyError from the bool (`!!bool x`); ValueError (`0x_`; an integer of more than 4300
        # digits; `!!int abc`) and IndexError (`!!int ""`) from the int; ValueError (`!!float abc`) and IndexError
        # (`!!float ""`) from the float; ValueError (an unquoted date that does not exist, 2026-02-30) and AttributeError
        # (`!!timestamp x`) from the timestamp. Any other class, from these four or from another part of the load, is
        # still not handled and ends as a traceback (exit 1). One of them is known and left on purpose, RecursionError:
        # measured, a value nested 1200 levels deep raises it in the composer (`get_single_node`), and a key nested 400
        # levels deep in the constructor. It says that the stack ran out, not where it was used up, so catching it here
        # could report an endless recursion of our own as the user's invalid file.
        try:
            loader = _UniqueKeyLoader(text)  # inside the try: the reader refuses unprintable characters here
            try:
                node = loader.get_single_node()
                if node is None:
                    return None
                # Before construction: `flatten_mapping` takes the merge pair out of a mapping that merges itself
                # (`&a {<<: *a}`), so after it this check would find nothing and that mapping would load as `{}`.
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
        except _ValueNotBuilt as exc:
            cause = exc.cause
            raise InvalidInput(f"{what} {path} holds {_spelling(exc.node)!r} at line {exc.node.start_mark.line + 1}, "
                               f"which cannot be loaded as a YAML {exc.kind} "
                               f"({type(cause).__name__}: {str(cause)[:_WORDS_MAX]})") from exc
        except (yaml.YAMLError, ValueError, KeyError) as exc:
>           raise InvalidInput(f"{what} {path} is not YAML: {exc}") from exc
E           simkit.errors.InvalidInput: trip model /tmp/pytest-of-root/pytest-0/test_an_error_of_our_own_code_1/model.yaml is not YAML: 'a bug of ours'

sim/simkit/pop/config.py:240: InvalidInput
=========================== short test summary info ============================
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_an_error_of_our_own_code_in_the_load_stays_as_it_is[the-alias-check]
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_an_error_of_our_own_code_in_the_load_stays_as_it_is[the-repeated-key-check]
2 failed, 392 passed in 37.52s
```
<!-- /evidence E4 -->

<!-- evidence E5 -->
**E5: exit 1** · 2026-12-31 18:26:17 UTC · 0 s · commit `7f34ca8de3e6` · code `89c60fed675f` · 11 lines · SHA-256 `20ae2b585a58bb4d5e48c3864842e0f93bebd400fa577dc7c22f7b6fc7a67d60`

```
$ diff sim/simkit/pop/sources.py /tmp/aiops-102-r1/m2/sim/simkit/pop/sources.py
48,50c48,53
<     with open(path, "rb") as f:
<         while chunk := f.read(1 << 20):
<             h.update(chunk)
---
>     try:
>         with open(path, "rb") as f:
>             while chunk := f.read(1 << 20):
>                 h.update(chunk)
>     except PermissionError as exc:
>         raise InputAccessDenied(f"file {path} cannot be read: {exc.strerror or exc}") from exc
```
<!-- /evidence E5 -->

<!-- evidence E6 -->
**E6: exit 1** · 2026-12-31 18:26:23 UTC · 46 s · commit `7f34ca8de3e6` · code `89c60fed675f` · 212 lines, the last 60 shown · SHA-256 `9df8a918cab892569ccc3e0849049b4385591920482931e3d08316160e2a49a8`

```
$ cd /tmp/aiops-102-r1/m2 && bash sim/tools/host_checks.sh sim/tests/unit/pop
        h = hashlib.sha256()
        try:
>           with open(path, "rb") as f:
                 ^^^^^^^^^^^^^^^^
E           PermissionError: [Errno 13] Permission denied: '/tmp/simkit-pop-65-u7xnu12o/persons.parquet'

sim/simkit/pop/sources.py:49: PermissionError

The above exception was the direct cause of the following exception:

open_folder = PosixPath('/tmp/simkit-pop-65-u7xnu12o')

    def test_a_file_the_build_wrote_that_cannot_be_hashed_stays_a_plain_oserror(open_folder):
        """The build's own files (bundle.py:193, pop/cli.py:309) are not inputs: a hash that fails there must stay the
        plain OSError (exit 1), and not become a refusal of the user's input (exit 2 or 3)."""
        content = b"a table the build wrote\n"
        path = open_folder / "persons.parquet"  # any name but manifest.json, which `file_hashes` leaves out
        path.write_bytes(content)
        neighbour = _close(path)

        def read():
            hashed = sources.sha256_file(neighbour)  # the same reader enters the folder and hashes a file in it
            with pytest.raises(PermissionError):  # a SimkitError such as InputAccessDenied is not a PermissionError
                sources.sha256_file(path)
            with pytest.raises(PermissionError):
                bundle.file_hashes(open_folder)
            return hashed

>       assert _without_root(read) == hashlib.sha256(content).hexdigest()
               ^^^^^^^^^^^^^^^^^^^

sim/tests/unit/pop/test_pop_yaml_loader.py:726:
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
sim/tests/unit/pop/test_pop_yaml_loader.py:149: in _without_root
    return read()
           ^^^^^^
sim/tests/unit/pop/test_pop_yaml_loader.py:721: in read
    sources.sha256_file(path)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

path = PosixPath('/tmp/simkit-pop-65-u7xnu12o/persons.parquet')

    def sha256_file(path: Path) -> str:
        h = hashlib.sha256()
        try:
            with open(path, "rb") as f:
                while chunk := f.read(1 << 20):
                    h.update(chunk)
        except PermissionError as exc:
>           raise InputAccessDenied(f"file {path} cannot be read: {exc.strerror or exc}") from exc
E           simkit.errors.InputAccessDenied: file /tmp/simkit-pop-65-u7xnu12o/persons.parquet cannot be read: Permission denied

sim/simkit/pop/sources.py:53: InputAccessDenied
=========================== short test summary info ============================
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_source_file_that_cannot_be_read_is_access_denied
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_build_with_a_source_file_that_cannot_be_read_exits_3
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_polygons_file_that_cannot_be_read_is_access_denied
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_build_with_a_polygons_file_that_cannot_be_read_exits_3
FAILED sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_file_the_build_wrote_that_cannot_be_hashed_stays_a_plain_oserror
5 failed, 389 passed in 37.53s
```
<!-- /evidence E6 -->

Ticket #102, group D (E7 to E10): the finished tree. The ticket's two commands, CI's golden step and the list of changed files ran in this order on the worktree as it ends, with no edit between them.

<!-- evidence E7 -->
**E7: exit 0** · 2026-12-31 18:30:31 UTC · 46 s · commit `7f34ca8de3e6` · code `89c60fed675f` · 407 lines, the last 20 shown · SHA-256 `00975d1b7c807f909cd74fe39ba3675e81f2d50eb9a5864b276410f84fe04409`

```
$ bash sim/tools/host_checks.sh sim/tests/unit/pop -vv
sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_build_with_a_value_yaml_cannot_build_exits_2[int-tag-empty] PASSED [ 95%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_build_with_a_value_yaml_cannot_build_exits_2[timestamp-tag] PASSED [ 95%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_long_value_is_cut_in_the_message[int-of-4301-digits] PASSED [ 96%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_long_value_is_cut_in_the_message[float-tag-of-300-letters] PASSED [ 96%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_an_error_of_our_own_code_in_the_load_stays_as_it_is[the-alias-check] PASSED [ 96%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_an_error_of_our_own_code_in_the_load_stays_as_it_is[the-repeated-key-check] PASSED [ 96%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_csv_source_that_is_not_utf8_is_invalid_input PASSED [ 97%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_inspect_of_a_csv_source_that_is_not_utf8_is_invalid_input PASSED [ 97%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_build_with_a_csv_source_that_is_not_utf8_exits_2 PASSED [ 97%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_polygons_file_that_is_not_utf8_is_invalid_input PASSED [ 97%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_build_with_a_polygons_file_that_is_not_utf8_exits_2 PASSED [ 98%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_source_file_that_cannot_be_read_is_access_denied PASSED [ 98%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_build_with_a_source_file_that_cannot_be_read_exits_3 PASSED [ 98%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_source_file_with_another_read_error_is_input_unreadable PASSED [ 98%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_polygons_file_that_cannot_be_read_is_access_denied PASSED [ 99%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_build_with_a_polygons_file_that_cannot_be_read_exits_3 PASSED [ 99%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_polygons_file_with_another_read_error_is_input_unreadable PASSED [ 99%]
sim/tests/unit/pop/test_pop_yaml_loader.py::test_a_file_the_build_wrote_that_cannot_be_hashed_stays_a_plain_oserror PASSED [100%]

============================= 394 passed in 37.40s =============================
```
<!-- /evidence E7 -->

<!-- evidence E8 -->
**E8: exit 0** · 2026-12-31 18:31:23 UTC · 72 s · commit `7f34ca8de3e6` · code `89c60fed675f` · 22 lines, the last 20 shown · SHA-256 `73651f393f2ab50275e2f12ddcea32b1bc10ccb7817ad3a36cdb707358609619`

```
$ bash sim/tools/host_checks.sh
[notice] To update, run: pip install --upgrade pip
All checks passed!
........................................................................ [  6%]
........................................................................ [ 12%]
........................................................................ [ 18%]
........................................................................ [ 24%]
........................................................................ [ 30%]
........................................................................ [ 36%]
........................................................................ [ 42%]
........................................................................ [ 48%]
........................................................................ [ 54%]
........................................................................ [ 60%]
........................................................................ [ 66%]
........................................................................ [ 72%]
........................................................................ [ 78%]
........................................................................ [ 84%]
........................................................................ [ 90%]
........................................................................ [ 96%]
....................................                                     [100%]
1188 passed, 126 deselected in 63.94s (0:01:03)
```
<!-- /evidence E8 -->

<!-- evidence E9 -->
**E9: exit 0** · 2026-12-31 18:32:41 UTC · 152 s · commit `7f34ca8de3e6` · code `89c60fed675f` · image `simkit:dev bee82dfd4986` built · 35 lines, the last 20 shown · SHA-256 `76077892244512e2031ff1ec8a2874bca801f2f792cee029a7d85969ed68e027`

```
$ docker build -q -t simkit:dev sim && docker run --memory 8g --rm simkit:dev pytest -m golden
.......                                    [ 20%]
tests/golden/test_m2_flows.py .......................................... [ 53%]
...................................                                      [ 81%]
tests/golden/test_m5b.py ....
[m5b golden] baseline=False 22:05-22:10 mean speed (m/s), dry -> storm: CG 13.11 -> 6.40, CN 13.13 -> 6.21, CS 12.73 -> 6.38, CW 12.11 -> 5.73, SC 9.82 -> 5.11, WC 9.44 -> 5.17

[m5b golden] baseline=True 22:05-22:10 mean speed (m/s), dry -> storm: CN 13.11 -> 6.20, CS 12.70 -> 6.38, CW 12.09 -> 5.73, SC 9.81 -> 5.11, WC 9.46 -> 5.26
.
[m5b golden] dry baseline=False valid=True: delivery.golden-mixer-v0 3, persona.passenger.angry 21, persona.passenger.anxious 17, persona.passenger.careful 32, persona.passenger.dissociative 13, persona.passenger.risky 20

[m5b golden] dry baseline=True valid=True: persona.passenger.angry 21, persona.passenger.anxious 17, persona.passenger.careful 32, persona.passenger.dissociative 13, persona.passenger.risky 20

[m5b golden] golden-storm-v0 baseline=False valid=True: delivery.golden-mixer-v0 3, persona.passenger.angry 21, persona.passenger.anxious 17, persona.passenger.careful 32, persona.passenger.dissociative 13, persona.passenger.risky 20

[m5b golden] golden-storm-v0 baseline=True valid=True: persona.passenger.angry 21, persona.passenger.anxious 17, persona.passenger.careful 32, persona.passenger.dissociative 13, persona.passenger.risky 20
...                                        [ 88%]
tests/golden/test_m5b_defaults.py ..                                     [ 89%]
tests/golden/test_m5b_sumo.py .............                              [100%]

=============== 126 passed, 1188 deselected in 142.79s (0:02:22) ===============
```
<!-- /evidence E9 -->

<!-- evidence E10 -->
**E10: exit 0** · 2026-12-31 18:35:18 UTC · 0 s · commit `7f34ca8de3e6` · code `89c60fed675f` · 6 lines · SHA-256 `2e8a75a1da2615e8e666b666f84f1e4ea6fa3c1216325c71b1699121b70b7892`

```
$ git status --porcelain
 M .kiro/specs/m5a-population/design.md
 M sim/simkit/pop/config.py
 M sim/simkit/pop/polygons.py
 M sim/simkit/pop/sources.py
 M sim/tests/unit/pop/test_pop_yaml_loader.py
?? docs/60-evidence/aiops-102.md
```
<!-- /evidence E10 -->
