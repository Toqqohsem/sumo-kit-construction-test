"""JSON-lines logs (design §11; R8.4).

Every line carries ts, level, event, study_id, variant_id and image_digest. Exactly one
run_completed (or run_failed) line per run. Never XML, never table rows: string values are cut to
one line, and anything that looks like markup is refused.
"""

import json
import re
import sys
from datetime import UTC, datetime
from typing import Any, TextIO

_MARKUP = re.compile(r"<[A-Za-z/!?]")


def _safe(value: Any) -> Any:
    if isinstance(value, str):
        line = value.replace("\r", " ").replace("\n", " ")
        return _MARKUP.sub(lambda m: "‹" + m.group(0)[1:], line)[:2000]
    if isinstance(value, list):
        return [_safe(v) for v in value]
    if isinstance(value, dict):
        return {k: _safe(v) for k, v in value.items()}
    return value


class JsonLogger:
    def __init__(self, study_id: str, variant_id: str, image_digest: str = "pending", stream: TextIO | None = None):
        self.study_id = study_id
        self.variant_id = variant_id
        self.image_digest = image_digest
        self.stream = stream or sys.stdout

    def event(self, event: str, level: str = "info", **fields: Any) -> dict:
        line = {
            "ts": datetime.now(UTC).isoformat(timespec="milliseconds").replace("+00:00", "Z"),
            "level": level,
            "event": event,
            "study_id": self.study_id,
            "variant_id": self.variant_id,
            "image_digest": self.image_digest,
        }
        line.update({k: _safe(v) for k, v in fields.items()})
        self.stream.write(json.dumps(line, ensure_ascii=False, separators=(",", ":")) + "\n")
        self.stream.flush()
        return line
