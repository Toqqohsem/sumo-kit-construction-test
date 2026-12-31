"""workflows/sql/kpi.sql against the table schemas and the summary Lambda (M4 design §7.2; R6.4, R6.7, R6.8).

No Athena runs before the merge, so these checks are what catch a misspelt column or a missing filter.
"""

import json
import re
from pathlib import Path

import pytest

from sumo_summary import kpi

ROOT = Path(__file__).resolve().parents[3]
SQL_FILE = ROOT / "workflows" / "sql" / "kpi.sql"
TABLE_DIR = ROOT / "scenarios" / "schema" / "tables"
RUN_RECORD = ROOT / "scenarios" / "schema" / "run-record.schema.json"
TABLES = sorted(p.stem for p in TABLE_DIR.glob("*.json"))
ALL_TABLES = TABLES + ["runs"]

SQL_WORDS = set("""
select from left join on where group by order as and or not null case when then else end is like count_if count sum
max min nullif coalesce approx_percentile true false
""".split())


def sql() -> str:
    return SQL_FILE.read_text(encoding="utf-8")


def code(text: str) -> str:
    """The query without comments and string literals."""
    text = re.sub(r"--[^\n]*", "", text)
    return re.sub(r"'[^']*'", "''", text)


def columns(table: str) -> set[str]:
    if table == "runs":
        schema = json.loads(RUN_RECORD.read_text(encoding="utf-8"))
        cols = set(schema["properties"])
        cols |= set(schema["$defs"]["GateResult"]["properties"])  # quality_gate.valid
        return cols
    data = json.loads((TABLE_DIR / f"{table}.json").read_text(encoding="utf-8"))
    return {c["name"] for c in data.get("columns", data)} | {"study_id"}


def outputs() -> list[str]:
    head = code(sql()).split("\nFROM runs r", 1)[0]
    return [m.group(1) for m in re.finditer(r"(?:\bAS\s+|\.)(\w+),?\s*$", head, re.MULTILINE)]


def test_every_column_the_summary_reads_is_an_output():
    out = set(outputs())
    needed = {"variant_id", "valid", "background_delay_s", "background_unfinished", "delivery_trips",
              "delivery_unfinished", "max_gate_queue_m", "teleports", "vehicles_waiting", *kpi.DELIVERY_KPIS}
    assert needed <= out, needed - out


def test_every_identifier_is_a_known_column_alias_table_or_sql_word():
    text = code(sql())
    aliases = set(re.findall(r"\bAS\s+(\w+)", text)) | {"r", "t", "e", "g", "s", "c", "n"}
    known = set(ALL_TABLES) | aliases | SQL_WORDS
    for table in ALL_TABLES:
        known |= columns(table)
    unknown = {w for w in re.findall(r"\b[a-z_][a-z0-9_]*\b", text, flags=re.IGNORECASE) if w.lower() not in known}
    assert not unknown, f"not a column of any table, nor an alias or SQL word: {sorted(unknown)}"


@pytest.mark.parametrize("table", TABLES)
def test_each_table_block_reads_only_its_own_columns(table):
    text = code(sql())
    found = re.search(rf"FROM {table}\s+WHERE study_id = \?", text)
    assert found, f"no subquery over {table} with its own study filter"
    block = text[text.rfind("SELECT", 0, found.start()):found.start()]  # the nearest SELECT before it
    words = set(re.findall(r"\b[a-z_][a-z0-9_]*\b", block))
    aliases = set(re.findall(r"\bAS\s+(\w+)", block, flags=re.IGNORECASE))
    stray = words - columns(table) - aliases - SQL_WORDS
    assert not stray, f"{table}: {sorted(stray)}"


def test_outermost_from_is_runs():
    depth, outer = 0, []
    for ch in code(sql()):
        depth += ch == "("
        depth -= ch == ")"
        outer.append(ch if depth == 0 else " ")
    froms = re.findall(r"\bFROM\s+(\w+)", "".join(outer))
    assert froms == ["runs"]


def test_a_coalesced_row_count_for_every_table():
    for table in TABLES:
        assert re.search(rf"coalesce\(\w\.n, 0\) AS rows_{table}\b", sql()), table


def test_every_table_reference_has_its_own_study_filter_and_there_is_no_other_marker():
    text = code(sql())
    references = re.findall(r"\bFROM\s+(\w+)", text)
    assert sorted(references) == sorted(ALL_TABLES)
    assert text.count("?") == len(references) == 6
    assert len(re.findall(r"study_id = \?", text)) == 6
    assert "?" not in re.sub(r"study_id = \?", "", sql())  # none in comments either
