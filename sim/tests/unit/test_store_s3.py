"""The s3://<bucket> store (M4 design §4; R3.1–R3.4). No AWS call: botocore's Stubber answers reads
and lists, and a `before-send` hook answers the retry tests below the retry logic, so botocore's own
retries run. Credentials and config files are pointed at nothing, so no profile on the host is read.
"""

import io

import pytest

boto3 = pytest.importorskip("boto3")
from botocore.awsrequest import AWSResponse  # noqa: E402
from botocore.response import StreamingBody  # noqa: E402
from botocore.stub import Stubber  # noqa: E402

from simkit import store  # noqa: E402
from simkit.errors import (  # noqa: E402
    InputAccessDenied,
    InputUnreadable,
    InvalidInput,
    MissingInput,
    StoreWriteFailed,
)

BUCKET = "test-bucket"
REGION = "test-region-1"  # never resolved: every call is answered locally


@pytest.fixture(autouse=True)
def no_real_aws(monkeypatch, tmp_path):
    for var in ("AWS_PROFILE", "AWS_SESSION_TOKEN", "AWS_DEFAULT_REGION"):
        monkeypatch.delenv(var, raising=False)
    monkeypatch.setenv("AWS_ACCESS_KEY_ID", "testing")
    monkeypatch.setenv("AWS_SECRET_ACCESS_KEY", "testing")
    monkeypatch.setenv("AWS_REGION", REGION)
    monkeypatch.setenv("AWS_CONFIG_FILE", str(tmp_path / "no-config"))
    monkeypatch.setenv("AWS_SHARED_CREDENTIALS_FILE", str(tmp_path / "no-credentials"))
    monkeypatch.setenv("AWS_EC2_METADATA_DISABLED", "true")


@pytest.fixture
def stubbed():
    client = boto3.client("s3", region_name=REGION)
    with Stubber(client) as stub:
        yield store.S3Store(BUCKET, client=client), stub
        stub.assert_no_pending_responses()


def body(data: bytes) -> StreamingBody:
    return StreamingBody(io.BytesIO(data), len(data))


def listed(*keys: str) -> dict:
    return {"Contents": [{"Key": k} for k in keys], "KeyCount": len(keys)}


# ---------------------------------------------------------------- open_store


def test_open_store_gives_an_s3_store_for_a_bare_bucket():
    s = store.open_store(f"s3://{BUCKET}")
    assert isinstance(s, store.S3Store) and s.bucket == BUCKET
    assert s.client.meta.region_name == REGION  # from AWS_REGION, no literal in simkit (R3.2)


@pytest.mark.parametrize("uri", ["s3://bucket/prefix", "s3://bucket/a/b", "s3://", "s3:///x", "s3://b?x=1"])
def test_open_store_refuses_s3_with_a_path(uri):
    with pytest.raises(InvalidInput):
        store.open_store(uri)


# ---------------------------------------------------------------- reads (R3.1, R3.3)


def test_read_200(stubbed):
    s, stub = stubbed
    stub.add_response("get_object", {"Body": body(b"hello")}, {"Bucket": BUCKET, "Key": "studies/s/x.json"})
    assert s.read_bytes("studies/s/x.json") == b"hello"


def test_read_404_is_missing_input(stubbed):
    s, stub = stubbed
    stub.add_client_error("get_object", "NoSuchKey", http_status_code=404)
    with pytest.raises(MissingInput) as info:
        s.read_bytes("inputs/net/r/v1/manifest.json")
    assert info.value.exit_code == 3 and info.value.error_class == "missing_input"
    assert "s3://test-bucket/inputs/net/r/v1/manifest.json" in str(info.value)


def test_read_403_on_a_key_that_is_not_listed_is_missing(stubbed):
    s, stub = stubbed
    stub.add_client_error("get_object", "AccessDenied", http_status_code=403)
    stub.add_response("list_objects_v2", listed(), {"Bucket": BUCKET, "Prefix": "worlds/w/manifest.json", "MaxKeys": 1})
    with pytest.raises(MissingInput):
        s.read_bytes("worlds/w/manifest.json")


def test_read_403_on_a_listed_key_is_access_denied(stubbed):
    s, stub = stubbed
    stub.add_client_error("get_object", "AccessDenied", http_status_code=403)
    stub.add_response("list_objects_v2", listed("worlds/w/manifest.json"))
    with pytest.raises(InputAccessDenied) as info:
        s.read_bytes("worlds/w/manifest.json")
    assert info.value.exit_code == 3 and info.value.error_class == "access_denied"
    assert "access denied" in str(info.value)


def test_read_403_where_listing_is_denied_too_is_access_denied(stubbed):
    s, stub = stubbed
    stub.add_client_error("get_object", "AccessDenied", http_status_code=403)
    stub.add_client_error("list_objects_v2", "AccessDenied", http_status_code=403)
    with pytest.raises(InputAccessDenied):
        s.read_bytes("other/x")


def test_read_other_errors_are_unreadable(stubbed):
    s, stub = stubbed
    stub.add_client_error("get_object", "SlowDown", http_status_code=503)
    with pytest.raises(InputUnreadable) as info:
        s.read_bytes("studies/s/x.json")
    assert info.value.exit_code == 3


def test_download_writes_the_file_and_leaves_nothing_on_404(stubbed, tmp_path):
    s, stub = stubbed
    stub.add_response("get_object", {"Body": body(b"a" * 3_000_000)})
    stub.add_client_error("get_object", "NoSuchKey", http_status_code=404)
    dest = tmp_path / "in" / "routes.xml"
    s.download("worlds/w/routes.xml", dest)
    assert dest.read_bytes() == b"a" * 3_000_000
    missing = tmp_path / "in" / "missing.xml"
    with pytest.raises(MissingInput):
        s.download("worlds/w/missing.xml", missing)
    assert not missing.exists()
    assert [p.name for p in (tmp_path / "in").iterdir()] == ["routes.xml"]


# ---------------------------------------------------------------- exists


def test_exists_lists_rather_than_heads(stubbed):
    s, stub = stubbed
    stub.add_response("list_objects_v2", listed("runs/study_id=s/a.json"),
                      {"Bucket": BUCKET, "Prefix": "runs/study_id=s/a.json", "MaxKeys": 1})
    stub.add_response("list_objects_v2", listed())
    stub.add_response("list_objects_v2", listed("runs/study_id=s/a.json2"))
    assert s.exists("runs/study_id=s/a.json") is True
    assert s.exists("runs/study_id=s/a.json") is False
    assert s.exists("runs/study_id=s/a.json") is False  # only a longer key shares the prefix


def test_exists_access_denied(stubbed):
    s, stub = stubbed
    stub.add_client_error("list_objects_v2", "AccessDenied", http_status_code=403)
    with pytest.raises(InputAccessDenied):
        s.exists("secret/x")


# ---------------------------------------------------------------- writes (R3.1, R3.4)


def test_put_writes_results_and_runs(stubbed, tmp_path):
    s, stub = stubbed
    stub.add_response("put_object", {}, {"Bucket": BUCKET, "Key": "results/tripinfo/study_id=s/v.parquet",
                                         "Body": b"pq"})
    stub.add_response("put_object", {})
    s.put_bytes("results/tripinfo/study_id=s/v.parquet", b"pq")
    src = tmp_path / "record.json"
    src.write_bytes(b"{}")
    s.put_file("runs/study_id=s/v.json", src)


@pytest.mark.parametrize("key", ["inputs/x", "studies/s/spec.yaml", "worlds/w/a", "viewer-data/s/x", "../runs/x"])
def test_put_outside_the_writable_prefixes_is_refused_without_a_call(stubbed, key):
    s, _ = stubbed
    with pytest.raises((StoreWriteFailed, InvalidInput)):
        s.put_bytes(key, b"x")


class _Raw:
    def __init__(self, body: bytes):
        self._body = body

    def stream(self, *args, **kwargs):
        yield self._body

    def read(self, *args, **kwargs):
        return self._body


def _answer(statuses: list[int]):
    """A before-send hook that answers each PutObject attempt with the next status, below botocore's retries."""
    calls = []

    def handler(request, **kwargs):
        status = statuses[min(len(calls), len(statuses) - 1)]
        calls.append(status)
        body = b"" if status == 200 else b"<Error><Code>InternalError</Code><Message>x</Message></Error>"
        return AWSResponse(request.url, status, {"ETag": '"e"'} if status == 200 else {}, _Raw(body))

    return handler, calls


@pytest.fixture
def real_retries(monkeypatch):
    import time

    monkeypatch.setattr(time, "sleep", lambda s: None)  # botocore's backoff sleeps; skip it
    s = store.open_store(f"s3://{BUCKET}")
    return s


def test_a_write_that_fails_then_succeeds(real_retries):
    handler, calls = _answer([500, 200])
    real_retries.client.meta.events.register("before-send.s3.PutObject", handler)
    real_retries.put_bytes("runs/study_id=s/v.json", b"{}")
    assert calls == [500, 200]


def test_a_write_that_keeps_failing_exits_6_after_its_retries(real_retries):
    handler, calls = _answer([500])
    real_retries.client.meta.events.register("before-send.s3.PutObject", handler)
    with pytest.raises(StoreWriteFailed) as info:
        real_retries.put_bytes("results/stats/study_id=s/v.parquet", b"pq")
    assert info.value.exit_code == 6
    # design §4: retries {"mode": "standard", "max_attempts": 5}. In botocore's Config, max_attempts counts the
    # retries after the first attempt (total_max_attempts would count all), so 1 + 5 attempts.
    assert len(calls) == 6


class _BrokenBody(StreamingBody):
    """A body whose stream breaks off: botocore's retries do not cover it."""

    def __init__(self):
        super().__init__(io.BytesIO(b"partial"), 100)

    def read(self, amt=None):
        from botocore.exceptions import ReadTimeoutError

        raise ReadTimeoutError(endpoint_url="https://s3.test")

    def iter_chunks(self, chunk_size=1024):
        yield b"partial"
        self.read()


def test_a_body_that_breaks_off_is_unreadable_input_and_leaves_no_file(stubbed, tmp_path):
    s, stub = stubbed
    stub.add_response("get_object", {"Body": _BrokenBody()})
    stub.add_response("get_object", {"Body": _BrokenBody()})
    with pytest.raises(InputUnreadable, match="broke off") as info:
        s.read_bytes("worlds/w/routes.xml")
    assert info.value.exit_code == 3
    dest = tmp_path / "in" / "routes.xml"
    with pytest.raises(InputUnreadable, match="broke off"):
        s.download("worlds/w/routes.xml", dest)
    assert list((tmp_path / "in").iterdir()) == []
