"""`sim --stage <stage> study start|status|rerun-failed|publish` (M4 design §9; R10).

Runs with Ahmad's own credentials. Agents never run it against AWS.
"""

import argparse
import sys
from pathlib import Path

from simcli import config
from simcli import study as ops


def clients(stage: str) -> ops.Clients:
    import boto3

    s = config.load_stage(stage)
    session = boto3.session.Session(region_name=s.region)
    t = config.targets(session.client("cloudformation"), stage)
    return ops.Clients(s3=session.client("s3"), sfn=session.client("stepfunctions"), bucket=t.bucket,
                       state_machine_arn=t.state_machine_arn)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="sim", description="Start, watch, re-run and publish studies (M4).")
    parser.add_argument("--stage", required=True, help="stage name: infra/config/<stage>.json")
    sub = parser.add_subparsers(dest="group", required=True)
    st = sub.add_parser("study").add_subparsers(dest="command", required=True)
    p = st.add_parser("start", help="validate, upload spec.yaml once, start the execution named <study_id>")
    p.add_argument("spec", type=Path)
    p.add_argument("--scenarios", type=Path, help="library folder (default: <repository>/scenarios; M5b design §4)")
    for name, text in (("status", "executions, map-run counts, run records, the summary"),
                       ("rerun-failed", "run the variants with no run record, as <id>-a<N>"),
                       ("publish", "audit, partitions, KPI query and summary again, as <id>-a<N>")):
        st.add_parser(name, help=text).add_argument("study_id")
    return parser


def main(argv: list[str] | None = None, make_clients=clients) -> int:
    args = build_parser().parse_args(argv)
    try:
        c = make_clients(args.stage)
        if args.command == "start":
            return ops.start(c, args.spec, scenarios=args.scenarios)
        return {"status": ops.status, "rerun-failed": ops.rerun_failed, "publish": ops.publish}[args.command](
            c, args.study_id)
    except (ops.Refused, config.ConfigError) as exc:
        print(f"sim: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
