"""Store: the bucket layout, behind one protocol (design §4.2; R2.6, R5.7).

Keys mirror FS › Architecture › Storage layout. simkit may write only under results/ and runs/
(the task role's write prefixes minus viewer-data/ and worlds/, which M7 and M4b add). M2 ships the
local-folder store; the s3:// store is out of scope (OQ-3) and any other scheme is invalid input.
"""

import os
import shutil
import tempfile
from pathlib import Path, PurePosixPath
from typing import Protocol
from urllib.parse import unquote, urlparse

from simkit.errors import InvalidInput, MissingInput, StoreWriteFailed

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


def open_store(uri: str) -> Store:
    parsed = urlparse(uri)
    if parsed.scheme != "file":
        raise InvalidInput(f"unsupported store {uri!r}: only file:// is available in M2 (OQ-3)")
    root = Path(unquote(parsed.path))
    if parsed.netloc:  # file://host/path is not a local folder
        raise InvalidInput(f"unsupported store {uri!r}: use file:///absolute/path")
    if not root.is_dir():
        raise MissingInput(f"store root not found: {root}")
    return LocalStore(root)
