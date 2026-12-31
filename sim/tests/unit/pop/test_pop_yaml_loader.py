"""M5a fix (ticket #65): the settings, sources and trip-model files `simkit pop` cannot read as YAML.

One loader serves the three files, so each case runs on all three: a file that is not UTF-8, a folder, a file the
reader may not open, a repeated key and an alias that refers to itself. Every one is a refusal with an exit code of
its own (design §13), never a traceback, and a refused build writes nothing under its output folder.

Ticket #102 adds the two kinds that were left. A: a value that PyYAML's constructor refuses with an exception that is
not a `yaml.YAMLError` (an unquoted date that does not exist, `0x_`, an integer of more than 4300 digits, an explicit
tag on text that is not one). B: a `.csv` source table or a polygons file that is not UTF-8, and one that the reader
may not open. Two tests are pins, which pass before the change as well: an error of our own code inside the load, and
a failed hash of a file the build itself wrote, stay the plain exceptions they are (exit 1: simkit/errors.py, "1 bug").
"""

import errno
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import popfix
import pytest
import yaml

from simkit.errors import InputAccessDenied, InputUnreadable, InvalidInput
from simkit.pop import bundle, config, polygons, sources

KV = Path(__file__).resolve().parents[4] / "scenarios" / "population"
needs_scenarios = pytest.mark.skipif(not KV.is_dir(), reason="scenarios/ is not in this checkout (inside the image)")
LOADERS = {"settings": (config.load_settings, "settings file"), "sources": (config.load_sources, "sources file"),
           "trip-model": (config.load_trip_model, "trip model")}
KINDS = list(LOADERS)
NOBODY = 65534  # an ordinary user: root gives its rights up to it, so that a file's mode counts
NOT_UTF8 = b"# caf\xe9\n"  # Latin-1 for "café": 0xE9 followed by a line end is not UTF-8
ALIAS = "note: &a [*a]\n"  # one list that holds itself, nothing larger
AGAIN = {"settings": ("seed", "7"), "sources": ("note", "again"), "trip-model": ("return_home", "true")}
NO_SUCH_DATE = "2026-02-30"  # February has no 30th: written without quotes, YAML takes it for a timestamp
DIGITS = "1" * 4301  # one digit more than Python turns into an integer (sys.get_int_max_str_digits() is 4300)
# A scalar that PyYAML's constructor refuses with an exception that is not a `yaml.YAMLError` (ticket #102, part A):
# the file's text, the scalar as the file writes it (cut to 80 characters), the YAML kind it cannot be loaded as, the
# exception's class and the start of its words. Measured on the head with PyYAML 6.0.4 and Python 3.12.
UNBUILDABLE = {
    "date-as-a-key": (f"{NO_SUCH_DATE}: x\n", NO_SUCH_DATE, "timestamp", "ValueError", "day is out of range for month"),
    "0x_": ("a: 0x_\n", "0x_", "int", "ValueError", "invalid literal for int() with base 16: ''"),
    "int-of-4301-digits": (f"a: {DIGITS}\n", DIGITS[:80], "int", "ValueError", "Exceeds the limit (4300 digits)"),
    "bool-tag": ("a: !!bool x\n", "x", "bool", "KeyError", "'x'"),
    "int-tag": ("a: !!int abc\n", "abc", "int", "ValueError", "invalid literal for int() with base 10: 'abc'"),
    "int-tag-empty": ('a: !!int ""\n', "", "int", "IndexError", "string index out of range"),
    "float-tag": ("a: !!float abc\n", "abc", "float", "ValueError", "could not convert string to float: 'abc'"),
    "float-tag-empty": ('a: !!float ""\n', "", "float", "IndexError", "string index out of range"),
    "timestamp-tag": ("a: !!timestamp x\n", "x", "timestamp", "AttributeError",
                      "'NoneType' object has no attribute 'groupdict'"),
}
# `float()` puts the whole text it was given into its words: 300 letters are enough to show the cut at 200, and keep
# the head's failure output short.
LONG = {"int-of-4301-digits": f"a: {DIGITS}\n", "float-tag-of-300-letters": f"a: !!float {'x' * 300}\n"}
CSV_SOURCE = ("amenities_t", "amenities.csv")  # a `.csv` source of the synthetic region: its id and its file's name


def _files(folder: Path) -> dict[str, Path]:
    """A valid synthetic region and trip model under folder: the path of each of the three files."""
    settings = popfix.region(folder / "region")
    return {"settings": settings, "sources": settings.parent / "sources.yaml", "trip-model": popfix.trip_model(folder)}


def _fixture_model() -> str:
    return (popfix.FIX / "trip-model-synthetic.yaml").read_text(encoding="utf-8")


def _first_line(text) -> str:
    return (str(text).splitlines() or [""])[0]


def _refusal(loader, path: Path, loaded: str) -> InvalidInput:
    """The InvalidInput the loader raises. Any other exception leaves the test as it is."""
    try:
        loader(path)
    except InvalidInput as exc:
        return exc
    pytest.fail(f"loaded with no refusal: {loaded}")


def _holds(message, topic: str, what: str, path: Path, *parts: str) -> None:
    """The message starts with which file it is and its path, and holds every part; else one line says what it was."""
    text = str(message)
    if not text.startswith(f"{what} {path} ") or any(part not in text for part in parts):
        pytest.fail(f"refused, but not for {topic}: {_first_line(text)[:150]}")


def _build(settings: Path, store: Path, trip_model: Path, user: int | None = None):
    env = dict(os.environ)
    env[config.SYNTHETIC_ENV] = "1"
    cmd = [sys.executable, "-m", "simkit.cli", "pop", "build", "--settings", str(settings), "--version", "syn-2024-v1",
           "--out", str(store), "--work", str(store.parent / f"work-{store.name}"), "--trip-model", str(trip_model)]
    extra = {} if user is None else {"user": user}
    return subprocess.run(cmd, capture_output=True, text=True, env=env, timeout=600, **extra)


def _refused(r, store: Path, exit_code: int, error_class: str) -> str:
    """The build ended with that exit code and one `command_failed` line, and wrote nothing; return its reason."""
    last = (r.stderr.strip().splitlines() or [""])[-1]
    if r.returncode != exit_code:
        pytest.fail(f"exit {r.returncode}, not {exit_code}; stderr ends: {last[:200] or '(nothing on stderr)'}")
    try:
        line = json.loads(last)
    except ValueError:
        pytest.fail(f"exit {r.returncode}; the last stderr line is not JSON: {last[:200]}")
    if not isinstance(line, dict) or line.get("event") != "command_failed" or line.get("exit_code") != exit_code \
            or line.get("class") != error_class or not isinstance(line.get("reason"), str):
        pytest.fail(f"exit {r.returncode}; not the command_failed line of class {error_class}: {last[:200]}")
    if "Traceback" in r.stderr:
        pytest.fail(f"exit {r.returncode} with a traceback on stderr")
    if store.exists():
        pytest.fail(f"exit {r.returncode}, but the output folder was written")
    return line["reason"]


@pytest.fixture
def open_folder():
    """A folder any user can enter. pytest's tmp_path is closed to other users at three levels, so a reader without
    root's rights would be refused on every path under it, whatever the file's own mode. Its mode is 0o777: the build
    test that runs as uid 65534 asserts that nothing was written under this folder, and with 0o755 that user could not
    have written there anyway, so the assertion could not fail."""
    folder = Path(tempfile.mkdtemp(prefix="simkit-pop-65-"))
    folder.chmod(0o777)
    yield folder
    shutil.rmtree(folder, ignore_errors=True)


def _closed(folder: Path, kind: str) -> tuple[dict[str, Path], Path]:
    """The three files, the one of that kind with mode 0, and a readable copy of it beside it."""
    files = _files(folder)
    neighbour = files[kind].with_name(f"readable-{files[kind].name}")
    shutil.copyfile(files[kind], neighbour)
    neighbour.chmod(0o644)
    files[kind].chmod(0)
    return files, neighbour


def _without_root(read):
    """Run read() as a user whose rights a file's mode limits: root gives its rights up for the call only."""
    if os.geteuid() != 0:
        return read()
    os.seteuid(NOBODY)
    try:
        return read()
    finally:
        os.seteuid(0)


# ---------------------------------------------------------------- helpers of ticket #102


def _says(message, topic: str, start: str, *parts: str) -> None:
    """The message starts with `start` and holds every part; else one line says what it was."""
    text = str(message)
    if not text.startswith(start) or any(part not in text for part in parts):
        pytest.fail(f"refused, but not for {topic}: {_first_line(text)[:150]}")


def _one_command_failed_line(r) -> None:
    """stderr holds exactly one line that is JSON with the event `command_failed` (`_refused` reads only the last)."""
    found = 0
    for line in r.stderr.splitlines():
        try:
            parsed = json.loads(line)
        except ValueError:
            continue
        if isinstance(parsed, dict) and parsed.get("event") == "command_failed":
            found += 1
    if found != 1:
        pytest.fail(f"{found} command_failed lines on stderr, not one")


def _cannot_be_loaded(spelling: str, line: int, kind: str, error: str, words: str) -> str:
    """What `_load_yaml` says after the file and its path, up to the start of the constructor's own words."""
    return f"holds {spelling!r} at line {line}, which cannot be loaded as a YAML {kind} ({error}: {words}"


def _write_the_date(path: Path, kind: str) -> int:
    """Write the date that does not exist into that file without quotes, as a person would; its 1-based line."""
    text = path.read_text(encoding="utf-8")
    assert text.endswith("\n")
    assert NO_SUCH_DATE not in text
    lines = text.splitlines()
    if kind == "trip-model":  # in the place of the approval's date, which the valid file writes in quotes
        dated = [n for n, line in enumerate(lines) if line.strip().startswith("date:")]
        assert len(dated) == 1
        old = lines[dated[0]]
        assert old.startswith(" ") and "2026-12-07" in old  # a key of `approval`, with the fixture's date
        lines[dated[0]] = f"{old[:old.index('date:')]}date: {NO_SUCH_DATE}"
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        return dated[0] + 1
    assert not any(line.startswith("checked:") for line in lines)  # a new top-level key, not a repeated one
    path.write_text(f"{text}checked: {NO_SUCH_DATE}\n", encoding="utf-8")
    return len(lines) + 1


def _no_such_date(line: int) -> str:
    return _cannot_be_loaded(NO_SUCH_DATE, line, "timestamp", "ValueError", "day is out of range for month)")


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _source_file(files: dict[str, Path]) -> Path:
    """The `.csv` source's file, at the path the reader names: beside the sources file, as the settings resolve it."""
    return config.resolve(files["settings"], files["sources"].name).parent / "sources" / CSV_SOURCE[1]


def _polygons_file(files: dict[str, Path]) -> Path:
    return config.resolve(files["settings"], "polygons.geojson")


def _pin_source(files: dict[str, Path]) -> None:
    """The sources file pins the `.csv` source's file as it is now: its hash check passes, so its read is reached."""
    data = yaml.safe_load(files["sources"].read_text(encoding="utf-8"))
    entries = [e for e in data["sources"] if e["id"] == CSV_SOURCE[0]]
    assert len(entries) == 1 and entries[0]["file"] == f"sources/{CSV_SOURCE[1]}"
    entries[0]["sha256"] = _sha256(_source_file(files))
    files["sources"].write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")


def _pin_polygons(files: dict[str, Path]) -> None:
    """The settings pin the polygons file as it is now: its hash check passes, so its read is reached."""
    data = yaml.safe_load(files["settings"].read_text(encoding="utf-8"))
    assert data["polygons"]["file"] == "polygons.geojson"
    data["polygons"]["sha256"] = _sha256(_polygons_file(files))
    files["settings"].write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")


def _region(files: dict[str, Path]):
    """The settings and the sources as the build loads them, and the folder the sources' files are named from."""
    settings = config.load_settings(files["settings"])
    sources_path = config.resolve(files["settings"], settings.sources)
    return settings, config.load_sources(sources_path), sources_path.parent


def _load_polygons(files: dict[str, Path], settings=None):
    """The polygons as the build loads them (simkit/pop/cli.py, step 1)."""
    settings = settings or config.load_settings(files["settings"])
    return polygons.load(config.resolve(files["settings"], settings.polygons.file), settings.polygons.sha256,
                         [d.name for d in settings.districts])


def _close(path: Path) -> Path:
    """Give that file mode 0 and put a readable copy beside it: the copy's path."""
    neighbour = path.with_name(f"readable-{path.name}")
    shutil.copyfile(path, neighbour)
    neighbour.chmod(0o644)
    path.chmod(0)
    return neighbour


def _build_user() -> int | None:
    """The user the build runs as when a file's mode is what it tests: one whom the mode limits."""
    return NOBODY if os.geteuid() == 0 else None


def _read_by(user: int | None, path: Path) -> None:
    """A process of that user reads the file, or the test fails: the folder would be what refuses the build."""
    extra = {} if user is None else {"user": user}
    read = subprocess.run([sys.executable, "-c", "import sys; open(sys.argv[1], 'rb').read()", str(path)],
                          capture_output=True, text=True, timeout=60, **extra)
    if read.returncode != 0:
        pytest.fail(f"the readable copy could not be read: {(read.stderr.strip().splitlines() or [''])[-1][:200]}")


def _io_error(path):
    """In the place of `sha256_file`: the read fails for a reason that is not the file's mode."""
    raise OSError(errno.EIO, os.strerror(errno.EIO))


# ---------------------------------------------------------------- a file that cannot be read as text (criterion 1)


@pytest.mark.parametrize("kind", KINDS)
def test_a_file_that_is_not_utf8_is_invalid_input(tmp_path, kind):
    loader, what = LOADERS[kind]
    path = _files(tmp_path)[kind]
    path.write_bytes(path.read_bytes() + NOT_UTF8)
    with pytest.raises(InvalidInput) as e:
        loader(path)
    assert e.value.exit_code == 2
    _holds(e.value, "the encoding", what, path, "is not UTF-8")


@pytest.mark.parametrize("kind", KINDS)
def test_a_build_with_a_file_that_is_not_utf8_exits_2(tmp_path, kind):
    files = _files(tmp_path)
    files[kind].write_bytes(files[kind].read_bytes() + NOT_UTF8)
    r = _build(files["settings"], tmp_path / "store", files["trip-model"])
    reason = _refused(r, tmp_path / "store", 2, "invalid_input")
    _holds(reason, "the encoding", LOADERS[kind][1], files[kind], "is not UTF-8")


@pytest.mark.parametrize("kind", KINDS)
def test_a_folder_is_input_unreadable(tmp_path, kind):
    loader, what = LOADERS[kind]
    path = _files(tmp_path)[kind]
    path.unlink()
    path.mkdir()
    with pytest.raises(InputUnreadable) as e:
        loader(path)
    assert e.value.exit_code == 3
    assert e.value.error_class == "input_unreadable"
    _holds(e.value, "the folder", what, path, "cannot be read")


@pytest.mark.parametrize("kind", KINDS)
def test_a_build_with_a_folder_exits_3(tmp_path, kind):
    files = _files(tmp_path)
    files[kind].unlink()
    files[kind].mkdir()
    r = _build(files["settings"], tmp_path / "store", files["trip-model"])
    reason = _refused(r, tmp_path / "store", 3, "input_unreadable")
    _holds(reason, "the folder", LOADERS[kind][1], files[kind], "cannot be read")


@pytest.mark.parametrize("kind", KINDS)
def test_a_file_that_cannot_be_read_is_access_denied(open_folder, kind):
    loader, what = LOADERS[kind]
    files, neighbour = _closed(open_folder, kind)

    def read():
        loaded = loader(neighbour)  # the same reader enters the folder and reads a file: the refusal is the file's
        with pytest.raises(InputAccessDenied) as e:
            loader(files[kind])
        return loaded, e.value

    loaded, exc = _without_root(read)
    assert loaded is not None
    assert exc.exit_code == 3
    assert exc.error_class == "access_denied"
    _holds(exc, "the file's mode", what, files[kind], "cannot be read", "Permission denied")


@pytest.mark.parametrize("kind", KINDS)
def test_a_build_with_a_file_that_cannot_be_read_exits_3(open_folder, kind):
    files, neighbour = _closed(open_folder, kind)
    user = NOBODY if os.geteuid() == 0 else None
    extra = {} if user is None else {"user": user}
    read = subprocess.run([sys.executable, "-c", "import sys; open(sys.argv[1], encoding='utf-8').read()",
                           str(neighbour)], capture_output=True, text=True, timeout=60, **extra)
    if read.returncode != 0:  # then the folder, not the file's mode, would be what refuses the build
        pytest.fail(f"the readable copy could not be read: {(read.stderr.strip().splitlines() or [''])[-1][:200]}")
    r = _build(files["settings"], open_folder / "store", files["trip-model"], user)
    reason = _refused(r, open_folder / "store", 3, "access_denied")
    _holds(reason, "the file's mode", LOADERS[kind][1], files[kind], "cannot be read", "Permission denied")


# ---------------------------------------------------------------- a repeated key (criterion 4)


@pytest.mark.parametrize("kind", KINDS)
def test_a_repeated_key_is_refused(tmp_path, kind):
    loader, what = LOADERS[kind]
    path = _files(tmp_path)[kind]
    key, value = AGAIN[kind]
    text = path.read_text(encoding="utf-8")
    assert text.endswith("\n")
    assert sum(line.startswith(f"{key}:") for line in text.splitlines()) == 1  # a top-level key, written once
    path.write_text(f"{text}{key}: {value}\n", encoding="utf-8")
    exc = _refusal(loader, path, "the last value won")
    assert exc.exit_code == 2
    _holds(exc, "the repeated key", what, path, "repeats a key", f"{key!r} at line {text.count(chr(10)) + 1} ")


@pytest.mark.parametrize(("text", "named"), [
    pytest.param("a: 1\nb: 2\na: 3\n", "'a' at line 3 is the same key as 'a' at line 1", id="top"),
    pytest.param("m:\n  a: 1\n  a: 2\n", "'a' at line 3 is the same key as 'a' at line 2", id="nested"),
    pytest.param("l:\n  - {k: 1, k: 2}\n", "'k' at line 2 is the same key as 'k' at line 2", id="in-a-list"),
])
def test_a_repeated_key_is_refused_at_any_depth(tmp_path, text, named):
    path = tmp_path / "model.yaml"
    path.write_text(text, encoding="utf-8")
    exc = _refusal(config.load_trip_model, path, "the last value won")
    assert exc.exit_code == 2
    _holds(exc, "the repeated key", "trip model", path, "repeats a key", named)


@pytest.mark.parametrize("text", [
    pytest.param("1: x\n1.0: y\n", id="1-and-1.0"),
    pytest.param("yes: x\ntrue: y\n", id="yes-and-true"),
    pytest.param('a: 1\n"a": 2\n', id="a-and-quoted-a"),
])
def test_two_spellings_that_load_as_one_key_are_refused(tmp_path, text):
    path = tmp_path / "model.yaml"
    path.write_text(text, encoding="utf-8")
    exc = _refusal(config.load_trip_model, path, "the last value won")
    assert exc.exit_code == 2
    _holds(exc, "the repeated key", "trip model", path, "repeats a key", "line 2")


def test_two_keys_that_stay_apart_as_loaded_are_not_a_repeated_key(tmp_path):
    path = tmp_path / "model.yaml"
    path.write_text('0: x\n"0": y\n', encoding="utf-8")
    assert config.load_trip_model(path) == {0: "x", "0": "y"}


@pytest.mark.parametrize(("path", "kind"), [
    pytest.param(KV / "klang-valley.yaml", "settings", id="klang-valley", marks=needs_scenarios),
    pytest.param(KV / "sources.yaml", "sources", id="sources", marks=needs_scenarios),
    pytest.param(KV / "trip-model.yaml", "trip-model", id="trip-model-template", marks=needs_scenarios),
    pytest.param(popfix.FIX / "settings.yaml", "settings", id="fixture-settings"),
    pytest.param(popfix.FIX / "trip-model-synthetic.yaml", "trip-model", id="fixture-trip-model"),
])
def test_the_committed_files_still_load(path, kind):
    assert LOADERS[kind][0](path) is not None
    assert config._load_yaml(path, LOADERS[kind][1]) == yaml.safe_load(path.read_text(encoding="utf-8"))


def test_a_build_with_a_repeated_key_in_the_trip_model_exits_2(tmp_path):
    settings = popfix.region(tmp_path / "region")
    model = tmp_path / "model.yaml"
    model.write_text(_fixture_model() + "return_home: false\n", encoding="utf-8")
    r = _build(settings, tmp_path / "store", model)
    reason = _refused(r, tmp_path / "store", 2, "invalid_input")
    _holds(reason, "the repeated key", "trip model", model, "repeats a key", "'return_home'")


# ---------------------------------------------------------------- an alias that refers to itself (criterion 6)


@pytest.mark.parametrize("kind", KINDS)
def test_an_alias_that_refers_to_itself_is_refused(tmp_path, kind):
    loader, what = LOADERS[kind]
    path = tmp_path / "file.yaml"
    path.write_text(ALIAS, encoding="utf-8")
    exc = _refusal(loader, path, "the value holds itself")
    assert exc.exit_code == 2
    _holds(exc, "the alias", what, path, "an alias that refers to itself", "line 1")


def test_a_build_with_an_alias_that_refers_to_itself_exits_2(tmp_path):
    settings = popfix.region(tmp_path / "region")
    first, rest = _fixture_model().split("\n", 1)
    assert first.startswith("note:")
    model = tmp_path / "model.yaml"
    model.write_text(ALIAS + rest, encoding="utf-8")
    r = _build(settings, tmp_path / "store", model)
    reason = _refused(r, tmp_path / "store", 2, "invalid_input")
    _holds(reason, "the alias", "trip model", model, "an alias that refers to itself")


# ---------------------------------------------------------------- not YAML (as before)


@pytest.mark.parametrize("text", [
    pytest.param("a: [1\n", id="open-bracket"),
    pytest.param("? [a, b]\n: 1\n", id="unhashable-key"),
])
def test_a_trip_model_that_is_not_yaml_is_invalid_input(tmp_path, text):
    path = tmp_path / "model.yaml"
    path.write_text(text, encoding="utf-8")
    with pytest.raises(InvalidInput) as e:
        config.load_trip_model(path)
    assert type(e.value) is InvalidInput
    assert e.value.exit_code == 2
    _holds(e.value, "the YAML error", "trip model", path, "is not YAML")


def test_a_build_with_a_trip_model_that_is_not_yaml_exits_2(tmp_path):
    settings = popfix.region(tmp_path / "region")
    model = tmp_path / "model.yaml"
    model.write_text("a: [1\n", encoding="utf-8")
    r = _build(settings, tmp_path / "store", model)
    reason = _refused(r, tmp_path / "store", 2, "invalid_input")
    _holds(reason, "the YAML error", "trip model", model, "is not YAML")


# ---------------------------------------------------------------- a value YAML cannot build (ticket #102, part A)


@pytest.mark.parametrize("kind", KINDS)
def test_a_date_that_does_not_exist_is_invalid_input(tmp_path, kind):
    loader, what = LOADERS[kind]
    path = _files(tmp_path)[kind]
    line = _write_the_date(path, kind)
    with pytest.raises(InvalidInput) as e:
        loader(path)
    assert e.value.exit_code == 2
    _holds(e.value, "the date", what, path, _no_such_date(line))
    assert "quote" not in str(e.value).replace(str(path), "").lower()  # that reason is the gate's, not the loader's


@pytest.mark.parametrize("kind", KINDS)
def test_a_build_with_a_date_that_does_not_exist_exits_2(tmp_path, kind):
    files = _files(tmp_path)
    line = _write_the_date(files[kind], kind)
    r = _build(files["settings"], tmp_path / "store", files["trip-model"])
    reason = _refused(r, tmp_path / "store", 2, "invalid_input")
    _one_command_failed_line(r)
    _holds(reason, "the date", LOADERS[kind][1], files[kind], _no_such_date(line))
    assert "quote" not in reason.replace(str(files[kind]), "").lower()


@pytest.mark.parametrize("case", [pytest.param(case, id=case) for case in UNBUILDABLE])
def test_a_value_yaml_cannot_build_is_invalid_input(tmp_path, case):
    text, spelling, kind, error, words = UNBUILDABLE[case]
    path = tmp_path / "model.yaml"
    path.write_text(text, encoding="utf-8")
    with pytest.raises(InvalidInput) as e:
        config.load_trip_model(path)
    assert e.value.exit_code == 2
    _holds(e.value, "the value", "trip model", path, _cannot_be_loaded(spelling, 1, kind, error, words))


@pytest.mark.parametrize("case", [pytest.param(case, id=case) for case in (
    "0x_", "int-of-4301-digits", "bool-tag", "int-tag-empty", "timestamp-tag")])  # every class, and each ValueError
def test_a_build_with_a_value_yaml_cannot_build_exits_2(tmp_path, case):
    text, spelling, kind, error, words = UNBUILDABLE[case]
    settings = popfix.region(tmp_path / "region")
    fixture = _fixture_model()
    assert fixture.endswith("\n")
    assert not any(line.startswith("a:") for line in fixture.splitlines())  # a new top-level key, not a repeated one
    model = tmp_path / "model.yaml"
    model.write_text(fixture + text, encoding="utf-8")
    r = _build(settings, tmp_path / "store", model)
    reason = _refused(r, tmp_path / "store", 2, "invalid_input")
    _one_command_failed_line(r)
    _holds(reason, "the value", "trip model", model,
           _cannot_be_loaded(spelling, fixture.count("\n") + 1, kind, error, words))


@pytest.mark.parametrize("case", [pytest.param(case, id=case) for case in LONG])
def test_a_long_value_is_cut_in_the_message(tmp_path, case):
    path = tmp_path / "model.yaml"
    path.write_text(LONG[case], encoding="utf-8")
    with pytest.raises(InvalidInput) as e:
        config.load_trip_model(path)
    message, start = str(e.value), f"trip model {path} "
    if not message.startswith(start) or len(message) > len(start) + 500:
        pytest.fail(f"a message of {len(message)} characters that starts: {message[:150]}")
    if "1" * 81 in message or "x" * 201 in message:  # the scalar is cut to 80 characters, the words to 200
        pytest.fail(f"a message of {len(message)} characters that holds the value uncut")


@pytest.mark.parametrize(("ours", "error"), [
    pytest.param("_self_reference", ValueError, id="the-alias-check"),
    pytest.param("_refuse_repeated_keys", KeyError, id="the-repeated-key-check"),
])
def test_an_error_of_our_own_code_in_the_load_stays_as_it_is(tmp_path, monkeypatch, ours, error):
    """A bug of ours inside the load must still end as exit 1 (simkit/errors.py), not as the user's invalid file."""

    def broken(*args, **kwargs):
        raise error("a bug of ours")

    monkeypatch.setattr(config if ours == "_self_reference" else config._UniqueKeyLoader, ours, broken)
    path = tmp_path / "model.yaml"
    path.write_text("a: 1\n", encoding="utf-8")
    with pytest.raises(error, match="a bug of ours"):  # InvalidInput is neither a ValueError nor a KeyError
        config.load_trip_model(path)


# ---------------------------------------------------------------- a source table, the polygons (ticket #102, part B)


def test_a_csv_source_that_is_not_utf8_is_invalid_input(tmp_path):
    files = _files(tmp_path)
    path = _source_file(files)
    path.write_bytes(path.read_bytes() + NOT_UTF8)
    _pin_source(files)
    settings, srcs, base = _region(files)
    assert sources.verify(settings, srcs, base)[CSV_SOURCE[0]] == path  # the hash passes: the read is what refuses
    with pytest.raises(InvalidInput) as e:
        sources.load(settings, srcs, base)
    assert e.value.exit_code == 2
    _says(e.value, "the encoding", f"{CSV_SOURCE[1]} is not UTF-8 text: ", "0xe9")


def test_inspect_of_a_csv_source_that_is_not_utf8_is_invalid_input(tmp_path):
    path = tmp_path / CSV_SOURCE[1]
    shutil.copyfile(popfix.TABLES / CSV_SOURCE[1], path)
    assert sources.inspect(path, "transcribed")["columns"]  # as it is committed, the table is read
    path.write_bytes(path.read_bytes() + NOT_UTF8)
    with pytest.raises(InvalidInput) as e:
        sources.inspect(path, "transcribed")
    assert e.value.exit_code == 2
    _says(e.value, "the encoding", f"{CSV_SOURCE[1]} is not UTF-8 text: ", "0xe9")


def test_a_build_with_a_csv_source_that_is_not_utf8_exits_2(tmp_path):
    files = _files(tmp_path)
    path = _source_file(files)
    path.write_bytes(path.read_bytes() + NOT_UTF8)
    _pin_source(files)
    r = _build(files["settings"], tmp_path / "store", files["trip-model"])
    reason = _refused(r, tmp_path / "store", 2, "invalid_input")
    _one_command_failed_line(r)
    _says(reason, "the encoding", f"{CSV_SOURCE[1]} is not UTF-8 text: ", "0xe9")


def test_a_polygons_file_that_is_not_utf8_is_invalid_input(tmp_path):
    files = _files(tmp_path)
    path = _polygons_file(files)
    path.write_bytes(path.read_bytes() + NOT_UTF8)
    _pin_polygons(files)
    settings = config.load_settings(files["settings"])
    assert settings.polygons.sha256 == _sha256(path)  # the hash passes: the read is what refuses
    with pytest.raises(InvalidInput) as e:
        _load_polygons(files, settings)
    assert e.value.exit_code == 2
    _says(e.value, "the encoding", "polygons file polygons.geojson is not UTF-8 text: ", "0xe9")


def test_a_build_with_a_polygons_file_that_is_not_utf8_exits_2(tmp_path):
    files = _files(tmp_path)
    path = _polygons_file(files)
    path.write_bytes(path.read_bytes() + NOT_UTF8)
    _pin_polygons(files)
    r = _build(files["settings"], tmp_path / "store", files["trip-model"])
    reason = _refused(r, tmp_path / "store", 2, "invalid_input")
    _one_command_failed_line(r)
    _says(reason, "the encoding", "polygons file polygons.geojson is not UTF-8 text: ", "0xe9")


def test_a_source_file_that_cannot_be_read_is_access_denied(open_folder):
    files = _files(open_folder)
    path = _source_file(files)
    settings, srcs, base = _region(files)
    neighbour = _close(path)

    def read():
        hashed = sources.sha256_file(neighbour)  # the same reader enters the folder and reads a file in it
        with pytest.raises(InputAccessDenied) as e:
            sources.verify(settings, srcs, base)
        return hashed, e.value

    hashed, exc = _without_root(read)
    assert hashed == srcs.by_id()[CSV_SOURCE[0]].sha256  # the copy is the pinned file: only the mode differs
    assert exc.exit_code == 3
    assert exc.error_class == "access_denied"
    _says(exc, "the file's mode", f"source {CSV_SOURCE[0]}: file {path} cannot be read: ", "Permission denied")


def test_a_build_with_a_source_file_that_cannot_be_read_exits_3(open_folder):
    files = _files(open_folder)
    path = _source_file(files)
    user = _build_user()
    _read_by(user, _close(path))
    r = _build(files["settings"], open_folder / "store", files["trip-model"], user)
    reason = _refused(r, open_folder / "store", 3, "access_denied")
    _one_command_failed_line(r)
    _says(reason, "the file's mode", f"source {CSV_SOURCE[0]}: file {path} cannot be read: ", "Permission denied")


def test_a_source_file_with_another_read_error_is_input_unreadable(tmp_path, monkeypatch):
    files = _files(tmp_path)
    settings, srcs, base = _region(files)
    assert sources.verify(settings, srcs, base)  # every file is there, with the pinned hash
    # None of the ticket's inputs reaches this branch: a folder is stopped before the hash, as a missing input.
    # So the hash is replaced by one that fails as an I/O error does. The first source hashed is the `.csv` one.
    monkeypatch.setattr(sources, "sha256_file", _io_error)
    with pytest.raises(InputUnreadable) as e:
        sources.verify(settings, srcs, base)
    assert e.value.exit_code == 3
    assert e.value.error_class == "input_unreadable"
    _says(e.value, "the read error", f"source {CSV_SOURCE[0]}: file {_source_file(files)} cannot be read: ",
          os.strerror(errno.EIO))


def test_a_polygons_file_that_cannot_be_read_is_access_denied(open_folder):
    files = _files(open_folder)
    path = _polygons_file(files)
    settings = config.load_settings(files["settings"])
    neighbour = _close(path)

    def read():
        hashed = sources.sha256_file(neighbour)  # the same reader enters the folder and reads a file in it
        with pytest.raises(InputAccessDenied) as e:
            _load_polygons(files, settings)
        return hashed, e.value

    hashed, exc = _without_root(read)
    assert hashed == settings.polygons.sha256  # the copy is the pinned file: only the mode differs
    assert exc.exit_code == 3
    assert exc.error_class == "access_denied"
    _says(exc, "the file's mode", f"polygons file {path} cannot be read: ", "Permission denied")


def test_a_build_with_a_polygons_file_that_cannot_be_read_exits_3(open_folder):
    files = _files(open_folder)
    path = _polygons_file(files)
    user = _build_user()
    _read_by(user, _close(path))
    r = _build(files["settings"], open_folder / "store", files["trip-model"], user)
    reason = _refused(r, open_folder / "store", 3, "access_denied")
    _one_command_failed_line(r)
    _says(reason, "the file's mode", f"polygons file {path} cannot be read: ", "Permission denied")


def test_a_polygons_file_with_another_read_error_is_input_unreadable(tmp_path, monkeypatch):
    files = _files(tmp_path)
    settings = config.load_settings(files["settings"])
    assert _load_polygons(files, settings)[0]  # the file is there, with the pinned hash
    # As for a source file: no input of the ticket reaches this branch, so the hash is replaced by one that fails.
    monkeypatch.setattr(polygons, "sha256_file", _io_error)
    with pytest.raises(InputUnreadable) as e:
        _load_polygons(files, settings)
    assert e.value.exit_code == 3
    assert e.value.error_class == "input_unreadable"
    _says(e.value, "the read error", f"polygons file {_polygons_file(files)} cannot be read: ", os.strerror(errno.EIO))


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

    assert _without_root(read) == hashlib.sha256(content).hexdigest()
