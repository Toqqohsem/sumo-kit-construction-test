"""`sim study start | status | rerun-failed | publish` (M4 design §9; R7.1–R7.3, R7.6, R10.1).

Every function takes its AWS clients, so the tests stub them. Execution names and inputs are built by the
small functions at the top, which the tests call directly (D8):

    start         <id>         {"study_id"}
    rerun-failed  <id>-a<N>    {"study_id", "variants_key": "studies/<id>/variants-a<N>.jsonl"}
    publish       <id>-a<N>    {"study_id", "publish_only": true}

N is the next free suffix, from 2. Step Functions refuses a second execution with the same name, which is
what stops a study from running twice (AGENTS §4); the state machine's Mode checks that the name fits.
"""

import json
import random
import re
import time
from dataclasses import dataclass
from pathlib import Path

import yaml
from botocore.exceptions import ClientError
from pydantic import ValidationError

from simcli import config
from simkit import study as simstudy
from simkit.errors import InvalidInput

CONFLICT_RETRIES = 3  # after the first upload, design §9


class Refused(Exception):
    """The command will not do what was asked; the message says why and what to do instead."""


@dataclass(frozen=True)
class Clients:
    s3: object
    sfn: object
    bucket: str
    state_machine_arn: str


# ---------------------------------------------------------------- names and inputs (D8)


def execution_name(study_id: str, n: int | None = None) -> str:
    return study_id if n is None else f"{study_id}-a{n}"


def rerun_key(study_id: str, n: int) -> str:
    return f"studies/{study_id}/variants-a{n}.jsonl"


def start_input(study_id: str) -> dict:
    return {"study_id": study_id}


def rerun_input(study_id: str, n: int) -> dict:
    return {"study_id": study_id, "variants_key": rerun_key(study_id, n)}


def publish_input(study_id: str) -> dict:
    return {"study_id": study_id, "publish_only": True}


def execution_arn(state_machine_arn: str, name: str) -> str:
    head, sep, machine = state_machine_arn.rpartition(":stateMachine:")
    if not sep:
        raise ValueError(f"not a state machine ARN: {state_machine_arn}")
    return f"{head}:execution:{machine}:{name}"


# ---------------------------------------------------------------- S3 and Step Functions helpers


def _code(exc: ClientError) -> tuple[str, int | None]:
    return exc.response.get("Error", {}).get("Code", ""), exc.response.get("ResponseMetadata", {}).get("HTTPStatusCode")


def read_optional(c: Clients, key: str) -> bytes | None:
    try:
        return c.s3.get_object(Bucket=c.bucket, Key=key)["Body"].read()
    except ClientError as exc:
        code, status = _code(exc)
        if code in ("NoSuchKey", "404", "NotFound") or status == 404:
            return None
        raise


def executions(c: Clients, study_id: str) -> list[dict]:
    """This study's executions (<id> and <id>-a<N>), newest first."""
    pattern = re.compile(rf"^{re.escape(study_id)}(-a[0-9]+)?$")
    out, token = [], None
    while True:
        kwargs = {"stateMachineArn": c.state_machine_arn, "maxResults": 1000}
        if token:
            kwargs["nextToken"] = token
        resp = c.sfn.list_executions(**kwargs)
        out += [e for e in resp.get("executions", []) if pattern.match(e["name"])]
        token = resp.get("nextToken")
        if not token:
            return out


def next_free(c: Clients, study_id: str) -> int:
    used = [int(m.group(1)) for e in executions(c, study_id) if (m := re.search(r"-a([0-9]+)$", e["name"]))]
    return max([1, *used]) + 1


def refuse_if_running(c: Clients, study_id: str) -> None:
    running = [e["name"] for e in executions(c, study_id) if e.get("status") == "RUNNING"]
    if running:
        raise Refused(f"execution {running[0]} of study {study_id} is still running: runs in flight have no record "
                      "yet and would start twice. Wait for it to end.")


def describe(c: Clients, name: str) -> dict | None:
    try:
        return c.sfn.describe_execution(executionArn=execution_arn(c.state_machine_arn, name))
    except ClientError as exc:
        if _code(exc)[0] == "ExecutionDoesNotExist":
            return None
        raise


def start_execution(c: Clients, name: str, payload: dict) -> str:
    resp = c.sfn.start_execution(stateMachineArn=c.state_machine_arn, name=name, input=json.dumps(payload))
    return resp["executionArn"]


def record_ids(c: Clients, study_id: str) -> dict[str, object]:
    """variant_id -> LastModified for every run record of the study."""
    prefix = f"runs/study_id={study_id}/"
    out, token = {}, None
    while True:
        kwargs = {"Bucket": c.bucket, "Prefix": prefix}
        if token:
            kwargs["ContinuationToken"] = token
        resp = c.s3.list_objects_v2(**kwargs)
        for obj in resp.get("Contents", []):
            name = obj["Key"][len(prefix):]
            if "/" not in name and name.endswith(".json"):
                out[name[: -len(".json")]] = obj["LastModified"]
        token = resp.get("NextContinuationToken") if resp.get("IsTruncated") else None
        if not token:
            return out


# ---------------------------------------------------------------- start (R7.1, R7.2)


def validate_spec(path: Path) -> tuple[simstudy.StudySpec, bytes]:
    if not path.is_file():
        raise Refused(f"no study spec at {path}")
    body = path.read_bytes()
    try:
        spec = simstudy.StudySpec.model_validate(yaml.safe_load(body))
        simstudy.expand(spec)  # the count, the cap and duplicate ids, before anything is uploaded
    except (ValidationError, yaml.YAMLError, InvalidInput) as exc:
        raise Refused(f"invalid study spec {path}: {exc}") from exc
    return spec, body


def upload_once(c: Clients, key: str, body: bytes, content_type: str, changed: str, sleep=time.sleep,
                jitter=random.random) -> str:
    """Upload one key once: never over other bytes (`changed` says why that is refused), never a second version."""
    conflicts = 0
    while True:
        stored = read_optional(c, key)
        if stored is not None:
            if stored == body:
                return "unchanged"
            raise Refused(f"{key} already holds other bytes: {changed}")
        try:
            c.s3.put_object(Bucket=c.bucket, Key=key, Body=body, IfNoneMatch="*", ContentType=content_type)
            return "uploaded"
        except ClientError as exc:
            code, status = _code(exc)
            if code == "PreconditionFailed" or status == 412:
                continue  # another start wrote it first: read it back and compare
            if code == "ConditionalRequestConflict" or status == 409:
                conflicts += 1
                if conflicts > CONFLICT_RETRIES:
                    raise Refused(f"S3 answered 409 ConditionalRequestConflict {conflicts} times for {key}: "
                                  "another operation keeps changing it. Try again later.") from exc
                sleep(jitter() * 2**conflicts)
                continue
            raise


def upload_spec(c: Clients, study_id: str, body: bytes, sleep=time.sleep, jitter=random.random) -> str:
    """Upload studies/<id>/spec.yaml once (R7.1): never over other bytes, never a second version of the same."""
    key = f"studies/{study_id}/spec.yaml"
    try:
        return upload_once(c, key, body, "application/yaml", "a changed spec needs a new study id (R7.2)", sleep,
                           jitter)
    except Refused as exc:
        if "already holds other bytes" in str(exc):
            raise Refused(f"{key} already holds another spec: a changed spec needs a new study id (R7.2)") from exc
        raise


# ---------------------------------------------------------------- M5b libraries (M5b design §1, §4, §7)


def _as_list(value) -> list:
    return list(value) if isinstance(value, list) else [value]


def library_names(spec: simstudy.StudySpec) -> list[tuple[str, str]]:
    """The library files a study names (M5b design §4): personas, each fleet, each condition but dry, the site's
    closures when it has closures, and the region's origins when it has deliveries."""
    out = []
    if spec.personas:
        out.append(("personas", spec.personas))
    out += sorted({("fleets", d.fleet) for d in spec.deliveries})
    out += [("conditions", c) for c in spec.conditions if c != "dry"]
    if spec.closures:
        out.append(("closures", spec.scenario.site))
    if spec.deliveries:
        out.append(("origins", spec.scenario.region))
    return out


def collect_libraries(c: Clients, spec: simstudy.StudySpec, scenarios: Path | None) -> tuple[dict[str, bytes], list[str]]:
    """Gate every library the study names and return {"<kind>/<name>": bytes} to upload, and the warnings to print.
    A missing or failing persona, fleet, condition or origin file refuses the study; a missing closure is a warning,
    and the run exits 2 (M5b R5.6, D9)."""
    from simkit.scenario import ban, library, schedule

    names = library_names(spec)
    if not names:
        return {}, []
    root = scenarios or (config.repo_root() / "scenarios")
    region = spec.scenario.region
    files: dict[str, bytes] = {}
    models: dict[tuple[str, str], object] = {}
    reasons: list[str] = []
    warnings: list[str] = []
    for kind, name in names:
        path = library.path_for(root, kind, name)
        if not path.is_file():
            if kind == "closures":
                warnings.append(f"no closure file for site {name} at {path}: enabled closures will exit 2 (R5.6)")
                continue
            reasons.append(f"{kind}/{name}: no file at {path}")
            continue
        data = path.read_bytes()
        try:
            raw = yaml.safe_load(data.decode("utf-8"))
        except (UnicodeDecodeError, yaml.YAMLError) as exc:
            reasons.append(f"{kind}/{name}: {path} is not a UTF-8 YAML file: {exc}")
            continue
        problems = library.gate(kind, raw, name, region)
        if problems:
            reasons += problems
            continue
        files[f"{kind}/{name}"] = data
        models[(kind, name)] = library.KINDS[kind].model_validate(raw)
    if reasons:
        raise Refused("libraries refused, nothing uploaded: " + "; ".join(reasons))
    closures = models.get(("closures", spec.scenario.site))
    if closures is not None:
        defined = {x.id for x in closures.closures}
        warnings += [f"closure {x.id} is not defined for site {spec.scenario.site}: its runs will exit 2 (R5.6)"
                     for x in spec.closures if x.id not in defined]
    origins = models.get(("origins", region))
    if origins is not None:
        if origins.network_version != spec.scenario.network_version:
            raise Refused(f"origins/{region} name edges of network {origins.network_version!r}, not the study's "
                          f"{spec.scenario.network_version!r} (M5b D10)")
        known = {o.id for o in origins.origins}
        missing_origins = sorted({d.origin for d in spec.deliveries} - known)
        if missing_origins:
            raise Refused(f"origins {missing_origins} are not in origins/{region}")
    if spec.deliveries:
        _check_gates(c, spec)
    fleets = {name: m for (kind, name), m in models.items() if kind == "fleets"}
    warnings += [w.text() for w in ban.warnings(spec, fleets)]
    warnings += schedule.not_due(spec)
    return files, warnings


def _check_gates(c: Clients, spec: simstudy.StudySpec) -> None:
    """Every delivery's gate has exactly one approach in the site's gates.json (M5b OQ-18)."""
    s = spec.scenario
    key = f"inputs/net/{s.region}/{s.network_version}/sites/{s.site}/gates.json"
    data = read_optional(c, key)
    if data is None:
        raise Refused(f"{key} not found: the deliveries' gates cannot be checked")
    approaches: dict[str, int] = {}
    for g in json.loads(data.decode("utf-8")):
        approaches[g["gate"]] = approaches.get(g["gate"], 0) + 1
    for d in spec.deliveries:
        for gate in _as_list(d.gate):
            n = approaches.get(gate, 0)
            if n != 1:
                raise Refused(f"gate {gate!r} has {n} approaches in {key}; a delivery needs exactly one (M5b OQ-18)")


def upload_libraries(c: Clients, study_id: str, files: dict[str, bytes]) -> list[str]:
    """Each file once, then the manifest last (M5b design §4); nothing when the study names no library."""
    from simkit.scenario import transfer

    if not files:
        return []
    pre = transfer.prefix(study_id)
    changed = "a changed library needs a new version (M5b R1.4, R6.2)"
    out = [f"{pre}{k}.yaml: {upload_once(c, f'{pre}{k}.yaml', data, 'application/yaml', changed)}"
           for k, data in sorted(files.items())]
    manifest = transfer.manifest_bytes(files)
    reason = ("the study's libraries changed since its first start (a file added, removed or edited); a changed "
              "study needs a new study id (M4 R7.2, M5b R6.2)")
    out.append(f"{pre}{transfer.MANIFEST}: "
               f"{upload_once(c, pre + transfer.MANIFEST, manifest, 'application/json', reason)}")
    return out


def start(c: Clients, spec_path: Path, out=print, scenarios: Path | None = None) -> int:
    spec, body = validate_spec(spec_path)
    study_id = spec.study_id
    files, warnings = collect_libraries(c, spec, scenarios)  # refuses before anything is uploaded (M5b R6.1)
    for w in warnings:
        out(f"warning: {w}")
    result = upload_spec(c, study_id, body)
    out(f"spec studies/{study_id}/spec.yaml: {result}")
    for line in upload_libraries(c, study_id, files):
        out(line)
    existing = describe(c, execution_name(study_id))
    if existing is not None:
        out(f"execution {study_id} already exists: {existing['status']} (no second execution started)")
        return 0
    arn = start_execution(c, execution_name(study_id), start_input(study_id))
    out(f"started {arn}")
    return 0


# ---------------------------------------------------------------- status


def status(c: Clients, study_id: str, out=print) -> int:
    runs = executions(c, study_id)
    if not runs:
        out(f"study {study_id}: no execution")
    for e in sorted(runs, key=lambda e: e["name"]):
        out(f"execution {e['name']}: {e['status']}")
        for mr in c.sfn.list_map_runs(executionArn=e["executionArn"]).get("mapRuns", []):
            counts = c.sfn.describe_map_run(mapRunArn=mr["mapRunArn"])["itemCounts"]
            out("  map run: " + ", ".join(f"{k} {counts[k]}" for k in ("total", "succeeded", "failed", "aborted",
                                                                          "running", "pending") if k in counts))
    records = record_ids(c, study_id)
    out(f"run records: {len(records)}")
    key = f"viewer-data/{study_id}/summary.json"
    try:
        head = c.s3.head_object(Bucket=c.bucket, Key=key)
    except ClientError as exc:
        if _code(exc)[1] == 404 or _code(exc)[0] in ("404", "NoSuchKey", "NotFound"):
            out("summary: none yet")
            return 0
        raise
    summary = json.loads(c.s3.get_object(Bucket=c.bucket, Key=key)["Body"].read())
    late = summary["counts"]["late"]
    newer = sorted(vid for vid, lm in records.items() if lm >= head["LastModified"])
    uncounted = len(records) - summary["counts"]["completed"]  # landed while summarize read the records
    out(f"summary: s3://{c.bucket}/{key} (valid {summary['counts']['valid']}, late {late})")
    if late or newer or uncounted > 0:
        if late:
            reason = f"{late} late run records"
        elif newer:
            reason = f"{len(newer)} run records newer than the summary"
        else:
            reason = f"{uncounted} run records it did not count"
        out(f"publish again: the summary leaves out {reason}. Run: sim study publish {study_id}")
    return 0


# ---------------------------------------------------------------- rerun-failed (R7.3) and publish (R7.6)


def _variant_lines(c: Clients, study_id: str) -> list[str]:
    body = read_optional(c, f"studies/{study_id}/variants.jsonl")
    if body is None:
        raise Refused(f"study {study_id} has no studies/{study_id}/variants.jsonl: it was never expanded")
    return [line for line in body.decode("utf-8").splitlines() if line.strip()]


def rerun_failed(c: Clients, study_id: str, out=print) -> int:
    lines = _variant_lines(c, study_id)
    refuse_if_running(c, study_id)
    done = record_ids(c, study_id)
    missing = [line for line in lines if json.loads(line)["variant_id"] not in done]
    if not missing:
        raise Refused(f"every variant of {study_id} has a run record; to publish again, run: sim study publish {study_id}")
    body = "".join(line + "\n" for line in missing).encode("utf-8")
    n = next_free(c, study_id)
    while True:
        key = rerun_key(study_id, n)
        try:
            c.s3.put_object(Bucket=c.bucket, Key=key, Body=body, IfNoneMatch="*", ContentType="application/x-ndjson")
            break
        except ClientError as exc:
            code, status = _code(exc)
            if not (code == "PreconditionFailed" or status == 412):
                raise
            # An earlier attempt wrote this list but never started its execution: reuse it when it is the same
            # list, else take the next suffix. A variant list is never overwritten (AGENTS §8).
            if read_optional(c, key) == body:
                break
            n += 1
    arn = start_execution(c, execution_name(study_id, n), rerun_input(study_id, n))
    out(f"started {arn}: {len(missing)} variants without a run record ({key})")
    return 0


def publish(c: Clients, study_id: str, out=print) -> int:
    _variant_lines(c, study_id)
    refuse_if_running(c, study_id)
    n = next_free(c, study_id)
    arn = start_execution(c, execution_name(study_id, n), publish_input(study_id))
    out(f"started {arn}: audit, partitions, KPI query and summary for the whole study")
    return 0
