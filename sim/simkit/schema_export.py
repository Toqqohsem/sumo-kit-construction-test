"""Write scenarios/schema/ from simkit's models (R2.5): JSON Schemas, table schemas, id vectors.

`simkit schema --out DIR` regenerates everything; a host-only unit test checks the committed
files equal a fresh export.
"""

import copy
import json
from pathlib import Path
from typing import Any

from simkit import models, study, summary
from simkit.ids import variant_id_from_dict
from simkit.net import region as net_region
from simkit.net import sites as net_sites
from simkit.outputs.schemas import TABLES
from simkit.pop import config as pop_config
from simkit.scenario import models as scenario_models

MODEL_FILES = {
    "run-input.schema.json": models.RunInput,
    "run-record.schema.json": models.RunRecord,
    "run-config.schema.json": models.RunConfig,
    "network-manifest.schema.json": models.NetworkManifest,
    "world-manifest.schema.json": models.WorldManifest,
    "gates.schema.json": models.GateApproach,
    "study-spec.schema.json": study.StudySpec,
    "summary.schema.json": summary.Summary,
    "region.schema.json": net_region.Region,  # M3 R1.2, R4.9
    "site.schema.json": net_sites.SiteSpec,  # M3 R6.1
    "population-settings.schema.json": pop_config.Settings,  # M5a design §3
    "population-sources.schema.json": pop_config.SourcesFile,  # M5a design §4
    "trip-model.schema.json": pop_config.TripModel,  # M5a design §7 (a model that passed the gate)
    "persona-library.schema.json": scenario_models.PersonaLibrary,  # M5b design §3.3
    "fleet.schema.json": scenario_models.Fleet,  # M5b design §3.4
    "condition.schema.json": scenario_models.Condition,  # M5b design §3.5
    "closures.schema.json": scenario_models.ClosureFile,  # M5b design §3.6
    "origins.schema.json": scenario_models.OriginFile,  # M5b design §3.6
}


def _base_variant() -> dict[str, Any]:
    return {
        "seed": 1,
        "scenario": {
            "region": "klang-valley",
            "network_version": "v1",
            "population": "klv-2024-v1",
            "site": "site01",
            "window": {"start": "22:00", "end": "04:00"},
            "world_id": "w-0123456789ab",
        },
        "personas": "kl-mix-v0",
        "deliveries": [
            {
                "fleet": "concrete-mixer",
                "count": 24,
                "origin": "batching-plant-a",
                "gate": "north",
                "first_departure": "22:00",
                "headway_min": 6,
            }
        ],
        "closures": [{"id": "kerb-lane-gate-north", "enabled": False}],
    }


def _vector_inputs() -> list[tuple[str, dict[str, Any]]]:
    base = _base_variant()

    def variant(**changes):
        v = copy.deepcopy(base)
        for path, value in changes.items():
            target = v
            keys = path.split("__")
            for k in keys[:-1]:
                target = target[k] if not k.isdigit() else target[int(k)]
            last = keys[-1]
            if value is _DELETE:
                target.pop(last, None)
            else:
                target[last] = value
        return v

    return [
        ("base", base),
        ("seed 2", variant(seed=2)),
        ("headway as float 6.0 (same id as 6)", variant(deliveries__0__headway_min=6.0)),
        ("headway 10", variant(deliveries__0__headway_min=10)),
        ("condition set explicitly to its default 'dry' (same id as base)", variant(scenario__condition="dry")),
        ("condition flash-flood-closure", variant(scenario__condition="flash-flood-closure")),
        ("render true (same id as base)", variant(render=True)),
        ("baseline: no deliveries", variant(baseline=True, deliveries=[])),
        ("closure enabled", variant(closures=[{"id": "kerb-lane-gate-north", "enabled": True}])),
        ("non-ASCII origin", variant(deliveries__0__origin="loji-simen-Ā-é")),
        ("no personas (field at default)", variant(personas=_DELETE)),
        ("window crossing no midnight", variant(scenario__window={"start": "09:30", "end": "16:30"})),
    ]


class _Delete:
    pass


_DELETE = _Delete()


def variant_id_vectors() -> list[dict[str, Any]]:
    return [{"case": case, "input": data, "variant_id": variant_id_from_dict(data)} for case, data in _vector_inputs()]


def _dump(obj: Any) -> str:
    return json.dumps(obj, indent=2, ensure_ascii=False, sort_keys=False) + "\n"


def render() -> dict[str, str]:
    """Every exported file as relative path -> text."""
    files = {name: _dump(model.model_json_schema()) for name, model in MODEL_FILES.items()}
    for name, table in TABLES.items():
        files[f"tables/{name}.json"] = _dump(table.to_json())
    files["variant-id-vectors.json"] = _dump(
        {
            "doc": "variant_id = sha1(canonical JSON of the variant without study_id, variant_id, render "
            "and default-valued fields)[:12]; canonical JSON = sort_keys, separators (',', ':'), "
            "ensure_ascii False, UTF-8 (design §4.4, D5). M4's expand step must reproduce these.",
            "vectors": variant_id_vectors(),
        }
    )
    return files


def export(out: Path) -> list[Path]:
    written = []
    for rel, text in render().items():
        path = out / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8", newline="\n")
        written.append(path)
    return written
