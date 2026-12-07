"""Persona vehicle types (M5b R2.1-R2.4; design §5.1, §5.3).

`write` takes the library, SUMO's defaults and the condition's whole-run factors, and nothing else: no population
table, no person attribute (the bias guard, R2.3). Each type writes every parameter of the defaults explicitly:
the class default, then the style's (or class's) shift, then the whole-run factor. Cars get one type per style;
every other class one type; and worlds get `persona.passenger.mix`, a distribution over the car styles. Sessions
never name the distribution (R2.5; design §5.4).
"""

from pathlib import Path

from simkit.scenario.models import OTHER_CLASSES, Number, PersonaLibrary
from simkit.scenario.sumoxml import fmt, open_root

PARAMS = ("accel", "decel", "impatience", "jmDriveAfterRedTime", "jmIgnoreFoeProb", "lcAssertive", "lcPushy",
          "length", "mass", "maxSpeed", "minGap", "minGapLat", "speedDev", "speedFactor", "tau", "width")
MIX = "persona.passenger.mix"


def type_id(vclass: str, style: str | None = None) -> str:
    return f"persona.{vclass}.{style}" if style else f"persona.{vclass}"


def values(defaults: dict, shift: dict, factors: dict[str, float]) -> dict[str, float]:
    """Every parameter: the default, then the shift ({factor} or {set}), then the whole-run factor."""
    out = {p: float(defaults[p]) for p in PARAMS}
    for param, sh in shift.items():
        if sh.factor is not None:
            out[param] = out[param] * _value(sh.factor)
        else:
            out[param] = _value(sh.set)
    for param, f in factors.items():
        out[param] = out[param] * float(f)
    return out


def _value(n) -> float:
    if not isinstance(n, Number):
        raise ValueError(f"{n!r} is not an approved number; the library gate should have refused it")
    return float(n.value)


def _vtype(tid: str, vclass: str, vals: dict[str, float]) -> str:
    attrs = " ".join(f'{p}="{fmt(vals[p])}"' for p in PARAMS)
    return f'    <vType id="{tid}" vClass="{vclass}" {attrs}/>\n'


def write(library: PersonaLibrary, defaults: dict, factors: dict[str, float], path: Path) -> Path:
    classes = defaults["classes"]
    lines = [open_root("additional", "additional_file.xsd")]
    styles = sorted(library.styles)
    for style in styles:
        lines.append(_vtype(type_id("passenger", style), "passenger",
                            values(classes["passenger"], library.styles[style].shift, factors)))
    for vclass in OTHER_CLASSES:
        spec = library.classes.get(vclass)
        lines.append(_vtype(type_id(vclass), vclass, values(classes[vclass], spec.shift if spec else {}, factors)))
    shares = " ".join(fmt(_value(library.styles[s].share)) for s in styles)
    lines.append(f'    <vTypeDistribution id="{MIX}" vTypes="{" ".join(type_id("passenger", s) for s in styles)}" '
                 f'probabilities="{shares}"/>\n')
    lines.append("</additional>\n")
    Path(path).write_text("".join(lines), encoding="utf-8", newline="\n")
    return Path(path)


def defined_ids(library: PersonaLibrary) -> set[str]:
    """Every type id `write` defines (the distribution included)."""
    return ({type_id("passenger", s) for s in library.styles} | {type_id(c) for c in OTHER_CLASSES} | {MIX})
