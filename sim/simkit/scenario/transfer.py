"""Getting a study's libraries to its runs (M5b D3; R6.1, R6.2; design §4). Light.

`sim study start` uploads each library file once to `studies/<id>/libraries/<kind>/<name>.yaml`, then a manifest of
their SHA-256s. Each run reads only what its variant needs, checks each file's hash and gates it again. A missing
manifest or key exits 3; a hash mismatch exits 2. An enabled closure is the exception: whatever is missing, the
closures hook exits 2 (R5.6), which M4's redrive and Spot checks rely on.
"""

import hashlib
import json
from dataclasses import dataclass, field
from pathlib import Path

import yaml

from simkit.errors import InvalidInput, MissingInput
from simkit.models import RunInput
from simkit.scenario import library
from simkit.scenario.models import ClosureFile, Condition, Fleet, OriginFile, PersonaLibrary

MANIFEST = "manifest.json"
DRY = "dry"


def prefix(study_id: str) -> str:
    return f"studies/{study_id}/libraries/"


def key(kind: str, name: str) -> str:
    return f"{kind}/{name}"


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def manifest_bytes(files: dict[str, bytes]) -> bytes:
    """The manifest for `{"<kind>/<name>": file bytes}`: sorted keys, one SHA-256 each."""
    return (json.dumps({k: sha256(v) for k, v in sorted(files.items())}, indent=2, sort_keys=True) + "\n").encode()


@dataclass(frozen=True)
class Libraries:
    personas: PersonaLibrary | None = None
    fleets: dict[str, Fleet] = field(default_factory=dict)
    condition: Condition | None = None
    origins: OriginFile | None = None
    closures: ClosureFile | None = None
    fleet_classes: tuple[str, ...] = ()  # of every fleet the study names, for closures in every run (D9)
    shas: dict[str, str] = field(default_factory=dict)  # "<kind>/<name>" -> sha256, of the files loaded
    closures_missing: str | None = None  # why the site's closure file, listed in the manifest, could not be read


def needs(run: RunInput) -> list[tuple[str, str]]:
    """The library files this variant needs, besides the closure file."""
    out = []
    if run.personas:
        out.append(("personas", run.personas))
    out += sorted({("fleets", d.fleet) for d in run.deliveries})
    if run.scenario.condition != DRY:
        out.append(("conditions", run.scenario.condition))
    if run.deliveries:
        out.append(("origins", run.scenario.region))
    return out


def _load(store, study_id: str, manifest: dict, kind: str, name: str, region: str, workdir: Path, environ):
    k = key(kind, name)
    if k not in manifest:
        raise MissingInput(f"{prefix(study_id)}{MANIFEST} lists no {k}")
    data = store.read_bytes(f"{prefix(study_id)}{k}.yaml")
    got = sha256(data)
    if got != manifest[k]:
        raise InvalidInput(f"{prefix(study_id)}{k}.yaml has sha256 {got}, the manifest pins {manifest[k]} (R6.2)")
    dest = workdir / "inputs" / "libraries" / kind / f"{name}.yaml"
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(data)
    raw = yaml.safe_load(data.decode("utf-8"))
    reasons = library.gate(kind, raw, name, region, environ)
    if reasons:
        raise InvalidInput(f"{k} fails its gate: " + "; ".join(reasons))
    return library.KINDS[kind].model_validate(raw), got


def fetch(store, run: RunInput, workdir: Path, environ=None) -> Libraries | None:
    """The libraries this variant needs, checked; None when it needs none and enables no closure."""
    need = needs(run)
    closures_on = any(c.enabled for c in run.closures)
    if not need and not closures_on:
        return None
    mkey = f"{prefix(run.study_id)}{MANIFEST}"
    if not store.exists(mkey):
        if need:
            raise MissingInput(f"{mkey} not found: the study names libraries the CLI did not upload")
        return Libraries()  # closures only: the closures hook exits 2 (R5.6)
    try:
        manifest = json.loads(store.read_bytes(mkey).decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise InvalidInput(f"{mkey} is not a JSON manifest: {exc}") from exc
    if not isinstance(manifest, dict) or not all(isinstance(v, str) for v in manifest.values()):
        raise InvalidInput(f"{mkey} is not a manifest of '<kind>/<name>': sha256")
    region = run.scenario.region
    loaded: dict[tuple[str, str], object] = {}
    shas: dict[str, str] = {}
    for kind, name in need:
        loaded[(kind, name)], shas[key(kind, name)] = _load(store, run.study_id, manifest, kind, name, region,
                                                            workdir, environ)
    closure_file = None
    closures_missing = None
    classes: tuple[str, ...] = ()
    if closures_on:  # whatever is missing here exits 2, never 3 (R5.6; design §4)
        site_key = key("closures", run.scenario.site)
        if site_key in manifest:
            try:
                closure_file, shas[site_key] = _load(store, run.study_id, manifest, "closures", run.scenario.site,
                                                     region, workdir, environ)
            except MissingInput as exc:
                closures_missing = str(exc)  # the closures hook then exits 2 with this reason (R5.6)
        study_fleets = sorted(k.split("/", 1)[1] for k in manifest if k.startswith("fleets/"))
        for name in study_fleets:  # every fleet of the study, so a baseline closes what its variants close (D9)
            if ("fleets", name) not in loaded:
                try:
                    loaded[("fleets", name)], shas[key("fleets", name)] = _load(
                        store, run.study_id, manifest, "fleets", name, region, workdir, environ)
                except MissingInput as exc:
                    raise InvalidInput(f"a closure needs the study's fleet classes, and {exc}") from exc
        classes = tuple(sorted({loaded[("fleets", n)].vclass for n in study_fleets}))
    return Libraries(
        personas=loaded.get(("personas", run.personas)) if run.personas else None,
        fleets={n: m for (k, n), m in loaded.items() if k == "fleets"},
        condition=loaded.get(("conditions", run.scenario.condition)),
        origins=loaded.get(("origins", region)),
        closures=closure_file,
        closures_missing=closures_missing,
        fleet_classes=classes,
        shas=dict(sorted(shas.items())),
    )
