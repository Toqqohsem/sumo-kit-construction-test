"""M5a task 2: import of the published tables (design §4-§5; R1). Host-only, on the invented synthetic region."""

import hashlib
from decimal import Decimal

import popfix
import pyarrow as pa
import pyarrow.parquet as pq
import pytest
import yaml

from simkit.errors import InvalidInput, MissingInput
from simkit.pop import config, sources


def _load(path):
    settings = config.load_settings(path)
    return settings, sources.load(settings, config.load_sources(path.parent / "sources.yaml"), path.parent)


def test_the_synthetic_region_imports(tmp_path):
    _, imp = _load(popfix.region(tmp_path))
    alpha = imp.persons["Alpha Vale"]
    assert set(imp.persons) == {"Alpha Vale", "Beta Ridge"}
    assert len(alpha["cells"]) == 36 and sum(alpha["cells"].values()) == alpha["total"]
    assert alpha["cells"][("female", "0-4")] == Decimal("0.3")  # 2024, not 2023's 0.2
    assert "ethnicity" in imp.dropped["population_district"]
    assert imp.labour["Alpha Vale"] == {"employed": Decimal("5.0"), "unemployed": Decimal("0.2"),
                                        "outside": Decimal("1.8")}
    assert imp.labour["Beta Ridge"]["employed"] == Decimal("5.3")  # the state's both-sexes row (D4)
    assert imp.labour_sex["Alpha Vale"]["male"]["employed"] == Decimal("5.4")  # Synth State's sex split (D9)
    assert sum(imp.sector["male"].values()) == 1 and set(imp.sector["male"]) == {"agriculture", "industry", "services"}
    assert "overall" not in imp.occupation["female"] and len(imp.occupation["female"]) == 9
    assert imp.income["Alpha Vale"] == (Decimal("9000"), Decimal("7000"))
    assert imp.income["Beta Ridge"] == (Decimal("12000"), Decimal("9500.0"))  # state table: float median
    assert imp.poverty["Beta Ridge"] == (Decimal("1.0"), Decimal("8.0"))
    assert imp.national_income == (Decimal("8000"), Decimal("6500"))
    assert imp.vehicles["Beta Ridge"] == (Decimal("0.981"), Decimal("0.604"))  # spelled "Beta Ridge" there
    assert imp.household_size == {"Alpha Vale": Decimal("3.6"), "Beta Ridge": Decimal("3.2")}
    assert imp.substitutions == {"labour": {"Beta Ridge": "lfs_state_sex"},
                                 "income": {"Beta Ridge": "hh_income_state"},
                                 "poverty": {"Beta Ridge": "hh_poverty_state"}}


def test_forbidden_columns_are_dropped_and_named(tmp_path):
    path = popfix.region(tmp_path, plant={"lfs_district": {"religion": "x", "nama_penuh": "y", "trace_id": "z"}})
    _, imp = _load(path)
    assert sorted(imp.dropped["lfs_district"]) == ["nama_penuh", "religion"]


@pytest.mark.parametrize(("column", "forbidden"), [
    ("ethnicity", True), ("Ethnic_Group", True), ("race", True), ("religiousAffiliation", True), ("bangsa", True),
    ("kaum", True), ("etnik", True), ("agama", True), ("nama", True), ("first_name", True), ("names", True),
    ("trace", False), ("rename_flag", False), ("district", False), ("state", False), ("maker", False),
    ("measure", False), ("races_total", True), ("racial_group", True), ("Surname", True), ("fullName", True),
    ("embraces", False), ("lastname_initial", True),
])
def test_forbidden_tokens(column, forbidden):
    assert sources.is_forbidden(column) is forbidden


def test_year_ranges_pick_the_old_spelling(tmp_path):
    path = popfix.region(tmp_path)
    settings = config.load_settings(path)
    entry = config.load_sources(path.parent / "sources.yaml").by_id()["lfs_district"]
    table = sources.read_table(entry, path.parent / entry.file)
    alpha = settings.districts[0]
    assert alpha.spelling("lfs_district", 2019) == "Hulu Alpha"
    assert len(sources._filter(table, district=alpha.spelling("lfs_district", 2019), year=2019)) == 1


def test_a_district_missing_from_a_table_stops_the_build(tmp_path):
    path = popfix.region(tmp_path, settings_changes={"districts.0.names": {"default": "Nowhere"}})
    with pytest.raises(InvalidInput, match="Nowhere"):
        _load(path)


def test_without_state_tables_a_federal_territory_is_missing(tmp_path):
    path = popfix.region(tmp_path, settings_changes={"districts.1.state_tables": []})
    with pytest.raises(InvalidInput, match="lfs_district W.P. Beta Ridge 2024: no row"):
        _load(path)


def test_a_missing_year_stops_the_build(tmp_path):
    path = popfix.region(tmp_path, settings_changes={"attributes.income.year": 2019})
    with pytest.raises(InvalidInput, match="2019"):
        _load(path)


def test_percent_shares_and_their_rounding_bound():
    ok = sources._shares_from_percent({"a": Decimal("33.3"), "b": Decimal("33.3"), "c": Decimal("33.3")}, "t")
    assert abs(sum(ok.values()) - 1) < Decimal("1e-25") and list(ok) == ["a", "b", "c"]
    with pytest.raises(InvalidInput, match="not 100"):
        sources._shares_from_percent({"a": Decimal("50.0"), "b": Decimal("49.0")}, "t")


def test_hashes_are_checked(tmp_path):
    path = popfix.region(tmp_path)
    (path.parent / "sources" / "hh_income.parquet").write_bytes(b"changed")
    with pytest.raises(InvalidInput, match="R1.2"):
        _load(path)
    path = popfix.region(tmp_path / "b")
    (path.parent / "sources" / "hh_income.parquet").unlink()
    with pytest.raises(MissingInput):
        _load(path)
    path = popfix.region(tmp_path / "c")
    data = yaml.safe_load((path.parent / "sources.yaml").read_text(encoding="utf-8"))
    data["sources"][0]["sha256"] = None
    (path.parent / "sources.yaml").write_text(yaml.safe_dump(data), encoding="utf-8")
    with pytest.raises(InvalidInput, match="no pinned sha256"):
        _load(path)


def test_a_reader_stops_on_a_missing_column(tmp_path):
    path = popfix.region(tmp_path)
    entry = config.load_sources(path.parent / "sources.yaml").by_id()["hh_income"]
    entry = entry.model_copy(update={"shape": "hh_poverty"})
    with pytest.raises(InvalidInput, match="lacks columns"):
        sources.read_table(entry, path.parent / entry.file)


def test_inspect_needs_no_sources_file(tmp_path):
    path = popfix.region(tmp_path)
    out = sources.inspect(path.parent / "sources" / "population_district.parquet", "population_district")
    assert out["district"] == ["Alpha Vale", "W.P. Beta Ridge"] and out["years"] == [2023, 2024]
    assert out["dropped"] == ["ethnicity"] and "ethnicity" in out["columns"]


# ---------------------------------------------------------------- review fixes (docs/50)


def _repin(settings_path, sid, change):
    """Change one source file in place and pin its new hash, as a reviewed new sources entry would."""
    base = settings_path.parent
    data = yaml.safe_load((base / "sources.yaml").read_text(encoding="utf-8"))
    entry = next(e for e in data["sources"] if e["id"] == sid)
    change(base / entry["file"])
    entry["sha256"] = hashlib.sha256((base / entry["file"]).read_bytes()).hexdigest()
    (base / "sources.yaml").write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")


def _parquet(fn):
    return lambda f: pq.write_table(fn(pq.read_table(f)), f)


def test_a_renamed_ethnicity_column_stops_the_build(tmp_path):
    # Dropped by its token alone, the column would leave every group's rows, and the last group would win.
    path = popfix.region(tmp_path)
    _repin(path, "population_district", _parquet(lambda t: t.rename_columns(
        ["ethnic_group" if c == "ethnicity" else c for c in t.column_names])))
    with pytest.raises(InvalidInput, match="lacks columns \\['ethnicity'\\]"):
        _load(path)


@pytest.mark.parametrize("sid", ["population_district", "lfs_state_sex", "employment_sector", "wages_occupation"])
def test_a_repeated_row_stops_the_build(tmp_path, sid):
    path = popfix.region(tmp_path)
    _repin(path, sid, _parquet(lambda t: pa.concat_tables([t, t])))
    with pytest.raises(InvalidInput, match="more than one"):
        _load(path)


@pytest.mark.parametrize(("value", "message"), [(float("nan"), "not a finite number"),
                                                (float("inf"), "not a finite number"),
                                                (-1.0, "not negative")])
def test_nan_infinite_and_negative_figures_stop_the_build(tmp_path, value, message):
    path = popfix.region(tmp_path)

    _repin(path, "hh_poverty_state", _parquet(lambda t: _plant(t, "W.P. Beta Ridge", value)))  # a row the build reads
    with pytest.raises(InvalidInput, match=f"poverty for Beta Ridge 2024: poverty_relative .*{message}"):
        _load(path)


def test_a_bad_figure_in_a_row_the_build_never_reads_is_left_alone(tmp_path):
    path = popfix.region(tmp_path)
    _repin(path, "hh_poverty_state", _parquet(lambda t: _plant(t, "Synth State", float("nan"))))  # no district uses it
    _, imp = _load(path)
    assert imp.poverty["Beta Ridge"] == (Decimal("1.0"), Decimal("8.0"))


def _plant(t, state, value):
    col = t.column("poverty_relative").to_pylist()
    col[t.column("state").to_pylist().index(state)] = value
    return t.set_column(t.column_names.index("poverty_relative"), "poverty_relative", pa.array(col, pa.float64()))


SHAPE_FILES = {"population_district": "population_district", "lfs_district": "lfs_district",
               "lfs_state_sex": "lfs_state_sex", "employment_sector": "employment_sector",
               "wages_occupation": "wages_occupation", "hh_income": "hh_income_district",
               "hh_poverty": "hh_poverty_district", "transcribed": "amenities_t"}


@pytest.mark.parametrize(("shape", "column"), [(s, c) for s in sorted(sources.SHAPES) for c in sources.SHAPES[s]])
def test_every_reader_checks_every_column(tmp_path, shape, column):
    path = popfix.region(tmp_path)
    entry = config.load_sources(path.parent / "sources.yaml").by_id()[SHAPE_FILES[shape]]
    f = path.parent / entry.file
    if f.suffix == ".parquet":
        t = pq.read_table(f)
        pq.write_table(t.drop_columns([column]), f)
    else:
        lines = [x for x in f.read_text(encoding="utf-8").splitlines() if not x.startswith("#")]
        rows = [x.split(",") for x in lines]
        k = rows[0].index(column)
        f.write_text("\n".join(",".join(r[:k] + r[k + 1:]) for r in rows) + "\n", encoding="utf-8")
    with pytest.raises(InvalidInput, match=f"lacks columns \\['{column}'\\]"):
        sources.read_table(entry, f)


def test_a_reader_checks_types(tmp_path):
    path = popfix.region(tmp_path)
    entry = config.load_sources(path.parent / "sources.yaml").by_id()["lfs_state_sex"]
    f = path.parent / entry.file
    t = pq.read_table(f)
    pq.write_table(t.set_column(t.column_names.index("sex"), "sex", pa.array(list(range(t.num_rows)))), f)
    with pytest.raises(InvalidInput, match="column sex holds 0, not a str"):
        sources.read_table(entry, f)


def test_csv_reading(tmp_path):
    entry = config.SourceEntry(id="t", url="-", file="t.csv", sha256="0" * 64, licence="-", publisher="-",
                               shape="transcribed", transcribed={"document": "-", "table": "-", "pages": "-"})
    f = tmp_path / "t.csv"
    f.write_bytes(b"\xef\xbb\xbfdistrict,measure,value,unit\r\nA,m,1.5,persons\r\n\r\n")  # BOM, CRLF, blank line
    assert sources.read_table(entry, f).columns["district"] == ["A"]
    f.write_text("district,measure,value,unit\nA,m,1.5\n", encoding="utf-8")
    with pytest.raises(InvalidInput, match="has 3 fields, the header 4"):
        sources.read_table(entry, f)
    f.write_text("district,measure,value,value\nA,m,1.5,2\n", encoding="utf-8")
    with pytest.raises(InvalidInput, match="repeated column names"):
        sources.read_table(entry, f)


def test_both_vehicle_shares_are_range_checked(tmp_path):
    path = popfix.region(tmp_path)
    _repin(path, "amenities_t", lambda f: f.write_text(
        f.read_text(encoding="utf-8").replace("Alpha Vale,households_owning_car,95.5",
                                              "Alpha Vale,households_owning_car,150.0"), encoding="utf-8"))
    with pytest.raises(InvalidInput, match="car share for Alpha Vale is 150.0%"):
        _load(path)


def test_a_transcription_needs_its_document_hash(tmp_path):
    path = popfix.region(tmp_path)
    data = yaml.safe_load((path.parent / "sources.yaml").read_text(encoding="utf-8"))
    next(e for e in data["sources"] if e["id"] == "amenities_t")["transcribed"]["document_sha256"] = None
    (path.parent / "sources.yaml").write_text(yaml.safe_dump(data), encoding="utf-8")
    with pytest.raises(InvalidInput, match="document_sha256"):
        _load(path)


def test_inspect_prints_the_columns_of_a_table_that_does_not_fit(tmp_path):
    path = popfix.region(tmp_path)
    f = path.parent / "sources" / "lfs_district.parquet"
    t = pq.read_table(f)
    pq.write_table(t.drop_columns(["lf_outside"]).append_column("religion", pa.array(["x"] * t.num_rows)), f)
    out = sources.inspect(f, "lfs_district")
    assert "lacks columns ['lf_outside']" in out["shape_error"]
    assert "lf_employed" in out["columns"] and out["dropped"] == ["religion"] and out["years"] == [2019, 2024]
    assert out["district"] == ["Alpha Vale", "Gamma Flats", "Hulu Alpha"]
