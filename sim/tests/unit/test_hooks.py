from types import SimpleNamespace

import pytest
from conftest import golden_variant

from simkit import hooks
from simkit.errors import Unsupported
from simkit.models import RunInput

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
