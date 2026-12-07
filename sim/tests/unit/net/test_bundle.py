"""Bundle writing (M3 R5.1-R5.4; design §7; task 8). Host-only: no netconvert, a stand-in network file."""

import gzip
import hashlib
import json

import pytest

from simkit.errors import InvalidInput
from simkit.models import GateApproach, NetworkManifest
from simkit.net import bundle, osm


def inputs(tmp_path, version="v1", geo=True):
    net = tmp_path / "net.net.xml"
    net.write_text('<?xml version="1.0" encoding="UTF-8"?>\n<net lefthand="true"/>\n', encoding="utf-8")
    src = tmp_path / "region.osm.pbf"
    src.write_bytes(b"clipped extract")
    gates = {"site01": [GateApproach(id="west.a1", gate="west", lanes=["a_0", "b_0"], pos=10.0, end_pos=90.0)]}
    return bundle.BundleInputs(
        region="fixture", version=version, net_plain=net, netconvert_version="1.28.0", geo_referenced=geo,
        gates=gates, build={"region": "fixture"}, checks={"all_passed": True},
        region_geojson={"type": "FeatureCollection", "features": []}, source_extract=src,
    )


def test_bundle_layout_and_manifest(tmp_path):
    out = bundle.write_bundle(tmp_path / "store", inputs(tmp_path))
    assert out == tmp_path / "store" / "inputs" / "net" / "fixture" / "v1"
    manifest = NetworkManifest.model_validate_json((out / "manifest.json").read_bytes())  # M2's model
    assert manifest.sites == ["site01"] and manifest.geo_referenced and manifest.net_file == "net.net.xml.gz"
    assert set(manifest.sha256) == {"net.net.xml.gz", "sites/site01/gates.json", "region.geojson", "build.json",
                                    "checks.json", "ATTRIBUTION.txt"}
    assert "source/region.osm.pbf" not in manifest.sha256  # every run would download it (R5.1)
    for rel, digest in manifest.sha256.items():
        assert hashlib.sha256((out / rel).read_bytes()).hexdigest() == digest
    build = json.loads((out / "build.json").read_text(encoding="utf-8"))
    assert build["source_extract"]["sha256"] == osm.sha256_file(out / "source" / "region.osm.pbf")
    gates = json.loads((out / "sites" / "site01" / "gates.json").read_text(encoding="utf-8"))
    assert [GateApproach.model_validate(g) for g in gates][0].lanes == ["a_0", "b_0"]
    assert "OpenStreetMap" in (out / "ATTRIBUTION.txt").read_text(encoding="utf-8")
    assert gzip.decompress((out / "net.net.xml.gz").read_bytes()).startswith(b"<?xml")


def test_the_gzipped_network_is_byte_identical_across_writes(tmp_path):
    a = bundle.write_bundle(tmp_path / "s1", inputs(tmp_path))
    b = bundle.write_bundle(tmp_path / "s2", inputs(tmp_path))
    assert (a / "net.net.xml.gz").read_bytes() == (b / "net.net.xml.gz").read_bytes()  # R3.5
    assert (a / "net.net.xml.gz").read_bytes()[4:8] == b"\0\0\0\0"  # gzip mtime 0


def test_an_existing_version_is_refused_and_untouched(tmp_path):
    store = tmp_path / "store"
    out = bundle.write_bundle(store, inputs(tmp_path))
    before = (out / "manifest.json").read_bytes()
    with pytest.raises(InvalidInput, match="never overwritten"):
        bundle.write_bundle(store, inputs(tmp_path))
    assert (out / "manifest.json").read_bytes() == before
    assert not list(out.parent.glob(".v1.partial-*"))


@pytest.mark.parametrize("version", ["1", "v0", "v01", "V1", "v1a"])
def test_versions_are_v1_v2(tmp_path, version):
    with pytest.raises(InvalidInput, match="v1, v2"):
        bundle.write_bundle(tmp_path / "store", inputs(tmp_path, version=version))


def test_no_bundle_without_geo_referencing(tmp_path):
    with pytest.raises(InvalidInput, match="R5.2"):
        bundle.write_bundle(tmp_path / "store", inputs(tmp_path, geo=False))


def test_a_failed_write_leaves_no_partial_folder(tmp_path):
    b = inputs(tmp_path)
    b.source_extract.unlink()
    with pytest.raises(Exception):  # noqa: B017 - the copy's own error, whatever its class
        bundle.write_bundle(tmp_path / "store", b)
    parent = tmp_path / "store" / "inputs" / "net" / "fixture"
    assert not (parent / "v1").exists() and not list(parent.glob(".v1.partial-*"))
