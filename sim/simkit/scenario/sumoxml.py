"""Small XML helpers for the files M5b writes and reads (design §5-§9).

Every generated file declares its XSD, because SUMO validates only files that do (M2 deviation 7). XSI and SCHEMA
equal `simkit.assemble`'s (a test checks); they live here so the hooks can import them without a cycle.
"""

import gzip
from pathlib import Path

XSI = 'xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"'
SCHEMA = "http://sumo.dlr.de/xsd/{}"


def open_root(root: str, xsd: str) -> str:
    schema = SCHEMA.format(xsd)
    return f'<?xml version="1.0" encoding="UTF-8"?>\n<{root} {XSI} xsi:noNamespaceSchemaLocation="{schema}">\n'


def fmt(v: float) -> str:
    """A number as SUMO reads it: rounded to 6 decimals, no trailing zeros, the same bytes for the same value."""
    text = f"{round(float(v), 6):.6f}".rstrip("0").rstrip(".")
    return "0" if text in ("-0", "") else text


def open_text(path: Path):
    """A route, additional or network file, gzipped or not."""
    path = Path(path)
    return gzip.open(path, "rb") if path.suffix == ".gz" else open(path, "rb")
