import gzip
import hashlib
import json
import xml.etree.ElementTree as ET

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


# ---------------------------------------------------------------- ticket #39: flows as SUMO 1.28.0 expands them

# Every time and every count pinned in MEASURED, DROPPED and the hour-long flow under them is one that the golden
# test tests/golden/test_m2_flows.py measured in SUMO 1.28.0 for the same flow (invented test values). SUMO's clock
# counts whole milliseconds. A begin, an end or a period ending in ...0004 or ...0006 went to the nearest
# millisecond: the "off-grid" pairs. A value that is a whole number of sixteenths of a second and lies exactly
# halfway between two milliseconds went up: the "halfway" pairs. A value written as a decimal half that binary
# floating point does not hold exactly, or an hourly period that as written is a half and whose rate it does not hold
# exactly, went up or down with the float product of the value, or of the float quotient 3600 / vehsPerHour, and
# 1000: the "product" cases; the docstring of bundles._ms has the rule in full. An hourly period whose float quotient
# times 1000 is exactly on a half, while the exact quotient of the float rate lies below that half, went up: the
# "hourly-quotient" case (ticket #89). The refusals further down are simkit's own choices, and the last test pins
# what main returned; SUMO was not measured on those inputs.
P1 = [0.0, 16.4, 32.8, 49.2, 65.6, 82.0, 98.4, 114.8, 131.2, 147.6, 164.0, 180.4, 196.8, 213.2, 229.6]
MEASURED = {
    "number-whole-period": ('begin="10" end="110" number="5"', [10.0, 30.0, 50.0, 70.0, 90.0]),
    "number-cut-period": ('begin="10" end="910" number="21"', [
        10.0, 52.857, 95.714, 138.571, 181.428, 224.285, 267.142, 309.999, 352.856, 395.713, 438.57, 481.427,
        524.284, 567.141, 609.998, 652.855, 695.712, 738.569, 781.426, 824.283, 867.14]),
    "number-cut-period-short": ('begin="10" end="110" number="7"',
                                [10.0, 24.285, 38.57, 52.855, 67.14, 81.425, 95.71]),
    "period-whole": ('begin="10" end="100" period="30"', [10.0, 40.0, 70.0]),
    "period-not-dividing": ('begin="10" end="100" period="40"', [10.0, 50.0, 90.0]),
    "period-half-second": ('begin="10" end="60" period="12.5"', [10.0, 22.5, 35.0, 47.5]),
    # 15 * 16.4 is 245.99999999999997 as a float and exactly 246; main listed a sixteenth departure at that float
    "period-inexact-in-binary-end-on-a-departure": ('begin="0" end="246" period="16.4"', P1),
    "period-inexact-in-binary": ('begin="0" end="300" period="16.4"', [*P1, 246.0, 262.4, 278.8, 295.2]),
    "vehsPerHour-whole-period": ('begin="10" end="100" vehsPerHour="120"', [10.0, 40.0, 70.0]),
    "vehsPerHour-rounded-period": ('begin="10" end="1810" vehsPerHour="7"', [10.0, 524.286, 1038.572, 1552.858]),
    "vehsPerHour-count-in-one-hour": ('begin="0" end="3600" vehsPerHour="13"', [
        0.0, 276.923, 553.846, 830.769, 1107.692, 1384.615, 1661.538, 1938.461, 2215.384, 2492.307, 2769.23,
        3046.153, 3323.076, 3599.999]),
    "off-grid-period-begin-below-half": ('begin="10.0004" end="100" period="30"', [10.0, 40.0, 70.0]),
    "off-grid-period-begin-above-half": ('begin="10.0006" end="100" period="30"', [10.001, 40.001, 70.001]),
    "off-grid-period-end-below-half": ('begin="10" end="100.0004" period="30"', [10.0, 40.0, 70.0]),
    "off-grid-period-end-above-half": ('begin="10" end="100.0006" period="30"', [10.0, 40.0, 70.0, 100.0]),
    "off-grid-period-period-below-half": ('begin="10" end="60" period="12.5004"', [10.0, 22.5, 35.0, 47.5]),
    "off-grid-period-period-above-half": ('begin="10" end="60" period="12.5006"', [10.0, 22.501, 35.002, 47.503]),
    "off-grid-number-begin-below-half": ('begin="10.0004" end="110" number="5"', [10.0, 30.0, 50.0, 70.0, 90.0]),
    "off-grid-number-begin-above-half": ('begin="10.0006" end="110" number="5"',
                                         [10.001, 30.0, 49.999, 69.998, 89.997]),
    "off-grid-number-end-below-half": ('begin="10" end="110.0004" number="11"', [
        10.0, 19.09, 28.18, 37.27, 46.36, 55.45, 64.54, 73.63, 82.72, 91.81, 100.9]),
    "off-grid-number-end-above-half": ('begin="10" end="110.0006" number="11"', [
        10.0, 19.091, 28.182, 37.273, 46.364, 55.455, 64.546, 73.637, 82.728, 91.819, 100.91]),
    "off-grid-vehsPerHour-begin-below-half": ('begin="10.0004" end="100" vehsPerHour="120"', [10.0, 40.0, 70.0]),
    "off-grid-vehsPerHour-begin-above-half": ('begin="10.0006" end="100" vehsPerHour="120"',
                                              [10.001, 40.001, 70.001]),
    "off-grid-vehsPerHour-end-below-half": ('begin="10" end="100.0004" vehsPerHour="120"', [10.0, 40.0, 70.0]),
    "off-grid-vehsPerHour-end-above-half": ('begin="10" end="100.0006" vehsPerHour="120"',
                                            [10.0, 40.0, 70.0, 100.0]),
    # exactly halfway between two milliseconds: ...0625 is 62.5 ms (an even millisecond below), ...1875 is 187.5 ms
    # (an odd one below). SUMO sent every one up; Python's round() sends the first of each pair down
    "halfway-period-begin-even-below": ('begin="10.0625" end="100" period="30"', [10.063, 40.063, 70.063]),
    "halfway-period-begin-odd-below": ('begin="10.1875" end="100" period="30"', [10.188, 40.188, 70.188]),
    "halfway-period-end-even-below": ('begin="10.062" end="100.0625" period="30"',
                                      [10.062, 40.062, 70.062, 100.062]),
    "halfway-period-end-odd-below": ('begin="10.187" end="100.1875" period="30"',
                                     [10.187, 40.187, 70.187, 100.187]),
    "halfway-period-period-even-below": ('begin="0" end="100" period="14.0625"', [
        0.0, 14.063, 28.126, 42.189, 56.252, 70.315, 84.378, 98.441]),
    "halfway-period-period-odd-below": ('begin="0" end="100" period="14.1875"', [
        0.0, 14.188, 28.376, 42.564, 56.752, 70.94, 85.128, 99.316]),
    # 3600 / 256 s is 14062.5 ms and 3600 / 153.6 s is 23437.5 ms
    "halfway-vehsPerHour-period-even-below": ('begin="0" end="100" vehsPerHour="256"', [
        0.0, 14.063, 28.126, 42.189, 56.252, 70.315, 84.378, 98.441]),
    "halfway-vehsPerHour-period-odd-below": ('begin="0" end="100" vehsPerHour="153.6"',
                                             [0.0, 23.438, 46.876, 70.314, 93.752]),
    "halfway-vehsPerHour-begin-even-below": ('begin="10.0625" end="100" vehsPerHour="120"',
                                             [10.063, 40.063, 70.063]),
    "halfway-vehsPerHour-begin-odd-below": ('begin="10.1875" end="100" vehsPerHour="120"',
                                            [10.188, 40.188, 70.188]),
    "halfway-vehsPerHour-end-even-below": ('begin="10.062" end="100.0625" vehsPerHour="120"',
                                           [10.062, 40.062, 70.062, 100.062]),
    "halfway-vehsPerHour-end-odd-below": ('begin="10.187" end="100.1875" vehsPerHour="120"',
                                          [10.187, 40.187, 70.187, 100.187]),
    "halfway-number-begin-even-below": ('begin="10.0625" end="110" number="5"',
                                        [10.063, 30.05, 50.037, 70.024, 90.011]),
    "halfway-number-begin-odd-below": ('begin="10.1875" end="110" number="5"',
                                       [10.188, 30.15, 50.112, 70.074, 90.036]),
    "halfway-number-end-even-below": ('begin="10.007" end="110.0625" number="11"', [
        10.007, 19.103, 28.199, 37.295, 46.391, 55.487, 64.583, 73.679, 82.775, 91.871, 100.967]),
    "halfway-number-end-odd-below": ('begin="10" end="110.1875" number="11"', [
        10.0, 19.108, 28.216, 37.324, 46.432, 55.54, 64.648, 73.756, 82.864, 91.972, 101.08]),
    # a value written as a decimal half that is not a whole number of sixteenths of a second, so its float is not
    # the written value. The float product with 1000 is below the half (16.0005: 16000.499999999998; 16.0035:
    # 16003.499999999998; 64.0015: 64001.49999999999; 128.0005: 128000.49999999999). SUMO sent every one down
    "product-below-half-period-begin-even-below": ('begin="16.0005" end="100" period="30"', [16.0, 46.0, 76.0]),
    "product-below-half-period-begin-odd-below": ('begin="16.0035" end="100" period="30"',
                                                  [16.003, 46.003, 76.003]),
    "product-below-half-period-end": ('begin="4.001" end="64.0015" period="30"', [4.001, 34.001]),
    "product-below-half-period-period": ('begin="0" end="100" period="16.0005"',
                                         [0.0, 16.0, 32.0, 48.0, 64.0, 80.0, 96.0]),
    "product-below-half-number-begin": ('begin="16.0005" end="116" number="5"', [16.0, 36.0, 56.0, 76.0, 96.0]),
    "product-below-half-number-end": ('begin="28" end="128.0005" number="11"', [
        28.0, 37.09, 46.18, 55.27, 64.36, 73.45, 82.54, 91.63, 100.72, 109.81, 118.9]),
    "product-below-half-vehsPerHour-begin": ('begin="16.0005" end="100" vehsPerHour="120"', [16.0, 46.0, 76.0]),
    "product-below-half-vehsPerHour-end": ('begin="4.001" end="64.0015" vehsPerHour="120"', [4.001, 34.001]),
    "product-below-half-period-begin-period-29.999": ('begin="16.0005" end="100" period="29.999"',
                                                      [16.0, 45.999, 75.998]),
    # the float product is above the half (16.0025: 16002.500000000002; 64.0365: 64036.50000000001; the hourly
    # period 3600 / 18.432 s: 195312.50000000003). SUMO sent every one up
    "product-above-half-period-begin": ('begin="16.0025" end="100" period="30"', [16.003, 46.003, 76.003]),
    "product-above-half-period-end": ('begin="4.036" end="64.0365" period="30"', [4.036, 34.036, 64.036]),
    "product-above-half-period-period": ('begin="0" end="100" period="16.0025"',
                                         [0.0, 16.003, 32.006, 48.009, 64.012, 80.015, 96.018]),
    "product-above-half-vehsPerHour-period": ('begin="0" end="600" vehsPerHour="18.432"',
                                              [0.0, 195.313, 390.626, 585.939]),
    # the float product is exactly on the half and the float is below the written value (10.0025, 10.0055,
    # 100.0015, 12.5025). SUMO sent every one up
    "product-on-half-float-below-period-begin-even-below": ('begin="10.0025" end="100" period="30"',
                                                            [10.003, 40.003, 70.003]),
    "product-on-half-float-below-period-begin-odd-below": ('begin="10.0055" end="100" period="30"',
                                                           [10.006, 40.006, 70.006]),
    "product-on-half-float-below-period-end": ('begin="10.001" end="100.0015" period="30"',
                                               [10.001, 40.001, 70.001, 100.001]),
    "product-on-half-float-below-period-period": ('begin="10" end="60" period="12.5025"',
                                                  [10.0, 22.503, 35.006, 47.509]),
    "product-on-half-float-below-period-begin-period-29.997": ('begin="10.0025" end="100" period="29.997"',
                                                               [10.003, 40.0, 69.997, 99.994]),
    # the float product is exactly on the half and the float is above the written value (10.0005, 100.0005,
    # 12.5005). SUMO sent every one up
    "product-on-half-float-above-period-begin": ('begin="10.0005" end="100" period="30"', [10.001, 40.001, 70.001]),
    "product-on-half-float-above-period-end": ('begin="10" end="100.0005" period="30"', [10.0, 40.0, 70.0, 100.0]),
    "product-on-half-float-above-period-period": ('begin="10" end="60" period="12.5005"',
                                                  [10.0, 22.501, 35.002, 47.503]),
    # ticket #89: the rate, 51.2, is not exact in binary floating point (the float lies above it). The float quotient
    # 3600 / 51.2 is exactly 70.3125 s and its float product with 1000 exactly 70312.5, on the half; the exact quotient
    # of the float rate lies below that half (all by arithmetic). SUMO made the vehicles 70.313 s apart; a reading
    # that takes the hourly period from the exact quotient gives 70.312 s (shown on a changed copy, ticket #89)
    "hourly-quotient-on-half-rate-inexact": ('begin="0" end="300" vehsPerHour="51.2"',
                                             [0.0, 70.313, 140.626, 210.939, 281.252]),
}
# The flow whose hourly period is on a half (3600 / 256 s is 14062.5 ms), over one hour: SUMO made 256 vehicles
# 14.063 s apart, and 128 of them from a begin of 1800. With the half sent down (14.062 s) the list holds 257 times,
# 129 of them before 1800: that is what the code returned before the tie was measured.
HOUR_ON_A_HALF = 'begin="0" end="3600" vehsPerHour="256"'
# (flow, the run's begin, the vehicles SUMO did not make because they were due before it)
DROPPED = [
    ("number-whole-period", 45, 2),
    ("number-cut-period", 310, 8),  # the eighth is due at 309.999, not at 310
    ("period-whole", 45, 2),
    ("period-whole", 40, 1),  # the one due exactly at the begin is made
    ("period-not-dividing", 55, 2),
    ("period-inexact-in-binary", 246, 15),  # the sixteenth is due exactly at 246 and is made; main counted 16
    ("vehsPerHour-whole-period", 45, 2),
    ("vehsPerHour-rounded-period", 600, 2),
    # the begin, 16.0005, went down to 16.000, so the second vehicle is due at 45.999, before the begin of 46
    ("product-below-half-period-begin-period-29.999", 46, 2),
    # the begin, 10.0025, went up to 10.003, so the second vehicle is due exactly at the begin of 40 and is made
    ("product-on-half-float-below-period-begin-period-29.997", 40, 1),
]


def flow(attributes: str) -> ET.Element:
    return ET.fromstring(f'<flow id="f" route="r" {attributes}/>')


def routes_file(tmp_path, body: str):
    path = tmp_path / "r.rou.xml"
    path.write_text(f"<routes>{body}</routes>")
    return path


@pytest.mark.parametrize("case", list(MEASURED))
def test_flow_times_are_the_times_sumo_gave(case):
    attributes, measured = MEASURED[case]
    assert bundles.flow_times(flow(attributes), "r.rou.xml") == measured  # exact: no rounding before comparing


def test_flow_times_counts_and_boundaries_sumo_gave():
    times = {case: bundles.flow_times(flow(attributes), "r.rou.xml") for case, (attributes, _) in MEASURED.items()}
    assert len(times["number-whole-period"]) == 5
    assert len(times["number-cut-period"]) == 21 and times["number-cut-period"][7] == 309.999
    hourly = times["vehsPerHour-count-in-one-hour"]
    assert len(hourly) == 14 and hourly[-1] == 3599.999  # 13 an hour for one hour: the 14th is due before the end
    assert len(times["period-whole"]) == 3  # the flow's end, 100, is not a fourth departure
    assert len(times["period-not-dividing"]) == 3  # 90 s / 40 s is 2.25: three departures, the last at 90
    assert len(times["period-inexact-in-binary-end-on-a-departure"]) == 15  # the flow's end, 246, is not a sixteenth
    assert times["period-inexact-in-binary"][15] == 246.0  # not 245.99999999999997
    assert len(times["off-grid-period-end-below-half"]) == 3  # an end of 100.0004 is 100.000: no vehicle at 100
    assert len(times["off-grid-period-end-above-half"]) == 4  # an end of 100.0006 is 100.001: a vehicle at 100
    assert len(times["halfway-period-end-even-below"]) == 4  # an end of 100.0625 is 100.063: a vehicle at 100.062
    assert len(times["halfway-period-end-odd-below"]) == 4  # an end of 100.1875 is 100.188: a vehicle at 100.187
    assert len(times["halfway-vehsPerHour-end-even-below"]) == 4
    assert len(times["halfway-vehsPerHour-end-odd-below"]) == 4
    assert times["halfway-vehsPerHour-period-even-below"][1] == 14.063  # 14062.5 ms is 14063 ms, not 14062
    assert len(times["product-below-half-period-end"]) == 2  # the end, 64.0015, went to 64.001: no vehicle at 64.001
    assert len(times["product-below-half-vehsPerHour-end"]) == 2
    assert len(times["product-above-half-period-end"]) == 3  # the end, 64.0365, went to 64.037: a vehicle at 64.036
    assert len(times["product-on-half-float-below-period-end"]) == 4  # 100.0015 went to 100.002: one at 100.001
    assert len(times["product-on-half-float-above-period-end"]) == 4  # 100.0005 went to 100.001: one at 100.000


def test_flow_with_an_hourly_period_on_a_half_millisecond_has_the_count_sumo_made(tmp_path):
    times = bundles.flow_times(flow(HOUR_ON_A_HALF), "r.rou.xml")
    assert len(times) == 256  # not 257
    assert times[:3] == [0.0, 14.063, 28.126]
    assert times[127:129] == [1786.001, 1800.064]  # the last one due before 1800 and the first one due after it
    assert times[-2:] == [3572.002, 3586.065]
    routes = routes_file(tmp_path, f'<flow id="f" route="r" {HOUR_ON_A_HALF}/>')
    assert bundles.departure_stats(routes, 1800).before_begin == 128  # not 129
    assert bundles.departure_stats(routes, 0).before_begin == 0


@pytest.mark.parametrize(("case", "begin", "dropped"), DROPPED, ids=[f"{c}-begin-{b}" for c, b, _ in DROPPED])
def test_departures_before_begin_of_a_flow_are_those_sumo_dropped(tmp_path, case, begin, dropped):
    routes = routes_file(tmp_path, f'<flow id="f" route="r" {MEASURED[case][0]}/>')
    assert bundles.departure_stats(routes, begin).before_begin == dropped
    assert bundles.departure_stats(routes, 0).before_begin == 0


@pytest.mark.parametrize("case", list(MEASURED))
def test_departures_first_and_last_stay_the_flows_begin_and_end(tmp_path, case):
    attributes = MEASURED[case][0]
    el = flow(attributes)
    stats = bundles.departure_stats(routes_file(tmp_path, f'<flow id="f" route="r" {attributes}/>'), 0)
    assert (stats.first, stats.last, stats.count) == (float(el.get("begin")), float(el.get("end")), 1)


@pytest.mark.parametrize("rate", ['period="30"', 'vehsPerHour="120"', 'number="3"', 'probability="0.1"', ""],
                         ids=["period", "vehsPerHour", "number", "probability", "no-rate"])
def test_flow_without_begin_refused(tmp_path, rate):
    """SUMO starts it at the simulation begin (measured), which the routes file does not hold."""
    reason = "r.rou.xml: flow 'f' has no begin: SUMO starts it at the simulation begin"
    with pytest.raises(InvalidInput, match=reason) as refused:
        bundles.flow_times(flow(f'end="100" {rate}'), "r.rou.xml")
    assert refused.value.exit_code == 2
    with pytest.raises(InvalidInput, match=reason):
        bundles.departure_stats(routes_file(tmp_path, f'<flow id="f" route="r" end="100" {rate}/>'), 50)


def test_flow_without_begin_after_a_later_vehicle_is_refused_for_its_missing_begin(tmp_path):
    """For its missing begin, not for its place in the file. On main the missing begin read as 0 and the order check
    said "0.0 after 20.0"."""
    routes = routes_file(tmp_path, '<vehicle id="v" route="r" depart="20"/>'
                                   '<flow id="f" route="r" end="100" period="30"/>')
    with pytest.raises(InvalidInput) as refused:
        bundles.departure_stats(routes, 50)
    assert "flow 'f' has no begin" in str(refused.value) and "not sorted" not in str(refused.value)


def test_world_with_a_flow_without_begin_refused(tmp_path):
    v = golden_variant()
    root = make_golden_store(tmp_path / "s", [v])

    def drop_begin(bundle, manifest):
        routes = bundle / "routes.rou.xml.gz"
        text = gzip.decompress(routes.read_bytes()).decode()
        assert '<flow id="bg_sw" route="r_sw" begin="79200" ' in text
        text = text.replace('<flow id="bg_sw" route="r_sw" begin="79200" ', '<flow id="bg_sw" route="r_sw" ')
        routes.write_bytes(gzip.compress(text.encode(), mtime=0))

    edit_world(root, "w1", drop_begin)
    with pytest.raises(InvalidInput, match="routes.rou.xml.gz: flow 'bg_sw' has no begin"):
        fetch(root, v, tmp_path)


NO_PERIOD = [
    'begin="10" end="110" number="0"',  # main: an uncaught ZeroDivisionError
    'begin="10" end="110" vehsPerHour="0"',  # main: an uncaught ZeroDivisionError
    'begin="10" end="110" number="-5"',
    'begin="10" end="110" vehsPerHour="-7"',
    'begin="10" end="110" period="0"',
    'begin="10" end="110" period="-30"',
    'begin="10" end="110" number="nan"',
    'begin="10" end="110" number="inf"',
    'begin="10" end="110" vehsPerHour="nan"',
    'begin="10" end="110" vehsPerHour="inf"',
    'begin="10" end="110" vehsPerHour="1e-320"',  # a period beyond any float
    'begin="10" number="5"',  # no end
    'begin="10" vehsPerHour="120"',
    'begin="10" period="30"',
    'begin="10" end="nan" number="5"',
    'begin="10" end="inf" vehsPerHour="120"',  # main: a loop without end
    'begin="nan" end="110" number="5"',
    'begin="inf" end="110" vehsPerHour="120"',
    'begin="110" end="10" number="5"',  # the end before the begin
    'begin="0" end="1" number="2000"',  # 0.5 ms between vehicles: zero whole milliseconds
    'begin="0" end="100" vehsPerHour="7200001"',  # a period below half a millisecond
    # the period form, in whole milliseconds since ticket #39 (what main did is read from its loop, never run, where
    # it says "a loop without end")
    'begin="10" end="inf" period="30"',  # main: a loop without end
    'begin="-inf" end="110" period="30"',  # main: a loop without end
    'begin="10" end="-inf" period="30"',  # main: no times
    'begin="inf" end="110" period="30"',  # main: no times
    'begin="nan" end="110" period="30"',  # main: no times
    'begin="10" end="nan" period="30"',
    'begin="10" end="110" period="nan"',
    'begin="10" end="110" period="inf"',  # no whole-millisecond value; main: no times
    'begin="10" end="110" period="1e306"',  # beyond any float in milliseconds; main: one time, 10.0
    'begin="0" end="1" period="0.0004"',  # zero whole milliseconds; main: 2500 times
    'begin="-inf" end="110" vehsPerHour="120"',  # main: a loop without end
    # ticket #89: a begin or an end that is infinite or not a number, in the number form and the vehsPerHour form, where
    # the entries above do not hold it (invented test values; SUMO was not measured on them)
    'begin="10" end="inf" number="5"',
    'begin="10" end="-inf" number="5"',
    'begin="inf" end="110" number="5"',
    'begin="-inf" end="110" number="5"',
    'begin="10" end="nan" vehsPerHour="120"',
    'begin="10" end="-inf" vehsPerHour="120"',
    'begin="nan" end="110" vehsPerHour="120"',
]


@pytest.mark.parametrize("attributes", NO_PERIOD)
def test_flow_without_an_end_or_a_positive_period_refused(attributes):
    with pytest.raises(InvalidInput, match="r.rou.xml: flow 'f' needs an end and a positive period"):
        bundles.flow_times(flow(attributes), "r.rou.xml")


@pytest.mark.parametrize("attributes", ['begin="10" end="inf" period="30"', 'begin="-inf" end="110" period="30"',
                                        'begin="nan" end="110" period="30"',
                                        'begin="-inf" end="110" vehsPerHour="120"'])
def test_departure_stats_refuses_a_flow_with_a_non_finite_begin_or_end(tmp_path, attributes):
    with pytest.raises(InvalidInput, match="r.rou.xml: flow 'f' needs an end and a positive period") as refused:
        bundles.departure_stats(routes_file(tmp_path, f'<flow id="f" route="r" {attributes}/>'), 50)
    assert refused.value.exit_code == 2


@pytest.mark.parametrize("number", ["2.5", "0.5", "21.000001"])
def test_flow_with_a_number_that_is_not_whole_refused(tmp_path, number):
    attributes = f'begin="10" end="110" number="{number}"'
    reason = "r.rou.xml: flow 'f' needs a whole number of vehicles, not number="
    with pytest.raises(InvalidInput, match=reason):
        bundles.flow_times(flow(attributes), "r.rou.xml")
    with pytest.raises(InvalidInput, match=reason):
        bundles.departure_stats(routes_file(tmp_path, f'<flow id="f" route="r" {attributes}/>'), 0)


@pytest.mark.parametrize("attributes", ['begin="x" end="110" number="5"', 'begin="10" end="x" vehsPerHour="120"',
                                        'begin="10" end="110" number="five"', 'begin="10" end="110" vehsPerHour="x"',
                                        'begin="10" end="110" period="x"', 'begin="" end="110" period="30"'])
def test_flow_with_a_non_numeric_time_attribute_still_refused(attributes):
    with pytest.raises(InvalidInput, match="r.rou.xml: flow 'f' has a non-numeric time attribute"):
        bundles.flow_times(flow(attributes), "r.rou.xml")


def test_flow_forms_outside_the_measured_ones_keep_what_they_did():
    # Not measured: every value below is what main's bundles.py returned for the same flow, kept unchanged by
    # ticket #39. SUMO 1.28.0 was not run on a flow with two rate attributes, on perHour, on a probability flow or
    # on an empty interval, so none of these values says what SUMO does.
    # precedence: period, then vehsPerHour, then number
    assert bundles.flow_times(flow('begin="10" end="100" period="30" vehsPerHour="7" number="2"'), "r") == [10, 40, 70]
    assert bundles.flow_times(flow('begin="10" end="100" vehsPerHour="120" number="2"'), "r") == [10, 40, 70]
    assert bundles.flow_times(flow('begin="10" end="100" period="30" vehsPerHour="x" number="0"'), "r") == [10, 40, 70]
    # none of the three: a flow that cannot be counted
    assert bundles.flow_times(flow('begin="10" end="100" probability="0.1"'), "r") is None
    assert bundles.flow_times(flow('begin="10" end="100" perHour="120"'), "r") is None
    assert bundles.flow_times(flow('begin="10" end="100"'), "r") is None
    # an empty interval has no departure
    assert bundles.flow_times(flow('begin="100" end="100" period="30"'), "r") == []
    assert bundles.flow_times(flow('begin="100" end="100" vehsPerHour="120"'), "r") == []
