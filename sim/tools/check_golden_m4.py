"""M4 task 13: repeat design §14's local run inside the simulation image; exit non-zero on any difference.

Run by sim/tools/check_golden_m4.sh in `simkit:ci`, with the repository mounted read-only and no network:
    python /w/sim/tools/check_golden_m4.py /w

It builds a golden store, expands the golden studies with `simkit expand`, runs every variant with
`simkit run --store file://...`, and checks what design §14 records: validity and exit codes, row counts
against the Parquet files, the twin study's byte-identical tables, the tripinfo counts, and the SUMO case
showing that timeLoss leaves out departDelay.
"""

import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

import pyarrow.parquet as pq

ROOT = Path(sys.argv[1] if len(sys.argv) > 1 else "/w")
WORK = Path("/tmp/m4check")
STORE = WORK / "store"
STUDIES = ("golden-m4", "golden-m4-twin", "golden-m4-redrive", "golden-m4-overload")
problems: list[str] = []


def expect(ok: bool, what: str) -> None:
    print(f"{'PASS' if ok else 'FAIL'}  {what}")
    if not ok:
        problems.append(what)


def sh(*args: str, check: bool = True) -> subprocess.CompletedProcess:
    return subprocess.run(args, capture_output=True, text=True, check=check)


def record(study: str, vid: str) -> dict | None:
    p = STORE / f"runs/study_id={study}/{vid}.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.is_file() else None


def parquet(study: str, table: str, vid: str) -> Path:
    return STORE / f"results/{table}/study_id={study}/{vid}.parquet"


def diff_paths(a, b, path="") -> list[str]:
    if isinstance(a, dict) and isinstance(b, dict):
        out = []
        for k in sorted(set(a) | set(b)):
            out += diff_paths(a.get(k), b.get(k), f"{path}.{k}" if path else k)
        return out
    return [] if a == b else [path]


# ---------------------------------------------------------------- store, expansion and runs
shutil.rmtree(WORK, ignore_errors=True)
sh("bash", str(ROOT / "sim/tools/golden_store.sh"), str(STORE))
variants: dict[str, list[dict]] = {}
for study in STUDIES:
    out = STORE / f"studies/{study}/variants.jsonl"
    out.parent.mkdir(parents=True, exist_ok=True)
    sh("simkit", "expand", "--spec", str(ROOT / f"scenarios/studies/{study}.yaml"), "--out", str(out))
    variants[study] = [json.loads(line) for line in out.read_text(encoding="utf-8").splitlines()]

codes: dict[tuple[str, str], int] = {}
for study, runs in variants.items():
    for v in runs:
        vid = v["variant_id"]
        r = sh("simkit", "run", "--store", STORE.as_uri(), "--study-id", study, "--variant-id", vid,
               "--workdir", str(WORK / "w" / study / vid), check=False)
        codes[(study, vid)] = r.returncode
        rec = record(study, vid)
        valid = rec["quality_gate"]["valid"] if rec else None
        closures = [c["enabled"] for c in v["closures"]]
        print(f"{study} {vid} seed {v['seed']} closures {closures}: exit {r.returncode}, valid {valid}")

# ---------------------------------------------------------------- design §14 expectations
for v in variants["golden-m4"]:
    rec = record("golden-m4", v["variant_id"])
    expect(codes[("golden-m4", v["variant_id"])] == 0 and rec is not None and rec["quality_gate"]["valid"],
           f"golden-m4 seed {v['seed']} exits 0 and is valid")
for v in variants["golden-m4-redrive"]:
    on = v["closures"][0]["enabled"]
    rec = record("golden-m4-redrive", v["variant_id"])
    code = codes[("golden-m4-redrive", v["variant_id"])]
    if on:
        expect(code == 2 and rec is None, f"golden-m4-redrive seed {v['seed']} closure on exits 2 with no record")
    else:
        expect(code == 0 and rec is not None and rec["quality_gate"]["valid"],
               f"golden-m4-redrive seed {v['seed']} closure off exits 0 and is valid")
for v in variants["golden-m4-overload"]:
    rec = record("golden-m4-overload", v["variant_id"])
    expect(codes[("golden-m4-overload", v["variant_id"])] == 0 and rec is not None
           and not rec["quality_gate"]["valid"], f"golden-m4-overload seed {v['seed']} completes and is invalid")

for study, runs in variants.items():
    for v in runs:
        rec = record(study, v["variant_id"])
        if rec is None:
            continue
        for table, info in rec["tables"].items():
            rows = pq.read_metadata(parquet(study, table, v["variant_id"])).num_rows
            expect(rows == info["rows"], f"{study} {v['variant_id']} {table}: record rows {info['rows']} = Parquet {rows}")
        expect("conflicts" not in rec["tables"], f"{study} {v['variant_id']}: no conflicts table with SSM off")

for v in variants["golden-m4"]:
    vid = v["variant_id"]
    a, b = record("golden-m4", vid), record("golden-m4-twin", vid)
    for table in a["tables"]:
        same = hashlib.sha256(parquet("golden-m4", table, vid).read_bytes()).digest() == hashlib.sha256(
            parquet("golden-m4-twin", table, vid).read_bytes()).digest()
        expect(same, f"twin {vid} {table}: byte-identical Parquet")
    diffs = sorted({p if not p.startswith("timing") else "timing" for p in diff_paths(a, b)})
    allowed = {"study_id", "variant.study_id", "timing"} | {f"tables.{t}.key" for t in a["tables"]}
    print(f"twin {vid}: record fields that differ: {diffs}")
    expect(set(diffs) <= allowed and {"study_id", "variant.study_id"} <= set(diffs),
           f"twin {vid}: records differ only in study_id, variant.study_id, tables.<t>.key and timing")


def tripinfo_counts(study: str, seed: int) -> dict:
    vid = next(v["variant_id"] for v in variants[study] if v["seed"] == seed)
    t = pq.read_table(parquet(study, "tripinfo", vid)).to_pylist()
    counts = {"rows": len(t), "unfinished": sum(1 for r in t if not r["finished"])}
    for col in ("vtype", "depart_delay", "time_loss"):
        counts[f"null_{col}"] = sum(1 for r in t if r[col] is None)
    print(f"{study} seed {seed} tripinfo: {counts}")
    return counts


w1 = tripinfo_counts("golden-m4", 1)
expect(w1 == {"rows": 113, "unfinished": 8, "null_vtype": 0, "null_depart_delay": 0, "null_time_loss": 0},
       "golden-m4 seed 1 tripinfo: 113 rows, 8 unfinished, no null vtype, depart_delay or time_loss")
ov = tripinfo_counts("golden-m4-overload", 1)
expect((ov["rows"], ov["unfinished"]) == (128, 124), "golden-m4-overload seed 1 tripinfo: 128 rows, 124 unfinished")

# ---------------------------------------------------------------- SUMO 1.28: timeLoss leaves out departDelay
case = WORK / "timeloss"
case.mkdir(parents=True)
(case / "r.rou.xml").write_text("""<routes>
  <route id="r" edges="A0B0 B0C0"/>
  <vehicle id="blocker" route="r" depart="0" departPos="10" departSpeed="0">
    <stop lane="A0B0_0" endPos="12" duration="60"/>
  </vehicle>
  <vehicle id="late" route="r" depart="1" departPos="base" departSpeed="0"/>
  <vehicle id="free" route="r" depart="300" departPos="base" departSpeed="0"/>
</routes>
""", encoding="utf-8")
sh("netgenerate", "--grid", "--grid.x-number", "3", "--grid.y-number", "1", "--grid.length", "500",
   "--default.lanenumber", "1", "--no-turnarounds", "true", "-o", str(case / "n.net.xml"))
sh("sumo", "-n", str(case / "n.net.xml"), "-r", str(case / "r.rou.xml"), "--tripinfo-output", str(case / "ti.xml"),
   "--no-step-log", "--duration-log.disable", "--end", "600")
import xml.etree.ElementTree as ET  # noqa: E402

trips = {t.get("id"): t for t in ET.parse(case / "ti.xml").getroot().iter("tripinfo")}
for vid in ("blocker", "late", "free"):
    t = trips[vid]
    print(f"timeLoss case {vid}: depart {t.get('depart')} departDelay {t.get('departDelay')} "
          f"duration {t.get('duration')} timeLoss {t.get('timeLoss')}")
late, free = trips["late"], trips["free"]
expect(float(late.get("departDelay")) >= 60 and float(late.get("timeLoss")) < 20,
       "the held vehicle's timeLoss is well below its departDelay: timeLoss leaves out departDelay")
expect(abs(float(late.get("timeLoss")) - float(free.get("timeLoss"))) < 5,
       "the held vehicle loses about as much time on the road as the free one")

print()
print("ALL PASS" if not problems else f"{len(problems)} FAILED:\n  " + "\n  ".join(problems))
sys.exit(1 if problems else 0)
