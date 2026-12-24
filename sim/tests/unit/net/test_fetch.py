"""`simkit net fetch` (M3 design §1; R2.1, R8.2). No network: file:// URLs, canned https replies, a socket guard."""

import hashlib
import http.client
import io
import json
import socket
import urllib.request

import pytest

from simkit import cli
from simkit.errors import InvalidInput, MissingInput
from simkit.net import osm


def test_fetch_writes_the_file_and_its_record(tmp_path):
    src = tmp_path / "src" / "region-latest.osm.pbf"
    src.parent.mkdir()
    src.write_bytes(b"pretend pbf bytes")
    out = tmp_path / "osm"
    f = osm.fetch(src.as_uri(), out)
    assert f.path == out / "region-latest.osm.pbf" and f.path.read_bytes() == b"pretend pbf bytes"
    assert f.sha256 == hashlib.sha256(b"pretend pbf bytes").hexdigest() and f.size_bytes == 17
    record = json.loads((out / "region-latest.osm.pbf.fetch.json").read_text(encoding="utf-8"))
    assert record["sha256"] == f.sha256 and record["url"] == src.as_uri()
    assert not list(out.glob("*.part"))


def test_fetch_never_replaces_an_extract(tmp_path):
    src = tmp_path / "x.osm.pbf"
    src.write_bytes(b"first")
    out = tmp_path / "osm"
    osm.fetch(src.as_uri(), out)
    src.write_bytes(b"second")
    with pytest.raises(InvalidInput, match="exists"):
        osm.fetch(src.as_uri(), out)
    assert (out / "x.osm.pbf").read_bytes() == b"first"


@pytest.mark.parametrize("url", ["http://example.invalid/x.osm.pbf", "https://example.invalid/x.osm"])
def test_fetch_refuses_other_schemes_and_names(tmp_path, url):
    with pytest.raises(InvalidInput):
        osm.fetch(url, tmp_path)


def test_a_failed_download_leaves_no_part_file(tmp_path):
    missing = tmp_path / "gone.osm.pbf"
    with pytest.raises(MissingInput):
        osm.fetch(missing.as_uri(), tmp_path / "osm")
    assert not list((tmp_path / "osm").glob("*"))


# ---------------------------------------------------------------- https, with no network

EXTRACT_URL = "https://example.invalid/region-latest.osm.pbf"  # .invalid never resolves (RFC 2606)


class CannedSocket:
    """All that `http.client.HTTPResponse` asks of its socket: one `makefile("rb")` to read the reply from."""

    def __init__(self, raw: bytes):
        self.raw = raw

    def makefile(self, mode):
        assert mode == "rb"
        return io.BytesIO(self.raw)


def canned_https_response(header_lines: list[str], body: bytes) -> http.client.HTTPResponse:
    """Python's own response class reading canned bytes, built the way `HTTPConnection.getresponse` builds it.

    The header lines and the body go in as given, so a body may be shorter than its `Content-Length` says.
    What `read` then returns is Python's doing, not this helper's: it has no `read` of its own.
    """
    head = "".join(f"{line}\r\n" for line in ["HTTP/1.1 200 OK", *header_lines])
    resp = http.client.HTTPResponse(CannedSocket(head.encode("ascii") + b"\r\n" + body), method="GET")
    resp.begin()
    return resp


def serve(monkeypatch, response) -> list[str]:
    """Replace `urllib.request.urlopen` by a function that hands out `response`. Returns the URLs it was asked for."""
    asked = []

    def urlopen(req, timeout=None):
        asked.append(req.full_url)
        return response

    monkeypatch.setattr(urllib.request, "urlopen", urlopen)
    return asked


@pytest.fixture
def no_network(monkeypatch):
    """A call to one of the three socket functions patched below fails the test, even where the code catches errors.

    `fetch` turns OSError and HTTPException into MissingInput, which the refusal tests below expect. So the
    guard raises AssertionError instead, and the attempts are checked once more when the test is over.
    """
    attempts = []

    def refuse(what):
        def guard(*args, **kwargs):
            attempts.append((what, args, kwargs))
            raise AssertionError(f"a test reached for the network: {what}{args}")

        return guard

    monkeypatch.setattr(socket, "getaddrinfo", refuse("socket.getaddrinfo"))
    monkeypatch.setattr(socket, "create_connection", refuse("socket.create_connection"))
    monkeypatch.setattr(socket.socket, "connect", refuse("socket.socket.connect"))
    yield attempts
    assert attempts == [], f"a test reached for the network: {attempts}"


def tree(root) -> list[str]:
    """Every folder and file under `root`, as sorted relative paths."""
    return sorted(p.relative_to(root).as_posix() for p in root.rglob("*"))


def test_an_https_download_shorter_than_its_content_length_is_refused(tmp_path, monkeypatch, no_network):
    body = b"pretend pbf bytes"
    sent = body[:10]  # the connection ends early; Python's reader reports that as a normal end
    asked = serve(monkeypatch, canned_https_response([f"Content-Length: {len(body)}"], sent))
    with pytest.raises(MissingInput) as refusal:
        osm.fetch(EXTRACT_URL, tmp_path / "osm")
    assert refusal.value.exit_code == 3
    assert f"is incomplete: {len(sent)} bytes, Content-Length {len(body)}" in str(refusal.value)
    assert asked == [EXTRACT_URL]
    assert tree(tmp_path) == ["osm"]  # the folder fetch made, holding no .part file, no extract and no record


def test_a_complete_https_download_is_written_with_its_record(tmp_path, monkeypatch, no_network):
    body = b"pretend pbf bytes" * 70_000
    assert len(body) > 1 << 20  # more than one read of fetch's loop, so size and hash add up across reads
    asked = serve(monkeypatch, canned_https_response([f"Content-Length: {len(body)}"], body))
    out = tmp_path / "osm"
    f = osm.fetch(EXTRACT_URL, out)
    assert asked == [EXTRACT_URL]
    sha256 = hashlib.sha256(body).hexdigest()
    assert f.path == out / "region-latest.osm.pbf" and f.path.stat().st_size == len(body)
    assert hashlib.sha256(f.path.read_bytes()).hexdigest() == sha256  # the bytes, without a megabyte in a failure
    assert (f.url, f.sha256, f.size_bytes) == (EXTRACT_URL, sha256, len(body))
    record = json.loads((out / "region-latest.osm.pbf.fetch.json").read_text(encoding="utf-8"))
    assert {k: record.get(k) for k in ("url", "file", "sha256", "size_bytes")} == {
        "url": EXTRACT_URL, "file": "region-latest.osm.pbf", "sha256": sha256, "size_bytes": len(body)}
    assert tree(tmp_path) == ["osm", "osm/region-latest.osm.pbf", "osm/region-latest.osm.pbf.fetch.json"]


def test_today_an_https_download_without_content_length_is_refused(tmp_path, monkeypatch, no_network):
    # Pins what fetch does today and decides nothing. Design §1 names only a download shorter than its
    # Content-Length; the code also refuses a complete one whose response declares no length.
    body = b"pretend pbf bytes"
    asked = serve(monkeypatch, canned_https_response(["Connection: close"], body))
    with pytest.raises(MissingInput) as refusal:
        osm.fetch(EXTRACT_URL, tmp_path / "osm")
    assert refusal.value.exit_code == 3
    assert f"is incomplete: {len(body)} bytes, Content-Length None" in str(refusal.value)
    assert asked == [EXTRACT_URL]
    assert tree(tmp_path) == ["osm"]


def test_the_command_exits_3_on_a_short_https_download_and_says_why(tmp_path, monkeypatch, no_network, capsys):
    body = b"pretend pbf bytes"
    sent = body[:10]
    asked = serve(monkeypatch, canned_https_response([f"Content-Length: {len(body)}"], sent))
    assert cli.main(["net", "fetch", "--url", EXTRACT_URL, "--out", str(tmp_path / "osm")]) == 3
    line = json.loads(capsys.readouterr().err.strip().splitlines()[-1])
    assert {k: line.get(k) for k in ("event", "command", "exit_code", "class")} == {
        "event": "command_failed", "command": "net fetch", "exit_code": 3, "class": "missing_input"}
    # The exit code alone would not tell: were the short file accepted, the command would go on to osmium, and
    # where osmium is not installed, as in the host test image, "osmium is not runnable" is exit code 3 as well.
    assert f"is incomplete: {len(sent)} bytes, Content-Length {len(body)}" in line["reason"]
    assert asked == [EXTRACT_URL]
    assert tree(tmp_path) == ["osm"]


GUARDED_ADDRESS = ("example.invalid", 443)  # EXTRACT_URL's host, and the https port


def reach_by_getaddrinfo():
    socket.getaddrinfo(*GUARDED_ADDRESS)


def reach_by_create_connection():
    socket.create_connection(GUARDED_ADDRESS)


def reach_by_connect():
    with socket.socket() as sock:  # closed on the way out, so no unclosed-socket warning is left
        sock.connect(GUARDED_ADDRESS)


@pytest.mark.parametrize(
    ("reach", "guarded", "arguments"),
    [
        (reach_by_getaddrinfo, "socket.getaddrinfo", GUARDED_ADDRESS),
        (reach_by_create_connection, "socket.create_connection", (GUARDED_ADDRESS,)),
        (reach_by_connect, "socket.socket.connect", (GUARDED_ADDRESS,)),
    ],
    ids=["getaddrinfo", "create_connection", "connect"],
)
def test_the_guard_stops_each_network_call_and_fetch_does_not_report_it_as_a_refused_download(
    tmp_path, monkeypatch, no_network, reach, guarded, arguments
):
    # urlopen is replaced here as in every https test, by a function that reaches for the network itself, once
    # for each call the guard covers. Python's own urlopen reaches socket.create_connection first: a probe kept
    # outside the repository measured that, and its output is in docs/60 (ticket #37, probe P7).
    asked = []

    def urlopen(req, timeout=None):
        asked.append(req.full_url)
        reach()
        pytest.fail("the guard let a network call through")  # not reached as long as the guard raises

    monkeypatch.setattr(urllib.request, "urlopen", urlopen)
    with pytest.raises(AssertionError, match="a test reached for the network"):  # not MissingInput
        osm.fetch(EXTRACT_URL, tmp_path / "osm")
    assert asked == [EXTRACT_URL]
    assert len(no_network) == 1
    what, args, kwargs = no_network[0]
    called_with = tuple(a for a in args if not isinstance(a, socket.socket))  # connect's first argument is its socket
    assert (what, called_with, kwargs) == (guarded, arguments, {})
    assert tree(tmp_path) == ["osm"]
    # The attempt above was made on purpose. Clear its record, or the fixture's teardown check fails this test.
    no_network.clear()
