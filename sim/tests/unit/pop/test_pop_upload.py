"""upload_population.sh against a stub `aws` first on PATH (M5a R4.5; design §9; task 9).

The bundle is a real one, built from the invented synthetic region. The stub records its arguments, and the SHA-256
of each `--body` it is given (read by that name from its own current folder, as the real CLI would), and answers from
the test's scenario; nothing reaches AWS. The environment is sealed: every AWS_* variable removed, the AWS config and
credentials files pointed at an empty file, AWS_EC2_METADATA_DISABLED=true, HOME a temporary folder, and
`command -v aws` asserted to be the stub.
The route tests (R1 to R3) give the script a second, intact bundle of other bytes at the place a plain `cd "$dir"`
lands, and prove in the script's own environment and current folder that the kernel and `cd` part ways there.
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
    key=""; body=""; prev=""
    for a in "$@"; do
      [ "$prev" = "--key" ] && key="$a"
      [ "$prev" = "--body" ] && body="$a"
      prev="$a"
    done
    printf '%s %s\n' "$key" "$({ sha256sum < "$body"; } 2>/dev/null | cut -d' ' -f1)" >> "$STUB_BODIES"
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


@pytest.fixture(scope="module")
def decoy_built(tmp_path_factory):
    # The same version from another seed (the fixture's is 7): a whole bundle of other bytes, for the route tests.
    tmp = tmp_path_factory.mktemp("decoy")
    build(popfix.region(tmp / "region", settings_changes={"seed": 8}), VERSION, str(tmp / "store"), None, None)
    return tmp / "store"


@pytest.fixture
def store(tmp_path, built):
    root = tmp_path / "store"
    shutil.copytree(built, root)
    return root, root / PREFIX


def run(tmp_path, store_root, manifest_sha, version=VERSION, manifest_head="404", data_head="404", put="ok", *,
        store_arg=None, cwd=None, extra_env=None, check_route=None):
    """Run the script under the stub. store_root is the store the stub's bucket answers `same` from; store_arg is
    the <store> text the script gets when that differs; cwd is its current folder; extra_env is merged in below the
    seal, so it cannot unseal; check_route(env, cwd) runs just before the script, with the very env and cwd it gets."""
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir(exist_ok=True)
    stub = bin_dir / "aws"
    stub.write_text(STUB, encoding="utf-8", newline="\n")
    stub.chmod(0o755)
    log = tmp_path / "aws.log"
    log.write_text("", encoding="utf-8")
    bodies = tmp_path / "aws.bodies"
    bodies.write_text("", encoding="utf-8")
    empty = tmp_path / "empty"
    empty.write_text("", encoding="utf-8")
    env = {k: v for k, v in {**os.environ, **(extra_env or {})}.items() if not k.startswith("AWS_")}
    env.update(PATH=f"{bin_dir}{os.pathsep}{os.environ['PATH']}", STUB_LOG=str(log), STUB_MANIFEST_HEAD=manifest_head,
               STUB_DATA_HEAD=data_head, STUB_PUT=put, STUB_STORE=str(store_root), AWS_CONFIG_FILE=str(empty),
               AWS_SHARED_CREDENTIALS_FILE=str(empty), AWS_EC2_METADATA_DISABLED="true", HOME=str(tmp_path),
               STUB_BODIES=str(bodies))
    which = subprocess.run(["bash", "-c", "command -v aws"], capture_output=True, text=True, env=env)
    assert which.stdout.strip() == str(stub), f"aws resolves to {which.stdout.strip()!r}, not the stub"
    store_text = str(store_root) if store_arg is None else store_arg
    if check_route is not None:
        check_route(env, cwd)
    out = subprocess.run(["bash", str(SCRIPT), "dev", store_text, "synthland", version, manifest_sha],
                         capture_output=True, text=True, env=env, cwd=cwd, timeout=60)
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


# --- The routes (ticket #51). Before ticket #51 the script tested and hashed "$dir/...", which the kernel resolves
# from the current folder, then read relative names from wherever `cd "$dir"` landed: where bash's cd parts from the
# kernel, bytes nobody hashed went up. Each route test puts a second, intact bundle (the decoy) where a plain cd lands.


def _files(d: Path) -> list[str]:
    return sorted(p.relative_to(d).as_posix() for p in d.rglob("*") if p.is_file())


def _assert_decoy(checked: Path, decoy: Path):
    """The decoy is a bundle nothing downstream would notice: intact, the same names, region and version."""
    names = _files(decoy)
    assert names == _files(checked)
    man, ours = (json.loads((d / "manifest.json").read_text(encoding="utf-8")) for d in (decoy, checked))
    assert man["sha256"] == {rel: _sha(decoy / rel) for rel in names if rel != "manifest.json"}
    assert (man["region"], man["version"]) == (ours["region"], ours["version"])
    assert any(_sha(decoy / rel) != _sha(checked / rel) for rel in names if rel != "manifest.json")
    assert _sha(decoy / "manifest.json") != _sha(checked / "manifest.json")


def _lay(built, decoy_built, checked_root: Path, decoy_root: Path) -> tuple[Path, Path]:
    """Copy the two stores to where a route needs them; return the two bundle folders, the decoy proved fair."""
    shutil.copytree(built, checked_root)
    shutil.copytree(decoy_built, decoy_root)
    _assert_decoy(checked_root / PREFIX, decoy_root / PREFIX)
    return checked_root / PREFIX, decoy_root / PREFIX


def _bash(env, cwd, script: str, *args: str) -> list[str]:
    """What a bash started as the script is (that env, that current folder) prints. It never runs the script."""
    got = subprocess.run(["bash", "-c", script, "probe", *args], env=env, cwd=cwd, capture_output=True, text=True,
                         timeout=60)
    assert got.returncode == 0, got.stderr
    return got.stdout.splitlines()


def _assert_route(env, cwd, store_arg: str, checked: Path, decoy: Path):
    """The setup is a route: the kernel takes "$dir" to the checked bundle, a plain `cd "$dir"` lands in the decoy.
    Both are asked, not assumed: the tests mean nothing on a bash whose cd goes where the kernel goes."""
    target = f"{store_arg}/{PREFIX}"
    fd = os.open(cwd or os.curdir, os.O_RDONLY)  # the script's current folder, as the kernel holds it
    try:
        seen = os.stat(f"{target}/manifest.json", dir_fd=fd)
    finally:
        os.close(fd)
    assert os.path.samestat(seen, os.stat(checked / "manifest.json"))
    assert not os.path.samestat(seen, os.stat(decoy / "manifest.json"))
    assert _bash(env, cwd, 'cd "$1" >/dev/null && pwd -P', target) == [os.path.realpath(decoy)]


def _r1(tmp_path, built, decoy_built):
    """R1: CDPATH is exported, <store> is a plain relative name, and the CDPATH folder holds the same path."""
    work, cdpath, store_arg = tmp_path / "work", tmp_path / "cdpath", "store"
    checked, decoy = _lay(built, decoy_built, work / store_arg, cdpath / store_arg)

    def check_route(env, cwd):
        _assert_route(env, cwd, store_arg, checked, decoy)
        assert _bash(env, cwd, "declare -p CDPATH") == [f'declare -x CDPATH="{cdpath}"']  # -x: the script gets it
        assert not store_arg.startswith(("/", "./", "../"))  # cd searches CDPATH for no other names
        assert decoy == Path(env["CDPATH"]) / store_arg / PREFIX

    how = dict(store_arg=store_arg, cwd=work, extra_env={"CDPATH": str(cdpath)}, check_route=check_route)
    return work / store_arg, cdpath / store_arg, how


def _r2(tmp_path, built, decoy_built):
    """R2: <store> is relative and holds `..`, and the current folder was entered through a symlink. cd takes the
    `..` from the text of $PWD, the kernel from the real folder. bash keeps the symlinked $PWD only when it inherits
    it, and subprocess's cwd= does not set it, so the test hands PWD over and checks that bash took it."""
    work, link, store_arg = tmp_path / "phys" / "deep" / "work", tmp_path / "link", "../store"
    work.mkdir(parents=True)
    link.symlink_to(work)
    checked, decoy = _lay(built, decoy_built, work.parent / "store", tmp_path / "store")

    def check_route(env, cwd):
        _assert_route(env, cwd, store_arg, checked, decoy)
        assert os.path.islink(cwd)
        assert store_arg.startswith("../")  # relative, with a `..`; cd never searches CDPATH for ../, so not R1
        seen = _bash(env, cwd, r'printf "%s\n" "$PWD"; pwd -P')
        assert seen == [str(cwd), os.path.realpath(cwd)] and seen[0] != seen[1]

    how = dict(store_arg=store_arg, cwd=link, extra_env={"PWD": str(link)}, check_route=check_route)
    return work.parent / "store", tmp_path / "store", how


def _r3(tmp_path, built, decoy_built):
    """R3: <store> itself holds a `..` after a symlink: cd drops `current/..` from the text, the kernel follows
    the link first. CDPATH plays no part (the path is absolute), and the current folder is a real one."""
    real, link, work = tmp_path / "elsewhere" / "v7", tmp_path / "data" / "current", tmp_path / "work"
    for d in (real, link.parent, work):
        d.mkdir(parents=True)
    link.symlink_to(real)
    store_arg = f"{link}/../store"
    checked, decoy = _lay(built, decoy_built, real.parent / "store", link.parent / "store")

    def check_route(env, cwd):
        _assert_route(env, cwd, store_arg, checked, decoy)
        # Absolute, so cd never searches CDPATH for it (this is not R1), with a `..` after a symlink in its text.
        assert store_arg.startswith("/") and "/../" in store_arg and os.path.islink(store_arg.partition("/../")[0])
        here = os.path.realpath(cwd)
        assert _bash(env, cwd, r'printf "%s\n" "$PWD"; pwd -P') == [here, here]  # not entered through a symlink

    return real.parent / "store", link.parent / "store", dict(store_arg=store_arg, cwd=work, check_route=check_route)


def _bodies(tmp_path) -> dict[str, list[str]]:
    """key -> the SHA-256 of each --body the stub was given for it, in order: a key put twice keeps both."""
    got: dict[str, list[str]] = {}
    for line in (tmp_path / "aws.bodies").read_text(encoding="utf-8").splitlines():
        key, _, sha = line.partition(" ")
        got.setdefault(key, []).append(sha)
    return got


def _went_up(tmp_path, checked: Path, decoy: Path) -> dict[str, str]:
    """key -> whose bytes went up: "checked", "decoy", "both" where the two bundles agree, else the hash itself."""
    def whose(rel: str, sha: str) -> str:
        mine = [name for name, d in (("checked", checked), ("decoy", decoy))
                if (d / rel).is_file() and _sha(d / rel) == sha]
        return "both" if len(mine) == 2 else mine[0] if mine else sha or "unreadable"

    return {key: ", then ".join(whose(key.removeprefix(f"{PREFIX}/"), sha) for sha in shas)
            for key, shas in _bodies(tmp_path).items()}


def _checked_up(checked: Path, decoy: Path) -> dict[str, str]:
    """What _went_up shows after a right upload: every file of the checked bundle, each with the checked bytes."""
    return {f"{PREFIX}/{rel}": "both" if _sha(checked / rel) == _sha(decoy / rel) else "checked"
            for rel in [*listed(checked), "manifest.json"]}


def _story(tmp_path, out, checked: Path, decoy: Path) -> str:
    return (f"exit {out.returncode}; whose bytes went up: {_went_up(tmp_path, checked, decoy)}\n"
            f"--- stdout\n{out.stdout}--- stderr\n{out.stderr}")


def _assert_the_checked_bundle_goes_up(tmp_path, route):
    checked_root, decoy_root, how = route
    checked, decoy = checked_root / PREFIX, decoy_root / PREFIX
    out, calls = run(tmp_path, checked_root, _sha(checked / "manifest.json"), **how)
    assert out.args[3] == how["store_arg"]  # the script got <store> as the route writes it, any `..` still in it
    # One assertion, so the story shows whichever part fails: the exit code, whose bytes each key got (every file,
    # the manifest too, with the checked bytes), the manifest last, and no line on stdout but the script's own
    # (under an exported CDPATH a plain cd prints the folder it went to).
    stray = [ln for ln in out.stdout.splitlines() if not ln.startswith("uploaded s3://")]
    got = (out.returncode, _went_up(tmp_path, checked, decoy), puts(calls)[-1:], stray)
    want = (0, _checked_up(checked, decoy), [f"{PREFIX}/manifest.json"], [])
    assert got == want, _story(tmp_path, out, checked, decoy)


def test_r1_an_exported_cdpath_cannot_swap_the_bundle(tmp_path, built, decoy_built):
    _assert_the_checked_bundle_goes_up(tmp_path, _r1(tmp_path, built, decoy_built))


def test_r2_a_symlinked_current_folder_cannot_swap_the_bundle(tmp_path, built, decoy_built):
    _assert_the_checked_bundle_goes_up(tmp_path, _r2(tmp_path, built, decoy_built))


def test_r3_a_dotdot_after_a_symlink_in_the_store_cannot_swap_the_bundle(tmp_path, built, decoy_built):
    _assert_the_checked_bundle_goes_up(tmp_path, _r3(tmp_path, built, decoy_built))


@pytest.mark.parametrize("holder", ["checked", "decoy"], ids=["bucket-holds-checked", "bucket-holds-decoy"])
def test_the_skip_rule_compares_the_checked_bundles_bytes(tmp_path, built, decoy_built, holder):
    # On R3, which needs no special environment. The bucket answers every data key's ETag from one of the two
    # bundles; the MD5 the script sets against it must be the checked file's, whichever bundle the bucket holds.
    checked_root, decoy_root, how = _r3(tmp_path, built, decoy_built)
    checked, decoy = checked_root / PREFIX, decoy_root / PREFIX
    out, calls = run(tmp_path, checked_root if holder == "checked" else decoy_root, _sha(checked / "manifest.json"),
                     data_head="same", **how)
    assert out.args[3] == how["store_arg"]  # <store> as R3 writes it, the `..` still in its text
    story = _story(tmp_path, out, checked, decoy)
    skipped, up = out.stdout.count("already there, same bytes"), _went_up(tmp_path, checked, decoy)
    if holder == "checked":
        # Every data key is there with the checked bytes: all are skipped, and only the checked manifest goes up.
        want = (0, len(listed(checked)), {f"{PREFIX}/manifest.json": "checked"}, [f"{PREFIX}/manifest.json"])
        assert (out.returncode, skipped, up, puts(calls)) == want, story
    else:
        # The mirror: the bucket holds the decoy's bytes, so the first key that differs (in the script's order,
        # LC_ALL=C sort, which sorted() gives for these ASCII names) stops the script, and nothing is put.
        first = next(rel for rel in listed(checked) if _sha(checked / rel) != _sha(decoy / rel))
        assert out.returncode == 1 and f"/{PREFIX}/{first} already holds other bytes" in out.stderr, story
        assert (skipped, up, puts(calls)) == (listed(checked).index(first), {}, []), story


# --- The form of the fix (ticket #51). The script now enters the bundle folder first and reads every file by a name
# relative to the current folder. That makes one new mistake possible: a script that went on after a cd that failed
# would read the folder it was started in. This case arms that trap. The script is started inside a whole bundle, it
# is given that bundle's manifest hash, and <store> is a relative name that is not there: a script that went on would
# check the bundle it was started in, upload it and exit 0. The `|| die` on the cd line rules that out, and no other
# case would notice its loss, because no other case reaches the cd line with a folder that is not there. This case
# passes on the script as it was before ticket #51 as well, where the `manifest.json not found` test came before any
# read: it is not a test of the fault, but of the form of the fix.
def test_a_store_that_is_not_there_stops_even_when_started_inside_a_bundle(tmp_path, store):
    root, d = store
    store_arg = "no-such-store"
    # The trap is armed: the name is not there, and the current folder is a whole bundle with its own manifest.
    assert not os.path.lexists(d / store_arg) and (d / "manifest.json").is_file()
    assert _files(d) == sorted([*listed(d), "manifest.json"])
    man = json.loads((d / "manifest.json").read_text(encoding="utf-8"))
    assert man["sha256"] == {rel: _sha(d / rel) for rel in listed(d)}  # each listed file has its listed hash
    out, calls = run(tmp_path, root, _sha(d / "manifest.json"), store_arg=store_arg, cwd=d)
    assert out.args[3] == store_arg  # <store> went in as the relative name
    refusal = f"refusing: {store_arg}/{PREFIX}/manifest.json not found\n"
    got = (out.returncode, out.stderr.endswith(refusal), calls, _bodies(tmp_path))
    assert got == (1, True, [], {}), f"exit {out.returncode}; keys put: {puts(calls)}\n--- stderr\n{out.stderr}"
