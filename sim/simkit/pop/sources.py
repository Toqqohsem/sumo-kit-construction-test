"""Import of the published tables (M5a design §4-§5; R1).

Hashes first (R1.2); then each table through its shape's reader; then the forbidden columns go (R1.3); then the
settings' name map picks each district's row (R1.5), or the state row where the settings send it there (R1.6, D4).
Every published figure becomes a Decimal from its printed form, never a float.
"""

import csv
import datetime as dt
import hashlib
import re
from dataclasses import dataclass, field
from decimal import Decimal
from pathlib import Path

from simkit.errors import InputAccessDenied, InputUnreadable, InvalidInput, MissingInput
from simkit.pop import AGE_BANDS, LABOUR_STATUSES, SEXES
from simkit.pop.config import Settings, SourceEntry, SourcesFile, check_against_sources

FORBIDDEN_TOKENS = {"ethnic", "ethnicity", "race", "religion", "religious", "name", "names", "bangsa", "kaum", "etnik",
                    "agama", "nama",
                    # beyond design §5.3's list, for R1.3's "every other column whose name is about race or a
                    # person's name": plurals and compounds the token split cannot see (docs/50)
                    "races", "racial", "surname", "surnames", "fullname", "firstname", "lastname", "forename",
                    "forenames"}
FORBIDDEN_PREFIXES = ("ethnic", "religio")
_CAMEL = re.compile(r"(?<=[a-z0-9])(?=[A-Z])")
_SPLIT = re.compile(r"[_\-\s]+")

# Columns each shape needs, with the kind of value. "date" accepts a date or an ISO string; "num" an int or a float.
SHAPES: dict[str, dict[str, str]] = {
    "population_district": {"date": "date", "state": "str", "district": "str", "sex": "str", "age": "str",
                            "ethnicity": "str", "population": "num"},
    "lfs_district": {"date": "date", "state": "str", "district": "str", "lf_employed": "num", "lf_unemployed": "num",
                     "lf_outside": "num"},
    "lfs_state_sex": {"date": "date", "state": "str", "sex": "str", "lf_employed": "num", "lf_unemployed": "num",
                      "lf_outside": "num"},
    "employment_sector": {"date": "date", "sector": "str", "sex": "str", "proportion": "num"},
    "wages_occupation": {"date": "date", "sex": "str", "occupation": "str", "recipients": "num"},
    "hh_income": {"date": "date", "income_mean": "num", "income_median": "num"},
    "hh_poverty": {"date": "date", "poverty_absolute": "num", "poverty_relative": "num"},
    "transcribed": {"district": "str", "measure": "str", "value": "num", "unit": "str"},
}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(1 << 20):
            h.update(chunk)
    return h.hexdigest()


def tokens(column: str) -> list[str]:
    return [t.lower() for t in _SPLIT.split(_CAMEL.sub("_", column)) if t]


def is_forbidden(column: str) -> bool:
    """A column about ethnicity, race, religion or a person's name, in English or Malay (R1.3; design §5)."""
    return any(t in FORBIDDEN_TOKENS or t.startswith(FORBIDDEN_PREFIXES) for t in tokens(column))


def decimal_of(value) -> Decimal:
    """A published figure as a Decimal from its printed form; NaN and infinities are refused (exit 2)."""
    if isinstance(value, bool):
        raise InvalidInput(f"{value!r} is not a number")
    if isinstance(value, int):
        d = Decimal(value)
    elif isinstance(value, float):
        d = Decimal(repr(value))
    elif isinstance(value, Decimal):
        d = value
    else:
        try:
            d = Decimal(str(value).strip())
        except Exception as exc:  # decimal.InvalidOperation and friends
            raise InvalidInput(f"{value!r} is not a number") from exc
    if not d.is_finite():
        raise InvalidInput(f"{value!r} is not a finite number")
    return d


def year_of(value) -> int:
    if isinstance(value, (dt.date, dt.datetime)):
        return value.year
    text = str(value)
    if not re.match(r"^\d{4}", text):
        raise InvalidInput(f"{value!r} is not a date")
    return int(text[:4])


LABOUR_KEYS = LABOUR_STATUSES  # lf_employed, lf_unemployed, lf_outside


# ---------------------------------------------------------------- reading


@dataclass
class Table:
    source_id: str
    columns: dict[str, list]
    dropped: list[str] = field(default_factory=list)


def _read_raw(path: Path, shape: str) -> dict[str, list]:
    if path.suffix == ".parquet":
        import pyarrow.parquet as pq

        table = pq.read_table(path)
        names = table.column_names
        repeated = sorted(n for n in set(names) if names.count(n) > 1)
        if repeated:
            raise InvalidInput(f"{path.name}: repeated column names {repeated}")
        return table.to_pydict()
    if path.suffix == ".csv":
        # utf-8-sig: a spreadsheet's "CSV UTF-8" starts with a byte-order mark, which would rename the first column
        try:
            with open(path, encoding="utf-8-sig", newline="") as f:
                rows = [r for r in csv.reader(line for line in f if not line.startswith("#")) if r]
        except UnicodeDecodeError as exc:  # raised while the file is iterated, not at `open`
            raise InvalidInput(f"{path.name} is not UTF-8 text: {exc}") from exc
        if not rows:
            raise InvalidInput(f"{path.name} is empty")
        header, body = rows[0], rows[1:]
        if len(header) != len(set(header)):
            raise InvalidInput(f"{path.name}: repeated column names in the header {header}")
        for n, r in enumerate(body, start=2):
            if len(r) != len(header):
                raise InvalidInput(f"{path.name}: data row {n - 1} has {len(r)} fields, the header {len(header)}")
        return {h: [r[i] for r in body] for i, h in enumerate(header)}
    raise InvalidInput(f"{path.name}: only .parquet and .csv sources are read")


def _filter_forbidden(cols: dict[str, list]) -> tuple[dict[str, list], list[str]]:
    """Keep only the `overall` ethnicity rows, then drop the forbidden columns (R1.3; design §5.3)."""
    dropped: list[str] = []
    if "ethnicity" in cols:
        keep = [i for i, v in enumerate(cols["ethnicity"]) if v == "overall"]
        cols = {k: [v[i] for i in keep] for k, v in cols.items()}
        del cols["ethnicity"]
        dropped.append("ethnicity")
    for name in sorted(cols):
        if is_forbidden(name):
            del cols[name]
            dropped.append(name)
    return cols, dropped


def read_table(entry: SourceEntry, path: Path) -> Table:
    """Read, drop the forbidden columns, and check the shape's columns and every value (R1.3, R1.4; design §5)."""
    raw = _read_raw(path, entry.shape)
    if "ethnicity" in SHAPES[entry.shape] and "ethnicity" not in raw:
        # Without the exact column the `overall` filter cannot run, and every group's rows would survive (R1.3).
        raise InvalidInput(f"source {entry.id} ({path.name}) lacks columns ['ethnicity'] (R1.3, R1.4)")
    cols, dropped = _filter_forbidden(raw)
    need = {k: v for k, v in SHAPES[entry.shape].items() if k != "ethnicity"}
    missing = sorted(set(need) - set(cols))
    if missing:
        raise InvalidInput(f"source {entry.id} ({path.name}) lacks columns {missing} (R1.4)")
    for name, kind in need.items():
        for v in cols[name]:
            if v is None:
                continue
            ok = {"str": isinstance(v, str),
                  "num": isinstance(v, (int, float, Decimal)) and not isinstance(v, bool) or _numeric_text(v),
                  "date": isinstance(v, (dt.date, dt.datetime)) or (isinstance(v, str) and re.match(r"^\d{4}-", v))}
            if not ok[kind]:
                raise InvalidInput(f"source {entry.id}: column {name} holds {v!r}, not a {kind} (R1.4)")
    # NaN, infinite and negative figures are refused where a figure is used (`figure`), not table-wide: a gap in a
    # district or year this build never reads must not stop it.
    return Table(entry.id, cols, dropped)


def figure(row: dict, column: str, where: str) -> Decimal:
    """A published figure the build uses: finite and not negative, or exit 2 naming the table and row."""
    try:
        d = decimal_of(row[column])
    except InvalidInput as exc:
        raise InvalidInput(f"{where}: {column} {exc}") from exc
    if d < 0:
        raise InvalidInput(f"{where}: {column} is {d}; a published count, share or income is not negative")
    return d


def _numeric_text(v) -> bool:
    return isinstance(v, str) and re.match(r"^-?\d+(\.\d+)?$", v.strip()) is not None


def rows(table: Table):
    names = sorted(table.columns)
    n = len(table.columns[names[0]]) if names else 0
    for i in range(n):
        yield {k: table.columns[k][i] for k in names}


# ---------------------------------------------------------------- hashes (R1.2)


def verify(settings: Settings, sources: SourcesFile, base: Path) -> dict[str, Path]:
    """{source id: path} for every source the settings use, each hash-checked."""
    check_against_sources(settings, sources)
    known = sources.by_id()
    paths = {}
    for sid in sorted(settings.source_ids()):
        entry = known[sid]
        path = base / entry.file
        if entry.sha256 is None:
            raise InvalidInput(f"source {sid}: no pinned sha256 in the sources file (R1.2)")
        if entry.transcribed is not None and entry.transcribed.document_sha256 is None:
            raise InvalidInput(f"source {sid}: a transcription needs the document_sha256 of the published file it "
                               f"was read from, which proves the edition (design §4)")
        if not path.is_file():
            raise MissingInput(f"source {sid}: file {path} not found")
        try:
            got = sha256_file(path)
        except PermissionError as exc:
            raise InputAccessDenied(f"source {sid}: file {path} cannot be read: {exc.strerror or exc}") from exc
        except OSError as exc:  # an I/O error, a file that went away after the `is_file()` check
            raise InputUnreadable(f"source {sid}: file {path} cannot be read: {exc.strerror or exc}") from exc
        if got != entry.sha256:
            raise InvalidInput(f"source {sid}: {path.name} has sha256 {got}, the sources file pins "
                               f"{entry.sha256} (R1.2)")
        paths[sid] = path
    return paths


# ---------------------------------------------------------------- the imported figures


@dataclass
class Imported:
    persons: dict[str, dict]  # district -> {"cells": {(sex, band): thousands}, "total": thousands}
    labour: dict[str, dict[str, Decimal]]  # district -> {employed, unemployed, outside}: thousands
    labour_sex: dict[str, dict[str, dict[str, Decimal]]]  # district -> {sex: {status: thousands}} (its state's)
    sector: dict[str, dict[str, Decimal]]  # sex -> {sector: share of 1}
    occupation: dict[str, dict[str, Decimal]]  # sex -> {occupation: recipients}
    income: dict[str, tuple[Decimal, Decimal]]  # district -> (mean, median), RM per month
    poverty: dict[str, tuple[Decimal, Decimal]]  # district -> (absolute, relative), percent of households
    national_income: tuple[Decimal, Decimal]
    vehicles: dict[str, tuple[Decimal, Decimal]]  # district -> (car, motorcycle), share of 1
    household_size: dict[str, Decimal]  # district -> persons
    dropped: dict[str, list[str]]
    substitutions: dict[str, dict[str, str]]  # attribute -> {district: state source}


def _filter(table: Table, **want) -> list[dict]:
    out = []
    for r in rows(table):
        ok = True
        for k, v in want.items():
            if k == "year":
                if year_of(r["date"]) != v:
                    ok = False
                    break
            elif r.get(k) != v:
                ok = False
                break
        if ok:
            out.append(r)
    return out


def _one(found: list[dict], what: str) -> dict:
    if not found:
        raise InvalidInput(f"{what}: no row (R1.4)")
    if len(found) > 1:
        raise InvalidInput(f"{what}: {len(found)} rows, expected one")
    return found[0]


def _shares_from_percent(values: dict[str, Decimal], what: str) -> dict[str, Decimal]:
    """Percent shares to shares of 1, after checking they sum to 100 within their printing bound (design §5.6)."""
    decimals = max((-v.as_tuple().exponent if v.as_tuple().exponent < 0 else 0) for v in values.values())
    bound = Decimal("0.5") * Decimal(10) ** -decimals * len(values)
    total = sum(values.values())
    if abs(total - 100) > bound:
        raise InvalidInput(f"{what}: shares sum to {total}, not 100 within {bound}")
    return {k: v / total for k, v in sorted(values.items())}


def load(settings: Settings, sources: SourcesFile, base: Path) -> Imported:
    paths = verify(settings, sources, base)
    known = sources.by_id()
    tables: dict[str, Table] = {sid: read_table(known[sid], path) for sid, path in paths.items()}
    dropped = {sid: t.dropped for sid, t in tables.items() if t.dropped}
    A = settings.attributes
    subs: dict[str, dict[str, str]] = {}

    def sub(attr: str, district: str, state_source: str) -> None:
        subs.setdefault(attr, {})[district] = state_source

    # persons (D2)
    persons = {}
    a = A["persons"]
    for d in settings.districts:
        spelled = d.spelling(a.source, a.year)
        rs = _filter(tables[a.source], district=spelled, year=a.year)
        if not rs:
            raise InvalidInput(f"{a.source}: no rows for district {spelled!r} ({d.name}) in {a.year} (R1.4)")
        cells = {}
        total = None
        seen = set()
        for r in rs:
            key = (r["sex"], r["age"])
            if key in seen:  # two rows for one cell: the table is not what the reader expects (R1.4)
                raise InvalidInput(f"{a.source}: {spelled} {a.year} has more than one row for sex {r['sex']} age "
                                   f"{r['age']}")
            seen.add(key)
            v = figure(r, "population", f"{a.source} {spelled} {a.year} {r['sex']} {r['age']}")
            if v.as_tuple().exponent < -1:
                raise InvalidInput(f"{a.source}: {spelled} {r['sex']} {r['age']} has more than one decimal: {v}")
            if r["sex"] in SEXES and r["age"] in AGE_BANDS:
                cells[(r["sex"], r["age"])] = v
            elif r["sex"] == "both" and r["age"] == "overall":
                total = v
        missing = [(s, b) for s in SEXES for b in AGE_BANDS if (s, b) not in cells]
        if missing or total is None:
            raise InvalidInput(f"{a.source}: {spelled} {a.year} lacks cells {missing[:4]} or its total row (R1.4)")
        persons[d.name] = {"cells": cells, "total": total}

    # labour (D9): district shares, and the state's sex split
    a = A["labour"]
    labour, labour_sex = {}, {}
    for d in settings.districts:
        sex_rows = _filter(tables[a.state_source], state=d.state, year=a.year)
        by_sex = {}
        for r in sex_rows:
            if r["sex"] in by_sex:
                raise InvalidInput(f"{a.state_source}: state {d.state!r} {a.year} has more than one {r['sex']} row")
            where = f"{a.state_source} {d.state} {a.year} {r['sex']}"
            by_sex[r["sex"]] = {k: figure(r, f"lf_{k}", where) for k in LABOUR_KEYS}
        if not all(s in by_sex for s in SEXES):
            raise InvalidInput(f"{a.state_source}: state {d.state!r} lacks male and female rows for {a.year} (R1.4)")
        labour_sex[d.name] = {s: by_sex[s] for s in SEXES}
        if "labour" in d.state_tables:
            both = by_sex.get("both") or {k: by_sex["female"][k] + by_sex["male"][k] for k in by_sex["female"]}
            labour[d.name] = both
            sub("labour", d.name, a.state_source)
        else:
            spelled = d.spelling(a.source, a.year)
            r = _one(_filter(tables[a.source], district=spelled, year=a.year), f"{a.source} {spelled} {a.year}")
            labour[d.name] = {k: figure(r, f"lf_{k}", f"{a.source} {spelled} {a.year}") for k in LABOUR_KEYS}

    # sector and occupation (D10): national, by sex
    a = A["sector"]
    sector = {}
    for s in SEXES:
        vals = _unique(_filter(tables[a.source], sex=s, year=a.year), "sector", "proportion",
                       f"{a.source} {s} {a.year}")
        if not vals:
            raise InvalidInput(f"{a.source}: no rows for sex {s} in {a.year} (R1.4)")
        sector[s] = _shares_from_percent(vals, f"{a.source} {s} {a.year}")
    a = A["occupation"]
    occupation = {}
    for s in SEXES:
        vals = _unique([r for r in _filter(tables[a.source], sex=s, year=a.year) if r["occupation"] != "overall"],
                       "occupation", "recipients", f"{a.source} {s} {a.year}")
        if not vals or sum(vals.values()) <= 0:
            raise InvalidInput(f"{a.source}: no occupations for sex {s} in {a.year} (R1.4)")
        occupation[s] = dict(sorted(vals.items()))

    # income and poverty, with state substitutions (D4)
    def per_district(attr: str, cols: tuple[str, str]) -> dict[str, tuple[Decimal, Decimal]]:
        a = A[attr]
        out = {}
        for d in settings.districts:
            if attr in d.state_tables:
                r = _one(_filter(tables[a.state_source], state=d.state, year=a.year),
                         f"{a.state_source} {d.state} {a.year}")
                sub(attr, d.name, a.state_source)
            else:
                spelled = d.spelling(a.source, a.year)
                r = _one(_filter(tables[a.source], district=spelled, year=a.year), f"{a.source} {spelled} {a.year}")
            where = f"{attr} for {d.name} {a.year}"
            out[d.name] = (figure(r, cols[0], where), figure(r, cols[1], where))
        return out

    income = per_district("income", ("income_mean", "income_median"))
    poverty = per_district("poverty", ("poverty_absolute", "poverty_relative"))
    a = A["national_income"]
    r = _one(_filter(tables[a.source], year=a.year), f"{a.source} {a.year}")
    national = (figure(r, "income_mean", f"{a.source} {a.year}"), figure(r, "income_median", f"{a.source} {a.year}"))

    # transcribed: vehicles and household size
    def transcribed(attr: str, measure: str, unit: str) -> dict[str, Decimal]:
        a = A[attr]
        out = {}
        for d in settings.districts:
            spelled = d.spelling(a.source, a.year)
            r = _one(_filter_plain(tables[a.source], district=spelled, measure=measure),
                     f"{a.source} {spelled} {measure}")
            if r["unit"] != unit:
                raise InvalidInput(f"{a.source} {spelled} {measure}: unit {r['unit']!r}, expected {unit!r}")
            out[d.name] = figure(r, "value", f"{a.source} {spelled} {measure}")
        return out

    car = transcribed("vehicles", "households_owning_car", "percent_of_households")
    moto = transcribed("vehicles", "households_owning_motorcycle", "percent_of_households")
    for what, shares in (("car", car), ("motorcycle", moto)):
        for d, v in shares.items():
            if not (0 <= v <= 100):
                raise InvalidInput(f"{what} share for {d} is {v}%, outside 0-100")
    vehicles = {d: (car[d] / 100, moto[d] / 100) for d in car}
    size = transcribed("household_size", "average_household_size", "persons")

    return Imported(persons, labour, labour_sex, sector, occupation, income, poverty, national, vehicles, size,
                    dropped, subs)


def _filter_plain(table: Table, **want) -> list[dict]:
    return [r for r in rows(table) if all(r.get(k) == v for k, v in want.items())]


def _unique(found: list[dict], key: str, value: str, what: str) -> dict[str, Decimal]:
    """{category: figure}, refusing a category that appears twice: a silent last-row-wins would hide it (R1.4)."""
    out: dict[str, Decimal] = {}
    for r in found:
        if r[key] in out:
            raise InvalidInput(f"{what}: more than one row for {key} {r[key]!r}")
        out[r[key]] = figure(r, value, f"{what} {r[key]}")
    return out


# ---------------------------------------------------------------- inspect (for the Kiro task)


def inspect(path: Path, shape: str) -> dict:
    """Columns, years and the state and district names a table uses; no hash needed (design §1).

    The column list is printed even when the table does not fit its shape, the case the Kiro source task must report;
    `shape_error` then says what is wrong, and the command exits 2 after printing."""
    entry = SourceEntry(id="inspect", url="-", file=path.name, sha256=None, licence="-", publisher="-", shape=shape,
                        transcribed={"document": "-", "table": "-", "pages": "-"} if shape == "transcribed" else None)
    raw = _read_raw(path, shape)
    out = {"file": path.name, "sha256": sha256_file(path), "rows": len(next(iter(raw.values()), [])),
           "columns": sorted(raw)}
    try:
        table = read_table(entry, path)
        cols, out["dropped"] = table.columns, table.dropped
    except InvalidInput as exc:
        out["shape_error"] = str(exc)
        cols, out["dropped"] = _filter_forbidden(raw)  # names only; no forbidden column's values are printed
    if "date" in cols:
        try:
            out["years"] = sorted({year_of(v) for v in cols["date"] if v is not None})
        except InvalidInput as exc:
            out.setdefault("shape_error", str(exc))
    for name in ("state", "district", "sex", "age", "sector", "occupation", "measure"):
        if name in cols:
            out[name] = sorted({str(v) for v in cols[name]})
    return out
