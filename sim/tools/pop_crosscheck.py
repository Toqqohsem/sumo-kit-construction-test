"""Cross-check one built population version against Nemotron-Personas-Malaysia (M5a requirements R7, D16-D23;
design §15). Report only: it prints both sides of two figures, the job mix and employment by age, sets no
threshold and gives no verdict. It is no step of `simkit pop build`, imports nothing from simkit and writes
nothing into a bundle. It runs from local files, with the image's Python on the mounted repository.

python sim/tools/pop_crosscheck.py values --config FILE --dataset DIR --out DIR
    hashes first; then list the values of the dataset's six columns -> crosscheck-values.json (task 17; read by task 18)
python sim/tools/pop_crosscheck.py check-maps --config FILE --settings FILE --values FILE
    needs no file of the dataset: do the committed name maps cover a committed listing? (task 18)
python sim/tools/pop_crosscheck.py compare --config FILE --dataset DIR --bundle DIR --out DIR
    hashes first; the name maps; the two figures on both sides -> crosscheck.json, crosscheck.md (task 19)

--config is the tool's settings file (sim/tools/pop_crosscheck.yaml): the dataset's identity and pins, and the
name maps. --dataset holds the three files under their pinned paths, outside the repository (D23). --bundle is a
built version's folder, which the tool only reads. --settings is the region's settings. --out is a folder that is
absent or empty and lies neither inside the bundle nor inside the dataset's folder; the tool never overwrites.

Of the dataset it reads six columns by name and no other (R7.3), after all three files have passed their size and
SHA-256 pins (R7.2). Of a Parquet footer it takes the six columns' names and types; it prints and keeps nothing else.

What is read of a file of the dataset: every byte for the hashes (R7.2). Then, for the Parquet read, the read
requests that reach the raw file were measured to be the last 8 bytes, the footer, and the six columns' pages: with
pyarrow 26.0.1, on three invented layouts of one row group each. It is not shown for several row groups, for a footer
longer than 64 KiB, or for the dataset's real files, and it says nothing of what the operating system reads ahead or
holds in its cache (`read_dataset_file` names the tests). Three precautions make it so, each after a measurement in
test_pop_crosscheck.py: the tool reads the last 8 bytes and the footer itself and gives pyarrow the parsed footer,
because pyarrow's own open asks for the file's last 64 KiB in one read; it opens with `pre_buffer=False`, because
pyarrow's default row read joins nearby byte ranges; and it opens the file unbuffered, because Python's buffered
reader asks the raw file for a whole buffer when a shorter read is not already in its buffer.

Exit codes (D22): 0 the step did its work, whatever the two sides show; 1 a bug of the tool itself; 2 invalid input;
3 a missing file; 6 the listing or the report could not be written (what was written is removed).
"""

import argparse
import hashlib
import json
import re
import sys
from collections import Counter
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path, PurePosixPath

import pyarrow as pa
import pyarrow.parquet as pq
import yaml

DATASET_COLUMNS = ("sex", "age", "state", "district", "occupation", "labour_status")  # R7.3: these six, no other
PERSONS_COLUMNS = ("district", "sex", "age_band", "labour_status", "job")  # design §15, "Our side"
JOB_GROUPS = ("agriculture", "clerical", "craft", "elementary", "managers", "operators", "professionals",
              "service_sales", "technicians")  # wages_occupation's values without `overall` (kiro-runs/42)
AGE_BANDS = ("20-24", "25-29", "30-34", "35-39", "40-44", "45-49", "50-54", "55-59", "60-64")  # D17
ALL_AGE_BANDS = ("0-4", "5-9", "10-14", "15-19", *AGE_BANDS, "65-69", "70-74", "75-79", "80-84", "85+")  # design §6
LABOUR_STATUSES = ("employed", "unemployed", "outside", "not_working_age")  # design §6
SEXES = ("female", "male")
SEX_LINES = ("both", *SEXES)  # D18
LEFT_OUT_GROUPS = ("armed_forces", "no_group")  # D19, D20
OUTSIDE = "outside"
EMPLOYED = "employed"
ALL_BANDS = "20-64"  # the total line of employment by age (D17)
AGE_FIRST = 20  # R7.6: the rows that count are aged 20 ...
AGE_LAST = 64  # ... to 64: THE age band's upper bound
UNDER_20 = "under_20"
OVER_64 = "over_64"

MAPS = ("sex", "places", "labour_status", "occupation")
MAP_TARGETS = {"sex": SEXES, "labour_status": (EMPLOYED, "not_employed"),
               "occupation": (*JOB_GROUPS, *LEFT_OUT_GROUPS)}  # the targets of `places` come from the region
IDENTITY = ("name", "version", "by", "licence", "url", "commit")
FILE_KEYS = ("path", "bytes", "sha256")
VALUE_LISTS = ("sex", "places", "labour_status", "occupation", "labour_status_occupation")
VALUES_NAME = "crosscheck-values.json"
REPORT_JSON = "crosscheck.json"
REPORT_MD = "crosscheck.md"
HASH_BLOCK = 1 << 20  # bytes hashed at a time: the real files are about 100 MB each

# design §15, "The report": the fixed text, sentence for sentence. Words in angle brackets come from `dataset`.
SENTENCES = (
    "This report compares one population version of this project with the dataset <name> on two figures: "
    "the job mix, and employment by age.",
    "The dataset: <name>, version <version>, by <by>, licence <licence>. Source: <url>, commit <commit>.",
    "The dataset is derived from DOSM statistics: this project's ticket #76 describes it as built from DOSM "
    "statistics by a proprietary model.",
    "Agreement with the dataset is not independent proof that this population is right.",
    "A difference is a reason to look at DOSM's own table, not a fault in this population.",
    "The figures on the dataset's side are this project's counts from six of its columns (sex, age, state, "
    "district, occupation, labour_status). No other column of the dataset was read.",
    "This report sets no threshold and gives no verdict. No figure in it may enter M5a's settings, sources or "
    "trip model.",
)
CREDIT = 1  # sentence 2 is the credit (D21); the listing of `values` carries it too

_NO_ENTRY = object()


class Stop(Exception):
    """A failure that ends the run: `code` is the exit code (D22), `message` the one message, without its prefix."""

    def __init__(self, code: int, message: str):
        super().__init__(message)
        self.code = code
        self.message = message


class _Parser(argparse.ArgumentParser):
    def error(self, message):  # argparse would print its usage and exit: one message and exit 2 instead
        raise Stop(2, message)


# ---------------------------------------------------------------------------------------------------- small parts

def share_percent(count: int, of: int) -> str | None:
    """THE one function that prints a share, for both sides (D21): a percentage with one decimal, computed in
    Decimal and rounded half up. With a denominator of 0 there is no share."""
    if of == 0:
        return None
    return str((Decimal(count) * 100 / Decimal(of)).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))


def age_band(age: int) -> str:
    """The band of a whole-number age: 20 to 24 is `20-24`, and so on in steps of five to 60 to 64. Under 20 and
    over 64 are left out (and counted by the caller)."""
    if age < AGE_FIRST:
        return UNDER_20
    if age > AGE_LAST:
        return OVER_64
    return AGE_BANDS[(age - AGE_FIRST) // 5]


def map_lookup(entries: dict, value):
    """THE map lookup (D20): exact comparison, and nothing else. No strip, no case folding, no Unicode
    normalisation between a value read from a file and the map. Gives the target, or `_NO_ENTRY`."""
    return entries.get(value, _NO_ENTRY)


def _j(value) -> str:
    """A value as it is printed: JSON, so a null shows as null and a blank at a value's end shows in the quotes."""
    return json.dumps(value, ensure_ascii=False, default=str)


def _value_text(name: str, value) -> str:
    if name == "places":
        return f"state={_j(value[0])}, district={_j(value[1])}"
    return _j(value)


def _order(value):
    """Sorting: a null first, then by the text's code points."""
    return (value is not None, "" if value is None else str(value))


def _pair_order(pair):
    return (_order(pair[0]), _order(pair[1]))


def _listed(first: str, things: list[str]) -> str:
    """One message that names several things: a first line, then one line for each, indented two spaces."""
    return first + "".join(f"\n  {thing}" for thing in things)


def _json_bytes(obj) -> bytes:
    """JSON as sim/simkit/pop/bundle.py writes it (design §9): sorted keys, an indent of 2, a final newline."""
    return (json.dumps(obj, sort_keys=True, indent=2, ensure_ascii=False, allow_nan=False) + "\n").encode("utf-8")


def _say(stream, text: str) -> None:
    try:
        print(text, file=stream)
    except UnicodeEncodeError:  # a stream that cannot print a value's letters
        print(text.encode("ascii", "backslashreplace").decode("ascii"), file=stream)


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while block := f.read(HASH_BLOCK):
            h.update(block)
    return h.hexdigest()


def _open_binary(path):
    """A file of the dataset, opened for the Parquet read: `read_dataset_file` calls it, once per file, and nothing
    else does. It opens unbuffered, so what it gives is the raw file (Python's `io.FileIO`) with no reader of
    Python's above it, and a read asked of it is the request that reaches the raw file. Python's buffered reader
    would ask the raw file for a whole buffer when a shorter read is not already in its buffer (measured:
    `read_dataset_file` names the test). A test puts a recording file object in its place."""
    return open(path, "rb", buffering=0)


def _read_bytes(path: Path, label: str) -> bytes:
    """A small file's bytes. A path that is absent, or is not a file, is a missing file (exit 3)."""
    if not path.is_file():
        raise Stop(3, f"file not found: {label}")
    try:
        with open(path, "rb") as f:
            return f.read()
    except OSError as exc:
        raise Stop(3, f"file cannot be read: {label} ({type(exc).__name__})") from None


def _load_yaml(path_text: str, data: bytes | None = None):
    data = _read_bytes(Path(path_text), path_text) if data is None else data
    try:
        return yaml.safe_load(data.decode("utf-8"))
    except (UnicodeDecodeError, yaml.YAMLError, RecursionError) as exc:
        raise Stop(2, f"{path_text}: not YAML ({type(exc).__name__})") from None


def _load_json(path_text: str, data: bytes):
    try:
        return json.loads(data.decode("utf-8"))
    except (UnicodeDecodeError, ValueError, RecursionError) as exc:
        raise Stop(2, f"{path_text}: not JSON ({type(exc).__name__})") from None


def _write_bytes(path: Path, data: bytes) -> None:
    """THE one function that writes a file. Mode "xb": it never overwrites."""
    with open(path, "xb") as f:
        f.write(data)


# ------------------------------------------------------------------------------------- the tool's settings file

class Config:
    """The settings file, checked: `dataset` (the pins), each map's entries in the file's order, and each map as a
    function from a value (for `places`: the pair of state and district) to one target."""

    def __init__(self, label: str, dataset: dict, entries: dict[str, list[dict]]):
        self.label = label
        self.dataset = dataset
        self.entries = entries
        self.lookup = {name: {_entry_key(name, e): e["to"] for e in entries[name]} for name in MAPS}

    def sentences(self) -> list[str]:
        return [re.sub("<(" + "|".join(IDENTITY) + ")>", lambda m: self.dataset[m.group(1)], s) for s in SENTENCES]


def _entry_key(name: str, entry: dict):
    return (entry["state"], entry["district"]) if name == "places" else entry["value"]


def _entry_keys(name: str) -> tuple[str, ...]:
    return ("state", "district", "to") if name == "places" else ("value", "to")


def _only_keys(label: str, where: str, mapping, allowed: tuple[str, ...]) -> None:
    if not isinstance(mapping, dict):
        raise Stop(2, f"{label}: {where} is not a mapping")
    unknown = [_j(key) for key in mapping if key not in allowed]
    if unknown:
        raise Stop(2, f"{label}: {where} takes only the keys {', '.join(allowed)}, and has {', '.join(unknown)}")


def load_config(path_text: str) -> Config:
    """The settings file (design §15, "Settings"; contract C7 U2, U3): its shape, every pin, then each map's
    entries, repeated entries, and the targets that are constants of this tool. Exit 3 when it is missing, 2
    otherwise. The targets of `places` need the region's district names: `check_places`."""
    label = path_text
    data = _load_yaml(path_text)
    _only_keys(label, "the top level", data, ("dataset", "maps"))
    for key in ("dataset", "maps"):
        if data.get(key) is None:
            raise Stop(2, f"{label}: the top level lacks {key}")
    dataset, maps = data["dataset"], data["maps"]
    _only_keys(label, "dataset", dataset, (*IDENTITY, "files"))
    files = dataset.get("files")
    if files is not None:
        if not isinstance(files, list) or len(files) != 3:
            raise Stop(2, f"{label}: dataset.files is not a list of exactly three files")
        for i, item in enumerate(files):
            _only_keys(label, f"dataset.files[{i}]", item, FILE_KEYS)

    # a pin that is null or missing is refused, as design §4 refuses a null hash
    missing = [f"dataset.{key}" for key in IDENTITY if dataset.get(key) is None]
    if files is None:
        missing.append("dataset.files")
    else:
        missing += [f"dataset.files[{i}].{key}" for i, item in enumerate(files) for key in FILE_KEYS
                    if item.get(key) is None]
    if missing:
        raise Stop(2, _listed(f"{label}: a pin is null or missing:", missing))

    for key in IDENTITY:
        if not isinstance(dataset[key], str) or not dataset[key]:
            raise Stop(2, f"{label}: dataset.{key} is not a text (write it in quotes): {_j(dataset[key])}")
    for i, item in enumerate(files):
        path, size, sha = item["path"], item["bytes"], item["sha256"]
        posix = PurePosixPath(path) if isinstance(path, str) else None
        if (posix is None or not path or "\\" in path or posix.is_absolute() or ".." in posix.parts
                or posix.as_posix() != path or path == "."):
            raise Stop(2, f"{label}: dataset.files[{i}].path is not a relative POSIX path with no `..` part: "
                          f"{_j(path)}")
        if type(size) is not int or size < 0:
            raise Stop(2, f"{label}: dataset.files[{i}].bytes is not a whole number: {_j(size)}")
        if not isinstance(sha, str) or re.fullmatch(r"[0-9a-f]{64}", sha, re.ASCII) is None:
            raise Stop(2, f"{label}: dataset.files[{i}].sha256 is not 64 lower-case hex digits: {_j(sha)}")

    _only_keys(label, "maps", maps, MAPS)
    for name in MAPS:
        if not isinstance(maps.get(name), list):
            raise Stop(2, f"{label}: maps.{name} is not a list of entries")

    malformed = []
    for name in MAPS:
        keys = _entry_keys(name)
        for i, entry in enumerate(maps[name]):
            if not isinstance(entry, dict) or sorted(entry, key=str) != sorted(keys):
                malformed.append(f"maps.{name}[{i}]: not a mapping with exactly the keys {', '.join(keys)}")
            elif any(entry[key] is not None and not isinstance(entry[key], str) for key in keys[:-1]):
                malformed.append(f"maps.{name}[{i}]: a value that is neither text nor null (write it in quotes)")
            elif not isinstance(entry["to"], str):
                malformed.append(f"maps.{name}[{i}]: `to` is not text")
    if malformed:
        raise Stop(2, _listed(f"{label}: a map entry is not in its form:", malformed))

    repeated = []  # reading (a): two entries of one map with the same value, whatever their targets
    for name in MAPS:
        seen = Counter(_entry_key(name, entry) for entry in maps[name])
        repeated += [f"maps.{name}: {_value_text(name, key)}" for key, times in seen.items() if times > 1]
    if repeated:
        raise Stop(2, _listed(f"{label}: a repeated entry:", repeated))

    unknown = [f"maps.{name}: {_value_text(name, entry['value'])} to {_j(entry['to'])}"
               for name in MAPS if name != "places" for entry in maps[name] if entry["to"] not in MAP_TARGETS[name]]
    if unknown:
        raise Stop(2, _listed(f"{label}: a target the map does not have:", unknown))
    return Config(label, dataset, {name: list(maps[name]) for name in MAPS})


def district_names(label: str, data) -> list[str]:
    """Our district names: the `name` of each district in a region's settings (design §3), and nothing else."""
    districts = data.get("districts") if isinstance(data, dict) else None
    if (not isinstance(districts, list) or not districts
            or any(not isinstance(d, dict) or not isinstance(d.get("name"), str) or not d["name"]
                   for d in districts)):
        raise Stop(2, f"{label}: gives no district names (districts: a list of mappings, each with a text name)")
    return list(dict.fromkeys(d["name"] for d in districts))


def check_places(config: Config, districts: list[str]) -> None:
    """`places` against our district names: every target is one of them or `outside`, and each of our districts
    is the target of at least one pair (design §15, "The name maps")."""
    unknown = [f"maps.places: {_value_text('places', _entry_key('places', entry))} to {_j(entry['to'])}"
               for entry in config.entries["places"] if entry["to"] != OUTSIDE and entry["to"] not in districts]
    if unknown:
        raise Stop(2, _listed(f"{config.label}: a target the map does not have:", unknown))
    targets = {entry["to"] for entry in config.entries["places"]}
    bare = [_j(name) for name in districts if name not in targets]
    if bare:
        raise Stop(2, _listed(f"{config.label}: a district of ours that no pair of maps.places maps to:", bare))


# ------------------------------------------------------------------------------------------------- hashes first

def check_dataset_files(config: Config, dataset_text: str) -> list[tuple[str, Path]]:
    """HASHES FIRST (R7.2). For each of the three files, in the settings' order: it exists (exit 3), its size
    equals the pin (exit 2), its SHA-256 equals the pin (exit 2). Nothing here opens a Parquet reader, and
    `read_dataset` takes only what this returns: each file's pinned name and its path."""
    verified = []
    for pin in config.dataset["files"]:
        name = pin["path"]
        path = Path(dataset_text).joinpath(*PurePosixPath(name).parts)
        if not path.is_file():
            raise Stop(3, f"file of the dataset not found: {name} (--dataset {dataset_text})")
        try:
            size = path.stat().st_size
            if size != pin["bytes"]:
                raise Stop(2, f"size differs from the pin: {name}: the file has {size} bytes, the pin "
                              f"{pin['bytes']} bytes; it is not the pinned dataset")
            sha = _sha256_file(path)
        except OSError as exc:
            raise Stop(3, f"file of the dataset cannot be read: {name} ({type(exc).__name__})") from None
        if sha != pin["sha256"]:
            raise Stop(2, f"SHA-256 differs from the pin: {name}: the file has {sha}, the pin {pin['sha256']}; "
                          f"it is not the pinned dataset")
        verified.append((name, path))
    return verified


# -------------------------------------------------------------------------------------------------------- --out

def check_out(out_text: str, inside: list[tuple[str, str]]) -> None:
    """--out (design §15; reading (g)): absent or an empty folder, and neither inside the bundle nor inside the
    dataset's folder, judged on resolved paths. Nothing is created here."""
    out = Path(out_text)
    try:
        resolved = out.resolve()
        for folder_text, words in inside:
            folder = Path(folder_text).resolve()
            if resolved == folder or folder in resolved.parents:
                raise Stop(2, f"--out {out_text}: lies inside {words} ({folder_text})")
        if out.exists() or out.is_symlink():
            if not resolved.is_dir():
                raise Stop(2, f"--out {out_text}: exists and is not a folder")
            if any(resolved.iterdir()):  # THE --out emptiness check
                raise Stop(2, f"--out {out_text}: is not empty; the tool never overwrites, name another folder")
    except (OSError, RuntimeError) as exc:
        raise Stop(2, f"--out {out_text}: cannot be examined ({type(exc).__name__})") from None


def write_out(out_text: str, files: list[tuple[str, bytes]]) -> None:
    """Create --out, with its parents, and write every file, or leave nothing (exit 6): after a failure the files
    this run wrote are removed, and the folders it created."""
    out = Path(out_text)
    made: list[Path] = []
    written: list[Path] = []
    doing = f"create the folder {out_text}"
    try:
        for folder in reversed([p for p in (out, *out.parents) if not p.exists()]):
            folder.mkdir()
            made.append(folder)
        for name, data in files:
            doing = f"write {name} into {out_text}"
            try:
                _write_bytes(out / name, data)
            except FileExistsError:
                raise  # not this run's file: it stays
            except Exception:
                written.append(out / name)  # what a failed write left of it goes too
                raise
            written.append(out / name)
    except Exception as exc:
        for leftover in (*reversed(written), *reversed(made)):
            try:
                if leftover in made:
                    leftover.rmdir()
                else:
                    leftover.unlink()
            except OSError:
                pass
        raise Stop(6, f"could not {doing} ({type(exc).__name__}); what this run wrote is removed") from None


# ------------------------------------------------------------------------------------------- reading the dataset

def _is_text(arrow_type) -> bool:
    """Reading (f): Arrow's UTF-8 text types, plain or as a dictionary's values. Everything else is not text."""
    if pa.types.is_dictionary(arrow_type):
        arrow_type = arrow_type.value_type
    return pa.types.is_string(arrow_type) or pa.types.is_large_string(arrow_type)


def read_dataset_file(path, name: str | None = None) -> tuple[pa.Table, dict[str, str]]:
    """THE one function that reads rows of a file of the dataset (R7.3; design §15, "Six columns, by name").

    Gives a table with exactly the six columns, in the constant's order, on a schema without metadata, and the six
    types as the file gives them, as text. Of the footer it takes the six names and types and nothing else: the
    table is rebuilt on a clean schema, whatever pyarrow carried over. A message names the file (`name`: its pinned
    path) and an exception's class, never pyarrow's own text, which could quote the footer.

    What is read of a file of the dataset: every byte for the hashes, before this function (R7.2). Then, here, for
    the Parquet read, the read requests that reach the raw file were measured to be eight: the last 8 bytes, exactly
    the footer, and the page span of each of the six columns (R7.3). The raw file is Python's `io.FileIO`:
    `_open_binary` opens unbuffered, so no reader of Python's stands between.
    `test_the_requests_that_reach_the_raw_file_the_tools_real_open_gives_are_the_eight_each_for_the_bytes_it_got`
    records them through a recorder around the file the real `_open_binary` gives; each gets the bytes it asks for.
    It records calls on the raw file object and does not observe the operating system; that a raw file passes one
    read on as one system call is Python's rule for `FileIO.read`.
    - Measured with: pyarrow 26.0.1, on three invented layouts of one row group each.
    - Not shown: a file of several row groups; a footer longer than 64 KiB; the dataset's real files; and what the
      operating system reads ahead, or still holds in its cache after the hashes, which read every byte. The tool
      neither asks about that nor steers it.

    The tool opens the file itself, unbuffered (`_open_binary`), reads the last 8 bytes (the footer's length and the
    magic `PAR1`) and then exactly the footer's bytes, has pyarrow parse them held in memory, and gives pyarrow the
    file with that parsed footer and `pre_buffer=False`. Why:
    - pyarrow's own open asks for the file's last 64 KiB in one read, the footer and whatever lies before it, and
      for all of a shorter file
      (`test_measured_an_open_asks_for_the_files_last_64_kib_in_one_read_most_of_them_before_the_footer`,
      `test_measured_opening_a_file_shorter_than_64_kib_asks_for_all_of_it_the_marker_pages_too_undecoded`);
    - pyarrow's default row read joins nearby byte ranges and would load, undecoded, a small other column that lies
      between two of the six
      (`test_measured_a_read_of_the_six_also_asks_for_a_small_other_column_that_lies_between_two_of_them`);
    - Python's buffered reader, which `open(path, "rb")` gives, asks the raw file for a whole buffer when a shorter
      read is not already in its buffer: with a buffer of 4,096 bytes on an invented file of 3,504 bytes, the read
      of the first of the six took in every byte of two other columns' pages
      (`test_measured_beneath_pythons_buffered_reader_a_raw_request_takes_in_every_byte_of_the_marker_columns_pages`).
    What the tool and pyarrow ask of the file object is checked in
    `test_the_tools_own_reads_are_the_last_8_bytes_the_footer_and_the_six_columns_pages` (all in
    test_pop_crosscheck.py). On the file object the tool itself calls only `seek`, `read` and `close`."""
    label = str(path) if name is None else name
    try:
        file = _open_binary(path)
    except OSError as exc:
        raise Stop(3, f"file of the dataset cannot be read: {label} ({type(exc).__name__})") from None
    try:
        try:
            size = file.seek(0, 2)  # the file's size, without a read
            if size < 12:
                raise Stop(2, f"{label}: is not a Parquet file: it has {size} bytes, and a Parquet file has at "
                              f"least 12")
            file.seek(size - 8)
            last = file.read(8)  # THE FIRST READ: the last 8 bytes, the footer's length and the magic
            if len(last) < 8:
                raise Stop(3, f"file of the dataset cannot be read: {label} (short read)")
            if last[4:] == b"PARE":
                raise Stop(2, f"{label}: its footer is encrypted (its last four bytes are PARE); the cross-check "
                              f"reads no such file")
            if last[4:] != b"PAR1":  # the bytes found are never printed
                raise Stop(2, f"{label}: is not a Parquet file: its last four bytes are not PAR1")
            length = int.from_bytes(last[:4], "little")
            if length + 12 > size:
                raise Stop(2, f"{label}: is not a Parquet file: its footer's length, {length} bytes, does not fit "
                              f"in the file's {size} bytes")
            file.seek(size - 8 - length)
            footer = file.read(length)  # THE SECOND READ: asks for exactly the footer's bytes, from its first byte
            if len(footer) < length:
                raise Stop(3, f"file of the dataset cannot be read: {label} (short read)")
        except OSError as exc:
            raise Stop(3, f"file of the dataset cannot be read: {label} ({type(exc).__name__})") from None
        try:
            # the footer is parsed from the bytes held in memory; with it, and with pre_buffer=False, pyarrow was
            # measured to ask the file for no byte at open and only for the six columns' pages on read (R7.3; the
            # docstring names the tests and what they do not show)
            metadata = pq.read_metadata(pa.BufferReader(footer + last))
            # a Parquet reader opens a file of the dataset HERE, and nowhere else
            parquet = pq.ParquetFile(file, metadata=metadata, pre_buffer=False)
            schema = parquet.schema_arrow
        except Exception as exc:
            raise Stop(2, f"{label}: pyarrow cannot open it as a Parquet file ({type(exc).__name__})") from None
        found = {column: schema.get_all_field_indices(column) for column in DATASET_COLUMNS}
        missing = [column for column in DATASET_COLUMNS if not found[column]]
        if missing:
            raise Stop(2, f"{label}: lacks the columns: {', '.join(missing)}")
        twice = [column for column in DATASET_COLUMNS if len(found[column]) > 1]
        if twice:
            raise Stop(2, f"{label}: has more than one column named: {', '.join(twice)}")
        types = {column: schema.field(found[column][0]).type for column in DATASET_COLUMNS}
        wrong = [f"{column}: {types[column]} ({'not an integer column' if column == 'age' else 'not text'})"
                 for column in DATASET_COLUMNS
                 if not (pa.types.is_integer(types[column]) if column == "age" else _is_text(types[column]))]
        if wrong:
            raise Stop(2, _listed(f"{label}: a column's type is not the one the cross-check takes:", wrong))
        try:
            # THE columns= of the dataset read: the six, by name
            read = parquet.read(columns=list(DATASET_COLUMNS), use_threads=False)
            columns = [read.column(column) for column in DATASET_COLUMNS]
            clean = pa.schema([pa.field(column, read.column(column).type) for column in DATASET_COLUMNS])
            table = pa.Table.from_arrays(columns, schema=clean)  # no schema metadata, no field metadata
        except Exception as exc:
            raise Stop(2, f"{label}: pyarrow cannot read its six columns ({type(exc).__name__})") from None
        return table, {column: str(types[column]) for column in DATASET_COLUMNS}
    finally:
        file.close()


def _plain(column):
    """A dictionary-encoded column as its values, so that every chunk groups alike."""
    if pa.types.is_dictionary(column.type):
        return pa.chunked_array([chunk.dictionary_decode() for chunk in column.chunks], type=column.type.value_type)
    return column


def _count_groups(table, columns: tuple[str, ...]) -> list[tuple[tuple, int]]:
    """The distinct rows of `columns` with their row counts, a null being a value of its own. Counted in Arrow:
    memory holds the table and its groups, not one Python object for each row."""
    plain = pa.table({column: _plain(table.column(column)) for column in columns})
    counted = plain.group_by(list(columns), use_threads=False).aggregate([([], "count_all")])
    keys = [counted.column(column).to_pylist() for column in columns]
    return list(zip(zip(*keys, strict=True), counted.column("count_all").to_pylist(), strict=True))


class Dataset:
    """The three files, read: each file's rows, types and rows without an age, and the distinct rows of the six
    columns with their counts, over all three."""

    def __init__(self):
        self.files: list[dict] = []
        self.groups: Counter = Counter()  # (sex, age, state, district, occupation, labour_status) -> rows

    @property
    def rows(self) -> int:
        return sum(item["rows"] for item in self.files)

    def values(self) -> dict[str, Counter]:
        """Every distinct value with its row count, as `values` lists them and the maps must cover them."""
        values = {name: Counter() for name in VALUE_LISTS}
        for (sex, _age, state, district, occupation, status), rows in self.groups.items():
            values["sex"][sex] += rows
            values["places"][(state, district)] += rows
            values["labour_status"][status] += rows
            values["occupation"][occupation] += rows
            values["labour_status_occupation"][(status, occupation)] += rows
        return values

    def age(self) -> dict:
        """Rows without an age, and the smallest and the largest age OF THE ROWS READ, never the footer's."""
        ages = [key[1] for key in self.groups if key[1] is not None]
        return {"rows_without": sum(item["rows_without_age"] for item in self.files),
                "smallest": min(ages) if ages else None, "largest": max(ages) if ages else None}


def read_dataset(verified: list[tuple[str, Path]]) -> Dataset:
    """Read the three files. `verified` comes from `check_dataset_files`: hashes first."""
    dataset = Dataset()
    for name, path in verified:
        table, types = read_dataset_file(path, name=name)
        try:
            groups = _count_groups(table, DATASET_COLUMNS)
        except Exception as exc:
            raise Stop(2, f"{name}: pyarrow cannot count its six columns ({type(exc).__name__})") from None
        dataset.files.append({"path": name, "rows": table.num_rows, "types": types,
                              "rows_without_age": sum(rows for key, rows in groups if key[1] is None)})
        for key, rows in groups:
            dataset.groups[key] += rows
    return dataset


# ------------------------------------------------------------------------------------------------ the name maps

def cover(config: Config, values: dict[str, Counter]) -> list[dict]:
    """The name maps against the dataset's values, or a listing of them (D20; R7.7). A value that a map must cover
    and does not hold stops the run, named with its row count. Gives the entries that match no value: printed, not
    refused. `sex`, `places` and `labour_status` must cover every distinct value, a null included; `occupation`
    every distinct value of the rows whose `labour_status` maps to `employed`."""
    lacking = []
    for name in ("sex", "places", "labour_status"):
        order = _pair_order if name == "places" else _order
        lacking += [f"maps.{name}: {_value_text(name, value)} ({values[name][value]} rows)"
                    for value in sorted(values[name], key=order)
                    if map_lookup(config.lookup[name], value) is _NO_ENTRY]
    of_employed = Counter()
    for (status, occupation), rows in values["labour_status_occupation"].items():
        if map_lookup(config.lookup["labour_status"], status) == EMPLOYED:
            of_employed[occupation] += rows
    lacking += [f"maps.occupation: {_j(value)} ({of_employed[value]} rows)"
                for value in sorted(of_employed, key=_order)
                if map_lookup(config.lookup["occupation"], value) is _NO_ENTRY]
    if lacking:
        raise Stop(2, _listed(f"{config.label}: a value that a map must cover has no entry:", lacking))
    # an entry matches when at least one row (one listed value) has its value in the map's column (contract C5)
    return [{"map": name, **entry} for name in MAPS for entry in config.entries[name]
            if _entry_key(name, entry) not in values[name]]


def _unmatched_text(item: dict) -> str:
    entry = {key: value for key, value in item.items() if key != "map"}
    return f"maps.{item['map']}: {json.dumps(entry, ensure_ascii=False, sort_keys=True)}"


# --------------------------------------------------------------------------------------------- the two figures

class Figures:
    """The counts of the two figures for one side (design §15, "The two figures"). Both sides go through this
    counting and through `share_percent`; only the reading differs, and the mapping to the common names."""

    def __init__(self, districts: list[str]):
        self.aged = dict.fromkeys(districts, 0)  # the rows that count, in each of our districts
        self.band_count = {line: dict.fromkeys(AGE_BANDS, 0) for line in SEX_LINES}
        self.band_of = {line: dict.fromkeys(AGE_BANDS, 0) for line in SEX_LINES}
        self.job_count = {line: dict.fromkeys(JOB_GROUPS, 0) for line in SEX_LINES}
        self.job_of = dict.fromkeys(SEX_LINES, 0)
        self.left_out = {line: dict.fromkeys(LEFT_OUT_GROUPS, 0) for line in SEX_LINES}

    def add(self, district: str, sex: str, band: str, employed: bool, group: str | None, rows: int) -> None:
        """Rows that count for both figures (R7.6): in one of our districts, aged 20 to 64. `group` is one of the
        nine job groups, or `armed_forces` or `no_group` (the dataset's side only), and is read only when
        `employed`."""
        self.aged[district] += rows
        for line in ("both", sex):
            self.band_of[line][band] += rows  # employment by age, denominator: whatever the labour status
            if not employed:
                continue
            self.band_count[line][band] += rows
            if group in JOB_GROUPS:
                self.job_count[line][group] += rows
                self.job_of[line] += rows  # THE job mix's denominator: the employed rows in one of the nine groups
            else:
                self.left_out[line][group] += rows  # D19, D20: left out of the job mix, and counted

    def job_mix(self, line: str, group: str) -> dict:
        return _share(self.job_count[line][group], self.job_of[line])

    def employment(self, line: str, band: str) -> dict:
        if band == ALL_BANDS:
            return _share(sum(self.band_count[line].values()), sum(self.band_of[line].values()))
        return _share(self.band_count[line][band], self.band_of[line][band])


def _share(count: int, of: int) -> dict:
    return {"count": count, "of": of, "share_percent": share_percent(count, of)}


def count_dataset(dataset: Dataset, config: Config, districts: list[str]) -> tuple[Figures, dict]:
    """The dataset's side. A row is placed first by its pair (outside our districts: left out and counted), then
    by its age (under 20, over 64: left out and counted), so the three counts and the rows that count add up to
    the total (contract C9). `cover` has run: every lookup here finds its entry."""
    figures = Figures(districts)
    left_out = {"outside_our_districts": 0, UNDER_20: 0, OVER_64: 0}
    for (sex, age, state, district, occupation, status), rows in dataset.groups.items():
        place = map_lookup(config.lookup["places"], (state, district))
        if place == OUTSIDE:
            left_out["outside_our_districts"] += rows
            continue
        band = age_band(age)
        if band in (UNDER_20, OVER_64):
            left_out[band] += rows
            continue
        employed = map_lookup(config.lookup["labour_status"], status) == EMPLOYED
        group = map_lookup(config.lookup["occupation"], occupation) if employed else None
        figures.add(place, map_lookup(config.lookup["sex"], sex), band, employed, group, rows)
    return figures, left_out


# ------------------------------------------------------------------------------------------------------ our side

def read_bundle(bundle_text: str) -> tuple[dict, str, list[str], Path, str]:
    """The bundle's three files, opened only for reading (design §15, "Our side"): the manifest with its own
    SHA-256, the district names of `inputs/settings.yaml`, and the path of `persons.parquet`, after both files have
    matched the SHA-256 the manifest records for them."""
    bundle = Path(bundle_text)
    manifest_label = str(bundle / "manifest.json")
    manifest_bytes = _read_bytes(bundle / "manifest.json", manifest_label)
    manifest = _load_json(manifest_label, manifest_bytes)
    recorded = manifest.get("sha256") if isinstance(manifest, dict) else None
    recorded = recorded if isinstance(recorded, dict) else {}
    lacks = [] if isinstance(manifest, dict) else ["a mapping at the top level"]
    if isinstance(manifest, dict):
        lacks += [key for key in ("region", "version") if not isinstance(manifest.get(key), str) or not manifest[key]]
        fraction = manifest.get("sample_fraction")
        if not (isinstance(fraction, str) and fraction):  # a non-empty text, as simkit's bundle.py writes it
            lacks.append("sample_fraction")
        lacks += [f"sha256[{_j(name)}]" for name in ("persons.parquet", "inputs/settings.yaml")
                  if not isinstance(recorded.get(name), str)]
    if lacks:
        raise Stop(2, f"{manifest_label}: lacks {', '.join(lacks)}")

    persons = bundle / "persons.parquet"
    settings_label = str(bundle / "inputs" / "settings.yaml")
    if not persons.is_file():
        raise Stop(3, f"file not found: {persons}")
    settings_bytes = _read_bytes(bundle / "inputs" / "settings.yaml", settings_label)
    try:
        persons_sha = _sha256_file(persons)
    except OSError as exc:
        raise Stop(3, f"file cannot be read: {persons} ({type(exc).__name__})") from None
    # THE comparison of persons.parquet (and of inputs/settings.yaml) with the manifest's SHA-256
    for label, sha, name in ((str(persons), persons_sha, "persons.parquet"),
                             (settings_label, hashlib.sha256(settings_bytes).hexdigest(), "inputs/settings.yaml")):
        if sha != recorded[name]:
            raise Stop(2, f"{label}: does not match the manifest: the file has SHA-256 {sha}, the manifest records "
                          f"{recorded[name]}; the bundle is not what the build wrote")
    districts = district_names(settings_label, _load_yaml(settings_label, settings_bytes))
    return manifest, hashlib.sha256(manifest_bytes).hexdigest(), districts, persons, str(persons)


def read_persons(path: Path, label: str) -> Counter:
    """`persons.parquet`: its five columns by name, one row group at a time (the build writes one for each
    district), so memory holds one district. Gives the distinct rows of the five columns with their counts."""
    groups: Counter = Counter()
    try:
        parquet = pq.ParquetFile(path)
        names = set(parquet.schema_arrow.names)
    except Exception as exc:
        raise Stop(2, f"{label}: pyarrow cannot open it as a Parquet file ({type(exc).__name__})") from None
    missing = [column for column in PERSONS_COLUMNS if column not in names]
    if missing:
        raise Stop(2, f"{label}: lacks the columns: {', '.join(missing)}")
    try:
        for i in range(parquet.num_row_groups):
            table = parquet.read_row_group(i, columns=list(PERSONS_COLUMNS))
            for key, rows in _count_groups(table, PERSONS_COLUMNS):
                groups[key] += rows
    except Exception as exc:
        raise Stop(2, f"{label}: pyarrow cannot read its five columns ({type(exc).__name__})") from None
    return groups


def count_persons(groups: Counter, districts: list[str], label: str) -> Figures:
    """Our side: what design §6's "Tables" promise is checked on the counts of the whole file, whatever the age
    band (eight checks, in design §15's order; each names what is wrong and its row count), then the rows with an
    `age_band` from 20-24 to 60-64 are counted."""
    def stop_on(words, wrong):
        found = Counter()
        for key, rows in groups.items():
            if (thing := wrong(*key)) is not None:
                found[thing] += rows
        if found:
            raise Stop(2, _listed(f"{label}: holds what design §6 does not have: {words}:",
                                  [f"{thing} ({found[thing]} rows)" for thing in sorted(found)]))

    known = set(districts)
    stop_on("a district that is not one of the settings' districts",
            lambda district, sex, band, status, job: None if district in known else f"district {_j(district)}")
    stop_on("a sex other than female and male",
            lambda district, sex, band, status, job: None if sex in SEXES else f"sex {_j(sex)}")
    stop_on("an age_band that is not one of the eighteen bands",
            lambda district, sex, band, status, job: None if band in ALL_AGE_BANDS else f"age_band {_j(band)}")
    stop_on("a labour_status that is not one of the four values",
            lambda district, sex, band, status, job:
            None if status in LABOUR_STATUSES else f"labour_status {_j(status)}")
    stop_on("a person aged 20 to 64 whose status is not_working_age",
            lambda district, sex, band, status, job:
            "not_working_age aged 20 to 64" if band in AGE_BANDS and status == "not_working_age" else None)
    stop_on("an employed person without a job",
            lambda district, sex, band, status, job:
            "employed without a job" if status == EMPLOYED and job is None else None)
    stop_on("a job on a person who is not employed",
            lambda district, sex, band, status, job:
            "job on a row that is not employed" if status != EMPLOYED and job is not None else None)
    stop_on("a job outside the nine",
            lambda district, sex, band, status, job:
            None if job is None or job in JOB_GROUPS else f"job {_j(job)}")

    figures = Figures(districts)
    for (district, sex, band, status, job), rows in groups.items():
        if band in AGE_BANDS:  # R7.6: every row of a bundle lies in the region's districts
            figures.add(district, sex, band, status == EMPLOYED, job, rows)
    return figures


# ---------------------------------------------------------------------------------------------------- the report

def build_report(config: Config, dataset: Dataset, manifest: dict, manifest_sha: str, ours: Figures,
                 theirs: Figures, left_out: dict, unmatched: list[dict]) -> dict:
    """THE keys of crosscheck.json (design §15, "The shape of crosscheck.json"). No key says pass or fail, and
    there is no difference, no threshold and no timestamp: both counts stand beside every share."""
    pins = {pin["path"]: pin for pin in config.dataset["files"]}
    return {
        "text": config.sentences(),
        "dataset": {**{key: config.dataset[key] for key in IDENTITY},
                    "files": [{**{key: pins[item["path"]][key] for key in FILE_KEYS}, "rows": item["rows"]}
                              for item in dataset.files],
                    "rows": dataset.rows},
        "population": {"region": manifest["region"], "version": manifest["version"],
                       "sample_fraction": manifest["sample_fraction"], "manifest_sha256": manifest_sha},
        "columns_read": {"dataset": list(DATASET_COLUMNS), "population": list(PERSONS_COLUMNS)},
        "rows": {"population": {"aged_20_64": dict(ours.aged)},
                 "dataset": {"aged_20_64_in_our_districts": dict(theirs.aged), "left_out": dict(left_out)}},
        "job_mix": [{"sex": line, "job": group, "population": ours.job_mix(line, group),
                     "dataset": theirs.job_mix(line, group)} for line in SEX_LINES for group in JOB_GROUPS],
        "job_mix_left_out": [{"sex": line, **theirs.left_out[line]} for line in SEX_LINES],
        "employment_by_age": [{"sex": line, "age_band": band, "population": ours.employment(line, band),
                               "dataset": theirs.employment(line, band)}
                              for line in SEX_LINES for band in (*AGE_BANDS, ALL_BANDS)],
        "map_entries_unmatched": unmatched,
    }


def _cell(value) -> str:
    return "no share" if value is None else str(value).replace("|", "\\|").replace("\n", " ")


def _table(header: tuple[str, ...], rows: list[tuple]) -> list[str]:
    lines = ["| " + " | ".join(header) + " |", "|" + " --- |" * len(header)]
    lines += ["| " + " | ".join(_cell(value) for value in row) + " |" for row in rows]
    return [*lines, ""]


def _sides(item: dict) -> tuple:
    return tuple(item[side][key] for side in ("population", "dataset") for key in ("count", "of", "share_percent"))


def render_markdown(report: dict) -> bytes:
    """crosscheck.md: the same numbers as crosscheck.json, taken from it (D21). UTF-8, LF; no column of
    differences and no word of a verdict."""
    dataset, population, rows = report["dataset"], report["population"], report["rows"]
    left_out = rows["dataset"]["left_out"]
    lines = [f"# Cross-check: {population['region']} {population['version']} against {dataset['name']}", ""]
    for sentence in report["text"]:
        lines += [sentence, ""]
    lines += ["## Our population", "",
              f"Region: {population['region']}", "",
              f"Version: {population['version']}", "",
              f"Sample fraction: {population['sample_fraction']}", "",
              f"SHA-256 of manifest.json: {population['manifest_sha256']}", ""]
    lines += _table(("District", "Rows aged 20 to 64"), list(rows["population"]["aged_20_64"].items()))
    lines += ["## The dataset", ""]
    lines += _table(("File", "Rows"), [*((item["path"], item["rows"]) for item in dataset["files"]),
                                       ("total", dataset["rows"])])
    lines += _table(("District", "Rows aged 20 to 64"), list(rows["dataset"]["aged_20_64_in_our_districts"].items()))
    lines += [f"Rows left out, outside our districts: {left_out['outside_our_districts']}", "",
              f"Rows left out, inside our districts, under 20: {left_out[UNDER_20]}", "",
              f"Rows left out, inside our districts, over 64: {left_out[OVER_64]}", ""]
    lines += ["## Job mix", ""]
    lines += _table(("Sex", "Job group", "Ours: count", "Ours: of", "Ours: share %", "Dataset: count", "Dataset: of",
                     "Dataset: share %"), [(item["sex"], item["job"], *_sides(item)) for item in report["job_mix"]])
    lines += _table(("Sex", *LEFT_OUT_GROUPS), [(item["sex"], *(item[group] for group in LEFT_OUT_GROUPS))
                                                for item in report["job_mix_left_out"]])
    lines += ["## Employment by age", ""]
    lines += _table(("Sex", "Age band", "Ours: employed", "Ours: of", "Ours: share %", "Dataset: employed",
                     "Dataset: of", "Dataset: share %"),
                    [(item["sex"], item["age_band"], *_sides(item)) for item in report["employment_by_age"]])
    lines += ["## Map entries that matched no row", ""]
    for item in report["map_entries_unmatched"]:
        lines += [_unmatched_text(item), ""]
    if not report["map_entries_unmatched"]:
        lines += ["none", ""]
    return ("\n".join(lines[:-1]) + "\n").encode("utf-8")


# ----------------------------------------------------------------------------------------------------- the steps

def _listing_lists(values: dict[str, Counter]) -> dict:
    """The five lists of crosscheck-values.json, each sorted: a null first, then by the text's code points."""
    def single(name):
        return [{"value": value, "rows": values[name][value]} for value in sorted(values[name], key=_order)]

    return {
        "sex": single("sex"),
        "places": [{"state": state, "district": district, "rows": values["places"][(state, district)]}
                   for state, district in sorted(values["places"], key=_pair_order)],
        "labour_status": single("labour_status"),
        "occupation": single("occupation"),
        "labour_status_occupation": [
            {"labour_status": status, "occupation": occupation,
             "rows": values["labour_status_occupation"][(status, occupation)]}
            for status, occupation in sorted(values["labour_status_occupation"], key=_pair_order)],
    }


def step_values(args) -> int:
    """`values`: hashes first; then what the maps and the design need to see of the six columns (task 17)."""
    config = load_config(args.config)
    verified = check_dataset_files(config, args.dataset)  # hashes first: all three, before a reader opens any
    check_out(args.out, [(args.dataset, "the dataset's folder")])
    dataset = read_dataset(verified)
    listing = {
        "age": dataset.age(),
        "credit": config.sentences()[CREDIT],
        "dataset": config.dataset,  # the pins and nothing else: `check-maps` compares them
        "files": [{"path": item["path"], "rows": item["rows"], "types": item["types"]} for item in dataset.files],
        "rows": dataset.rows,
        "values": _listing_lists(dataset.values()),
    }
    write_out(args.out, [(VALUES_NAME, _json_bytes(listing))])
    _say(sys.stdout, f"pop_crosscheck values: wrote {VALUES_NAME} ({dataset.rows} rows in {len(dataset.files)} files)")
    return 0


def _pins(block: dict) -> dict:
    """Every pin of a `dataset` block by its dotted key (reading (b)): the identity, and each file's path, size
    and SHA-256, the three files in order."""
    pins = {f"dataset.{key}": block.get(key) for key in IDENTITY}
    files = block.get("files") if isinstance(block.get("files"), list) else []
    for i in range(max(len(files), 3)):
        item = files[i] if i < len(files) and isinstance(files[i], dict) else {}
        pins.update({f"dataset.files[{i}].{key}": item.get(key) for key in FILE_KEYS})
    return pins


def load_listing(path_text: str, config: Config) -> dict[str, Counter]:
    """A committed listing (crosscheck-values.json), for `check-maps`: its five lists, after its pins have
    equalled the settings file's."""
    listing = _load_json(path_text, _read_bytes(Path(path_text), path_text))
    lists = listing.get("values") if isinstance(listing, dict) else None
    if not isinstance(listing, dict) or not isinstance(listing.get("dataset"), dict) or not isinstance(lists, dict):
        raise Stop(2, f"{path_text}: is not a listing of `values`: it lacks dataset or values")
    keys = {name: ("value",) for name in VALUE_LISTS} | {"places": ("state", "district"),
                                                        "labour_status_occupation": ("labour_status", "occupation")}
    values = {name: Counter() for name in VALUE_LISTS}
    for name in VALUE_LISTS:
        items = lists.get(name)
        if not isinstance(items, list):
            raise Stop(2, f"{path_text}: is not a listing of `values`: it lacks the list values.{name}")
        for i, item in enumerate(items):
            if (not isinstance(item, dict) or type(item.get("rows")) is not int
                    or any(part not in item or not (item[part] is None or isinstance(item[part], str))
                           for part in keys[name])):
                raise Stop(2, f"{path_text}: values.{name}[{i}] is not in the listing's form "
                              f"({', '.join(keys[name])}, rows)")
            value = tuple(item[part] for part in keys[name])
            values[name][value if len(value) > 1 else value[0]] += item["rows"]
    theirs, ours = _pins(listing["dataset"]), _pins(config.dataset)
    differ = [f"{pin}: the listing has {_j(theirs.get(pin))}, the settings file {_j(ours.get(pin))}"
              for pin in dict.fromkeys((*ours, *theirs))
              if theirs.get(pin) != ours.get(pin) or type(theirs.get(pin)) is not type(ours.get(pin))]
    if differ:
        raise Stop(2, _listed(f"{path_text}: the listing's pins differ from the settings file's ({config.label}):",
                              differ))
    return values


def step_check_maps(args) -> int:
    """`check-maps`: do the committed name maps cover a committed listing? Needs no file of the dataset (task 18)."""
    config = load_config(args.config)
    districts = district_names(args.settings, _load_yaml(args.settings))
    values = load_listing(args.values, config)
    check_places(config, districts)
    unmatched = cover(config, values)
    for item in unmatched:  # printed, not refused
        _say(sys.stdout, f"pop_crosscheck check-maps: entry matches no value of the listing: {_unmatched_text(item)}")
    _say(sys.stdout, "pop_crosscheck check-maps: the maps cover the listing")
    return 0


def step_compare(args) -> int:
    """`compare`: hashes first; the name maps; the two figures on both sides (task 19). Report only (R7.5)."""
    config = load_config(args.config)
    verified = check_dataset_files(config, args.dataset)  # hashes first: all three, before a reader opens any
    manifest, manifest_sha, districts, persons_path, persons_label = read_bundle(args.bundle)
    check_places(config, districts)
    check_out(args.out, [(args.bundle, "the bundle"), (args.dataset, "the dataset's folder")])

    dataset = read_dataset(verified)
    without_age = [f"{item['path']} ({item['rows_without_age']} rows)"
                   for item in dataset.files if item["rows_without_age"]]
    if without_age:  # THE stop on a row without an `age`: the ticket describes every row as an adult aged 20 to 95
        raise Stop(2, _listed("rows of the dataset have no age:", without_age))
    unmatched = cover(config, dataset.values())
    theirs, left_out = count_dataset(dataset, config, districts)

    ours = count_persons(read_persons(persons_path, persons_label), districts, persons_label)

    report = build_report(config, dataset, manifest, manifest_sha, ours, theirs, left_out, unmatched)
    write_out(args.out, [(REPORT_JSON, _json_bytes(report)), (REPORT_MD, render_markdown(report))])  # both or none
    _say(sys.stdout, f"pop_crosscheck compare: wrote {REPORT_JSON} and {REPORT_MD}")
    return 0  # THE exit code of `compare` (R7.5; D22): 0 whatever the two sides show


STEPS = {"values": step_values, "check-maps": step_check_maps, "compare": step_compare}


def _parser() -> _Parser:
    parser = _Parser(prog="pop_crosscheck", allow_abbrev=False,
                     description="Cross-check a built population version against Nemotron-Personas-Malaysia "
                                 "(M5a R7; design §15). Report only. Exit codes: 0, 1 a bug of the tool, 2 invalid "
                                 "input, 3 a missing file, 6 the output could not be written.")
    steps = parser.add_subparsers(dest="step", required=True, metavar="{values,check-maps,compare}")
    options = {"values": ("config", "dataset", "out"), "check-maps": ("config", "settings", "values"),
               "compare": ("config", "dataset", "bundle", "out")}
    words = {"config": ("FILE", "the tool's settings file (sim/tools/pop_crosscheck.yaml)"),
             "dataset": ("DIR", "the folder that holds the dataset's three files under their pinned paths"),
             "bundle": ("DIR", "a built population version's folder; only read"),
             "settings": ("FILE", "the region's settings"),
             "values": ("FILE", "a listing that `values` wrote (crosscheck-values.json)"),
             "out": ("DIR", "a folder that is absent or empty, outside the bundle and the dataset's folder")}
    for step, names in options.items():
        sub = steps.add_parser(step, allow_abbrev=False)
        for name in names:
            sub.add_argument(f"--{name}", required=True, metavar=words[name][0], help=words[name][1])
    return parser


def _line_here(exc: BaseException) -> int | None:
    line, trace = None, exc.__traceback__
    while trace is not None:
        if trace.tb_frame.f_code.co_filename == __file__:
            line = trace.tb_lineno
        trace = trace.tb_next
    return line


def main(argv: list[str] | None = None) -> int:
    """Run one step and return the exit code (D22): 0, 2, 3 or 6; 1 when the tool itself has a bug (an exception no
    step expects): simkit's code for a bug (sim/simkit/errors.py), and what Python gives an uncaught exception. A
    failure prints one message on standard error, nothing on standard output and no traceback."""
    try:
        args = _parser().parse_args(argv)
    except Stop as stop:
        _say(sys.stderr, f"pop_crosscheck: usage: {stop.message} (see --help)")
        return stop.code
    except SystemExit as exit_:  # argparse printed --help
        return 0 if exit_.code in (0, None) else 2
    try:
        return STEPS[args.step](args)
    except Stop as stop:
        _say(sys.stderr, f"pop_crosscheck {args.step}: {stop.message}")
        return stop.code
    except Exception as exc:  # no traceback, and never an exception's own text: it could quote a file's footer
        _say(sys.stderr, f"pop_crosscheck {args.step}: unexpected {type(exc).__name__} at line {_line_here(exc)} "
                         f"of pop_crosscheck.py")
        return 1  # a bug of the tool itself, not invalid input (D22: one meaning per code)


if __name__ == "__main__":
    sys.exit(main())
