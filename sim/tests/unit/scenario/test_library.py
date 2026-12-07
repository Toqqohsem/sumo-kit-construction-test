"""M5b task 3: library models, the gate, the lock, templates and fixtures (R1.1-R1.5; design §3). Host-only.

The libraries built here are invented, approved by `synthetic fixture`, and accepted only with the test switch.
"""

import copy
import datetime
import shutil
from pathlib import Path

import pytest
import yaml

from simkit.errors import InvalidInput, MissingInput
from simkit.scenario import defaults, library

ROOT = Path(__file__).resolve().parents[4]
SCEN = ROOT / "scenarios"
FIX = ROOT / "sim" / "tests" / "fixtures" / "scenario"
ENV = {library.SYNTHETIC_ENV: "1"}
needs_scenarios = pytest.mark.skipif(not SCEN.is_dir(), reason="scenarios/ is not in this checkout (inside the image)")


def n(v, src="assumption"):
    return {"value": v, "source": src}


APPROVED = {"by": library.SYNTHETIC, "date": "2026-12-07"}
VALID = {
    "personas": {"id": "syn-mix-v0", "approval": APPROVED, "calibrated": False, "defaults": "sumo-1.28",
                 "sources": [{"id": "s1", "citation": "an invented source", "url": "https://example.invalid",
                              "where": "nowhere"}],
                 "styles": {"careful": {"share": n(0.5), "shift": {"tau": {"factor": n(1.2)}}},
                            "risky": {"share": n(0.3), "shift": {"speedFactor": {"factor": n(1.1)}}},
                            "angry": {"share": n(0.2), "shift": {}}},
                 "classes": {"motorcycle": {"shift": {"minGapLat": {"set": n(0.3)}}}}, "urgency": None},
    "fleets": {"id": "syn-truck-v0", "approval": APPROVED, "sources": [], "vclass": "truck",
               "length_m": n(7.1, "sumo-1.28-defaults"), "width_m": n(2.4, "sumo-1.28-defaults"),
               "accel": n(1.3, "sumo-1.28-defaults"), "decel": n(4.0, "sumo-1.28-defaults"),
               "mass_kg": n(20000), "gvw_kg": "unknown"},
    "conditions": {"id": "syn-rain-v0", "approval": APPROVED, "sources": [],
                   "changes": [{"kind": "lane_speed_factor",
                                "window": {"start": n("22:05"), "end": n("22:10")}, "factor": n(0.9)},
                               {"kind": "vtype_factors", "window": "whole_run",
                                "factors": {"tau": n(1.1), "accel": n(0.9)}}]},
    "closures": {"id": "syn-site", "approval": APPROVED, "sources": [],
                 "closures": [{"id": "kerb-a", "approaches": ["a.a1"], "source": "assumption"}]},
    "origins": {"id": "syn-region", "approval": APPROVED, "sources": [], "network_version": "v1",
                "origins": [{"id": "yard", "edge": "E1", "pos_m": n(5)}]},
}


def gate(kind, raw=None, region="syn", environ=ENV):
    raw = copy.deepcopy(VALID[kind]) if raw is None else raw
    return library.gate(kind, raw, raw.get("id") if isinstance(raw, dict) else "x", region, environ)


def changed(kind, change):
    raw = copy.deepcopy(VALID[kind])
    change(raw)
    return library.gate(kind, raw, VALID[kind]["id"], "syn", ENV)  # the file's name stays the original id


@pytest.mark.parametrize("kind", sorted(VALID))
def test_each_valid_invented_library_passes(kind):
    assert gate(kind) == []


@pytest.mark.parametrize(("kind", "change", "reason"), [
    # common rules (design §3.1)
    ("personas", lambda r: r["approval"].update(by=None), "approval missing"),
    ("personas", lambda r: r.update(id="syn-mix"), "must equal the file name"),
    ("fleets", lambda r: r.update(id="syn-truck"), "must end in a version"),
    ("personas", lambda r: r["styles"]["careful"].update(share="TODO(calibration)"),
     "TODO(calibration) at styles.careful.share"),
    ("personas", lambda r: r["styles"]["careful"].update(share=n(0.5, "nowhere")), "is not an entry in sources"),
    ("personas", lambda r: r["styles"]["careful"]["shift"].update(tau={"factor": n(1.2, "sumo-1.28-defaults")}),
     "is not an entry in sources"),
    ("personas", lambda r: r.update(extra=1), "shape"),
    # persona rules (design §3.3)
    ("personas", lambda r: r["styles"]["careful"]["shift"].update(accel={"factor": n(1.1)}), "shape"),
    ("personas", lambda r: r["styles"]["careful"]["shift"].update(tau={"factor": n(1.2), "set": n(1.0)}), "shape"),
    ("personas", lambda r: r["styles"]["risky"]["shift"].update(lcPushy={"factor": n(2.0)}),
     "factor on a default of 0.0"),
    ("personas", lambda r: r["styles"]["careful"]["shift"].update(tau={"factor": n(0.9)}), "careful must be at least"),
    ("personas", lambda r: r["styles"]["careful"]["shift"].update(speedFactor={"factor": n(1.1)}),
     "careful must be at most"),
    ("personas", lambda r: r["styles"]["risky"]["shift"].update(speedFactor={"factor": n(0.9)}),
     "risky must be at least"),
    ("personas", lambda r: r["styles"]["risky"]["shift"].update(tau={"factor": n(0.8)}), "below the step of 1"),
    ("personas", lambda r: r["styles"]["angry"].update(shift={"tau": {"factor": n(1.1)}}),
     "angry may shift only with a published source"),
    ("personas", lambda r: r["styles"]["careful"].update(share=n(0.6)), "shares sum to"),
    ("personas", lambda r: r.update(urgency={"levels": []}), "shape"),
    # fleet rules (design §3.4)
    ("fleets", lambda r: r.update(length_m=n(9.9, "sumo-1.28-defaults")), "whose truck value is 7.1"),
    ("fleets", lambda r: r.update(gvw_kg=n(4500, "sumo-1.28-defaults")), "SUMO has no registered weight"),
    ("fleets", lambda r: r.update(mass_kg=n(-1)), "must be positive"),
    ("fleets", lambda r: r.update(vclass="passenger"), "shape"),
    # condition rules (design §3.5)
    ("conditions", lambda r: r["changes"][0].update(factor=n(1.2)), "must be in (0, 1]"),
    ("conditions", lambda r: r["changes"][1].update(window={"start": n("22:00"), "end": n("23:00")}),
     "apply only to the whole run"),
    ("conditions", lambda r: r["changes"][1]["factors"].update(tau=n(0.9)), "so at least 1"),
    ("conditions", lambda r: r["changes"][1]["factors"].update(accel=n(1.1)), "so at most 1"),
    ("conditions", lambda r: r["changes"][0].update(window={"start": n("22:05"), "end": n("22:05")}),
     "a window needs a width"),
    ("conditions", lambda r: r["changes"].append({"kind": "closed_edges", "window": "whole_run",
                                                  "edges": n(["E1"])}), "closed edges name edges of one network"),
    ("conditions", lambda r: r["changes"][0].update(window={"start": n("25:00"), "end": n("22:10")}), "shape"),
    # closures and origins (design §3.6)
    ("closures", lambda r: r["closures"].append(copy.deepcopy(r["closures"][0])), "ids repeat"),
    ("origins", lambda r: r.update(network_version=None), "origins name edges of one network version"),
    ("origins", lambda r: r["origins"][0].update(pos_m=n(-1)), "must not be negative"),
    # review fixes: values SUMO would refuse at run time or run silently, and the shape of the file
    ("personas", lambda r: r["sources"].append(copy.deepcopy(r["sources"][0])), "source ids repeat"),
    ("personas", lambda r: (r["styles"]["careful"].update(share=n(-0.1)),
                            r["styles"]["risky"].update(share=n(0.9))), "a share is negative"),
    ("personas", lambda r: r["styles"]["careful"].update(share=n(float("nan"))), "shape"),
    ("personas", lambda r: r["styles"]["careful"]["shift"].update(tau={"factor": n(float("inf"))}), "shape"),
    ("personas", lambda r: r["styles"]["careful"]["shift"].update(lcAssertive={"factor": n(0.0)}),
     "a factor must be positive"),
    ("personas", lambda r: r["styles"]["risky"]["shift"].update(jmIgnoreFoeProb={"set": n(5.0)}),
     "is a probability, in [0, 1]"),
    ("personas", lambda r: r["styles"]["risky"]["shift"].update(lcPushy={"set": n(1.5)}), "is a probability"),
    ("personas", lambda r: r["styles"]["careful"]["shift"].update(speedFactor={"factor": n(-1.0)}),
     "a factor must be positive"),
    ("personas", lambda r: r["classes"]["motorcycle"]["shift"].update(minGap={"set": n(-3.0)}),
     "SUMO needs a minGap of at least 0"),
    ("personas", lambda r: r["classes"]["motorcycle"]["shift"].update(jmDriveAfterRedTime={"set": n(-2.0)}),
     "or -1 (off)"),
    ("personas", lambda r: r["styles"]["risky"]["shift"].update(lcPushy={"set": n(-0.1)}), "is a probability"),
    ("personas", lambda r: r["styles"]["risky"]["shift"].update(lcPushy={"set": n(-0.1)}), "risky must be at least"),
    ("personas", lambda r: r["styles"]["risky"]["shift"].update(jmIgnoreFoeProb={"set": n(-0.1)}),
     "risky must be at least"),
    ("personas", lambda r: r["styles"].update(mix=r["styles"].pop("angry")), "not one of FS's five styles"),
    ("personas", lambda r: r["styles"].update(aggressive=r["styles"].pop("angry")), "not one of FS's five styles"),
    ("personas", lambda r: r.update(calibrated=True), "a v0 library is uncalibrated"),
    ("personas", lambda r: r["approval"].update(by="golden fixture "), "looks like a fixture approver"),
    ("fleets", lambda r: r.update(gvw_kg=n(0)), "gvw_kg: must be positive"),
    ("fleets", lambda r: r.update(mass_kg=n(float("nan"))), "shape"),
    ("conditions", lambda r: r["changes"].append(copy.deepcopy(r["changes"][0])),
     "more than one lane_speed_factor"),
])
def test_each_gate_rule(kind, change, reason):
    reasons = changed(kind, change)
    assert any(reason in r for r in reasons), reasons


def test_a_published_source_lets_angry_shift():
    def change(r):
        r["styles"]["angry"]["shift"] = {"tau": {"factor": n(1.1, "s1")}}
    assert changed("personas", change) == []


def test_risky_min_gap_has_no_rule_and_unknown_weights_are_allowed():
    assert changed("personas", lambda r: r["styles"]["risky"]["shift"].update(minGap={"factor": n(1.2)})) == []
    assert changed("fleets", lambda r: r.update(mass_kg="unknown")) == []


def test_fixture_approvers():
    assert any("refused outside tests" in r for r in gate("personas", environ={}))
    golden = copy.deepcopy(VALID["personas"])
    golden["approval"]["by"] = library.GOLDEN
    assert library.gate("personas", golden, golden["id"], "golden", {}) == []
    reasons = library.gate("personas", golden, golden["id"], "klang-valley", ENV)
    assert any("valid only in a study of region 'golden'" in r for r in reasons)


def test_golden_fixtures_pass_only_on_the_golden_network():
    for kind, name in (("personas", "golden-mix-v0"), ("fleets", "golden-mixer-v0"),
                       ("conditions", "golden-storm-v0"), ("origins", "golden")):
        assert library.load(kind, name, FIX, "golden", {}) is not None
        with pytest.raises(InvalidInput, match="valid only in a study of region"):
            library.load(kind, name, FIX, "klang-valley", ENV)


@needs_scenarios
@pytest.mark.parametrize(("kind", "name", "todos"), [
    ("personas", "kl-mix-v0", ["styles.careful.share", "styles.risky.shift.tau.factor",
                               "classes.motorcycle.shift.minGapLat.set"]),
    ("fleets", "concrete-mixer-v0", ["mass_kg", "gvw_kg"]),
    ("conditions", "afternoon-storm-v0", ["changes[0].factor", "changes[0].window.start"]),
    ("conditions", "monsoon-continuous-rain-v0", ["changes[1].factors.tau"]),
    ("conditions", "flash-flood-closure-v0", ["changes[0].edges", "changes[0].network_version"]),
])
def test_the_templates_fail_with_every_reason(kind, name, todos):
    reasons = library.gate(kind, library.read_raw(library.path_for(SCEN, kind, name)), name, "klang-valley", {})
    assert any("approval missing" in r for r in reasons)
    for path in todos:
        assert f"{kind}/{name}: TODO(calibration) at {path}" in reasons, (path, reasons)
    assert not [r for r in reasons if "shape" in r or "not an entry in sources" in r], reasons


@needs_scenarios
def test_the_origin_template_and_the_fleet_defaults():
    raw = library.read_raw(SCEN / "origins" / "klang-valley.yaml")
    assert library.gate("origins", raw, "klang-valley", "klang-valley", {}) == [
        "origins/klang-valley: approval missing: approval.by and approval.date must be set (R1.3)"]
    fleet = library.read_raw(SCEN / "fleets" / "concrete-mixer-v0.yaml")
    truck = defaults.load()["classes"]["truck"]
    for field, param in library.FLEET_PARAMS.items():
        if isinstance(fleet[field], dict) and fleet[field]["source"] == library.SUMO_DEFAULTS:
            assert fleet[field]["value"] == truck[param], field


def test_load_refuses_and_reports_missing(tmp_path):
    (tmp_path / "fleets").mkdir()
    raw = copy.deepcopy(VALID["fleets"])
    raw["mass_kg"] = n(-5)
    (tmp_path / "fleets" / "syn-truck-v0.yaml").write_text(yaml.safe_dump(raw), encoding="utf-8")
    with pytest.raises(InvalidInput, match="fails its gate: .*must be positive"):
        library.load("fleets", "syn-truck-v0", tmp_path, "syn", ENV)
    with pytest.raises(MissingInput):
        library.load("fleets", "none-v0", tmp_path, "syn", ENV)


@needs_scenarios
def test_the_lock(tmp_path):
    assert library.check_lock(SCEN) == []
    root = tmp_path / "scenarios"
    shutil.copytree(SCEN, root)
    path = root / "fleets" / "concrete-mixer-v0.yaml"
    raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    raw["approval"] = {"by": "Ahmad", "date": "2026-12-08"}
    path.write_text(yaml.safe_dump(raw), encoding="utf-8")
    assert library.check_lock(root) == ["fleets/concrete-mixer-v0 is approved but not in libraries.lock"]
    sha = library.sha256_bytes(path.read_bytes())
    with open(root / "libraries.lock", "a", encoding="utf-8") as f:
        f.write(f"fleets/concrete-mixer-v0 {sha}\n")
    assert library.check_lock(root) == []
    path.write_text(path.read_text(encoding="utf-8") + "# edited\n", encoding="utf-8")
    assert any("changed after approval" in r for r in library.check_lock(root))
    path.unlink()
    assert library.check_lock(root) == ["libraries.lock names fleets/concrete-mixer-v0, which is not a file"]


def test_every_shape_error_is_listed():
    def change(r):
        r["approval"]["date"] = datetime.date(2026, 12, 8)  # YAML's unquoted date
        r["styles"]["careful"]["shift"]["accel"] = {"factor": n(1.1)}
    reasons = changed("personas", change)
    assert any("('approval', 'date')" in r for r in reasons) and any("'accel'" in r for r in reasons), reasons
