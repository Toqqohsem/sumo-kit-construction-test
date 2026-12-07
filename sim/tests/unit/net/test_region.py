"""Region file model and district lookup (M3 R1.1-R1.4, R4.9; D2; OQ-15). Host-only, no SUMO."""

from pathlib import Path

import pytest
import yaml

from simkit.errors import InvalidInput, MissingInput
from simkit.net.region import Boundary, Region, load_region, match_districts, normalise, with_lookup

ROOT = Path(__file__).resolve().parents[4]
KLANG_VALLEY = ROOT / "scenarios" / "regions" / "klang-valley.yaml"
FS_DISTRICTS = ["Kuala Lumpur", "Putrajaya", "Petaling", "Klang", "Gombak", "Hulu Langat", "Sepang", "Kuala Langat"]


def region_data(**changes) -> dict:
    data = {
        "region": "fixture",
        "source": "test",
        "districts": [{"name": "Alpha"}, {"name": "Beta Hulu", "aliases": ["Beta Ulu"]}],
        "extract": {"url": None, "sha256": None, "osm_timestamp": None},
        "checks": {
            "main_road_classes": ["primary"],
            "dead_end_scope": "main",
            "island_min_length_m": 0,
            "test_run": {"period_s": 10, "duration_s": 3600, "end_extra_s": 3600, "seed": 42},
            "geo_tolerance_m": 1.0,
            "geo_sample_junctions": 50,
        },
    }
    data.update(changes)
    return data


@pytest.mark.skipif(not KLANG_VALLEY.exists(), reason="scenarios/ is not in this checkout (inside the image)")
def test_klang_valley_has_the_eight_fs_districts_and_no_ids_yet():
    loaded = load_region(KLANG_VALLEY)
    r = loaded.region
    assert r.region == "klang-valley"
    assert [d.name for d in r.districts] == FS_DISTRICTS  # FS › Scale › The first world (R1.1)
    assert all(d.osm_relation is None for d in r.districts)  # filled from the extract, never from memory (D2)
    assert r.extract.sha256 is None and not r.pinned()
    assert [d.aliases for d in r.districts if d.name == "Hulu Langat"] == [["Ulu Langat"]]
    assert len(loaded.sha256) == 64


def test_load_region_errors(tmp_path):
    with pytest.raises(MissingInput):
        load_region(tmp_path / "nope.yaml")
    bad = tmp_path / "bad.yaml"
    bad.write_text(yaml.safe_dump(region_data(surprise=1)), encoding="utf-8")
    with pytest.raises(InvalidInput, match="surprise"):
        load_region(bad)


@pytest.mark.parametrize(
    "change",
    [
        {"districts": []},
        {"districts": [{"name": "A"}, {"name": "B", "aliases": ["a"]}]},  # alias collides with another name
        {"districts": [{"name": "A", "osm_relation": 5}, {"name": "B", "osm_relation": 5}]},
        {"region": "Klang Valley"},
        {"checks": {**region_data()["checks"], "dead_end_scope": "some"}},
        {"checks": {**region_data()["checks"], "geo_tolerance_m": 0}},
    ],
)
def test_invalid_regions_are_refused(change):
    with pytest.raises(ValueError):
        Region.model_validate(region_data(**change))


def test_normalise_ignores_case_and_spacing():
    assert normalise("  Hulu   LANGAT ") == normalise("hulu langat")


def test_lookup_by_name_and_alias_records_what_matched():
    r = Region.model_validate(region_data())
    b = [Boundary(10, "Alpha", "6"), Boundary(20, "beta ulu", "6"), Boundary(30, "Gamma", "8")]
    m = match_districts(r, b)
    assert [(x.district, x.relation, x.osm_name, x.admin_level, x.matched_on) for x in m] == [
        ("Alpha", 10, "Alpha", "6", "Alpha"),
        ("Beta Hulu", 20, "beta ulu", "6", "Beta Ulu"),
    ]


def test_lookup_stops_on_zero_or_several_matches_and_names_every_district():
    r = Region.model_validate(region_data())
    b = [Boundary(10, "Alpha", "6"), Boundary(11, "Alpha", "8")]
    with pytest.raises(InvalidInput) as exc:
        match_districts(r, b)
    msg = str(exc.value)
    assert "Alpha: 2 relations match" in msg and "r10" in msg and "r11" in msg
    assert "Beta Hulu: no boundary=administrative relation" in msg


def test_name_and_alias_matching_the_same_relation_is_one_match():
    r = Region.model_validate(region_data())
    b = [Boundary(10, "Alpha", "6"), Boundary(20, "Beta Hulu", "6")]
    assert [x.relation for x in match_districts(r, b)] == [10, 20]


def test_recorded_ids_must_still_exist_with_the_same_name():
    data = region_data()
    data["districts"] = [{"name": "Alpha", "osm_relation": 10}, {"name": "Beta Hulu", "osm_relation": 20}]
    r = Region.model_validate(data)
    ok = match_districts(r, [Boundary(10, "alpha", "6"), Boundary(20, "Beta Hulu", "6"), Boundary(21, "Alpha", "8")])
    assert [(x.relation, x.matched_on) for x in ok] == [(10, "recorded id"), (20, "recorded id")]
    with pytest.raises(InvalidInput, match="Alpha: recorded relation 10 is not in the extract"):
        match_districts(r, [Boundary(20, "Beta Hulu", "6")])
    with pytest.raises(InvalidInput, match="now named 'Omega'"):
        match_districts(r, [Boundary(10, "Omega", "6"), Boundary(20, "Beta Hulu", "6")])


def test_with_lookup_fills_ids_and_pin_and_still_validates():
    r = Region.model_validate(region_data())
    m = match_districts(r, [Boundary(10, "Alpha", "6"), Boundary(20, "Beta Ulu", "6")])
    data = with_lookup(r, m, "https://example.invalid/x.osm.pbf", "a" * 64, "2026-12-01T21:21:02Z")
    filled = Region.model_validate(data)
    assert filled.pinned()
    assert [(d.osm_relation, d.osm_name) for d in filled.districts] == [(10, "Alpha"), (20, "Beta Ulu")]
    assert filled.extract.url == "https://example.invalid/x.osm.pbf"
    assert filled.districts[1].aliases == ["Beta Ulu"]
