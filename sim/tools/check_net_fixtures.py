"""M3 task 3: build the committed network fixtures from the synthetic OSM files, or check them.

Runs inside the image (netconvert, osmium). Each fixture goes through the build's own steps: the district's
boundary polygon, the complete-ways clip, netconvert on the pinned options, the header strip, the left-hand
assertion. The host tests then read the committed sim/tests/fixtures/net/<name>.net.xml without SUMO.

  check (task 3's verification):
    docker run --rm --network none -v "$PWD/sim/tests:/t:ro" -v "$PWD/sim/tools:/tools:ro" simkit:dev \
      python /tools/check_net_fixtures.py /t
  write (after changing make_net_fixtures.py; then commit the result):
    docker run --rm --network none -v "$PWD/sim/tests:/t" -v "$PWD/sim/tools:/tools:ro" simkit:dev \
      python /tools/check_net_fixtures.py /t --write
"""

import argparse
import sys
import tempfile
from pathlib import Path

from simkit.net import convert, osm
from simkit.net.region import load_region, match_districts


def build(osm_file: Path, region_file: Path, work: Path) -> bytes:
    loaded = load_region(region_file)
    found, geo_file = osm.boundaries(osm_file, work / "boundaries")
    matches = match_districts(loaded.region, found)
    districts = osm.polygons(geo_file, {m.relation for m in matches})
    clipped = work / "region.osm.pbf"
    osm.clip(osm_file, districts, clipped, work)
    osm_xml = work / "region.osm.gz"
    osm.to_osm_xml_gz(clipped, osm_xml)
    raw = work / "raw.net.xml"
    convert.run_netconvert(osm_xml, raw, work / "logs")
    net = work / "net.net.xml"
    convert.strip_header(raw, net)
    convert.assert_lefthand(net)
    return net.read_bytes()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("tests", help="the sim/tests folder")
    ap.add_argument("--write", action="store_true")
    args = ap.parse_args()
    tests = Path(args.tests)
    src = tests / "golden" / "net_build" / "osm"
    region = tests / "golden" / "net_build" / "regions" / "fixture.yaml"
    out = tests / "fixtures" / "net"
    failures = 0
    for osm_file in sorted(src.glob("*.osm")):
        name = osm_file.stem
        with tempfile.TemporaryDirectory() as tmp:
            data = build(osm_file, region, Path(tmp))
        target = out / f"{name}.net.xml"
        if args.write:
            out.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
            print(f"WROTE {target} ({len(data)} bytes)")
        elif not target.exists():
            print(f"FAIL {target} is not committed")
            failures += 1
        elif target.read_bytes().replace(b"\r\n", b"\n") != data:
            print(f"FAIL {target} differs from a fresh build of {osm_file.name}")
            failures += 1
        else:
            print(f"PASS {name}: committed fixture equals a fresh build ({len(data)} bytes, lefthand=\"true\")")
    print("result:", "PASS" if failures == 0 else f"FAIL ({failures})")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
