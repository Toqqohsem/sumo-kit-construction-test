"""upload_network.sh against a stub `aws` first on PATH (M3 R8.3; design §9, §12; task 12).

The stub records its arguments and answers from the test's scenario; nothing reaches AWS. The environment is
sealed as well: every AWS_* variable removed, the AWS config and credentials files pointed at an empty file,
HOME a temporary folder, and `command -v aws` asserted to be the stub.
Host-only, POSIX: run it in CI's Ubuntu job or with `bash sim/tools/host_checks.sh <this file>`.
"""

import hashlib
import json
import os
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[4]
SCRIPT = ROOT / "sim" / "tools" / "upload_network.sh"
PREFIX = "inputs/net/fixture/v1"

pytestmark = pytest.mark.skipif(
    not SCRIPT.exists() or shutil.which("bash") is None or os.name == "nt",
    reason="needs the repository's sim/tools and a POSIX bash",
)

STUB = r"""#!/usr/bin/env bash
printf '%s\n' "$*" >> "$STUB_LOG"
case "$1 $2" in
  "cloudformation describe-stacks") echo "sumo-sim-123456789012-ap-southeast-5"; exit 0 ;;
  "s3api head-object")
    key=""; prev=""
    for a in "$@"; do [ "$prev" = "--key" ] && key="$a"; prev="$a"; done
    case "$key" in
      */manifest.json) mode="$STUB_MANIFEST_HEAD" ;;
      *) mode="$STUB_DATA_HEAD" ;;
    esac
    case "$mode" in
      exists) echo '"0123"'; exit 0 ;;
      same) printf '"%s"\n' "$(md5sum "$STUB_STORE/$key" | cut -d' ' -f1)"; exit 0 ;;
      other) echo '"ffffffffffffffffffffffffffffffff"'; exit 0 ;;
      403) echo "An error occurred (403) when calling the HeadObject operation: Forbidden" >&2; exit 254 ;;
      *) echo "An error occurred (404) when calling the HeadObject operation: Not Found" >&2; exit 254 ;;
    esac ;;
  "s3api put-object") exit 0 ;;
esac
echo "stub aws: unexpected call: $*" >&2
exit 99
"""

HASHED = ["net.net.xml.gz", "sites/s1/gates.json", "region.geojson", "build.json", "checks.json", "ATTRIBUTION.txt"]


def _sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


@pytest.fixture
def store(tmp_path):
    root = tmp_path / "store"
    d = root / PREFIX
    (d / "sites" / "s1").mkdir(parents=True)
    (d / "source").mkdir()
    (d / "net.net.xml.gz").write_bytes(b"net bytes")
    (d / "sites" / "s1" / "gates.json").write_text("[]\n", encoding="utf-8")
    (d / "region.geojson").write_text('{"type":"FeatureCollection","features":[]}\n', encoding="utf-8")
    (d / "checks.json").write_text("{}\n", encoding="utf-8")
    (d / "ATTRIBUTION.txt").write_text("OSM\n", encoding="utf-8")
    (d / "source" / "region.osm.pbf").write_bytes(b"pbf")
    build = {"region": "fixture", "source_extract": {"file": "source/region.osm.pbf",
                                                     "sha256": _sha(d / "source" / "region.osm.pbf")}}
    (d / "build.json").write_text(json.dumps(build, indent=2) + "\n", encoding="utf-8")
    manifest = {"region": "fixture", "version": "v1", "net_file": "net.net.xml.gz", "netconvert_version": "1.28.0",
                "geo_referenced": True, "sites": ["s1"], "sha256": {r: _sha(d / r) for r in HASHED}}
    (d / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return root, d


def run(tmp_path, store_root, net_sha, manifest_head="404", data_head="404"):
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir(exist_ok=True)
    stub = bin_dir / "aws"
    stub.write_text(STUB, encoding="utf-8", newline="\n")
    stub.chmod(0o755)
    log = tmp_path / "aws.log"
    log.write_text("", encoding="utf-8")
    empty = tmp_path / "empty"
    empty.write_text("", encoding="utf-8")
    env = {k: v for k, v in os.environ.items() if not k.startswith("AWS_")}
    env.update(PATH=f"{bin_dir}{os.pathsep}{os.environ['PATH']}", STUB_LOG=str(log), STUB_MANIFEST_HEAD=manifest_head,
               STUB_DATA_HEAD=data_head, STUB_STORE=str(store_root), AWS_CONFIG_FILE=str(empty),
               AWS_SHARED_CREDENTIALS_FILE=str(empty), AWS_EC2_METADATA_DISABLED="true", HOME=str(tmp_path))
    which = subprocess.run(["bash", "-c", "command -v aws"], capture_output=True, text=True, env=env)
    assert which.stdout.strip() == str(stub), f"aws resolves to {which.stdout.strip()!r}, not the stub"
    out = subprocess.run(["bash", str(SCRIPT), "dev", str(store_root), "fixture", "v1", net_sha],
                         capture_output=True, text=True, env=env, timeout=60)
    calls = [ln for ln in log.read_text(encoding="utf-8").splitlines() if ln]
    return out, calls


def puts(calls):
    return [c.split("--key ")[1].split()[0] for c in calls if c.startswith("s3api put-object")]


def test_uploads_every_file_with_the_manifest_last(tmp_path, store):
    root, d = store
    out, calls = run(tmp_path, root, _sha(d / "net.net.xml.gz"))
    assert out.returncode == 0, out.stderr
    keys = puts(calls)
    assert keys[-1] == f"{PREFIX}/manifest.json"
    assert sorted(keys[:-1]) == sorted(f"{PREFIX}/{r}" for r in [*HASHED, "source/region.osm.pbf"])
    assert all("--if-none-match *" in c for c in calls if c.startswith("s3api put-object"))


def test_a_rerun_skips_keys_that_hold_the_same_bytes(tmp_path, store):
    root, d = store
    out, calls = run(tmp_path, root, _sha(d / "net.net.xml.gz"), data_head="same")
    assert out.returncode == 0, out.stderr
    assert puts(calls) == [f"{PREFIX}/manifest.json"]
    assert out.stdout.count("already there, same bytes") == len(HASHED) + 1


def test_a_key_with_other_bytes_stops_the_upload(tmp_path, store):
    root, d = store
    out, calls = run(tmp_path, root, _sha(d / "net.net.xml.gz"), data_head="other")
    assert out.returncode != 0 and "already holds other bytes" in out.stderr
    assert f"{PREFIX}/manifest.json" not in puts(calls)


def test_a_different_net_hash_stops_before_any_aws_call(tmp_path, store):
    root, _ = store
    out, calls = run(tmp_path, root, "0" * 64)
    assert out.returncode != 0 and "not the" in out.stderr
    assert calls == []


@pytest.mark.parametrize(
    ("change", "message"),
    [
        (lambda d: (d / "checks.json").write_text('{"changed": true}\n', encoding="utf-8"),
         "checks.json does not match"),
        (lambda d: (d / "source" / "region.osm.pbf").write_bytes(b"other pbf"), "does not match build.json"),
        (lambda d: (d / "stray.txt").write_text("x", encoding="utf-8"), "stray.txt is in the bundle folder"),
        (lambda d: (d / "manifest.json").write_text(
            (d / "manifest.json").read_text(encoding="utf-8").replace('"version": "v1"', '"version": "v2"'),
            encoding="utf-8"), "another version"),
    ],
)
def test_a_bundle_that_is_not_intact_stops_before_any_aws_call(tmp_path, store, change, message):
    root, d = store
    change(d)
    out, calls = run(tmp_path, root, _sha(d / "net.net.xml.gz"))
    assert out.returncode != 0 and message in out.stderr, out.stderr
    assert calls == []


def test_an_existing_version_stops_before_any_upload(tmp_path, store):
    root, d = store
    out, calls = run(tmp_path, root, _sha(d / "net.net.xml.gz"), manifest_head="exists")
    assert out.returncode != 0 and "never overwritten" in out.stderr
    assert puts(calls) == []


def test_a_403_is_not_taken_as_absent(tmp_path, store):
    root, d = store
    out, calls = run(tmp_path, root, _sha(d / "net.net.xml.gz"), manifest_head="403")
    assert out.returncode != 0 and "cannot prove" in out.stderr
    assert puts(calls) == []


def test_header_says_agents_never_run_it():
    head = SCRIPT.read_text(encoding="utf-8").splitlines()[1]
    assert "AHMAD ONLY" in head and "Agents never run this script" in head


# --- ticket #36: a bundle holds plain files and folders only: manifest.json, the files it lists and the source extract


def _replace_with_symlink(d, aside, rel):
    """Move d/rel (a file or a folder) out of the bundle and leave a symlink to it: the same bytes, not a plain file."""
    target = aside / Path(rel).name
    (d / rel).rename(target)
    (d / rel).symlink_to(target)


def _unlisted_symlink_to_a_file(d, aside):
    (aside / "target.txt").write_text("x", encoding="utf-8")
    (d / "extra.txt").symlink_to(aside / "target.txt")


@pytest.mark.parametrize(
    ("change", "odd"),
    [
        pytest.param(lambda d, aside: _replace_with_symlink(d, aside, "net.net.xml.gz"), "net.net.xml.gz",
                     id="listed-file-is-a-symlink"),
        pytest.param(lambda d, aside: _replace_with_symlink(d, aside, "sites/s1/gates.json"), "sites/s1/gates.json",
                     id="listed-nested-file-is-a-symlink"),
        pytest.param(lambda d, aside: _replace_with_symlink(d, aside, "source/region.osm.pbf"),
                     "source/region.osm.pbf", id="source-extract-is-a-symlink"),
        pytest.param(_unlisted_symlink_to_a_file, "extra.txt", id="unlisted-symlink-to-a-file"),
        pytest.param(lambda d, aside: (d / "dangling.txt").symlink_to(aside / "nothing-here"), "dangling.txt",
                     id="unlisted-dangling-symlink"),
        pytest.param(lambda d, aside: _replace_with_symlink(d, aside, "source"), "source", id="folder-is-a-symlink"),
        pytest.param(lambda d, aside: os.mkfifo(d / "pipe"), "pipe", id="fifo"),
    ],
)
def test_an_entry_that_is_not_a_plain_file_or_folder_stops_before_any_aws_call(tmp_path, store, change, odd):
    # In all seven every hash check passes (a symlink that stands in for a bundle file or folder leads to the right
    # bytes); only one entry's type is wrong. Before the fix the upload's `find . -type f` skipped such an entry
    # without a word: for the first three and the folder it left a bundle file out and still wrote the manifest; for
    # the two unlisted symlinks and the FIFO it uploaded the bundle and ignored the entry.
    root, d = store
    aside = tmp_path / "aside"  # outside the bundle folder and outside the store
    aside.mkdir()
    change(d, aside)
    out, calls = run(tmp_path, root, _sha(d / "net.net.xml.gz"))
    assert out.returncode == 1, (out.stdout, out.stderr)
    assert f"refusing: {odd} is a symlink or a special file; a bundle holds plain files and folders only" in out.stderr
    assert calls == []


def test_a_listed_file_that_the_folder_does_not_hold_stops_before_any_aws_call(tmp_path, store):
    # The manifest lists a file that exists with the right hash, but beside the bundle folder: no upload would carry it.
    root, d = store
    (d.parent / "outside.txt").write_text("outside\n", encoding="utf-8")
    manifest = json.loads((d / "manifest.json").read_text(encoding="utf-8"))
    manifest["sha256"]["../outside.txt"] = _sha(d.parent / "outside.txt")
    (d / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    out, calls = run(tmp_path, root, _sha(d / "net.net.xml.gz"))
    assert out.returncode == 1, (out.stdout, out.stderr)
    # 8 in the folder: manifest.json, the six in HASHED and source/region.osm.pbf. 9 expected: those and ../outside.txt.
    assert ("refusing: the folder holds 8 files, but manifest.json, the files it lists and source/region.osm.pbf make 9"
            in out.stderr)
    assert calls == []


def test_an_exported_cdpath_and_a_relative_store_do_not_change_the_refusal(tmp_path, store, monkeypatch):
    # With CDPATH exported and a relative <store>, bash's `cd` prints the folder it resolved. A check that runs `cd`
    # inside a command substitution captures that line: it then refuses a valid bundle too, and on a bundle like this
    # one its message begins with the bundle folder, not with the entry.
    _, d = store
    aside = tmp_path / "aside"
    aside.mkdir()
    _replace_with_symlink(d, aside, "net.net.xml.gz")
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("CDPATH", ".")
    out, calls = run(tmp_path, Path("store"), _sha(d / "net.net.xml.gz"))
    assert out.returncode == 1, (out.stdout, out.stderr)
    assert "refusing: net.net.xml.gz is a symlink or a special file; a bundle holds plain files and folders only" \
        in out.stderr
    assert calls == []


# --- ticket #36, round 2: what round 1's cases did not reach


def _assert_uploaded_whole(out, calls, rels):
    """Exit 0, and one conditional put per file in `rels`, in any order, then the manifest's, last."""
    assert out.returncode == 0, (out.stdout, out.stderr)
    keys = puts(calls)
    assert keys[-1] == f"{PREFIX}/manifest.json"
    assert sorted(keys[:-1]) == sorted(f"{PREFIX}/{r}" for r in rels)
    assert all("--if-none-match *" in c for c in calls if c.startswith("s3api put-object"))


def test_a_version_folder_that_is_a_symlink_to_a_real_bundle_is_uploaded(tmp_path, store):
    # <store>/inputs/net/fixture/v1 is itself a symlink to a real folder, outside the store, that holds a valid
    # bundle. The file-type check follows that one link (find -H) and none inside it. Without -H, find reports the
    # version folder itself as a symlink and a valid bundle is refused.
    root, d = store
    real = tmp_path / "elsewhere" / "v1"
    real.parent.mkdir()
    d.rename(real)
    d.symlink_to(real, target_is_directory=True)
    assert d.is_symlink() and (d / "manifest.json").is_file()
    out, calls = run(tmp_path, root, _sha(d / "net.net.xml.gz"))
    _assert_uploaded_whole(out, calls, [*HASHED, "source/region.osm.pbf"])


def test_a_fifo_in_place_of_the_net_file_is_refused_before_it_is_read(tmp_path, store):
    # The file-type check has to come before the net file is hashed: that hash is the script's first read with no
    # file-type test of its own, and reading a FIFO that nothing writes to blocks. A script that hashes first does
    # not answer, and this case then ends by run()'s timeout. The hash is taken before the swap: hashing the FIFO
    # here would block the test as well.
    root, d = store
    net_sha = _sha(d / "net.net.xml.gz")
    (d / "net.net.xml.gz").unlink()
    os.mkfifo(d / "net.net.xml.gz")
    out, calls = run(tmp_path, root, net_sha)
    assert out.returncode == 1, (out.stdout, out.stderr)
    assert "refusing: net.net.xml.gz is a symlink or a special file; a bundle holds plain files and folders only" \
        in out.stderr
    assert calls == []


def test_an_exported_cdpath_and_a_relative_store_do_not_stop_a_valid_bundle(tmp_path, store, monkeypatch):
    # The refusal under CDPATH (test_an_exported_cdpath_and_a_relative_store_do_not_change_the_refusal) ends at the
    # file-type check, before the script's only `cd`. Here the bundle is valid, so the whole script runs with CDPATH
    # exported and a relative <store>: a check that captured the folder `cd` prints would refuse this bundle.
    _, d = store
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("CDPATH", ".")
    out, calls = run(tmp_path, Path("store"), _sha(d / "net.net.xml.gz"))
    _assert_uploaded_whole(out, calls, [*HASHED, "source/region.osm.pbf"])


@pytest.mark.parametrize(
    "sites",
    [
        pytest.param([], id="no-site"),
        pytest.param(["site01"], id="one-site"),
        pytest.param(["site01", "site02", "site03"], id="three-sites"),
    ],
)
def test_a_bundle_that_write_bundle_wrote_is_uploaded_whole(tmp_path, sites):
    # Every case above builds its bundle by hand, with one site. This one runs the script on what simkit's
    # write_bundle writes (a stand-in network file; no SUMO): the manifest hashes one gates.json per site and never
    # the source extract. The script adds source/region.osm.pbf to its expected names itself and reads only its hash
    # from build.json. A count that left the extract out, or took a fixed number of sites, would refuse a real bundle.
    from simkit.models import GateApproach
    from simkit.net import bundle

    net = tmp_path / "net.net.xml"
    net.write_text('<?xml version="1.0" encoding="UTF-8"?>\n<net lefthand="true"/>\n', encoding="utf-8")
    src = tmp_path / "region.osm.pbf"
    src.write_bytes(b"clipped extract")
    approach = GateApproach(id="west.a1", gate="west", lanes=["a_0", "b_0"], pos=10.0, end_pos=90.0)
    root = tmp_path / "store"
    d = bundle.write_bundle(root, bundle.BundleInputs(
        region="fixture", version="v1", net_plain=net, netconvert_version="1.28.0", geo_referenced=True,
        gates={s: [approach] for s in sites}, build={"region": "fixture"}, checks={"all_passed": True},
        region_geojson={"type": "FeatureCollection", "features": []}, source_extract=src,
    ))
    assert d == root / PREFIX
    out, calls = run(tmp_path, root, _sha(d / "net.net.xml.gz"))
    _assert_uploaded_whole(out, calls, ["net.net.xml.gz", *(f"sites/{s}/gates.json" for s in sites), "region.geojson",
                                        "build.json", "checks.json", "ATTRIBUTION.txt", "source/region.osm.pbf"])
