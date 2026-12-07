"""Extension hooks (design §4.5). Later modules replace the bodies; the call sites stay.

In M2:
- session_network and cut are the identity (D11): the session runs on the region network bundle
  with the whole world route set. M4b swaps in the sub-network and cutRoutes.py.
- cut_boundary returns None, which the gate records as "not_evaluated", never as passed (R7.5).
- render raises Unsupported (exit 2) when a variant asks for it (R3.8). M7 implements it.

M5b (design §5-§9) implements personas, deliveries, closures and conditions from the study's library files, which
`bundles.fetch` loaded and checked (`ctx.inputs.libraries`). Each hook writes one file into the run's folder and
records what it did in `ctx.report`, which `assemble` turns into the run record's `scenario` and the run's `scenario`
log line (design §8, §10). A variant whose library the study's manifest lacks has already exited 3 in
`bundles.fetch`; the hooks' own refusal (exit 2) guards a context built without it.
"""

import hashlib
import random
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path

from simkit.bundles import Inputs
from simkit.errors import InvalidInput, Unsupported
from simkit.models import GateCheck, RunConfig, RunInput
from simkit.scenario import closures as lane_closures
from simkit.scenario import conditions, defaults
from simkit.scenario import deliveries as delivery_trips
from simkit.scenario import personas as persona_types

IDENTITY = "identity"
DRY = "dry"


@dataclass
class ScenarioReport:
    """What the M5b hooks did, collected for the run record (design §10)."""

    generated: dict[str, str] = field(default_factory=dict)  # file name -> sha256
    deliveries_planned: int = 0
    deliveries_due: int = 0
    fleet_mass_unknown: list[str] = field(default_factory=list)
    condition_window_s: list[int] | None = None
    sign_groups: int = 0  # speed signs the condition wrote, one per original limit
    lanes_changed: int = 0
    closed_edges: list[str] = field(default_factory=list)
    closed_window_s: list[int] | None = None
    closed_lanes: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class RunContext:
    workdir: Path
    inputs: Inputs
    config: RunConfig
    rng: Callable[[str], random.Random]
    session_net: Path | None = None  # set by assemble after session_network (M5b design §10)
    report: ScenarioReport = field(default_factory=ScenarioReport)


def session_network(run: RunInput, ctx: RunContext) -> Path:
    return ctx.inputs.net_path


def cut(run: RunInput, ctx: RunContext, net: Path) -> list[Path]:
    return [ctx.inputs.routes_path]


def cut_boundary(run: RunInput, ctx: RunContext, tables) -> GateCheck | None:
    return None


def _libraries(ctx: RunContext):
    return getattr(ctx.inputs, "libraries", None)


def _net(ctx: RunContext) -> Path:
    return ctx.session_net or ctx.inputs.net_path


def _record(ctx: RunContext, path: Path) -> None:
    ctx.report.generated[path.name] = hashlib.sha256(path.read_bytes()).hexdigest()


def _factors(ctx: RunContext) -> dict[str, float]:
    libs = _libraries(ctx)
    return conditions.factors(libs.condition if libs else None)


def personas(run: RunInput, ctx: RunContext) -> list[Path]:
    if not run.personas:
        return []
    libs = _libraries(ctx)
    if libs is None or libs.personas is None:
        raise Unsupported(f"personas {run.personas!r} requested, but the study holds no such persona library (M5b)")
    path = persona_types.write(libs.personas, defaults.load(), _factors(ctx), ctx.workdir / "personas.add.xml")
    _record(ctx, path)
    return [path]


def deliveries(run: RunInput, ctx: RunContext) -> list[Path]:
    if not run.deliveries:
        return []
    libs = _libraries(ctx)
    if libs is None or libs.origins is None:
        raise Unsupported(f"{len(run.deliveries)} delivery fleet(s) requested, but the study holds no fleet and "
                          "origin libraries (M5b)")
    res = delivery_trips.write(run, libs.fleets, libs.origins, ctx.inputs.gates, _net(ctx), defaults.load(),
                               _factors(ctx), ctx.inputs.begin_s, ctx.inputs.end_s, ctx.workdir / "deliveries.rou.xml")
    ctx.report.deliveries_planned, ctx.report.deliveries_due = res.planned, res.due
    ctx.report.fleet_mass_unknown = res.fleet_mass_unknown
    _record(ctx, res.path)
    return [res.path]


def closures(run: RunInput, ctx: RunContext) -> list[Path]:
    enabled = [c.id for c in run.closures if c.enabled]
    if not enabled:
        return []
    libs = _libraries(ctx)
    if libs is not None and libs.closures_missing:
        raise InvalidInput(f"closures {enabled} enabled, but the study's closure file for site {run.scenario.site} "
                           f"is listed in its manifest and missing: {libs.closures_missing} (R5.6)")
    res = lane_closures.write(libs.closures if libs else None, enabled, run.scenario.site, ctx.inputs.gates,
                              list(libs.fleet_classes) if libs else [], _net(ctx), ctx.inputs.begin_s,
                              ctx.inputs.end_s, ctx.workdir / "closures.add.xml")
    ctx.report.closed_lanes = res.closed_lanes
    _record(ctx, res.path)
    return [res.path]


def condition(run: RunInput, ctx: RunContext) -> list[Path]:
    if run.scenario.condition == DRY:
        return []
    libs = _libraries(ctx)
    if libs is None or libs.condition is None:
        raise Unsupported(f"condition {run.scenario.condition!r} requested, but the study holds no such condition "
                          "library (M2 D10; M5b)")
    res = conditions.write(libs.condition, _net(ctx), run.scenario.network_version, ctx.inputs.begin_s,
                           ctx.inputs.end_s, ctx.workdir / "condition.add.xml")
    ctx.report.condition_window_s = res.window_s
    ctx.report.sign_groups, ctx.report.lanes_changed = res.sign_groups, res.lanes_changed
    ctx.report.closed_edges, ctx.report.closed_window_s = res.closed_edges, res.closed_window_s
    _record(ctx, res.path)
    return [res.path]


def render(run: RunInput, ctx: RunContext) -> None:
    if run.render:
        raise Unsupported("render mode requested, but no render implementation is installed (M7)")
    return None


def descriptions() -> dict[str, str]:
    """What the session-network and cut hooks did, for the run record (design §8)."""
    return {"session_network": IDENTITY, "cut": IDENTITY}

