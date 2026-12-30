"""M5a fix (ticket #65): the settings, sources and trip-model files `simkit pop` cannot read as YAML.

One loader serves the three files, so each case runs on all three: a file that is not UTF-8, a folder, a file the
reader may not open, a repeated key and an alias that refers to itself. Every one is a refusal with an exit code of
its own (design §13), never a traceback, and a refused build writes nothing under its output folder.
"""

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
from simkit.pop import config

KV = Path(__file__).resolve().parents[4] / "scenarios" / "population"
needs_scenarios = pytest.mark.skipif(not KV.is_dir(), reason="scenarios/ is not in this checkout (inside the image)")
LOADERS = {"settings": (config.load_settings, "settings file"), "sources": (config.load_sources, "sources file"),
           "trip-model": (config.load_trip_model, "trip model")}
KINDS = list(LOADERS)
NOBODY = 65534  # an ordinary user: root gives its rights up to it, so that a file's mode counts
NOT_UTF8 = b"# caf\xe9\n"  # Latin-1 for "café": 0xE9 followed by a line end is not UTF-8
ALIAS = "note: &a [*a]\n"  # one list that holds itself, nothing larger
AGAIN = {"settings": ("seed", "7"), "sources": ("note", "again"), "trip-model": ("return_home", "true")}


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
