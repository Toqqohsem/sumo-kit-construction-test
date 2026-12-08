import gzip
import hashlib
import json

import pytest
from conftest import golden_variant, m5b_variants, make_golden_store, place_libraries, rehash

from simkit import bundles
from simkit.errors import InvalidInput, MissingInput
from simkit.store import LocalStore


def fetch(root, variant, tmp_path):
    s = LocalStore(root)
    run = bundles.load_variant(s, variant["study_id"], variant["variant_id"])
    return bundles.fetch(s, run, tmp_path / "work")


def test_golden_inputs_fetch(tmp_path):
    v = golden_variant()
    root = make_golden_store(tmp_path / "s", [v])
    inputs = fetch(root, v, tmp_path)
    assert (inputs.begin_s, inputs.end_s) == (79200, 80100)
    assert inputs.net_path.is_file() and inputs.routes_path.is_file()
    assert [g.id for g in inputs.gates] == ["east.a1"]
    assert inputs.world.world_id == "golden-w1"
    assert inputs.libraries is None  # an M2/M4 variant names no library, so no manifest is read (M5b design §4)


# ---------------------------------------------------------------- M5b libraries (design §4)


def m5b(condition: str, baseline: bool) -> dict:
    return next(v for v in m5b_variants() if v["scenario"]["condition"] == condition and v["baseline"] is baseline)


def test_m5b_libraries_fetched_and_checked(tmp_path):
    v = m5b("golden-storm-v0", baseline=False)
    root = make_golden_store(tmp_path / "s", [v])
    files = place_libraries(root)
    inputs = fetch(root, v, tmp_path)
    libs = inputs.libraries
    assert inputs.world.world_id == "golden-w2-storm" and inputs.world.condition == "golden-storm-v0"
    assert libs.personas.id == "golden-mix-v0" and list(libs.fleets) == ["golden-mixer-v0"]
    assert libs.condition.id == "golden-storm-v0" and libs.origins.id == "golden" and libs.closures is None
    assert libs.shas == {k: hashlib.sha256(b).hexdigest() for k, b in files.items()}
    lib_dir = tmp_path / "work" / "inputs" / "libraries"
    assert sorted(str(f.relative_to(lib_dir)).replace("\\", "/") for f in lib_dir.rglob("*.yaml")) == sorted(
        f"{k}.yaml" for k in files)


def test_m5b_a_dry_baseline_fetches_its_persona_library_only(tmp_path):
    v = m5b("dry", baseline=True)
    root = make_golden_store(tmp_path / "s", [v])
    place_libraries(root)
    libs = fetch(root, v, tmp_path).libraries
    assert list(libs.shas) == ["personas/golden-mix-v0"]
    assert libs.fleets == {} and libs.condition is None and libs.origins is None


def test_m5b_libraries_come_after_the_world_checks(tmp_path):
    """A variant naming libraries on a store without the manifest still fails the world check first (exit 2)."""
    v = m5b("dry", baseline=True)
    root = make_golden_store(tmp_path / "s", [v])
    edit_world(root, "w2-dry", lambda _, m: m.update(condition="golden-storm-v0"))
    with pytest.raises(InvalidInput, match="condition"):
        fetch(root, v, tmp_path)
    edit_world(root, "w2-dry", lambda _, m: m.update(condition="dry"))
    with pytest.raises(MissingInput, match="libraries/manifest.json not found"):
        fetch(root, v, tmp_path)


# ---------------------------------------------------------------- variant line


def test_variant_missing(tmp_path):
    root = make_golden_store(tmp_path / "s")
    with pytest.raises(MissingInput):
        bundles.load_variant(LocalStore(root), "golden", "ffffffffffff")


def test_variants_file_missing(tmp_path):
    root = make_golden_store(tmp_path / "s")
    with pytest.raises(MissingInput):
        bundles.load_variant(LocalStore(root), "other-study", "ffffffffffff")


def test_variant_duplicated(tmp_path):
    v = golden_variant()
    root = make_golden_store(tmp_path / "s", [v, v])
    with pytest.raises(InvalidInput, match="appears 2 times"):
        bundles.load_variant(LocalStore(root), "golden", v["variant_id"])


def test_variant_id_mismatch(tmp_path):
    v = golden_variant()
    tampered = {**v, "seed": 2}  # parameters changed, id kept
    root = make_golden_store(tmp_path / "s", [tampered])
    with pytest.raises(InvalidInput, match="does not match"):
        bundles.load_variant(LocalStore(root), "golden", v["variant_id"])


def test_variant_schema_failure(tmp_path):
    v = golden_variant()
    bad = {**v, "unexpected": True}
    root = make_golden_store(tmp_path / "s", [bad])
    with pytest.raises(InvalidInput, match="schema"):
        bundles.load_variant(LocalStore(root), "golden", v["variant_id"])


# ---------------------------------------------------------------- network bundle


def test_network_hash_mismatch(tmp_path):
    v = golden_variant()
    root = make_golden_store(tmp_path / "s", [v])
    gates = root / "inputs/net/golden/v1/sites/golden/gates.json"
    gates.write_text(gates.read_text().replace("315.6", "300.0"))
    with pytest.raises(InvalidInput, match="sha256"):
        fetch(root, v, tmp_path)


def test_network_manifest_missing(tmp_path):
    v = golden_variant()
    root = make_golden_store(tmp_path / "s", [v])
    (root / "inputs/net/golden/v1/manifest.json").unlink()
    with pytest.raises(MissingInput):
        fetch(root, v, tmp_path)


def test_unknown_site(tmp_path):
    v = golden_variant(site="elsewhere")
    root = make_golden_store(tmp_path / "s", [v])
    with pytest.raises(InvalidInput, match="site"):
        fetch(root, v, tmp_path)


def test_geo_flag_disagrees_with_network(tmp_path):
    v = golden_variant()
    root = make_golden_store(tmp_path / "s", [v])
    m = root / "inputs/net/golden/v1/manifest.json"
    m.write_text(m.read_text().replace('"geo_referenced": false', '"geo_referenced": true'))
    with pytest.raises(InvalidInput, match="geo_referenced"):
        fetch(root, v, tmp_path)


# ---------------------------------------------------------------- world bundle


def edit_world(root, world, fn):
    bundle = root / "worlds" / f"golden-{world}"
    manifest = json.loads((bundle / "manifest.json").read_text())
    fn(bundle, manifest)
    (bundle / "manifest.json").write_text(json.dumps(manifest))
    rehash(bundle)


def test_world_network_version_mismatch(tmp_path):
    v = golden_variant()
    root = make_golden_store(tmp_path / "s", [v])
    edit_world(root, "w1", lambda b, m: m.update(network_version="v2"))
    with pytest.raises(InvalidInput, match="network_version"):
        fetch(root, v, tmp_path)


def test_world_population_mismatch(tmp_path):
    v = golden_variant(population="another-pop")
    root = make_golden_store(tmp_path / "s", [v])
    with pytest.raises(InvalidInput, match="population_version"):
        fetch(root, v, tmp_path)


def test_world_condition_mismatch(tmp_path):
    v = golden_variant(condition="flash-flood-closure")
    root = make_golden_store(tmp_path / "s", [v])
    with pytest.raises(InvalidInput, match="condition"):
        fetch(root, v, tmp_path)


def test_world_missing(tmp_path):
    v = golden_variant(world_id="golden-nope")
    root = make_golden_store(tmp_path / "s", [v])
    with pytest.raises(MissingInput):
        fetch(root, v, tmp_path)


def test_other_time_base_refused(tmp_path):
    v = golden_variant()
    root = make_golden_store(tmp_path / "s", [v])
    edit_world(root, "w1", lambda b, m: m.update(time_base="seconds-since-0000-UTC"))
    with pytest.raises(InvalidInput, match="schema"):
        fetch(root, v, tmp_path)


def test_window_outside_depart_range(tmp_path):
    v = golden_variant(window={"start": "21:45", "end": "22:15"})
    root = make_golden_store(tmp_path / "s", [v])
    with pytest.raises(InvalidInput, match="not inside"):
        fetch(root, v, tmp_path)


def test_post_midnight_departure_out_of_order_refused(tmp_path):
    """A world that declares 22:00-04:00 but writes a post-midnight departure as 3,600 s at its place in time
    order: the file is then out of order, and the order check refuses it."""
    v = golden_variant(window={"start": "22:00", "end": "04:00"})
    root = make_golden_store(tmp_path / "s", [v])

    def wrap_midnight(bundle, manifest):
        manifest["depart_range_s"] = [79200, 100800]
        routes = bundle / "routes.rou.xml.gz"
        text = gzip.decompress(routes.read_bytes()).decode()
        text = text.replace('depart="79850"', 'depart="3600"')  # 01:00 written as 3,600 s
        routes.write_bytes(gzip.compress(text.encode(), mtime=0))

    edit_world(root, "w1", wrap_midnight)
    with pytest.raises(InvalidInput, match="not sorted by departure"):
        fetch(root, v, tmp_path)


def test_post_midnight_departures_sorted_by_wrapped_time_refused(tmp_path):
    """The same mistake in a sorted file: the 01:00 departure comes first as 3,600 s."""
    v = golden_variant(window={"start": "22:00", "end": "04:00"})
    root = make_golden_store(tmp_path / "s", [v])

    def wrap_first(bundle, manifest):
        manifest["depart_range_s"] = [79200, 100800]
        routes = bundle / "routes.rou.xml.gz"
        text = gzip.decompress(routes.read_bytes()).decode()
        text = text.replace('<vehicle id="lorry_3" type="lorry" route="r_site" depart="79850"/>', "")
        early = '    <vehicle id="lorry_3" type="lorry" route="r_site" depart="3600"/>\n'
        text = text.replace("    <flow id=", early + "    <flow id=", 1)
        routes.write_bytes(gzip.compress(text.encode(), mtime=0))

    edit_world(root, "w1", wrap_first)
    with pytest.raises(InvalidInput, match="outside its declared depart_range_s"):
        fetch(root, v, tmp_path)


# ---------------------------------------------------------------- review follow-up (PR #6)


def test_departures_before_begin_are_counted(tmp_path):
    """SUMO drops these without a warning; 42 is the number SUMO 1.28.0 dropped for this window."""
    v = golden_variant(window={"start": "22:05", "end": "22:15"})
    root = make_golden_store(tmp_path / "s", [v])
    assert fetch(root, v, tmp_path).departures_before_begin == 42
    v0 = golden_variant()
    root0 = make_golden_store(tmp_path / "s0", [v0])
    assert fetch(root0, v0, tmp_path / "w0").departures_before_begin == 0


def test_unsorted_routes_refused(tmp_path):
    v = golden_variant()
    root = make_golden_store(tmp_path / "s", [v])

    def swap(bundle, manifest):
        routes = bundle / "routes.rou.xml.gz"
        text = gzip.decompress(routes.read_bytes()).decode()
        text = text.replace('depart="79850"', 'depart="79600"')  # lorry_3 now departs before lorry_2
        routes.write_bytes(gzip.compress(text.encode(), mtime=0))

    edit_world(root, "w1", swap)
    with pytest.raises(InvalidInput, match="not sorted by departure"):
        fetch(root, v, tmp_path)


def test_probability_flows_make_the_count_unknown(tmp_path):
    routes = tmp_path / "r.rou.xml"
    routes.write_text('<routes><flow id="f" route="x" begin="0" end="100" probability="0.1"/></routes>')
    assert bundles.departure_stats(routes, 50).before_begin is None
