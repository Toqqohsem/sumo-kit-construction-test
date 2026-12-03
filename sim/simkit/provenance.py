"""SUMO version and image digest for the run record (design §8; R8.1-R8.3; D8).

- The SUMO version is read from the binary at run time, never from a constant.
- On ECS (ECS_CONTAINER_METADATA_URI_V4 set) the image digest comes only from the container's
  ImageID in the task metadata endpoint, which AWS documents as the image manifest's SHA-256 digest.
  SIMKIT_IMAGE_DIGEST is ignored there, with a warning. An unreadable endpoint exits 3.
- Off ECS it comes from SIMKIT_IMAGE_DIGEST, or is "unknown" with a warning.
"""

import json
import os
import re
import subprocess
import time
import urllib.request
from dataclasses import dataclass, field

from simkit.errors import MissingInput, SumoFailed

ECS_ENV = "ECS_CONTAINER_METADATA_URI_V4"
DIGEST_ENV = "SIMKIT_IMAGE_DIGEST"


@dataclass(frozen=True)
class ImageDigest:
    digest: str
    source: str  # "ecs-metadata" | "env" | "unknown"
    warnings: list[str] = field(default_factory=list)


def sumo_version(binary: str = "sumo") -> str:
    try:
        out = subprocess.run([binary, "--version"], capture_output=True, text=True, timeout=60)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise SumoFailed(f"cannot run {binary} --version: {exc}") from exc
    first = out.stdout.splitlines()[0] if out.stdout else ""
    m = re.search(r"(\d+\.\d+\.\d+)", first)
    if out.returncode != 0 or not m:
        raise SumoFailed(f"{binary} --version gave no version: {first!r}")
    return m.group(1)


def _read_metadata(uri: str, timeout_s: float, attempts: int) -> dict:
    last: Exception | None = None
    for attempt in range(attempts):
        try:
            with urllib.request.urlopen(uri, timeout=timeout_s) as resp:  # noqa: S310 - link-local endpoint
                return json.load(resp)
        except (OSError, ValueError) as exc:
            last = exc
            if attempt + 1 < attempts:
                time.sleep(0.5 * (attempt + 1))
    raise MissingInput(f"cannot read ECS task metadata at {uri} after {attempts} attempts: {last}") from last


def image_digest(env: dict[str, str] | None = None, timeout_s: float = 2.0, attempts: int = 3) -> ImageDigest:
    env = dict(os.environ if env is None else env)
    uri = env.get(ECS_ENV)
    if uri:
        warnings = []
        if env.get(DIGEST_ENV):
            warnings.append(f"{DIGEST_ENV} is ignored on ECS; the digest comes from task metadata (D8)")
        meta = _read_metadata(uri, timeout_s, attempts)
        digest = meta.get("ImageID", "")
        if not re.fullmatch(r"sha256:[0-9a-f]{64}", digest):
            raise MissingInput(f"ECS task metadata has no usable ImageID: {digest!r}")
        return ImageDigest(digest, "ecs-metadata", warnings)
    if env.get(DIGEST_ENV):
        return ImageDigest(env[DIGEST_ENV], "env")
    return ImageDigest("unknown", "unknown", [f"no image digest: not on ECS and {DIGEST_ENV} is not set"])
