"""`simkit net fetch` on local files (M3 design §1; R2.1). No network: file:// URLs only."""

import hashlib
import json

import pytest

from simkit.errors import InvalidInput, MissingInput
from simkit.net import osm


def test_fetch_writes_the_file_and_its_record(tmp_path):
    src = tmp_path / "src" / "region-latest.osm.pbf"
    src.parent.mkdir()
    src.write_bytes(b"pretend pbf bytes")
    out = tmp_path / "osm"
    f = osm.fetch(src.as_uri(), out)
    assert f.path == out / "region-latest.osm.pbf" and f.path.read_bytes() == b"pretend pbf bytes"
    assert f.sha256 == hashlib.sha256(b"pretend pbf bytes").hexdigest() and f.size_bytes == 17
    record = json.loads((out / "region-latest.osm.pbf.fetch.json").read_text(encoding="utf-8"))
    assert record["sha256"] == f.sha256 and record["url"] == src.as_uri()
    assert not list(out.glob("*.part"))


def test_fetch_never_replaces_an_extract(tmp_path):
    src = tmp_path / "x.osm.pbf"
    src.write_bytes(b"first")
    out = tmp_path / "osm"
    osm.fetch(src.as_uri(), out)
    src.write_bytes(b"second")
    with pytest.raises(InvalidInput, match="exists"):
        osm.fetch(src.as_uri(), out)
    assert (out / "x.osm.pbf").read_bytes() == b"first"


@pytest.mark.parametrize("url", ["http://example.invalid/x.osm.pbf", "https://example.invalid/x.osm"])
def test_fetch_refuses_other_schemes_and_names(tmp_path, url):
    with pytest.raises(InvalidInput):
        osm.fetch(url, tmp_path)


def test_a_failed_download_leaves_no_part_file(tmp_path):
    missing = tmp_path / "gone.osm.pbf"
    with pytest.raises(MissingInput):
        osm.fetch(missing.as_uri(), tmp_path / "osm")
    assert not list((tmp_path / "osm").glob("*"))
