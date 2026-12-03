"""Write the edited copies of recorded fixtures used by the integrity and gate tests (M2 task 14).

Usage: python make_edited_fixtures.py <sim/tests/fixtures/sumo-1.28.0>
Each output file is a recorded SUMO 1.28.0 file with one edit, named for that edit. They are not SUMO output.
"""

import re
import sys
from pathlib import Path


def sub_attr(text: str, element: str, attr: str, value: str) -> str:
    # Whitespace after the name, so "<tripinfo" does not match "<tripinfo-output" in SUMO's header comment.
    pattern = re.compile(rf'(<{element}\s[^>]*\b{attr}=")[^"]*(")')
    new, n = pattern.subn(rf"\g<1>{value}\g<2>", text, count=1)
    assert n == 1, (element, attr)
    return new


def drop_first(text: str, element: str) -> str:
    pattern = re.compile(rf"\n[ \t]*<{element}\s[^>]*/>", re.S)
    new, n = pattern.subn("", text, count=1)
    assert n == 1, element
    return new


def main(fixtures: Path) -> int:
    w1 = fixtures / "w1-xml"
    out = fixtures / "edited"
    out.mkdir(exist_ok=True)
    stats = (w1 / "stats.xml").read_text(encoding="utf-8")
    edits = {
        "stats-teleports-2.xml": sub_attr(sub_attr(stats, "teleports", "total", "2"), "teleports", "jam", "2"),
        "stats-teleports-1.xml": sub_attr(sub_attr(stats, "teleports", "total", "1"), "teleports", "jam", "1"),
        "stats-waiting-10.xml": sub_attr(stats, "vehicles", "waiting", "10"),
        "stats-collisions-1.xml": sub_attr(stats, "safety", "collisions", "1"),
        "stats-inserted-0.xml": sub_attr(sub_attr(stats, "vehicles", "inserted", "0"), "vehicles", "running", "0"),
        "tripinfo-one-row-removed.xml": drop_first((w1 / "tripinfo.xml").read_text(encoding="utf-8"), "tripinfo"),
        "edgedata-one-edge-removed.xml": drop_first((w1 / "edgedata.xml").read_text(encoding="utf-8"), "edge"),
        "gate_queue-one-interval-removed.xml": drop_first((w1 / "gate_queue.xml").read_text(encoding="utf-8"),
                                                          "interval"),
    }
    parquet_log = (fixtures / "w1-parquet" / "sumo.log").read_text(encoding="utf-8")
    edits["sumo-parquet-format-warning.log"] = parquet_log + "Warning: Parquet output: column 'speed' has mixed types.\n"
    edits["sumo-teleport-warning-missing.log"] = (fixtures / "w1-overload-xml" / "sumo.log").read_text(
        encoding="utf-8").replace("Warning: Teleporting vehicle 'ov_sn.0'", "Warning: (edited out)", 1)
    for name, text in edits.items():
        (out / name).write_text(text, encoding="utf-8", newline="\n")
        print(f"wrote edited/{name}")
    return 0


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1])))
