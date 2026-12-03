"""Run config: the packaged run-config.yaml, or an override for tests (design §4.6; D4; R8.6)."""

import hashlib
from dataclasses import dataclass
from importlib.resources import files
from pathlib import Path
from typing import Literal

import yaml
from pydantic import ValidationError

from simkit.errors import InvalidInput, MissingInput
from simkit.ids import canonical_json
from simkit.models import RunConfig


@dataclass(frozen=True)
class LoadedConfig:
    config: RunConfig
    sha256: str
    source: Literal["packaged", "override"]


def _parse(text: str, where: str) -> RunConfig:
    try:
        return RunConfig.model_validate(yaml.safe_load(text))
    except (yaml.YAMLError, ValidationError) as exc:
        raise InvalidInput(f"run config {where} is invalid: {exc}") from exc


def config_hash(config: RunConfig) -> str:
    return hashlib.sha256(canonical_json(config.model_dump(mode="json"))).hexdigest()


def load(override: Path | None = None) -> LoadedConfig:
    """The packaged config, or `override` (marked as such in the run record)."""
    if override is None:
        text = files("simkit").joinpath("run-config.yaml").read_text(encoding="utf-8")
        config = _parse(text, "(packaged)")
        return LoadedConfig(config, config_hash(config), "packaged")
    if not override.is_file():
        raise MissingInput(f"run config override not found: {override}")
    config = _parse(override.read_text(encoding="utf-8"), str(override))
    return LoadedConfig(config, config_hash(config), "override")
