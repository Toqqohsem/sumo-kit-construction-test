"""Summary Lambda: `audit` after the map, `summarize` after the KPI query (M4 design §5.2; R6).

Input `{"action": "audit", "study_id"}` or `{"action": "summarize", "study_id", "query_execution_id"}`.
Both actions always cover the whole study (`studies/<id>/variants.jsonl`), never the subset an execution
ran (D3). The computation is in `kpi.py`; this module only reads and writes S3 and Athena.

Errors keep their class names, which Step Functions sees: `SummaryCheckFailed`, `StudyRefused`,
`MissingInput`, `InvalidRecord`.
"""

import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime

import yaml
from pydantic import ValidationError

from simkit import study
from simkit.bundles import variants_key
from simkit.errors import MissingInput
from simkit.models import RunInput, RunRecord

from sumo_summary import kpi

BUCKET_ENV = "BUCKET"
READ_THREADS = 16


class InvalidRecord(Exception):
    """A run record or variant line in the bucket fails its schema."""


def _exists(s3, bucket: str, key: str) -> bool:
    resp = s3.list_objects_v2(Bucket=bucket, Prefix=key, MaxKeys=1)
    return any(obj.get("Key") == key for obj in resp.get("Contents", []))


def _read(s3, bucket: str, key: str) -> bytes:
    if not _exists(s3, bucket, key):
        raise MissingInput(f"not in the bucket: {key}")
    return s3.get_object(Bucket=bucket, Key=key)["Body"].read()


def read_planned(s3, bucket: str, study_id: str) -> list[RunInput]:
    """The whole study's variant list (D3)."""
    key = variants_key(study_id)
    runs = []
    for n, line in enumerate(_read(s3, bucket, key).decode("utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            runs.append(RunInput.model_validate_json(line))
        except ValidationError as exc:
            raise InvalidRecord(f"{key} line {n} fails its schema: {exc.errors()[0]['msg']}") from exc
    return runs


def list_records(s3, bucket: str, study_id: str) -> dict[str, tuple[str, datetime]]:
    """variant_id -> (key, LastModified) for every run record of the study."""
    prefix = f"runs/study_id={study_id}/"
    out: dict[str, tuple[str, datetime]] = {}
    kwargs = {"Bucket": bucket, "Prefix": prefix}
    while True:
        resp = s3.list_objects_v2(**kwargs)
        for obj in resp.get("Contents", []):
            name = obj["Key"][len(prefix):]
            if "/" not in name and name.endswith(".json"):
                out[name[: -len(".json")]] = (obj["Key"], obj["LastModified"])
        if not resp.get("IsTruncated"):
            return out
        kwargs["ContinuationToken"] = resp["NextContinuationToken"]


def read_records(s3, bucket: str, listed: dict[str, tuple[str, datetime]]) -> dict[str, tuple[RunRecord, datetime]]:
    def one(item):
        vid, (key, last_modified) = item
        body = s3.get_object(Bucket=bucket, Key=key)["Body"].read()
        try:
            rec = RunRecord.model_validate_json(body)
        except ValidationError as exc:
            raise InvalidRecord(f"{key} fails the run-record schema: {exc.errors()[0]['msg']}") from exc
        if rec.variant_id != vid:
            raise InvalidRecord(f"{key} holds variant {rec.variant_id}")
        return vid, (rec, last_modified)

    with ThreadPoolExecutor(max_workers=READ_THREADS) as pool:
        return dict(pool.map(one, sorted(listed.items())))


def kpi_rows(athena, query_execution_id: str) -> list[dict]:
    """The KPI query's rows as {column: string or None}; the first row of the first page is the header."""
    rows: list[dict] = []
    columns: list[str] | None = None
    kwargs = {"QueryExecutionId": query_execution_id, "MaxResults": 1000}
    while True:
        resp = athena.get_query_results(**kwargs)
        result = resp["ResultSet"]
        if columns is None:
            columns = [c["Name"] for c in result["ResultSetMetadata"]["ColumnInfo"]]
            data_rows = result["Rows"][1:]
        else:
            data_rows = result["Rows"]
        for r in data_rows:
            values = [d.get("VarCharValue") for d in r["Data"]]
            rows.append(dict(zip(columns, values, strict=True)))
        if not resp.get("NextToken"):
            return rows
        kwargs["NextToken"] = resp["NextToken"]


def submitted_at(athena, query_execution_id: str) -> datetime:
    return athena.get_query_execution(QueryExecutionId=query_execution_id)["QueryExecution"]["Status"][
        "SubmissionDateTime"]


def render_counts(s3, bucket: str, study_id: str) -> tuple[int, int]:
    spec = study.StudySpec.model_validate(yaml.safe_load(_read(s3, bucket, f"studies/{study_id}/spec.yaml")))
    return spec.render.best, spec.render.worst


def _log(**fields) -> None:
    print(json.dumps(fields, default=str), file=sys.stdout)


def audit_study(s3, bucket: str, study_id: str) -> dict:
    planned = read_planned(s3, bucket, study_id)
    records = read_records(s3, bucket, list_records(s3, bucket, study_id))
    out = kpi.audit(planned, {vid: rec for vid, (rec, _) in records.items()})
    _log(event="audited", study_id=study_id, **{k: v for k, v in out.items() if k != "digests"})
    return out


def summarize_study(s3, athena, bucket: str, study_id: str, query_execution_id: str) -> dict:
    best, worst = render_counts(s3, bucket, study_id)
    planned = read_planned(s3, bucket, study_id)
    rows = kpi_rows(athena, query_execution_id)
    when = submitted_at(athena, query_execution_id)
    # Listed again here, after the query: these, not the audit's, are the summary's records (design §5.2).
    records = read_records(s3, bucket, list_records(s3, bucket, study_id))
    summary = kpi.summarize(study_id, planned, records, rows, when, best, worst)
    key = f"viewer-data/{study_id}/summary.json"
    body = (json.dumps(summary.model_dump(mode="json"), indent=2, ensure_ascii=False) + "\n").encode("utf-8")
    s3.put_object(Bucket=bucket, Key=key, Body=body, ContentType="application/json")
    c = summary.counts
    out = {"summary_key": key, "valid": c.valid, "invalid": c.invalid, "failed": c.failed, "late": c.late}
    _log(event="summarized", study_id=study_id, **out)
    return out


def handle(event, context=None) -> dict:
    action = event.get("action") if isinstance(event, dict) else None
    study_id = event.get("study_id") if isinstance(event, dict) else None
    if action not in ("audit", "summarize") or not isinstance(study_id, str) or not study_id:
        raise ValueError(f"the input needs action audit|summarize and a study_id: {event!r}")
    import boto3

    bucket = os.environ[BUCKET_ENV]
    s3 = boto3.client("s3")
    if action == "audit":
        return audit_study(s3, bucket, study_id)
    qid = event.get("query_execution_id")
    if not isinstance(qid, str) or not qid:
        raise ValueError(f"summarize needs a query_execution_id: {event!r}")
    return summarize_study(s3, boto3.client("athena"), bucket, study_id, qid)
