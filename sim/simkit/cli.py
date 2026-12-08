"""Command line: `simkit run | assemble | expand | net | pop | schema | variant-id | version` (design §4.1;
M4 R2.4, R3.5; M3 design §1; M5a design §1).

There is no ENTRYPOINT in the image: CI runs `pytest -m golden` and ECS sets the full command.
Every failure maps to the exit codes in design §11 (simkit.errors).
"""

import argparse
import json
import os
import sys
from pathlib import Path

from simkit import __version__
from simkit.errors import InvalidInput, MissingInput, SimkitError, Unsupported

DEADLINE_ENV = "SIMKIT_DEADLINE_S"  # set by the session task definition in AWS (M4 design §4.1)


def resolve_deadline(flag: float | None, environ=os.environ) -> float | None:
    """--deadline-s, or else SIMKIT_DEADLINE_S, or no deadline (M4 R3.5)."""
    if flag is not None:
        value, source = flag, "--deadline-s"
    elif environ.get(DEADLINE_ENV, "").strip():
        source = DEADLINE_ENV
        try:
            value = float(environ[DEADLINE_ENV])
        except ValueError as exc:
            raise InvalidInput(f"{DEADLINE_ENV} is not a number: {environ[DEADLINE_ENV]!r}") from exc
    else:
        return None
    if not value > 0:
        raise InvalidInput(f"{source} must be a positive number of seconds, not {value}")
    return value


def _cmd_schema(args: argparse.Namespace) -> int:
    from simkit.schema_export import export

    for path in export(Path(args.out)):
        print(path)
    return 0


def _cmd_variant_id(args: argparse.Namespace) -> int:
    from simkit.ids import variant_id_from_dict

    print(variant_id_from_dict(json.loads(sys.stdin.read())))
    return 0


def _cmd_version(args: argparse.Namespace) -> int:
    from simkit.provenance import sumo_version

    print(f"simkit {__version__}")
    print(f"sumo {sumo_version()}")
    return 0


def _cmd_expand(args: argparse.Namespace) -> int:
    """Validate and expand a study spec; print variants.jsonl (M4 R2.4, R10.1). Exit 2 names the bad field."""
    import yaml
    from pydantic import ValidationError

    from simkit import study

    path = Path(args.spec)
    if not path.is_file():
        raise MissingInput(f"study spec not found: {path}")
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
    except yaml.YAMLError as exc:
        raise InvalidInput(f"study spec {path} is not valid YAML: {exc}") from exc
    try:
        spec = study.StudySpec.model_validate(data)
    except ValidationError as exc:
        fields = "; ".join(f"{'.'.join(map(str, e['loc'])) or '(top level)'}: {e['msg']}" for e in exc.errors())
        raise InvalidInput(f"invalid study spec {path}: {fields}") from exc
    text = study.to_jsonl(study.expand(spec))
    if args.out:
        Path(args.out).write_text(text, encoding="utf-8", newline="\n")
    else:
        sys.stdout.write(text)
    return 0


def _cmd_assemble(args: argparse.Namespace) -> int:
    from simkit import assemble, bundles, config, store

    workdir = Path(args.workdir)
    workdir.mkdir(parents=True, exist_ok=True)
    loaded = config.load(Path(args.run_config) if args.run_config else None)
    if args.model == "meso":
        for name in ("network", "routes", "begin", "end", "seed"):
            if getattr(args, name) is None:
                raise SimkitError(f"--model meso needs --{name}")
        net_dir = Path(args.network)
        manifest = json.loads((net_dir / "manifest.json").read_text(encoding="utf-8"))
        path = assemble.assemble_world(net_dir / manifest["net_file"], Path(args.routes), args.begin, args.end,
                                       args.seed, loaded.config, workdir)
        print(path)
        return 0
    for name in ("store", "study_id", "variant_id"):
        if getattr(args, name) is None:
            raise SimkitError(f"session assembly needs --{name.replace('_', '-')}")
    s = store.open_store(args.store)
    run = bundles.load_variant(s, args.study_id, args.variant_id)
    inputs = bundles.fetch(s, run, workdir)
    print(assemble.assemble_session(inputs, loaded, workdir).sumocfg)
    return 0


def run_session(store_uri: str, study_id: str, variant_id: str, workdir: Path | None = None,
                run_config: Path | None = None, deadline_s: float | None = None) -> int:
    """One session run, design §1 steps 1-9. Returns the exit code; logs one summary or failure line.

    With `deadline_s`, the clock starts here; SUMO is stopped if it has not exited by then (exit 7, M4 R3.5).
    Once SUMO has exited, the deadline no longer applies: the tables and the record are uploaded."""
    import hashlib
    import shutil
    import tempfile
    import time
    from datetime import UTC, datetime

    from simkit import assemble, bundles, config, gate, hooks, integrity, provenance, record, rng, runner, store
    from simkit.errors import SumoFailed
    from simkit.logs import JsonLogger
    from simkit.models import TableInfo
    from simkit.outputs.collect import collect
    from simkit.outputs.rowhash import row_hash
    from simkit.outputs.writer import write_table

    started, t0 = datetime.now(UTC), time.monotonic()
    deadline_at = t0 + deadline_s if deadline_s is not None else None
    log = JsonLogger(study_id, variant_id)
    work: Path | None = None
    try:
        # 1. resolve
        loaded = config.load(run_config)
        s = store.open_store(store_uri)
        run = bundles.load_variant(s, study_id, variant_id)
        sumo_version = provenance.sumo_version()
        digest = provenance.image_digest()
        log.image_digest = digest.digest
        for w in digest.warnings:
            log.event("warning", level="warning", reason=w)
        # A fresh folder per run: variant ids repeat across studies, so a fixed path could be shared.
        work = workdir or Path(tempfile.mkdtemp(prefix=f"simkit-{study_id}-{variant_id}-"))
        work.mkdir(parents=True, exist_ok=True)
        # 2-4. fetch, cut (hooks), assemble
        inputs = bundles.fetch(s, run, work)
        assembled = assemble.assemble_session(inputs, loaded, work)
        if assembled.scenario_log is not None:
            log.event("scenario", **assembled.scenario_log)  # M5b design §8
        if inputs.departures_before_begin:
            log.event("warning", level="warning", departures_before_begin=inputs.departures_before_begin,
                      reason="world departures before the session begin are dropped by SUMO without a warning "
                             "(no warm-up; OQ-1)")
        log.event("run_started", simkit_version=__version__, sumo_version=sumo_version, begin_s=inputs.begin_s,
                  end_s=inputs.end_s, run_config_source=loaded.source, output_path=assembled.output_path)
        # 5. simulate
        sumo = runner.run_sumo(work, assembled.sumocfg.name, loaded.config.log_tail_lines, deadline_at=deadline_at)
        # 6. collect
        cfg = loaded.config
        tables = collect(assembled.outputs, assembled.output_path, variant_id, cfg.output_round_decimals,
                         assembled.detector_gate)
        # 7. check: integrity (hard), then the report-only gate
        report = integrity.check(tables, assembled.outputs, assembled.output_path, inputs.begin_s, inputs.end_s,
                                 cfg.edgedata_period_s, cfg.gate_detector_period_s,
                                 sorted(assembled.detector_gate), cfg.tripinfo_write_unfinished, sumo.log_path)
        stats = tables["stats"].to_pylist()[0]
        ctx = hooks.RunContext(work, inputs, cfg, lambda purpose: rng.for_purpose(run.seed, purpose))
        result = gate.evaluate(stats, cfg.quality_gate, hooks.cut_boundary(run, ctx, tables))
        # 8. write the tables
        infos: dict[str, TableInfo] = {}
        for name, table in tables.items():
            local = work / "tables" / f"{name}.parquet"
            write_table(table, local)
            key = f"results/{name}/study_id={study_id}/{variant_id}.parquet"
            s.put_file(key, local)
            infos[name] = TableInfo(key=key, rows=table.num_rows, sha256=hashlib.sha256(local.read_bytes()).hexdigest(),
                                    row_hash=row_hash(table))
        # 9. the run record, last
        from simkit.outputs.xml_readers import statistics

        rtf = statistics(assembled.outputs["stats"]).get("performance.realTimeFactor")
        rec = record.build(inputs, loaded, assembled, sumo_version, digest, stats, report, infos, result,
                           hooks.descriptions(), started, datetime.now(UTC), sumo.wall_s, time.monotonic() - t0,
                           float(rtf) if rtf else None, sumo.peak_rss_mb)
        record.write(s, rec)
        log.event("run_completed", valid=result.valid,
                  failed_checks=[c.name for c in result.checks if c.status == "failed"],
                  counts=rec.counts.model_dump(), rows={k: v.rows for k, v in infos.items()},
                  sumo_wall_s=rec.timing.sumo_wall_s, total_wall_s=rec.timing.total_wall_s)
        if workdir is None:
            shutil.rmtree(work, ignore_errors=True)  # simkit's own temporary folder; kept only after a failure
        return 0
    except SimkitError as exc:
        fields = {"exit_code": exc.exit_code, "class": exc.error_class, "reason": str(exc)}
        if isinstance(exc, SumoFailed) and getattr(exc, "log_tail", None):
            fields["sumo_log_tail"] = exc.log_tail
        if work is not None:
            fields["workdir"] = str(work)
        log.event("run_failed", level="error", **fields)
        return exc.exit_code
    except Exception as exc:  # a bug: report it in the same shape, exit 1
        fields = {"exit_code": 1, "class": "bug", "reason": f"{type(exc).__name__}: {exc}"}
        if work is not None:
            fields["workdir"] = str(work)  # kept, like any failed run's folder
        log.event("run_failed", level="error", **fields)
        return 1


def _cmd_run(args: argparse.Namespace) -> int:
    if args.model == "meso":
        raise Unsupported("simkit run does not run worlds: MESO in M2 is a proof only (D12); M4b adds the "
                          "world runner. Use `simkit assemble --model meso`.")
    return run_session(
        store_uri=args.store,
        study_id=args.study_id,
        variant_id=args.variant_id,
        workdir=Path(args.workdir) if args.workdir else None,
        run_config=Path(args.run_config) if args.run_config else None,
        deadline_s=resolve_deadline(args.deadline_s),
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="simkit", description=__doc__.splitlines()[0])
    parser.add_argument("--version", action="version", version=f"simkit {__version__}")
    sub = parser.add_subparsers(dest="command")

    p = sub.add_parser("run", help="run one session variant (design §1)")
    p.add_argument("--store", required=True, help="store root: file:///path or s3://<bucket>")
    p.add_argument("--study-id", required=True)
    p.add_argument("--variant-id", required=True)
    p.add_argument("--workdir", help="run directory (default: a fresh temporary folder)")
    p.add_argument("--run-config", help="override the packaged run config (tests only; D4)")
    p.add_argument("--model", choices=["micro", "meso"], default="micro")
    p.add_argument("--deadline-s", type=float,
                   help=f"stop SUMO after this many seconds (exit 7); default: ${DEADLINE_ENV}")
    p.set_defaults(func=_cmd_run)

    p = sub.add_parser("assemble", help="steps 1-4 only: write run.sumocfg (or world.sumocfg with --model meso)")
    p.add_argument("--model", choices=["micro", "meso"], default="micro")
    p.add_argument("--store")
    p.add_argument("--study-id")
    p.add_argument("--variant-id")
    p.add_argument("--network", help="meso: network bundle directory")
    p.add_argument("--routes", help="meso: routes file")
    p.add_argument("--begin", type=int)
    p.add_argument("--end", type=int)
    p.add_argument("--seed", type=int)
    p.add_argument("--workdir", required=True)
    p.add_argument("--run-config")
    p.set_defaults(func=_cmd_assemble)

    p = sub.add_parser("expand", help="validate a study spec and print its variants.jsonl (M4)")
    p.add_argument("--spec", required=True, help="study spec YAML")
    p.add_argument("--out", help="write variants.jsonl here instead of stdout")
    p.set_defaults(func=_cmd_expand)

    from simkit.net.cli import add_parser as add_net_parser

    add_net_parser(sub)

    from simkit.pop.cli import add_parser as add_pop_parser

    add_pop_parser(sub)

    p = sub.add_parser("schema", help="regenerate scenarios/schema/")
    p.add_argument("--out", required=True)
    p.set_defaults(func=_cmd_schema)

    p = sub.add_parser("variant-id", help="read one variant JSON on stdin and print its id")
    p.set_defaults(func=_cmd_variant_id)

    p = sub.add_parser("version", help="print the simkit and SUMO versions")
    p.set_defaults(func=_cmd_version)
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command is None:
        parser.print_help()
        return 0
    try:
        return args.func(args)
    except SimkitError as exc:
        sub = getattr(args, f"{args.command}_command", None)  # `net build`, `pop build`: a subcommand group
        command = f"{args.command} {sub}" if sub else args.command
        line = {"event": "command_failed", "command": command, "exit_code": exc.exit_code,
                "class": exc.error_class, "reason": str(exc)}
        print(json.dumps(line), file=sys.stderr)
        return exc.exit_code


if __name__ == "__main__":
    sys.exit(main())
