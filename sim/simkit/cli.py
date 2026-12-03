"""Command line: `simkit run | assemble | schema | variant-id | version` (design §4.1)."""

import argparse
import json
import sys
from pathlib import Path

from simkit import __version__


def _cmd_schema(args: argparse.Namespace) -> int:
    from simkit.schema_export import export

    for path in export(Path(args.out)):
        print(path)
    return 0


def _cmd_variant_id(args: argparse.Namespace) -> int:
    from simkit.ids import variant_id_from_dict

    data = json.loads(sys.stdin.read())
    print(variant_id_from_dict(data))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="simkit", description=__doc__)
    parser.add_argument("--version", action="version", version=f"simkit {__version__}")
    sub = parser.add_subparsers(dest="command")

    p = sub.add_parser("schema", help="regenerate scenarios/schema/")
    p.add_argument("--out", required=True)
    p.set_defaults(func=_cmd_schema)

    p = sub.add_parser("variant-id", help="read one variant JSON on stdin and print its id")
    p.set_defaults(func=_cmd_variant_id)
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command is None:
        parser.print_help()
        return 0
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
