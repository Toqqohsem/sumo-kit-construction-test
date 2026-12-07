import hashlib
import xml.etree.ElementTree as ET
from types import SimpleNamespace

import pytest
from conftest import golden_variant, m5b_variants, make_golden_store, place_libraries

from simkit import bundles, config, hooks, rng
from simkit.errors import Unsupported
from simkit.models import RunInput
from simkit.store import LocalStore

CTX = SimpleNamespace(inputs=SimpleNamespace(net_path="net", routes_path="routes"))


def run(**changes) -> RunInput:
    return RunInput.model_validate(golden_variant(**changes))


def test_identity_cut():  # D11
    r = run()
    assert hooks.session_network(r, CTX) == "net"
    assert hooks.cut(r, CTX, "net") == ["routes"]
    assert hooks.descriptions() == {"session_network": "identity", "cut": "identity"}


def test_cut_boundary_not_installed():  # R7.5: recorded as not_evaluated by the gate
    assert hooks.cut_boundary(run(), CTX, {}) is None


def test_dry_condition_changes_nothing():  # D10
    assert hooks.condition(run(), CTX) == []


def test_other_conditions_refused():
    with pytest.raises(Unsupported, match="M5b"):
        hooks.condition(run(condition="flash-flood-closure"), CTX)


def test_nothing_requested_nothing_added():
    r = run()
    assert hooks.personas(r, CTX) == [] and hooks.deliveries(r, CTX) == [] and hooks.closures(r, CTX) == []
    assert hooks.render(r, CTX) is None


def test_a_library_feature_without_its_library_is_refused():
    with pytest.raises(Unsupported, match="no such persona library"):
        hooks.personas(run(personas="kl-mix-v0"), CTX)
    with pytest.raises(Unsupported, match="no fleet and origin libraries"):
        hooks.deliveries(run(deliveries=[{"fleet": "f-v0", "count": 1, "origin": "o", "gate": "east",
                                          "first_departure": "22:01", "headway_min": 2}]), CTX)


# ---------------------------------------------------------------- M5b hook bodies with libraries (design §5-§10)


def ctx_for(tmp_path, condition: str, baseline: bool) -> hooks.RunContext:
    """The context `simkit run` builds, from the golden store with the M5b libraries placed as the CLI places them."""
    v = next(x for x in m5b_variants() if x["scenario"]["condition"] == condition and x["baseline"] is baseline)
    root = make_golden_store(tmp_path / "store", [v])
    place_libraries(root)
    work = tmp_path / "work"
    r = RunInput.model_validate(v)
    inputs = bundles.fetch(LocalStore(root), r, work)
    return hooks.RunContext(work, inputs, config.load().config, lambda purpose: rng.for_purpose(r.seed, purpose))


def sha(path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_m5b_hooks_write_their_files_and_report(tmp_path):
    ctx = ctx_for(tmp_path, "golden-storm-v0", baseline=False)
    r = ctx.inputs.run
    [p] = hooks.personas(r, ctx)
    ids = {t.get("id") for t in ET.parse(p).getroot()}
    assert {f"persona.passenger.{s}" for s in ("angry", "anxious", "careful", "dissociative", "risky")} <= ids
    assert "persona.passenger.mix" in ids
    [d] = hooks.deliveries(r, ctx)
    trips = [t.get("id") for t in ET.parse(d).getroot().iter("trip")]
    assert trips == [f"delivery.golden-mixer-v0.0-{n}" for n in (1, 2, 3)]
    assert (ctx.report.deliveries_planned, ctx.report.deliveries_due) == (3, 3)
    [c] = hooks.condition(r, ctx)
    assert ctx.report.condition_window_s == [79500, 79800]  # 22:05-22:10, inside the run
    assert hooks.closures(r, ctx) == []
    assert ctx.report.generated == {f.name: sha(f) for f in (p, d, c)}
    assert ctx.report.fleet_mass_unknown == [] and ctx.report.closed_lanes == []


def test_m5b_a_baseline_writes_personas_only(tmp_path):
    ctx = ctx_for(tmp_path, "dry", baseline=True)
    r = ctx.inputs.run
    assert len(hooks.personas(r, ctx)) == 1
    assert hooks.deliveries(r, ctx) == [] and hooks.condition(r, ctx) == [] and hooks.closures(r, ctx) == []
    assert list(ctx.report.generated) == ["personas.add.xml"]
    assert ctx.report.deliveries_planned == ctx.report.deliveries_due == 0
