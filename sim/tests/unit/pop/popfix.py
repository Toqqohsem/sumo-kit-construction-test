"""Test helper: the invented synthetic region (M5a D7) laid out as the build reads real sources.

`region(tmp)` turns sim/tests/fixtures/pop/tables/*.csv into Parquet files in the published shapes, writes a
sources file with their SHA-256s, copies the polygons and settings with the polygons hash filled in, and returns the
settings path. Options plant the defects the tests need. Every value is invented; see the fixture README.
"""

import copy
import csv
import datetime as dt
import hashlib
import json
import shutil
from decimal import Decimal
from pathlib import Path

import yaml

FIX = Path(__file__).resolve().parents[2] / "fixtures" / "pop"
TABLES = FIX / "tables"
BANDS = ["0-4", "5-9", "10-14", "15-19", "20-24", "25-29", "30-34", "35-39", "40-44", "45-49", "50-54", "55-59",
         "60-64", "65-69", "70-74", "75-79", "80-84", "85+"]
STATE_OF = {"Alpha Vale": "Synth State", "W.P. Beta Ridge": "W.P. Beta Ridge"}


def _csv(name: str) -> list[dict]:
    with open(TABLES / name, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(line for line in f if not line.startswith("#")))


def _date(s: str) -> dt.date:
    return dt.date.fromisoformat(s)


def _sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def _write(path: Path, columns: dict[str, list], types: dict[str, str]) -> None:
    import pyarrow as pa
    import pyarrow.parquet as pq

    arrays = {}
    for k, v in columns.items():
        t = {"str": pa.string(), "date": pa.date32(), "f64": pa.float64(), "i64": pa.int64()}[types.get(k, "str")]
        arrays[k] = pa.array(v, type=t)
    pq.write_table(pa.table(arrays), path)


def _population(raise_total: dict[str, str] | None) -> tuple[dict[str, list], dict[str, str]]:
    cells: dict[tuple, Decimal] = {}
    for r in _csv("population_cells.csv"):
        cells[(r["district"], int(r["year"]), r["sex"], r["age"])] = Decimal(r["population"])
    cols = {k: [] for k in ("date", "state", "district", "sex", "age", "ethnicity", "population")}

    def add(d, y, sex, age, eth, v):
        for k, x in (("date", dt.date(y, 1, 1)), ("state", STATE_OF[d]), ("district", d), ("sex", sex), ("age", age),
                     ("ethnicity", eth), ("population", float(v))):
            cols[k].append(x)

    for d, y in sorted({(k[0], k[1]) for k in cells}):
        for sex in ("both", "female", "male"):
            for age in ["overall", *BANDS]:
                if sex == "both":
                    ages = BANDS if age == "overall" else [age]
                    v = sum(cells[(d, y, s, a)] for s in ("female", "male") for a in ages)
                    if age == "overall" and raise_total and d in raise_total and y == 2024:
                        v += Decimal(raise_total[d])
                elif age == "overall":
                    v = sum(cells[(d, y, sex, a)] for a in BANDS)
                else:
                    v = cells[(d, y, sex, age)]
                a_part = (v * Decimal("0.6")).quantize(Decimal("0.1"))
                add(d, y, sex, age, "overall", v)
                add(d, y, sex, age, "synthetic_a", a_part)  # invented stand-ins for the ethnicity breakdown
                add(d, y, sex, age, "synthetic_b", v - a_part)
    return cols, {"date": "date", "population": "f64"}


def _plain(name: str, types: dict[str, str]) -> tuple[dict[str, list], dict[str, str]]:
    rows = _csv(name)
    cols = {k: [] for k in rows[0]}
    for r in rows:
        for k, v in r.items():
            t = types.get(k, "str")
            cols[k].append(_date(v) if t == "date" else float(v) if t == "f64" else int(float(v)) if t == "i64" else v)
    return cols, types


NUM = "f64"
SPECS = {
    "population_district": ("population_district", None, None),
    "lfs_district": ("lfs_district", "lfs_district.csv",
                     {"date": "date", **{k: NUM for k in ("lf", "lf_employed", "lf_unemployed", "lf_outside", "u_rate",
                                                         "p_rate", "ep_ratio")}}),
    "lfs_state_sex": ("lfs_state_sex", "lfs_state_sex.csv",
                      {"date": "date", **{k: NUM for k in ("lf", "lf_employed", "lf_unemployed", "lf_outside", "p_rate",
                                                          "u_rate")}}),
    "employment_sector": ("employment_sector", "employment_sector.csv", {"date": "date", "proportion": NUM}),
    "wages_occupation": ("wages_occupation", "wages_occupation.csv",
                         {"date": "date", "recipients": NUM, "wages_median": "i64", "wages_mean": "i64"}),
    "hh_income_district": ("hh_income", "hh_income_district.csv",
                           {"date": "date", "income_mean": "i64", "income_median": "i64"}),
    "hh_income_state": ("hh_income", "hh_income_state.csv",
                        {"date": "date", "income_mean": "i64", "income_median": NUM}),
    "hh_income": ("hh_income", "hh_income.csv", {"date": "date", "income_mean": "i64", "income_median": "i64"}),
    "hh_poverty_district": ("hh_poverty", "hh_poverty_district.csv",
                            {"date": "date", "poverty_absolute": NUM, "poverty_relative": NUM}),
    "hh_poverty_state": ("hh_poverty", "hh_poverty_state.csv",
                         {"date": "date", "poverty_absolute": NUM, "poverty_relative": NUM}),
}


def region(tmp: Path, *, raise_total: dict[str, str] | None = None, plant: dict[str, dict[str, object]] | None = None,
           settings_changes: dict | None = None, polygons_hash: str | None = "fill") -> Path:
    """Lay the synthetic region out under tmp; return the settings path."""
    tmp.mkdir(parents=True, exist_ok=True)
    (tmp / "sources").mkdir(exist_ok=True)
    entries = []
    for sid, (shape, csv_name, types) in SPECS.items():
        if sid == "population_district":
            cols, types = _population(raise_total)
        else:
            cols, types = _plain(csv_name, types)
        for col, value in ((plant or {}).get(sid) or {}).items():
            cols[col] = [value] * len(next(iter(cols.values())))
        path = tmp / "sources" / f"{sid}.parquet"
        _write(path, cols, types)
        entries.append({"id": sid, "url": f"https://example.invalid/{sid}.parquet", "file": f"sources/{sid}.parquet",
                        "sha256": _sha(path), "licence": "invented test data", "publisher": "none (synthetic)",
                        "shape": shape})
    for sid, csv_name in (("amenities_t", "amenities.csv"), ("household_size_t", "household_size.csv")):
        path = tmp / "sources" / csv_name
        shutil.copyfile(TABLES / csv_name, path)
        entries.append({"id": sid, "url": "https://example.invalid/report.pdf", "file": f"sources/{csv_name}",
                        "sha256": _sha(path), "licence": "invented test data", "publisher": "none (synthetic)",
                        "shape": "transcribed",
                        "transcribed": {"document": "an invented report", "document_sha256": "0" * 64, "table": "1",
                                        "pages": "1"}})
    (tmp / "sources.yaml").write_text(yaml.safe_dump({"note": "INVENTED test sources", "sources": entries},
                                                     sort_keys=False), encoding="utf-8")
    shutil.copyfile(FIX / "polygons.geojson", tmp / "polygons.geojson")
    settings = yaml.safe_load((FIX / "settings.yaml").read_text(encoding="utf-8"))
    settings["polygons"]["sha256"] = _sha(tmp / "polygons.geojson") if polygons_hash == "fill" else polygons_hash
    for path, value in (settings_changes or {}).items():
        target = settings
        keys = path.split(".")
        for k in keys[:-1]:
            target = target[int(k)] if isinstance(target, list) else target[k]
        target[int(keys[-1]) if isinstance(target, list) else keys[-1]] = copy.deepcopy(value)
    out = tmp / "settings.yaml"
    out.write_text(yaml.safe_dump(settings, sort_keys=False), encoding="utf-8")
    return out


def trip_model(tmp: Path, changes: dict | None = None) -> Path:
    model = yaml.safe_load((FIX / "trip-model-synthetic.yaml").read_text(encoding="utf-8"))
    for key, value in (changes or {}).items():
        model[key] = copy.deepcopy(value)
    out = tmp / "trip-model.yaml"
    out.write_text(yaml.safe_dump(model, sort_keys=False), encoding="utf-8")
    return out


def polygons() -> dict:
    return json.loads((FIX / "polygons.geojson").read_text(encoding="utf-8"))
