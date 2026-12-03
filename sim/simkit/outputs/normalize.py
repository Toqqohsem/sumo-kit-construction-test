"""Rows to fixed-schema Arrow tables (design §7, §9; R5.2, R5.3, R6; D7, D9).

- Every column of the schema is present, typed, in schema order, whatever SUMO wrote.
- SUMO's "no value" forms become null: an absent attribute, an empty string, "NA", and the -1
  sentinel of columns marked with one. edgeData's teleported and vaporized are 0 when absent.
- Floats are rounded to the run config's decimals on both output paths, so XML and Parquet agree.
- Rows are sorted by the table's sort key.
"""

import math
from collections.abc import Iterable

import pyarrow as pa

from simkit.errors import InconsistentOutput
from simkit.outputs.schemas import Column, TableSchema

ARROW = {"string": pa.string(), "int64": pa.int64(), "int32": pa.int32(), "float64": pa.float64(),
         "float32": pa.float32(), "bool": pa.bool_()}
ZERO_WHEN_ABSENT = {("edgedata", "teleported"), ("edgedata", "vaporized")}


def arrow_schema(table: TableSchema) -> pa.Schema:
    return pa.schema([pa.field(c.name, ARROW[c.type], nullable=c.nullable) for c in table.columns])


def _value(table: TableSchema, col: Column, raw: object, decimals: int):
    if raw is None or raw == "" or raw == "NA":
        return 0 if (table.table, col.name) in ZERO_WHEN_ABSENT else None
    try:
        if col.type == "string":
            return str(raw)
        if col.type == "bool":
            return bool(raw) if not isinstance(raw, str) else raw.lower() in ("1", "true")
        number = float(raw)
    except (TypeError, ValueError) as exc:
        raise InconsistentOutput(f"{table.table}.{col.name}: cannot read {raw!r}") from exc
    if math.isnan(number):
        return None
    if col.sentinel is not None and number == col.sentinel:
        return None
    if col.type in ("int64", "int32"):
        if number != int(number):
            raise InconsistentOutput(f"{table.table}.{col.name}: {raw!r} is not an integer")
        return int(number)
    return round(number, decimals)


def normalize(
    table: TableSchema,
    rows: Iterable[dict[str, object]],
    variant_id: str,
    decimals: int,
    detector_gate: dict[str, str] | None = None,
) -> pa.Table:
    columns: dict[str, list] = {c.name: [] for c in table.columns}
    for raw in rows:
        for col in table.columns:
            if col.name == "variant_id":
                value = variant_id
            elif table.table == "tripinfo" and col.name == "finished":
                arrival = raw.get("arrival")
                value = arrival is not None and arrival != "" and float(arrival) != -1  # D7
            elif table.table == "gate_queue" and col.name == "gate":
                value = (detector_gate or {}).get(str(raw.get("interval.id")))
            else:
                value = _value(table, col, raw.get(col.sumo) if col.sumo else None, decimals)
            if value is None and not col.nullable:
                raise InconsistentOutput(f"{table.table}.{col.name} is required but SUMO wrote no value")
            columns[col.name].append(value)
    result = pa.table(columns, schema=arrow_schema(table))
    if result.num_rows:
        result = result.sort_by([(k, "ascending") for k in table.sort_key])
    return result
