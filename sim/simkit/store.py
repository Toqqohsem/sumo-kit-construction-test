"""Store: the bucket layout, behind one protocol (design §4.2; R2.6, R5.7).

Keys mirror FS › Architecture › Storage layout. simkit may write only under results/ and runs/
(the task role's write prefixes minus viewer-data/ and worlds/, which M7 and M4b add). M2 shipped the
local-folder store; M4 adds the s3://<bucket> store (M4 design §4; R3). Any other scheme, and an
s3:// URI with a path, is invalid input.
"""

import os
import shutil
import tempfile
from pathlib import Path, PurePosixPath
from typing import Protocol
from urllib.parse import unquote, urlparse

from simkit.errors import InputAccessDenied, InputUnreadable, InvalidInput, MissingInput, StoreWriteFailed

WRITABLE_PREFIXES: tuple[str, ...] = ("results/", "runs/")


class Store(Protocol):
    def exists(self, key: str) -> bool: ...
    def read_bytes(self, key: str) -> bytes: ...
    def download(self, key: str, dest: Path) -> None: ...
    def put_file(self, key: str, src: Path) -> None: ...
    def put_bytes(self, key: str, data: bytes) -> None: ...


def check_key(key: str) -> str:
    p = PurePosixPath(key)
    if not key or p.is_absolute() or ".." in p.parts or "\\" in key or key.endswith("/"):
        raise InvalidInput(f"not a valid store key: {key!r}")
    return key


def check_writable(key: str, prefixes: tuple[str, ...] = WRITABLE_PREFIXES) -> str:
    check_key(key)
    if not key.startswith(prefixes):
        raise StoreWriteFailed(f"simkit may not write {key!r}: allowed prefixes are {list(prefixes)}")
    return key


class LocalStore:
    """file:// store. Writes go to a temporary name, then os.replace, so readers never see half a file."""

    def __init__(self, root: Path, writable: tuple[str, ...] = WRITABLE_PREFIXES):
        self.root = root
        self.writable = writable

    def _path(self, key: str) -> Path:
        return self.root.joinpath(*PurePosixPath(check_key(key)).parts)

    def exists(self, key: str) -> bool:
        return self._path(key).is_file()

    def read_bytes(self, key: str) -> bytes:
        path = self._path(key)
        if not path.is_file():
            raise MissingInput(f"not in store: {key}")
        return path.read_bytes()

    def download(self, key: str, dest: Path) -> None:
        path = self._path(key)
        if not path.is_file():
            raise MissingInput(f"not in store: {key}")
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, dest)

    def _atomic_write(self, key: str, write) -> None:
        check_writable(key, self.writable)
        path = self._path(key)
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=f".{path.name}.", suffix=".tmp")
            try:
                with os.fdopen(fd, "wb") as f:
                    write(f)
                os.replace(tmp, path)
            except BaseException:
                if os.path.exists(tmp):
                    os.unlink(tmp)
                raise
        except OSError as exc:
            raise StoreWriteFailed(f"cannot write {key}: {exc}") from exc

    def put_file(self, key: str, src: Path) -> None:
        def write(f):
            with open(src, "rb") as s:
                shutil.copyfileobj(s, f)

        self._atomic_write(key, write)

    def put_bytes(self, key: str, data: bytes) -> None:
        self._atomic_write(key, lambda f: f.write(data))


def _error_code(exc) -> tuple[str, int | None]:
    response = getattr(exc, "response", None) or {}
    code = str(response.get("Error", {}).get("Code", ""))
    status = response.get("ResponseMetadata", {}).get("HTTPStatusCode")
    return code, status


class S3Store:
    """s3://<bucket> store (M4 design §4). The bucket comes from the URI, the Region from AWS_REGION, the
    credentials from the task role; no account, Region or bucket literal (R3.2)."""

    def __init__(self, bucket: str, client=None, writable: tuple[str, ...] = WRITABLE_PREFIXES):
        if client is None:
            import boto3
            from botocore.config import Config

            client = boto3.client(
                "s3",
                region_name=os.environ.get("AWS_REGION") or None,
                config=Config(retries={"mode": "standard", "max_attempts": 5}),
            )
        self.bucket = bucket
        self.client = client
        self.writable = writable

    def _where(self, key: str) -> str:
        return f"s3://{self.bucket}/{key}"

    def exists(self, key: str) -> bool:
        """List rather than head: under a prefix-conditioned ListBucket, HeadObject on a missing key may
        answer 403, while ListObjectsV2 with Prefix=key carries s3:prefix (design §4)."""
        from botocore.exceptions import BotoCoreError, ClientError

        check_key(key)
        try:
            resp = self.client.list_objects_v2(Bucket=self.bucket, Prefix=key, MaxKeys=1)
        except ClientError as exc:
            code, status = _error_code(exc)
            if status == 403 or code == "AccessDenied":
                raise InputAccessDenied(f"access denied listing {self._where(key)}") from exc
            raise InputUnreadable(f"cannot list {self._where(key)}: {code or exc}") from exc
        except BotoCoreError as exc:
            raise InputUnreadable(f"cannot list {self._where(key)}: {exc}") from exc
        # The key itself sorts first among keys that start with it.
        return any(obj.get("Key") == key for obj in resp.get("Contents", []))

    def _get(self, key: str):
        from botocore.exceptions import BotoCoreError, ClientError

        check_key(key)
        try:
            return self.client.get_object(Bucket=self.bucket, Key=key)
        except ClientError as exc:
            code, status = _error_code(exc)
            if status == 404 or code in ("NoSuchKey", "404", "NotFound"):
                raise MissingInput(f"not in store: {self._where(key)}") from exc
            if status == 403 or code == "AccessDenied":
                # Without ListBucket on this prefix, S3 answers 403 for a missing key too: list to tell.
                if not self.exists(key):
                    raise MissingInput(f"not in store: {self._where(key)}") from exc
                raise InputAccessDenied(f"access denied reading {self._where(key)}") from exc
            raise InputUnreadable(f"cannot read {self._where(key)}: {code or exc}") from exc
        except BotoCoreError as exc:
            raise InputUnreadable(f"cannot read {self._where(key)}: {exc}") from exc

    def read_bytes(self, key: str) -> bytes:
        from botocore.exceptions import BotoCoreError

        body = self._get(key)["Body"]
        try:
            return body.read()
        except BotoCoreError as exc:  # botocore's retries do not cover the body stream
            raise InputUnreadable(f"reading {self._where(key)} broke off: {exc}") from exc

    def download(self, key: str, dest: Path) -> None:
        from botocore.exceptions import BotoCoreError

        body = self._get(key)["Body"]
        dest.parent.mkdir(parents=True, exist_ok=True)
        fd, tmp = tempfile.mkstemp(dir=dest.parent, prefix=f".{dest.name}.", suffix=".tmp")
        try:
            with os.fdopen(fd, "wb") as f:
                for chunk in body.iter_chunks(chunk_size=1 << 20):
                    f.write(chunk)
            os.replace(tmp, dest)
        except BotoCoreError as exc:
            if os.path.exists(tmp):
                os.unlink(tmp)
            raise InputUnreadable(f"downloading {self._where(key)} broke off: {exc}") from exc
        except BaseException:
            if os.path.exists(tmp):
                os.unlink(tmp)
            raise

    def _put(self, key: str, body) -> None:
        from botocore.exceptions import BotoCoreError, ClientError

        check_writable(key, self.writable)
        try:
            self.client.put_object(Bucket=self.bucket, Key=key, Body=body)  # one PUT: atomic per key
        except (ClientError, BotoCoreError) as exc:
            raise StoreWriteFailed(f"cannot write {self._where(key)} after the store's retries: {exc}") from exc

    def put_file(self, key: str, src: Path) -> None:
        with open(src, "rb") as f:
            self._put(key, f)

    def put_bytes(self, key: str, data: bytes) -> None:
        self._put(key, data)


def open_store(uri: str) -> Store:
    parsed = urlparse(uri)
    if parsed.scheme == "s3":
        if not parsed.netloc or parsed.path not in ("", "/") or parsed.query or parsed.fragment:
            raise InvalidInput(f"unsupported store {uri!r}: use s3://<bucket> with no path (M4 design §4)")
        return S3Store(parsed.netloc)
    if parsed.scheme != "file":
        raise InvalidInput(f"unsupported store {uri!r}: use file:///absolute/path or s3://<bucket>")
    root = Path(unquote(parsed.path))
    if parsed.netloc:  # file://host/path is not a local folder
        raise InvalidInput(f"unsupported store {uri!r}: use file:///absolute/path")
    if not root.is_dir():
        raise MissingInput(f"store root not found: {root}")
    return LocalStore(root)
