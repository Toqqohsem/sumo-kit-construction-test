"""Summary Lambda I/O (M4 design §5.2; R6.1, R6.5, R6.6, R7.5) with fake S3 and Athena clients."""

import io
import json

import pytest
import yaml
from conftest import EARLY, SUBMITTED, kpi_row, record, spec

from simkit import study
from simkit.errors import MissingInput
from sumo_summary import handler

BUCKET = "bucket"
QID = "q-123"


class FakeS3:
    def __init__(self, objects: dict[str, tuple[bytes, object]], page: int = 2):
        self.objects = dict(objects)  # key -> (bytes, LastModified)
        self.page = page
        self.puts: dict[str, bytes] = {}

    def list_objects_v2(self, Bucket, Prefix, MaxKeys=None, ContinuationToken=None):
        keys = sorted(k for k in self.objects if k.startswith(Prefix))
        start = int(ContinuationToken or 0)
        size = MaxKeys or self.page
        chunk = keys[start:start + size]
        out = {"Contents": [{"Key": k, "LastModified": self.objects[k][1]} for k in chunk], "KeyCount": len(chunk)}
        if start + size < len(keys) and MaxKeys is None:
            out.update(IsTruncated=True, NextContinuationToken=str(start + size))
        return out

    def get_object(self, Bucket, Key):
        return {"Body": io.BytesIO(self.objects[Key][0])}

    def put_object(self, Bucket, Key, Body, **kwargs):
        self.puts[Key] = Body
        self.objects[Key] = (Body, SUBMITTED)


class FakeAthena:
    COLUMNS = list(kpi_row(record(study.expand(spec())[0])).keys())

    def __init__(self, rows: list[dict], page: int = 3):
        self.rows, self.page = rows, page

    def get_query_results(self, QueryExecutionId, MaxResults, NextToken=None):
        assert QueryExecutionId == QID
        start = int(NextToken or 0)
        data = [{"Data": [{"VarCharValue": c} for c in self.COLUMNS]}] if start == 0 else []
        for row in self.rows[start:start + self.page]:
            data.append({"Data": [{} if row[c] is None else {"VarCharValue": row[c]} for c in self.COLUMNS]})
        out = {"ResultSet": {"Rows": data, "ResultSetMetadata": {"ColumnInfo": [{"Name": c} for c in self.COLUMNS]}}}
        if start + self.page < len(self.rows):
            out["NextToken"] = str(start + self.page)
        return out

    def get_query_execution(self, QueryExecutionId):
        return {"QueryExecution": {"Status": {"SubmissionDateTime": SUBMITTED}}}


def study_bucket(missing: int = 0):
    s = spec()
    planned = study.expand(s)
    objects = {
        "studies/s1/spec.yaml": (yaml.safe_dump(json.loads(s.model_dump_json())).encode(), EARLY),
        "studies/s1/variants.jsonl": (study.to_jsonl(planned).encode(), EARLY),
    }
    recs = [record(r) for r in planned[missing:]]
    for rec in recs:
        objects[f"runs/study_id=s1/{rec.variant_id}.json"] = (rec.model_dump_json().encode(), EARLY)
    # headway 4 adds 10 s of delay, headway 6 adds 50 s: the render picks are known (best 1, worst 1 in spec.yaml)
    delay = lambda r: 100 if r.variant.baseline else (110 if r.variant.deliveries[0].headway_min == 4 else 150)  # noqa: E731
    return FakeS3(objects), FakeAthena([kpi_row(r, background_delay_s=delay(r)) for r in recs]), planned


def test_audit_reads_the_whole_study_through_paginated_listings():
    s3, _, planned = study_bucket(missing=2)
    out = handler.audit_study(s3, BUCKET, "s1")
    assert out == {"completed": 7, "valid": 7, "invalid": 0, "failed": 2, "digests": ["sha256:" + "0" * 64],
                   "refused": False, "cause": None}


def test_summarize_writes_summary_json_and_returns_the_counts():
    s3, athena, planned = study_bucket(missing=1)
    out = handler.summarize_study(s3, athena, BUCKET, "s1", QID)
    assert out == {"summary_key": "viewer-data/s1/summary.json", "valid": 8, "invalid": 0, "failed": 1, "late": 0}
    summary = json.loads(s3.puts["viewer-data/s1/summary.json"])
    assert summary["counts"]["planned"] == 9 and summary["render"]["by"].startswith("worst-case")
    plan = lambda headway: next(study.plan_id(r) for r in planned  # noqa: E731
                                if not r.baseline and r.deliveries[0].headway_min == headway)
    # spec.yaml asks for best 1 and worst 1 (conftest.spec)
    assert summary["render"]["best"] == [plan(4.0)]
    assert summary["render"]["worst"] == [plan(6.0)]


def test_the_same_inputs_give_the_same_bytes():
    s3a, athena_a, _ = study_bucket()
    s3b, athena_b, _ = study_bucket()
    athena_b.page = 1
    handler.summarize_study(s3a, athena_a, BUCKET, "s1", QID)
    handler.summarize_study(s3b, athena_b, BUCKET, "s1", QID)
    assert s3a.puts == s3b.puts


def test_a_study_without_a_variant_list_is_missing_input():
    s3, athena, _ = study_bucket()
    del s3.objects["studies/s1/variants.jsonl"]
    with pytest.raises(MissingInput, match="studies/s1/variants.jsonl"):
        handler.audit_study(s3, BUCKET, "s1")


def test_a_record_that_fails_its_schema_is_named():
    s3, athena, planned = study_bucket()
    key = f"runs/study_id=s1/{planned[0].variant_id}.json"
    s3.objects[key] = (b'{"schema_version": 1}', EARLY)
    with pytest.raises(handler.InvalidRecord, match=key):
        handler.audit_study(s3, BUCKET, "s1")


@pytest.mark.parametrize("event", [{}, {"action": "publish", "study_id": "s1"}, {"action": "audit"},
                                   {"action": "summarize", "study_id": "s1"}])
def test_handle_refuses_bad_input(event, monkeypatch):
    monkeypatch.setenv("BUCKET", BUCKET)
    import sys
    import types

    fake = types.SimpleNamespace(client=lambda name: object())
    monkeypatch.setitem(sys.modules, "boto3", fake)
    with pytest.raises(ValueError):
        handler.handle(event)
