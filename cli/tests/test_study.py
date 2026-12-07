"""The sim command (M4 design §9, §12; R7.1–R7.3, R7.6, R10, R11.2). Every AWS call is stubbed with botocore's
Stubber; no profile on the host is read."""

import io
import json
from datetime import UTC, datetime, timedelta
from pathlib import Path

import boto3
import pytest
import yaml
from botocore.response import StreamingBody
from botocore.stub import Stubber

from simcli import __main__ as cli
from simcli import config
from simcli import study as ops

REGION = "test-region-1"
SM = "arn:aws:states:test-region-1:000000000000:stateMachine:sumo-sim-test-study-runner"
BUCKET = "test-bucket"
NOW = datetime(2026, 12, 6, 15, 0, tzinfo=UTC)


@pytest.fixture(autouse=True)
def no_real_aws(monkeypatch, tmp_path):
    for var in ("AWS_PROFILE", "AWS_SESSION_TOKEN", "AWS_DEFAULT_REGION", "AWS_REGION"):
        monkeypatch.delenv(var, raising=False)
    monkeypatch.setenv("AWS_ACCESS_KEY_ID", "testing")
    monkeypatch.setenv("AWS_SECRET_ACCESS_KEY", "testing")
    monkeypatch.setenv("AWS_CONFIG_FILE", str(tmp_path / "none"))
    monkeypatch.setenv("AWS_SHARED_CREDENTIALS_FILE", str(tmp_path / "none"))
    monkeypatch.setenv("AWS_EC2_METADATA_DISABLED", "true")


@pytest.fixture
def stubs():
    s3 = boto3.client("s3", region_name=REGION)
    sfn = boto3.client("stepfunctions", region_name=REGION)
    with Stubber(s3) as s3_stub, Stubber(sfn) as sfn_stub:
        yield ops.Clients(s3=s3, sfn=sfn, bucket=BUCKET, state_machine_arn=SM), s3_stub, sfn_stub
        s3_stub.assert_no_pending_responses()
        sfn_stub.assert_no_pending_responses()


def body(data: bytes) -> StreamingBody:
    return StreamingBody(io.BytesIO(data), len(data))


def spec_file(tmp_path: Path, **changes) -> tuple[Path, bytes]:
    data = {
        "study_id": "golden-m4",
        "scenario": {"region": "golden", "network_version": "v1", "population": "golden-synthetic", "site": "golden",
                     "window": {"start": "22:00", "end": "22:15"}, "worlds": {"dry": "golden-w1"}},
        "conditions": ["dry"],
        "seeds": 3,
    }
    data.update(changes)
    p = tmp_path / "spec.yaml"
    p.write_text(yaml.safe_dump(data), encoding="utf-8")
    return p, p.read_bytes()


SPEC_KEY = {"Bucket": BUCKET, "Key": "studies/golden-m4/spec.yaml"}


def missing(stub, method="get_object"):
    stub.add_client_error(method, "NoSuchKey", http_status_code=404)


def execution(name: str, status: str = "SUCCEEDED") -> dict:
    return {"executionArn": ops.execution_arn(SM, name), "stateMachineArn": SM, "name": name, "status": status,
            "startDate": NOW}


def listed(stub, *execs):
    stub.add_response("list_executions", {"executions": list(execs)}, {"stateMachineArn": SM, "maxResults": 1000})


def no_execution(stub, name="golden-m4"):
    stub.add_client_error("describe_execution", "ExecutionDoesNotExist", expected_params={
        "executionArn": ops.execution_arn(SM, name)})


def started(stub, name: str, payload: dict):
    stub.add_response("start_execution", {"executionArn": ops.execution_arn(SM, name), "startDate": NOW},
                      {"stateMachineArn": SM, "name": name, "input": json.dumps(payload)})


# ---------------------------------------------------------------- names and inputs (D8)


def test_names_and_inputs():
    assert ops.execution_name("s1") == "s1" and ops.execution_name("s1", 2) == "s1-a2"
    assert ops.start_input("s1") == {"study_id": "s1"}  # a start never carries variants_key (design §9)
    assert ops.rerun_input("s1", 3) == {"study_id": "s1", "variants_key": "studies/s1/variants-a3.jsonl"}
    assert ops.publish_input("s1") == {"study_id": "s1", "publish_only": True}
    assert ops.execution_arn(SM, "s1-a2") == "arn:aws:states:test-region-1:000000000000:execution:sumo-sim-test-study-runner:s1-a2"


# ---------------------------------------------------------------- start (R7.1, R7.2)


def test_start_new_uploads_once_and_sends_the_study_id_only(stubs, tmp_path):
    c, s3, sfn = stubs
    path, data = spec_file(tmp_path)
    missing(s3)
    s3.add_response("put_object", {}, {**SPEC_KEY, "Body": data, "IfNoneMatch": "*", "ContentType": "application/yaml"})
    no_execution(sfn)
    started(sfn, "golden-m4", {"study_id": "golden-m4"})
    assert ops.start(c, path, out=lambda *_: None) == 0


def test_start_with_the_same_spec_writes_nothing(stubs, tmp_path):
    c, s3, sfn = stubs
    path, data = spec_file(tmp_path)
    s3.add_response("get_object", {"Body": body(data)}, SPEC_KEY)  # no put_object follows
    no_execution(sfn)
    started(sfn, "golden-m4", {"study_id": "golden-m4"})
    lines = []
    ops.start(c, path, out=lines.append)
    assert lines[0].endswith("unchanged")


def test_start_with_a_changed_spec_is_refused(stubs, tmp_path):
    c, s3, _ = stubs
    path, _ = spec_file(tmp_path)
    s3.add_response("get_object", {"Body": body(b"study_id: golden-m4\nseeds: 9\n")}, SPEC_KEY)
    with pytest.raises(ops.Refused, match="R7.2"):
        ops.start(c, path)


@pytest.mark.parametrize("state", ["RUNNING", "SUCCEEDED", "FAILED"])
def test_start_reports_an_existing_execution_and_starts_no_second(stubs, tmp_path, state):
    c, s3, sfn = stubs
    path, data = spec_file(tmp_path)
    s3.add_response("get_object", {"Body": body(data)}, SPEC_KEY)
    sfn.add_response("describe_execution", {"executionArn": ops.execution_arn(SM, "golden-m4"), "stateMachineArn": SM,
                                            "status": state, "startDate": NOW})
    lines = []
    assert ops.start(c, path, out=lines.append) == 0
    assert lines[-1] == f"execution golden-m4 already exists: {state} (no second execution started)"


def test_a_conditional_upload_answered_412_reads_back_the_stored_spec(stubs, tmp_path):
    c, s3, sfn = stubs
    path, data = spec_file(tmp_path)
    missing(s3)
    s3.add_client_error("put_object", "PreconditionFailed", http_status_code=412)
    s3.add_response("get_object", {"Body": body(data)}, SPEC_KEY)  # the other start wrote the same bytes
    no_execution(sfn)
    started(sfn, "golden-m4", {"study_id": "golden-m4"})
    assert ops.start(c, path, out=lambda *_: None) == 0


def test_a_412_with_other_bytes_is_refused(stubs, tmp_path):
    c, s3, _ = stubs
    path, _ = spec_file(tmp_path)
    missing(s3)
    s3.add_client_error("put_object", "PreconditionFailed", http_status_code=412)
    s3.add_response("get_object", {"Body": body(b"other")}, SPEC_KEY)
    with pytest.raises(ops.Refused, match="R7.2"):
        ops.upload_spec(c, "golden-m4", path.read_bytes(), sleep=lambda s: None)


def test_a_409_is_retried_and_then_accepted(stubs, tmp_path):
    c, s3, _ = stubs
    path, data = spec_file(tmp_path)
    missing(s3)
    s3.add_client_error("put_object", "ConditionalRequestConflict", http_status_code=409)
    missing(s3)
    s3.add_response("put_object", {}, {**SPEC_KEY, "Body": data, "IfNoneMatch": "*", "ContentType": "application/yaml"})
    waits = []
    assert ops.upload_spec(c, "golden-m4", data, sleep=waits.append, jitter=lambda: 0.5) == "uploaded"
    assert waits == [1.0]


def test_a_409_four_times_stops_with_a_message(stubs, tmp_path):
    c, s3, _ = stubs
    _, data = spec_file(tmp_path)
    for _ in range(4):
        missing(s3)
        s3.add_client_error("put_object", "ConditionalRequestConflict", http_status_code=409)
    with pytest.raises(ops.Refused, match="409 ConditionalRequestConflict 4 times"):
        ops.upload_spec(c, "golden-m4", data, sleep=lambda s: None)


def test_start_refuses_a_study_id_ending_in_a2_before_any_call(stubs, tmp_path):
    c, _, _ = stubs
    path, _ = spec_file(tmp_path, study_id="golden-m4-a2")
    with pytest.raises(ops.Refused, match="-a<N>"):
        ops.start(c, path)


def test_the_boto3_pin_accepts_if_none_match():
    """Stubber validates parameters against the pinned boto3's service model (design §9, §14)."""
    s3 = boto3.client("s3", region_name=REGION)
    with Stubber(s3) as stub:
        stub.add_response("put_object", {}, {"Bucket": "b", "Key": "k", "Body": b"x", "IfNoneMatch": "*"})
        s3.put_object(Bucket="b", Key="k", Body=b"x", IfNoneMatch="*")
        stub.add_response("put_object", {}, {"Bucket": "b", "Key": "k", "Body": b"x", "IfNoneMatchTypo": "*"})
        with pytest.raises(Exception, match="Unknown parameter"):
            s3.put_object(Bucket="b", Key="k", Body=b"x", IfNoneMatchTypo="*")


# ---------------------------------------------------------------- rerun-failed (R7.3) and publish (R7.6)

LINES = [json.dumps({"variant_id": v, "study_id": "golden-m4"}) for v in ("aaaaaaaaaaaa", "bbbbbbbbbbbb", "cccccccccccc")]
VARIANTS = ("\n".join(LINES) + "\n").encode()


def records(stub, *vids):
    stub.add_response("list_objects_v2", {"Contents": [{"Key": f"runs/study_id=golden-m4/{v}.json", "LastModified": NOW}
                                                       for v in vids], "IsTruncated": False},
                      {"Bucket": BUCKET, "Prefix": "runs/study_id=golden-m4/"})


@pytest.mark.parametrize("earlier, n", [((execution("golden-m4", "FAILED"),), 2),
                                        ((execution("golden-m4", "FAILED"), execution("golden-m4-a2", "FAILED")), 3)])
def test_rerun_failed_starts_the_next_suffix_with_the_variants_without_a_record(stubs, earlier, n):
    c, s3, sfn = stubs
    s3.add_response("get_object", {"Body": body(VARIANTS)}, {"Bucket": BUCKET, "Key": "studies/golden-m4/variants.jsonl"})
    listed(sfn, *earlier)
    records(s3, "bbbbbbbbbbbb")
    listed(sfn, *earlier)
    s3.add_response("put_object", {}, {"Bucket": BUCKET, "Key": f"studies/golden-m4/variants-a{n}.jsonl",
                                       "Body": (LINES[0] + "\n" + LINES[2] + "\n").encode(), "IfNoneMatch": "*",
                                       "ContentType": "application/x-ndjson"})
    started(sfn, f"golden-m4-a{n}", {"study_id": "golden-m4", "variants_key": f"studies/golden-m4/variants-a{n}.jsonl"})
    assert ops.rerun_failed(c, "golden-m4", out=lambda *_: None) == 0


def test_rerun_failed_with_nothing_to_rerun_points_to_publish(stubs):
    c, s3, sfn = stubs
    s3.add_response("get_object", {"Body": body(VARIANTS)})
    listed(sfn, execution("golden-m4"))
    records(s3, "aaaaaaaaaaaa", "bbbbbbbbbbbb", "cccccccccccc")
    with pytest.raises(ops.Refused, match="sim study publish golden-m4"):
        ops.rerun_failed(c, "golden-m4")


@pytest.mark.parametrize("command", [ops.rerun_failed, ops.publish])
def test_rerun_failed_and_publish_refuse_while_an_execution_runs(stubs, command):
    c, s3, sfn = stubs
    s3.add_response("get_object", {"Body": body(VARIANTS)})
    listed(sfn, execution("golden-m4", "FAILED"), execution("golden-m4-a2", "RUNNING"))
    with pytest.raises(ops.Refused, match="golden-m4-a2 of study golden-m4 is still running"):
        command(c, "golden-m4")


def test_publish_starts_the_next_suffix_with_publish_only(stubs):
    c, s3, sfn = stubs
    s3.add_response("get_object", {"Body": body(VARIANTS)})
    earlier = (execution("golden-m4", "FAILED"), execution("golden-m4-a2", "FAILED"), execution("other-a9"))
    listed(sfn, *earlier)
    listed(sfn, *earlier)
    started(sfn, "golden-m4-a3", {"study_id": "golden-m4", "publish_only": True})
    assert ops.publish(c, "golden-m4", out=lambda *_: None) == 0


def test_publish_refuses_a_study_with_no_variant_list(stubs):
    c, s3, _ = stubs
    missing(s3)
    with pytest.raises(ops.Refused, match="never expanded"):
        ops.publish(c, "golden-m4")


# ---------------------------------------------------------------- status


def summary(late: int) -> bytes:
    return json.dumps({"counts": {"planned": 3, "completed": 3, "valid": 3 - late, "invalid": 0, "failed": 0,
                                  "late": late}}).encode()


def status_lines(c, s3, sfn, *, late=0, summary_at=NOW, record_at=NOW - timedelta(minutes=5), no_summary=False):
    listed(sfn, execution("golden-m4"))
    sfn.add_response("list_map_runs", {"mapRuns": []})
    s3.add_response("list_objects_v2", {"Contents": [{"Key": "runs/study_id=golden-m4/aaaaaaaaaaaa.json",
                                                      "LastModified": record_at}], "IsTruncated": False})
    if no_summary:
        s3.add_client_error("head_object", "404", http_status_code=404)
    else:
        s3.add_response("head_object", {"LastModified": summary_at})
        s3.add_response("get_object", {"Body": body(summary(late))})
    lines = []
    ops.status(c, "golden-m4", out=lines.append)
    return lines


def test_status_prints_the_publish_hint_for_late_runs(stubs):
    lines = status_lines(*stubs, late=1)
    assert lines[0] == "execution golden-m4: SUCCEEDED"
    assert lines[-1] == "publish again: the summary leaves out 1 late run records. Run: sim study publish golden-m4"


def test_status_prints_the_hint_for_a_record_newer_than_the_summary(stubs):
    lines = status_lines(*stubs, record_at=NOW + timedelta(minutes=1))
    assert "1 run records newer than the summary" in lines[-1]


def test_status_without_hint_and_without_summary(stubs):
    c, s3, sfn = stubs
    assert not any("publish again" in line for line in status_lines(c, s3, sfn))
    lines = status_lines(c, s3, sfn, no_summary=True)
    assert lines == ["execution golden-m4: SUCCEEDED", "run records: 1", "summary: none yet"]


# ---------------------------------------------------------------- config and the command line


def test_stage_config_and_stack_outputs(tmp_path):
    (tmp_path / "infra" / "config").mkdir(parents=True)
    (tmp_path / "infra" / "config" / "dev.json").write_text(json.dumps({"region": REGION}), encoding="utf-8")
    assert config.load_stage("dev", tmp_path) == config.Stage(name="dev", region=REGION)
    cf = boto3.client("cloudformation", region_name=REGION)
    with Stubber(cf) as stub:
        out = lambda k, v: {"OutputKey": k, "OutputValue": v}  # noqa: E731
        stub.add_response("describe_stacks", {"Stacks": [{"StackName": "w", "CreationTime": NOW, "StackStatus": "CREATE_COMPLETE",
                                                          "Outputs": [out("StudyRunnerArn", SM)]}]}, {"StackName": "sumo-sim-dev-workflow"})
        stub.add_response("describe_stacks", {"Stacks": [{"StackName": "d", "CreationTime": NOW, "StackStatus": "CREATE_COMPLETE",
                                                          "Outputs": [out("BucketName", BUCKET)]}]}, {"StackName": "sumo-sim-dev-data"})
        assert config.targets(cf, "dev") == config.Targets(state_machine_arn=SM, bucket=BUCKET)


def test_main_maps_a_refusal_to_exit_1(stubs, tmp_path, capsys):
    c, s3, _ = stubs
    missing(s3)
    assert cli.main(["--stage", "dev", "study", "publish", "golden-m4"], make_clients=lambda stage: c) == 1
    assert "never expanded" in capsys.readouterr().err


def test_main_requires_a_known_command():
    with pytest.raises(SystemExit):
        cli.main(["--stage", "dev", "study", "deploy", "x"], make_clients=lambda stage: None)


def test_start_input_has_no_variants_key_anywhere():
    assert "variants_key" not in json.dumps(ops.start_input("golden-m4"))


def test_rerun_failed_reuses_a_list_left_by_an_attempt_that_never_started(stubs):
    c, s3, sfn = stubs
    s3.add_response("get_object", {"Body": body(VARIANTS)})
    listed(sfn, execution("golden-m4", "FAILED"))
    records(s3, "bbbbbbbbbbbb")
    listed(sfn, execution("golden-m4", "FAILED"))
    s3.add_client_error("put_object", "PreconditionFailed", http_status_code=412)
    s3.add_response("get_object", {"Body": body((LINES[0] + "\n" + LINES[2] + "\n").encode())},
                    {"Bucket": BUCKET, "Key": "studies/golden-m4/variants-a2.jsonl"})
    started(sfn, "golden-m4-a2", {"study_id": "golden-m4", "variants_key": "studies/golden-m4/variants-a2.jsonl"})
    assert ops.rerun_failed(c, "golden-m4", out=lambda *_: None) == 0


def test_rerun_failed_takes_the_next_suffix_when_the_old_list_differs(stubs):
    c, s3, sfn = stubs
    s3.add_response("get_object", {"Body": body(VARIANTS)})
    listed(sfn, execution("golden-m4", "FAILED"))
    records(s3, "bbbbbbbbbbbb")
    listed(sfn, execution("golden-m4", "FAILED"))
    s3.add_client_error("put_object", "PreconditionFailed", http_status_code=412)
    s3.add_response("get_object", {"Body": body(b"another list\n")})
    s3.add_response("put_object", {}, {"Bucket": BUCKET, "Key": "studies/golden-m4/variants-a3.jsonl",
                                       "Body": (LINES[0] + "\n" + LINES[2] + "\n").encode(), "IfNoneMatch": "*",
                                       "ContentType": "application/x-ndjson"})
    started(sfn, "golden-m4-a3", {"study_id": "golden-m4", "variants_key": "studies/golden-m4/variants-a3.jsonl"})
    assert ops.rerun_failed(c, "golden-m4", out=lambda *_: None) == 0


def test_status_hints_for_records_the_summary_did_not_count(stubs):
    c, s3, sfn = stubs
    listed(sfn, execution("golden-m4"))
    sfn.add_response("list_map_runs", {"mapRuns": []})
    s3.add_response("list_objects_v2", {"Contents": [
        {"Key": f"runs/study_id=golden-m4/{v}.json", "LastModified": NOW - timedelta(minutes=5)}
        for v in ("aaaaaaaaaaaa", "bbbbbbbbbbbb", "cccccccccccc")], "IsTruncated": False})
    s3.add_response("head_object", {"LastModified": NOW})
    s3.add_response("get_object", {"Body": body(json.dumps({"counts": {"planned": 3, "completed": 2, "valid": 2,
                                                                       "invalid": 0, "failed": 1, "late": 0}}).encode())})
    lines = []
    ops.status(c, "golden-m4", out=lines.append)
    assert lines[-1] == "publish again: the summary leaves out 1 run records it did not count. Run: sim study publish golden-m4"


# ---------------------------------------------------------------- M5b: libraries at start (M5b design §1, §4, §7)

ROOT = Path(__file__).resolve().parents[2]
FIXTURES = ROOT / "sim" / "tests" / "fixtures" / "scenario"
DELIVERY = {"fleet": "golden-mixer-v0", "count": 3, "origin": "golden-yard", "gate": "east",
            "first_departure": "22:01", "headway_min": 2}
GATES_KEY = {"Bucket": BUCKET, "Key": "inputs/net/golden/v1/sites/golden/gates.json"}
GOLDEN_GATES = [{"id": "east.a1", "gate": "east", "lanes": ["CG_0"], "pos": 315.6, "end_pos": 435.6}]
LIB = "studies/golden-m4/libraries/"


def uploaded(stub, key: str, data: bytes, content_type: str):
    missing(stub)
    stub.add_response("put_object", {}, {"Bucket": BUCKET, "Key": key, "Body": data, "IfNoneMatch": "*",
                                         "ContentType": content_type})


def test_start_refuses_a_library_that_fails_its_gate_before_any_call(stubs, tmp_path):
    c, s3, sfn = stubs
    path, _ = spec_file(tmp_path, personas="kl-mix-v0")
    with pytest.raises(ops.Refused, match="approval missing"):
        ops.start(c, path, out=lambda *_: None, scenarios=ROOT / "scenarios")  # the template: all TODO


def test_start_refuses_a_missing_fleet(stubs, tmp_path):
    c, s3, sfn = stubs
    path, _ = spec_file(tmp_path, deliveries=[{**DELIVERY, "fleet": "nope-v0"}])
    with pytest.raises(ops.Refused, match="fleets/nope-v0: no file"):
        ops.start(c, path, out=lambda *_: None, scenarios=FIXTURES)


def test_start_uploads_each_library_once_with_the_manifest_last(stubs, tmp_path):
    from simkit.scenario import transfer

    c, s3, sfn = stubs
    path, data = spec_file(tmp_path, personas="golden-mix-v0", deliveries=[DELIVERY])
    s3.add_response("get_object", {"Body": body(json.dumps(GOLDEN_GATES).encode())}, GATES_KEY)
    uploaded(s3, "studies/golden-m4/spec.yaml", data, "application/yaml")
    files = {k: (FIXTURES / f"{k}.yaml").read_bytes()
             for k in ("fleets/golden-mixer-v0", "origins/golden", "personas/golden-mix-v0")}
    for k in sorted(files):
        uploaded(s3, f"{LIB}{k}.yaml", files[k], "application/yaml")
    uploaded(s3, f"{LIB}manifest.json", transfer.manifest_bytes(files), "application/json")
    no_execution(sfn)
    started(sfn, "golden-m4", {"study_id": "golden-m4"})
    lines = []
    assert ops.start(c, path, out=lines.append, scenarios=FIXTURES) == 0
    assert not [line for line in lines if line.startswith("warning")]  # golden: no ban region; every departure due
    assert lines[-2].startswith(f"{LIB}manifest.json: uploaded")


def test_a_missing_closure_is_a_warning_not_a_refusal(stubs, tmp_path):
    c, s3, sfn = stubs
    path, data = spec_file(tmp_path, closures=[{"id": "golden-gate-lane", "enabled": [False, True]}])
    uploaded(s3, "studies/golden-m4/spec.yaml", data, "application/yaml")
    no_execution(sfn)
    started(sfn, "golden-m4", {"study_id": "golden-m4"})
    lines = []
    assert ops.start(c, path, out=lines.append, scenarios=FIXTURES) == 0
    assert lines[0].startswith("warning: no closure file for site golden") and "exit 2" in lines[0]
    assert not any(LIB in line for line in lines)  # no library, no manifest


def test_a_gate_with_two_approaches_is_refused(stubs, tmp_path):
    c, s3, sfn = stubs
    path, _ = spec_file(tmp_path, deliveries=[DELIVERY])
    two = GOLDEN_GATES + [{**GOLDEN_GATES[0], "id": "east.a2"}]
    s3.add_response("get_object", {"Body": body(json.dumps(two).encode())}, GATES_KEY)
    with pytest.raises(ops.Refused, match="gate 'east' has 2 approaches"):
        ops.start(c, path, out=lambda *_: None, scenarios=FIXTURES)


def test_ban_and_not_due_warnings_are_printed(stubs, tmp_path, monkeypatch):
    monkeypatch.setenv("SIMKIT_ALLOW_SYNTHETIC_LIBRARIES", "1")
    c, s3, sfn = stubs
    scen = tmp_path / "scenarios"
    n = {"value": 1.0, "source": "assumption"}
    approved = {"by": "synthetic fixture", "date": "2026-12-07"}
    (scen / "fleets").mkdir(parents=True)
    (scen / "origins").mkdir()
    (scen / "fleets" / "mixer-v0.yaml").write_text(yaml.safe_dump({
        "id": "mixer-v0", "approval": approved, "vclass": "truck", "length_m": n, "width_m": n, "accel": n,
        "decel": n, "mass_kg": "unknown", "gvw_kg": {"value": 25000, "source": "assumption"}}), encoding="utf-8")
    (scen / "origins" / "klang-valley.yaml").write_text(yaml.safe_dump({
        "id": "klang-valley", "approval": approved, "network_version": "v1",
        "origins": [{"id": "yard", "edge": "E1", "pos_m": n}]}), encoding="utf-8")
    path, data = spec_file(tmp_path, scenario={
        "region": "klang-valley", "network_version": "v1", "population": "p", "site": "site01",
        "window": {"start": "06:00", "end": "07:00"}, "worlds": {"dry": "w"}},
        deliveries=[{"fleet": "mixer-v0", "count": 3, "origin": "yard", "gate": "north", "first_departure": "06:40",
                     "headway_min": 15}])
    s3.add_response("get_object", {"Body": body(json.dumps([{**GOLDEN_GATES[0], "gate": "north"}]).encode())},
                    {"Bucket": BUCKET, "Key": "inputs/net/klang-valley/v1/sites/site01/gates.json"})
    uploaded(s3, "studies/golden-m4/spec.yaml", data, "application/yaml")
    files = {"fleets/mixer-v0": (scen / "fleets" / "mixer-v0.yaml").read_bytes(),
             "origins/klang-valley": (scen / "origins" / "klang-valley.yaml").read_bytes()}
    for k in sorted(files):
        uploaded(s3, f"{LIB}{k}.yaml", files[k], "application/yaml")
    from simkit.scenario import transfer

    uploaded(s3, f"{LIB}manifest.json", transfer.manifest_bytes(files), "application/json")
    no_execution(sfn)
    started(sfn, "golden-m4", {"study_id": "golden-m4"})
    lines = []
    assert ops.start(c, path, out=lines.append, scenarios=scen) == 0
    warnings = [line for line in lines if line.startswith("warning")]
    assert "lorry ban: fleet mixer-v0 (registered weight 25000 kg)" in warnings[0]
    assert "06:40, 06:55" in warnings[0] and "not checked (OQ-8)" in warnings[0]
    assert "1 of 3 departures fall outside the run 06:00-07:00" in warnings[1]


def test_the_scenarios_option_reaches_start():
    args = cli.build_parser().parse_args(["--stage", "test", "study", "start", "s.yaml", "--scenarios", "lib"])
    assert args.scenarios == Path("lib")


def test_an_origin_not_in_the_origin_file_is_refused_before_any_call(stubs, tmp_path):
    c, s3, sfn = stubs
    path, _ = spec_file(tmp_path, deliveries=[{**DELIVERY, "origin": "far-yard"}])
    with pytest.raises(ops.Refused, match=r"origins \['far-yard'\] are not in origins/golden"):
        ops.start(c, path, out=lambda *_: None, scenarios=FIXTURES)


def test_an_origin_file_of_another_network_version_is_refused(stubs, tmp_path):
    c, s3, sfn = stubs
    path, _ = spec_file(tmp_path, scenario={
        "region": "golden", "network_version": "v2", "population": "golden-synthetic", "site": "golden",
        "window": {"start": "22:00", "end": "22:15"}, "worlds": {"dry": "golden-w1"}}, deliveries=[DELIVERY])
    with pytest.raises(ops.Refused, match="origins/golden name edges of network 'v1', not the study's 'v2'"):
        ops.start(c, path, out=lambda *_: None, scenarios=FIXTURES)


def test_a_library_that_is_not_yaml_is_refused_not_a_traceback(stubs, tmp_path):
    c, s3, sfn = stubs
    scen = tmp_path / "scenarios"
    (scen / "personas").mkdir(parents=True)
    (scen / "personas" / "bad-v0.yaml").write_bytes(b"id: [unclosed\n\xff")
    path, _ = spec_file(tmp_path, personas="bad-v0")
    with pytest.raises(ops.Refused, match="personas/bad-v0: .* is not a UTF-8 YAML file"):
        ops.start(c, path, out=lambda *_: None, scenarios=scen)


def test_a_library_that_is_not_valid_yaml_is_refused(stubs, tmp_path):
    c, s3, sfn = stubs
    scen = tmp_path / "scenarios"
    (scen / "personas").mkdir(parents=True)
    (scen / "personas" / "bad-v0.yaml").write_text("id: [unclosed\n", encoding="utf-8")
    path, _ = spec_file(tmp_path, personas="bad-v0")
    with pytest.raises(ops.Refused, match="personas/bad-v0: .* is not a UTF-8 YAML file: while parsing"):
        ops.start(c, path, out=lambda *_: None, scenarios=scen)


def test_library_uploads_are_once_only(stubs):
    """M5b R6.2 on the CLI side: the same bytes already there are fine; other bytes refuse the start."""
    c, s3, sfn = stubs
    data = (FIXTURES / "personas" / "golden-mix-v0.yaml").read_bytes()
    s3.add_response("get_object", {"Body": body(data)}, {"Bucket": BUCKET, "Key": f"{LIB}personas/golden-mix-v0.yaml"})
    s3.add_response("get_object", {"Body": body(b"{}")}, {"Bucket": BUCKET, "Key": f"{LIB}manifest.json"})
    with pytest.raises(ops.Refused, match="manifest.json already holds other bytes: the study's libraries changed"):
        ops.upload_libraries(c, "golden-m4", {"personas/golden-mix-v0": data})
    s3.add_response("get_object", {"Body": body(data + b"# edited\n")},
                    {"Bucket": BUCKET, "Key": f"{LIB}personas/golden-mix-v0.yaml"})
    with pytest.raises(ops.Refused, match="already holds other bytes: a changed library needs a new version"):
        ops.upload_libraries(c, "golden-m4", {"personas/golden-mix-v0": data})


def test_the_golden_m5b_study_collects_its_four_libraries(stubs):
    """The post-merge study's path in the CLI: a non-dry condition is collected, the golden fixtures pass in region
    golden, and nothing is warned (no ban region; every departure due)."""
    c, s3, sfn = stubs
    spec, _ = ops.validate_spec(ROOT / "scenarios" / "studies" / "golden-m5b.yaml")
    assert ops.library_names(spec) == [("personas", "golden-mix-v0"), ("fleets", "golden-mixer-v0"),
                                       ("conditions", "golden-storm-v0"), ("origins", "golden")]
    s3.add_response("get_object", {"Body": body(json.dumps(GOLDEN_GATES).encode())}, GATES_KEY)
    files, warnings = ops.collect_libraries(c, spec, FIXTURES)
    assert sorted(files) == ["conditions/golden-storm-v0", "fleets/golden-mixer-v0", "origins/golden",
                             "personas/golden-mix-v0"]
    assert warnings == []


def test_a_closure_file_is_uploaded_and_an_id_it_lacks_is_a_warning(stubs, tmp_path):
    """Review C5: the closure path at start: the site's file goes up with the others; an id it does not define is a
    warning, and its runs exit 2 (M5b R5.6)."""
    from simkit.scenario import transfer

    c, s3, sfn = stubs
    scen = tmp_path / "scenarios"
    (scen / "closures").mkdir(parents=True)
    closure = (b"id: golden\napproval: {by: golden fixture, date: '2026-12-07'}\nsources: []\n"
               b"closures:\n  - {id: kerb, approaches: [east.a1], source: assumption}\n")
    (scen / "closures" / "golden.yaml").write_bytes(closure)
    path, data = spec_file(tmp_path, closures=[{"id": "kerb", "enabled": [False, True]},
                                               {"id": "other", "enabled": [True]}])
    uploaded(s3, "studies/golden-m4/spec.yaml", data, "application/yaml")
    uploaded(s3, f"{LIB}closures/golden.yaml", closure, "application/yaml")
    uploaded(s3, f"{LIB}manifest.json", transfer.manifest_bytes({"closures/golden": closure}), "application/json")
    no_execution(sfn)
    started(sfn, "golden-m4", {"study_id": "golden-m4"})
    lines = []
    assert ops.start(c, path, out=lines.append, scenarios=scen) == 0
    assert lines[0] == "warning: closure other is not defined for site golden: its runs will exit 2 (R5.6)"
    assert f"{LIB}closures/golden.yaml: uploaded" in lines
