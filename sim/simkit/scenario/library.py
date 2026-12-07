"""Load and gate library files; the approval lock (M5b design §3.1; R1.2-R1.5; D2, D14-D16). Light.

The gate returns every reason a file cannot be used, as M5a's trip-model gate does. A file is used only when the
list is empty: approved, no `TODO(calibration)`, every source named, and its kind's rules met.
"""

import hashlib
import os
import re
from pathlib import Path

import yaml
from pydantic import ValidationError

from simkit.errors import InvalidInput, MissingInput
from simkit.scenario import defaults as sumo_defaults
from simkit.scenario.models import KINDS, STYLES, TODO, VERSIONED, Library, Number
from simkit.scenario.schedule import STEP_S

SYNTHETIC = "synthetic fixture"  # unit tests only (R1.5)
GOLDEN = "golden fixture"  # the golden network only, in any environment (D15)
SYNTHETIC_ENV = "SIMKIT_ALLOW_SYNTHETIC_LIBRARIES"
GOLDEN_REGION = "golden"
ASSUMPTION = "assumption"
SUMO_DEFAULTS = "sumo-1.28-defaults"  # a built-in source: the value equals the packaged default (design §3.4)
LOCK = "libraries.lock"
VERSION_ID = re.compile(r"^[a-z0-9][a-z0-9-]*-v(0|[1-9][0-9]*)$")
NO_BASIS = ("angry", "anxious", "dissociative")  # R2.4: no shift without a published source
# FS › How: directions per style, as (parameter, "ge" | "le") against the default
DIRECTIONS = {
    "careful": (("tau", "ge"), ("minGap", "ge"), ("speedFactor", "le"), ("lcAssertive", "le")),
    "risky": (("tau", "le"), ("speedFactor", "ge"), ("lcAssertive", "ge"), ("lcPushy", "ge"),
              ("jmIgnoreFoeProb", "ge")),
}
FLEET_PARAMS = {"length_m": "length", "width_m": "width", "accel": "accel", "decel": "decel", "mass_kg": "mass"}
# The value ranges SUMO 1.28 accepts for a vType parameter: its XSD (data/xsd/types/route.xsd: positiveFloatType,
# nonNegativeFloatType, jmDriveAfterRedTime's -1), and, for the two probabilities, SUMO's vType documentation
# ([0, 1]). A value outside them either fails the XSD at run time, after the start succeeded, or runs silently.
POSITIVE = ("accel", "decel", "length", "mass", "maxSpeed", "speedFactor", "tau", "width")
NON_NEGATIVE = ("jmIgnoreFoeProb", "lcAssertive", "minGap", "minGapLat", "speedDev")
PROBABILITY = ("jmIgnoreFoeProb", "lcPushy")
MULTI_ONCE = ("lane_speed_factor", "closed_edges")  # one of each per condition file (see _conditions)


def path_for(base: Path, kind: str, name: str) -> Path:
    return Path(base) / kind / f"{name}.yaml"


def read_raw(path: Path):
    try:
        return yaml.safe_load(path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise MissingInput(f"library file {path} not found") from exc
    except yaml.YAMLError as exc:
        raise InvalidInput(f"library file {path} is not YAML: {exc}") from exc


def todo_paths(obj, path: str = "") -> list[str]:
    out = []
    if isinstance(obj, dict):
        for k in sorted(obj, key=str):
            out += todo_paths(obj[k], f"{path}.{k}" if path else str(k))
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            out += todo_paths(v, f"{path}[{i}]")
    elif isinstance(obj, str) and TODO in obj:
        out.append(path)
    return out


def _source_refs(obj, path: str = "") -> list[tuple[str, str]]:
    """(path, source) for every value that names a source."""
    out = []
    if isinstance(obj, dict):
        if isinstance(obj.get("source"), str):
            out.append((path, obj["source"]))
        for k in sorted(obj, key=str):
            out += _source_refs(obj[k], f"{path}.{k}" if path else str(k))
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            out += _source_refs(v, f"{path}[{i}]")
    return out


def _num(v) -> float | None:
    return v.value if isinstance(v, Number) else None


def gate(kind: str, raw, name: str, region: str | None, environ=None, step: float = STEP_S) -> list[str]:
    """Every reason `raw` (a library file of `kind`, named `name`) cannot be used in a study of `region`."""
    environ = os.environ if environ is None else environ
    if kind not in KINDS:
        return [f"unknown library kind {kind!r}"]
    if not isinstance(raw, dict):
        return [f"{kind}/{name}: not a mapping"]
    reasons: list[str] = []
    if raw.get("id") != name:
        reasons.append(f"{kind}/{name}: id {raw.get('id')!r} must equal the file name {name!r}")
    if kind in VERSIONED and not VERSION_ID.match(str(raw.get("id"))):
        reasons.append(f"{kind}/{name}: id must end in a version, -v<N> (R1.1, D14)")
    approval = raw.get("approval") if isinstance(raw.get("approval"), dict) else {}
    by = approval.get("by")
    if not by or not approval.get("date"):
        reasons.append(f"{kind}/{name}: approval missing: approval.by and approval.date must be set (R1.3)")
    elif "fixture" in str(by).lower() and by not in (SYNTHETIC, GOLDEN):
        reasons.append(f"{kind}/{name}: approval.by {by!r} looks like a fixture approver but is not exactly "
                       f"'{SYNTHETIC}' or '{GOLDEN}' (R1.5, D15)")
    elif by == SYNTHETIC and environ.get(SYNTHETIC_ENV) != "1":
        reasons.append(f"{kind}/{name}: approved by '{SYNTHETIC}', a test fixture, refused outside tests (R1.5)")
    elif by == GOLDEN and region != GOLDEN_REGION:
        reasons.append(f"{kind}/{name}: approved by '{GOLDEN}', valid only in a study of region "
                       f"'{GOLDEN_REGION}', not {region!r} (D15)")
    reasons += [f"{kind}/{name}: {TODO} at {p}" for p in todo_paths(raw)]

    sources = raw.get("sources") or []
    ids = [s.get("id") for s in sources if isinstance(s, dict)]
    if len(ids) != len(set(ids)):
        reasons.append(f"{kind}/{name}: source ids repeat")
    allowed = set(ids) | {ASSUMPTION} | ({SUMO_DEFAULTS} if kind == "fleets" else set())
    for path, src in _source_refs({k: v for k, v in raw.items() if k != "sources"}):
        if TODO not in src and src not in allowed:
            reasons.append(f"{kind}/{name}: {path}: source {src!r} is not an entry in sources")

    try:
        model = KINDS[kind].model_validate(raw)
    except ValidationError as exc:  # every shape error; the kind rules need the model, so they wait for a valid shape
        reasons += [f"{kind}/{name}: shape: {e['loc']}: {e['msg']}" for e in exc.errors()]
        return sorted(set(reasons))
    rules = {"personas": _personas, "fleets": _fleets, "conditions": _conditions, "closures": _closures,
             "origins": _origins}[kind]
    reasons += [f"{kind}/{name}: {r}" for r in rules(model, step)]
    return sorted(set(reasons))


def load(kind: str, name: str, base: Path, region: str | None, environ=None) -> Library:
    """The model of a library file that passes its gate; otherwise exit 2 with every reason."""
    raw = read_raw(path_for(base, kind, name))
    reasons = gate(kind, raw, name, region, environ)
    if reasons:
        raise InvalidInput(f"{kind}/{name} fails its gate: " + "; ".join(reasons))
    return KINDS[kind].model_validate(raw)


# ---------------------------------------------------------------- kind rules


def range_reasons(where: str, param: str, value: float) -> list[str]:
    """A parameter value outside what SUMO 1.28 accepts (POSITIVE, NON_NEGATIVE, PROBABILITY)."""
    if param in POSITIVE and value <= 0:
        return [f"{where}: SUMO needs a positive {param}, not {value}"]
    if param in NON_NEGATIVE and value < 0:
        return [f"{where}: SUMO needs a {param} of at least 0, not {value}"]
    if param in PROBABILITY and not 0 <= value <= 1:
        return [f"{where}: {param} is a probability, in [0, 1], not {value}"]
    if param == "jmDriveAfterRedTime" and value < 0 and value != -1:
        return [f"{where}: SUMO needs a jmDriveAfterRedTime of at least 0, or -1 (off), not {value}"]
    return []


def _shift_reasons(where: str, shifts: dict, defaults: dict, style: str | None, step: float) -> list[str]:
    out = []
    for param, sh in sorted(shifts.items()):
        d = defaults[param]
        if sh.factor is not None:
            f = _num(sh.factor)
            if d <= 0:
                out.append(f"{where}.{param}: factor on a default of {d} cannot shift it; use set")
                continue
            if f is not None and f <= 0:
                out.append(f"{where}.{param}: a factor must be positive, not {f}; use set for a fixed value")
                continue
            value = None if f is None else d * f
        else:
            value = _num(sh.set)
        if style in NO_BASIS:
            src = (sh.factor or sh.set).source if isinstance(sh.factor or sh.set, Number) else None
            if src == ASSUMPTION:
                out.append(f"{where}.{param}: {style} may shift only with a published source, not assumption (R2.4)")
        if value is None:
            continue
        out += range_reasons(f"{where}.{param}", param, value)
        for p, op in DIRECTIONS.get(style or "", ()):
            if p == param and ((op == "ge" and value < d) or (op == "le" and value > d)):
                word = "at least" if op == "ge" else "at most"
                out.append(f"{where}.{param}: {style} must be {word} the default {d} (FS › How), not {value}")
        if param == "tau" and value < step:
            out.append(f"{where}.tau: {value} is below the step of {step} s (OQ-17)")
    return out


def _personas(m, step: float) -> list[str]:
    d = sumo_defaults.load()["classes"]
    out = []
    shares = [_num(s.share) for s in m.styles.values()]
    if all(v is not None for v in shares):
        if any(v < 0 for v in shares):
            out.append("styles: a share is negative")
        if abs(sum(shares) - 1.0) > 1e-9:
            out.append(f"styles: shares sum to {sum(shares)}, not 1")
    for style in sorted(set(m.styles) - set(STYLES)):
        out.append(f"styles.{style}: not one of FS's five styles {list(STYLES)} (OQ-4); FS's direction rules and "
                   "R2.4 name only these")
    if m.calibrated and m.id.endswith("-v0"):
        out.append("calibrated: a v0 library is uncalibrated (R2.7)")
    for style, s in sorted(m.styles.items()):
        out += _shift_reasons(f"styles.{style}.shift", s.shift, d["passenger"], style, step)
    for cls, spec in sorted(m.classes.items()):
        out += _shift_reasons(f"classes.{cls}.shift", spec.shift, d[cls], None, step)
    return out


def _fleets(m, step: float) -> list[str]:
    d = sumo_defaults.load()["classes"][m.vclass]
    out = []
    for field, param in FLEET_PARAMS.items():
        v = getattr(m, field)
        if isinstance(v, Number):
            if v.value <= 0:
                out.append(f"{field}: must be positive, not {v.value}")
            if v.source == SUMO_DEFAULTS and v.value != d[param]:
                out.append(f"{field}: {v.value} cites {SUMO_DEFAULTS}, whose {m.vclass} value is {d[param]}")
    if isinstance(m.gvw_kg, Number):
        if m.gvw_kg.source == SUMO_DEFAULTS:
            out.append(f"gvw_kg: SUMO has no registered weight; {SUMO_DEFAULTS} cannot be its source")
        if m.gvw_kg.value <= 0:
            out.append("gvw_kg: must be positive")
    return out


def _window_reasons(where: str, window) -> list[str]:
    if window == "whole_run":
        return []
    s, e = window.start, window.end
    if hasattr(s, "value") and hasattr(e, "value") and s.value == e.value:
        return [f"{where}: starts and ends at {s.value}; a window needs a width"]
    return []


def _conditions(m, step: float) -> list[str]:
    out = []
    for kind in MULTI_ONCE:
        if sum(1 for c in m.changes if c.kind == kind) > 1:
            # Two speed changes would put two signs on the same lanes, and the first one's restore would end the
            # second early; the run record keeps one closed window. So one of each kind per file.
            out.append(f"changes: more than one {kind}; a condition file holds at most one of each")
    for i, c in enumerate(m.changes):
        where = f"changes[{i}]"
        out += _window_reasons(f"{where}.window", c.window)
        if c.kind == "lane_speed_factor":
            f = _num(c.factor)
            if f is not None and not 0 < f <= 1:
                out.append(f"{where}.factor: must be in (0, 1], not {f}")
        elif c.kind == "vtype_factors":
            if c.window != "whole_run":
                out.append(f"{where}: vtype_factors apply only to the whole run (D6, OQ-10)")
            for p, v in sorted(c.factors.items()):
                f = _num(v)
                if f is None:
                    continue
                if f <= 0:
                    out.append(f"{where}.factors.{p}: must be positive")
                elif p in ("tau", "minGap") and f < 1:
                    out.append(f"{where}.factors.{p}: rain lengthens gaps, so at least 1 (FS rain row), not {f}")
                elif p in ("accel", "decel") and f > 1:
                    out.append(f"{where}.factors.{p}: rain makes acceleration gentler, so at most 1, not {f}")
        elif c.kind == "closed_edges" and not isinstance(c.network_version, str):
            out.append(f"{where}.network_version: closed edges name edges of one network version (D10)")
    return out


def _closures(m, step: float) -> list[str]:
    ids = [c.id for c in m.closures]
    return ["closures: ids repeat"] if len(ids) != len(set(ids)) else []


def _origins(m, step: float) -> list[str]:
    out = []
    ids = [o.id for o in m.origins]
    if len(ids) != len(set(ids)):
        out.append("origins: ids repeat")
    if m.origins and not m.network_version:
        out.append("network_version: origins name edges of one network version (D10)")
    for o in m.origins:
        if isinstance(o.pos_m, Number) and o.pos_m.value < 0:
            out.append(f"origins.{o.id}.pos_m: must not be negative")
    return out


# ---------------------------------------------------------------- the approval lock (R1.4)


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def read_lock(root: Path) -> dict[str, str]:
    out = {}
    path = Path(root) / LOCK
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        key, sha = line.split()
        out[key] = sha
    return out


def check_lock(root: Path) -> list[str]:
    """Every approved file under `root` (scenarios/) is locked at its current bytes; every lock line names a file."""
    root = Path(root)
    lock = read_lock(root)
    reasons = []
    for kind in KINDS:
        for path in sorted((root / kind).glob("*.yaml")):
            raw = read_raw(path)
            approval = (raw or {}).get("approval") or {}
            by = approval.get("by") if isinstance(approval, dict) else None
            if not by or by in (SYNTHETIC, GOLDEN):
                continue
            key = f"{kind}/{path.stem}"
            sha = sha256_bytes(path.read_bytes())
            if key not in lock:
                reasons.append(f"{key} is approved but not in {LOCK}")
            elif lock[key] != sha:
                reasons.append(f"{key} changed after approval: {sha}, the lock pins {lock[key]} (R1.4)")
    for key in sorted(lock):
        kind, _, name = key.partition("/")
        if not path_for(root, kind, name).is_file():
            reasons.append(f"{LOCK} names {key}, which is not a file")
    return reasons
