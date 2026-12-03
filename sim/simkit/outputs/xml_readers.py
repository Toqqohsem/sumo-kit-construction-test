"""Stream SUMO's XML outputs into rows keyed by the `sumo` names in outputs/schemas.py (design §7).

Every reader uses ElementTree.iterparse and clears elements as it goes: nothing loads a whole file.
Values stay strings here; normalize.py types them.
"""

import xml.etree.ElementTree as ET
from collections.abc import Iterator
from pathlib import Path

Row = dict[str, str]


def _parse_error(path: Path, exc: Exception) -> Exception:
    from simkit.errors import InconsistentOutput

    return InconsistentOutput(f"{path.name} does not parse: {exc}")


def tripinfo(path: Path) -> Iterator[Row]:
    try:
        for _, el in ET.iterparse(path):
            if el.tag == "tripinfo":
                yield dict(el.attrib)
                el.clear()
    except ET.ParseError as exc:
        raise _parse_error(path, exc) from exc


def edgedata(path: Path) -> Iterator[Row]:
    """One row per <edge> inside each <interval>."""
    try:
        interval: Row = {}
        for event, el in ET.iterparse(path, events=("start", "end")):
            if event == "start" and el.tag == "interval":
                interval = {f"interval.{k}": v for k, v in el.attrib.items()}
            elif event == "end" and el.tag == "edge":
                row = dict(interval)
                row.update({("edge.id" if k == "id" else k): v for k, v in el.attrib.items()})
                yield row
                el.clear()
            elif event == "end" and el.tag == "interval":
                el.clear()
    except ET.ParseError as exc:
        raise _parse_error(path, exc) from exc


def lane_area(path: Path) -> Iterator[Row]:
    """One row per detector <interval> (E2 output)."""
    try:
        for _, el in ET.iterparse(path):
            if el.tag == "interval":
                yield {(f"interval.{k}" if k in ("id", "begin", "end") else k): v for k, v in el.attrib.items()}
                el.clear()
    except ET.ParseError as exc:
        raise _parse_error(path, exc) from exc


def statistics(path: Path) -> Row:
    """The statistic output as one flat row: element.attribute -> value."""
    try:
        root = ET.parse(path).getroot()
    except ET.ParseError as exc:
        raise _parse_error(path, exc) from exc
    return {f"{el.tag}.{k}": v for el in root for k, v in el.attrib.items()}


def ssm_conflicts(path: Path) -> Iterator[Row]:
    """One row per SSM <conflict>, with the value and time of minTTC, maxDRAC and PET."""
    try:
        for _, el in ET.iterparse(path):
            if el.tag == "conflict":
                row = {f"conflict.{k}": v for k, v in el.attrib.items()}
                for child in el:
                    if child.tag in ("minTTC", "maxDRAC", "PET"):
                        row[f"{child.tag}.value"] = child.get("value", "")
                        row[f"{child.tag}.time"] = child.get("time", "")
                yield row
                el.clear()
    except ET.ParseError as exc:
        raise _parse_error(path, exc) from exc


def count_elements(path: Path, tag: str) -> int:
    n = 0
    for _, el in ET.iterparse(path):
        if el.tag == tag:
            n += 1
            el.clear()
    return n
