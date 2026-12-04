"""M1 smoke test: prove a task can write to S3 and cannot reach the internet (design §11, R8.1, R8.2).

Steps:
  1. Egress check: open a TCP connection to SMOKE_EGRESS_HOST:SMOKE_EGRESS_PORT within SMOKE_TIMEOUT_S.
     A connection means egress is open; a timeout or any OSError means it is blocked.
  2. Unless --self-test: read the task ARN and image id from ECS task metadata (v4), then put one JSON
     object at runs/study_id=smoke-m1/<task-id>.json in SUMO_SIM_BUCKET (D7).
  3. Print one JSON line with the result.

Exit codes: 0 egress blocked and (outside --self-test) the write succeeded; 1 egress open;
2 the metadata read or the S3 write failed.

--self-test runs step 1 only and calls no AWS API. Under `docker run --network none` it must report
"egress_blocked": true.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import socket
import sys
import urllib.request

SMOKE_STUDY_PREFIX = "runs/study_id=smoke-m1/"
CONTAINER_NAME = "smoke"


def egress_blocked(host: str, port: int, timeout_s: float) -> bool:
    """True when no TCP connection to host:port could be opened within the timeout."""
    try:
        with socket.create_connection((host, port), timeout=timeout_s):
            return False
    except OSError:  # includes timeouts, refused and unreachable
        return True


def task_metadata() -> tuple[str, str]:
    """(task ARN, image id of the smoke container) from the ECS task metadata endpoint v4."""
    base = os.environ["ECS_CONTAINER_METADATA_URI_V4"]
    with urllib.request.urlopen(f"{base}/task", timeout=5) as resp:  # noqa: S310 - link-local ECS endpoint
        task = json.load(resp)
    image_id = next((c.get("ImageID", "") for c in task.get("Containers", []) if c.get("Name") == CONTAINER_NAME), "")
    return task["TaskARN"], image_id


def write_record(bucket: str, key: str, record: dict) -> None:
    import boto3  # imported here so --self-test needs no AWS library at all
    from botocore.config import Config

    s3 = boto3.client("s3", config=Config(connect_timeout=5, read_timeout=10, retries={"max_attempts": 3, "mode": "standard"}))
    s3.put_object(Bucket=bucket, Key=key, Body=json.dumps(record, sort_keys=True).encode("utf-8"), ContentType="application/json")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--self-test", action="store_true", help="egress check only; no AWS call")
    args = parser.parse_args(argv)

    host = os.environ.get("SMOKE_EGRESS_HOST", "1.1.1.1")
    port = int(os.environ.get("SMOKE_EGRESS_PORT", "443"))
    timeout_s = float(os.environ.get("SMOKE_TIMEOUT_S", "5"))

    result: dict = {
        "utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "egress_target": f"{host}:{port}",
        "egress_blocked": egress_blocked(host, port, timeout_s),
        "self_test": args.self_test,
    }

    code = 0 if result["egress_blocked"] else 1
    if not args.self_test:
        key = None
        try:
            task_arn, image_id = task_metadata()
            key = f"{SMOKE_STUDY_PREFIX}{task_arn.rsplit('/', 1)[-1]}.json"
            record = {k: result[k] for k in ("utc", "egress_target", "egress_blocked")}
            record.update(task_arn=task_arn, image_id=image_id)
            result.update(task_arn=task_arn, image_id=image_id)
            write_record(os.environ["SUMO_SIM_BUCKET"], key, record)
            result["s3_write_ok"] = True
        except Exception as exc:  # report every failure as one line, then exit 2
            result["s3_write_ok"] = False
            result["error"] = f"{type(exc).__name__}: {exc}"
            if code == 0:  # an open egress (exit 1) outranks a failed write
                code = 2
        result["s3_key"] = key

    print(json.dumps(result, sort_keys=True))
    return code


if __name__ == "__main__":
    sys.exit(main())
