"""Checks on the files a run loads, before SUMO starts (M5b R2.6, R5.4; design §5.4, §8, §9).

SUMO exits 1 on a type defined twice or not at all (measured, task 1); these checks name the types first, with exit 2,
and add the rules SUMO cannot know: no distribution in a session (R2.5), and the reach of a condition's vehicle-type
factors (R5.4). The route-file checks for closures and closed edges are in the same module.
"""

import xml.etree.ElementTree as ET
from pathlib import Path

from simkit.errors import InvalidInput
from simkit.scenario.sumoxml import open_text

BUILTIN = {"DEFAULT_VEHTYPE", "DEFAULT_PEDTYPE", "DEFAULT_BIKETYPE", "DEFAULT_TAXITYPE", "DEFAULT_RAILTYPE",
           "DEFAULT_CONTAINERTYPE"}
VEHICLES = ("vehicle", "trip", "flow")
REACHED = ("persona.", "delivery.")
SHOW = 20


def _scan(path: Path, defined: dict[str, int], distributions: set[str], used: set[str]) -> None:
    with open_text(path) as f:
        for _, el in ET.iterparse(f, events=("end",)):
            if el.tag == "vType":
                defined[el.get("id")] = defined.get(el.get("id"), 0) + 1
            elif el.tag == "vTypeDistribution":
                defined[el.get("id")] = defined.get(el.get("id"), 0) + 1
                distributions.add(el.get("id"))
            elif el.tag in VEHICLES:
                used.add(el.get("type") or "DEFAULT_VEHTYPE")
                el.clear()


def types(route_files: list[Path], additional_files: list[Path], factors_active: bool) -> None:
    """Exit 2 if a type is defined twice, a vehicle names an undefined type or a distribution, or, when the condition
    has vehicle-type factors, a vehicle's type is not a persona or delivery type."""
    defined: dict[str, int] = {}
    distributions: set[str] = set()
    used: set[str] = set()
    for path in [*additional_files, *route_files]:
        _scan(path, defined, distributions, used)
    reasons = []
    twice = sorted(t for t, n in defined.items() if n > 1)
    if twice:
        reasons.append(f"vehicle types defined more than once: {twice[:SHOW]}")
    missing = sorted(t for t in used if t not in defined and t not in BUILTIN)
    if missing:
        reasons.append(f"vehicle types named but not defined: {missing[:SHOW]}")
    dist = sorted(used & distributions)
    if dist:
        reasons.append(f"a session must load drawn member types, not distributions (R2.5): {dist[:SHOW]}")
    if factors_active:
        out = sorted(t for t in used if not t.startswith(REACHED))
        if out:
            reasons.append(f"the condition's vehicle-type factors cannot reach these types, so their vehicles would "
                           f"run dry (R5.4): {out[:SHOW]}")
    if reasons:
        raise InvalidInput("; ".join(reasons))
