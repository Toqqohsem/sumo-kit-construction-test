"""M5a task 2: import of the published tables (design §4-§5; R1). Host-only, on the invented synthetic region."""

from decimal import Decimal

import popfix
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
    ("measure", False), ("races_total", False),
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
