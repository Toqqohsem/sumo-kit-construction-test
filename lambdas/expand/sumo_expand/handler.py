"""Expand Lambda: studies/<id>/spec.yaml -> studies/<id>/variants.jsonl (M4 design §5.1; R4).

Input `{"study_id"}`; output `{"variants_key", "runs", "baselines"}` (R4.3). Every check that can fail a
study runs here, before any task starts (R4.2): the spec's model and run cap, the network manifest, and
each condition's world manifest, as M2 checks them at run time (`simkit.bundles`). A spec error raises
`InvalidSpec` and a missing key `MissingInput`; Step Functions sees the class name as the error.

Every key is listed before it is read: under the role's prefix-conditioned ListBucket, a GetObject on a
missing key answers 403, not 404 (design §5.1 step 3).
"""

import json
import os
import sys

import yaml
from pydantic import ValidationError

from simkit import study
from simkit.bundles import network_prefix, variants_key, world_prefix
from simkit.errors import InvalidInput, MissingInput
from simkit.models import NetworkManifest, RunInput, WorldManifest
from simkit.timewin import window_to_sumo

BUCKET_ENV = "BUCKET"


class InvalidSpec(Exception):
    """The study spec, or an input it names, does not fit (R4.2). The execution fails before any run."""


def _exists(s3, bucket: str, key: str) -> bool:
    resp = s3.list_objects_v2(Bucket=bucket, Prefix=key, MaxKeys=1)
    return any(obj.get("Key") == key for obj in resp.get("Contents", []))


def _read(s3, bucket: str, key: str) -> bytes:
    if not _exists(s3, bucket, key):
        raise MissingInput(f"not in the bucket: {key}")
    return s3.get_object(Bucket=bucket, Key=key)["Body"].read()


def _fields(exc: ValidationError) -> str:
    return "; ".join(f"{'.'.join(map(str, e['loc'])) or '(top level)'}: {e['msg']}" for e in exc.errors())


def _manifest(s3, bucket: str, key: str, model):
    try:
        return model.model_validate_json(_read(s3, bucket, key))
    except ValidationError as exc:
        raise InvalidSpec(f"{key} fails its schema: {_fields(exc)}") from exc


def load_spec(s3, bucket: str, study_id: str) -> study.StudySpec:
    key = f"studies/{study_id}/spec.yaml"
    raw = _read(s3, bucket, key)
    try:
        data = yaml.safe_load(raw)
    except yaml.YAMLError as exc:
        raise InvalidSpec(f"{key} is not valid YAML: {exc}") from exc
    try:
        spec = study.StudySpec.model_validate(data)
    except ValidationError as exc:
        raise InvalidSpec(f"{key}: {_fields(exc)}") from exc
    if spec.study_id != study_id:
        raise InvalidSpec(f"{key} names study_id {spec.study_id!r}, not {study_id!r}")
    return spec


def check_inputs(s3, bucket: str, spec: study.StudySpec, runs: list[RunInput]) -> None:
    """M2's run-time manifest checks (bundles.py), once, before any task starts (R4.2)."""
    begin, end = window_to_sumo(spec.scenario.window.start, spec.scenario.window.end)
    one_per_condition: dict[str, RunInput] = {}
    for run in runs:
        one_per_condition.setdefault(run.scenario.condition, run)
    first = runs[0]
    net_key = network_prefix(first) + "manifest.json"
    net = _manifest(s3, bucket, net_key, NetworkManifest)
    if (net.region, net.version) != (spec.scenario.region, spec.scenario.network_version):
        raise InvalidSpec(f"{net_key} names {net.region}/{net.version}")
    if spec.scenario.site not in net.sites:
        raise InvalidSpec(f"site {spec.scenario.site!r} is not in network {net.region}/{net.version}: {net.sites}")
    for condition, run in sorted(one_per_condition.items()):
        w_key = world_prefix(run) + "manifest.json"
        world = _manifest(s3, bucket, w_key, WorldManifest)
        expected = {
            "world_id": run.scenario.world_id,
            "region": run.scenario.region,
            "network_version": run.scenario.network_version,
            "population_version": run.scenario.population,
            "condition": condition,
        }
        for field, want in expected.items():
            got = getattr(world, field)
            if got != want:
                raise InvalidSpec(f"{w_key}: {field} is {got!r}, condition {condition!r} needs {want!r}")
        lo, hi = world.depart_range_s
        if not (lo <= begin and end <= hi):
            raise InvalidSpec(f"{w_key}: the study window [{begin}, {end}) s is not inside the world's "
                              f"depart_range_s [{lo}, {hi}]")


def expand_study(s3, bucket: str, study_id: str) -> dict:
    spec = load_spec(s3, bucket, study_id)
    try:
        runs = study.expand(spec)  # refuses an oversized spec before building any run (R2.3)
    except InvalidInput as exc:
        raise InvalidSpec(str(exc)) from exc
    check_inputs(s3, bucket, spec, runs)
    body = study.to_jsonl(runs).encode("utf-8")
    key = variants_key(study_id)
    written = False
    if _exists(s3, bucket, key):
        if s3.get_object(Bucket=bucket, Key=key)["Body"].read() != body:
            raise InvalidSpec(f"{key} already holds another expansion: the spec changed under the same study id; "
                              "a changed spec needs a new study id (R7.2)")
    else:
        s3.put_object(Bucket=bucket, Key=key, Body=body, ContentType="application/x-ndjson")
        written = True
    result = {"variants_key": key, "runs": len(runs), "baselines": sum(1 for r in runs if r.baseline)}
    warnings, unchecked = ban_warnings(s3, bucket, spec)
    if unchecked:
        print(json.dumps({"event": "ban_warnings_unchecked", "study_id": study_id, "reason": unchecked}),
              file=sys.stdout)
    for w in warnings:
        print(json.dumps({"event": "ban_warning", "study_id": study_id, "warning": w}), file=sys.stdout)
    print(json.dumps({"event": "expanded", "study_id": study_id, "written": written, **result,
                      "ban_warnings": len(warnings)}), file=sys.stdout)
    return result


def ban_warnings(s3, bucket: str, spec: study.StudySpec) -> tuple[list[str], str | None]:
    """The DBKL lorry-ban warnings (M5b R4.1; design §7), from the fleets the CLI uploaded, and why they could not be
    checked, if so. A warning never refuses (R4.1): a study with no deliveries or outside a ban region reads nothing,
    and a missing or unreadable manifest or fleet is logged as unchecked, never raised. The runs refuse a bad library
    themselves (exit 2 or 3), and `sim study start` printed the same warnings before the upload."""
    from simkit.scenario import ban, library, transfer

    if not spec.deliveries or spec.scenario.region not in ban.BAN_REGIONS:
        return [], None
    pre = transfer.prefix(spec.study_id)
    try:
        if not _exists(s3, bucket, pre + transfer.MANIFEST):
            return [], f"no {pre}{transfer.MANIFEST}"
        manifest = json.loads(_read(s3, bucket, pre + transfer.MANIFEST).decode("utf-8"))
        fleets = {}
        for name in sorted({d.fleet for d in spec.deliveries}):
            k = f"fleets/{name}"
            if not isinstance(manifest, dict) or k not in manifest:
                return [], f"the manifest lists no {k}"
            data = _read(s3, bucket, f"{pre}{k}.yaml")
            if transfer.sha256(data) != manifest[k]:
                return [], f"{pre}{k}.yaml does not match its manifest sha256"
            raw = yaml.safe_load(data.decode("utf-8"))
            reasons = library.gate("fleets", raw, name, spec.scenario.region)
            if reasons:
                return [], f"{k} fails its gate: {'; '.join(reasons)}"
            fleets[name] = library.KINDS["fleets"].model_validate(raw)
        return [w.text() for w in ban.warnings(spec, fleets)], None
    except Exception as exc:  # noqa: BLE001 - warn-only (R4.1): an S3 or parse error must not fail the study
        return [], f"{type(exc).__name__}: {exc}"


def handle(event, context=None) -> dict:
    study_id = event.get("study_id") if isinstance(event, dict) else None
    if not isinstance(study_id, str) or not study_id:
        raise InvalidSpec(f"the input needs a study_id string: {event!r}")
    import boto3

    return expand_study(boto3.client("s3"), os.environ[BUCKET_ENV], study_id)
