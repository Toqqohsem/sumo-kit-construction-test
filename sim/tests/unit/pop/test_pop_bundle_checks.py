"""M5a task 7: lineage, row hash, checks, bundle and the `simkit pop` commands (R4.1-R4.4, R5.1-R5.5, R6.1).
Host-only, on the invented synthetic region."""

import hashlib
import json
import re
import shutil
import statistics
from decimal import Decimal
from pathlib import Path

import popfix
import pyarrow as pa
import pyarrow.parquet as pq
import pytest
import yaml

from simkit.cli import main
from simkit.errors import InvalidInput, PopulationChecksFailed, StoreWriteFailed
from simkit.outputs.rowhash import row_hash
from simkit.pop import bundle, checks, config, households, lineage, rowhash, sources
from simkit.pop.cli import build

ENV = {config.SYNTHETIC_ENV: "1"}


def _lineage(tmp_path, with_trips: bool):
    path = popfix.region(tmp_path)
    settings = config.load_settings(path)
    model = config.TripModel.model_validate(config.load_trip_model(popfix.trip_model(tmp_path))) if with_trips \
        else None
    return lineage.build(settings, {"income": {"Beta Ridge": "hh_income_state"}},
                         {"sha256": "a" * 64, "network": "synthland/v1", "extract_sha256": "0" * 64}, model)


@pytest.mark.parametrize("with_trips", [False, True])
def test_every_column_has_a_lineage_entry(tmp_path, with_trips):
    lin = _lineage(tmp_path, with_trips)
    tables = ["households", "persons"] + (["trips"] if with_trips else [])
    want = {f"{t}.{c}" for t in tables for c, _, _ in bundle.COLUMNS[t]}
    assert set(lin) == want
    for key, entry in lin.items():
        assert "source" in entry and ("method" in entry), key
        if entry["source"] is None:
            assert entry["empty_because"], key
    assert lin["persons.person_id"]["source"] == "generated"
    assert lin["persons.driving_style"]["empty_because"].startswith("OQ-6")
    assert lin["persons.route_familiarity"]["empty_because"].startswith("OQ-16")
    assert lin["households.income_rm_per_month"]["substitutions"] == {"Beta Ridge": "hh_income_state"}
    assert "D15" in lin["households.owns_car"]["assumption"] and "OQ-12" in lin["persons.job"]["scope"]
    assert lin["households.home_lon"]["extract_sha256"] == "0" * 64
    schema = bundle.schema("persons", lin)
    assert json.loads(schema.field("sex").metadata[b"lineage"]) == lin["persons.sex"]


def test_the_streamed_row_hash_equals_m2s(tmp_path, monkeypatch):
    table = pa.table({"id": [f"p{i}" for i in range(10)], "x": [i / 3 for i in range(10)],
                      "flag": [i % 2 == 0 for i in range(10)], "note": [None if i % 3 else "é" for i in range(10)]})
    path = tmp_path / "t.parquet"
    pq.write_table(table, path, row_group_size=4)
    monkeypatch.setattr(rowhash, "BATCH_ROWS", 3)  # carry the join across batches and row groups
    assert rowhash.file_row_hash(path) == (row_hash(table), 10)
    empty = pa.table({"id": pa.array([], pa.string())})
    pq.write_table(empty, tmp_path / "e.parquet")
    assert rowhash.file_row_hash(tmp_path / "e.parquet") == (row_hash(empty), 0)


def test_the_forbidden_column_check():
    ok = checks.forbidden_columns({"population_district": ["ethnicity"]}, {"persons": ["person_id", "trace"]})
    assert ok["passed"] is True and ok["measured"] == {"dropped_at_import": ["ethnicity"], "in_bundle": []}
    bad = checks.forbidden_columns({}, {"persons": ["person_id", "religion"], "households": ["nama_ketua"]})
    assert bad["passed"] is False and bad["measured"]["in_bundle"] == ["households.nama_ketua", "persons.religion"]


def test_the_rounding_bound():
    assert checks.rounding_bound(Decimal("1")) == 1868
    assert checks.rounding_bound(Decimal("0.01")) == Decimal("36.5")
    got = checks.match_totals({"A": (10_850, Decimal("10.8")), "B": (8_000, Decimal("10.0"))}, Decimal("1"))
    assert got["passed"] is False and got["measured"]["failed_districts"] == ["B"]
    assert got["measured"]["A"] == {"generated": 10_850, "published": 10_800, "bound": 1868}
    small = checks.match_totals({"A": (144, Decimal("10.8"))}, Decimal("0.01"))
    assert small["passed"] is True and small["measured"]["A"]["bound"] == 36.5


def test_match_cells():
    exp = {("female", "0-4"): 3, ("male", "0-4"): 4}
    assert checks.match_cells({"A": (dict(exp), exp)}, 0)["passed"] is True
    off = checks.match_cells({"A": ({("female", "0-4"): 3, ("male", "0-4"): 5}, exp)}, 0)
    assert off["passed"] is False and off["measured"]["cells_off"] == 1
    assert checks.match_cells({"A": ({("female", "0-4"): 3, ("male", "0-4"): 5}, exp)}, 1)["passed"] is True


def test_cramers_v_on_hand_computed_tables():
    assert checks.cramers_v([[10, 20], [20, 40]]) == 0.0
    assert checks.cramers_v([[1000, 0], [0, 1000]]) == pytest.approx(1.0, abs=1e-12)
    # [[30, 10], [10, 30]]: chi2 = 20, phi2 = 0.25; corrected (0.25 - 1/79) / (1 - 1/79) = 0.240385
    assert checks.cramers_v([[30, 10], [10, 30]]) == pytest.approx(0.490291, abs=1e-6)
    assert checks.cramers_v([[5, 5]]) is None and checks.cramers_v([[5, 0], [5, 0]]) is None


def test_relative_poverty_against_the_analytic_share():
    mu, sigma = households.fit_lognormal(Decimal("9000"), Decimal("7000"))
    want = statistics.NormalDist(mu, sigma).cdf(__import__("math").log(3250))
    got = checks.share_below_lognormal(3250, 7000, sigma)
    assert got == pytest.approx(want, rel=1e-12)
    draws = households.incomes("alp", 200_000, Decimal("9000"), Decimal("7000"), 7)
    assert abs(checks.share_below(draws, 3250) - got) < 0.003


def test_feasibility_and_diversity_on_a_toy_table():
    published = {"a": Decimal("10.0"), "b": Decimal("5.0"), "c": Decimal("0.2"), "d": Decimal("0.0")}
    full = checks.feasibility_diversity(published, {"a": 100, "b": 50, "c": 2})
    assert full["feasibility"] == 1.0 and full["diversity"] == 1.0
    # at a small fraction c rounds to zero persons; z is a combination the table does not allow
    small = checks.feasibility_diversity(published, {"a": 10, "b": 5, "c": 0, "z": 1})
    assert small["feasibility"] == 15 / 16
    assert small["diversity"] == pytest.approx(15 / 15.2) and small["published_combinations_absent"] == ["c"]


def test_version_names():
    bundle.check_version("syn-2024-v1", "syn", 2024)
    bundle.check_version("syn-2024-v12", "syn", 2024)
    for bad in ("syn-2024-v0", "syn-2024-v01", "SYN-2024-v1", "syn-24-v1", "sy-2024-v1", "syn-2024-1", "",
                "syn-2024-v1 ", "klv-2024-v1", "syn-2023-v1", "syn-2024-v1\n", "syn-２０２４-v1",
                "syn-2024-v١"):
        with pytest.raises(InvalidInput):
            bundle.check_version(bad, "syn", 2024)


def _scratch_package(tmp_path) -> Path:
    """A copy of the seven items code_sha256 hashes (design §9), plus outputs/__init__.py, which it does not."""
    src, pkg = Path(bundle.__file__).parents[1], tmp_path / "simkit"
    shutil.copytree(src / "pop", pkg / "pop", ignore=shutil.ignore_patterns("__pycache__"))
    (pkg / "outputs").mkdir()
    for name in ("rng.py", "timewin.py", "outputs/rowhash.py", "models.py", "errors.py", "__init__.py",
                 "outputs/__init__.py"):
        shutil.copyfile(src / name, pkg / name)
    return pkg


def test_code_sha256_ignores_pyc(tmp_path):
    pkg = _scratch_package(tmp_path)
    before = bundle.code_sha256(pkg)
    assert before == bundle.code_sha256()
    (pkg / "pop" / "__pycache__").mkdir()
    (pkg / "pop" / "__pycache__" / "config.cpython-312.pyc").write_bytes(b"timestamped")
    (pkg / "rng.cpython-312.pyc").write_bytes(b"x")
    assert bundle.code_sha256(pkg) == before
    (pkg / "pop" / "ids.py").write_bytes((pkg / "pop" / "ids.py").read_bytes() + b"\n")
    assert bundle.code_sha256(pkg) != before


def test_code_sha256_is_each_files_path_length_and_bytes_in_path_order(tmp_path):
    pkg = _scratch_package(tmp_path)
    names = sorted([p.relative_to(pkg).as_posix() for p in (pkg / "pop").rglob("*.py")]
                   + ["rng.py", "timewin.py", "outputs/rowhash.py", "models.py", "errors.py", "__init__.py"])
    h = hashlib.sha256()
    for name in names:
        data = (pkg / name).read_bytes()
        h.update(name.encode("utf-8") + b"\n" + str(len(data)).encode("ascii") + b"\n" + data)
    assert bundle.code_sha256(pkg) == h.hexdigest()


@pytest.mark.parametrize("name", ["outputs/rowhash.py", "models.py", "errors.py", "__init__.py"],
                         ids=lambda name: f"simkit/{name}")
def test_code_sha256_changes_with_each_file_design_9_adds(tmp_path, name):
    pkg = _scratch_package(tmp_path)
    before = bundle.code_sha256(pkg)
    (pkg / name).write_bytes((pkg / name).read_bytes() + b"\n")
    assert bundle.code_sha256(pkg) != before


@pytest.mark.parametrize(("name", "in_scratch"), [("outputs/__init__.py", True), ("not_in_design_9.py", False)],
                         ids=["simkit/outputs/__init__.py", "simkit/not_in_design_9.py"])
def test_code_sha256_ignores_a_py_file_outside_the_seven(tmp_path, name, in_scratch):
    """The list is exact: outputs/__init__.py, which design §9 names as not hashed, gains a byte; the other is new."""
    pkg = _scratch_package(tmp_path)
    before = bundle.code_sha256(pkg)
    assert (pkg / name).is_file() == in_scratch
    with (pkg / name).open("ab") as f:
        f.write(b"\n")
    assert bundle.code_sha256(pkg) == before


def test_a_url_store_is_refused(tmp_path):
    for url in ("s3://bucket", "file:///tmp/x"):
        with pytest.raises(InvalidInput, match="URL"):
            bundle.target(url, "synthland", "syn-2024-v1")


# ---------------------------------------------------------------- the build, in process


def test_a_build_writes_the_bundle_and_refuses_the_same_version(tmp_path):
    path = popfix.region(tmp_path / "region")
    store = tmp_path / "store"
    summary = build(path, "syn-2024-v1", str(store), popfix.trip_model(tmp_path), tmp_path / "work", environ=ENV)
    out = store / "inputs" / "population" / "synthland" / "syn-2024-v1"
    assert summary["bundle"] == str(out) and summary["trips_written"] is True
    names = sorted(p.relative_to(out).as_posix() for p in out.rglob("*") if p.is_file())
    assert names == ["ATTRIBUTION.txt", "checks.json", "households.parquet", "inputs/settings.yaml",
                     "inputs/sources.yaml", "inputs/trip-model.yaml", "lineage.json", "manifest.json",
                     "persons.parquet", "trips.parquet"]
    man = json.loads((out / "manifest.json").read_text(encoding="utf-8"))
    assert set(man["sha256"]) == set(names) - {"manifest.json"}
    assert all(man["sha256"][n] == sources.sha256_file(out / n) for n in man["sha256"])
    assert man["code_sha256"] == bundle.code_sha256() and man["trips"] == {"written": True, "reasons": []}
    assert man["polygons"]["network"] == "synthland/v1" and man["rows"]["persons"] == summary["rows"]["persons"]
    text = (out / "manifest.json").read_text(encoding="utf-8")
    assert text.endswith("}\n") and str(tmp_path) not in text and "\\" not in text
    assert not re.search(r"\d{4}-\d\d-\d\dT\d\d:\d\d", text)  # no timestamps
    assert (tmp_path / "work" / "build-metrics.json").is_file()
    assert "OpenStreetMap" in (out / "ATTRIBUTION.txt").read_text(encoding="utf-8")
    rel = [c for c in json.loads((out / "checks.json").read_text(encoding="utf-8"))["checks"]
           if c["name"] == "relative_poverty"][0]["measured"]
    assert rel["Beta Ridge"]["published_source"] == "hh_poverty_state"  # the state's figure (R1.6, D4)
    assert rel["Alpha Vale"]["published_source"] == "hh_poverty_district"
    persons = pq.read_table(out / "persons.parquet")
    assert json.loads(persons.schema.field("job").metadata[b"lineage"])["source"] == "wages_occupation"
    assert pq.ParquetFile(out / "persons.parquet").num_row_groups == 2  # one per district
    assert persons.column("person_id").to_pylist() == sorted(persons.column("person_id").to_pylist())
    with pytest.raises(InvalidInput, match="already exists"):
        build(path, "syn-2024-v1", str(store), None, tmp_path / "work2", environ=ENV)
    assert not (tmp_path / "work2").exists()  # refused at step 1, before any work


KV_TEMPLATE = Path(__file__).resolve().parents[4] / "scenarios" / "population" / "trip-model.yaml"


@pytest.mark.skipif(not KV_TEMPLATE.is_file(), reason="scenarios/ is not in this checkout (inside the image)")
def test_the_template_trip_model_writes_no_trips(tmp_path):
    path = popfix.region(tmp_path / "region")
    kv = KV_TEMPLATE
    summary = build(path, "syn-2024-v2", str(tmp_path / "store"), kv, None, environ=ENV)
    out = Path(summary["bundle"])
    man = json.loads((out / "manifest.json").read_text(encoding="utf-8"))
    assert not (out / "trips.parquet").exists() and man["trips"]["written"] is False
    assert "approval missing: approval.by and approval.date must be set" in man["trips"]["reasons"]
    gate = [c for c in json.loads((out / "checks.json").read_text(encoding="utf-8"))["checks"]
            if c["name"] == "trip_model_gate"][0]
    assert gate["measured"]["reasons"] == man["trips"]["reasons"]
    assert "trips" not in man["rows"]


def test_a_failed_check_writes_no_bundle(tmp_path):
    path = popfix.region(tmp_path / "region", raise_total={"Alpha Vale": "5.0"})
    with pytest.raises(Exception) as exc:
        build(path, "syn-2024-v1", str(tmp_path / "store"), None, tmp_path / "work")
    assert getattr(exc.value, "exit_code", None) == 9
    rep = json.loads((tmp_path / "work" / "checks.json").read_text(encoding="utf-8"))
    total = [c for c in rep["checks"] if c["name"] == "match_totals"][0]
    assert rep["all_passed"] is False and total["measured"]["failed_districts"] == ["Alpha Vale"]
    assert not (tmp_path / "store" / "inputs" / "population" / "synthland" / "syn-2024-v1").exists()
    assert not any((tmp_path / "store" / "inputs" / "population" / "synthland").glob(".syn-*"))


def test_a_store_write_failure_exits_6_and_leaves_nothing(tmp_path, monkeypatch):
    path = popfix.region(tmp_path / "region")
    import simkit.pop.cli as pop_cli

    def full(*a, **k):
        raise OSError(28, "No space left on device")

    monkeypatch.setattr(pop_cli.shutil, "copyfile", full)
    with pytest.raises(StoreWriteFailed, match="No space left") as exc:
        build(path, "syn-2024-v1", str(tmp_path / "store"), None, tmp_path / "work")
    assert exc.value.exit_code == 6
    folder = tmp_path / "store" / "inputs" / "population" / "synthland"
    assert not (folder / "syn-2024-v1").exists() and list(folder.iterdir()) == []  # the staged folder is gone


def test_a_forbidden_column_in_a_written_file_fails_the_build(tmp_path, monkeypatch):
    # The check reads the files as written, not the column list the code means to write.
    path = popfix.region(tmp_path / "region")
    close = bundle.TableWriter.close

    def close_and_plant(self):
        close(self)
        if self.table == "persons":
            t = pq.read_table(self.path)
            pq.write_table(t.append_column("religion", pa.array([None] * t.num_rows, pa.string())), self.path)

    monkeypatch.setattr(bundle.TableWriter, "close", close_and_plant)
    with pytest.raises(PopulationChecksFailed, match="forbidden_columns"):
        build(path, "syn-2024-v1", str(tmp_path / "store"), None, tmp_path / "work")
    rep = json.loads((tmp_path / "work" / "checks.json").read_text(encoding="utf-8"))
    forbidden = [c for c in rep["checks"] if c["name"] == "forbidden_columns"][0]
    assert forbidden["passed"] is False and forbidden["measured"]["in_bundle"] == ["persons.religion"]


def test_the_default_work_folder_is_kept_on_failure(tmp_path):
    path = popfix.region(tmp_path / "region", raise_total={"Alpha Vale": "5.0"})
    with pytest.raises(PopulationChecksFailed) as exc:
        build(path, "syn-2024-v1", str(tmp_path / "store"), None, None)
    work = Path(re.search(r"see (\S+)/checks\.json", str(exc.value)).group(1))
    try:
        assert (work / "checks.json").is_file() and (work / "build-metrics.json").is_file()
    finally:
        shutil.rmtree(work, ignore_errors=True)


def test_a_fraction_that_empties_a_district_exits_2(tmp_path):
    path = popfix.region(tmp_path / "region", settings_changes={"sample_fraction": "0.0001"})
    with pytest.raises(InvalidInput, match="leaves district .* with no persons"):
        build(path, "syn-2024-v1", str(tmp_path / "store"), None, tmp_path / "work")


def test_the_bias_threshold_fails_the_build_when_set(tmp_path, monkeypatch):
    import simkit.pop.cli as pop_cli

    shares = {"source": "hh_income", "shares": {"calm": 0.5, "average": 0.3, "assertive": 0.2}}
    path = popfix.region(tmp_path / "region", settings_changes={"driving_style_shares": shares,
                                                               "checks.bias_fail_threshold": 0.1})
    monkeypatch.setattr(pop_cli, "_style_association",
                        lambda tables: {"cramers_v": {"income_decile": 0.5, "job": 0.0, "age_band": None}})
    with pytest.raises(PopulationChecksFailed, match="style_association"):
        build(path, "syn-2024-v1", str(tmp_path / "store"), None, tmp_path / "work")
    rep = json.loads((tmp_path / "work" / "checks.json").read_text(encoding="utf-8"))
    style_check = [c for c in rep["checks"] if c["name"] == "style_association"][0]
    assert style_check["passed"] is False and style_check["threshold"] == {"cramers_v": 0.1}


def test_style_association_is_reported_when_shares_are_set(tmp_path):
    shares = {"source": "hh_income", "shares": {"calm": 0.5, "average": 0.3, "assertive": 0.2}}
    path = popfix.region(tmp_path / "region", settings_changes={"driving_style_shares": shares})
    summary = build(path, "syn-2024-v1", str(tmp_path / "store"), None, None)
    rep = json.loads((Path(summary["bundle"]) / "checks.json").read_text(encoding="utf-8"))
    assoc = [c for c in rep["checks"] if c["name"] == "style_association"][0]
    v = assoc["measured"]["cramers_v"]
    assert set(v) == {"income_decile", "job", "age_band"} and all(x is not None and x < 0.05 for x in v.values())


# ---------------------------------------------------------------- the commands


def test_inspect_needs_no_sources_file(tmp_path, capsys):
    path = popfix.region(tmp_path)
    code = main(["pop", "inspect", "--file", str(path.parent / "sources" / "lfs_district.parquet"),
                 "--shape", "lfs_district"])
    out = json.loads(capsys.readouterr().out)
    assert code == 0 and out["district"] == ["Alpha Vale", "Gamma Flats", "Hulu Alpha"]
    assert out["years"] == [2019, 2024] and "lf_employed" in out["columns"]


def test_inspect_prints_a_mismatched_table_then_exits_2(tmp_path, capsys):
    path = popfix.region(tmp_path)
    code = main(["pop", "inspect", "--file", str(path.parent / "sources" / "lfs_district.parquet"),
                 "--shape", "hh_income"])
    out = json.loads(capsys.readouterr().out)
    assert code == 2 and "lacks columns" in out["shape_error"] and "lf_employed" in out["columns"]


def test_check_sources(tmp_path, capsys):
    path = popfix.region(tmp_path)
    assert main(["pop", "check-sources", "--settings", str(path)]) == 0
    lines = [json.loads(x) for x in capsys.readouterr().out.splitlines()]
    assert lines[-1]["event"] == "sources_ok" and lines[-1]["districts"] == ["Alpha Vale", "Beta Ridge"]
    data = yaml.safe_load((path.parent / "sources.yaml").read_text(encoding="utf-8"))
    data["sources"][3]["sha256"] = None
    (path.parent / "sources.yaml").write_text(yaml.safe_dump(data), encoding="utf-8")
    assert main(["pop", "check-sources", "--settings", str(path)]) == 2
    err = json.loads(capsys.readouterr().err.splitlines()[-1])
    assert err["command"] == "pop check-sources" and err["exit_code"] == 2


def test_build_command_refuses_a_bad_version(tmp_path, capsys):
    path = popfix.region(tmp_path)
    assert main(["pop", "build", "--settings", str(path), "--version", "syn-2024-v01",
                 "--out", str(tmp_path / "store")]) == 2
    assert "D13" in json.loads(capsys.readouterr().err.splitlines()[-1])["reason"]
