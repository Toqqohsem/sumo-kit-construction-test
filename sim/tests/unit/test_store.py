import os

import pytest

from simkit import store
from simkit.errors import InvalidInput, MissingInput, StoreWriteFailed


def test_round_trip(tmp_path):
    s = store.LocalStore(tmp_path)
    s.put_bytes("results/tripinfo/study_id=s/abc.parquet", b"data")
    assert s.exists("results/tripinfo/study_id=s/abc.parquet")
    assert s.read_bytes("results/tripinfo/study_id=s/abc.parquet") == b"data"
    src = tmp_path / "src.json"
    src.write_text("{}")
    s.put_file("runs/study_id=s/abc.json", src)
    s.download("runs/study_id=s/abc.json", tmp_path / "copy" / "x.json")
    assert (tmp_path / "copy" / "x.json").read_text() == "{}"


@pytest.mark.parametrize(
    "key", ["inputs/net/x", "studies/s/variants.jsonl", "worlds/w/routes.rou.xml.gz", "viewer-data/x", "other"]
)
def test_writes_outside_results_and_runs_refused(tmp_path, key):
    s = store.LocalStore(tmp_path)
    with pytest.raises(StoreWriteFailed):
        s.put_bytes(key, b"x")
    assert not (tmp_path / key).exists()


@pytest.mark.parametrize("key", ["../escape", "/abs/key", "results/../inputs/x", "", "results/dir/", "a\\b"])
def test_bad_keys_refused(tmp_path, key):
    with pytest.raises((InvalidInput, StoreWriteFailed)):
        store.LocalStore(tmp_path).put_bytes(key, b"x")


def test_missing_key(tmp_path):
    with pytest.raises(MissingInput):
        store.LocalStore(tmp_path).read_bytes("inputs/none")


def test_atomic_write_leaves_no_temp_on_failure(tmp_path):
    s = store.LocalStore(tmp_path)

    def boom(_f):
        raise RuntimeError("disk on fire")

    with pytest.raises(RuntimeError):
        s._atomic_write("runs/study_id=s/x.json", boom)
    folder = tmp_path / "runs" / "study_id=s"
    assert not any(p.name.endswith(".tmp") for p in folder.iterdir())


def test_overwrite_replaces(tmp_path):
    s = store.LocalStore(tmp_path)
    s.put_bytes("runs/study_id=s/x.json", b"one")
    s.put_bytes("runs/study_id=s/x.json", b"two")
    assert s.read_bytes("runs/study_id=s/x.json") == b"two"


@pytest.mark.parametrize("uri", ["s3://bucket/prefix", "gs://b", "http://x", "/plain/path"])
def test_only_file_scheme(uri):
    with pytest.raises(InvalidInput):
        store.open_store(uri)


def test_open_file_store(tmp_path):
    s = store.open_store(tmp_path.as_uri())
    assert isinstance(s, store.LocalStore)
    with pytest.raises(MissingInput):
        store.open_store((tmp_path / "missing").as_uri())
    assert os.path.samefile(s.root, tmp_path)
