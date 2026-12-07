"""M2's row hash, streamed over a Parquet file in file order (M5a design §9; R4.4).

The definition is `simkit.outputs.rowhash.row_hash`: SHA-256 over one JSON line per row, values in schema column
order, lines joined by "\n". Here it runs over batches of 65,536 rows, carrying the join across batches, so a district
of millions of rows never sits in memory as Python objects at once.
"""

import hashlib
import json
from pathlib import Path

from simkit.outputs.rowhash import _clean

BATCH_ROWS = 65_536


class RowHasher:
    def __init__(self, names: list[str]):
        self.names = list(names)
        self.h = hashlib.sha256()
        self.rows = 0

    def update(self, batch) -> None:
        for row in batch.to_pylist():
            line = json.dumps([_clean(row[n]) for n in self.names], separators=(",", ":"), ensure_ascii=True,
                              allow_nan=False)
            self.h.update((("\n" if self.rows else "") + line).encode("ascii"))
            self.rows += 1

    def hexdigest(self) -> str:
        return self.h.hexdigest()


def file_row_hash(path: Path) -> tuple[str, int]:
    """(row hash, rows) of a Parquet file, over its rows in file order."""
    import pyarrow.parquet as pq

    f = pq.ParquetFile(path)
    hasher = RowHasher(f.schema_arrow.names)
    for batch in f.iter_batches(batch_size=BATCH_ROWS):
        hasher.update(batch)
    return hasher.hexdigest(), hasher.rows
