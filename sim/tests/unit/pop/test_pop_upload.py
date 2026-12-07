"""upload_population.sh against a stub `aws` first on PATH (M5a R4.5; design §9; task 9).

The bundle is a real one, built from the invented synthetic region. The stub records its arguments and answers from
the test's scenario; nothing reaches AWS. The environment is sealed: every AWS_* variable removed, the AWS config and
credentials files pointed at an empty file, AWS_EC2_METADATA_DISABLED=true, HOME a temporary folder, and
`command -v aws` asserted to be the stub.
Host-only, POSIX: run it in CI's Ubuntu job or with `bash sim/tools/host_checks.sh <this file>`.
"""

import hashlib
import json
import os
import re
import shutil
import subprocess
from pathlib import Path

import popfix
import pytest

from simkit.pop.cli import build

ROOT = Path(__file__).resolve().parents[4]
SCRIPT = ROOT / "sim" / "tools" / "upload_population.sh"
VERSION = "syn-2024-v1"
PREFIX = f"inputs/population/synthland/{VERSION}"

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
      neterr) echo "Could not connect to the endpoint URL: \"https://s3.ap-southeast-5.amazonaws.com/\"" >&2
              exit 255 ;;
      *) echo "An error occurred (404) when calling the HeadObject operation: Not Found" >&2; exit 254 ;;
    esac ;;
  "s3api put-object")
    if [ "${STUB_PUT:-ok}" = 412 ]; then
      echo "An error occurred (PreconditionFailed) when calling the PutObject operation: (412)" >&2; exit 254
    fi
    exit 0 ;;
esac
echo "stub aws: unexpected call: $*" >&2
exit 99
"""


def _sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


@pytest.fixture(scope="module")
def built(tmp_path_factory):
    tmp = tmp_path_factory.mktemp("built")
    build(popfix.region(tmp / "region"), VERSION, str(tmp / "store"), None, None)
    return tmp / "store"


@pytest.fixture
def store(tmp_path, built):
    root = tmp_path / "store"
    shutil.copytree(built, root)
    return root, root / PREFIX


def run(tmp_path, store_root, manifest_sha, version=VERSION, manifest_head="404", data_head="404", put="ok"):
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
               STUB_DATA_HEAD=data_head, STUB_PUT=put, STUB_STORE=str(store_root), AWS_CONFIG_FILE=str(empty),
               AWS_SHARED_CREDENTIALS_FILE=str(empty), AWS_EC2_METADATA_DISABLED="true", HOME=str(tmp_path))
    which = subprocess.run(["bash", "-c", "command -v aws"], capture_output=True, text=True, env=env)
    assert which.stdout.strip() == str(stub), f"aws resolves to {which.stdout.strip()!r}, not the stub"
    out = subprocess.run(["bash", str(SCRIPT), "dev", str(store_root), "synthland", version, manifest_sha],
                         capture_output=True, text=True, env=env, timeout=60)
    calls = [ln for ln in log.read_text(encoding="utf-8").splitlines() if ln]
    return out, calls


def puts(calls):
    return [c.split("--key ")[1].split()[0] for c in calls if c.startswith("s3api put-object")]


def listed(d: Path) -> list[str]:
    return sorted(json.loads((d / "manifest.json").read_text(encoding="utf-8"))["sha256"])


def test_a_404_uploads_every_file_with_the_manifest_last(tmp_path, store):
    root, d = store
    out, calls = run(tmp_path, root, _sha(d / "manifest.json"))
    assert out.returncode == 0, out.stderr
    keys = puts(calls)
    assert keys[-1] == f"{PREFIX}/manifest.json"
    assert sorted(keys[:-1]) == [f"{PREFIX}/{r}" for r in listed(d)]
    assert "inputs/settings.yaml" in listed(d) and len(keys) == len(listed(d)) + 1
    assert all("--if-none-match *" in c for c in calls if c.startswith("s3api put-object"))


def test_a_rerun_skips_keys_that_hold_the_same_bytes(tmp_path, store):
    root, d = store
    out, calls = run(tmp_path, root, _sha(d / "manifest.json"), data_head="same")
    assert out.returncode == 0, out.stderr
    assert puts(calls) == [f"{PREFIX}/manifest.json"]
    assert out.stdout.count("already there, same bytes") == len(listed(d))


def test_a_key_with_other_bytes_stops_the_upload(tmp_path, store):
    root, d = store
    out, calls = run(tmp_path, root, _sha(d / "manifest.json"), data_head="other")
    assert out.returncode != 0 and "already holds other bytes" in out.stderr
    assert f"{PREFIX}/manifest.json" not in puts(calls)


def test_a_wrong_manifest_hash_stops_before_any_aws_call(tmp_path, store):
    root, _ = store
    out, calls = run(tmp_path, root, "0" * 64)
    assert out.returncode != 0 and "not the" in out.stderr
    assert calls == []


@pytest.mark.parametrize("version", ["syn-2024-v01", "syn-2024-v0", "SYN-2024-v1", "syn-24-v1", "v1"])
def test_a_bad_version_name_stops_before_any_aws_call(tmp_path, store, version):
    root, d = store
    out, calls = run(tmp_path, root, _sha(d / "manifest.json"), version=version)
    assert out.returncode != 0 and "D13" in out.stderr
    assert calls == []


@pytest.mark.parametrize(
    ("change", "message"),
    [
        (lambda d: (d / "checks.json").write_text('{"changed": true}\n', encoding="utf-8"),
         "checks.json does not match"),
        (lambda d: (d / "inputs" / "settings.yaml").write_text("changed\n", encoding="utf-8"),
         "inputs/settings.yaml does not match"),
        (lambda d: (d / "stray.txt").write_text("x", encoding="utf-8"), "stray.txt is in the bundle folder"),
        (lambda d: (d / "persons.parquet").unlink(), "persons.parquet, which is not in"),
    ],
)
def test_a_bundle_that_is_not_intact_stops_before_any_aws_call(tmp_path, store, change, message):
    root, d = store
    change(d)
    out, calls = run(tmp_path, root, _sha(d / "manifest.json"))
    assert out.returncode != 0 and message in out.stderr, out.stderr
    assert calls == []


def test_only_the_top_level_sha256_object_is_read(tmp_path, store):
    root, d = store
    text = (d / "manifest.json").read_text(encoding="utf-8")
    # The trap: row_hashes and polygons hold lines in exactly the form of a file entry. Read as files, they would
    # name files that do not exist ("households", "sha256"), and the script would refuse.
    assert re.search(r'^    "households": "[0-9a-f]{64}",?$', text, re.M)
    assert re.search(r'^    "sha256": "[0-9a-f]{64}",?$', text, re.M)
    out, calls = run(tmp_path, root, _sha(d / "manifest.json"))
    assert out.returncode == 0, out.stderr
    assert sorted(puts(calls)) == sorted(f"{PREFIX}/{r}" for r in [*listed(d), "manifest.json"])


def _repin(d: Path, change) -> str:
    """Change the manifest as the build would write it (sorted keys, indent 2) and return its new SHA-256."""
    man = json.loads((d / "manifest.json").read_text(encoding="utf-8"))
    change(man)
    (d / "manifest.json").write_text(json.dumps(man, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    return _sha(d / "manifest.json")


@pytest.mark.parametrize(("change", "message"), [
    (lambda m: m.update(region="elsewhere"), "the manifest names another region"),
    (lambda m: m.update(version="syn-2024-v2"), "the manifest names another version"),
    (lambda m: m["sha256"].update({"../escape.txt": "0" * 64}), "is not a plain relative path"),
    (lambda m: m["sha256"].update({"/etc/passwd": "0" * 64}), "is not a plain relative path"),
    (lambda m: m.update(sha256={}), "lists no files"),
])
def test_a_repinned_manifest_that_is_wrong_stops_before_any_aws_call(tmp_path, store, change, message):
    root, d = store
    out, calls = run(tmp_path, root, _repin(d, change))
    assert out.returncode != 0 and message in out.stderr, out.stderr
    assert calls == []


def test_a_symlink_in_the_bundle_stops_before_any_aws_call(tmp_path, store):
    root, d = store
    (d / "persons.parquet").rename(tmp_path / "persons.parquet")
    (d / "persons.parquet").symlink_to(tmp_path / "persons.parquet")  # the listed bytes, but not a plain file
    out, calls = run(tmp_path, root, _sha(d / "manifest.json"))
    assert out.returncode != 0 and "persons.parquet is not a regular file" in out.stderr, out.stderr
    assert calls == []


def test_a_network_error_is_not_taken_as_absent(tmp_path, store):
    root, d = store
    out, calls = run(tmp_path, root, _sha(d / "manifest.json"), manifest_head="neterr")
    assert out.returncode != 0 and "cannot prove" in out.stderr and "Could not connect" in out.stderr
    assert puts(calls) == []


def test_a_refused_conditional_put_stops_before_the_manifest(tmp_path, store):
    # A data key whose head-object is denied is put conditionally; the 412 that answers stops the script.
    root, d = store
    out, calls = run(tmp_path, root, _sha(d / "manifest.json"), data_head="403", put="412")
    assert out.returncode != 0 and "PreconditionFailed" in out.stderr
    assert len(puts(calls)) == 1 and f"{PREFIX}/manifest.json" not in puts(calls)


def test_an_existing_version_stops_before_any_upload(tmp_path, store):
    root, d = store
    out, calls = run(tmp_path, root, _sha(d / "manifest.json"), manifest_head="exists")
    assert out.returncode != 0 and "never overwritten" in out.stderr
    assert puts(calls) == []


def test_a_403_is_not_taken_as_absent(tmp_path, store):
    root, d = store
    out, calls = run(tmp_path, root, _sha(d / "manifest.json"), manifest_head="403")
    assert out.returncode != 0 and "cannot prove" in out.stderr
    assert puts(calls) == []


def test_header_says_agents_never_run_it():
    head = SCRIPT.read_text(encoding="utf-8").splitlines()[1]
    assert "AHMAD ONLY" in head and "Agents never run this script" in head
