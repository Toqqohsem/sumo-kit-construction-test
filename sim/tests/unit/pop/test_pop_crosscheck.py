"""The cross-check tool, sim/tools/pop_crosscheck.py (M5a R7; design §14 row "Cross-check", §15; task 16).

EVERY TABLE HERE IS INVENTED. No test reads a file of the dataset the tool is made for, and none reaches a network:
the tests write small Parquet files in the dataset's shape (its six columns, and further ones on demand) and small
bundles in the shape `simkit pop build` gives them, into their own `tmp_path`. The dataset's identity in the tests'
settings files is invented too (`IDENTITY`), its pins are computed from the files a test wrote, and every value
carries `INV` or `INVENTED` in its text. No figure of ticket #76 is used (R7.10). The one place that holds real
values is `R7`, below: the dataset's identity and pins as requirements.md states them, which the committed settings
file must equal.

The module imports without the tool and reads no file at import time: it skips as a whole where
sim/tools/pop_crosscheck.py is absent (the image collects sim/tests and has no sim/tools), as test_pop_upload.py
does. The tool is loaded by its path inside a fixture. Run it with
`bash sim/tools/host_checks.sh sim/tests/unit/pop/test_pop_crosscheck.py`.
"""

import ast
import hashlib
import importlib.util
import io
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import popfix
import pytest
import yaml

from simkit.pop.cli import build

ROOT = Path(__file__).resolve().parents[4]
TOOL = ROOT / "sim" / "tools" / "pop_crosscheck.py"
COMMITTED = ROOT / "sim" / "tools" / "pop_crosscheck.yaml"

pytestmark = pytest.mark.skipif(not TOOL.exists(), reason="needs the repository's sim/tools/pop_crosscheck.py")

# ------------------------------------------------------------------------------------------------ invented values
SIX = ("sex", "age", "state", "district", "occupation", "labour_status")
FIVE = ("district", "sex", "age_band", "labour_status", "job")
JOBS = ("agriculture", "clerical", "craft", "elementary", "managers", "operators", "professionals", "service_sales",
        "technicians")
BANDS = ("20-24", "25-29", "30-34", "35-39", "40-44", "45-49", "50-54", "55-59", "60-64")
SEX_LINES = ("both", "female", "male")
OURS = ("Alpha Vale", "Beta Ridge")  # the synthetic region's districts (sim/tests/fixtures/pop/settings.yaml)

IDENTITY = {"name": "INVENTED-Test-Personas", "version": "0.0", "by": "INVENTED Holder A and INVENTED Holder B",
            "licence": "INVENTED Licence 0.0", "url": "https://invented.example/datasets/test-personas",
            "commit": "0123456789abcdef0123456789abcdef01234567"}
PATHS = ("data/invented-00000-of-00003.parquet", "data/invented-00001-of-00003.parquet",
         "data/invented-00002-of-00003.parquet")
F, M = "INV-F", "INV-M"
ST = "INVENTED State A"
DA, DB, DX = "INVENTED Alpha", "INVENTED Beta", "INVENTED Elsewhere"
W, N = "INV-working", "INV-idle"
O_MAN, O_CLE, O_CRA, O_FOR, O_NONE = ("INV-job-managers", "INV-job-clerical", "INV-job-craft", "INV-job-forces",
                                      "INV-job-none")
O_IDLE = "INV-job-of-idle-rows-only"
MARKER = "INVENTED-MARKER-TEXT-that-no-output-may-hold"
MARKER_COLUMNS = ("invented_marker_story", "invented_marker_name")
FOOTER_MARKER = "INVENTED-FOOTER-MARKER-TEXT"
VERDICT_WORDS = ("passed", "failed", "threshold", "tolerance", "difference", "verdict")

SENTENCES = (
    "This report compares one population version of this project with the dataset {name} on two figures: the job "
    "mix, and employment by age.",
    "The dataset: {name}, version {version}, by {by}, licence {licence}. Source: {url}, commit {commit}.",
    "The dataset is derived from DOSM statistics: this project's ticket #76 describes it as built from DOSM "
    "statistics by a proprietary model.",
    "Agreement with the dataset is not independent proof that this population is right.",
    "A difference is a reason to look at DOSM's own table, not a fault in this population.",
    "The figures on the dataset's side are this project's counts from six of its columns (sex, age, state, "
    "district, occupation, labour_status). No other column of the dataset was read.",
    "This report sets no threshold and gives no verdict. No figure in it may enter M5a's settings, sources or trip "
    "model.",
)

# The dataset's identity and pins, copied from requirements.md lines 171 to 179 (R7, "The dataset"). These are the
# only real values in this module; the committed settings file must equal them.
R7 = {"name": "Nemotron-Personas-Malaysia", "version": "1.0", "by": "YTL AI Labs and NVIDIA",
      "licence": "CC BY 4.0", "url": "https://huggingface.co/datasets/nvidia/Nemotron-Personas-Malaysia",
      "commit": "79a50e90c576493ad8fd406636a85b6696ef1979",
      "files": [{"path": "data/train-00000-of-00003.parquet", "bytes": 99607143,
                 "sha256": "02cdd3b66dbd5579404e80059084cb1b0eb28e352ecd11992aa5ed893a68e116"},
                {"path": "data/train-00001-of-00003.parquet", "bytes": 99880476,
                 "sha256": "46b975ab3d47f379be992f3754253b58e9e42de2ace64bdc4ac1cf45d08ab432"},
                {"path": "data/train-00002-of-00003.parquet", "bytes": 99785851,
                 "sha256": "23aa044ce7ed602a84fb4c9a4767a31966c411fb4d9061d91f691210c99cc6a6"}]}


def row(sex, age, district, status, occupation=None, state=ST):
    """One invented row of the dataset's side, in the order of the six columns."""
    return (sex, age, state, district, occupation, status)


# The INVENTED table of the figures tests: twelve rows in three files. What each row is for, and where it counts:
FIG = [
    [row(F, 19, DA, W, O_MAN),    # 1  under 20: left out, counted
     row(F, 20, DA, W, O_MAN),    # 2  Alpha, 20-24, employed, managers
     row(F, 24, DA, N),           # 3  Alpha, 20-24, not employed (its null occupation needs no entry)
     row(F, 25, DA, W, O_CLE),    # 4  Alpha, 25-29, employed, clerical
     row(M, 64, DA, W, O_FOR),    # 5  Alpha, 60-64, employed, armed forces: out of the job mix, in employment
     row(M, 65, DA, W, O_MAN)],   # 6  over 64: left out, counted
    [row(M, 40, DB, W, O_NONE),   # 7  Beta, 40-44, employed, no_group: out of the job mix, in employment
     row(M, 44, DB, W, O_CRA),    # 8  Beta, 40-44, employed, craft
     row(M, 45, DB, N, O_IDLE),   # 9  Beta, 45-49, not employed; its occupation occurs in no employed row
     row(F, 30, DX, W, O_MAN)],   # 10 outside our districts: left out, counted
    [row(F, 95, DX, N),           # 11 outside our districts (placed by its pair first, though over 64)
     row(M, 34, DB, W, O_MAN)],   # 12 Beta, 30-34, employed, managers
]
# The INVENTED persons of the figures tests: (district, sex, age_band, labour_status, job).
PERSONS = [
    ("Alpha Vale", "female", "15-19", "employed", "clerical"),       # a  not aged 20 to 64
    ("Alpha Vale", "female", "20-24", "employed", "managers"),       # b
    ("Alpha Vale", "female", "20-24", "unemployed", None),           # c
    ("Alpha Vale", "male", "25-29", "outside", None),                # d
    ("Alpha Vale", "male", "60-64", "employed", "operators"),        # e
    ("Alpha Vale", "male", "65-69", "not_working_age", None),        # f  not aged 20 to 64
    ("Alpha Vale", "female", "0-4", "not_working_age", None),        # g  not aged 20 to 64
    ("Beta Ridge", "male", "40-44", "employed", "craft"),            # h
    ("Beta Ridge", "male", "40-44", "employed", "craft"),            # i
    ("Beta Ridge", "female", "55-59", "outside", None),              # j
    ("Beta Ridge", "female", "85+", "not_working_age", None),        # k  not aged 20 to 64
]
# Hand counts of the two tables above: (count, of, share). A line that is not written out is 0 of its denominator.
POP_JOB_OF = {"both": 4, "female": 1, "male": 3}   # employed rows aged 20 to 64: b e h i; b; e h i
DS_JOB_OF = {"both": 4, "female": 2, "male": 2}    # employed, in one of the nine: 2 4 8 12; 2 4; 8 12
POP_JOB = {("both", "craft"): (2, "50.0"), ("both", "managers"): (1, "25.0"), ("both", "operators"): (1, "25.0"),
           ("female", "managers"): (1, "100.0"),
           ("male", "craft"): (2, "66.7"), ("male", "operators"): (1, "33.3")}
DS_JOB = {("both", "managers"): (2, "50.0"), ("both", "clerical"): (1, "25.0"), ("both", "craft"): (1, "25.0"),
          ("female", "managers"): (1, "50.0"), ("female", "clerical"): (1, "50.0"),
          ("male", "craft"): (1, "50.0"), ("male", "managers"): (1, "50.0")}
DS_LEFT_OUT = [{"sex": "both", "armed_forces": 1, "no_group": 1}, {"sex": "female", "armed_forces": 0, "no_group": 0},
               {"sex": "male", "armed_forces": 1, "no_group": 1}]
POP_EMP = {("both", "20-24"): (1, 2, "50.0"), ("both", "25-29"): (0, 1, "0.0"), ("both", "40-44"): (2, 2, "100.0"),
           ("both", "55-59"): (0, 1, "0.0"), ("both", "60-64"): (1, 1, "100.0"), ("both", "20-64"): (4, 7, "57.1"),
           ("female", "20-24"): (1, 2, "50.0"), ("female", "55-59"): (0, 1, "0.0"),
           ("female", "20-64"): (1, 3, "33.3"),
           ("male", "25-29"): (0, 1, "0.0"), ("male", "40-44"): (2, 2, "100.0"), ("male", "60-64"): (1, 1, "100.0"),
           ("male", "20-64"): (3, 4, "75.0")}
DS_EMP = {("both", "20-24"): (1, 2, "50.0"), ("both", "25-29"): (1, 1, "100.0"), ("both", "30-34"): (1, 1, "100.0"),
          ("both", "40-44"): (2, 2, "100.0"), ("both", "45-49"): (0, 1, "0.0"), ("both", "60-64"): (1, 1, "100.0"),
          ("both", "20-64"): (6, 8, "75.0"),
          ("female", "20-24"): (1, 2, "50.0"), ("female", "25-29"): (1, 1, "100.0"),
          ("female", "20-64"): (2, 3, "66.7"),
          ("male", "30-34"): (1, 1, "100.0"), ("male", "40-44"): (2, 2, "100.0"), ("male", "45-49"): (0, 1, "0.0"),
          ("male", "60-64"): (1, 1, "100.0"), ("male", "20-64"): (4, 5, "80.0")}


def maps():
    """Name maps that cover `FIG` exactly: every entry matches a row, and no value that must be covered lacks one."""
    return {"sex": [{"value": F, "to": "female"}, {"value": M, "to": "male"}],
            "places": [{"state": ST, "district": DA, "to": "Alpha Vale"},
                       {"state": ST, "district": DB, "to": "Beta Ridge"},
                       {"state": ST, "district": DX, "to": "outside"}],
            "labour_status": [{"value": W, "to": "employed"}, {"value": N, "to": "not_employed"}],
            "occupation": [{"value": O_MAN, "to": "managers"}, {"value": O_CLE, "to": "clerical"},
                           {"value": O_CRA, "to": "craft"}, {"value": O_FOR, "to": "armed_forces"},
                           {"value": O_NONE, "to": "no_group"}]}


# ------------------------------------------------------------------------------------------------------- helpers
def sha(path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def j(value) -> str:
    """A value as a message prints it (contract C2)."""
    return json.dumps(value, ensure_ascii=False)


def as_bundle_json(obj) -> bytes:
    """The bytes sim/simkit/pop/bundle.py:85 writes for `obj` (reading (d))."""
    return (json.dumps(obj, sort_keys=True, indent=2, ensure_ascii=False, allow_nan=False) + "\n").encode("utf-8")


def _array(values, kind):
    import pyarrow as pa

    if kind == "dictionary":
        return pa.array(values, type=pa.string()).dictionary_encode()
    if kind == "large_dictionary":
        return pa.array(values, type=pa.large_string()).dictionary_encode()
    if kind in ("binary", "large_binary"):
        return pa.array([None if v is None else str(v).encode("utf-8") for v in values], type=getattr(pa, kind)())
    if kind in ("string", "large_string"):
        return pa.array([None if v is None else str(v) for v in values], type=getattr(pa, kind)())
    if not all(v is None or isinstance(v, int | float) for v in values):
        values = list(range(len(values)))  # a name column written as numbers: INVENTED numbers
    return pa.array(values, type=getattr(pa, kind)())  # int8 ... uint64, float64


def write_dataset_file(path, rows, *, types=None, extra=None, metadata=None, drop=(), extra_last=False,
                       extra_after=None, **writer):
    """One INVENTED Parquet file in the dataset's shape: the six columns (but `drop`), each of the Arrow type
    `types` names, after the further columns of `extra` (name -> the text every row holds), with `metadata` as the
    footer's key-value list. The further columns are written before the six; with `extra_last` after them (so
    that their pages lie directly before the footer); with `extra_after` directly after that one of the six."""
    import pyarrow as pa
    import pyarrow.parquet as pq

    kinds = {"sex": "string", "age": "int64", "state": "string", "district": "string", "occupation": "string",
             "labour_status": "string", **(types or {})}
    six = [(n, _array([r[i] for r in rows], kinds[n])) for i, n in enumerate(SIX) if n not in drop]
    further = [(name, _array([text] * len(rows), "string")) for name, text in (extra or {}).items()]
    if extra_after is not None:
        at = [n for n, _ in six].index(extra_after) + 1
        columns = six[:at] + further + six[at:]
    else:
        columns = six + further if extra_last else further + six
    table = pa.Table.from_arrays([array for _, array in columns], names=[n for n, _ in columns])
    if metadata:
        table = table.replace_schema_metadata(metadata)
    path.parent.mkdir(parents=True, exist_ok=True)
    pq.write_table(table, path, **writer)


def write_bundle(folder, persons, districts=OURS, sample_fraction="0.25"):
    """A small INVENTED bundle by hand, in the shape sim/simkit/pop/bundle.py gives one: `persons.parquet` with the
    persons' ten columns and one row group for each district, `inputs/settings.yaml` with the districts, and a
    `manifest.json` with the region, the version, `sample_fraction` (text) and the two files' SHA-256."""
    import pyarrow as pa
    import pyarrow.parquet as pq

    (folder / "inputs").mkdir(parents=True)
    settings = {"note": "INVENTED test settings", "region": "inventia", "region_code": "inv",
                "districts": [{"name": d, "code": d[:3].lower()} for d in districts]}
    (folder / "inputs" / "settings.yaml").write_text(yaml.safe_dump(settings, sort_keys=False), encoding="utf-8")
    names = ("person_id", "household_id", "district", "sex", "age_band", "labour_status", "sector", "job",
             "driving_style", "route_familiarity")
    schema = pa.schema([pa.field(n, pa.string()) for n in names])
    groups = [d for d in dict.fromkeys(p[0] for p in persons)]
    with pq.ParquetWriter(folder / "persons.parquet", schema, compression="zstd") as writer:
        for d in groups:
            rows = [(i, p) for i, p in enumerate(persons) if p[0] == d]
            columns = {"person_id": [f"inv-p{i}" for i, _ in rows], "household_id": [f"inv-h{i}" for i, _ in rows],
                       "district": [p[0] for _, p in rows], "sex": [p[1] for _, p in rows],
                       "age_band": [p[2] for _, p in rows], "labour_status": [p[3] for _, p in rows],
                       "sector": ["INVENTED-sector" for _ in rows], "job": [p[4] for _, p in rows],
                       "driving_style": ["INVENTED-style" for _ in rows],
                       "route_familiarity": ["INVENTED-familiarity" for _ in rows]}
            writer.write_table(pa.table(columns, schema=schema))
    write_manifest(folder, sample_fraction)


def write_manifest(folder, sample_fraction="0.25", change=None):
    manifest = {"region": "inventia", "version": "inv-2024-v1", "sample_fraction": sample_fraction,
                "sha256": {"persons.parquet": sha(folder / "persons.parquet"),
                           "inputs/settings.yaml": sha(folder / "inputs" / "settings.yaml")}}
    if change:
        change(manifest)
    (folder / "manifest.json").write_bytes(as_bundle_json(manifest))


def tree(folder) -> dict:
    """Every file under `folder` with its SHA-256, and every folder: what a run must leave as it was."""
    return {p.relative_to(folder).as_posix(): (sha(p) if p.is_file() else "folder")
            for p in sorted(Path(folder).rglob("*"))}


def keys_of(obj):
    if isinstance(obj, dict):
        for k, v in obj.items():
            yield k
            yield from keys_of(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from keys_of(v)


def md_tables(text: str) -> dict:
    """`crosscheck.md` as {section title: [table, ...]}; a table is its lines' cells, the header line first."""
    sections, current, in_table = {}, None, False
    for line in text.split("\n"):
        if line.startswith("## "):
            current, in_table = line[3:], False
            sections[current] = []
        elif line.startswith("|") and current is not None:
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if not in_table:
                sections[current].append([])
                in_table = True
            if not all(c and set(c) <= set("-:") for c in cells):  # the line under the header
                sections[current][-1].append(cells)
        else:
            in_table = False
    return sections


def files_with_a_pin(root, pins) -> list[str]:
    """The files under `root` (links not followed) that have the size and the SHA-256 of one of `pins`. Only a file
    whose size matches is hashed."""
    wanted = {(p["bytes"], p["sha256"]) for p in pins}
    sizes = {size for size, _ in wanted}
    found = []
    for folder, _subfolders, names in os.walk(root, followlinks=False):
        for name in names:
            path = Path(folder) / name
            if path.is_symlink() or not path.is_file() or path.stat().st_size not in sizes:
                continue
            if (path.stat().st_size, sha(path)) in wanted:
                found.append(path.as_posix())
    return found


class Spy:
    """Records every reading call of `pyarrow.parquet` and what it asked for (design §15, "How a test shows it").

    `check()` fails on a call without `columns`, on a name outside the six for a file of the dataset, on a name
    outside the five for `persons.parquet`, and on any reading route the tool may not take (contract C1). It records
    rather than raises inside the call, because the tool turns every exception into an exit code.

    The one route to a file of the dataset: `pq.read_metadata` on ONE argument, a `pa.BufferReader` (the footer's
    bytes, held in memory; no keyword), and `pq.ParquetFile` on a file object, with that `metadata=` and
    `pre_buffer=False`. Every other `read_metadata` (on a path, on another file-like, with a keyword) is a fault;
    so is a `ParquetFile` on a path that is not `persons.parquet`, on a `pyarrow` file, without `metadata=` or
    without `pre_buffer=False`. Measured with pyarrow 26.0.1: `pq.read_metadata` itself builds one `ParquetFile`
    on its source; that one, on the `pa.BufferReader`, inside the allowed call, is noted in `parsed` and allowed."""

    METHODS = ("read", "read_row_group", "read_row_groups", "iter_batches")
    FUNCTIONS = ("read_table", "read_schema", "read_pandas", "ParquetDataset")

    def __init__(self, monkeypatch):
        import pyarrow.parquet as pq

        self.opened, self.calls, self.faults, self.active = [], [], [], True
        self.metadata, self.parsed, self.parsing = [], [], False
        spy = self
        real_init = pq.ParquetFile.__init__

        def init(pf, source, *args, **kwargs):
            if spy.parsing:
                spy._note_parse(source)
            elif spy.active:
                spy.opened.append(spy._name(source))
                spy._note_open(source, args, kwargs)
            pf._spy_source = spy._name(source)
            real_init(pf, source, *args, **kwargs)

        monkeypatch.setattr(pq.ParquetFile, "__init__", init)
        for method in self.METHODS:
            monkeypatch.setattr(pq.ParquetFile, method, self._method(method, getattr(pq.ParquetFile, method)))
        for function in self.FUNCTIONS:
            monkeypatch.setattr(pq, function, self._function(function, getattr(pq, function)))
        monkeypatch.setattr(pq, "read_metadata", self._read_metadata(pq.read_metadata))

    @staticmethod
    def _name(source) -> str:
        return str(getattr(source, "name", source))

    def _note_parse(self, source):
        """A `ParquetFile` that `pq.read_metadata` builds inside the one allowed call."""
        import pyarrow as pa

        self.parsed.append(type(source).__name__)
        if not isinstance(source, pa.BufferReader) or len(self.parsed) > len(self.metadata):
            self.faults.append(f"inside read_metadata a ParquetFile was built on a {type(source).__name__}, "
                               f"number {len(self.parsed)} in {len(self.metadata)} calls")

    def _note_open(self, source, args, kwargs):
        """A `ParquetFile` the tool builds itself: `persons.parquet` by its path, a file of the dataset on a file
        object with the parsed footer and `pre_buffer=False`."""
        import pyarrow as pa

        name = self._name(source)
        by_path = isinstance(source, str | os.PathLike)
        if by_path and Path(name).name == "persons.parquet":
            return
        if by_path:
            self.faults.append(f"ParquetFile on the path {name}: pyarrow then reads the footer itself")
        elif isinstance(source, pa.NativeFile | pa.Buffer) or not hasattr(source, "read"):
            self.faults.append(f"ParquetFile on a {type(source).__name__}, outside read_metadata")
        elif args or kwargs.get("metadata") is None or kwargs.get("pre_buffer") is not False:
            self.faults.append(f"ParquetFile on the file object of {name} with {sorted(kwargs)} and {len(args)} "
                               f"further arguments: not metadata=<the parsed footer>, pre_buffer=False")

    def _read_metadata(self, real):
        spy = self

        def call(*args, **kwargs):
            import pyarrow as pa

            if not spy.active:
                return real(*args, **kwargs)
            allowed = len(args) == 1 and not kwargs and isinstance(args[0], pa.BufferReader)
            spy.metadata.append("BufferReader" if allowed else "other")
            if not allowed:
                spy.faults.append(f"pyarrow.parquet.read_metadata was called on {[type(a).__name__ for a in args]} "
                                  f"with {sorted(kwargs)}: the tool parses only the footer's bytes held in memory")
            spy.active, spy.parsing = False, allowed
            try:
                return real(*args, **kwargs)
            finally:
                spy.active, spy.parsing = True, False

        return call

    def _method(self, method, real):
        spy = self

        def call(pf, *args, **kwargs):
            if spy.active:
                spy.active = False  # what pyarrow calls inside itself is not the tool's call
                try:
                    spy._note(method, getattr(pf, "_spy_source", "?"), kwargs)
                    return real(pf, *args, **kwargs)
                finally:
                    spy.active = True
            return real(pf, *args, **kwargs)

        return call

    def _function(self, function, real):
        spy = self

        def call(*args, **kwargs):
            if spy.active:
                spy.faults.append(f"pyarrow.parquet.{function} was called: the tool reads only through ParquetFile")
                spy.active = False
                try:
                    return real(*args, **kwargs)
                finally:
                    spy.active = True
            return real(*args, **kwargs)

        return call

    def _note(self, method, source, kwargs):
        columns = kwargs.get("columns")
        self.calls.append((method, Path(source).name, None if columns is None else tuple(columns)))
        if columns is None:
            self.faults.append(f"{method} on {source} without columns= by keyword")
            return
        allowed = FIVE if Path(source).name == "persons.parquet" else SIX
        outside = [c for c in columns if c not in allowed]
        if outside or not columns:
            self.faults.append(f"{method} on {source} asks for {list(columns)}: outside {allowed}")

    def check(self):
        assert self.faults == [], self.faults

    def pause(self):
        """For the test's own reads."""
        self.active = False


class Case:
    """One test's INVENTED files under its `tmp_path`, and the tool's three steps run in process."""

    def __init__(self, tool, capsys, tmp_path):
        self.tool, self.capsys, self.tmp = tool, capsys, tmp_path
        self.dataset = tmp_path / "dataset-INVENTED"
        self.config = tmp_path / "tool-settings.yaml"
        self.bundle = tmp_path / "store" / "inputs" / "population" / "inventia" / "inv-2024-v1"
        self.region = tmp_path / "region-settings.yaml"
        self.out = tmp_path / "out"
        self.listing = tmp_path / "listed-0" / "crosscheck-values.json"
        self.listings = 0  # each listing goes into a folder of its own: --out is never used twice

    def data(self, files=None, **kwargs):
        for path, rows in zip(PATHS, files or FIG, strict=True):
            write_dataset_file(self.dataset / path, rows, **kwargs)
        return self

    def pins(self):
        return [{"path": p, "bytes": (self.dataset / p).stat().st_size, "sha256": sha(self.dataset / p)}
                for p in PATHS]

    def settings(self, maps_=None, change=None):
        """The tool's settings file: the INVENTED identity, pins computed from the files written, and the maps."""
        settings = {"dataset": {**IDENTITY, "files": self.pins()}, "maps": maps() if maps_ is None else maps_}
        if change:
            change(settings)
        self.config.write_text(yaml.safe_dump(settings, sort_keys=False, allow_unicode=True), encoding="utf-8")
        return self

    def ours(self, persons=None, **kwargs):
        write_bundle(self.bundle, PERSONS if persons is None else persons, **kwargs)
        return self

    def region_settings(self, districts=OURS):
        text = yaml.safe_dump({"note": "INVENTED", "districts": [{"name": d} for d in districts]}, sort_keys=False)
        self.region.write_text(text, encoding="utf-8")
        return self

    def ready(self, files=None, maps_=None, persons=None, **kwargs):
        return self.data(files, **kwargs).settings(maps_).ours(persons).region_settings()

    def run(self, *argv):
        self.capsys.readouterr()
        code = self.tool.main([str(a) for a in argv])
        out, err = self.capsys.readouterr()
        return code, out, err

    def values(self, out=None):
        return self.run("values", "--config", self.config, "--dataset", self.dataset, "--out", out or self.out)

    def compare(self, out=None):
        return self.run("compare", "--config", self.config, "--dataset", self.dataset, "--bundle", self.bundle,
                        "--out", out or self.out)

    def check_maps(self, listing=None):
        return self.run("check-maps", "--config", self.config, "--settings", self.region, "--values",
                        listing or self.listing)

    def step(self, step):
        return {"values": self.values, "compare": self.compare, "check-maps": self.check_maps}[step]()

    def listed(self):
        """Run `values` into the listing's folder, so that `check-maps` has its input."""
        self.listings += 1
        self.listing = self.tmp / f"listed-{self.listings}" / "crosscheck-values.json"
        result = self.values(self.listing.parent)
        assert result[0] == 0, result
        return self

    def report(self):
        return json.loads((self.out / "crosscheck.json").read_text(encoding="utf-8"))

    def markdown(self):
        return (self.out / "crosscheck.md").read_bytes().decode("utf-8")


def refused(result, code, step, *names):
    """A failure: the exit code, one message on standard error that starts with the step and names each of
    `names`, nothing on standard output and no traceback (contract C2)."""
    got, out, err = result
    assert got == code, (got, out, err)
    assert out == ""
    prefix = f"pop_crosscheck {step}: " if step else "pop_crosscheck: "
    assert err.startswith(prefix) and err.endswith("\n"), err
    assert "Traceback" not in err
    lines = err[:-1].split("\n")
    assert all(line.startswith("  ") for line in lines[1:]), f"more than one message: {err!r}"
    for name in names:
        assert str(name) in err, f"the message does not name {name!r}: {err!r}"
    return err


def done(result, last):
    got, out, err = result
    assert got == 0, (got, out, err)
    assert err == ""
    assert out.rstrip("\n").split("\n")[-1] == last, out
    return out


@pytest.fixture
def tool(monkeypatch):
    """The tool, loaded by its path (it is no package, and imports nothing of simkit). No bytecode is written: a
    cache beside the tool would be a write outside the test's `tmp_path`."""
    monkeypatch.setattr(sys, "dont_write_bytecode", True)
    spec = importlib.util.spec_from_file_location("pop_crosscheck_under_test", TOOL)
    module = importlib.util.module_from_spec(spec)
    monkeypatch.setitem(sys.modules, "pop_crosscheck_under_test", module)
    spec.loader.exec_module(module)
    return module


@pytest.fixture
def case(tool, capsys, tmp_path):
    return Case(tool, capsys, tmp_path)


# ------------------------------------------------------------------------------- the module, and the tool's surface
def test_the_module_skips_as_a_whole_without_the_tool_and_here_the_tool_is_present():
    assert pytestmark.name == "skipif" and pytestmark.args == (False,)
    assert TOOL.is_file() and COMMITTED.is_file()
    tree_ = ast.parse(Path(__file__).read_text(encoding="utf-8"))
    skips = [n for n in ast.walk(tree_) if isinstance(n, ast.keyword) and n.arg == "allow_module_level"]
    assert skips == []  # a module-level skip would collect nothing, and pytest would exit 5


def test_the_constants_are_the_designs(tool):
    assert tool.DATASET_COLUMNS == SIX and tool.PERSONS_COLUMNS == FIVE
    assert tool.JOB_GROUPS == JOBS and tuple(sorted(JOBS)) == JOBS and len(JOBS) == 9
    assert tool.AGE_BANDS == BANDS


@pytest.mark.parametrize(("count", "of", "share"), [
    (1, 400, "0.3"),      # 0.25: half up gives 0.3, a float's round() gives 0.2
    (1, 2000, "0.1"),     # 0.05
    (3, 2000, "0.2"),     # 0.15: the float 0.15 lies below 0.15
    (0, 7, "0.0"), (7, 7, "100.0"), (2, 3, "66.7"), (1, 3, "33.3"), (4, 7, "57.1"),
])
def test_a_share_is_a_percentage_with_one_decimal_rounded_half_up(tool, count, of, share):
    assert tool.share_percent(count, of) == share


def test_a_denominator_of_0_gives_no_share(tool):
    assert tool.share_percent(0, 0) is None


def test_the_source_imports_only_the_standard_library_pyarrow_and_yaml_and_takes_no_other_reading_route():
    source = ast.parse(TOOL.read_text(encoding="utf-8"))
    modules = set()
    for node in ast.walk(source):
        if isinstance(node, ast.Import):
            modules |= {alias.name for alias in node.names}
        elif isinstance(node, ast.ImportFrom):
            assert node.level == 0, "a relative import"
            modules.add(node.module)
            modules |= {f"{node.module}.{alias.name}" for alias in node.names if node.module.startswith("pyarrow")}
    third = {m for m in modules if m.split(".")[0] not in sys.stdlib_module_names}
    assert {m.split(".")[0] for m in third} <= {"pyarrow", "yaml"}, third
    assert not any(m.split(".")[0] == "simkit" for m in modules)
    assert {m for m in third if m.startswith("pyarrow")} <= {"pyarrow", "pyarrow.parquet", "pyarrow.compute"}, third
    names = {n.attr for n in ast.walk(source) if isinstance(n, ast.Attribute)}
    names |= {n.id for n in ast.walk(source) if isinstance(n, ast.Name)}
    banned = {"read_table", "read_schema", "read_pandas", "ParquetDataset", "ParquetReader", "FileMetaData",
              "reader", "scan_contents", "to_batches", "__import__", "import_module", "exec", "eval", "getattr"}
    assert names & banned == set()
    # the one route to a file of the dataset, all of it inside `read_dataset_file`: one `_open_binary(path)`, which
    # opens unbuffered; one `pq.read_metadata`, on the footer's bytes held in memory; one `pq.ParquetFile`, on the
    # file object, with it
    functions = {n.name: n for n in ast.walk(source) if isinstance(n, ast.FunctionDef)}
    own = {id(n) for n in ast.walk(functions["read_dataset_file"])}
    calls = [n for n in ast.walk(source) if isinstance(n, ast.Call)]

    def uses(name):
        return [n for n in ast.walk(source) if (isinstance(n, ast.Attribute) and n.attr == name)
                or (isinstance(n, ast.Name) and n.id == name)]

    parses = [c for c in calls if ast.unparse(c.func) == "pq.read_metadata"]
    assert len(parses) == 1 == len(uses("read_metadata")) and id(parses[0]) in own
    assert parses[0].keywords == [] and len(parses[0].args) == 1
    assert isinstance(parses[0].args[0], ast.Call) and ast.unparse(parses[0].args[0].func) == "pa.BufferReader"
    assert len(uses("BufferReader")) == 1
    opens = [c for c in calls if ast.unparse(c.func) == "_open_binary"]
    assert len(opens) == 1 == len(uses("_open_binary")) and id(opens[0]) in own
    assert ast.unparse(opens[0]) == "_open_binary(path)"
    assert [ast.unparse(line) for line in functions["_open_binary"].body[-1:]] == [
        "return open(path, 'rb', buffering=0)"]
    files = [c for c in calls if ast.unparse(c.func) == "pq.ParquetFile"]
    assert len(files) == 2 == len(uses("ParquetFile"))
    assert [ast.unparse(c) for c in files if id(c) in own] == [
        "pq.ParquetFile(file, metadata=metadata, pre_buffer=False)"]
    assert [ast.unparse(c) for c in files if id(c) not in own] == ["pq.ParquetFile(path)"]  # persons.parquet, ours
    reads = [n for n in ast.walk(source) if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
             and n.func.attr in Spy.METHODS]
    assert {n.func.attr for n in reads} >= {"read", "read_row_group"}
    for call in reads:
        by_keyword = any(k.arg == "columns" for k in call.keywords)
        if call.func.attr == "read":  # a plain file's read() or read(n) is no Parquet read; the spy tells them apart
            assert by_keyword or (len(call.args) <= 1 and not call.keywords), f"line {call.lineno}"
        else:
            assert by_keyword, f"line {call.lineno}: {call.func.attr} without columns= by keyword"
    assert any(c.func.attr == "read" and any(k.arg == "columns" for k in c.keywords) for c in reads)


def test_the_source_has_one_writer_and_it_never_overwrites(tool, tmp_path):
    source = ast.parse(TOOL.read_text(encoding="utf-8"))
    names = {n.attr for n in ast.walk(source) if isinstance(n, ast.Attribute)}
    assert names & {"write_text", "write_bytes", "touch", "copyfile", "copytree", "rename", "symlink_to",
                    "ParquetWriter", "write_table"} == set()
    modes = [a.value for n in ast.walk(source) if isinstance(n, ast.Call) and getattr(n.func, "id", "") == "open"
             for a in [*n.args[1:], *(k.value for k in n.keywords if k.arg == "mode")]
             if isinstance(a, ast.Constant)]
    assert sorted(modes) == sorted(["xb", *("rb" for m in modes if m == "rb")]), modes
    target = tmp_path / "invented.bin"
    tool._write_bytes(target, b"INVENTED first")
    with pytest.raises(FileExistsError):
        tool._write_bytes(target, b"INVENTED second")
    assert target.read_bytes() == b"INVENTED first"


# ------------------------------------------------------------------------------------------------- hashes first
def _third_file_is_missing(case):
    (case.dataset / PATHS[2]).unlink()
    return 3, (PATHS[2],)


def _third_file_is_a_folder(case):
    (case.dataset / PATHS[2]).unlink()
    (case.dataset / PATHS[2]).mkdir()
    return 3, (PATHS[2],)


def _third_file_has_another_size(case):
    pinned = (case.dataset / PATHS[2]).stat().st_size
    with open(case.dataset / PATHS[2], "ab") as f:
        f.write(b"\x00")
    return 2, (PATHS[2], str(pinned), str(pinned + 1))


def _third_file_has_another_sha256(case):
    path = case.dataset / PATHS[2]
    pinned, data = sha(path), bytearray(path.read_bytes())
    data[len(data) // 2] ^= 0xFF  # the same size, other bytes
    path.write_bytes(bytes(data))
    return 2, (PATHS[2], pinned, sha(path))


DEFECTS = [_third_file_is_missing, _third_file_is_a_folder, _third_file_has_another_size,
           _third_file_has_another_sha256]


@pytest.mark.parametrize("step", ["values", "compare"])
@pytest.mark.parametrize("defect", DEFECTS, ids=lambda f: f.__name__.strip("_"))
def test_hashes_first_no_parquet_reader_is_called_and_nothing_is_written_when(case, monkeypatch, step, defect):
    """R7.2: while one of the three files fails its pin, nothing of `pyarrow.parquet` is called (`read_metadata`
    included), and the tool's `_open_binary` is not called: no file is opened for the Parquet read."""
    case.ready()
    code, names = defect(case)
    before = tree(case.tmp)
    spy = Spy(monkeypatch)
    opens, real_open = [], case.tool._open_binary
    monkeypatch.setattr(case.tool, "_open_binary", lambda path: opens.append(path) or real_open(path))
    result = case.step(step)
    spy.pause()
    refused(result, code, step, *names)
    assert opens == []  # not even the first two, which are intact
    assert spy.opened == [] and spy.calls == [] and spy.faults == [] and spy.metadata == [] and spy.parsed == []
    assert not case.out.exists() and tree(case.tmp) == before


@pytest.mark.parametrize("step", ["values", "compare"])
def test_on_a_good_run_each_file_is_opened_once_and_only_after_the_third_files_hash(case, monkeypatch, step):
    """R7.2, the positive side, with the order recorded: the three hashes, in the settings' order, and only then
    the three opens through `_open_binary`, one for each file, in the same order."""
    case.ready()
    names = [Path(path).name for path in PATHS]
    events, real_hash, real_open = [], case.tool._sha256_file, case.tool._open_binary

    def hashed(path):
        events.append(("hash", Path(path).name))
        return real_hash(path)

    def opened(path):
        events.append(("open", Path(path).name))
        return real_open(path)

    monkeypatch.setattr(case.tool, "_sha256_file", hashed)
    monkeypatch.setattr(case.tool, "_open_binary", opened)
    assert case.step(step)[0] == 0
    of_dataset = [event for event in events if event[1] in names]
    assert of_dataset == [*(("hash", name) for name in names), *(("open", name) for name in names)]
    assert [event for event in events if event[0] == "open"] == of_dataset[3:]  # and nothing else is opened so


@pytest.mark.parametrize("step", ["values", "compare"])
def test_the_settings_file_is_checked_before_the_files_and_the_files_before_the_rest(case, step):
    """Reading (c): the tool's settings, then the three files, then the other inputs and --out."""
    case.ready()
    case.out.mkdir()
    (case.out / "INVENTED-other-file").write_text("INVENTED", encoding="utf-8")  # --out is not empty
    (case.bundle / "manifest.json").unlink()                                       # the bundle is incomplete
    case.settings(change=lambda s: s["dataset"].update(commit=None))              # a pin is null
    (case.dataset / PATHS[0]).unlink()                                             # and a file is missing
    refused(case.step(step), 2, step, "dataset.commit")
    case.data().settings()
    (case.dataset / PATHS[0]).unlink()
    refused(case.step(step), 3, step, PATHS[0])
    case.data()
    refused(case.step(step), 3 if step == "compare" else 2, step, "manifest.json" if step == "compare" else "out")


# ------------------------------------------------------------------------------------------- six columns, by name
def test_the_spy_itself_objects_to_a_read_without_columns_and_to_a_name_outside_its_set(case, monkeypatch):
    """The spy is shown to object: to a read without `columns=` or with a name outside its set; to every reading
    function but the one parse of the footer's bytes held in memory; to a `read_metadata` on a path; and to a
    `ParquetFile` on a file of the dataset that is not built as the tool builds it."""
    import io

    import pyarrow as pa
    import pyarrow.parquet as pq

    case.ready()
    file, persons = case.dataset / PATHS[0], case.bundle / "persons.parquet"
    _, _, _, footer, last = _footer_bytes(file)
    held = []

    def a_file():
        held.append(open(file, "rb"))
        return held[-1]

    def parsed():
        return pq.read_metadata(pa.BufferReader(footer + last))

    def route(**keywords):  # as the tool opens a file of the dataset
        return pq.ParquetFile(a_file(), **{"metadata": parsed(), "pre_buffer": False, **keywords})

    def faults(read):
        with monkeypatch.context() as patch:
            spy = Spy(patch)
            read()
            spy.pause()
            try:
                spy.check()
            except AssertionError:
                return len(spy.faults)
            return 0

    assert faults(lambda: route().read()) == 1
    assert faults(lambda: route().read(["sex"])) == 1                      # not by keyword
    assert faults(lambda: route().read(columns=["sex", "age_band"])) == 1  # a name of our side
    assert faults(lambda: pq.ParquetFile(persons).read_row_group(0, columns=["person_id"])) == 1
    assert faults(lambda: pq.ParquetFile(persons).read_row_group(0, columns=["district", "age"])) == 1
    assert faults(lambda: pq.ParquetFile(persons).read_row_groups([0])) == 1
    assert faults(lambda: list(route().iter_batches())) == 1
    assert faults(lambda: pq.read_table(file, columns=["sex"])) == 1
    assert faults(lambda: pq.read_schema(file)) == 1
    assert faults(lambda: pq.ParquetDataset(file)) == 1
    # read_metadata: only on the footer's bytes held in memory, as one `pa.BufferReader`, with no keyword
    assert faults(lambda: pq.read_metadata(file)) == 1                     # a path
    assert faults(lambda: pq.read_metadata(str(file))) == 1                # a path, as text
    assert faults(lambda: pq.read_metadata(a_file())) == 1                 # the file itself
    assert faults(lambda: pq.read_metadata(io.BytesIO(footer + last))) == 1
    assert faults(lambda: pq.read_metadata(pa.BufferReader(footer + last), memory_map=False)) == 1
    assert faults(lambda: pq.read_metadata(where=pa.BufferReader(footer + last))) == 1
    assert faults(parsed) == 0
    # ParquetFile on a file of the dataset: only on a file object, with the parsed footer and pre_buffer=False
    assert faults(lambda: pq.ParquetFile(file)) == 1                       # by its path: pyarrow's own open
    assert faults(lambda: pq.ParquetFile(file).read(columns=list(SIX))) == 1
    assert faults(lambda: pq.ParquetFile(a_file()).read(columns=list(SIX))) == 1                    # no metadata=
    assert faults(lambda: pq.ParquetFile(a_file(), pre_buffer=False).read(columns=list(SIX))) == 1  # no metadata=
    assert faults(lambda: route(pre_buffer=True).read(columns=list(SIX))) == 1
    assert faults(lambda: pq.ParquetFile(a_file(), metadata=parsed()).read(columns=list(SIX))) == 1  # the default
    assert faults(lambda: pq.ParquetFile(pa.BufferReader(file.read_bytes()))) == 1  # the whole file in memory
    assert faults(lambda: route().read(columns=list(SIX))) == 0
    assert faults(lambda: pq.ParquetFile(persons).read_row_group(1, columns=list(FIVE))) == 0
    for file_ in held:
        file_.close()


def test_every_reading_call_names_its_columns_the_six_for_the_dataset_and_the_five_for_persons(case, monkeypatch):
    case.ready()
    names = [Path(p).name for p in PATHS]
    spy = Spy(monkeypatch)
    assert case.values(case.tmp / "out-of-values")[0] == 0
    of_values, spy.calls = spy.calls, []
    # each file of the dataset: one parse of its footer's bytes held in memory (inside which pyarrow builds one
    # ParquetFile on them, as measured), then one ParquetFile on the file object
    assert spy.metadata == ["BufferReader"] * 3 == spy.parsed and [Path(n).name for n in spy.opened] == names
    assert case.compare()[0] == 0
    spy.pause()
    spy.check()
    assert spy.metadata == ["BufferReader"] * 6 == spy.parsed
    assert sorted(Path(n).name for n in spy.opened[3:]) == sorted([*names, "persons.parquet"])
    assert sorted({name for _, name, _ in of_values}) == sorted(Path(p).name for p in PATHS)
    assert {frozenset(columns) for _, _, columns in of_values} == {frozenset(SIX)}
    of_dataset = [c for c in spy.calls if c[1] != "persons.parquet"]
    of_persons = [c for c in spy.calls if c[1] == "persons.parquet"]
    assert sorted({name for _, name, _ in of_dataset}) == sorted(Path(p).name for p in PATHS)
    assert {frozenset(columns) for _, _, columns in of_dataset} == {frozenset(SIX)}
    # one row group for each district, read one at a time
    rows_read = [(method, frozenset(columns)) for method, _, columns in of_persons]
    assert rows_read == [("read_row_group", frozenset(FIVE))] * 2


def _holds_a_marker(text: str) -> list[str]:
    return [m for m in (MARKER, *MARKER_COLUMNS, FOOTER_MARKER) if m in text]


def _everything_the_run_gave(case, result) -> str:
    written = b"".join(p.read_bytes() for p in sorted(case.tmp.rglob("crosscheck*")) if p.is_file())
    return written.decode("utf-8") + result[1] + result[2]


EXTRA = dict.fromkeys(MARKER_COLUMNS, MARKER)


def test_the_marker_columns_reach_no_table_no_listing_no_report_and_no_output(case, tool):
    import pyarrow.parquet as pq

    case.ready(extra=EXTRA)
    assert pq.ParquetFile(case.dataset / PATHS[0]).schema_arrow.names == [*MARKER_COLUMNS, *SIX]  # they are there
    table, types = tool.read_dataset_file(case.dataset / PATHS[0])
    assert tuple(table.column_names) == SIX and table.num_rows == len(FIG[0])
    assert table.schema.metadata is None and all(field.metadata is None for field in table.schema)
    assert _holds_a_marker(str(table.to_pylist()) + str(table.schema) + str(types)) == []
    assert tuple(types) == SIX
    listing = case.values(case.tmp / "listed")
    report = case.compare()
    assert listing[0] == 0 and report[0] == 0
    assert len(sorted(case.tmp.rglob("crosscheck*"))) == 3
    assert _holds_a_marker(_everything_the_run_gave(case, listing) + _everything_the_run_gave(case, report)) == []


@pytest.mark.parametrize("step", ["values", "compare"])
def test_a_failure_message_beside_the_marker_columns_holds_no_marker(case, step):
    case.data(extra=EXTRA)
    write_dataset_file(case.dataset / PATHS[1], FIG[1], extra=EXTRA, drop=("occupation",))
    case.settings().ours()
    err = refused(case.step(step), 2, step, PATHS[1], "occupation")
    assert _holds_a_marker(err) == [] and not case.out.exists()


@pytest.mark.parametrize("step", ["values", "compare"])
def test_a_file_without_two_of_the_six_exits_2_and_names_the_file_and_both_columns(case, step):
    case.data()
    write_dataset_file(case.dataset / PATHS[1], FIG[1], drop=("age", "state"))
    case.settings().ours()
    err = refused(case.step(step), 2, step, PATHS[1], "age", "state")
    assert PATHS[0] not in err and PATHS[2] not in err and not case.out.exists()


@pytest.mark.parametrize("step", ["values", "compare"])
@pytest.mark.parametrize("twice", ["sex", "labour_status"])
def test_a_file_in_which_one_of_the_six_names_occurs_twice_exits_2_and_names_the_file_and_the_column(
        case, step, twice):
    """R7.3, by name: a name that two columns carry names no one column. The second file has a seventh column
    with the name of one of the six (INVENTED values); the tool refuses it from the footer, before any row."""
    import pyarrow as pa
    import pyarrow.parquet as pq

    case.data()
    path = case.dataset / PATHS[1]
    table = pq.ParquetFile(path).read()
    again = pa.Table.from_arrays([*table.columns, pa.array(["INV-twice"] * table.num_rows)],
                                 names=[*table.column_names, twice])
    pq.write_table(again, path)
    assert pq.ParquetFile(path).schema_arrow.names == [*SIX, twice]  # the file does hold the name twice
    case.settings().ours()
    err = refused(case.step(step), 2, step, PATHS[1])
    assert err == f"pop_crosscheck {step}: {PATHS[1]}: has more than one column named: {twice}\n"
    assert not case.out.exists()


@pytest.mark.parametrize("step", ["values", "compare"])
@pytest.mark.parametrize(("column", "kind", "text"), [
    ("district", "binary", "binary"), ("sex", "large_binary", "large_binary"), ("state", "int64", "int64"),
    ("age", "string", "string"), ("age", "float64", "double"),
])
def test_a_name_column_that_is_not_text_or_an_age_that_is_not_an_integer_exits_2(case, step, column, kind, text):
    case.data()
    write_dataset_file(case.dataset / PATHS[2], FIG[2], types={column: kind})
    case.settings().ours()
    err = refused(case.step(step), 2, step, PATHS[2], column, text)
    assert PATHS[0] not in err and not case.out.exists()


def test_both_text_types_a_dictionary_of_text_and_every_integer_type_pass_and_are_listed_as_the_file_gives_them(
        case, tool):
    import pyarrow.parquet as pq

    kinds = [{"sex": "large_string", "district": "dictionary", "age": "int8"},
             {"state": "dictionary", "occupation": "large_string", "labour_status": "dictionary", "age": "uint16"},
             {"age": "int32", "occupation": "dictionary"}]
    for path, rows, types in zip(PATHS, FIG, kinds, strict=True):
        write_dataset_file(case.dataset / path, rows, types=types)
    case.settings().ours()
    assert case.values(case.tmp / "listed")[0] == 0
    listing = json.loads((case.tmp / "listed" / "crosscheck-values.json").read_text(encoding="utf-8"))
    for path, item in zip(PATHS, listing["files"], strict=True):
        schema = pq.ParquetFile(case.dataset / path).schema_arrow
        assert item["types"] == {name: str(schema.field(name).type) for name in SIX}
    assert listing["files"][0]["types"]["sex"] == "large_string" and listing["files"][0]["types"]["age"] == "int8"
    assert listing["files"][0]["types"]["district"].startswith("dictionary<values=string")
    assert listing["files"][1]["types"]["age"] == "uint16" and listing["files"][2]["types"]["age"] == "int32"
    assert [v["value"] for v in listing["values"]["sex"]] == [F, M]  # a dictionary's values, not its indices
    assert [(p["district"], p["rows"]) for p in listing["values"]["places"]] == [(DA, 6), (DB, 4), (DX, 2)]
    assert case.compare()[0] == 0
    report = case.report()
    assert report["employment_by_age"] == expected_employment() and report["job_mix"] == expected_job_mix()
    table, types = tool.read_dataset_file(case.dataset / PATHS[0])
    assert tuple(table.column_names) == SIX and types["age"] == "int8"


def test_files_whose_name_columns_differ_in_type_count_together_one_value_with_the_sum_of_its_rows(case):
    """Written as a dictionary of `large_string` in the first file, plain `string` in the second, `large_string` in
    the third: the same text is one value, whatever type a file gives it in. Measured here (pyarrow 26.0.1): the
    first file's dictionary comes back from Parquet as a dictionary of `string`; it is still a third type."""
    kinds = [dict.fromkeys(("sex", "district", "labour_status"), "large_dictionary"), {},
             dict.fromkeys(("sex", "district", "labour_status"), "large_string")]
    for path, rows, types in zip(PATHS, FIG, kinds, strict=True):
        write_dataset_file(case.dataset / path, rows, types=types)
    case.settings().ours()
    assert case.values(case.tmp / "listed")[0] == 0
    listing = json.loads((case.tmp / "listed" / "crosscheck-values.json").read_text(encoding="utf-8"))
    of_sex = [item["types"]["sex"] for item in listing["files"]]
    assert of_sex[0].startswith("dictionary<values=") and of_sex[1:] == ["string", "large_string"]
    assert listing["values"]["sex"] == [{"value": F, "rows": 6}, {"value": M, "rows": 6}]
    assert listing["values"]["labour_status"] == [{"value": N, "rows": 3}, {"value": W, "rows": 9}]
    assert [(p["district"], p["rows"]) for p in listing["values"]["places"]] == [(DA, 6), (DB, 4), (DX, 2)]
    assert case.compare()[0] == 0
    report = case.report()
    assert report["employment_by_age"] == expected_employment() and report["job_mix"] == expected_job_mix()


# ------------------------------------------------------------------------------------------------------ the Flag
FOOTER = {"invented_footer_note": f"{FOOTER_MARKER} beside {MARKER_COLUMNS[0]} and {MARKER_COLUMNS[1]}",
          "huggingface": json.dumps({"INVENTED": True, "features": dict.fromkeys(MARKER_COLUMNS, FOOTER_MARKER)})}


def test_measured_pyarrow_hands_the_footers_key_value_list_on_with_columns_and_the_tool_drops_it(case, tool):
    """The Flag, (i): what `pyarrow` itself does is asserted as measured here, so that another `pyarrow` is
    noticed: a table read with `columns=` carries the file's whole key-value list in `schema.metadata`."""
    import pyarrow.parquet as pq

    case.data(extra=EXTRA, metadata=FOOTER)
    file = case.dataset / PATHS[0]
    opened = pq.ParquetFile(file)
    in_footer = opened.metadata.metadata
    assert in_footer[b"invented_footer_note"] == FOOTER["invented_footer_note"].encode()
    assert b"huggingface" in in_footer and b"ARROW:schema" in in_footer  # pyarrow's own key stands beside ours
    measured = opened.read(columns=list(SIX)).schema.metadata
    assert measured is not None and measured[b"invented_footer_note"] == FOOTER["invented_footer_note"].encode()
    assert FOOTER_MARKER.encode() in measured[b"huggingface"]
    table, _ = tool.read_dataset_file(file)
    assert table.schema.metadata is None and all(field.metadata is None for field in table.schema)
    assert tuple(table.column_names) == SIX


def test_a_marker_text_and_the_marker_columns_names_in_the_footer_reach_no_table_file_message_or_output(case, tool):
    """The Flag, (ii): beside the marker-columns test, not in its place."""
    case.ready(extra=EXTRA, metadata=FOOTER)
    for path in PATHS:
        table, types = tool.read_dataset_file(case.dataset / path)
        assert _holds_a_marker(str(table.schema) + str(table.schema.metadata) + str(table.to_pylist())
                               + str(types) + str([f.metadata for f in table.schema])) == []
    listing = case.values(case.tmp / "listed")
    report = case.compare()
    assert listing[0] == 0 and report[0] == 0
    assert _holds_a_marker(_everything_the_run_gave(case, listing) + _everything_the_run_gave(case, report)) == []
    write_dataset_file(case.dataset / PATHS[2], FIG[2], extra=EXTRA, metadata=FOOTER, types={"age": "float64"})
    case.settings()
    for step, out in (("values", case.tmp / "out-2"), ("compare", case.tmp / "out-3")):
        failure = case.values(out) if step == "values" else case.compare(out)
        assert _holds_a_marker(refused(failure, 2, step, PATHS[2], "age")) == []


def _spoil_a_column(path, column):
    """Overwrite every page of `column` in the Parquet file at `path` with other bytes, found through the footer's
    offsets. The footer and every other column stay as they were."""
    import pyarrow.parquet as pq

    metadata = pq.ParquetFile(path).metadata
    spans = []
    for g in range(metadata.num_row_groups):
        for c in range(metadata.num_columns):
            chunk = metadata.row_group(g).column(c)
            if chunk.path_in_schema == column:
                starts = [chunk.data_page_offset]
                if chunk.has_dictionary_page and chunk.dictionary_page_offset:
                    starts.append(chunk.dictionary_page_offset)
                spans.append((min(starts), chunk.total_compressed_size))
    assert spans and all(size > 0 for _, size in spans)
    data = bytearray(path.read_bytes())
    for start, size in spans:
        data[start:start + size] = b"\xff" * size
    path.write_bytes(bytes(data))


def test_a_file_whose_marker_column_cannot_be_decoded_is_still_read_for_its_six(case, tool):
    """The Flag, (iii): more than the spy can show. The marker column's pages are garbage, so any read that
    decoded that column would fail; a read of all columns does, and the tool's read of the six does not."""
    import pyarrow.parquet as pq

    case.data(extra=EXTRA, compression="zstd", use_dictionary=False)
    for path in PATHS:
        _spoil_a_column(case.dataset / path, MARKER_COLUMNS[0])
    case.settings().ours()  # pinned after the change
    file = case.dataset / PATHS[0]
    with pytest.raises(Exception) as all_columns:  # noqa: B017 - which class pyarrow raises is not the point
        pq.ParquetFile(file).read()
    assert not isinstance(all_columns.value, AssertionError)
    with pytest.raises(Exception):  # noqa: B017
        pq.ParquetFile(file).read(columns=[MARKER_COLUMNS[0]])
    assert pq.ParquetFile(file).read(columns=[MARKER_COLUMNS[1]]).num_rows == len(FIG[0])  # only that one is spoilt
    table, _ = tool.read_dataset_file(file)
    assert table.to_pylist() == [dict(zip(SIX, r, strict=True)) for r in FIG[0]]
    done(case.values(case.tmp / "listed"), "pop_crosscheck values: wrote crosscheck-values.json (12 rows in 3 files)")
    done(case.compare(), "pop_crosscheck compare: wrote crosscheck.json and crosscheck.md")
    assert case.report()["employment_by_age"] == expected_employment()


class RecordingFile:
    """A file object that records the byte ranges read through it: [start, end) of each read. It stands in the
    place of what the tool's `_open_binary` gives, and opens its file as that does, unbuffered: `name` is the
    path, as a file that `open` gave has it."""

    def __init__(self, path):
        self._file = open(path, "rb", buffering=0)
        self.name = str(path)
        self.ranges = []

    def read(self, size=-1):
        start = self._file.tell()
        data = self._file.read(size)
        self.ranges.append((start, start + len(data)))
        return data

    def seek(self, *args):
        return self._file.seek(*args)

    def tell(self):
        return self._file.tell()

    def readable(self):
        return True

    def seekable(self):
        return True

    def writable(self):
        return False

    def close(self):
        self._file.close()

    @property
    def closed(self):
        return self._file.closed


def _touching(ranges, spans):
    return [r for r in ranges for s in spans if r[0] < s[1] and s[0] < r[1]]


def test_measured_which_bytes_an_open_and_a_read_of_the_six_ask_for(tool, tmp_path, monkeypatch):
    """The Flag, (iv): `pyarrow` reads an INVENTED file through a file object that records the ranges asked for.
    Measured, and asserted so that another `pyarrow` is noticed: opening asks only for bytes of the file's last
    64 KiB (the footer lies there; in a small file, or where another column's pages lie next to the footer, those
    bytes are loaded with it, undecoded: (v) and (vi) below assert that); in THIS file, where the marker columns
    are written first and are longer than 64 KiB each, a read with `columns=` of the six asks for no byte of the
    marker columns' pages ((vii) below: with `pyarrow`'s default it does where a small one lies between two of
    the six); a read of every column does. This
    is why the tool does not let `pyarrow` open a file of the dataset by itself: it reads the last 8 bytes and the
    footer itself and gives `pyarrow` the parsed footer with `pre_buffer=False`. What the tool and `pyarrow` then
    ask of the file object is recorded on THIS file, by a recording file in the place of the tool's
    `_open_binary`: the last 8 bytes, exactly the footer, and after them only bytes of the six columns' pages;
    none of the marker columns' pages and none of the file's last 64 KiB but the footer ((viii) below asserts the
    same on three further layouts, and (x) on the raw file that the tool's real `_open_binary` gives)."""
    import pyarrow.parquet as pq

    file = tmp_path / "invented-large.parquet"
    rows = [row(F, 20 + i % 45, DA, W, O_MAN) for i in range(20000)]
    write_dataset_file(file, rows, extra=EXTRA, compression="none", use_dictionary=False)
    metadata, tail = pq.ParquetFile(file).metadata, file.stat().st_size - 64 * 1024
    spans = {}
    for c in range(metadata.num_columns):
        chunk = metadata.row_group(0).column(c)
        spans[chunk.path_in_schema] = (chunk.data_page_offset, chunk.data_page_offset + chunk.total_compressed_size)
    assert metadata.num_row_groups == 1 and set(spans) == {*MARKER_COLUMNS, *SIX}
    markers, six = [spans[name] for name in MARKER_COLUMNS], [spans[name] for name in SIX]
    assert all(end <= tail for _, end in markers) and all(end - start > 64 * 1024 for start, end in markers)

    recorder = RecordingFile(file)
    opened = pq.ParquetFile(recorder)
    at_open = list(recorder.ranges)
    assert at_open and all(start >= tail for start, _ in at_open)
    opened.read(columns=list(SIX))
    of_six = recorder.ranges[len(at_open):]
    assert of_six and _touching(of_six, markers) == []
    assert all(_touching(of_six, [span]) for span in six)
    so_far = len(recorder.ranges)
    opened.read()
    assert _touching(recorder.ranges[so_far:], markers) != []  # the control: the recorder does see such a read
    recorder.close()

    recorders = _record_the_tools_opens(tool, monkeypatch)
    table, _ = tool.read_dataset_file(file)
    assert table.num_rows == 20000 and tuple(table.column_names) == SIX and len(recorders) == 1
    size, length, footer_start = _footer_of(file)
    ranges = recorders[0].ranges
    assert ranges[:2] == [(size - 8, size), (footer_start, size - 8)] and footer_start - tail == KIB64 - 8 - length
    assert ranges[2:] and _touching(ranges, markers) == []
    assert all(_touching(ranges[2:], [span]) for span in six)
    assert all(any(start <= r[0] < r[1] <= end for start, end in six) for r in ranges[2:])
    assert _before(ranges, footer_start) == sum(end - start for start, end in six) and recorders[0].closed


KIB64 = 64 * 1024
SIX_TYPES = ["string", "int64", "string", "string", "string", "string"]  # as `write_dataset_file` writes the six


def _footer_of(path):
    """(the file's size, its footer's length, the footer's first byte), read with plain `open`, not with
    `pyarrow`: the 4 bytes before the final `PAR1` give the footer's length, little-endian."""
    size = path.stat().st_size
    with open(path, "rb") as file:
        file.seek(size - 8)
        last = file.read(8)
    assert last[4:] == b"PAR1"
    length = int.from_bytes(last[:4], "little")
    return size, length, size - 8 - length


def _page_spans(path):
    """{column: [first byte, end) of its pages}, from the footer's offsets, for a file of one row group."""
    import pyarrow.parquet as pq

    metadata = pq.ParquetFile(path).metadata
    assert metadata.num_row_groups == 1
    spans = {}
    for c in range(metadata.num_columns):
        chunk = metadata.row_group(0).column(c)
        start = chunk.data_page_offset
        if chunk.has_dictionary_page and chunk.dictionary_page_offset:
            start = min(start, chunk.dictionary_page_offset)
        spans[chunk.path_in_schema] = (start, start + chunk.total_compressed_size)
    return spans


def _before(ranges, offset) -> int:
    """How many of the bytes of `ranges` lie before `offset`."""
    return sum(max(0, min(end, offset) - start) for start, end in ranges)


def _open_recorded(file, **kwargs):
    """Open `file` with `pyarrow` through a recording file object and read nothing: (the ranges asked for at
    open, the row count, the six types as text, every column's name). The types and the count must cost no read."""
    import pyarrow.parquet as pq

    recorder = RecordingFile(file)
    opened = pq.ParquetFile(recorder, **kwargs)
    at_open = list(recorder.ranges)
    facts = (opened.metadata.num_rows, [str(opened.schema_arrow.field(name).type) for name in SIX],
             sorted(opened.schema_arrow.names))
    assert recorder.ranges == at_open, "schema_arrow or metadata.num_rows asked for bytes of the file"
    recorder.close()
    return at_open, *facts


def test_measured_an_open_asks_for_the_files_last_64_kib_in_one_read_most_of_them_before_the_footer(tmp_path):
    """The Flag, (v): the read at open itself, asserted as measured with pyarrow 26.0.1, so that another
    `pyarrow` is noticed. Two INVENTED files of 20,000 rows, uncompressed, through a recording file object.

    Measured: opening asks for exactly one range, the file's last 65,536 bytes, whatever the footer's length. In
    the first file (the marker columns written first; 3,722,571 bytes; footer 1,895 bytes) 63,633 of these bytes
    lie before the footer's first byte, and all of them are pages of `labour_status`, the column written last.
    In the second file (the marker columns written last; 3,722,569 bytes; footer 1,893 bytes) 63,635 bytes lie
    before the footer, and all of them are pages of a marker column. So the six types and the row count are not
    had without `pyarrow` asking for bytes of whichever column's pages lie in the 64 KiB before the file's end,
    when `pyarrow` opens the file by itself. The types and the row count then cost no further read. This is why
    the tool does not let `pyarrow` read the footer: it reads the file's last 8 bytes and exactly the footer
    itself, and gives `pyarrow` the parsed footer ((viii),
    `test_the_tools_own_reads_are_the_last_8_bytes_the_footer_and_the_six_columns_pages`).

    What this cannot show: how the dataset's real files are laid out, which nobody has seen: which columns lie
    before their footers, and how long those footers are."""
    rows = [row(F, 20 + i % 45, DA, W, O_MAN) for i in range(20000)]
    first, last = tmp_path / "invented-markers-first.parquet", tmp_path / "invented-markers-last.parquet"
    write_dataset_file(first, rows, extra=EXTRA, compression="none", use_dictionary=False)
    write_dataset_file(last, rows, extra=EXTRA, extra_last=True, compression="none", use_dictionary=False)

    size, length, footer_start = _footer_of(first)
    spans = _page_spans(first)
    at_open, num_rows, types, _ = _open_recorded(first)
    assert (size, length, footer_start) == (3722571, 1895, 3720668)
    assert at_open == [(size - KIB64, size)] == [(3657035, 3722571)]
    assert _before(at_open, footer_start) == KIB64 - 8 - length == 63633
    assert spans["labour_status"][0] <= at_open[0][0] and spans["labour_status"][1] == footer_start
    assert _touching(at_open, [spans[name] for name in MARKER_COLUMNS]) == []
    assert (num_rows, types) == (20000, SIX_TYPES)

    size, length, footer_start = _footer_of(last)
    spans = _page_spans(last)
    at_open, num_rows, types, _ = _open_recorded(last)
    assert (size, length, footer_start) == (3722569, 1893, 3720668)
    assert at_open == [(size - KIB64, size)] == [(3657033, 3722569)]
    assert _before(at_open, footer_start) == KIB64 - 8 - length == 63635
    marker = spans[MARKER_COLUMNS[1]]  # the column written last: its pages end where the footer begins
    assert marker[0] <= at_open[0][0] and marker[1] == footer_start
    assert _touching(at_open, [spans[name] for name in SIX]) == []
    assert (num_rows, types) == (20000, SIX_TYPES)


@pytest.mark.parametrize("where", ["first", "last", "between"])
def test_measured_opening_a_file_shorter_than_64_kib_asks_for_all_of_it_the_marker_pages_too_undecoded(
        tmp_path, where):
    """The Flag, (vi): a small INVENTED file in the dataset's shape (six rows, shorter than 64 KiB), with the
    marker columns written before the six, after them (their pages directly before the footer), or between `age`
    and `state`. Opened through a recording file object, and NOT read.

    Measured with pyarrow 26.0.1: opening asks for one range, the whole file, so every byte of both marker
    columns' pages is asked for at open, wherever they are written. These bytes are loaded and not decoded: with
    the first marker column's pages overwritten by other bytes the file still opens, through the same one range,
    and gives the same six types and the same row count (while a read of that column fails). The tool does not
    open a file so: it reads the last 8 bytes and the footer itself ((viii), layout (a)).

    What this cannot show: the dataset's real files, which are about 99 MB each, so that `pyarrow`'s own open
    would ask for their last 64 KiB and no more; which columns' pages lie there, nobody has seen."""
    import pyarrow.parquet as pq

    file = tmp_path / "invented-small.parquet"
    place = {"first": {}, "last": {"extra_last": True}, "between": {"extra_after": "age"}}[where]
    write_dataset_file(file, FIG[0], extra=EXTRA, compression="zstd", use_dictionary=False, **place)
    size, length, footer_start = _footer_of(file)
    spans = _page_spans(file)
    markers = [spans[name] for name in MARKER_COLUMNS]
    written = sorted(spans, key=spans.get)
    assert written == {"first": [*MARKER_COLUMNS, *SIX], "last": [*SIX, *MARKER_COLUMNS],
                       "between": [*SIX[:2], *MARKER_COLUMNS, *SIX[2:]]}[where]
    assert where != "last" or markers[1][1] == footer_start  # directly before the footer
    assert size < KIB64 and 0 < length < size

    at_open, num_rows, types, names = _open_recorded(file)
    assert at_open == [(0, size)]
    assert _before(at_open, footer_start) == footer_start  # every byte before the footer: all pages of all columns
    assert all(at_open[0][0] <= start and end <= at_open[0][1] for start, end in markers)
    assert _touching(at_open, markers) == at_open * 2  # the one range touches the pages of both marker columns
    assert (num_rows, types, names) == (len(FIG[0]), SIX_TYPES, sorted([*SIX, *MARKER_COLUMNS]))

    _spoil_a_column(file, MARKER_COLUMNS[0])
    assert _footer_of(file) == (size, length, footer_start)
    assert _open_recorded(file) == (at_open, num_rows, types, names)  # loaded at open, not decoded
    with pytest.raises(Exception) as decoded:  # noqa: B017 - which class pyarrow raises is not the point
        pq.ParquetFile(file).read(columns=[MARKER_COLUMNS[0]])
    assert not isinstance(decoded.value, AssertionError)  # the control: the column's pages are spoilt


def _read_of_the_six_recorded(file, **kwargs):
    """(the ranges a `read(columns=<the six>)` asks for after the open, the table), through a recording file."""
    import pyarrow.parquet as pq

    recorder = RecordingFile(file)
    opened = pq.ParquetFile(recorder, **kwargs)
    at_open = len(recorder.ranges)
    table = opened.read(columns=list(SIX))
    recorder.close()
    return recorder.ranges[at_open:], table


def test_measured_a_read_of_the_six_also_asks_for_a_small_other_column_that_lies_between_two_of_them(tmp_path):
    """The Flag, (vii): the read of the rows, where a marker column is written BETWEEN two of the six. Asserted
    as measured with pyarrow 26.0.1, whose `ParquetFile` has `pre_buffer=True` as its default.

    Measured, on INVENTED files through a recording file object: with the defaults, `read(columns=<the six>)`
    joins the six columns' page spans into ranges. Where the two marker columns between `age` and `state` take
    only a few hundred bytes (six rows), ONE range is asked for, from the first byte of `sex` to the last of
    `labour_status`: every byte of both marker columns' pages is loaded, undecoded (the read gives the six even
    when a marker column's pages are spoilt). Where they take more than 14,000 bytes (150 rows, uncompressed),
    two ranges are asked for and no byte of a marker column. With `pre_buffer=False` the read asks for exactly
    the six page spans, one range each, and for nothing else, in the small file too. This is why the tool does
    not use the default: `read_dataset_file` opens a file of the dataset with `pre_buffer=False` ((viii),
    `test_the_tools_own_reads_are_the_last_8_bytes_the_footer_and_the_six_columns_pages`, layout (b), records the
    tool's own reads).

    What this cannot show: where the limit lies between a few hundred and 14,000 bytes (not measured; Arrow's
    default "hole size limit" is 8,192 bytes as far as the tester remembers, unconfirmed); and whether any other
    column of the dataset's real files lies between two of the six with so few bytes in a row group, which
    nobody has seen."""
    rows_of = [dict(zip(SIX, r, strict=True)) for r in FIG[0]]
    small = tmp_path / "invented-small-gap.parquet"
    write_dataset_file(small, FIG[0], extra=EXTRA, extra_after="age", compression="zstd", use_dictionary=False)
    spans = _page_spans(small)
    markers, six = [spans[name] for name in MARKER_COLUMNS], [spans[name] for name in SIX]
    assert six[1][1] == markers[0][0] and markers[1][1] == six[2][0]  # between `age` and `state`
    assert 0 < markers[1][1] - markers[0][0] < 1000

    with_defaults, table = _read_of_the_six_recorded(small)
    assert with_defaults == [(six[0][0], six[5][1])]
    assert all(with_defaults[0][0] <= start and end <= with_defaults[0][1] for start, end in markers)
    assert table.to_pylist() == rows_of
    not_joined, table = _read_of_the_six_recorded(small, pre_buffer=False)
    assert sorted(not_joined) == sorted(six) and _touching(not_joined, markers) == []
    assert table.to_pylist() == rows_of
    _spoil_a_column(small, MARKER_COLUMNS[0])  # loaded with the six, and not decoded
    again, table = _read_of_the_six_recorded(small)
    assert again == with_defaults and table.to_pylist() == rows_of

    wide = tmp_path / "invented-wide-gap.parquet"
    rows = [row(F, 20 + i % 45, DA, W, O_MAN) for i in range(150)]
    write_dataset_file(wide, rows, extra=EXTRA, extra_after="age", compression="none", use_dictionary=False)
    spans = _page_spans(wide)
    markers, six = [spans[name] for name in MARKER_COLUMNS], [spans[name] for name in SIX]
    assert six[1][1] == markers[0][0] and markers[1][1] == six[2][0]
    assert markers[1][1] - markers[0][0] > 14000
    with_defaults, _ = _read_of_the_six_recorded(wide)
    assert with_defaults == [(six[0][0], six[1][1]), (six[2][0], six[5][1])]
    assert _touching(with_defaults, markers) == []


def _footer_bytes(path):
    """(the file's size, its footer's length, the footer's first byte, the footer's bytes, the file's last 8
    bytes), read with plain `open`, not with `pyarrow`."""
    size, length, footer_start = _footer_of(path)
    with open(path, "rb") as file:
        file.seek(footer_start)
        footer = file.read(length)
        last = file.read(8)
    assert len(footer) == length and len(last) == 8
    return size, length, footer_start, footer, last


def _spans_from_the_footer(path):
    """{column: [[first byte, end) of its pages, for each row group]}: the test reads the footer's bytes itself
    with plain `open`, and `pyarrow` gives the offsets from those bytes held in memory."""
    import pyarrow as pa
    import pyarrow.parquet as pq

    _, _, _, footer, last = _footer_bytes(path)
    metadata = pq.read_metadata(pa.BufferReader(footer + last))
    spans = {}
    for g in range(metadata.num_row_groups):
        for c in range(metadata.num_columns):
            chunk = metadata.row_group(g).column(c)
            start = chunk.data_page_offset
            if chunk.has_dictionary_page and chunk.dictionary_page_offset:
                start = min(start, chunk.dictionary_page_offset)
            spans.setdefault(chunk.path_in_schema, []).append((start, start + chunk.total_compressed_size))
    return spans


# The three layouts of INVENTED files on which the tool's own reads are recorded: (rows, how they are written).
# `None` rows: the hand-counted tables of FIG. 4,000 rows: an INVENTED number, large enough for layout (c).
LAYOUTS = {
    "a-file-shorter-than-64-kib": (None, {"compression": "zstd", "use_dictionary": False}),
    "b-markers-between-two-of-the-six": (None, {"extra_after": "age", "compression": "zstd",
                                                "use_dictionary": False}),
    "c-markers-last-and-the-64-kib-before-the-footer-are-theirs": (4000, {"extra_last": True, "compression": "none",
                                                                          "use_dictionary": False}),
}


def _layout_files(layout):
    """(the rows of the three INVENTED files, the writer's keywords) of one of LAYOUTS."""
    rows, writer = LAYOUTS[layout]
    if rows is None:
        return FIG, writer
    return [[row(F, 20 + i % 45, DA, W, O_MAN) for i in range(rows)]] * 3, writer


def _assert_the_layout(layout, path):
    """The file at `path` is laid out as its layout's name says: asserted, so that the test cannot pass on a file
    that does not put the tool to the test."""
    size, length, footer_start, _, _ = _footer_bytes(path)
    spans = _spans_from_the_footer(path)
    assert set(spans) == {*SIX, *MARKER_COLUMNS} and all(len(of) == 1 for of in spans.values())  # one row group
    six, markers = [spans[name][0] for name in SIX], [spans[name][0] for name in MARKER_COLUMNS]
    assert all(end > start for start, end in (*six, *markers)) and 0 < length
    if layout.startswith("a-"):
        assert size < KIB64 and markers[1][1] == six[0][0]  # the marker columns first; pyarrow's open asks for all
    elif layout.startswith("b-"):
        assert size < KIB64 and six[1][1] == markers[0][0] and markers[1][1] == six[2][0]  # after `age`
        assert 0 < markers[1][1] - markers[0][0] < 1000  # so small that pyarrow's default joins the ranges: (vii)
    else:
        assert markers[1][1] == footer_start  # the marker columns last: directly before the footer
        assert markers[0][0] <= footer_start - KIB64  # the 64 KiB before the footer: marker pages, all of them
        assert max(end for _, end in six) <= markers[0][0]  # and the six's pages end before them


def _record_the_tools_opens(tool, monkeypatch):
    """Put a recording file object in the place of the tool's `_open_binary`; gives the list they are added to."""
    recorders = []

    def opener(path):
        recorders.append(RecordingFile(path))
        return recorders[-1]

    monkeypatch.setattr(tool, "_open_binary", opener)
    return recorders


def _assert_the_tools_reads(recorder, path):
    """What `recorder` recorded of one file of the dataset, in order: the last 8 bytes; exactly the footer; then
    the page span of each of the six columns; and no other read. At which level, the caller says: a recording file
    in the place of `_open_binary` shows what the tool and `pyarrow` ask of the file object; a recorder around
    the file that the tool's real `_open_binary` gave shows the requests that reach that raw file."""
    size, length, footer_start, _, _ = _footer_bytes(path)
    spans = _spans_from_the_footer(path)
    six, markers = [spans[name][0] for name in SIX], [spans[name][0] for name in MARKER_COLUMNS]
    ranges = recorder.ranges
    assert len(ranges) > 2, ranges  # at least one read after the two of the footer: a tool that reads no row fails
    assert ranges[0] == (size - 8, size), ranges  # THE FIRST READ: the last 8 bytes, and only they
    assert ranges[1] == (size - 8 - length, size - 8) == (footer_start, size - 8), ranges  # THE SECOND: the footer
    later = ranges[2:]
    astray = [r for r in later if not any(start <= r[0] < r[1] <= end for start, end in six)]
    assert astray == [], f"reads that do not lie inside the page span of one of the six {six}: {astray}"
    assert _touching(ranges, markers) == [], (ranges, markers)  # no recorded read touches a marker column's pages
    assert _before(ranges, footer_start) == sum(end - start for start, end in six)  # before the footer: those pages
    assert later == six, (later, six)  # as measured: one read for each of the six, its whole span, in their order
    assert recorder.closed  # the tool closed the file


@pytest.mark.parametrize("layout", LAYOUTS)
def test_the_tools_own_reads_are_the_last_8_bytes_the_footer_and_the_six_columns_pages(
        tool, tmp_path, monkeypatch, layout):
    """The Flag, (viii): what the tool and `pyarrow` ask of the file object, recorded by a file object put in the
    place of the tool's `_open_binary`, on three INVENTED layouts of one row group each: (a) a file shorter than
    64 KiB, which `pyarrow`'s own open would ask for whole ((vi)); (b) the two marker columns between `age` and
    `state`, in a few hundred bytes, which `pyarrow`'s default row read would load with the six ((vii)); (c) the
    marker columns written last and longer than 64 KiB, so that the 64 KiB before the footer, which `pyarrow`'s
    own open asks for ((v)), are marker pages and nothing else. In each file the first marker column's pages are
    garbage.

    Measured with pyarrow 26.0.1, and asserted as the strictest statement that holds: the file object is asked
    for exactly eight ranges. First the file's last 8 bytes; second exactly the footer; then the page span of
    each of the six columns, one read each, whole, in the order of the six. No read crosses two spans, none
    touches a byte of a marker column's pages, and the file object is closed at the end. The spans come from the
    footer, which the test reads itself with plain `open`. The table is the six columns with their rows, so a
    tool that reads nothing does not pass. The recording file stands in `_open_binary`'s place, so this does not
    show what the tool's own open gives: (x) records the same eight on the raw file that the tool's real
    `_open_binary` gives, and (ix) measures what reaches a raw file beneath Python's buffered reader.

    A tool that opens without `pre_buffer=False` fails here on all three layouts: its row read is ONE range, from
    the first byte of the first of the six to the last byte of the last. Measured: (a) (384, 980) and
    (c) (4, 360398), across the adjacent spans of the six; (b) (4, 980), with every byte of both marker columns'
    pages in it. A tool that opens without `metadata=` fails on all three too: `pyarrow` then reads the footer
    itself, (0, 3504) in (a) and (b), all of the file, and (681695, 747231) in (c), the file's last 64 KiB.

    What this cannot show: a file of several row groups; a footer longer than 64 KiB; how the dataset's real files
    are laid out, which nobody has seen; and what another `pyarrow` would ask for (the measurements (iv) to (vii)
    and this test fail then, and say so)."""
    files, writer = _layout_files(layout)
    file = tmp_path / "invented-layout.parquet"
    write_dataset_file(file, files[0], extra=EXTRA, metadata=FOOTER, **writer)
    _assert_the_layout(layout, file)
    _spoil_a_column(file, MARKER_COLUMNS[0])
    recorders = _record_the_tools_opens(tool, monkeypatch)
    table, types = tool.read_dataset_file(file)
    assert len(recorders) == 1
    _assert_the_tools_reads(recorders[0], file)
    assert tuple(table.column_names) == SIX and table.schema.metadata is None
    assert all(field.metadata is None for field in table.schema)
    assert table.to_pylist() == [dict(zip(SIX, r, strict=True)) for r in files[0]]
    assert list(types.values()) == SIX_TYPES
    assert _holds_a_marker(str(table.schema) + str(table.to_pylist()[:50]) + str(types)) == []


@pytest.mark.parametrize("step", ["values", "compare"])
@pytest.mark.parametrize("layout", LAYOUTS)
def test_through_a_step_the_tools_own_reads_of_each_of_the_three_files_are_the_last_8_bytes_the_footer_and_the_six(
        case, tool, monkeypatch, layout, step):
    """The Flag, (viii), through the steps: each of the three files of the dataset is opened once, in the
    settings' order, through the recording file in the place of `_open_binary`, and that file object is asked for
    the same reads as above, on each of the three layouts. The step's result is right (the rows of each file), so
    a step that reads nothing does not pass."""
    files, writer = _layout_files(layout)
    case.data(files, extra=EXTRA, metadata=FOOTER, **writer)
    for path in PATHS:
        _assert_the_layout(layout, case.dataset / path)
        _spoil_a_column(case.dataset / path, MARKER_COLUMNS[0])
    case.settings().ours().region_settings()  # the pins: of the files as they are now
    recorders = _record_the_tools_opens(tool, monkeypatch)
    result = case.step(step)
    if step == "values":
        rows = sum(len(rows) for rows in files)
        done(result, f"pop_crosscheck values: wrote crosscheck-values.json ({rows} rows in 3 files)")
    else:
        done(result, "pop_crosscheck compare: wrote crosscheck.json and crosscheck.md")
        assert [item["rows"] for item in case.report()["dataset"]["files"]] == [len(rows) for rows in files]
    assert [Path(recorder.name) for recorder in recorders] == [case.dataset / path for path in PATHS]
    for recorder, path in zip(recorders, PATHS, strict=True):
        _assert_the_tools_reads(recorder, case.dataset / path)


class RecordingRawFile(io.RawIOBase):
    """A raw file that records every read request that reaches it: (where it started, how many bytes were asked
    for, how many came back). It records `read`, `readinto` and `readall` (which asks for `None`: all that is
    left), so that no request passes unrecorded, whichever of the three the reader above it calls. Each request
    is passed on, as it came, to an `io.FileIO`."""

    def __init__(self, path):
        super().__init__()
        self._raw = io.FileIO(path, "r")
        self.name = str(path)
        self.requests = []

    def read(self, size=-1):
        start = self._raw.tell()
        data = self._raw.read(size)
        self.requests.append((start, size, len(data)))
        return data

    def readinto(self, buffer):
        start = self._raw.tell()
        got = self._raw.readinto(buffer)
        self.requests.append((start, memoryview(buffer).nbytes, got))
        return got

    def readall(self):
        start = self._raw.tell()
        data = self._raw.readall()
        self.requests.append((start, None, len(data)))
        return data

    def seek(self, offset, whence=0):
        return self._raw.seek(offset, whence)

    def tell(self):
        return self._raw.tell()

    def readable(self):
        return True

    def seekable(self):
        return True

    def close(self):
        self._raw.close()
        super().close()


class RecordingBufferedReader(io.BufferedReader):
    """Python's buffered reader over a raw file, recording the byte ranges read through it, above its buffer:
    [start, end) of each `read`."""

    def __init__(self, raw, buffer_size):
        super().__init__(raw, buffer_size=buffer_size)
        self.ranges = []

    def read(self, size=-1):
        start = self.tell()
        data = super().read(size)
        self.ranges.append((start, start + len(data)))
        return data


BUFFER = 4096  # bytes: the buffer the measurement below gives Python's buffered reader


def test_measured_beneath_pythons_buffered_reader_a_raw_request_takes_in_every_byte_of_the_marker_columns_pages(
        tool, tmp_path, monkeypatch):
    """The Flag, (ix): what reaches the raw file when the tool's reads go through Python's buffered reader, which
    is what `open(path, "rb")` gives. This measurement is the reason why the tool's `_open_binary` opens a file
    of the dataset unbuffered. The test puts, in the place of the tool's `_open_binary`, an `io.BufferedReader`
    over a recording raw file, and sets the reader's buffer itself, to 4,096 bytes, so that the result does not
    hang on the block size of the file system under `tmp_path` (from which `open` takes its buffer's size).
    INVENTED layout (b), one row group: 3,504 bytes; the six at (4, 81), (81, 186), (566, 668), (668, 764),
    (764, 885), (885, 980); the two marker columns at (186, 376), (376, 566); the footer from 980.

    Measured with pyarrow 26.0.1: above the buffer, the tool and `pyarrow` ask the reader for the eight ranges
    of (viii). Beneath it, three requests reach the raw file, and each of them asks for 4,096 bytes:
    from 3,496 (8 bytes come back: the file ends), from 980 (2,524 bytes: the footer and the last 8) and from 4
    (3,500 bytes: all of the file after its first four). The third is made for the 77 bytes of `sex`, and takes
    in every byte of both marker columns' pages. The reader keeps them in its buffer, and the other five reads of
    the six are served from there.

    What this cannot show: another buffer size or another layout; and what such a reader would take of the
    dataset's real files, which nobody has measured."""
    layout = "b-markers-between-two-of-the-six"
    files, writer = _layout_files(layout)
    file = tmp_path / "invented-layout.parquet"
    write_dataset_file(file, files[0], extra=EXTRA, metadata=FOOTER, **writer)
    _assert_the_layout(layout, file)
    size, length, footer_start, _, _ = _footer_bytes(file)
    spans = _spans_from_the_footer(file)
    six, markers = [spans[name][0] for name in SIX], [spans[name][0] for name in MARKER_COLUMNS]
    assert (size, length, footer_start) == (3504, 2516, 980)
    assert six == [(4, 81), (81, 186), (566, 668), (668, 764), (764, 885), (885, 980)]
    assert markers == [(186, 376), (376, 566)]
    raws, readers = [], []

    def opener(path):
        raws.append(RecordingRawFile(path))
        readers.append(RecordingBufferedReader(raws[-1], BUFFER))
        return readers[-1]

    monkeypatch.setattr(tool, "_open_binary", opener)
    table, _ = tool.read_dataset_file(file)
    assert tuple(table.column_names) == SIX
    assert table.to_pylist() == [dict(zip(SIX, r, strict=True)) for r in files[0]]
    assert len(readers) == 1 and readers[0].closed and raws[0].closed
    eight = [(size - 8, size), (footer_start, size - 8), *six]
    assert readers[0].ranges == eight, readers[0].ranges  # above the buffer: the eight, as in (viii)
    requests = raws[0].requests  # beneath it: (where the request started, bytes asked for, bytes that came back)
    got = [(start, start + came) for start, _, came in requests]
    reached = set().union(*(range(start, end) for start, end in got))
    assert all(set(range(*span)) <= reached for span in eight), requests  # a recorder that sees nothing fails here
    assert requests == [(size - 8, BUFFER, 8), (footer_start, BUFFER, size - footer_start),
                        (six[0][0], BUFFER, size - six[0][0])], requests
    assert requests == [(3496, 4096, 8), (980, 4096, 2524), (4, 4096, 3500)]
    assert _touching(got[:2], markers) == []
    assert all(got[2][0] <= start and end <= got[2][1] for start, end in markers)  # both marker columns, whole


class RecordingOpenFile(RecordingFile):
    """A recording file around a file object that is open already: the one that the tool's real `_open_binary`
    gave. Beside the ranges it records how many bytes each read asked for."""

    def __init__(self, file):
        self._file = file
        self.name = str(file.name)
        self.ranges = []
        self.asked = []

    def read(self, size=-1):
        self.asked.append(size)
        return super().read(size)


@pytest.mark.parametrize("layout", LAYOUTS)
def test_the_requests_that_reach_the_raw_file_the_tools_real_open_gives_are_the_eight_each_for_the_bytes_it_got(
        tool, tmp_path, monkeypatch, layout):
    """The Flag, (x): the read requests that reach the raw file, on the three INVENTED layouts of (viii), one row
    group each. The tool's REAL `_open_binary` runs, and the test asserts that what it gives is an `io.FileIO`,
    Python's raw file, and no subclass of it: no reader of Python's stands above such a file, so a `read` called
    on it is the request that reaches the raw file. Those calls are recorded by a recorder around that very file
    object, which the tool and `pyarrow` then read through. The test records calls on the raw file object; it does
    not observe the operating system. (That a raw file passes one `read` on as one system call is Python's rule
    for `FileIO.read`, not a measurement.)

    Measured with pyarrow 26.0.1, and asserted: the requests are the eight of (viii), in that order: the last 8
    bytes, exactly the footer, then the page span of each of the six. None touches a byte of a marker column's
    pages, and each asks for exactly the bytes it gets. The table is the six columns with their rows, so a tool
    that reads nothing does not pass. A tool whose `_open_binary` returns `open(path, "rb")` fails here: that
    gives an `io.BufferedReader`, and (ix) measures what it takes from the raw file.

    What this cannot show: a file of several row groups; a footer longer than 64 KiB; the dataset's real files;
    and what the operating system reads ahead, or still holds in its cache after the hashes, which read every
    byte. The tool neither asks about that nor steers it."""
    files, writer = _layout_files(layout)
    file = tmp_path / "invented-layout.parquet"
    write_dataset_file(file, files[0], extra=EXTRA, metadata=FOOTER, **writer)
    _assert_the_layout(layout, file)
    given, recorders, real_open_binary = [], [], tool._open_binary

    def opener(path):
        given.append(real_open_binary(path))  # the tool's REAL `_open_binary` runs, on the path the tool gives it
        recorders.append(RecordingOpenFile(given[-1]))
        return recorders[-1]

    monkeypatch.setattr(tool, "_open_binary", opener)
    table, types = tool.read_dataset_file(file)
    assert [type(f) for f in given] == [io.FileIO], f"`_open_binary` gave {given}, not one raw file (io.FileIO)"
    _assert_the_tools_reads(recorders[0], file)  # the eight, in order; none touches a marker column's pages
    assert recorders[0].asked == [end - start for start, end in recorders[0].ranges]  # each asked for what it got
    assert given[0].closed
    assert tuple(table.column_names) == SIX
    assert table.to_pylist() == [dict(zip(SIX, r, strict=True)) for r in files[0]]
    assert list(types.values()) == SIX_TYPES


def test_a_file_of_the_dataset_that_cannot_be_read_exits_2_without_pyarrows_own_text(case):
    """U7, and contract C2: a spoilt column of the six. The footer is whole, so the file opens; the read of the
    six fails. The message names the file and the exception's class, and holds nothing else of `pyarrow`'s."""
    case.data(extra=EXTRA, metadata=FOOTER, compression="zstd", use_dictionary=False)
    _spoil_a_column(case.dataset / PATHS[1], "district")
    case.settings().ours()
    for step, out in (("values", case.tmp / "out-1"), ("compare", case.tmp / "out-2")):
        err = refused(case.values(out) if step == "values" else case.compare(out), 2, step, PATHS[1])
        assert _holds_a_marker(err) == [] and not out.exists()
        assert any(word in err for word in ("Error", "Invalid", "Exception")), err
        pattern = re.escape(f"pop_crosscheck {step}: {PATHS[1]}: pyarrow cannot read its six columns (")
        assert re.fullmatch(pattern + r"[A-Za-z]+\)\n", err), err


@pytest.mark.parametrize("step", ["values", "compare"])
def test_a_file_with_the_pinned_hash_that_is_no_parquet_file_exits_2(case, step):
    """U7: the tool reads the last 8 bytes itself and finds no `PAR1`; `pyarrow` is not asked."""
    case.data()
    (case.dataset / PATHS[0]).write_bytes(b"INVENTED bytes, not a Parquet file")
    case.settings().ours()
    err = refused(case.step(step), 2, step, PATHS[0])
    assert err == f"pop_crosscheck {step}: {PATHS[0]}: is not a Parquet file: its last four bytes are not PAR1\n"
    assert not case.out.exists()


def _end_with(path, last_four=None, length=None):
    """Overwrite the file's last four bytes, or the four before them (the footer's length, little-endian)."""
    data = bytearray(path.read_bytes())
    if last_four is not None:
        data[-4:] = last_four
    if length is not None:
        data[-8:-4] = length.to_bytes(4, "little")
    path.write_bytes(bytes(data))


def _another_magic(path, name):
    _end_with(path, last_four=b"INVQ")
    return re.escape(f"{name}: is not a Parquet file: its last four bytes are not PAR1"), ("INVQ",)


def _an_encrypted_footers_magic(path, name):
    _end_with(path, last_four=b"PARE")
    return re.escape(f"{name}: its footer is encrypted (its last four bytes are PARE); the cross-check reads no "
                     f"such file"), ()


def _9_bytes(path, name):
    path.write_bytes(b"INVENTED!")
    return re.escape(f"{name}: is not a Parquet file: it has 9 bytes, and a Parquet file has at least 12"), (
        "INVENTED!",)


def _11_bytes_that_begin_and_end_with_par1(path, name):
    path.write_bytes(b"PAR1" + b"\x00\x00\x00" + b"PAR1")
    return re.escape(f"{name}: is not a Parquet file: it has 11 bytes, and a Parquet file has at least 12"), ()


def _12_bytes_and_a_footer_of_no_byte(path, name):
    path.write_bytes(b"PAR1" + (0).to_bytes(4, "little") + b"PAR1")  # the shortest file the tool hands to pyarrow
    return re.escape(f"{name}: pyarrow cannot open it as a Parquet file (") + r"[A-Za-z]+\)", ()


def _a_footer_length_one_byte_too_long(path, name):
    size = path.stat().st_size
    _end_with(path, length=size - 11)  # with the 8 bytes after it and the 4 at the file's start: one byte too many
    return re.escape(f"{name}: is not a Parquet file: its footer's length, {size - 11} bytes, does not fit in the "
                     f"file's {size} bytes"), ()


def _a_footer_length_of_4_gib_less_1(path, name):
    size = path.stat().st_size
    _end_with(path, length=2 ** 32 - 1)
    return re.escape(f"{name}: is not a Parquet file: its footer's length, {2 ** 32 - 1} bytes, does not fit in the "
                     f"file's {size} bytes"), ()


def _a_footer_of_garbage(path, name):
    size, length, footer_start, _, _ = _footer_bytes(path)
    data = bytearray(path.read_bytes())
    data[footer_start:size - 8] = (b"INVENTED-GARBAGE-in-the-footer " * (length // 31 + 1))[:length]
    path.write_bytes(bytes(data))  # the right magic, a length that fits, and bytes that are no footer
    assert _footer_of(path) == (size, length, footer_start)
    return re.escape(f"{name}: pyarrow cannot open it as a Parquet file (") + r"[A-Za-z]+\)", ("GARBAGE", "footer ")


ENDS = [_another_magic, _an_encrypted_footers_magic, _9_bytes, _11_bytes_that_begin_and_end_with_par1,
        _12_bytes_and_a_footer_of_no_byte, _a_footer_length_one_byte_too_long, _a_footer_length_of_4_gib_less_1,
        _a_footer_of_garbage]


@pytest.mark.parametrize("step", ["values", "compare"])
@pytest.mark.parametrize("end", ENDS, ids=lambda f: f.__name__.strip("_"))
def test_a_file_with_the_pinned_hash_whose_end_is_not_a_parquet_files_exits_2_and_is_named_without_its_bytes(
        case, monkeypatch, step, end):
    """U7: the second of the three files HAS the pinned size and hash (the pins are computed after it is spoilt),
    and its end is not a Parquet file's: another magic, an encrypted footer's magic, fewer than 12 bytes, a
    footer's length that does not fit, a footer that `pyarrow` cannot parse. Exit 2 each; the whole message is
    asserted: it names the pinned path and what is wrong, and holds none of `pyarrow`'s text (only an exception's
    class name), none of the file's bytes and no marker. Nothing is written; the first file was read before, and
    the third is not read."""
    case.data(extra=EXTRA, metadata=FOOTER)
    message, absent = end(case.dataset / PATHS[1], PATHS[1])
    case.settings().ours()
    before = tree(case.tmp)
    spy = Spy(monkeypatch)
    result = case.step(step)
    spy.pause()
    err = refused(result, 2, step, PATHS[1])
    assert re.fullmatch(re.escape(f"pop_crosscheck {step}: ") + message + "\n", err), err
    assert [text for text in absent if text in err] == [] and _holds_a_marker(err) == []
    assert [name for _, name, _ in spy.calls] == [Path(PATHS[0]).name]  # the first file's rows, and no other's
    assert not case.out.exists() and tree(case.tmp) == before


@pytest.mark.parametrize("step", ["values", "compare"])
def test_a_file_of_the_dataset_that_cannot_be_opened_for_the_parquet_read_exits_3(case, tool, monkeypatch, step):
    """After the hashes: the open itself fails (`_open_binary` is replaced by one that raises). Exit 3, the pinned
    path and the exception's class, not its text."""
    case.ready()

    def refuse(path):
        raise PermissionError(13, f"{MARKER} text")

    monkeypatch.setattr(tool, "_open_binary", refuse)
    before = tree(case.tmp)
    err = refused(case.step(step), 3, step, PATHS[0])
    assert err == f"pop_crosscheck {step}: file of the dataset cannot be read: {PATHS[0]} (PermissionError)\n"
    assert not case.out.exists() and tree(case.tmp) == before


class FaultyFile(RecordingFile):
    """A recording file whose read number `on` (from 1) gives one byte less than asked for (`short`) or raises an
    `OSError` (`fails`), as a file on a failing disk or network would."""

    def __init__(self, path, on, fault):
        super().__init__(path)
        self.on, self.fault = on, fault

    def read(self, size=-1):
        if len(self.ranges) + 1 != self.on:
            return super().read(size)
        if self.fault == "short":
            return super().read(size - 1)
        self.ranges.append((self.tell(), self.tell()))
        raise OSError(5, f"{MARKER} text")


@pytest.mark.parametrize("step", ["values", "compare"])
@pytest.mark.parametrize(("on", "fault", "words"), [(1, "short", "short read"), (2, "short", "short read"),
                                                     (1, "fails", "OSError"), (2, "fails", "OSError")])
def test_a_short_or_failed_read_of_the_last_8_bytes_or_of_the_footer_exits_3_and_the_file_is_closed(
        case, tool, monkeypatch, step, on, fault, words):
    """The tool's own two reads: one byte less than asked for is a short read, an `OSError` is named by its class.
    Exit 3 with the pinned path; the file object is closed; no further read is made and nothing is written."""
    case.ready()
    files = []

    def opener(path):
        files.append(FaultyFile(path, on, fault))
        return files[-1]

    monkeypatch.setattr(tool, "_open_binary", opener)
    err = refused(case.step(step), 3, step, PATHS[0])
    assert err == f"pop_crosscheck {step}: file of the dataset cannot be read: {PATHS[0]} ({words})\n"
    assert len(files) == 1 and files[0].closed and len(files[0].ranges) == on
    assert not case.out.exists()


# ----------------------------------------------------------------------------------------------------------- age
def test_a_null_age_stops_compare_and_names_each_file_and_its_number_of_rows(case):
    files = [FIG[0], [*FIG[1], row(M, None, DB, N), row(F, None, DA, W, O_MAN)], [*FIG[2], row(M, None, DX, N)]]
    case.ready(files)
    err = refused(case.compare(), 2, "compare", PATHS[1], "(2 rows)", PATHS[2], "(1 rows)")
    assert PATHS[0] not in err and not case.out.exists()


def test_values_counts_the_rows_without_an_age_and_does_not_stop(case):
    files = [FIG[0], [*FIG[1], row(M, None, DB, N), row(F, None, DA, W, O_MAN)], [*FIG[2], row(M, None, DX, N)]]
    case.ready(files)
    done(case.values(), "pop_crosscheck values: wrote crosscheck-values.json (15 rows in 3 files)")
    listing = json.loads((case.out / "crosscheck-values.json").read_text(encoding="utf-8"))
    assert listing["age"] == {"rows_without": 3, "smallest": 19, "largest": 95}


def test_19_and_20_24_and_25_64_and_65_fall_on_different_sides(case):
    """Six INVENTED rows, all employed managers in Alpha: 19 is left out, 20 and 24 are one band, 25 the next, 64
    the last band, 65 is left out."""
    ages = [19, 20, 24, 25, 64, 65]
    case.ready([[row(F, a, DA, W, O_MAN) for a in ages[:2]], [row(F, a, DA, W, O_MAN) for a in ages[2:4]],
                [row(M, a, DA, W, O_MAN) for a in ages[4:]]],
               {**maps(), "places": [{"state": ST, "district": DA, "to": "Alpha Vale"},
                                     {"state": "INVENTED unused", "district": None, "to": "Beta Ridge"}]})
    assert case.compare()[0] == 0
    report = case.report()
    assert report["rows"]["dataset"] == {"aged_20_64_in_our_districts": {"Alpha Vale": 4, "Beta Ridge": 0},
                                         "left_out": {"outside_our_districts": 0, "under_20": 1, "over_64": 1}}
    both = {line["age_band"]: line["dataset"] for line in report["employment_by_age"] if line["sex"] == "both"}
    full = {"count": 0, "of": 0, "share_percent": None}
    assert both == {**dict.fromkeys(BANDS, full),
                    "20-24": {"count": 2, "of": 2, "share_percent": "100.0"},
                    "25-29": {"count": 1, "of": 1, "share_percent": "100.0"},
                    "60-64": {"count": 1, "of": 1, "share_percent": "100.0"},
                    "20-64": {"count": 4, "of": 4, "share_percent": "100.0"}}


# --------------------------------------------------------------------------------------------- the settings file
PINS = [*(f"dataset.{key}" for key in IDENTITY),
        *(f"dataset.files[{i}].{key}" for i in range(3) for key in ("path", "bytes", "sha256"))]


def _set_pin(settings, pin, remove):
    block, key = settings["dataset"], pin.split(".")[-1]
    if "files[" in pin:
        block = block["files"][int(pin.split("[")[1][0])]
    if remove:
        del block[key]
    else:
        block[key] = None


@pytest.mark.parametrize("remove", [False, True], ids=["null", "missing"])
@pytest.mark.parametrize("pin", PINS)
def test_values_refuses_a_pin_that_is(case, pin, remove):
    """Reading (b): every key of the `dataset` block is a pin."""
    case.data().settings(change=lambda s: _set_pin(s, pin, remove))
    refused(case.values(), 2, "values", pin)
    assert not case.out.exists()


@pytest.mark.parametrize("step", ["check-maps", "compare"])
@pytest.mark.parametrize("remove", [False, True], ids=["null", "missing"])
@pytest.mark.parametrize("pin", ["dataset.licence", "dataset.files[1].sha256"])
def test_the_other_steps_refuse_a_pin_that_is(case, step, pin, remove):
    case.ready().listed()
    case.settings(change=lambda s: _set_pin(s, pin, remove))
    refused(case.step(step), 2, step, pin)
    assert not case.out.exists()


def _repeat(name):
    def change(settings):
        entries = settings["maps"][name]
        if name == "places":    # the same pair twice, with another target
            entries.append({"state": ST, "district": DA, "to": "outside"})
        elif name == "sex":     # the same value twice, with the same target
            entries.append({"value": F, "to": "female"})
        else:                   # two nulls are the same value
            entries += [{"value": None, "to": "not_employed"}, {"value": None, "to": "employed"}]
    return change


@pytest.mark.parametrize("step", ["values", "check-maps", "compare"])
@pytest.mark.parametrize(("name", "value"), [("sex", j(F)), ("labour_status", "null"),
                                             ("places", f"state={j(ST)}, district={j(DA)}")])
def test_a_repeated_entry_is_refused_on_every_step(case, step, name, value):
    case.ready().listed()
    case.settings(change=_repeat(name))
    refused(case.step(step), 2, step, f"maps.{name}", value)
    assert not case.out.exists()


def _target(name, target):
    def change(settings):
        settings["maps"][name][0]["to"] = target
    return change


@pytest.mark.parametrize("step", ["values", "check-maps", "compare"])
@pytest.mark.parametrize(("name", "value", "target"), [
    ("sex", j(F), "Female"), ("sex", j(F), "both"), ("labour_status", j(W), "unemployed"),
    ("occupation", j(O_MAN), "armed forces"), ("occupation", j(O_MAN), "outside"),
])
def test_a_target_the_map_does_not_have_is_refused_on_every_step(case, step, name, value, target):
    case.ready().listed()
    case.settings(change=_target(name, target))
    refused(case.step(step), 2, step, f"maps.{name}", value, j(target) if " " in target else target)
    assert not case.out.exists()


@pytest.mark.parametrize("step", ["check-maps", "compare"])
def test_a_place_mapped_to_a_name_that_is_no_district_of_ours_is_refused(case, step):
    case.ready().listed()
    case.settings(change=_target("places", "alpha vale"))  # our district, but for its capitals
    refused(case.step(step), 2, step, "maps.places", f"state={j(ST)}, district={j(DA)}", "alpha vale")
    assert not case.out.exists()


def test_values_cannot_know_the_targets_of_places_and_lists_all_the_same(case):
    """Reading (e): `values` takes no settings of a region, so it checks the three maps whose targets are the
    tool's constants, and not `places`."""
    case.data().settings(change=_target("places", "INVENTED district of nobody"))
    done(case.values(), "pop_crosscheck values: wrote crosscheck-values.json (12 rows in 3 files)")


# -------------------------------------------------------------------------------------------------- the name maps
def _without(name, index):
    changed = maps()
    del changed[name][index]
    return changed


@pytest.mark.parametrize("step", ["check-maps", "compare"])
@pytest.mark.parametrize(("name", "index", "named"), [
    ("sex", 1, f"{j(M)} (6 rows)"),
    ("places", 2, f"state={j(ST)}, district={j(DX)} (2 rows)"),
    ("labour_status", 1, f"{j(N)} (3 rows)"),
    ("occupation", 0, f"{j(O_MAN)} (5 rows)"),
])
def test_a_value_that_a_map_must_cover_and_does_not_hold_is_named_with_its_row_count(case, step, name, index, named):
    """The counts are of the whole INVENTED dataset (FIG): 6 rows of INV-M; 2 of the place; 3 idle; and the
    employed rows with INV-job-managers are rows 1, 2, 6, 10 and 12."""
    case.ready().listed()
    case.settings(_without(name, index))
    err = refused(case.step(step), 2, step, f"maps.{name}", named)
    assert not case.out.exists() and len(err.rstrip("\n").split("\n")) <= 2


@pytest.mark.parametrize("step", ["check-maps", "compare"])
def test_several_values_without_an_entry_are_named_in_one_message(case, step):
    case.ready().listed()
    case.settings({**maps(), "occupation": []})
    err = refused(case.step(step), 2, step, "maps.occupation", f"{j(O_MAN)} (5 rows)", f"{j(O_CLE)} (1 rows)",
                  f"{j(O_CRA)} (1 rows)", f"{j(O_FOR)} (1 rows)", f"{j(O_NONE)} (1 rows)")
    assert O_IDLE not in err and "null" not in err  # the idle rows' occupations need no entry


@pytest.mark.parametrize("step", ["check-maps", "compare"])
def test_an_occupation_that_occurs_only_in_rows_that_are_not_employed_needs_no_entry(case, step):
    """FIG's row 9 holds INV-job-of-idle-rows-only and row 3 a null occupation; neither is employed, the maps of
    `maps()` have no entry for either, and the run passes. The same value in an employed row stops it."""
    case.ready().listed()
    assert case.step(step)[0] == 0
    files = [FIG[0], FIG[1], [*FIG[2], row(F, 50, DA, W, O_IDLE)]]
    case.data(files).settings().listed()
    case.out = case.tmp / "out-2"
    refused(case.step(step), 2, step, "maps.occupation", f"{j(O_IDLE)} (1 rows)")


@pytest.mark.parametrize("step", ["check-maps", "compare"])
@pytest.mark.parametrize(("name", "null_row", "entry", "named"), [
    ("sex", row(None, 33, DA, N), {"value": None, "to": "male"}, "null (1 rows)"),
    ("labour_status", row(F, 33, DA, None), {"value": None, "to": "not_employed"}, "null (1 rows)"),
    ("occupation", row(F, 33, DA, W, None), {"value": None, "to": "no_group"}, "null (1 rows)"),
    ("places", row(F, 33, None, N), {"state": ST, "district": None, "to": "outside"},
     f"state={j(ST)}, district=null (1 rows)"),
])
def test_a_null_needs_an_entry_of_its_own(case, step, name, null_row, entry, named):
    files = [FIG[0], FIG[1], [*FIG[2], null_row]]
    case.ready(files).listed()
    refused(case.step(step), 2, step, f"maps.{name}", named)
    with_entry = maps()
    with_entry[name].append(entry)
    case.settings(with_entry)
    assert case.step(step)[0] == 0


@pytest.mark.parametrize("step", ["check-maps", "compare"])
def test_a_district_of_ours_that_no_pair_maps_to_is_refused_and_named(case, step):
    changed = maps()
    changed["places"][1]["to"] = "outside"  # every value is covered, and Beta Ridge has no pair
    case.ready(maps_=changed).listed()
    err = refused(case.step(step), 2, step, "Beta Ridge")
    assert "Alpha Vale" not in err and not case.out.exists()


@pytest.mark.parametrize("step", ["check-maps", "compare"])
def test_a_value_that_differs_only_by_case_or_by_a_blank_is_another_value(case, step):
    files = [FIG[0], FIG[1], [*FIG[2], row(F.lower(), 33, DA, N), row(F + " ", 33, DA, N), row(" " + F, 33, DA, N),
                              row(F, 33, DA.upper(), N)]]
    case.ready(files).listed()
    err = refused(case.step(step), 2, step, "maps.sex", f"{j(F.lower())} (1 rows)", f"{j(F + ' ')} (1 rows)",
                  f"{j(' ' + F)} (1 rows)")
    assert f'"{F} "' in err  # the blank at the end shows inside the quotes
    both = maps()
    both["sex"] += [{"value": F.lower(), "to": "female"}, {"value": F + " ", "to": "female"},
                    {"value": " " + F, "to": "female"}]
    case.settings(both)
    refused(case.step(step), 2, step, "maps.places", f"state={j(ST)}, district={j(DA.upper())} (1 rows)")


UNMATCHED = [{"map": "sex", "value": "INV-sex-of-no-row", "to": "male"},
             {"map": "places", "state": ST, "district": "INVENTED Nowhere", "to": "Alpha Vale"},
             {"map": "places", "state": None, "district": DA, "to": "outside"},
             {"map": "labour_status", "value": None, "to": "not_employed"},
             {"map": "occupation", "value": "INV-job-of-no-row", "to": "technicians"}]


def _with_unmatched():
    more = maps()
    for item in UNMATCHED:
        more[item["map"]].append({k: v for k, v in item.items() if k != "map"})
    more["occupation"].append({"value": O_IDLE, "to": "elementary"})  # occurs, in a row that is not employed
    return more


def _entry_text(item):
    return f"maps.{item['map']}: " + json.dumps({k: v for k, v in item.items() if k != "map"}, sort_keys=True,
                                                ensure_ascii=False)


def test_an_entry_that_matches_no_row_is_printed_in_both_report_files_and_not_refused(case):
    """And contract C5's reading: the `occupation` entry whose value occurs only in a row that is not employed
    matches a row, and is not printed."""
    case.ready(maps_=_with_unmatched())
    done(case.compare(), "pop_crosscheck compare: wrote crosscheck.json and crosscheck.md")
    report, text = case.report(), case.markdown()
    assert report["map_entries_unmatched"] == UNMATCHED
    section = text.split("## Map entries that matched no row\n")[1]
    assert [line for line in section.split("\n") if line.strip()] == [_entry_text(item) for item in UNMATCHED]
    assert O_IDLE not in section
    assert report["job_mix"] == expected_job_mix() and report["employment_by_age"] == expected_employment()


def test_check_maps_prints_an_entry_that_matches_nothing_in_the_listing_and_exits_0(case):
    case.ready(maps_=_with_unmatched()).listed()
    out = done(case.check_maps(), "pop_crosscheck check-maps: the maps cover the listing")
    assert out.split("\n")[:-2] == [f"pop_crosscheck check-maps: entry matches no value of the listing: "
                                    f"{_entry_text(item)}" for item in UNMATCHED]


# ------------------------------------------------------------------------------------------ values and check-maps
V_ODD = "Ñ-INVENTED-job"  # not ASCII: written as it is, and sorted by its code points
VALUES = [[row(F, 20, DA, W, O_MAN), row(F, 21, DA, W, O_MAN), row(None, 30, DA, N)],
          [row(M, None, DB, N), row(M, 95, None, N, V_ODD)],
          [row(M, 41, DB, None, O_CRA, state=None)]]


def test_values_lists_every_count_the_nulls_the_types_the_pins_and_the_credit(case):
    """Six INVENTED rows, counted by hand below."""
    case.data(VALUES).settings({"sex": [], "places": [], "labour_status": [], "occupation": []})
    out = done(case.values(), "pop_crosscheck values: wrote crosscheck-values.json (6 rows in 3 files)")
    assert out.count("\n") == 1
    assert [p.name for p in case.out.iterdir()] == ["crosscheck-values.json"]
    raw = (case.out / "crosscheck-values.json").read_bytes()
    listing = json.loads(raw)
    types = {"sex": "string", "age": "int64", "state": "string", "district": "string", "occupation": "string",
             "labour_status": "string"}
    assert listing == {
        "age": {"rows_without": 1, "smallest": 20, "largest": 95},
        "credit": SENTENCES[1].format(**IDENTITY),
        "dataset": {**IDENTITY, "files": case.pins()},
        "files": [{"path": path, "rows": rows, "types": types} for path, rows in zip(PATHS, (3, 2, 1), strict=True)],
        "rows": 6,
        "values": {
            "sex": [{"value": None, "rows": 1}, {"value": F, "rows": 2}, {"value": M, "rows": 3}],
            "places": [{"state": None, "district": DB, "rows": 1}, {"state": ST, "district": None, "rows": 1},
                       {"state": ST, "district": DA, "rows": 3}, {"state": ST, "district": DB, "rows": 1}],
            "labour_status": [{"value": None, "rows": 1}, {"value": N, "rows": 3}, {"value": W, "rows": 2}],
            "occupation": [{"value": None, "rows": 2}, {"value": O_CRA, "rows": 1}, {"value": O_MAN, "rows": 2},
                           {"value": V_ODD, "rows": 1}],
            "labour_status_occupation": [
                {"labour_status": None, "occupation": O_CRA, "rows": 1},
                {"labour_status": N, "occupation": None, "rows": 2},
                {"labour_status": N, "occupation": V_ODD, "rows": 1},
                {"labour_status": W, "occupation": O_MAN, "rows": 2}]},
    }
    assert raw == as_bundle_json(listing) and b"\r" not in raw and V_ODD.encode("utf-8") in raw  # reading (d)
    assert str(case.tmp) not in raw.decode("utf-8")  # no path of the host


def test_values_gives_no_age_when_no_row_has_one(case):
    case.data([[row(F, None, DA, W, O_MAN)], [row(M, None, DB, N)], []]).settings()
    done(case.values(), "pop_crosscheck values: wrote crosscheck-values.json (2 rows in 3 files)")
    listing = json.loads((case.out / "crosscheck-values.json").read_text(encoding="utf-8"))
    assert listing["age"] == {"rows_without": 2, "smallest": None, "largest": None}
    assert [f["rows"] for f in listing["files"]] == [1, 1, 0]


def test_values_sorts_each_list_by_code_points_with_a_null_first(case):
    """INVENTED values that a sort without regard to case, or by a locale, would order otherwise."""
    sexes = ["inv-b", "INV-b", "Ñ-INV", "INV-B", None, "inv-a"]
    case.data([[row(s, 30, DA, N) for s in sexes[:2]], [row(s, 30, DA, N) for s in sexes[2:4]],
               [row(s, 30, DA, N) for s in sexes[4:]]]).settings()
    assert case.values()[0] == 0
    listing = json.loads((case.out / "crosscheck-values.json").read_text(encoding="utf-8"))
    assert [v["value"] for v in listing["values"]["sex"]] == [None, "INV-B", "INV-b", "inv-a", "inv-b", "Ñ-INV"]
    assert [v["rows"] for v in listing["values"]["sex"]] == [1] * 6


def test_two_runs_of_values_write_the_same_bytes(case):
    case.data(VALUES).settings()
    assert case.values(case.tmp / "one")[0] == 0 and case.values(case.tmp / "two" / "deeper")[0] == 0
    first = (case.tmp / "one" / "crosscheck-values.json").read_bytes()
    assert first == (case.tmp / "two" / "deeper" / "crosscheck-values.json").read_bytes() and len(first) > 500


def test_what_values_writes_check_maps_reads_and_complete_maps_exit_0(case):
    case.ready().listed()
    (case.dataset / PATHS[0]).unlink()  # check-maps needs no file of the dataset
    out = done(case.check_maps(), "pop_crosscheck check-maps: the maps cover the listing")
    assert out.count("\n") == 1


def test_check_maps_refuses_a_listing_with_other_pins_and_names_each(case):
    case.ready().listed()
    other = "f" * 64

    def change(settings):
        settings["dataset"]["commit"] = "INVENTED-other-commit"
        settings["dataset"]["files"][1]["sha256"] = other
        settings["dataset"]["files"][2]["bytes"] += 1

    case.settings(change=change)
    err = refused(case.check_maps(), 2, "check-maps", "dataset.commit", "dataset.files[1].sha256",
                  "dataset.files[2].bytes")
    assert "dataset.name" not in err and "dataset.files[0]" not in err


@pytest.mark.parametrize("other", [str, float], ids=["the-text-of-the-same-digits", "a-float-of-the-same-value"])
def test_check_maps_refuses_a_listing_whose_pin_differs_only_by_its_type(case, other):
    case.ready().listed()
    listing = json.loads(case.listing.read_text(encoding="utf-8"))
    size = listing["dataset"]["files"][1]["bytes"]
    listing["dataset"]["files"][1]["bytes"] = other(size)  # "1234" or 1234.0 in the place of 1234
    assert type(other(size)) is not int and int(other(size)) == size
    case.listing.write_bytes(as_bundle_json(listing))
    err = refused(case.check_maps(), 2, "check-maps", "dataset.files[1].bytes")
    assert "dataset.files[0]" not in err and "dataset.files[2]" not in err and "dataset.name" not in err


def test_check_maps_does_not_compare_what_the_listing_holds_beside_the_pins(case):
    case.ready().listed()
    listing = json.loads(case.listing.read_text(encoding="utf-8"))
    listing["rows"] += 1
    listing["files"][0]["types"]["age"] = "INVENTED-type"
    case.listing.write_bytes(as_bundle_json(listing))
    done(case.check_maps(), "pop_crosscheck check-maps: the maps cover the listing")


# ------------------------------------------------------------------------------------------------ the two figures
def _side(count, of, share):
    return {"count": count, "of": of, "share_percent": share}


def expected_job_mix():
    return [{"sex": sex, "job": job,
             "population": _side(POP_JOB.get((sex, job), (0, "0.0"))[0], POP_JOB_OF[sex],
                                 POP_JOB.get((sex, job), (0, "0.0"))[1]),
             "dataset": _side(DS_JOB.get((sex, job), (0, "0.0"))[0], DS_JOB_OF[sex],
                              DS_JOB.get((sex, job), (0, "0.0"))[1])}
            for sex in SEX_LINES for job in JOBS]


def expected_employment():
    return [{"sex": sex, "age_band": band, "population": _side(*POP_EMP.get((sex, band), (0, 0, None))),
             "dataset": _side(*DS_EMP.get((sex, band), (0, 0, None)))}
            for sex in SEX_LINES for band in (*BANDS, "20-64")]


def test_the_report_of_the_hand_counted_tables_is_exactly_this(case):
    """FIG and PERSONS, counted by hand in the tables at the top of this module: the nine bands and their total,
    three sex lines, the armed forces and `no_group` rows left out of the job mix and counted in employment by
    age, the rows left out by place and by age, and a share wherever the denominator is not 0."""
    case.ready()
    out = done(case.compare(), "pop_crosscheck compare: wrote crosscheck.json and crosscheck.md")
    assert out.count("\n") == 1
    assert sorted(p.name for p in case.out.iterdir()) == ["crosscheck.json", "crosscheck.md"]
    raw = (case.out / "crosscheck.json").read_bytes()
    report = json.loads(raw)
    files = [{**pin, "rows": rows} for pin, rows in zip(case.pins(), (6, 4, 2), strict=True)]
    assert report == {
        "text": [s.format(**IDENTITY) for s in SENTENCES],
        "dataset": {**IDENTITY, "files": files, "rows": 12},
        "population": {"region": "inventia", "version": "inv-2024-v1", "sample_fraction": "0.25",
                       "manifest_sha256": sha(case.bundle / "manifest.json")},
        "columns_read": {"dataset": list(SIX), "population": list(FIVE)},
        "rows": {"population": {"aged_20_64": {"Alpha Vale": 4, "Beta Ridge": 3}},
                 "dataset": {"aged_20_64_in_our_districts": {"Alpha Vale": 4, "Beta Ridge": 4},
                             "left_out": {"outside_our_districts": 2, "under_20": 1, "over_64": 1}}},
        "job_mix": expected_job_mix(),
        "job_mix_left_out": DS_LEFT_OUT,
        "employment_by_age": expected_employment(),
        "map_entries_unmatched": [],
    }
    assert raw == as_bundle_json(report) and b"\r" not in raw  # reading (d)
    assert len(report["job_mix"]) == 27 and len(report["employment_by_age"]) == 30 and len(report["text"]) == 7
    left = report["rows"]["dataset"]
    assert (sum(left["left_out"].values()) + sum(left["aged_20_64_in_our_districts"].values())
            == report["dataset"]["rows"])
    none = [line for line in report["employment_by_age"] if line["dataset"]["of"] == 0]
    assert none and all(line["dataset"]["share_percent"] is None for line in none)
    assert str(case.tmp) not in raw.decode("utf-8")


def test_every_share_stands_beside_both_counts_and_is_the_one_functions(case, tool):
    case.ready()
    assert case.compare()[0] == 0
    report = case.report()
    for line in (*report["job_mix"], *report["employment_by_age"]):
        for side in ("population", "dataset"):
            assert set(line[side]) == {"count", "of", "share_percent"}
            assert isinstance(line[side]["count"], int) and isinstance(line[side]["of"], int)
            assert line[side]["share_percent"] == tool.share_percent(line[side]["count"], line[side]["of"])


def test_crosscheck_md_has_the_sentences_the_counts_and_the_same_numbers_as_the_json(case):
    case.ready()
    assert case.compare()[0] == 0
    report, raw = case.report(), (case.out / "crosscheck.md").read_bytes()
    text = raw.decode("utf-8")
    assert b"\r" not in raw and text.endswith("\n") and str(case.tmp) not in text
    lines = text.split("\n")
    assert lines[0] == f"# Cross-check: inventia inv-2024-v1 against {IDENTITY['name']}"
    paragraphs = [p for p in text.split("\n\n")]
    assert paragraphs[1:8] == report["text"] == [s.format(**IDENTITY) for s in SENTENCES]
    titles = [line for line in lines if line.startswith("#")]
    assert titles[1:] == ["## Our population", "## The dataset", "## Job mix", "## Employment by age",
                          "## Map entries that matched no row"]
    tables = md_tables(text)
    ours = text.split("## Our population")[1].split("## The dataset")[0]
    for word in ("inventia", "inv-2024-v1", "0.25", sha(case.bundle / "manifest.json")):
        assert word in ours
    assert tables["Our population"] == [[["District", "Rows aged 20 to 64"], ["Alpha Vale", "4"],
                                         ["Beta Ridge", "3"]]]
    assert tables["The dataset"] == [
        [["File", "Rows"], [PATHS[0], "6"], [PATHS[1], "4"], [PATHS[2], "2"], ["total", "12"]],
        [["District", "Rows aged 20 to 64"], ["Alpha Vale", "4"], ["Beta Ridge", "4"]]]
    theirs = text.split("## The dataset")[1].split("## Job mix")[0].split("\n")
    left_out = ["Rows left out, outside our districts: 2", "Rows left out, inside our districts, under 20: 1",
                "Rows left out, inside our districts, over 64: 1"]
    assert [line for line in theirs if line.startswith("Rows left out")] == left_out

    def cells(line, key):
        return [line["sex"], line[key], *(str(v) if v is not None else "no share" for side in
                                          ("population", "dataset") for v in
                                          (line[side]["count"], line[side]["of"], line[side]["share_percent"]))]

    job_mix, left = tables["Job mix"]
    assert job_mix[0] == ["Sex", "Job group", "Ours: count", "Ours: of", "Ours: share %", "Dataset: count",
                          "Dataset: of", "Dataset: share %"]
    assert job_mix[1:] == [cells(line, "job") for line in report["job_mix"]] and len(job_mix) == 28
    assert left == [["Sex", "armed_forces", "no_group"], ["both", "1", "1"], ["female", "0", "0"],
                    ["male", "1", "1"]]
    (employment,) = tables["Employment by age"]
    assert employment[0] == ["Sex", "Age band", "Ours: employed", "Ours: of", "Ours: share %", "Dataset: employed",
                             "Dataset: of", "Dataset: share %"]
    assert employment[1:] == [cells(line, "age_band") for line in report["employment_by_age"]]
    assert len(employment) == 31 and ["both", "35-39", "0", "0", "no share", "0", "0", "no share"] in employment
    assert tables["Map entries that matched no row"] == []
    assert text.split("## Map entries that matched no row\n")[1].strip() == "none"


def test_no_key_and_no_column_is_named_for_a_verdict_or_a_threshold(case):
    case.ready(maps_=_with_unmatched())
    assert case.compare()[0] == 0
    keys = {str(k).lower() for k in keys_of(case.report())}
    assert keys & set(VERDICT_WORDS) == set() and not any(w in k for k in keys for w in VERDICT_WORDS)
    assert {"text", "job_mix", "share_percent", "left_out"} <= keys  # the walk does reach the nested keys
    headers = [cell.lower() for section in md_tables(case.markdown()).values() for table in section
               for cell in table[0]]
    assert len(headers) > 20
    for word in (*VERDICT_WORDS, "pass", "fail", "differ", "delta", "gap"):
        assert not any(word in cell for cell in headers), word
    assert list(keys_of({"passed": [{"verdict": 1}]})) == ["passed", "verdict"]  # the walk itself can find one


def _cells(line: str) -> list[str]:
    """The cells of one line of a Markdown table: split at each `|` that no backslash escapes."""
    return [cell.strip() for cell in re.split(r"(?<!\\)\|", line.strip())[1:-1]]


def test_a_bar_in_a_value_is_escaped_in_crosscheck_md_and_every_row_of_a_table_keeps_its_cells(case, tool):
    """A `|` in a printed value (a file's path, a district's name, a job group: INVENTED ones) would add a cell
    to its row. The report that `compare` wrote is rendered again with such values: each `|` of a value is
    written as `\\|`, and every table has as many rows, and every row as many cells, as without them."""
    case.ready()
    assert case.compare()[0] == 0
    report = case.report()
    plain = tool.render_markdown(report).decode("utf-8")
    assert plain == case.markdown()  # the control: the file is this function's output for this report
    district = next(iter(report["rows"]["population"]["aged_20_64"]))
    report["dataset"]["files"][0]["path"] = "data/INVENTED|file|.parquet"
    report["rows"]["population"]["aged_20_64"] = {
        ("INVENTED | District" if name == district else name): rows
        for name, rows in report["rows"]["population"]["aged_20_64"].items()}
    report["job_mix"][0]["job"] = "INVENTED|job"
    barred = tool.render_markdown(report).decode("utf-8")

    def tables(text):
        return [[len(_cells(line)) for line in block.split("\n")]
                for block in re.findall(r"(?:^\|.*\n)+", text, flags=re.MULTILINE) for block in [block.rstrip("\n")]]

    assert tables(barred) == tables(plain) and len(tables(plain)) >= 6
    assert all(len(set(table)) == 1 and len(table) >= 3 for table in tables(barred))
    assert _cells("| a | b \\| c |") == ["a", "b \\| c"] and _cells("| a | b | c |") == ["a", "b", "c"]  # the control
    for value in ("data/INVENTED\\|file\\|.parquet", "INVENTED \\| District", "INVENTED\\|job"):
        assert f"| {value} |" in barred, value
    assert barred.count("|") - barred.count("\\|") == plain.count("|")  # no bar of a value is left unescaped


def test_1_of_400_is_printed_as_0_3_in_both_files(case):
    """400 INVENTED employed rows in Alpha, one of them in agriculture: 0.25 percent, half up 0.3 (a float's
    rounding gives 0.2). On our side 1 of 400 persons is employed: the total line of employment by age."""
    rows = [row(F, 30, DA, W, "INV-job-agriculture"), *(row(F, 30, DA, W, O_MAN) for _ in range(399))]
    persons = [("Alpha Vale", "male", "30-34", "employed", "craft"),
               *(("Alpha Vale", "male", "30-34", "unemployed", None) for _ in range(399)),
               ("Beta Ridge", "male", "0-4", "not_working_age", None)]
    changed = maps()
    changed["occupation"].append({"value": "INV-job-agriculture", "to": "agriculture"})
    changed["places"][1] = {"state": ST, "district": "INVENTED unused", "to": "Beta Ridge"}
    case.ready([rows[:100], rows[100:250], rows[250:]], changed, persons)
    assert case.compare()[0] == 0
    report = case.report()
    assert report["job_mix"][0] == {"sex": "both", "job": "agriculture",
                                    "population": _side(0, 1, "0.0"), "dataset": _side(1, 400, "0.3")}
    assert report["employment_by_age"][9] == {"sex": "both", "age_band": "20-64",
                                              "population": _side(1, 400, "0.3"),
                                              "dataset": _side(400, 400, "100.0")}
    assert report["rows"]["population"]["aged_20_64"] == {"Alpha Vale": 400, "Beta Ridge": 0}  # a key for each, 0 too
    job_mix = md_tables(case.markdown())["Job mix"][0]
    assert job_mix[1] == ["both", "agriculture", "0", "1", "0.0", "1", "400", "0.3"]


def test_two_runs_of_compare_write_the_same_bytes(case):
    case.ready(maps_=_with_unmatched())
    assert case.compare(case.tmp / "one")[0] == 0 and case.compare(case.tmp / "two" / "deeper")[0] == 0
    for name in ("crosscheck.json", "crosscheck.md"):
        first = (case.tmp / "one" / name).read_bytes()
        assert first == (case.tmp / "two" / "deeper" / name).read_bytes() and len(first) > 1000


def test_two_sides_that_differ_in_every_share_exit_0(case):
    """Report only (R7.5): ours are all employed in craft, the dataset's rows all idle or in management."""
    persons = [(d, s, b, "employed", "craft") for d in OURS for s in ("female", "male") for b in BANDS]
    rows = [row(s, a, d, N) for d in (DA, DB) for s in (F, M) for a in range(20, 65, 5)]
    rows += [row(s, 22, DA, W, O_MAN) for s in (F, M)]
    case.ready([rows[:10], rows[10:20], rows[20:]], persons=persons)
    done(case.compare(), "pop_crosscheck compare: wrote crosscheck.json and crosscheck.md")
    report = case.report()
    shares = [(line["population"]["share_percent"], line["dataset"]["share_percent"])
              for line in (*report["job_mix"], *report["employment_by_age"])]
    assert len(shares) == 57 and all(ours is not None and theirs is not None for ours, theirs in shares)
    assert all(ours != theirs for ours, theirs in shares
               if (ours, theirs) != ("0.0", "0.0"))  # 0 of n on both sides: the seven groups neither side has
    assert sum(ours != theirs for ours, theirs in shares) == 6 + 30
    assert not any(w in json.dumps(report["job_mix"]) for w in VERDICT_WORDS)


# ------------------------------------------------------------------------------------------------------ our side
def test_a_run_changes_no_file_of_the_bundle_and_none_of_the_dataset(case):
    case.ready()
    bundle, dataset = tree(case.bundle), tree(case.dataset)
    assert len(bundle) == 4 and len(dataset) == 4
    assert case.values(case.tmp / "listed")[0] == 0 and case.compare()[0] == 0
    assert tree(case.bundle) == bundle and tree(case.dataset) == dataset


def _spoil(path):
    path.write_bytes(path.read_bytes() + b"\n# INVENTED: changed after the manifest was written\n")


def test_a_persons_parquet_that_does_not_match_its_manifest_is_refused_with_both_hashes(case, monkeypatch):
    case.ready()
    recorded = sha(case.bundle / "persons.parquet")
    write_bundle_persons_again(case)
    spy = Spy(monkeypatch)
    result = case.compare()
    spy.pause()
    refused(result, 2, "compare", "persons.parquet", recorded, sha(case.bundle / "persons.parquet"))
    assert not any(name == "persons.parquet" for _, name, _ in spy.calls) and not case.out.exists()


def write_bundle_persons_again(case):
    """Another `persons.parquet` (a valid one, with one person more) under the manifest already written."""
    manifest = (case.bundle / "manifest.json").read_bytes()
    settings = (case.bundle / "inputs" / "settings.yaml").read_bytes()
    for path in sorted(case.bundle.rglob("*"), reverse=True):
        path.rmdir() if path.is_dir() else path.unlink()
    case.bundle.rmdir()
    write_bundle(case.bundle, [*PERSONS, ("Beta Ridge", "male", "30-34", "employed", "managers")])
    (case.bundle / "manifest.json").write_bytes(manifest)
    (case.bundle / "inputs" / "settings.yaml").write_bytes(settings)


def test_an_inputs_settings_yaml_that_does_not_match_its_manifest_is_refused_with_both_hashes(case):
    case.ready()
    path = case.bundle / "inputs" / "settings.yaml"
    recorded = sha(path)
    _spoil(path)
    refused(case.compare(), 2, "compare", "inputs/settings.yaml", recorded, sha(path))
    assert not case.out.exists()


BAD = ("Beta Ridge", "female", "0-4", "not_working_age", None)  # a person outside 20 to 64, fine as it stands


def _bad(**changes):
    person = dict(zip(FIVE, BAD, strict=True)) | changes
    return [*PERSONS, *([tuple(person[name] for name in FIVE)] * 2)]  # two such rows, after the hand-counted ones


@pytest.mark.parametrize(("changes", "names"), [
    ({"district": "INVENTED Gamma"}, ("district", f"{j('INVENTED Gamma')} (2 rows)")),
    ({"district": None}, ("district null (2 rows)",)),
    ({"sex": "Female"}, ("sex", f"{j('Female')} (2 rows)")),
    ({"sex": None}, ("sex", "null (2 rows)")),
    ({"age_band": "20-29"}, ("age_band", f"{j('20-29')} (2 rows)")),
    ({"age_band": None}, ("age_band null (2 rows)",)),
    ({"labour_status": "not_employed"}, ("labour_status", f"{j('not_employed')} (2 rows)")),
    ({"labour_status": None}, ("labour_status null (2 rows)",)),
    ({"age_band": "20-24"}, ("not_working_age", "(2 rows)")),
    ({"age_band": "60-64"}, ("not_working_age", "(2 rows)")),
    ({"labour_status": "employed"}, ("employed without a job (2 rows)",)),
    ({"job": "craft"}, ("job", "not employed", "(2 rows)")),
    ({"labour_status": "employed", "job": "armed_forces"}, ("job", f"{j('armed_forces')} (2 rows)")),
], ids=["a-district-that-is-not-ours", "a-null-district", "a-sex-other-than-the-two", "a-null-sex",
        "an-age-band-outside-the-eighteen", "a-null-age-band", "a-labour-status-outside-the-four",
        "a-null-labour-status", "not-working-age-at-20-24", "not-working-age-at-60-64",
        "employed-without-a-job", "a-job-on-a-row-that-is-not-employed", "a-job-outside-the-nine"])
def test_compare_stops_on_a_persons_parquet_that_holds(case, changes, names):
    """Each of the eight checks of design §15, "Our side", on two INVENTED rows; the other eleven rows are fine.
    The checks run on every row, whatever its age band: most of these rows are aged 0 to 4."""
    case.ready(persons=_bad(**changes))
    err = refused(case.compare(), 2, "compare", "persons.parquet", *names)
    assert "(11 rows)" not in err and not case.out.exists()


def test_a_job_outside_the_nine_on_a_row_that_is_not_employed_stops_on_the_check_before(case):
    """The seventh check comes before the eighth: the message is the seventh's, and does not name the job."""
    case.ready(persons=_bad(job="INVENTED-job"))
    err = refused(case.compare(), 2, "compare", "persons.parquet", "job on a row that is not employed (2 rows)")
    assert "INVENTED-job" not in err and not case.out.exists()


def test_the_unchanged_bad_row_is_fine(case):
    """The control of the parametrised test above: without a change its two rows pass."""
    case.ready(persons=_bad())
    assert case.compare()[0] == 0
    assert case.report()["rows"]["population"]["aged_20_64"] == {"Alpha Vale": 4, "Beta Ridge": 3}


def test_persons_parquet_without_one_of_its_five_columns_exits_2_and_names_it(case):
    import pyarrow.parquet as pq

    case.ready()
    path = case.bundle / "persons.parquet"
    pq.write_table(pq.ParquetFile(path).read(columns=["person_id", "district", "sex", "age_band", "job"]), path)
    write_manifest(case.bundle)
    refused(case.compare(), 2, "compare", "persons.parquet", "labour_status")
    assert not case.out.exists()


def test_a_persons_parquet_that_is_no_parquet_file_exits_2(case):
    case.ready()
    (case.bundle / "persons.parquet").write_bytes(b"INVENTED bytes, not a Parquet file")
    write_manifest(case.bundle)
    refused(case.compare(), 2, "compare", "persons.parquet")
    assert not case.out.exists()


def test_end_to_end_on_the_synthetic_region_our_side_equals_persons_parquet_as_the_test_reads_it(case, tmp_path):
    """`simkit pop build` on the synthetic region (D7), then `compare` against the INVENTED table FIG, whose
    places map to Alpha Vale and Beta Ridge. Our side of the report is counted again here, from the Parquet file."""
    import pyarrow.parquet as pq

    build(popfix.region(tmp_path / "region"), "syn-2024-v1", str(tmp_path / "store"), None, tmp_path / "work")
    case.bundle = tmp_path / "store" / "inputs" / "population" / "synthland" / "syn-2024-v1"
    case.data().settings()
    before = tree(case.bundle)
    done(case.compare(), "pop_crosscheck compare: wrote crosscheck.json and crosscheck.md")
    assert tree(case.bundle) == before
    report = case.report()
    manifest = json.loads((case.bundle / "manifest.json").read_text(encoding="utf-8"))
    assert report["population"] == {"region": "synthland", "version": "syn-2024-v1",
                                    "sample_fraction": manifest["sample_fraction"],
                                    "manifest_sha256": sha(case.bundle / "manifest.json")}
    assert isinstance(manifest["sample_fraction"], str)
    persons = pq.ParquetFile(case.bundle / "persons.parquet").read(columns=list(FIVE)).to_pylist()
    counted = [p for p in persons if p["age_band"] in BANDS]
    assert len(counted) > 100 and {p["district"] for p in persons} == set(OURS)
    assert report["rows"]["population"]["aged_20_64"] == {d: sum(p["district"] == d for p in counted) for d in OURS}
    for sex in SEX_LINES:
        of_sex = [p for p in counted if sex in ("both", p["sex"])]
        employed = [p for p in of_sex if p["labour_status"] == "employed"]
        ours = {line["job"]: line["population"] for line in report["job_mix"] if line["sex"] == sex}
        assert ours == {job: {"count": sum(p["job"] == job for p in employed), "of": len(employed),
                              "share_percent": case.tool.share_percent(sum(p["job"] == job for p in employed),
                                                                       len(employed))} for job in JOBS}
        by_age = {line["age_band"]: line["population"] for line in report["employment_by_age"] if line["sex"] == sex}
        for band in (*BANDS, "20-64"):
            of_band = [p for p in of_sex if band in ("20-64", p["age_band"])]
            count = sum(p["labour_status"] == "employed" for p in of_band)
            assert by_age[band] == {"count": count, "of": len(of_band),
                                    "share_percent": case.tool.share_percent(count, len(of_band))}
    assert sum(line["population"]["count"] for line in report["job_mix"] if line["sex"] == "both") > 50
    assert report["rows"]["dataset"]["aged_20_64_in_our_districts"] == {"Alpha Vale": 4, "Beta Ridge": 4}
    assert [line["dataset"] for line in report["employment_by_age"]] == [e["dataset"] for e in expected_employment()]


# ------------------------------------------------------------------------------------------------- missing files
@pytest.mark.parametrize("step", ["values", "check-maps", "compare"])
def test_a_missing_settings_file_of_the_tool_exits_3(case, step):
    case.ready().listed()
    case.config.unlink()
    refused(case.step(step), 3, step, str(case.config))
    assert not case.out.exists()


def test_a_settings_file_of_the_tool_that_is_a_folder_counts_as_missing(case):
    case.ready()
    case.config.unlink()
    case.config.mkdir()
    refused(case.values(), 3, "values", str(case.config))


def test_missing_settings_of_the_region_exit_3(case):
    case.ready().listed()
    case.region.unlink()
    refused(case.check_maps(), 3, "check-maps", str(case.region))


def test_a_missing_listing_exits_3(case):
    case.ready()
    refused(case.check_maps(), 3, "check-maps", str(case.listing))


@pytest.mark.parametrize("name", ["manifest.json", "persons.parquet", "inputs/settings.yaml"])
def test_a_missing_file_of_the_bundle_exits_3(case, name):
    case.ready()
    (case.bundle / name).unlink()
    refused(case.compare(), 3, "compare", name)
    assert not case.out.exists()


def test_a_missing_bundle_exits_3(case):
    case.data().settings()
    refused(case.compare(), 3, "compare", "manifest.json")
    assert not case.out.exists()


@pytest.mark.parametrize(("step", "place"), [
    ("check-maps", "the-listing"), ("check-maps", "the-regions-settings"), ("compare", "manifest.json"),
    ("compare", "inputs/settings.yaml"), ("compare", "persons.parquet"),
])
def test_a_folder_in_the_place_of_a_file_counts_as_a_missing_file_and_is_named(case, step, place):
    """Contract C3, last line: a path that exists and is not a file is a missing file (exit 3)."""
    case.ready().listed()
    path = {"the-listing": case.listing, "the-regions-settings": case.region}.get(place) or case.bundle / place
    path.unlink()
    path.mkdir()
    refused(case.step(step), 3, step, str(path))
    assert not case.out.exists() and path.is_dir()


# ---------------------------------------------------------------------------------------------------------- --out
@pytest.mark.parametrize("step", ["values", "compare"])
def test_an_out_that_is_not_empty_is_refused(case, step):
    case.ready()
    case.out.mkdir()
    (case.out / "INVENTED-earlier-file").write_text("INVENTED", encoding="utf-8")
    refused(case.step(step), 2, step, str(case.out))
    assert [p.name for p in case.out.iterdir()] == ["INVENTED-earlier-file"]


@pytest.mark.parametrize("step", ["values", "compare"])
def test_an_out_that_is_an_empty_folder_or_a_deep_absent_one_is_used(case, step):
    case.ready()
    case.out.mkdir()
    assert case.step(step)[0] == 0 and len(list(case.out.iterdir())) == (1 if step == "values" else 2)
    case.out = case.tmp / "absent" / "deeper" / "out"
    assert case.step(step)[0] == 0 and len(list(case.out.iterdir())) == (1 if step == "values" else 2)


@pytest.mark.parametrize("step", ["values", "compare"])
def test_an_out_inside_the_datasets_folder_is_refused(case, step):
    case.ready()
    before = tree(case.dataset)
    refused(case.run(*_argv(case, step, case.dataset / "INVENTED-new" / "out")), 2, step, "INVENTED-new")
    refused(case.run(*_argv(case, step, case.dataset / "data" / ".." / "out-2")), 2, step, "out-2")
    assert tree(case.dataset) == before


def test_an_out_inside_the_bundle_is_refused(case):
    case.ready()
    before = tree(case.bundle)
    refused(case.compare(case.bundle / "INVENTED-new"), 2, "compare", "INVENTED-new")
    refused(case.compare(case.bundle / "inputs" / "INVENTED-new"), 2, "compare", "INVENTED-new")
    assert tree(case.bundle) == before


def _argv(case, step, out):
    bundle = ("--bundle", case.bundle) if step == "compare" else ()
    return (step, "--config", case.config, "--dataset", case.dataset, *bundle, "--out", out)


@pytest.mark.parametrize(("step", "inside"), [("values", "dataset"), ("compare", "dataset"), ("compare", "bundle")])
def test_an_out_that_reaches_the_dataset_or_the_bundle_through_a_symbolic_link_is_refused(case, step, inside):
    """Reading (g): judged on resolved paths."""
    case.ready()
    target = case.dataset if inside == "dataset" else case.bundle
    link = case.tmp / "INVENTED-link"
    link.symlink_to(target, target_is_directory=True)
    before = tree(target)
    refused(case.run(*_argv(case, step, link / "out")), 2, step, "INVENTED-link")
    assert tree(target) == before
    (target / "INVENTED-empty").mkdir()  # an empty folder inside: still refused, through a link of its own
    other = case.tmp / "INVENTED-link-2"
    other.symlink_to(target / "INVENTED-empty", target_is_directory=True)
    refused(case.run(*_argv(case, step, other)), 2, step, "INVENTED-link-2")
    assert list((target / "INVENTED-empty").iterdir()) == []


@pytest.mark.parametrize("step", ["values", "compare"])
def test_an_out_that_is_a_file_is_refused_with_exit_2(case, step):
    """U8."""
    case.ready()
    case.out.write_text("INVENTED", encoding="utf-8")
    refused(case.step(step), 2, step, str(case.out))
    assert case.out.read_text(encoding="utf-8") == "INVENTED"


@pytest.mark.parametrize("step", ["values", "compare"])
def test_an_out_that_is_a_dangling_symbolic_link_is_refused_with_exit_2_and_nothing_is_created(case, step):
    """U8: a link whose target is absent exists as a link and is no folder; the tool creates nothing through it."""
    case.ready()
    target = case.tmp / "INVENTED-absent-target"
    case.out.symlink_to(target, target_is_directory=True)
    err = refused(case.step(step), 2, step, str(case.out))
    assert err == f"pop_crosscheck {step}: --out {case.out}: exists and is not a folder\n"
    assert case.out.is_symlink() and not target.exists()


# ---------------------------------------------------------------------------------------------- a write that fails
def _failing_writer(tool, monkeypatch, fail_on):
    """Replace the tool's one writer: the write number `fail_on` (from 1) fails, as a full disk would."""
    real, seen = tool._write_bytes, []

    def write(path, data):
        seen.append(Path(path))
        if len(seen) == fail_on:
            raise OSError(28, "INVENTED: no space left on device")
        real(path, data)

    monkeypatch.setattr(tool, "_write_bytes", write)
    return seen


def test_a_listing_that_cannot_be_written_exits_6_and_leaves_nothing(case, tool, monkeypatch):
    case.ready()
    before = tree(case.tmp)
    seen = _failing_writer(tool, monkeypatch, 1)
    refused(case.values(case.tmp / "absent" / "deeper" / "out"), 6, "values", "crosscheck-values.json")
    assert [p.name for p in seen] == ["crosscheck-values.json"]
    assert seen[0].parent == case.tmp / "absent" / "deeper" / "out"  # the folders were there when the write failed
    assert not (case.tmp / "absent").exists()  # the parent folders this run created are gone too, not only --out
    assert tree(case.tmp) == before


@pytest.mark.parametrize("fail_on", [1, 2])
def test_a_report_that_cannot_be_written_into_a_deep_absent_out_exits_6_and_every_folder_this_run_made_is_gone(
        case, tool, monkeypatch, fail_on):
    """U9: `compare` into an --out three folders deep, none of which exists. After the failed write the file that
    was written, --out and both parents this run created are gone; the folder that was there before stays."""
    case.ready()
    before = tree(case.tmp)
    seen = _failing_writer(tool, monkeypatch, fail_on)
    refused(case.compare(case.tmp / "absent" / "deeper" / "out"), 6, "compare", seen[-1].name if seen else "none")
    assert len(seen) == fail_on and all(p.parent == case.tmp / "absent" / "deeper" / "out" for p in seen)
    assert not (case.tmp / "absent").exists() and case.tmp.is_dir()
    assert tree(case.tmp) == before


@pytest.mark.parametrize("fail_on", [1, 2])
def test_a_report_that_cannot_be_written_exits_6_and_what_was_written_is_removed(case, tool, monkeypatch, fail_on):
    case.ready()
    seen = _failing_writer(tool, monkeypatch, fail_on)
    refused(case.compare(), 6, "compare", seen[-1].name if seen else "crosscheck")
    assert len(seen) == fail_on and {p.name for p in seen} <= {"crosscheck.json", "crosscheck.md"}
    assert not case.out.exists()  # this run created it: the first file and the folder are gone


def test_after_a_failed_write_a_folder_that_was_there_before_stays_and_is_empty(case, tool, monkeypatch):
    case.ready()
    case.out.mkdir()
    seen = _failing_writer(tool, monkeypatch, 2)
    refused(case.compare(), 6, "compare", seen[-1].name if seen else "crosscheck")
    assert case.out.is_dir() and list(case.out.iterdir()) == []


@pytest.mark.parametrize("step", ["values", "compare"])
def test_an_out_that_cannot_be_created_exits_6(case, step):
    """U9, with no injection: the parent of --out is a file."""
    case.ready()
    blocker = case.tmp / "INVENTED-a-file"
    blocker.write_text("INVENTED", encoding="utf-8")
    refused(case.run(*_argv(case, step, blocker / "out")), 6, step, "INVENTED-a-file")
    assert blocker.read_text(encoding="utf-8") == "INVENTED"


# --------------------------------------------------------------------------- failures the failure table does not list
@pytest.mark.parametrize("argv", [
    [], ["INVENTED-step"], ["values"], ["values", "--config", "x", "--dataset", "y"],
    ["values", "--config", "x", "--dataset", "y", "--out", "z", "--INVENTED-argument", "1"],
    ["values", "--config", "x", "--dataset", "y", "--out", "z", "--bundle", "b"],
    ["check-maps", "--config", "x", "--settings", "y"], ["check-maps", "--config", "x", "--dataset", "d"],
    ["compare", "--config", "x", "--dataset", "y", "--out", "z"],
], ids=lambda argv: " ".join(argv) or "no-arguments")
def test_a_usage_error_exits_2_with_one_message(case, argv):
    """U1."""
    err = refused(case.run(*argv), 2, None)
    assert err.count("\n") == 1 and not list(case.tmp.iterdir())


def test_help_returns_0(case):
    code, out, err = case.run("--help")
    assert code == 0 and err == "" and all(step in out for step in ("values", "check-maps", "compare"))
    code, out, err = case.run("compare", "--help")
    assert code == 0 and err == "" and all(arg in out for arg in ("--config", "--dataset", "--bundle", "--out"))


def _shape(change):
    def apply(settings):
        change(settings)
    return apply


SHAPES = {
    "a-list-at-the-top": lambda s: (s.clear(), s.update(INVENTED=[1])),
    "a-further-key-at-the-top": lambda s: s.update(INVENTED_key=1),
    "no-maps": lambda s: s.pop("maps"),
    "a-further-key-in-dataset": lambda s: s["dataset"].update(INVENTED_key="x"),
    "a-version-that-is-a-number": lambda s: s["dataset"].update(version=1.0),
    "an-empty-name": lambda s: s["dataset"].update(name=""),
    "two-files": lambda s: s["dataset"]["files"].pop(),
    "four-files": lambda s: s["dataset"]["files"].append(dict(s["dataset"]["files"][0])),
    "files-that-are-a-mapping": lambda s: s["dataset"].update(files={"path": "x"}),
    "a-further-key-in-a-file": lambda s: s["dataset"]["files"][0].update(INVENTED_key=1),
    "a-path-that-climbs": lambda s: s["dataset"]["files"][0].update(path="../INVENTED.parquet"),
    "a-path-from-the-root": lambda s: s["dataset"]["files"][0].update(path="/INVENTED.parquet"),
    "bytes-that-are-text": lambda s: s["dataset"]["files"][0].update(bytes="12"),
    "bytes-that-are-true": lambda s: s["dataset"]["files"][0].update(bytes=True),
    "a-sha256-in-capitals": lambda s: s["dataset"]["files"][0].update(sha256="A" * 64),
    "a-sha256-of-63-digits": lambda s: s["dataset"]["files"][0].update(sha256="a" * 63),
    "a-map-that-is-a-mapping": lambda s: s["maps"].update(sex={F: "female"}),
    "a-fifth-map": lambda s: s["maps"].update(INVENTED_map=[]),
    "three-maps": lambda s: s["maps"].pop("occupation"),
}


@pytest.mark.parametrize("shape", SHAPES)
def test_a_settings_file_of_the_tool_that_is_not_of_its_shape_exits_2(case, shape):
    """U2."""
    case.ready().settings(change=SHAPES[shape])
    refused(case.values(), 2, "values", str(case.config))
    assert not case.out.exists()


@pytest.mark.parametrize("step", ["values", "check-maps", "compare"])
def test_a_settings_file_of_the_tool_that_is_not_yaml_exits_2(case, step):
    """U2."""
    case.ready().listed()
    case.config.write_text("dataset: [INVENTED\n  maps: }\n", encoding="utf-8")
    refused(case.step(step), 2, step, str(case.config))
    assert not case.out.exists()


ENTRIES = {
    "an-entry-that-is-text": ("sex", "INV-F"),
    "an-entry-without-to": ("sex", {"value": "INV-other"}),
    "an-entry-with-a-further-key": ("sex", {"value": "INV-other", "to": "male", "INVENTED_key": 1}),
    "a-value-that-is-a-number": ("labour_status", {"value": 7, "to": "employed"}),
    "a-value-that-is-true": ("occupation", {"value": True, "to": "managers"}),
    "a-target-that-is-null": ("occupation", {"value": "INV-other", "to": None}),
    "a-target-that-is-a-list": ("sex", {"value": "INV-other", "to": ["male"]}),
    "a-place-with-a-value-key": ("places", {"value": "INV-other", "to": "outside"}),
    "a-place-without-a-state": ("places", {"district": "INV-other", "to": "outside"}),
    "a-place-whose-district-is-a-number": ("places", {"state": ST, "district": 3, "to": "outside"}),
}


@pytest.mark.parametrize("entry", ENTRIES)
def test_a_map_entry_that_is_not_of_its_shape_exits_2_and_names_its_map(case, entry):
    """U3."""
    name, value = ENTRIES[entry]
    case.ready().settings(change=lambda s: s["maps"][name].append(value))
    refused(case.values(), 2, "values", f"maps.{name}")
    assert not case.out.exists()


@pytest.mark.parametrize("step", ["values", "check-maps", "compare"])
@pytest.mark.parametrize(("shape", "entry"), [("a-further-key-in-dataset", None), (None, "a-place-without-a-state")],
                         ids=["U2-a-further-key-in-dataset", "U3-a-place-without-a-state"])
def test_every_step_refuses_a_settings_file_and_a_map_entry_that_are_not_of_their_shape(case, step, shape, entry):
    """U2 and U3 on each of the three steps: all of them read the tool's settings file first."""
    case.ready().listed()
    if shape:
        case.settings(change=SHAPES[shape])
        refused(case.step(step), 2, step, str(case.config), "INVENTED_key")
    else:
        name, value = ENTRIES[entry]
        case.settings(change=lambda s: s["maps"][name].append(value))
        refused(case.step(step), 2, step, str(case.config), f"maps.{name}")
    assert not case.out.exists()


@pytest.mark.parametrize(("step", "part"), [("values", "read_dataset"), ("compare", "read_dataset"),
                                            ("compare", "cover"), ("check-maps", "cover")])
def test_an_unexpected_exception_inside_a_step_exits_1_with_one_message_that_holds_not_its_text(
        case, tool, monkeypatch, step, part):
    """Contract C1: `main` lets no exception out; and an exception's own text is never printed (it could quote a
    file). The step's part is replaced by one that raises; nothing is written. The code is 1: simkit's code for a
    bug of the tool itself (D22: one meaning per code), not 2, which means invalid input. Through `main` only:
    the real command line has no way to make a step raise without another tool file."""
    case.ready().listed()

    def fail(*args, **kwargs):
        raise RuntimeError(f"{MARKER} text")

    monkeypatch.setattr(tool, part, fail)
    err = refused(case.step(step), 1, step)
    assert re.fullmatch(re.escape(f"pop_crosscheck {step}: unexpected RuntimeError at line ") + r"[0-9]+"
                        + re.escape(" of pop_crosscheck.py\n"), err), err
    assert MARKER not in err and err.count("\n") == 1 and not case.out.exists()


REGIONS = {
    "not-yaml": "districts: [INVENTED\n  x: }\n",
    "no-districts": "note: INVENTED\nregion: inventia\n",
    "districts-that-are-text": "districts: INVENTED\n",
    "a-district-without-a-name": "districts:\n  - {name: Alpha Vale}\n  - {code: bet}\n",
    "a-name-that-is-a-number": "districts:\n  - {name: 7}\n",
    "a-list-at-the-top": "- INVENTED\n",
}


@pytest.mark.parametrize("region", REGIONS)
def test_settings_of_the_region_that_give_no_district_names_exit_2(case, region):
    """U4, on `check-maps` (--settings) and on `compare` (the bundle's inputs/settings.yaml, which matches its
    manifest)."""
    case.ready().listed()
    case.region.write_text(REGIONS[region], encoding="utf-8")
    refused(case.check_maps(), 2, "check-maps", str(case.region))
    (case.bundle / "inputs" / "settings.yaml").write_text(REGIONS[region], encoding="utf-8")
    write_manifest(case.bundle)
    refused(case.compare(), 2, "compare", "inputs/settings.yaml")
    assert not case.out.exists()


def _listing(change):
    def apply(case):
        listing = json.loads(case.listing.read_text(encoding="utf-8"))
        listing = change(listing) or listing
        case.listing.write_bytes(as_bundle_json(listing))
    return apply


LISTINGS = {
    "not-json": lambda case: case.listing.write_text("{INVENTED", encoding="utf-8"),
    "a-list": _listing(lambda d: [d]),
    "no-dataset": _listing(lambda d: d.pop("dataset") and None),
    "no-values": _listing(lambda d: d.pop("values") and None),
    "values-without-places": _listing(lambda d: d["values"].pop("places") and None),
    "values-without-the-pairs-of-status-and-occupation":
        _listing(lambda d: d["values"].pop("labour_status_occupation") and None),
    "a-value-without-its-rows": _listing(lambda d: d["values"]["sex"][0].pop("rows") and None),
    "a-place-without-its-district": _listing(lambda d: d["values"]["places"][0].pop("district") and None),
    "a-list-of-values-that-is-a-mapping": _listing(lambda d: d["values"].update(sex={F: 6})),
}


@pytest.mark.parametrize("listing", LISTINGS)
def test_a_listing_that_check_maps_cannot_use_exits_2(case, listing):
    """U5."""
    case.ready().listed()
    LISTINGS[listing](case)
    refused(case.check_maps(), 2, "check-maps", str(case.listing))


MANIFESTS = {
    "not-json": None,
    "a-list": lambda m: None,
    "no-region": lambda m: m.pop("region"),
    "no-version": lambda m: m.pop("version"),
    "no-sample-fraction": lambda m: m.pop("sample_fraction"),
    "a-sample-fraction-that-is-a-float": lambda m: m.update(sample_fraction=0.25),  # INVENTED; bundle.py: a text
    "a-sample-fraction-that-is-an-int": lambda m: m.update(sample_fraction=1),
    "a-sample-fraction-that-is-true": lambda m: m.update(sample_fraction=True),
    "a-sample-fraction-that-is-null": lambda m: m.update(sample_fraction=None),
    "a-sample-fraction-that-is-an-empty-text": lambda m: m.update(sample_fraction=""),
    "no-sha256": lambda m: m.pop("sha256"),
    "no-sha256-of-persons": lambda m: m["sha256"].pop("persons.parquet"),
    "no-sha256-of-the-settings": lambda m: m["sha256"].pop("inputs/settings.yaml"),
}


@pytest.mark.parametrize("manifest", MANIFESTS)
def test_a_manifest_that_compare_cannot_use_exits_2(case, manifest):
    """U6. `sample_fraction` must be a non-empty text, as sim/simkit/pop/bundle.py writes it: a number, a bool, a
    null, an empty text or no key at all is named as lacking."""
    case.ready()
    path = case.bundle / "manifest.json"
    if manifest == "not-json":
        path.write_text("{INVENTED", encoding="utf-8")
    elif manifest == "a-list":
        path.write_bytes(as_bundle_json([json.loads(path.read_text(encoding="utf-8"))]))
    else:
        write_manifest(case.bundle, change=MANIFESTS[manifest])
    err = refused(case.compare(), 2, "compare", "manifest.json")
    if "sample-fraction" in manifest:
        assert err == f"pop_crosscheck compare: {case.bundle / 'manifest.json'}: lacks sample_fraction\n"
    assert not case.out.exists()


# ------------------------------------------------------------------------------------------ the real command line
def _command(*argv):
    return subprocess.run([sys.executable, str(TOOL), *map(str, argv)], capture_output=True, text=True, timeout=120,
                          encoding="utf-8", cwd=str(ROOT))


def test_the_command_line_runs_the_three_steps_and_exits_0(case):
    case.ready()
    run = _command("values", "--config", case.config, "--dataset", case.dataset, "--out", case.listing.parent)
    assert (run.returncode, run.stderr) == (0, "")
    assert run.stdout == "pop_crosscheck values: wrote crosscheck-values.json (12 rows in 3 files)\n"
    run = _command("check-maps", "--config", case.config, "--settings", case.region, "--values", case.listing)
    assert (run.returncode, run.stdout, run.stderr) == (0, "pop_crosscheck check-maps: the maps cover the listing\n",
                                                        "")
    run = _command("compare", "--config", case.config, "--dataset", case.dataset, "--bundle", case.bundle, "--out",
                   case.out)
    assert (run.returncode, run.stdout, run.stderr) == (
        0, "pop_crosscheck compare: wrote crosscheck.json and crosscheck.md\n", "")
    assert case.report()["employment_by_age"] == expected_employment()


def test_the_command_line_exits_with_the_failures_code_and_prints_no_traceback(case):
    case.ready()
    (case.dataset / PATHS[1]).unlink()
    run = _command("compare", "--config", case.config, "--dataset", case.dataset, "--bundle", case.bundle, "--out",
                   case.out)
    refused((run.returncode, run.stdout, run.stderr), 3, "compare", PATHS[1])
    case.data().settings(_without("sex", 0))
    run = _command("compare", "--config", case.config, "--dataset", case.dataset, "--bundle", case.bundle, "--out",
                   case.out)
    refused((run.returncode, run.stdout, run.stderr), 2, "compare", "maps.sex", f"{j(F)} (6 rows)")
    case.settings()
    run = _command("compare", "--config", case.config, "--dataset", case.dataset, "--bundle", case.bundle, "--out",
                   case.tmp / "tool-settings.yaml" / "out")
    refused((run.returncode, run.stdout, run.stderr), 6, "compare", "tool-settings.yaml")
    assert not case.out.exists()


def test_the_command_line_exits_2_on_a_usage_error_and_0_on_help(case):
    run = _command("INVENTED-step")
    refused((run.returncode, run.stdout, run.stderr), 2, None)
    run = _command("--help")
    assert run.returncode == 0 and run.stderr == "" and "check-maps" in run.stdout


# ---------------------------------------------------------------------------------------------- not in the repository
def test_the_committed_settings_file_holds_the_values_of_requirements_r7_and_four_empty_maps(case):
    committed = yaml.safe_load(COMMITTED.read_text(encoding="utf-8"))
    assert committed == {"dataset": R7, "maps": {"sex": [], "places": [], "labour_status": [], "occupation": []}}
    assert list(committed["dataset"]) == ["name", "version", "by", "licence", "url", "commit", "files"]
    assert list(committed["maps"]) == ["sex", "places", "labour_status", "occupation"]
    assert isinstance(committed["dataset"]["version"], str)
    # and the tool takes it: with no file of the dataset the run stops at the first of them, never at the settings
    refused(case.run("values", "--config", COMMITTED, "--dataset", case.tmp / "INVENTED-empty", "--out", case.out),
            3, "values", R7["files"][0]["path"])
    assert not case.out.exists()


def test_the_sources_file_has_no_entry_with_the_datasets_url_or_one_of_its_hashes():
    if not (ROOT / "scenarios").is_dir():
        pytest.skip("needs the repository's scenarios/ (the image has sim/ only)")
    text = (ROOT / "scenarios" / "population" / "sources.yaml").read_text(encoding="utf-8").lower()
    assert len(text) > 1000 and "sha256" in text
    for needle in (R7["url"], "huggingface.co", "nemotron", R7["commit"], *(f["sha256"] for f in R7["files"]),
                   *(Path(f["path"]).name for f in R7["files"])):
        assert needle.lower() not in text, needle


def test_no_file_under_sim_simkit_names_the_tool_its_settings_file_or_the_dataset():
    package = ROOT / "sim" / "simkit"
    files = [p for p in package.rglob("*") if p.is_file() and p.suffix != ".pyc"]
    assert len(files) > 30 and (package / "pop" / "cli.py") in files
    for path in files:
        data = path.read_bytes().lower()
        for needle in (b"pop_crosscheck", b"crosscheck", b"nemotron", b"huggingface", R7["commit"].encode()):
            assert needle not in data, f"{path.relative_to(ROOT)} names {needle.decode()}"


def test_no_file_of_the_checkout_has_the_size_and_the_sha256_of_one_of_the_three(tmp_path):
    assert files_with_a_pin(ROOT, R7["files"]) == []
    # the walk itself can find one: an INVENTED file, pinned here, beside one of the same size and other bytes
    (tmp_path / "deep" / "er").mkdir(parents=True)
    (tmp_path / "deep" / "er" / "INVENTED.bin").write_bytes(b"INVENTED bytes")
    (tmp_path / "deep" / "same-size.bin").write_bytes(b"invented BYTES")
    (tmp_path / "link").symlink_to(tmp_path / "deep" / "er" / "INVENTED.bin")
    pin = {"bytes": 14, "sha256": hashlib.sha256(b"INVENTED bytes").hexdigest()}
    assert files_with_a_pin(tmp_path, [R7["files"][0], pin]) == [(tmp_path / "deep" / "er" / "INVENTED.bin").as_posix()]
