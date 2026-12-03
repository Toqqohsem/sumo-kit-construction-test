"""Shared pytest helpers. Every test module must import without SUMO (R12.2).

`make_golden_store` lays the committed golden bundles out as a store (the same layout
sim/tools/golden_store.sh builds for the image) and writes studies/<study>/variants.jsonl.
"""

import hashlib
import json
import shutil
from pathlib import Path

import pytest

from simkit.ids import variant_id_from_dict

GOLDEN = Path(__file__).resolve().parent / "golden"
STUDY = "golden"


def golden_variant(world: str = "w1", seed: int = 1, **overrides) -> dict:
    data = {
        "study_id": STUDY,
        "seed": seed,
        "scenario": {
            "region": "golden",
            "network_version": "v1",
            "population": "golden-synthetic",
            "site": "golden",
            "window": {"start": "22:00", "end": "22:15"},
            "world_id": f"golden-{world}",
        },
    }
    scenario_keys = {"region", "network_version", "population", "site", "window", "world_id", "condition"}
    for k, v in overrides.items():
        if k in scenario_keys:
            data["scenario"][k] = v
        else:
            data[k] = v
    data["variant_id"] = variant_id_from_dict(data)
    return data


def make_golden_store(root: Path, variants: list[dict] | None = None) -> Path:
    shutil.copytree(GOLDEN / "net", root / "inputs" / "net" / "golden" / "v1")
    for world in ("w1", "w1-overload"):
        shutil.copytree(GOLDEN / "worlds" / world, root / "worlds" / f"golden-{world}")
    study = root / "studies" / STUDY
    study.mkdir(parents=True)
    lines = [json.dumps(v, ensure_ascii=False) for v in (variants or [golden_variant()])]
    (study / "variants.jsonl").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return root


def rehash(bundle: Path) -> None:
    """Recompute every sha256 in a bundle's manifest after a test edited its files."""
    manifest = json.loads((bundle / "manifest.json").read_text(encoding="utf-8"))
    for rel in manifest["sha256"]:
        manifest["sha256"][rel] = hashlib.sha256((bundle / rel).read_bytes()).hexdigest()
    (bundle / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")


@pytest.fixture
def golden_store(tmp_path):
    return make_golden_store(tmp_path / "store")
