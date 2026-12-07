"""The network bundle `inputs/net/<region>/<version>/` in M2's contract (M3 design §7; R5; D5).

The bundle is written to a temporary folder beside its target and renamed into place, so a reader sees a
whole version or none. A version that exists is never overwritten (R5.4). The manifest is M2's
`NetworkManifest`, validated before it is written; it hashes every file a run needs plus the build
records, but not the clipped extract, which every run would otherwise download (R5.1).
"""

import gzip
import hashlib
import json
import os
import re
import shutil
from dataclasses import dataclass
from importlib.resources import files
from pathlib import Path

from simkit.errors import InvalidInput, StoreWriteFailed
from simkit.models import GateApproach, NetworkManifest

NET_FILE = "net.net.xml.gz"
REGION_FILE = "region.geojson"
SOURCE_FILE = "source/region.osm.pbf"
VERSION = re.compile(r"^v[1-9][0-9]*$")  # D5


def bundle_dir(store: Path, region: str, version: str) -> Path:
    return store / "inputs" / "net" / region / version


def check_version(version: str) -> None:
    if not VERSION.match(version):
        raise InvalidInput(f"network version must be v1, v2, ... (D5), not {version!r}")


def gzip_reproducibly(src: Path, dst: Path) -> None:
    """gzip with mtime 0 and no file name, so the bytes depend only on the content (R3.5)."""
    with open(src, "rb") as f, open(dst, "wb") as raw:
        with gzip.GzipFile(filename="", mode="wb", fileobj=raw, mtime=0) as gz:
            shutil.copyfileobj(f, gz, 1 << 20)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(1 << 20):
            h.update(chunk)
    return h.hexdigest()


def _json(obj) -> bytes:
    return (json.dumps(obj, indent=2, ensure_ascii=False, sort_keys=False) + "\n").encode("utf-8")


def attribution_text() -> bytes:
    return files("simkit.net").joinpath("attribution.txt").read_bytes()


@dataclass(frozen=True)
class BundleInputs:
    region: str
    version: str
    net_plain: Path  # the header-stripped network, plain XML
    netconvert_version: str
    geo_referenced: bool
    gates: dict[str, list[GateApproach]]  # site -> approaches
    build: dict  # build.json content, without the source hash (added here)
    checks: dict  # checks.json content
    region_geojson: dict  # the districts' polygons (R1.4): what M4b and M5a read for the region's boundary
    source_extract: Path  # the clipped extract


def write_bundle(store: Path, b: BundleInputs) -> Path:
    """Write the bundle; refuse if the version exists (R5.4). Returns the bundle folder."""
    check_version(b.version)
    if not b.geo_referenced:
        raise InvalidInput("a bundle is published only when the geo check passed (R5.2)")
    target = bundle_dir(store, b.region, b.version)
    if target.exists():
        raise InvalidInput(f"{target} exists: versions are never overwritten; build the next version (R5.4, D5)")
    target.parent.mkdir(parents=True, exist_ok=True)
    tmp = target.parent / f".{b.version}.partial-{os.getpid()}"
    if tmp.exists():
        shutil.rmtree(tmp)
    try:
        tmp.mkdir()
        gzip_reproducibly(b.net_plain, tmp / NET_FILE)
        for site, approaches in sorted(b.gates.items()):
            (tmp / "sites" / site).mkdir(parents=True)
            gates = [a.model_dump(mode="json") for a in approaches]
            (tmp / "sites" / site / "gates.json").write_bytes(_json(gates))
        (tmp / "source").mkdir()
        shutil.copyfile(b.source_extract, tmp / SOURCE_FILE)
        build = dict(b.build)
        copied = sha256_file(tmp / SOURCE_FILE)
        if build.get("source_extract", {}).get("sha256", copied) != copied:
            raise InvalidInput("the clipped extract changed between the checks and the bundle")
        build["source_extract"] = {"file": SOURCE_FILE, "sha256": copied}
        (tmp / "build.json").write_bytes(_json(build))
        (tmp / "checks.json").write_bytes(_json(b.checks))
        (tmp / "ATTRIBUTION.txt").write_bytes(attribution_text())
        # Compact: M2 downloads every hashed file on every run, and indent would put each coordinate on a line.
        (tmp / REGION_FILE).write_bytes((json.dumps(b.region_geojson, separators=(",", ":")) + "\n").encode())

        hashed = [NET_FILE, *(f"sites/{s}/gates.json" for s in sorted(b.gates)), REGION_FILE, "build.json",
                  "checks.json", "ATTRIBUTION.txt"]
        manifest = NetworkManifest(
            region=b.region,
            version=b.version,
            net_file=NET_FILE,
            netconvert_version=b.netconvert_version,
            geo_referenced=b.geo_referenced,
            sites=sorted(b.gates),
            sha256={rel: sha256_file(tmp / rel) for rel in hashed},
        )
        (tmp / "manifest.json").write_bytes(_json(manifest.model_dump(mode="json")))  # last (design §7)
        tmp.rename(target)
    except OSError as exc:
        shutil.rmtree(tmp, ignore_errors=True)
        raise StoreWriteFailed(f"writing {target} failed: {exc}") from exc
    except BaseException:
        shutil.rmtree(tmp, ignore_errors=True)
        raise
    return target
