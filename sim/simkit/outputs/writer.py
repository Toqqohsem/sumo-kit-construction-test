"""Deterministic Parquet writer (design §9; R6.2).

Every writer parameter is passed explicitly, so a library default cannot shift the bytes. A unit
test writes the same table twice and compares the files.
"""

from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

ROW_GROUP_SIZE = 1_000_000  # one row group per file up to this many rows

WRITER_OPTIONS = {
    "compression": "snappy",
    "use_dictionary": True,
    "write_statistics": True,
    "data_page_version": "1.0",
    "version": "2.6",
    "row_group_size": ROW_GROUP_SIZE,
    "write_page_index": False,
    "store_schema": True,
}


def write_table(table: pa.Table, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    pq.write_table(table, path, **WRITER_OPTIONS)
