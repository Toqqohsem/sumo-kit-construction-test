"""Command line: `simkit run | assemble | schema | variant-id | version` (design §4.1).

There is no ENTRYPOINT in the image: CI runs `pytest -m golden` and ECS sets the full command.
Every failure maps to the exit codes in design §11 (simkit.errors).
"""

import argparse
import json
import sys
from pathlib import Path

from simkit import __version__
from simkit.errors import SimkitError, Unsupported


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


def _cmd_run(args: argparse.Namespace) -> int:
    if args.model == "meso":
        raise Unsupported("simkit run does not run worlds: MESO in M2 is a proof only (D12); M4b adds the "
                          "world runner. Use `simkit assemble --model meso`.")
    from simkit.runner import run_session

    return run_session(
        store_uri=args.store,
        study_id=args.study_id,
        variant_id=args.variant_id,
        workdir=Path(args.workdir) if args.workdir else None,
        run_config=Path(args.run_config) if args.run_config else None,
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="simkit", description=__doc__.splitlines()[0])
    parser.add_argument("--version", action="version", version=f"simkit {__version__}")
    sub = parser.add_subparsers(dest="command")

    p = sub.add_parser("run", help="run one session variant (design §1)")
    p.add_argument("--store", required=True, help="store root, file:///path")
    p.add_argument("--study-id", required=True)
    p.add_argument("--variant-id", required=True)
    p.add_argument("--workdir", help="run directory (default /tmp/simkit/<variant_id>)")
    p.add_argument("--run-config", help="override the packaged run config (tests only; D4)")
    p.add_argument("--model", choices=["micro", "meso"], default="micro")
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
        line = {"event": "command_failed", "command": args.command, "exit_code": exc.exit_code,
                "class": exc.error_class, "reason": str(exc)}
        print(json.dumps(line), file=sys.stderr)
        return exc.exit_code


if __name__ == "__main__":
    sys.exit(main())
