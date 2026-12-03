"""Host-only: the committed scenarios/schema/ must equal a fresh export (R2.5)."""

from pathlib import Path

import pytest

from simkit import schema_export
from simkit.outputs.schemas import TABLES, TYPES

SCHEMA_DIR = Path(__file__).resolve().parents[3] / "scenarios" / "schema"

# Athena reserved words (DDL and DML), from https://docs.aws.amazon.com/athena/latest/ug/reserved-words.html
# (read 3 Dec 2026). A column with one of these names would need quoting in every query.
ATHENA_RESERVED = set(
    """
    ADD ALL ALTER AND ARRAY AS AUTHORIZATION BETWEEN BIGINT BINARY BOOLEAN BOTH BY CASE CAST CHAR COLUMN COMMIT
    CONF CONSTRAINT CREATE CROSS CUBE CURRENT CURRENT_CATALOG CURRENT_DATE CURRENT_PATH CURRENT_SCHEMA
    CURRENT_TIME CURRENT_TIMESTAMP CURRENT_USER CURSOR DATABASE DATE DAYOFWEEK DEALLOCATE DECIMAL DELETE
    DESCRIBE DISTINCT DIV DOUBLE DROP ELSE END ESCAPE EXCEPT EXCHANGE EXECUTE EXISTS EXTENDED EXTERNAL EXTRACT
    FALSE FETCH FIRST FLOAT FLOOR FOLLOWING FOR FOREIGN FROM FULL FUNCTION GRANT GROUP GROUPING HAVING IF IMPORT
    IN INNER INSERT INT INTEGER INTERSECT INTERVAL INTO IS JOIN JSON_ARRAY JSON_EXISTS JSON_OBJECT JSON_QUERY
    JSON_TABLE JSON_VALUE LAST LATERAL LEFT LESS LIKE LIMIT LISTAGG LOCAL LOCALTIME LOCALTIMESTAMP MACRO MAP MORE
    NATURAL NONE NORMALIZE NOT NULL NUMERIC OF ON ONLY OR ORDER OUT OUTER OVER PARTIALSCAN PARTITION PERCENT
    PRECEDING PRECISION PREPARE PRESERVE PRIMARY PROCEDURE RANGE READS RECURSIVE REDUCE REFERENCES REGEXP REVOKE
    RIGHT RLIKE ROLLBACK ROLLUP ROW ROWS SELECT SET SKIP SMALLINT START TABLE TABLESAMPLE THEN TIME TIMESTAMP TO
    TRANSFORM TRIGGER TRIM TRUE TRUNCATE UESCAPE UNBOUNDED UNION UNIQUEJOIN UNNEST UPDATE USER USING
    UTC_TIMESTAMP VALUES VARCHAR VIEWS WHEN WHERE WINDOW WITH
    """.split()
)


def test_committed_schemas_equal_fresh_export():
    if not SCHEMA_DIR.is_dir():
        pytest.skip("scenarios/schema/ is not in this checkout (inside the image)")
    expected = schema_export.render()
    committed = {
        # A Windows checkout with core.autocrlf may hold CRLF; compare content, not line endings.
        p.relative_to(SCHEMA_DIR).as_posix(): p.read_text(encoding="utf-8").replace("\r\n", "\n")
        for p in SCHEMA_DIR.rglob("*.json")
    }
    assert sorted(committed) == sorted(expected), "run: simkit schema --out scenarios/schema"
    for rel, text in expected.items():
        assert committed[rel] == text, f"{rel} is stale; run: simkit schema --out scenarios/schema"


def test_column_types_are_m1_types():
    for table in TABLES.values():
        for col in table.columns:
            assert col.type in TYPES, f"{table.table}.{col.name}: {col.type}"


def test_no_reserved_or_duplicate_column_names():
    for table in TABLES.values():
        names = table.names
        assert len(names) == len(set(names)), table.table
        assert "study_id" not in names, "study_id is the partition key, never a column"
        bad = [n for n in names if n.upper() in ATHENA_RESERVED]
        assert bad == [], f"{table.table}: Athena reserved words {bad}"


def test_sort_keys_are_columns():
    for table in TABLES.values():
        assert set(table.sort_key) <= set(table.names), table.table


def test_every_table_has_variant_id_and_units_on_numbers():
    for table in TABLES.values():
        assert table.names[0] == "variant_id"
        for col in table.columns:
            if col.type.startswith(("float", "int")) and col.name != "variant_id":
                assert col.unit, f"{table.table}.{col.name} needs a unit"
