"""Canonical JSON and variant_id (design §4.4; R2.2; D5).

variant_id = first 12 hex characters of SHA-1 over the canonical JSON of the variant's
parameters plus seed. Left out: study_id, variant_id, render, and every field at its default
value, so a render re-run keeps its id and a field added later with a default changes no id.
M4's expand Lambda must reproduce scenarios/schema/variant-id-vectors.json.
"""

import hashlib
import json
from typing import Any

from simkit.models import RunInput

EXCLUDED = {"study_id", "variant_id", "render"}


def canonical_json(obj: Any) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def variant_params(run: RunInput) -> dict[str, Any]:
    return run.model_dump(mode="json", exclude=EXCLUDED, exclude_defaults=True)


def variant_id(run: RunInput) -> str:
    return hashlib.sha1(canonical_json(variant_params(run))).hexdigest()[:12]


def variant_id_from_dict(data: dict[str, Any]) -> str:
    """Id for a variant given as a dict; study_id and variant_id may be absent or placeholders."""
    filled = {"study_id": "x", "variant_id": "0" * 12, **data}
    return variant_id(RunInput.model_validate(filled))
