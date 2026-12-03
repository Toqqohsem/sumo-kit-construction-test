"""Row hash (design §9; R6.1).

SHA-256 over the rows in sort-key order, one line per row:
json.dumps([values in schema column order], separators=(",", ":"), ensure_ascii=True, allow_nan=False),
lines joined with "\n". Floats serialise through Python's shortest round-trip repr; NaN is stored as null.
"""

import hashlib
import json
import math

import pyarrow as pa


def _clean(v):
    if isinstance(v, float) and math.isnan(v):
        return None
    return v


def row_hash(table: pa.Table) -> str:
    h = hashlib.sha256()
    names = table.column_names
    for i, row in enumerate(table.to_pylist()):
        line = json.dumps([_clean(row[n]) for n in names], separators=(",", ":"), ensure_ascii=True, allow_nan=False)
        h.update((("\n" if i else "") + line).encode("ascii"))
    return h.hexdigest()
