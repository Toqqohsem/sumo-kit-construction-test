"""Confirm SUMO 1.28.0 output semantics the design relies on (M2 task 6, checks a-j).

Usage (inside the simulation image): python confirm_semantics.py <golden dir>
Runs the golden bundles with hand-built configs and prints PASS / FAIL / INFO with observed values.
Exit non-zero if (a), (b), (c) or (j) contradict the design, or (g) shows XML validation is off.
"""

import gzip
import json
import os
import re
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from pathlib import Path

GOLDEN = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/g")
NET = GOLDEN / "net" / "net.net.xml.gz"
GATES = json.loads((GOLDEN / "net" / "sites" / "golden" / "gates.json").read_text())
W1 = GOLDEN / "worlds" / "w1" / "routes.rou.xml.gz"
OVER = GOLDEN / "worlds" / "w1-overload" / "routes.rou.xml.gz"
BEGIN, END = 79200, 80100
FAILS: list[str] = []


def report(tag: str, status: str, msg: str) -> None:
    print(f"[{status}] ({tag}) {msg}")
    if status == "FAIL":
        FAILS.append(tag)


def additional(d: Path, fmt: str = "xml", period: int = 300) -> Path:
    det = "".join(
        f'    <laneAreaDetector id="gate.{g["id"]}" lanes="{" ".join(g["lanes"])}" pos="{g["pos"]:.2f}" '
        f'endPos="{g["end_pos"]:.2f}" period="{period}" file="gate_queue.{fmt}"/>\n'
        for g in GATES
    )
    p = d / "add.add.xml"
    p.write_text(f'<additional>\n    <edgeData id="edges" file="edgedata.{fmt}" period="{period}"/>\n{det}</additional>\n')
    return p


def sumo(d: Path, routes: Path, *extra: str, begin=BEGIN, end=END, add=True, check=True):
    cmd = ["sumo", "-n", str(NET), "-r", str(routes), "--begin", str(begin), "--end", str(end),
           "--seed", "1", "--no-step-log", "true", "--statistic-output", "stats.xml"]
    if add:
        cmd += ["-a", str(additional(d))]
    res = subprocess.run(cmd + list(extra), cwd=d, capture_output=True, text=True)
    if check and res.returncode != 0:
        raise SystemExit(f"sumo failed: {res.stderr[-1500:]}")
    return res


def stats(d: Path) -> dict[str, str]:
    root = ET.parse(d / "stats.xml").getroot()
    return {f"{el.tag}.{k}": v for el in root for k, v in el.attrib.items()}


def elements(path: Path, tag: str) -> list[dict[str, str]]:
    return [dict(el.attrib) for _, el in ET.iterparse(path) if el.tag == tag]


def run_dir() -> Path:
    return Path(tempfile.mkdtemp(prefix="sem-"))


def check_a_d_e_f() -> None:
    # (a) tripinfo rows vs statistic-output figures, with and without write-unfinished
    for name, routes in (("w1", W1), ("w1-overload", OVER)):
        for unfinished in ("false", "true"):
            d = run_dir()
            sumo(d, routes, "--tripinfo-output", "tripinfo.xml", "--tripinfo-output.write-unfinished", unfinished)
            s = stats(d)
            rows = len(elements(d / "tripinfo.xml", "tripinfo"))
            inserted, running, waiting = (int(s[f"vehicles.{k}"]) for k in ("inserted", "running", "waiting"))
            trip_count = int(s["vehicleTripStatistics.count"])
            arrived = inserted - running
            print(f"    {name} write-unfinished={unfinished}: tripinfo rows {rows}; inserted {inserted}, "
                  f"running {running}, waiting {waiting}, arrived {arrived}, vehicleTripStatistics.count {trip_count}")
            if unfinished == "true":
                ok = rows == trip_count == inserted
                report("a", "PASS" if ok else "FAIL",
                       f"{name}: with write-unfinished, rows == vehicleTripStatistics.count == inserted "
                       f"({rows}, {trip_count}, {inserted}); never-inserted vehicles do not appear")
            else:
                report("a", "INFO", f"{name}: without write-unfinished, rows {rows} == arrived {arrived}: "
                       f"{rows == arrived}; vehicleTripStatistics.count {trip_count}")
            if name == "w1" and unfinished == "true":
                trips = elements(d / "tripinfo.xml", "tripinfo")
                unfinished_rows = [t for t in trips if float(t.get("arrival", "0")) == -1]
                sample = unfinished_rows[0] if unfinished_rows else {}
                report("d", "INFO", f"unfinished trips: {len(unfinished_rows)} rows; marked by "
                       f"arrival={sample.get('arrival')!r}, arrivalLane={sample.get('arrivalLane')!r}, "
                       f"arrivalPos={sample.get('arrivalPos')!r}, arrivalSpeed={sample.get('arrivalSpeed')!r}; "
                       f"vaporized among them: {dict(Counter(t.get('vaporized', '') for t in unfinished_rows))}; "
                       f"among finished: {dict(Counter(t.get('vaporized', '') for t in trips if t not in unfinished_rows))}")
                report("d", "PASS" if len(unfinished_rows) == running else "FAIL",
                       f"unfinished rows {len(unfinished_rows)} == running at end {running}")
                minus1 = Counter(k for t in trips for k, v in t.items() if v == "-1" or v == "-1.00")
                report("e", "INFO", f"tripinfo attributes holding -1: {dict(minus1)}")
                keys = sorted({k for t in trips for k in t})
                report("f", "INFO", f"tripinfo attributes: {keys}")
                report("f", "INFO", f"vType attribute name: {'vType' if 'vType' in keys else 'vtype' if 'vtype' in keys else 'none'}")
    # edgeData, E2 and statistic-output attribute names and -1 sentinels (w1, including empty intervals)
    d = run_dir()
    sumo(d, W1)
    edges = elements(d / "edgedata.xml", "edge")
    report("f", "INFO", f"edgeData edge attributes: {sorted({k for e in edges for k in e})}")
    report("e", "INFO", f"edgeData attributes holding -1: {dict(Counter(k for e in edges for k, v in e.items() if v.startswith('-1')))}")
    d_trip = run_dir()
    sumo(d_trip, W1, "--tripinfo-output", "t.xml")
    s_trip = stats(d_trip)
    report("f", "INFO", "vehicleTripStatistics attributes: "
           f"{sorted(k.split('.', 1)[1] for k in s_trip if k.startswith('vehicleTripStatistics.'))}")
    d_over = run_dir()
    sumo(d_over, OVER)
    over_edges = elements(d_over / "edgedata.xml", "edge")
    added = sorted({k for e in over_edges for k in e} - {k for e in edges for k in e})
    report("f", "INFO", f"edgeData attributes added in a run with teleports: {added}; teleported values "
           f"{sorted({e['teleported'] for e in over_edges if 'teleported' in e})}")
    report("e", "INFO", "edgeData attributes holding -1 (teleport run): "
           f"{dict(Counter(k for e in over_edges for k, v in e.items() if v.startswith('-1')))}")
    over_e2 = elements(d_over / "gate_queue.xml", "interval")
    report("e", "INFO", f"E2 with no traffic (w1-overload): {len(over_e2)} intervals; attributes holding -1: "
           f"{sorted({k for e in over_e2 for k, v in e.items() if v.startswith('-1')})}; "
           f"sample {over_e2[0] if over_e2 else {}}")
    e2 = elements(d / "gate_queue.xml", "interval")
    report("f", "INFO", f"E2 interval attributes: {sorted({k for e in e2 for k in e})}")
    empty = [e for e in e2 if e.get("nVehSeen") == "0"]
    report("e", "INFO", f"E2 intervals with no vehicles: {len(empty)} of {len(e2)}; attributes holding -1 there: "
           f"{sorted(k for e in empty for k, v in e.items() if v.startswith('-1'))}")
    report("e", "INFO", f"E2 attributes holding -1 anywhere: "
           f"{dict(Counter(k for e in e2 for k, v in e.items() if v.startswith('-1')))}")
    root = ET.parse(d / "stats.xml").getroot()
    report("f", "INFO", "statistic-output: " + "; ".join(f"{el.tag}({', '.join(el.attrib)})" for el in root))
    ver = subprocess.run(["sumo", "--version"], capture_output=True, text=True).stdout.splitlines()[0]
    report("f", "INFO", f"sumo --version first line: {ver!r}")


def check_b() -> None:
    # (b) loaded / inserted / waiting, including vehicles read ahead of the end
    for name, routes, end in (("w1", W1, END), ("w1 end 79800", W1, 79800), ("w1-overload", OVER, END)):
        d = run_dir()
        sumo(d, routes, end=end)
        s = stats(d)
        loaded, inserted, waiting = (int(s[f"vehicles.{k}"]) for k in ("loaded", "inserted", "waiting"))
        with gzip.open(routes, "rt") as f:
            text = f.read()
        due = sum(1 for m in re.finditer(r'<vehicle [^>]*depart="([\d.]+)"', text) if float(m.group(1)) < end)
        for m in re.finditer(r'<flow [^>]*begin="([\d.]+)" end="([\d.]+)" period="([\d.]+)"', text):
            b, e, p = map(float, m.groups())
            due += sum(1 for k in range(10_000) if b + k * p < min(e, end))
        ok = inserted + waiting == due
        report("b", "PASS" if ok else "FAIL",
               f"{name}: loaded {loaded}, inserted {inserted}, waiting {waiting}; departures due before end {due}; "
               f"inserted + waiting == due: {ok}; loaded - due = {loaded - due} (read ahead)")


def check_c() -> None:
    # (c) same edge set in every interval; the partial last interval
    for end in (END, 80050):
        d = run_dir()
        sumo(d, W1, end=end)
        root = ET.parse(d / "edgedata.xml").getroot()
        intervals = root.findall("interval")
        sets = [frozenset(e.get("id") for e in iv.findall("edge")) for iv in intervals]
        bounds = [(float(iv.get("begin")), float(iv.get("end"))) for iv in intervals]
        same = len(set(sets)) == 1
        report("c", "PASS" if same else "FAIL",
               f"end {end}: {len(intervals)} intervals {bounds}; every interval holds the same {len(sets[0])} edges: {same}")
        e2 = ET.parse(d / "gate_queue.xml").getroot().findall("interval")
        report("c", "INFO", f"end {end}: E2 intervals {[(float(i.get('begin')), float(i.get('end'))) for i in e2]}")


def check_g() -> None:
    # (g) a misspelled attribute in an additional file must fail the run (validation on, offline)
    d = run_dir()
    # An unknown optional attribute is caught only by schema validation (a missing required one proves nothing).
    # SUMO validates (--xml-validation local, offline via $SUMO_HOME/data/xsd) only files that declare their
    # schema, so simkit declares it in every file it writes (deviation 7). The plain file shows the gap.
    bad = '    <edgeData id="edges" file="x.xml" period="300" excludeEmptyy="true"/>\n</additional>\n'
    decl = ('<additional xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
            'xsi:noNamespaceSchemaLocation="http://sumo.dlr.de/xsd/additional_file.xsd">\n')
    (d / "plain.add.xml").write_text("<additional>\n" + bad)
    (d / "declared.add.xml").write_text(decl + bad)
    for name, expect_error in (("declared", True), ("plain", False)):
        res = sumo(d, W1, "-a", f"{name}.add.xml", add=False, check=False)
        first_err = next((ln for ln in res.stderr.splitlines() if "rror" in ln), "")
        ok = (res.returncode != 0) == expect_error
        report("g", ("PASS" if ok else "FAIL") if name == "declared" else "INFO",
               f"misspelled attribute in a file {'with' if name == 'declared' else 'without'} a schema declaration: "
               f"exit {res.returncode}; {first_err!r}; SUMO_HOME={os.environ.get('SUMO_HOME')}")


def check_h() -> None:
    # (h) width of SUMO's default motorcycle vType, read from the binary through TraCI
    sys.path.append(os.path.join(os.environ["SUMO_HOME"], "tools"))
    import traci  # noqa: E402

    d = run_dir()
    (d / "m.rou.xml").write_text('<routes><vType id="m" vClass="motorcycle"/></routes>\n')
    traci.start(["sumo", "-n", str(NET), "-r", str(d / "m.rou.xml"), "--no-step-log", "true"])
    try:
        width = traci.vehicletype.getWidth("m")
        min_gap_lat = traci.vehicletype.getMinGapLat("m")
        length = traci.vehicletype.getLength("m")
    finally:
        traci.close()
    report("h", "INFO", f"default motorcycle vType: width {width} m, length {length} m, minGapLat {min_gap_lat} m; "
           f"benchmark sublane points: {width} and {width / 2}")


def check_i() -> None:
    # (i) SSM output element and attribute names; how a measure that was not computed is written
    for name, routes in (("w1", W1), ("w1-overload", OVER)):
        d = run_dir()
        sumo(d, routes, "--device.ssm.probability", "1", "--device.ssm.measures", "TTC DRAC PET",
             "--device.ssm.file", "conflicts.xml")
        tags: defaultdict[str, set[str]] = defaultdict(set)
        values: defaultdict[str, Counter] = defaultdict(Counter)
        n = 0
        for _, el in ET.iterparse(d / "conflicts.xml"):
            tags[el.tag] |= set(el.attrib)
            if el.tag == "conflict":
                n += 1
            if el.tag in ("minTTC", "maxDRAC", "PET"):
                v = el.get("value")
                values[el.tag][v if v in ("NA", "-1", "-1.00", "") or v is None else "number"] += 1
        report("i", "INFO", f"{name}: {n} conflicts; elements {dict((k, sorted(v)) for k, v in tags.items())}")
        report("i", "INFO", f"{name}: value forms per measure {dict((k, dict(v)) for k, v in values.items())}")


def check_j() -> None:
    # (j) MESO: one exit time per route edge for each arrived vehicle; dated header comment
    d = run_dir()
    res = sumo(d, W1, "--mesosim", "true", "--meso-junction-control", "true", "--vehroute-output", "vehroutes.xml",
               "--vehroute-output.exit-times", "true", add=False)
    vehicles = elements(d / "vehroutes.xml", "vehicle")
    routes = [r for r in elements(d / "vehroutes.xml", "route") if "edges" in r]
    complete = sum(1 for r in routes if len(r.get("exitTimes", "").split()) == len(r["edges"].split()))
    s = stats(d)
    arrived = int(s["vehicles.inserted"]) - int(s["vehicles.running"])
    head = (d / "vehroutes.xml").read_text()[:400]
    dated = "generated on" in head
    report("j", "PASS" if complete >= arrived and len(vehicles) >= arrived else "FAIL",
           f"meso: {len(vehicles)} vehicles written, {arrived} arrived, routes with one exit time per edge {complete}; "
           f"warnings {res.stderr.count('Warning')}")
    report("j", "PASS" if dated else "FAIL", f"output header carries a generation timestamp: {dated}")


def main() -> int:
    for f in (check_a_d_e_f, check_b, check_c, check_g, check_h, check_i, check_j):
        f()
    critical = [t for t in FAILS if t in ("a", "b", "c", "g", "j")]
    print(f"FAIL count {len(FAILS)}; design-contradicting (a, b, c, g, j): {sorted(set(critical))}")
    return 1 if critical else 0


if __name__ == "__main__":
    sys.exit(main())
