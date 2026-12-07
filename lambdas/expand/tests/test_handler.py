"""Expand Lambda (M4 design §5.1, §12; R4) against an in-memory S3 that answers 403 for a missing key,
as S3 does under the role's prefix-conditioned ListBucket. Recorded specs and M2's golden manifests."""

import io
import json
from pathlib import Path

import pytest
import yaml
from botocore.exceptions import ClientError

from simkit import study
from simkit.errors import MissingInput
from sumo_expand import handler

GOLDEN = Path(__file__).resolve().parents[3] / "sim" / "tests" / "golden"
BUCKET = "bucket"


class FakeS3:
    """list_objects_v2, get_object and put_object over a dict. A missing key on get_object answers 403."""

    def __init__(self, objects: dict[str, bytes]):
        self.objects = dict(objects)
        self.puts: list[str] = []
        self.gets: list[str] = []

    def list_objects_v2(self, Bucket, Prefix, MaxKeys=1000):
        assert Bucket == BUCKET
        keys = sorted(k for k in self.objects if k.startswith(Prefix))[:MaxKeys]
        return {"Contents": [{"Key": k} for k in keys], "KeyCount": len(keys)}

    def get_object(self, Bucket, Key):
        assert Bucket == BUCKET
        self.gets.append(Key)
        if Key not in self.objects:
            raise ClientError({"Error": {"Code": "AccessDenied", "Message": "Access Denied"},
                               "ResponseMetadata": {"HTTPStatusCode": 403}}, "GetObject")
        return {"Body": io.BytesIO(self.objects[Key])}

    def put_object(self, Bucket, Key, Body, **kwargs):
        assert Bucket == BUCKET
        self.objects[Key] = Body
        self.puts.append(Key)
        return {}


def spec(**changes) -> dict:
    data = {
        "study_id": "golden-m4",
        "scenario": {"region": "golden", "network_version": "v1", "population": "golden-synthetic",
                     "site": "golden", "window": {"start": "22:00", "end": "22:15"},
                     "worlds": {"dry": "golden-w1"}},
        "conditions": ["dry"],
        "seeds": 3,
    }
    data.update(changes)
    return data


def bucket(spec_data: dict | None = None, *, world: dict | None = None, net: dict | None = None,
           drop: tuple[str, ...] = ()) -> FakeS3:
    net_manifest = json.loads((GOLDEN / "net" / "manifest.json").read_text(encoding="utf-8"))
    world_manifest = json.loads((GOLDEN / "worlds" / "w1" / "manifest.json").read_text(encoding="utf-8"))
    net_manifest.update(net or {})
    world_manifest.update(world or {})
    objects = {
        "studies/golden-m4/spec.yaml": yaml.safe_dump(spec_data or spec()).encode(),
        "inputs/net/golden/v1/manifest.json": json.dumps(net_manifest).encode(),
        "worlds/golden-w1/manifest.json": json.dumps(world_manifest).encode(),
    }
    for key in drop:
        objects.pop(key)
    return FakeS3(objects)


def run(s3: FakeS3, study_id: str = "golden-m4") -> dict:
    return handler.expand_study(s3, BUCKET, study_id)


def test_valid_spec_writes_variants_and_returns_its_key_and_counts():
    s3 = bucket()
    out = run(s3)
    assert out == {"variants_key": "studies/golden-m4/variants.jsonl", "runs": 3, "baselines": 3}
    expected = study.to_jsonl(study.expand(study.StudySpec.model_validate(spec()))).encode()
    assert s3.objects["studies/golden-m4/variants.jsonl"] == expected
    assert s3.puts == ["studies/golden-m4/variants.jsonl"]


def test_the_same_spec_again_writes_nothing():
    s3 = bucket()
    run(s3)
    run(s3)  # a Lambda retry or a redrive
    assert s3.puts == ["studies/golden-m4/variants.jsonl"]


def test_a_changed_spec_under_the_same_id_fails_r7_2():
    s3 = bucket()
    run(s3)
    s3.objects["studies/golden-m4/spec.yaml"] = yaml.safe_dump(spec(seeds=4)).encode()
    with pytest.raises(handler.InvalidSpec, match="R7.2"):
        run(s3)


def test_invalid_field_names_the_field():
    with pytest.raises(handler.InvalidSpec, match="seeds"):
        run(bucket(spec(seeds="three")))


def test_over_the_cap_is_refused_naming_the_count():
    with pytest.raises(handler.InvalidSpec, match="6000 runs"):
        run(bucket(spec(seeds=6000)))


def test_spec_study_id_must_match_the_input():
    with pytest.raises(handler.InvalidSpec, match="names study_id"):
        run(bucket(spec(study_id="other")))


def test_missing_spec_is_missing_input_naming_the_key():
    with pytest.raises(MissingInput, match="studies/golden-m4/spec.yaml"):
        run(bucket(drop=("studies/golden-m4/spec.yaml",)))


@pytest.mark.parametrize("key", ["inputs/net/golden/v1/manifest.json", "worlds/golden-w1/manifest.json"])
def test_missing_manifest_raises_missing_input_naming_the_key(key):
    s3 = bucket(drop=(key,))
    with pytest.raises(MissingInput, match=key):
        run(s3)
    assert key not in s3.gets  # listed first, so the 403 is never met
    assert s3.puts == []


def test_a_condition_without_a_world_manifest_is_missing_input():
    data = spec(conditions=["dry", "storm"])
    data["scenario"]["worlds"]["storm"] = "golden-storm"
    with pytest.raises(MissingInput, match="worlds/golden-storm/manifest.json"):
        run(bucket(data))


@pytest.mark.parametrize("world, match", [
    ({"world_id": "golden-w2"}, "world_id"),
    ({"condition": "storm"}, "condition"),
    ({"population_version": "other"}, "population_version"),
    ({"network_version": "v2"}, "network_version"),
    ({"depart_range_s": [79500.0, 80100.0]}, "depart_range_s"),
    ({"depart_range_s": [79200.0, 79800.0]}, "depart_range_s"),
])
def test_a_world_that_does_not_fit_the_runs_is_refused(world, match):
    s3 = bucket(world=world)
    with pytest.raises(handler.InvalidSpec, match=match):
        run(s3)
    assert s3.puts == []


def _other_site() -> dict:
    hashes = json.loads((GOLDEN / "net" / "manifest.json").read_text(encoding="utf-8"))["sha256"]
    return {"sites": ["other"], "sha256": {**hashes, "sites/other/gates.json": "0" * 64}}


@pytest.mark.parametrize("net, match", [(_other_site(), "not in network"), ({"version": "v9"}, "names golden/v9")])
def test_a_network_that_does_not_fit_is_refused(net, match):
    with pytest.raises(handler.InvalidSpec, match=match):
        run(bucket(net=net))


def test_handle_refuses_an_input_without_a_study_id():
    with pytest.raises(handler.InvalidSpec, match="study_id"):
        handler.handle({"variants_key": "x"})


# ---------------------------------------------------------------- M5b: the lorry-ban warning (M5b R4.1, R4.2)


def _ban_bucket(gvw) -> FakeS3:
    from simkit.scenario import transfer

    n = {"value": 1.0, "source": "assumption"}
    fleet = yaml.safe_dump({"id": "mixer-v0", "approval": {"by": "Ahmad", "date": "2026-12-07"}, "vclass": "truck",
                            "length_m": n, "width_m": n, "accel": n, "decel": n, "mass_kg": "unknown",
                            "gvw_kg": gvw}).encode()
    s3 = FakeS3({"studies/kv-1/libraries/fleets/mixer-v0.yaml": fleet,
                 "studies/kv-1/libraries/manifest.json": transfer.manifest_bytes({"fleets/mixer-v0": fleet})})
    return s3


def _kv_spec(first="07:00") -> study.StudySpec:
    return study.StudySpec.model_validate({
        "study_id": "kv-1",
        "scenario": {"region": "klang-valley", "network_version": "v1", "population": "p", "site": "s",
                     "window": {"start": "06:00", "end": "09:00"}, "worlds": {"dry": "w"}},
        "conditions": ["dry"], "seeds": 1,
        "deliveries": [{"fleet": "mixer-v0", "count": 2, "origin": "yard", "gate": "north",
                        "first_departure": first, "headway_min": 10}]})


def test_ban_warnings_from_the_uploaded_fleet():
    out, unchecked = handler.ban_warnings(_ban_bucket({"value": 25000, "source": "assumption"}), BUCKET, _kv_spec())
    assert unchecked is None and len(out) == 1 and "07:00, 07:10" in out[0] and "not checked (OQ-8)" in out[0]
    assert handler.ban_warnings(_ban_bucket({"value": 7000, "source": "assumption"}), BUCKET, _kv_spec()) == ([], None)
    assert "may be over 7.5 t" in handler.ban_warnings(_ban_bucket("unknown"), BUCKET, _kv_spec())[0][0]


def test_ban_warnings_read_nothing_without_deliveries():
    s3 = FakeS3({})
    assert handler.ban_warnings(s3, BUCKET, study.StudySpec.model_validate(spec())) == ([], None)
    assert s3.gets == [] and not s3.puts  # an M4 golden study reads no library


def test_ban_warnings_read_nothing_outside_a_ban_region():
    """golden-m5b's case: deliveries of a fleet over 7.5 t, in region golden, which has no ban."""
    s3 = _ban_bucket({"value": 25000, "source": "assumption"})
    golden = _kv_spec().model_copy(update={"scenario": _kv_spec().scenario.model_copy(update={"region": "golden"})})
    assert handler.ban_warnings(s3, BUCKET, golden) == ([], None)
    assert s3.gets == []


def _broken(case: str) -> FakeS3:
    s3 = _ban_bucket({"value": 25000, "source": "assumption"})
    pre = "studies/kv-1/libraries/"
    if case == "no manifest":
        s3.objects.pop(pre + "manifest.json")
    elif case == "manifest not JSON":
        s3.objects[pre + "manifest.json"] = b"{not json"
    elif case == "fleet not listed":
        s3.objects[pre + "manifest.json"] = b"{}"
    elif case == "fleet object gone":
        s3.objects.pop(pre + "fleets/mixer-v0.yaml")
    elif case == "fleet bytes changed":
        s3.objects[pre + "fleets/mixer-v0.yaml"] += b"# edited"
    elif case == "fleet fails its gate":
        from simkit.scenario import transfer

        bad = s3.objects[pre + "fleets/mixer-v0.yaml"].replace(b"Ahmad", b"''")
        s3.objects[pre + "fleets/mixer-v0.yaml"] = bad
        s3.objects[pre + "manifest.json"] = transfer.manifest_bytes({"fleets/mixer-v0": bad})
    return s3


@pytest.mark.parametrize(("case", "reason"), [
    ("no manifest", "no studies/kv-1/libraries/manifest.json"),
    ("manifest not JSON", "JSONDecodeError"),
    ("fleet not listed", "the manifest lists no fleets/mixer-v0"),
    ("fleet object gone", "MissingInput"),
    ("fleet bytes changed", "does not match its manifest sha256"),
    ("fleet fails its gate", "fails its gate"),
])
def test_ban_warnings_never_refuse(case, reason):
    """Review: R4.1 says the warning never refuses the study, whatever is wrong with the uploaded files."""
    warnings, unchecked = handler.ban_warnings(_broken(case), BUCKET, _kv_spec())
    assert warnings == [] and reason in unchecked


def _kv_bucket(spec_data: dict, *, broken: str | None = None) -> FakeS3:
    s3 = _broken(broken) if broken else _ban_bucket({"value": 25000, "source": "assumption"})
    net = json.loads((GOLDEN / "net" / "manifest.json").read_text(encoding="utf-8"))
    net.update(region="klang-valley", sites=["s"])
    net["sha256"]["sites/s/gates.json"] = net["sha256"].pop("sites/golden/gates.json")
    world = json.loads((GOLDEN / "worlds" / "w1" / "manifest.json").read_text(encoding="utf-8"))
    world.update(world_id="w", region="klang-valley", population_version="p", depart_range_s=[0.0, 86400.0])
    s3.objects.update({"studies/kv-1/spec.yaml": yaml.safe_dump(spec_data).encode(),
                       "inputs/net/klang-valley/v1/manifest.json": json.dumps(net).encode(),
                       "worlds/w/manifest.json": json.dumps(world).encode()})
    return s3


def _kv_data() -> dict:
    data = _kv_spec().model_dump(mode="json", exclude_defaults=True)
    data["deliveries"][0]["first_departure"] = ["07:00", "17:00"]  # two plans, each inside a ban window
    return data


def test_the_expanded_line_counts_ban_warnings_one_line_each(capsys):
    result = handler.expand_study(_kv_bucket(_kv_data()), BUCKET, "kv-1")
    lines = [json.loads(x) for x in capsys.readouterr().out.splitlines()]
    warned = [x for x in lines if x["event"] == "ban_warning"]
    expanded = [x for x in lines if x["event"] == "expanded"][-1]
    assert len(warned) == expanded["ban_warnings"] == 2
    assert {"07:00" in w["warning"] for w in warned} == {True, False}  # one per plan
    assert result == {"variants_key": "studies/kv-1/variants.jsonl", "runs": 3, "baselines": 1}  # unchanged shape
    run(bucket())
    line = json.loads([x for x in capsys.readouterr().out.splitlines() if '"expanded"' in x][-1])
    assert line["ban_warnings"] == 0


def test_a_broken_library_upload_still_expands(capsys):
    """Review B1: the execution must not fail on the warn-only path; the runs refuse the library themselves."""
    result = handler.expand_study(_kv_bucket(_kv_data(), broken="fleet object gone"), BUCKET, "kv-1")
    assert result["runs"] == 3
    lines = [json.loads(x) for x in capsys.readouterr().out.splitlines()]
    assert [x["event"] for x in lines] == ["ban_warnings_unchecked", "expanded"]
    assert "MissingInput" in lines[0]["reason"] and lines[1]["ban_warnings"] == 0
