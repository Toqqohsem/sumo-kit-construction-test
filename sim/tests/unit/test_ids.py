import hashlib
import json

from simkit import ids, schema_export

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


def test_variant_id_matches_the_documented_formula():
    run = ids.RunInput.model_validate(VARIANT)
    params = {k: v for k, v in VARIANT.items() if k not in ("study_id", "variant_id")}
    canonical = json.dumps(params, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
    assert ids.variant_id(run) == hashlib.sha1(canonical).hexdigest()[:12]


def test_study_id_and_render_do_not_change_the_id():
    a = ids.variant_id_from_dict({k: v for k, v in VARIANT.items() if k != "study_id"})
    b = ids.variant_id_from_dict({**VARIANT, "study_id": "another-study", "render": True})
    assert a == b


def test_default_valued_fields_do_not_change_the_id():
    explicit = {**VARIANT, "baseline": False, "deliveries": [], "closures": [], "personas": None,
                "scenario": {**VARIANT["scenario"], "condition": "dry"}}
    assert ids.variant_id_from_dict(explicit) == ids.variant_id_from_dict(VARIANT)


def test_seed_changes_the_id():
    assert ids.variant_id_from_dict({**VARIANT, "seed": 8}) != ids.variant_id_from_dict(VARIANT)


def test_vectors_recompute():
    vectors = schema_export.variant_id_vectors()
    assert len(vectors) >= 10
    by_case = {v["case"]: v["variant_id"] for v in vectors}
    base = by_case["base"]
    assert by_case["render true (same id as base)"] == base
    assert by_case["condition set explicitly to its default 'dry' (same id as base)"] == base
    assert by_case["headway as float 6.0 (same id as 6)"] == base
    assert by_case["seed 2"] != base
    assert len({v["variant_id"] for v in vectors}) == len(vectors) - 3
