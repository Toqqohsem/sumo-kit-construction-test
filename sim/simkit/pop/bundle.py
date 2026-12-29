"""The population bundle (M5a R4; D13; design §9).

inputs/population/<region>/<version>/
  households.parquet, persons.parquet, trips.parquet (only past the gate)
  manifest.json, lineage.json, checks.json, ATTRIBUTION.txt
  inputs/settings.yaml, inputs/sources.yaml, inputs/trip-model.yaml (when given)

The bundle is assembled in a temporary folder beside the target and renamed; an existing version is refused. The
manifest has no timestamps and no paths, so two builds of the same inputs from the same commit write the same bytes.
"""

import hashlib
import json
import os
import re
import shutil
import tempfile
from pathlib import Path

from simkit import __version__
from simkit.errors import InvalidInput, StoreWriteFailed
from simkit.pop.sources import sha256_file

VERSION = re.compile(r"([a-z]{3})-([0-9]{4})-v([1-9][0-9]*)", re.ASCII)  # fullmatch: no trailing newline
TRIP_ROW_GROUP = 1_000_000
PREFIX = ("inputs", "population")

COLUMNS = {
    "households": [("household_id", "string", False), ("district", "string", False), ("size", "int32", False),
                   ("income_rm_per_month", "int32", False), ("income_band", "string", True),
                   ("below_poverty_line", "bool", True), ("owns_car", "bool", False),
                   ("owns_motorcycle", "bool", False), ("home_lon", "float64", False), ("home_lat", "float64", False)],
    "persons": [("person_id", "string", False), ("household_id", "string", False), ("district", "string", False),
                ("sex", "string", False), ("age_band", "string", False), ("labour_status", "string", False),
                ("sector", "string", True), ("job", "string", True), ("driving_style", "string", True),
                ("route_familiarity", "string", True)],
    "trips": [("trip_id", "string", False), ("person_id", "string", False), ("trip_no", "int32", False),
              ("purpose", "string", False), ("mode", "string", False), ("origin_lon", "float64", False),
              ("origin_lat", "float64", False), ("origin_district", "string", False),
              ("destination_lon", "float64", False), ("destination_lat", "float64", False),
              ("destination_district", "string", False), ("depart_time", "float64", False),
              ("vehicle_class", "string", True)],
}


def check_version(version: str, region_code: str, data_year: int) -> None:
    """D13: <region code>-<data year>-v<N>, N from 1 with no leading zero (exit 2 otherwise)."""
    m = VERSION.fullmatch(version or "")
    if not m:
        raise InvalidInput(f"version {version!r} is not <3 letters>-<4-digit year>-v<N> (D13)")
    if m.group(1) != region_code or int(m.group(2)) != data_year:
        raise InvalidInput(f"version {version!r} must start {region_code}-{data_year}- (the settings' region code "
                           f"and data year; D13)")


def target(store: str, region: str, version: str) -> Path:
    if "://" in store:
        raise InvalidInput(f"--out {store!r} is a URL: the build writes a local folder only; Ahmad uploads (R6.1)")
    path = Path(store).joinpath(*PREFIX, region, version)
    if path.exists():
        raise InvalidInput(f"version {version} already exists at {path}: a change is a new version (R4.3)")
    return path


def code_sha256(package: Path | None = None) -> str:
    """The simkit code that shapes the bundle (design §9): every *.py file of simkit/pop, plus simkit/rng.py,
    simkit/timewin.py, simkit/outputs/rowhash.py, simkit/models.py, simkit/errors.py and simkit/__init__.py, and no
    other file. They are sorted by POSIX path relative to the simkit package, in code-point order; each adds that path
    in UTF-8, a newline, its length in bytes as a decimal number, a newline, then its bytes. Compiled .pyc files never
    count: their headers carry timestamps."""
    root = package or Path(__file__).resolve().parents[1]  # the simkit package
    singles = ("rng.py", "timewin.py", "outputs/rowhash.py", "models.py", "errors.py", "__init__.py")
    files = sorted([*(root / "pop").rglob("*.py"), *(root / name for name in singles)],
                   key=lambda p: p.relative_to(root).as_posix())
    h = hashlib.sha256()
    for p in files:
        data = p.read_bytes()
        h.update(p.relative_to(root).as_posix().encode("utf-8") + b"\n" + str(len(data)).encode("ascii") + b"\n")
        h.update(data)
    return h.hexdigest()


def dump_json(obj) -> bytes:
    """UTF-8 JSON with sorted keys, an indent of 2 and a final newline (design §9)."""
    return (json.dumps(obj, sort_keys=True, indent=2, ensure_ascii=False, allow_nan=False) + "\n").encode("utf-8")


def schema(table: str, lineage: dict[str, dict]):
    import pyarrow as pa

    from simkit.pop.lineage import text

    types = {"string": pa.string(), "int32": pa.int32(), "float64": pa.float64(), "bool": pa.bool_()}
    return pa.schema([pa.field(name, types[t], nullable=nullable,
                               metadata={"lineage": text(lineage[f"{table}.{name}"])})
                      for name, t, nullable in COLUMNS[table]])


class TableWriter:
    """One Parquet file, zstd, written a district at a time: one row group per district (trips: groups of at most
    1,000,000 rows)."""

    def __init__(self, path: Path, table: str, lineage: dict[str, dict]):
        import pyarrow.parquet as pq

        self.table = table
        self.path = path
        self.schema = schema(table, lineage)
        self.rows = 0
        self.writer = pq.ParquetWriter(path, self.schema, compression="zstd")

    def write(self, columns: dict) -> None:
        """Columns as lists, or as `array` arrays and bytearrays, which go to Arrow through their buffers without
        one Python object per value (design §10: memory)."""
        import pyarrow as pa

        n = len(next(iter(columns.values())))
        if n == 0:
            return
        arrays = [_arrow(columns[f.name], f.type) for f in self.schema]
        t = pa.Table.from_arrays(arrays, schema=self.schema)
        self.writer.write_table(t, row_group_size=TRIP_ROW_GROUP if self.table == "trips" else n)
        self.rows += n

    def close(self) -> None:
        self.writer.close()


def _arrow(values, target):
    """A column as an Arrow array of the schema's type. `array` and bytearray values are read from their buffers and
    cast with overflow checks; anything else goes through pa.array."""
    from array import array as pyarray

    import pyarrow as pa

    if isinstance(values, bytearray):
        return pa.Array.from_buffers(pa.uint8(), len(values), [None, pa.py_buffer(values)]).cast(target)
    if isinstance(values, pyarray):
        if values.typecode in "fd":
            source = {4: pa.float32(), 8: pa.float64()}[values.itemsize]
        else:
            bits = values.itemsize * 8
            source = getattr(pa, f"{'u' if values.typecode in 'BHILQ' else ''}int{bits}")()
        return pa.Array.from_buffers(source, len(values), [None, pa.py_buffer(values)]).cast(target)
    return pa.array(values, type=target)


def attribution(sources_used: list, polygons_network: str) -> str:
    lines = ["Population bundle: sources and licences (M5a R4.2).", ""]
    for s in sources_used:
        lines += [f"{s.id}: {s.publisher}", f"  licence: {s.licence}", f"  url: {s.url}"]
        if s.transcribed is not None:
            lines.append(f"  transcribed from: {s.transcribed.document}, table {s.transcribed.table}, "
                         f"pages {s.transcribed.pages}")
    lines += ["", f"District polygons (network {polygons_network}): (c) OpenStreetMap contributors, "
              "Open Database License (ODbL) 1.0, https://www.openstreetmap.org/copyright", ""]
    return "\n".join(lines)


def manifest(*, settings, version: str, polygons: dict, rows: dict, trips: dict, row_hashes: dict,
             files: dict) -> dict:
    return {"region": settings.region, "version": version, "data_year": settings.data_year, "seed": settings.seed,
            "sample_fraction": settings.sample_fraction, "simkit_version": __version__, "code_sha256": code_sha256(),
            "polygons": polygons, "rows": rows, "trips": {"written": trips["written"],
                                                          "reasons": sorted(trips["reasons"])},
            "row_hashes": row_hashes, "sha256": files}


def publish(staged: Path, final: Path) -> None:
    """Rename the staged bundle into place; refuse if the version appeared meanwhile (R4.3)."""
    if final.exists():
        raise InvalidInput(f"version {final.name} already exists at {final}: a change is a new version (R4.3)")
    try:
        final.parent.mkdir(parents=True, exist_ok=True)
        os.rename(staged, final)
    except OSError as exc:
        raise StoreWriteFailed(f"could not move the bundle into {final}: {exc}") from exc


def stage(final: Path) -> Path:
    try:
        final.parent.mkdir(parents=True, exist_ok=True)
        return Path(tempfile.mkdtemp(prefix=f".{final.name}.", dir=final.parent))
    except OSError as exc:
        raise StoreWriteFailed(f"could not create a folder beside {final}: {exc}") from exc


def discard(staged: Path) -> None:
    shutil.rmtree(staged, ignore_errors=True)


def file_hashes(folder: Path) -> dict[str, str]:
    return {p.relative_to(folder).as_posix(): sha256_file(p)
            for p in sorted(folder.rglob("*"), key=lambda p: p.relative_to(folder).as_posix())
            if p.is_file() and p.relative_to(folder).as_posix() != "manifest.json"}
