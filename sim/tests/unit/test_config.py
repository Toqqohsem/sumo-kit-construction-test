import pytest

from simkit import config
from simkit.errors import InvalidInput, MissingInput


def test_packaged_config_loads_with_its_hash():
    loaded = config.load()
    assert loaded.source == "packaged"
    assert len(loaded.sha256) == 64
    assert loaded.config.edgedata_period_s == 300
    assert config.load().sha256 == loaded.sha256


def test_override_is_marked(tmp_path):
    packaged = config.load()
    text = packaged.config.model_dump_json()
    p = tmp_path / "cfg.yaml"
    p.write_text(text.replace('"sumo_output_format":"xml"', '"sumo_output_format":"parquet"'))
    loaded = config.load(p)
    assert loaded.source == "override"
    assert loaded.config.sumo_output_format == "parquet"
    assert loaded.sha256 != packaged.sha256


def test_same_content_same_hash_even_as_override(tmp_path):
    packaged = config.load()
    p = tmp_path / "same.yaml"
    p.write_text(packaged.config.model_dump_json())
    assert config.load(p).sha256 == packaged.sha256


def test_invalid_override_rejected(tmp_path):
    p = tmp_path / "bad.yaml"
    p.write_text("edgedata_period_s: -5\n")
    with pytest.raises(InvalidInput):
        config.load(p)


def test_missing_override(tmp_path):
    with pytest.raises(MissingInput):
        config.load(tmp_path / "nope.yaml")
