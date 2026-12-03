import pytest
from pydantic import ValidationError

from simkit import models

VARIANT = {
    "study_id": "klv-site01-night-v1",
    "variant_id": "0123456789ab",
    "seed": 7,
    "scenario": {
        "region": "klang-valley",
        "network_version": "v1",
        "population": "klv-2024-v1",
        "site": "site01",
        "window": {"start": "22:00", "end": "04:00"},
        "world_id": "w1",
    },
}


def test_run_input_minimal_is_valid():
    run = models.RunInput.model_validate(VARIANT)
    assert run.scenario.condition == "dry"
    assert run.deliveries == [] and run.render is False


def test_unknown_field_rejected():
    with pytest.raises(ValidationError):
        models.RunInput.model_validate({**VARIANT, "surprise": 1})
    with pytest.raises(ValidationError):
        models.RunInput.model_validate({**VARIANT, "scenario": {**VARIANT["scenario"], "demand_version": "d1"}})


@pytest.mark.parametrize(
    "study_id",
    ["Upper", "-lead", "has_underscore", "a" * 65, ""],
)
def test_study_id_pattern(study_id):  # D6
    with pytest.raises(ValidationError):
        models.RunInput.model_validate({**VARIANT, "study_id": study_id})


def test_study_id_max_length_accepted():
    models.RunInput.model_validate({**VARIANT, "study_id": "a" * 64})


@pytest.mark.parametrize("variant_id", ["0123456789AB", "0123456789a", "0123456789abc", "g123456789ab"])
def test_variant_id_form(variant_id):
    with pytest.raises(ValidationError):
        models.RunInput.model_validate({**VARIANT, "variant_id": variant_id})


@pytest.mark.parametrize("seed", [-1, 2**31])
def test_seed_range(seed):
    with pytest.raises(ValidationError):
        models.RunInput.model_validate({**VARIANT, "seed": seed})


def test_window_equal_ends_rejected():
    bad = {**VARIANT, "scenario": {**VARIANT["scenario"], "window": {"start": "22:00", "end": "22:00"}}}
    with pytest.raises(ValidationError):
        models.RunInput.model_validate(bad)


def test_delivery_departure_must_be_hhmm():
    delivery = {"fleet": "f", "count": 1, "origin": "o", "gate": "g", "first_departure": "25:00", "headway_min": 6}
    with pytest.raises(ValidationError):
        models.RunInput.model_validate({**VARIANT, "deliveries": [delivery]})


def test_network_manifest_requires_hashes_for_files():
    h = "0" * 64
    ok = {
        "region": "golden", "version": "v1", "net_file": "net.net.xml.gz", "netconvert_version": "1.28.0",
        "geo_referenced": False, "sites": ["golden"],
        "sha256": {"net.net.xml.gz": h, "sites/golden/gates.json": h},
    }
    models.NetworkManifest.model_validate(ok)
    with pytest.raises(ValidationError):
        models.NetworkManifest.model_validate({**ok, "sha256": {"net.net.xml.gz": h}})


def test_world_manifest_checks():
    h = "0" * 64
    ok = {
        "world_id": "w1", "region": "golden", "network_version": "v1", "population_version": "p1",
        "condition": "dry", "seed": 1, "sumo_version": "1.28.0", "time_base": models.TIME_BASE,
        "depart_range_s": [79200, 80100], "routes_file": "routes.rou.xml.gz", "sha256": {"routes.rou.xml.gz": h},
    }
    models.WorldManifest.model_validate(ok)
    for bad in (
        {**ok, "time_base": "seconds-since-0000-UTC"},
        {**ok, "depart_range_s": [100, 50]},
        {**ok, "sha256": {}},
    ):
        with pytest.raises(ValidationError):
            models.WorldManifest.model_validate(bad)


def test_packaged_run_config_validates():
    from importlib.resources import files

    import yaml

    data = yaml.safe_load(files("simkit").joinpath("run-config.yaml").read_text(encoding="utf-8"))
    cfg = models.RunConfig.model_validate(data)
    assert cfg.sumo_output_format == "xml"
    assert cfg.quality_gate.max_teleport_share == 0.01
    assert cfg.ssm.device_probability is None
