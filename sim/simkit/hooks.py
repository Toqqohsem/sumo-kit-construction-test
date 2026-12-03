"""Extension hooks (design §4.5). Later modules replace the bodies; the call sites stay.

In M2:
- session_network and cut are the identity (D11): the session runs on the region network bundle
  with the whole world route set. M4b swaps in the sub-network and cutRoutes.py.
- cut_boundary returns None, which the gate records as "not_evaluated", never as passed (R7.5).
- personas, deliveries, enabled closures, any condition but "dry", and render raise Unsupported
  (exit 2) when a variant asks for them (R3.8, D10). M5b and M7 implement them.
"""

import random
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from simkit.bundles import Inputs
from simkit.errors import Unsupported
from simkit.models import GateCheck, RunConfig, RunInput

IDENTITY = "identity"


@dataclass(frozen=True)
class RunContext:
    workdir: Path
    inputs: Inputs
    config: RunConfig
    rng: Callable[[str], random.Random]


def session_network(run: RunInput, ctx: RunContext) -> Path:
    return ctx.inputs.net_path


def cut(run: RunInput, ctx: RunContext, net: Path) -> list[Path]:
    return [ctx.inputs.routes_path]


def cut_boundary(run: RunInput, ctx: RunContext, tables) -> GateCheck | None:
    return None


def personas(run: RunInput, ctx: RunContext) -> list[Path]:
    if run.personas:
        raise Unsupported(f"personas {run.personas!r} requested, but no persona implementation is installed (M5b)")
    return []


def deliveries(run: RunInput, ctx: RunContext) -> list[Path]:
    if run.deliveries:
        raise Unsupported(f"{len(run.deliveries)} delivery fleet(s) requested, but no delivery implementation "
                          "is installed (M5b)")
    return []


def closures(run: RunInput, ctx: RunContext) -> list[Path]:
    enabled = [c.id for c in run.closures if c.enabled]
    if enabled:
        raise Unsupported(f"closures {enabled} enabled, but no closure implementation is installed (M3/M5b)")
    return []


def condition(run: RunInput, ctx: RunContext) -> list[Path]:
    if run.scenario.condition != "dry":
        raise Unsupported(f"condition {run.scenario.condition!r} requested; only 'dry' (no change) exists in M2 "
                          "(D10; M5b adds the scenario library)")
    return []


def render(run: RunInput, ctx: RunContext) -> None:
    if run.render:
        raise Unsupported("render mode requested, but no render implementation is installed (M7)")
    return None


def descriptions() -> dict[str, str]:
    """What the session-network and cut hooks did, for the run record (design §8)."""
    return {"session_network": IDENTITY, "cut": IDENTITY}
