import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

import pytest

from simkit import provenance
from simkit.errors import MissingInput

METADATA = Path(__file__).resolve().parents[1] / "fixtures" / "ecs-task-metadata-v4.json"


@pytest.fixture
def metadata_endpoint():
    """Serve the documented container-metadata shape on localhost, like ${ECS_CONTAINER_METADATA_URI_V4}."""
    body = METADATA.read_bytes()

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):  # noqa: N802
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *args):
            pass

    server = HTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{server.server_port}"
    server.shutdown()


def test_sumo_version_from_binary(fake_sumo):
    assert provenance.sumo_version() == "1.28.0"


def test_sumo_version_missing_binary():
    from simkit.errors import SumoFailed

    with pytest.raises(SumoFailed):
        provenance.sumo_version("no-such-sumo-binary")


def test_digest_from_ecs_metadata(metadata_endpoint):
    expected = json.loads(METADATA.read_text())["ImageID"]
    d = provenance.image_digest({provenance.ECS_ENV: metadata_endpoint})
    assert (d.digest, d.source, d.warnings) == (expected, "ecs-metadata", [])


def test_env_digest_ignored_on_ecs(metadata_endpoint):  # D8
    d = provenance.image_digest({provenance.ECS_ENV: metadata_endpoint, provenance.DIGEST_ENV: "sha256:" + "0" * 64})
    assert d.source == "ecs-metadata" and d.digest != "sha256:" + "0" * 64
    assert d.warnings and "ignored" in d.warnings[0]


def test_unreadable_endpoint_exits_3():
    with pytest.raises(MissingInput) as exc:
        provenance.image_digest({provenance.ECS_ENV: "http://127.0.0.1:9/v4/none"}, timeout_s=0.5)
    assert exc.value.exit_code == 3


def test_off_ecs_env_digest():
    d = provenance.image_digest({provenance.DIGEST_ENV: "local"})
    assert (d.digest, d.source) == ("local", "env")


def test_off_ecs_unknown_with_warning():
    d = provenance.image_digest({})
    assert (d.digest, d.source) == ("unknown", "unknown") and d.warnings
