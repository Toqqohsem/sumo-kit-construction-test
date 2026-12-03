"""Run the synthetic benchmark and print the measurements (M2 task 19, design §14; R11).

Usage (inside the simulation image): python run_bench.py <dir built by build_bench.sh>
Four settings, three runs each, every run in its own fresh Python process so one setting's peak memory
cannot leak into the next. Reports medians of wall time per simulated hour, real-time factor and peak
memory, plus XML-to-Parquet conversion time. Sublane points come from SUMO's default motorcycle width
(0.9 m, task 6 check h) and half of it: measurement points, not a chosen value (OQ-6).
"""

import json
import statistics
import subprocess
import sys
import tempfile
import time
import xml.etree.ElementTree as ET
from pathlib import Path

SIM_S = 3600
RUNS = 3
SETTINGS = {
    "sublane off": [],
    "sublane 0.9 m": ["--lateral-resolution", "0.9"],
    "sublane 0.45 m": ["--lateral-resolution", "0.45"],
    "SSM on every vehicle": ["--device.ssm.probability", "1", "--device.ssm.measures", "TTC DRAC PET",
                             "--device.ssm.file", "conflicts.xml"],
}
MEASURE = (
    "import resource, subprocess, sys, time\n"
    "t = time.monotonic(); r = subprocess.run(sys.argv[1:], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)\n"
    "print(time.monotonic() - t, resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss, r.returncode)\n"
)


def one_run(bench: Path, extra: list[str], work: Path) -> tuple[float, float]:
    (work / "edgedata.add.xml").write_text(
        '<additional><edgeData id="e" file="edgedata.xml" period="300"/></additional>\n')
    cmd = ["sumo", "-n", str(bench / "bench.net.xml"), "-r", str(bench / "trips.rou.xml"), "-a", "edgedata.add.xml",
           "--begin", "0", "--end", str(SIM_S), "--seed", "42", "--no-step-log", "true",
           "--tripinfo-output", "tripinfo.xml", "--tripinfo-output.write-unfinished", "true",
           "--statistic-output", "stats.xml", *extra]
    out = subprocess.run([sys.executable, "-c", MEASURE, *cmd], cwd=work, capture_output=True, text=True, check=True)
    wall, rss_kb, code = out.stdout.split()
    if code != "0":
        raise SystemExit(f"sumo failed ({code}) for {extra}")
    return float(wall), int(rss_kb) / 1024


def conversion_seconds(work: Path) -> float:
    from simkit.outputs import xml_readers
    from simkit.outputs.normalize import normalize
    from simkit.outputs.schemas import TABLES
    from simkit.outputs.writer import write_table

    start = time.monotonic()
    for name, rows in (("tripinfo", xml_readers.tripinfo(work / "tripinfo.xml")),
                       ("edgedata", xml_readers.edgedata(work / "edgedata.xml")),
                       ("stats", [xml_readers.statistics(work / "stats.xml")])):
        write_table(normalize(TABLES[name], rows, "0" * 12, 2), work / f"{name}.parquet")
    return time.monotonic() - start


def main(bench: Path) -> int:
    meta = json.loads((bench / "bench.json").read_text())
    print(f"benchmark: {meta}")
    results = {}
    for label, extra in SETTINGS.items():
        walls, rss = [], []
        for i in range(RUNS):
            with tempfile.TemporaryDirectory() as tmp:
                w, m = one_run(bench, extra, Path(tmp))
                walls.append(w)
                rss.append(m)
                if label == "sublane off" and i == 0:
                    root = ET.parse(Path(tmp) / "stats.xml").getroot()
                    v, t = root.find("vehicles").attrib, root.find("teleports").attrib
                    print(f"  base run: inserted {v['inserted']}, waiting {v['waiting']}, teleports {t['total']}")
                    conv = [conversion_seconds(Path(tmp)) for _ in range(RUNS)]
                    results["xml_to_parquet_s"] = round(statistics.median(conv), 2)
        wall = statistics.median(walls)
        results[label] = {
            "wall_s_per_sim_hour": round(wall * 3600 / SIM_S, 1),
            "real_time_factor": round(SIM_S / wall, 1),
            "peak_rss_mb": round(statistics.median(rss), 1),
            "runs_wall_s": [round(x, 1) for x in walls],
        }
        print(f"{label:22} wall/sim-hour {results[label]['wall_s_per_sim_hour']:7.1f} s  "
              f"RTF {results[label]['real_time_factor']:6.1f}  peak RSS {results[label]['peak_rss_mb']:7.1f} MB  "
              f"runs {results[label]['runs_wall_s']}")
    base = results["sublane off"]["wall_s_per_sim_hour"]
    for label in SETTINGS:
        if label != "sublane off":
            print(f"overhead vs sublane off, {label}: {results[label]['wall_s_per_sim_hour'] / base:.2f}x")
    print(f"XML-to-Parquet conversion (tripinfo, edgedata, stats), median of {RUNS}: {results['xml_to_parquet_s']} s")
    print(json.dumps(results))
    return 0


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1])))
