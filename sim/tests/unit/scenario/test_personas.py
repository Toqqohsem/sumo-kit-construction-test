"""M5b task 5: network reading, persona types and the type check (R2.1-R2.6, R5.4; design §5). Host-only.

The persona library is the invented golden fixture (sim/tests/fixtures/scenario/README.md).
"""

import ast
import gzip
import inspect
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

from simkit import assemble
from simkit.errors import InvalidInput
from simkit.scenario import check, defaults, library, netread, personas, sumoxml

ROOT = Path(__file__).resolve().parents[4]
FIX = ROOT / "sim" / "tests" / "fixtures" / "scenario"
SIMKIT = ROOT / "sim" / "simkit"
GOLDEN_NET = ROOT / "sim" / "tests" / "golden" / "net" / "net.net.xml.gz"


@pytest.fixture(scope="module")
def lib():
    return library.load("personas", "golden-mix-v0", FIX, "golden", {})


def types_of(path: Path) -> dict[str, dict]:
    return {e.get("id"): dict(e.attrib) for e in ET.parse(path).getroot().iter("vType")}


def test_the_types_and_their_values(lib, tmp_path):
    out = personas.write(lib, defaults.load(), {}, tmp_path / "p.add.xml")
    text = out.read_text(encoding="utf-8")
    assert 'xsi:noNamespaceSchemaLocation="http://sumo.dlr.de/xsd/additional_file.xsd"' in text
    t = types_of(out)
    assert sorted(t) == ["persona.bus", "persona.motorcycle", "persona.passenger.angry", "persona.passenger.anxious",
                         "persona.passenger.careful", "persona.passenger.dissociative", "persona.passenger.risky",
                         "persona.trailer", "persona.truck"]
    careful, risky, angry = t["persona.passenger.careful"], t["persona.passenger.risky"], t["persona.passenger.angry"]
    assert (careful["tau"], careful["minGap"], careful["speedFactor"], careful["lcAssertive"]) == ("1.3", "3.5", "0.9",
                                                                                                  "0.8")
    assert (risky["tau"], risky["speedFactor"], risky["lcPushy"], risky["jmIgnoreFoeProb"]) == ("1", "1.15", "0.3",
                                                                                              "0.1")
    assert angry["tau"] == "1" and angry["minGap"] == "2.5"  # no shift: SUMO's passenger defaults
    assert t["persona.motorcycle"]["minGapLat"] == "0.3" and t["persona.truck"]["length"] == "7.1"
    assert all(set(personas.PARAMS) <= set(v) for v in t.values())  # every parameter written explicitly
    mix = ET.parse(out).getroot().find("vTypeDistribution")
    assert mix.get("id") == "persona.passenger.mix"
    assert mix.get("vTypes").split() == sorted(k for k in t if k.startswith("persona.passenger."))
    # angry, anxious, careful, dissociative, risky: the shares in the same sorted order as the member types
    assert mix.get("probabilities").split() == ["0.2", "0.15", "0.3", "0.15", "0.2"]


def test_the_whole_run_factors_and_identical_bytes(lib, tmp_path):
    a = personas.write(lib, defaults.load(), {"tau": 1.1, "accel": 0.9}, tmp_path / "a.add.xml")
    b = personas.write(lib, defaults.load(), {"tau": 1.1, "accel": 0.9}, tmp_path / "b.add.xml")
    assert a.read_bytes() == b.read_bytes()
    t = types_of(a)
    assert t["persona.passenger.careful"]["tau"] == "1.43"  # 1.0 x 1.3 x 1.1
    assert t["persona.truck"]["accel"] == "1.17" and t["persona.truck"]["tau"] == "1.1"


def _persona_write_calls(tree: ast.AST) -> int:
    """Calls of `simkit.scenario.personas.write` in a module, under whatever name the module imported it."""
    modules, functions = set(), set()
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom):
            source = node.module or ""
            for alias in node.names:
                if alias.name == "personas" and (source.endswith("scenario") or (node.level and not source)):
                    modules.add(alias.asname or alias.name)
                if alias.name == "write" and source.endswith("personas"):
                    functions.add(alias.asname or alias.name)
        elif isinstance(node, ast.Import):
            for alias in node.names:
                if alias.name == "simkit.scenario.personas" and alias.asname:
                    modules.add(alias.asname)
    n = 0
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        f = node.func
        if isinstance(f, ast.Attribute) and f.attr == "write":
            if isinstance(f.value, ast.Name) and f.value.id in modules:
                n += 1
            elif ast.unparse(f.value) == "simkit.scenario.personas":
                n += 1
        elif isinstance(f, ast.Name) and f.id in functions:
            n += 1
    return n


def test_the_bias_guard():
    assert list(inspect.signature(personas.write).parameters) == ["library", "defaults", "factors", "path"]
    calls = [p.name for p in sorted(SIMKIT.rglob("*.py"))
             for _ in range(_persona_write_calls(ast.parse(p.read_text(encoding="utf-8"))))]
    assert calls == ["hooks.py"]  # one call site: the personas hook


@pytest.mark.parametrize("source", [
    "from simkit.scenario import personas as p\np.write(lib, d, f, out)",
    "from simkit.scenario.personas import write as w\nw(lib, d, f, out)",
    "import simkit.scenario.personas as pm\npm.write(lib, d, f, out)",
    "import simkit.scenario.personas\nsimkit.scenario.personas.write(lib, d, f, out)",
    "from . import personas\npersonas.write(lib, d, f, out)",
])
def test_the_bias_guard_sees_every_alias(source):
    assert _persona_write_calls(ast.parse(source)) == 1


def test_xml_constants_equal_assembles():
    assert sumoxml.XSI == assemble.XSI and sumoxml.SCHEMA == assemble.SCHEMA
    assert [sumoxml.fmt(v) for v in (1.0, 0.1 + 0.2, 1e-7, -0.0, 12000.0, 55.5555556)] == ["1", "0.3", "0", "0",
                                                                                           "12000", "55.555556"]


# ---------------------------------------------------------------- the type check


def _routes(tmp_path: Path, name: str, body: str, gz=False) -> Path:
    text = sumoxml.open_root("routes", "routes_file.xsd") + body + "</routes>\n"
    path = tmp_path / (name + (".gz" if gz else ""))
    if gz:
        path.write_bytes(gzip.compress(text.encode("utf-8")))
    else:
        path.write_text(text, encoding="utf-8")
    return path


@pytest.fixture
def add(lib, tmp_path):
    return personas.write(lib, defaults.load(), {}, tmp_path / "p.add.xml")


def test_type_check_passes_member_types(add, tmp_path):
    r = _routes(tmp_path, "w.rou.xml", '<vehicle id="a" type="persona.passenger.careful" depart="0" '
                'speedFactor="0.93"><route edges="A"/></vehicle><vehicle id="b" type="persona.truck" depart="1" '
                'speedFactor="1.02"><route edges="A"/></vehicle>', gz=True)
    d = _routes(tmp_path, "d.rou.xml", '<vType id="delivery.m-v0" vClass="truck"/>'
                '<trip id="delivery.m-v0.0-1" type="delivery.m-v0" depart="2" from="A" to="B"/>')
    check.types([r, d], [add], factors_active=True)


@pytest.mark.parametrize(("body", "factors", "reason"), [
    ('<vehicle id="a" type="persona.passenger.wild" depart="0"><route edges="A"/></vehicle>', False,
     "named but not defined: ['persona.passenger.wild']"),
    ('<vType id="persona.truck" vClass="truck"/><vehicle id="a" type="persona.truck" depart="0"><route edges="A"/>'
     '</vehicle>', False, "defined more than once: ['persona.truck']"),
    ('<vType id="persona.passenger.angry"/>', False, "defined more than once"),  # defined twice, used or not
    ('<vehicle id="a" type="persona.passenger.mix" depart="0"><route edges="A"/></vehicle>', False,
     "not distributions (R2.5): ['persona.passenger.mix']"),
    ('<vehicle id="a" depart="0"><route edges="A"/></vehicle>', True, "cannot reach these types"),
    ('<vType id="probe_car"/><vehicle id="a" type="probe_car" depart="0"><route edges="A"/></vehicle>', True,
     "['probe_car']"),
])
def test_type_check_refusals(add, tmp_path, body, factors, reason):
    r = _routes(tmp_path, "r.rou.xml", body)
    with pytest.raises(InvalidInput, match=reason.replace("[", r"\[").replace("]", r"\]").replace("(", r"\(")
                       .replace(")", r"\)").replace(".", r"\.")):
        check.types([r], [add], factors_active=factors)


def test_a_persona_vehicle_without_its_drawn_speed_factor_is_refused(add, tmp_path):
    """R2.5: a background vehicle of a persona type must carry the speed factor its world drew."""
    r = _routes(tmp_path, "r.rou.xml", '<vehicle id="a" type="persona.passenger.careful" depart="0">'
                '<route edges="A"/></vehicle><flow id="f" type="persona.truck" begin="0" end="10" period="5">'
                '<route edges="A"/></flow>')
    with pytest.raises(InvalidInput, match=r"no speedFactor .*\['a', 'f'\]"):
        check.types([r], [add], factors_active=False)


def test_a_persona_type_with_no_speed_deviation_needs_no_speed_factor(tmp_path):
    add = _routes(tmp_path, "p.add.xml", '<vType id="persona.passenger.fixed" speedDev="0"/>')
    r = _routes(tmp_path, "r.rou.xml", '<vehicle id="a" type="persona.passenger.fixed" depart="0">'
                '<route edges="A"/></vehicle>')
    check.types([r], [add], factors_active=False)


def test_a_vehicle_with_no_type_is_fine_without_factors(add, tmp_path):
    check.types([_routes(tmp_path, "r.rou.xml", '<vehicle id="a" depart="0"><route edges="A"/></vehicle>')], [add],
                factors_active=False)


# ---------------------------------------------------------------- network reading


def test_netread_on_the_golden_network():
    net = netread.read(GOLDEN_NET, connections=True)
    assert net.edges["CG"] == ["CG_0"] and net.lanes["CG_0"].speed == pytest.approx(13.89)
    assert ("CG", "GS", 0, 0) in net.connections and not any(e.startswith(":") for e in net.edges)
    only = netread.read(GOLDEN_NET, edges={"WC"})
    assert list(only.edges) == ["WC"] and only.connections == []


def test_lane_permissions():
    lane = netread.Lane
    assert lane("x", "e", 0, 1.0, None, None).allows("truck")
    assert not lane("x", "e", 0, 1.0, ("delivery", "pedestrian", "bicycle"), None).allows("truck")
    assert lane("x", "e", 0, 1.0, ("delivery", "pedestrian"), None).allows("delivery")
    assert not lane("x", "e", 0, 1.0, None, ("truck", "trailer")).allows("truck")
    assert not lane("x", "e", 0, 1.0, None, ("all",)).allows("passenger")
