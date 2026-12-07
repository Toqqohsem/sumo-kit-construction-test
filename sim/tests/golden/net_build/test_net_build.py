"""M3 golden tests: the whole network build on the synthetic OSM fixtures, inside the image (R9.2, R9.3).

Each broken fixture is clean plus one defect and must fail exactly its own check (exit 8, no bundle). Runs with
`pytest -m golden` in the simkit image (netconvert, osmium, SUMO); imports on the CI host without them.
Selections used by M3's tasks: `-k testrun` (task 6), `-k "net_build and not review"` (task 8), `-k review`
(task 11).
"""

import gzip
import hashlib
import json
import subprocess
from pathlib import Path

import pytest
import yaml

pytestmark = pytest.mark.golden

HERE = Path(__file__).resolve().parent
OSM = HERE / "osm"
REGION = HERE / "regions" / "fixture.yaml"
SITE = HERE / "sites" / "fixture-site.yaml"
NET_FIXTURES = HERE.parents[1] / "fixtures" / "net"


def simkit(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["simkit", *args], capture_output=True, text=True, timeout=1800)


def pinned_region(osm_file: Path, tmp: Path) -> Path:
    """The fixture region file, filled by check-region --write, as M3 task 9 does for a real extract."""
    out = tmp / "pinned" / f"{osm_file.stem}.region.yaml"  # a folder that does not exist yet
    r = simkit("net", "check-region", "--region", str(REGION), "--extract", str(osm_file),
               "--url", f"https://example.invalid/{osm_file.name}", "--write", str(out))
    assert r.returncode == 0, r.stderr
    return out


def build(osm_file: Path, tmp: Path, version: str = "v1", store: Path | None = None,
          region: Path | None = None) -> tuple[subprocess.CompletedProcess, Path]:
    store = store or tmp / "store"
    region = region or pinned_region(osm_file, tmp)
    r = simkit("net", "build", "--region", str(region), "--extract", str(osm_file), "--version", version,
               "--out", str(store), "--site", str(SITE), "--work", str(tmp / f"work-{osm_file.stem}-{version}"))
    return r, store / "inputs" / "net" / "fixture" / version


@pytest.fixture(scope="module")
def clean(tmp_path_factory):
    tmp = tmp_path_factory.mktemp("clean")
    r, bundle = build(OSM / "clean.osm", tmp)
    assert r.returncode == 0, r.stderr
    return tmp, bundle


# ---------------------------------------------------------------- the test run alone (task 6)


@pytest.mark.parametrize(("fixture", "teleports"), [("clean", 0), ("stuck", 1)])
def test_testrun_on_the_committed_fixtures(tmp_path, fixture, teleports):
    from simkit.net.checks import testrun

    r = testrun.check(NET_FIXTURES / f"{fixture}.net.xml", tmp_path, 10, 3600, 3600, 42)
    assert r.measured["inserted"] > 0
    if teleports == 0:
        assert r.passed and r.measured["teleports"] == 0, r.measured
    else:
        assert not r.passed and r.measured["teleports"] >= teleports, r.measured
    assert set(r.host_metrics) == {"randomTrips", "duarouter", "sumo"}
    assert "peak_rss_mib" not in json.dumps(r.as_dict()), "timings stay out of checks.json (R3.5)"


# ---------------------------------------------------------------- the whole build (task 8)


def test_check_region_fills_the_district_and_the_pin(tmp_path):
    region = yaml.safe_load(pinned_region(OSM / "clean.osm", tmp_path).read_text(encoding="utf-8"))
    d = region["districts"][0]
    assert (d["osm_relation"], d["osm_name"], d["admin_level"]) == (90001, "Fixture District", "6")
    assert len(region["extract"]["sha256"]) == 64 and region["extract"]["osm_timestamp"]


def test_clean_passes_every_check_and_writes_a_bundle(clean):
    _, bundle = clean
    checks = json.loads((bundle / "checks.json").read_text(encoding="utf-8"))
    assert checks["all_passed"], checks
    assert [c["name"] for c in checks["checks"]] == ["islands", "connections", "dead_ends", "test_run", "geo"]
    manifest = json.loads((bundle / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["sites"] == ["fixture-site"] and manifest["geo_referenced"] is True
    build_json = json.loads((bundle / "build.json").read_text(encoding="utf-8"))
    assert build_json["netconvert_version"] == "1.28.0" and build_json["netconvert"]["peak_rss_mib"] > 0
    typemap = build_json["typemap"]
    assert typemap["path"].endswith("osmNetconvert.typ.xml") and len(typemap["sha256"]) == 64
    assert set(build_json["checks"]["test_run"]) == {"randomTrips", "duarouter", "sumo"}
    assert build_json["network"]["signal_programs"] >= 1
    assert build_json["source_extract"]["sha256"] == hashlib.sha256(
        (bundle / "source" / "region.osm.pbf").read_bytes()).hexdigest()
    region = json.loads((bundle / "region.geojson").read_text(encoding="utf-8"))
    assert [f["properties"]["osm_relation"] for f in region["features"]] == [90001]


def test_the_network_is_left_hand(clean):
    _, bundle = clean
    head = gzip.decompress((bundle / "net.net.xml.gz").read_bytes())[:4096]
    assert b'lefthand="true"' in head
    assert b"<!--" not in head.split(b"<net ")[0], "the generated header comment is removed (R3.5)"


def test_the_site_resolves_to_a_kerb_lane_sequence(clean):
    _, bundle = clean
    gates = json.loads((bundle / "sites" / "fixture-site" / "gates.json").read_text(encoding="utf-8"))
    assert [g["id"] for g in gates] == ["west.a1"]
    assert len(gates[0]["lanes"]) == 2 and all(x.endswith("_0") for x in gates[0]["lanes"])


def test_a_second_build_is_byte_identical(clean, tmp_path):
    _, first = clean
    r, second = build(OSM / "clean.osm", tmp_path)
    assert r.returncode == 0, r.stderr
    for rel in ("net.net.xml.gz", "sites/fixture-site/gates.json", "checks.json", "region.geojson"):
        assert (first / rel).read_bytes() == (second / rel).read_bytes(), rel  # R3.5, R9.3


def test_an_existing_version_is_refused(clean):
    tmp, bundle = clean
    before = (bundle / "manifest.json").read_bytes()
    r, _ = build(OSM / "clean.osm", tmp, store=bundle.parents[3])
    assert r.returncode == 2 and "never overwritten" in r.stderr
    assert (bundle / "manifest.json").read_bytes() == before


@pytest.mark.parametrize(("fixture", "check"), [("island", "islands"), ("dead_end", "dead_ends"),
                                                 ("no_connection", "connections"), ("stuck", "test_run")])
def test_each_broken_fixture_fails_exactly_its_check(tmp_path, fixture, check):
    r, bundle = build(OSM / f"{fixture}.osm", tmp_path)
    assert r.returncode == 8, r.stderr
    assert not bundle.exists(), "no bundle when a check fails (R4.8)"
    work = tmp_path / f"work-{fixture}-v1"
    checks = json.loads((work / "checks.json").read_text(encoding="utf-8"))
    assert [c["name"] for c in checks["checks"] if not c["passed"]] == [check]
    build_json = json.loads((work / "build.json").read_text(encoding="utf-8"))
    assert build_json["netconvert"]["wall_time_s"] > 0 and build_json["source_extract"]["sha256"]  # R10.1


def test_a_wrong_extract_hash_stops_the_build(tmp_path):
    region = yaml.safe_load(pinned_region(OSM / "clean.osm", tmp_path).read_text(encoding="utf-8"))
    region["extract"]["sha256"] = "0" * 64
    path = tmp_path / "wrong.yaml"
    path.write_text(yaml.safe_dump(region), encoding="utf-8")
    r, bundle = build(OSM / "clean.osm", tmp_path, region=path)
    assert r.returncode == 2 and "R2.2" in r.stderr and not bundle.exists()


def test_a_region_file_without_a_pin_stops_the_build(tmp_path):
    r, bundle = build(OSM / "clean.osm", tmp_path, region=REGION)
    assert r.returncode == 2 and "pins no extract" in r.stderr and not bundle.exists()


def test_several_matching_relations_stop_the_lookup_and_list_them(tmp_path):
    twin = ('  <relation id="90002" version="1" timestamp="2026-12-01T00:00:00Z">\n'
            '    <member type="way" ref="9001" role="outer"/>\n'
            '    <tag k="admin_level" v="8"/>\n    <tag k="boundary" v="administrative"/>\n'
            '    <tag k="name" v="Fixture District"/>\n    <tag k="type" v="boundary"/>\n  </relation>\n')
    osm_file = tmp_path / "twin.osm"
    osm_file.write_text((OSM / "clean.osm").read_text(encoding="utf-8").replace("</osm>", twin + "</osm>"),
                        encoding="utf-8")
    r = simkit("net", "check-region", "--region", str(REGION), "--extract", str(osm_file))
    assert r.returncode == 2 and "2 relations match" in r.stderr
    assert "r90001" in r.stderr and "r90002 'Fixture District' admin_level=8" in r.stderr


def test_an_unknown_district_stops_the_lookup(tmp_path):
    region = yaml.safe_load(REGION.read_text(encoding="utf-8"))
    region["districts"] = [{"name": "Nowhere District"}]
    path = tmp_path / "region.yaml"
    path.write_text(yaml.safe_dump(region), encoding="utf-8")
    r = simkit("net", "check-region", "--region", str(path), "--extract", str(OSM / "clean.osm"))
    assert r.returncode == 2 and "Nowhere District: no boundary=administrative relation named" in r.stderr


# ---------------------------------------------------------------- the review pack (task 11)


def test_a_review_pack_is_produced(clean, tmp_path):
    _, bundle = clean
    out = tmp_path / "review"
    r = simkit("net", "review-pack", "--bundle", str(bundle), "--site", "fixture-site", "--radius-m", "150",
               "--out", str(out))
    assert r.returncode == 0, r.stderr
    assert sorted(p.name for p in out.iterdir()) == ["checklist.md", "review.net.xml"]  # never a review record
    review_net = out / "review.net.xml"
    assert b'lefthand="true"' in review_net.read_bytes()[:8192]
    reload = subprocess.run(["netconvert", "-s", str(review_net), "-o", str(tmp_path / "reloaded.net.xml")],
                            capture_output=True, text=True, timeout=600)
    assert reload.returncode == 0, reload.stderr
    checklist = (out / "checklist.md").read_text(encoding="utf-8")
    manifest_sha = hashlib.sha256((bundle / "manifest.json").read_bytes()).hexdigest()
    assert manifest_sha in checklist
    from simkit.net.review import CHECKLIST_ITEMS

    for item in CHECKLIST_ITEMS:  # every item of design §8, unticked
        assert f"- [ ] {item}" in checklist, item
    assert "- [x]" not in checklist
