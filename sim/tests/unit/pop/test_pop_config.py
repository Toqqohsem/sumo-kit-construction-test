"""M5a task 1: settings, sources and trip-model files (design §3, §4, §7). Host-only."""

from pathlib import Path

import popfix
import pytest
import yaml

from simkit.errors import InvalidInput
from simkit.pop import config
from simkit.pop import sources as pop_sources

ROOT = Path(__file__).resolve().parents[4]
KV = ROOT / "scenarios" / "population"
needs_scenarios = pytest.mark.skipif(not KV.is_dir(), reason="scenarios/ is not in this checkout (inside the image)")


@needs_scenarios
def test_klang_valley_settings_and_sources_load_and_agree():
    settings = config.load_settings(KV / "klang-valley.yaml")
    sources = config.load_sources(KV / "sources.yaml")
    config.check_against_sources(settings, sources)
    assert [d.code for d in settings.districts_by_code()] == ["gom", "hlg", "klg", "klt", "kul", "pet", "pjy", "sep"]
    assert all(s.sha256 for s in sources.sources)  # pinned by task 12
    assert all(s.transcribed.document_sha256 for s in sources.sources if s.transcribed is not None)
    assert set(pop_sources.verify(settings, sources, KV)) == settings.source_ids()  # the committed files match
    assert settings.polygons.sha256 is None  # until M3's task 14 commits the polygons
    hulu = next(d for d in settings.districts if d.name == "Hulu Langat")
    assert hulu.spelling("lfs_district", 2019) == "Hulu Langat"
    assert hulu.spelling("lfs_district", 2024) == "Ulu Langat"
    assert hulu.spelling("population_district", 2019) == "Ulu Langat"
    kul = next(d for d in settings.districts if d.name == "Kuala Lumpur")
    assert kul.spelling("amenities_2024_t3_8", 2024) == "Kuala Lumpur" and kul.state_tables == ["labour", "income",
                                                                                                  "poverty"]
    assert kul.spelling("living_quarters_2020_t3", 2020) == "W.P. KUALA LUMPUR"


@needs_scenarios
def test_the_trip_model_template_fails_the_gate_with_every_reason():
    reasons = config.gate(config.load_trip_model(KV / "trip-model.yaml"), environ={})
    assert "approval missing: approval.by and approval.date must be set" in reasons
    assert any(r.startswith("TODO(calibration) at day_start") for r in reasons)
    assert any("TODO(calibration) at destination.rule" in r for r in reasons)
    assert len(reasons) > 10


def test_the_synthetic_settings_load(tmp_path):
    settings = config.load_settings(popfix.region(tmp_path))
    assert settings.region_code == "syn" and settings.fraction == 1
    assert [d.name for d in settings.districts_by_code()] == ["Alpha Vale", "Beta Ridge"]


def _settings(tmp_path, **changes) -> Path:
    return popfix.region(tmp_path, settings_changes=changes)


@pytest.mark.parametrize("change", [
    {"districts.1.code": "alp"},
    {"districts.0.names": {"default": "x", "lfs district": "y"}},
    {"districts.0.names": {"default": "x", "lfs_district@2020-2018": "y"}},
    {"districts.0.names": {"lfs_district": "y"}},
    {"sample_fraction": "1.5"},
    {"sample_fraction": "abc"},
    {"sample_fraction": "NaN"},
    {"sample_fraction": "sNaN"},
    {"sample_fraction": "Infinity"},
    {"region_code": "SY"},
    {"methods.head_min_age_band": "20-25"},
    {"attributes.labour.state_source": None},
])
def test_invalid_settings_are_refused(tmp_path, change):
    with pytest.raises(InvalidInput):
        config.load_settings(_settings(tmp_path, **change))


def test_a_name_key_must_name_a_known_source(tmp_path):
    path = _settings(tmp_path, **{"districts.0.names": {"default": "Alpha Vale", "no_such_table": "x"}})
    settings = config.load_settings(path)
    with pytest.raises(InvalidInput, match="unknown source"):
        config.check_against_sources(settings, config.load_sources(path.parent / "sources.yaml"))


def test_sources_rules(tmp_path):
    path = popfix.region(tmp_path)
    data = yaml.safe_load((path.parent / "sources.yaml").read_text(encoding="utf-8"))
    data["sources"].append(dict(data["sources"][0]))
    (tmp_path / "dup.yaml").write_text(yaml.safe_dump(data), encoding="utf-8")
    with pytest.raises(InvalidInput, match="repeat"):
        config.load_sources(tmp_path / "dup.yaml")
    data["sources"].pop()
    data["sources"][-1].pop("transcribed")
    (tmp_path / "bad.yaml").write_text(yaml.safe_dump(data), encoding="utf-8")
    with pytest.raises(InvalidInput, match="go together"):
        config.load_sources(tmp_path / "bad.yaml")


def test_the_synthetic_trip_model_is_refused_outside_tests_and_passes_inside(tmp_path):
    raw = config.load_trip_model(popfix.trip_model(tmp_path))
    assert any("synthetic fixture" in r for r in config.gate(raw, environ={}))
    assert config.gate(raw, environ={config.SYNTHETIC_ENV: "1"}) == []
    config.TripModel.model_validate(raw)


def test_day_start_mapping():
    start = config.hhmm_seconds("04:00")
    assert config.map_to_day(config.hhmm_seconds("01:00"), start) == 90_000
    assert config.map_to_day(config.hhmm_seconds("05:00"), start) == 18_000
