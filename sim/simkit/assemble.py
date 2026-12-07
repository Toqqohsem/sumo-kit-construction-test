"""Generate the SUMO configuration for a run (design §6; R3, R4).

Every file is byte-deterministic: fixed option order (SUMO's own sections and order, from
`sumo --save-configuration`), fixed attribute order, floats formatted with two decimals, LF line
endings, no comments or timestamps, and paths relative to the run directory. Every file declares its
XML schema, because SUMO validates only files that do (deviation 7).
"""

import dataclasses
import hashlib
import os
import shutil
from dataclasses import dataclass, field
from pathlib import Path
from xml.sax.saxutils import quoteattr

from simkit import hooks, rng
from simkit.bundles import Inputs
from simkit.config import LoadedConfig
from simkit.models import GateApproach, RunConfig, RunInput, ScenarioInfo
from simkit.scenario import check, conditions, netread

XSI = 'xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"'
SCHEMA = "http://sumo.dlr.de/xsd/{}"

# SUMO's option order and sections (sumo --save-configuration, 1.28.0; task 10).
OPTION_ORDER: tuple[tuple[str, str], ...] = (
    ("net-file", "input"),
    ("route-files", "input"),
    ("additional-files", "input"),
    ("output.column-header", "output"),
    ("tripinfo-output", "output"),
    ("tripinfo-output.write-unfinished", "output"),
    ("vehroute-output", "output"),
    ("vehroute-output.exit-times", "output"),
    ("vehroute-output.sorted", "output"),
    ("statistic-output", "output"),
    ("begin", "time"),
    ("end", "time"),
    ("lateral-resolution", "processing"),
    ("no-step-log", "report"),
    ("device.ssm.probability", "ssm_device"),
    ("device.ssm.measures", "ssm_device"),
    ("device.ssm.thresholds", "ssm_device"),
    ("device.ssm.file", "ssm_device"),
    ("mesosim", "mesoscopic"),
    ("meso-junction-control", "mesoscopic"),
    ("seed", "random_number"),
)
SECTION = dict(OPTION_ORDER)
E2_DEFAULT_THRESHOLDS = {"time_s": 1.0, "speed_mps": 5 / 3.6, "jam_m": 10.0}  # SUMO defaults, exact


@dataclass(frozen=True)
class Assembled:
    workdir: Path
    sumocfg: Path
    sumocfg_sha256: str
    options: dict[str, str]
    outputs: dict[str, Path]  # table -> SUMO output file
    output_path: str  # "xml" or "parquet"
    ssm_on: bool
    detector_gate: dict[str, str] = field(default_factory=dict)  # detector id -> gate
    scenario: ScenarioInfo | None = None  # M5b design §10
    scenario_log: dict | None = None  # M5b design §8: what the hooks changed, as counts, for the run's log


def _f(x: float) -> str:
    return f"{x:.2f}"


def _rel(path: Path, base: Path) -> str:
    return Path(os.path.relpath(path, base)).as_posix()


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def render_sumocfg(options: dict[str, str]) -> str:
    unknown = set(options) - set(SECTION)
    if unknown:
        raise ValueError(f"options without a known section: {sorted(unknown)}")
    lines = ['<?xml version="1.0" encoding="UTF-8"?>',
             f'<sumoConfiguration {XSI} xsi:noNamespaceSchemaLocation="{SCHEMA.format("sumoConfiguration.xsd")}">']
    current = None
    for name, section in OPTION_ORDER:
        if name not in options:
            continue
        if section != current:
            if current is not None:
                lines.append(f"    </{current}>")
            lines.append(f"    <{section}>")
            current = section
        lines.append(f"        <{name} value={quoteattr(options[name])}/>")
    if current is not None:
        lines.append(f"    </{current}>")
    lines.append("</sumoConfiguration>")
    return "\n".join(lines) + "\n"


def render_edgedata(period_s: int, fmt: str) -> str:
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<additional {XSI} xsi:noNamespaceSchemaLocation="{SCHEMA.format("additional_file.xsd")}">\n'
        f'    <edgeData id="edges" file="edgedata.{fmt}" period="{period_s}"/>\n'
        "</additional>\n"
    )


def detector_id(gate: GateApproach) -> str:
    return f"gate.{gate.id}"


def render_gates(gates: list[GateApproach], period_s: int, fmt: str) -> str:
    rows = [
        f'    <laneAreaDetector id={quoteattr(detector_id(g))} lanes={quoteattr(" ".join(g.lanes))} '
        f'pos="{_f(g.pos)}" endPos="{_f(g.end_pos)}" period="{period_s}" file="gate_queue.{fmt}"/>'
        for g in sorted(gates, key=lambda g: g.id)
    ]
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<additional {XSI} xsi:noNamespaceSchemaLocation="{SCHEMA.format("additional_file.xsd")}">\n'
        + "\n".join(rows)
        + "\n</additional>\n"
    )


def _ssm_options(cfg: RunConfig) -> dict[str, str]:
    ssm = cfg.ssm
    if ssm.device_probability is None:
        return {}
    opts = {
        "device.ssm.probability": f"{ssm.device_probability:g}",
        "device.ssm.measures": " ".join(ssm.measures),
    }
    if ssm.thresholds:
        opts["device.ssm.thresholds"] = " ".join(f"{ssm.thresholds[m]:g}" for m in ssm.measures)
    opts["device.ssm.file"] = "conflicts.xml"
    return opts


def assemble_session(inputs: Inputs, loaded: LoadedConfig, workdir: Path) -> Assembled:
    """Steps 3-4 of design §1: hooks, additional files and run.sumocfg (design §6.1, §6.2)."""
    run, cfg = inputs.run, loaded.config
    ctx = hooks.RunContext(workdir, inputs, cfg, lambda purpose: rng.for_purpose(run.seed, purpose))
    hooks.render(run, ctx)
    net = hooks.session_network(run, ctx)
    ctx = dataclasses.replace(ctx, session_net=net)  # the hooks see the session's network (M5b design §10)
    route_files = hooks.cut(run, ctx, net) + hooks.deliveries(run, ctx)
    extra_additional = hooks.personas(run, ctx) + hooks.closures(run, ctx) + hooks.condition(run, ctx)
    scenario, scenario_log = _scenario(run, inputs, cfg, ctx, net, route_files, extra_additional)

    fmt = cfg.sumo_output_format
    _write(workdir / "edgedata.add.xml", render_edgedata(cfg.edgedata_period_s, fmt))
    _write(workdir / "gates.add.xml", render_gates(inputs.gates, cfg.gate_detector_period_s, fmt))

    additional = ["edgedata.add.xml", "gates.add.xml"] + [_rel(p, workdir) for p in extra_additional]
    options: dict[str, str] = {
        "net-file": _rel(net, workdir),
        "route-files": ",".join(_rel(p, workdir) for p in route_files),
        "additional-files": ",".join(additional),
    }
    if fmt == "parquet":
        options["output.column-header"] = "full"
    options["tripinfo-output"] = f"tripinfo.{fmt}"
    options["tripinfo-output.write-unfinished"] = "true" if cfg.tripinfo_write_unfinished else "false"
    options["statistic-output"] = "stats.xml"
    options["begin"] = str(inputs.begin_s)
    options["end"] = str(inputs.end_s)
    if cfg.lateral_resolution_m is not None:
        options["lateral-resolution"] = f"{cfg.lateral_resolution_m:g}"
    options["no-step-log"] = "true"
    options.update(_ssm_options(cfg))
    options["seed"] = str(run.seed)

    text = render_sumocfg(options)
    sumocfg = workdir / "run.sumocfg"
    _write(sumocfg, text)
    outputs = {
        "tripinfo": workdir / f"tripinfo.{fmt}",
        "edgedata": workdir / f"edgedata.{fmt}",
        "gate_queue": workdir / f"gate_queue.{fmt}",
        "stats": workdir / "stats.xml",
    }
    ssm_on = cfg.ssm.device_probability is not None
    if ssm_on:
        outputs["conflicts"] = workdir / "conflicts.xml"
    return Assembled(
        workdir=workdir,
        sumocfg=sumocfg,
        sumocfg_sha256=hashlib.sha256(text.encode("utf-8")).hexdigest(),
        options={f"--{k}": v for k, v in options.items()},
        outputs=outputs,
        output_path=fmt,
        ssm_on=ssm_on,
        detector_gate={detector_id(g): g.gate for g in inputs.gates},
        scenario=scenario,
        scenario_log=scenario_log,
    )


def _scenario(run: RunInput, inputs: Inputs, cfg: RunConfig, ctx, net: Path, route_files: list[Path],
              extra_additional: list[Path]) -> tuple[ScenarioInfo | None, dict | None]:
    """M5b's checks on the files a session loads, before SUMO starts, and the run record's `scenario` with its log
    counts (design §5.4, §8-§10). The type check runs on every session (R2.6); the rest, and the record's
    `scenario`, only when the run loaded a library or enabled a closure (not on M2's and M4's runs)."""
    libs = inputs.libraries
    factors = conditions.factors(libs.condition if libs else None)
    check.types(route_files, extra_additional, factors_active=bool(factors))
    if libs is None and not any(c.enabled for c in run.closures):
        return None, None
    rep = ctx.report
    if rep.closed_lanes:
        check.closures(route_files, extra_additional, rep.closed_lanes, netread.read(net, connections=True),
                       libs.fleet_classes if libs else ())
    crossings = None
    if rep.closed_edges and rep.closed_window_s:
        crossings = check.closed_edges(route_files, rep.closed_edges, until=rep.closed_window_s[1])
    loaded = [libs.personas, *libs.fleets.values(), libs.condition] if libs else []
    # Only a persona library says whether it is calibrated (R2.7). A run with none to say so is labelled uncalibrated,
    # never calibrated by default (FS: "every result is labelled uncalibrated" until calibration).
    flags = [lib.calibrated for lib in loaded if lib is not None and hasattr(lib, "calibrated")]
    log = {"condition_window_s": rep.condition_window_s, "speed_sign_groups": rep.sign_groups,
           "lanes_slowed": rep.lanes_changed, "edges_closed": len(rep.closed_edges),
           "kerb_lanes_closed": len(rep.closed_lanes), "deliveries_planned": rep.deliveries_planned,
           "deliveries_due": rep.deliveries_due}
    return ScenarioInfo(
        libraries=dict(libs.shas) if libs else {},
        generated=dict(sorted(rep.generated.items())),
        calibrated=bool(flags) and all(flags),
        condition_window_s=rep.condition_window_s,
        deliveries_planned=rep.deliveries_planned,
        deliveries_due=rep.deliveries_due,
        closed_edge_crossings=crossings,
        closed_lanes=list(rep.closed_lanes),
        sublane_params_active=cfg.lateral_resolution_m is not None,
        fleet_mass_unknown=list(rep.fleet_mass_unknown),
    ), log


def assemble_world(net: Path, routes: Path, begin: int, end: int, seed: int, cfg: RunConfig, workdir: Path) -> Path:
    """World configuration for the MESO proof (design §6.3; R4.1, R4.2): no gates, no sublane, no SSM."""
    inputs_dir = workdir / "inputs"
    inputs_dir.mkdir(parents=True, exist_ok=True)
    net_local = inputs_dir / net.name
    routes_local = inputs_dir / routes.name
    if net.resolve() != net_local.resolve():
        shutil.copyfile(net, net_local)
    if routes.resolve() != routes_local.resolve():
        shutil.copyfile(routes, routes_local)
    _write(workdir / "edgedata.add.xml", render_edgedata(cfg.edgedata_period_s, "xml"))
    options = {
        "net-file": _rel(net_local, workdir),
        "route-files": _rel(routes_local, workdir),
        "additional-files": "edgedata.add.xml",
        "tripinfo-output": "tripinfo.xml",
        "vehroute-output": "vehroutes.xml",
        "vehroute-output.exit-times": "true",
        # SUMO writes vehroute output in arrival order; a session can load it only sorted by departure.
        "vehroute-output.sorted": "true",
        "statistic-output": "stats.xml",
        "begin": str(begin),
        "end": str(end),
        "no-step-log": "true",
        "mesosim": "true",
        "meso-junction-control": "true",
        "seed": str(seed),
    }
    path = workdir / "world.sumocfg"
    _write(path, render_sumocfg(options))
    return path
