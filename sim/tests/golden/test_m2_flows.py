"""Ticket #39: how SUMO 1.28.0 expands a <flow>, measured in the image and compared with simkit.

`simkit.bundles.flow_times` lists a flow's departure times and `departure_stats` counts the departures due before
the run's begin. SUMO drops those without a warning (OQ-1), so a wrong list or count is a silent failure. Each test
here writes one <flow> on a one-edge network, runs sumo on it, and gives the very text SUMO read to the real simkit
functions: the <flow> element is parsed out of the routes file written for SUMO. The module holds no copy of
simkit's arithmetic and no list of expected times.

Every value below (the edge, its length and speed, every begin, end, period, number and vehsPerHour) is an invented
test value on an invented network. Nothing here is a real road or a real traffic figure.

What is read from SUMO, and why:

- "The vehicles SUMO made" are the rows of the tripinfo output, one per vehicle that entered the network and
  reached the end of the edge. The statistics output's `loaded` alone is not that number: it also counts vehicles
  read ahead of the run's end (sim/tools/confirm_semantics.py, check_b). So every run must end with nothing left
  out: statistics `loaded` = `inserted` = the tripinfo rows, and `running` = `waiting` = 0.
- "The departure time" a flow gave a vehicle is tripinfo's `depart` minus `departDelay`, in whole milliseconds
  (the run writes three decimals, --precision 3). `depart` is the simulation step on which the vehicle entered,
  which with SUMO's default step of 1 s is a whole second after the begin; `departDelay` is how long after its
  scheduled time that was. So a vehicle due at 22.5 s has depart 23.000 and departDelay 0.500. Both strings go
  through decimal.Decimal, so no float rounding enters SUMO's side.
- The comparison is exact: each value `flow_times` returns must equal SUMO's milliseconds / 1000 with `==`.
  simkit's value is never rounded first, because a difference of less than half a millisecond is a difference.
- A flow's own `begin`, `end` or `period` may be off the millisecond grid (the "off-grid" cases). What SUMO made of
  such a value shows in the three decimals it writes: a begin in the first time, a period in the spacing, and an
  end in whether a vehicle due exactly at the nearest millisecond below it, or at the one above, is made.
- Such a value may lie exactly halfway between two milliseconds (the "halfway" cases). Each value there is a whole
  number of sixteenths of a second, which binary floating point holds exactly, and so is its product with 1000. So
  is the hourly period of the two vehsPerHour values used: 3600 / 256 s is 14062.5 ms, 3600 / 153.6 s is 23437.5 ms.
- Such a value may also be written as a decimal half that is not a whole number of sixteenths of a second, such as
  16.0005 (the "product" cases). Binary floating point does not hold such a value exactly, and the product of its
  float with 1000, as a float, lies below the half (16000.499999999998 for 16.0005), above it (16002.500000000002
  for 16.0025) or exactly on it (10000.5 for 10.0005). A case's name says where the product lies and, for a
  product on the half, whether the float itself lies below or above the written value. One case is an hourly
  period: 3600 / 18.432 s is 195312.5 ms, and the float quotient times 1000 is 195312.50000000003, above the half.
  The products and the floats are printed in docs/60-evidence/m2-sim-container.md, "Ticket #39".
- One flow is of none of these kinds ("hourly-quotient"): its vehsPerHour, 51.2, is not exact in binary floating
  point, the float quotient 3600 / 51.2 is exactly 70.3125 s and its float product with 1000 exactly 70312.5, on the
  half, while the exact quotient of the float rate lies below 70.3125 s (by arithmetic; ticket #89).

What each run must also show, so that nothing hides or fakes a difference:

- The run is complete. Each flow is run twice: with no --end, where SUMO must stop by itself for the reason "All
  vehicles have left the simulation."; and with an --end after the flow's `end`, which SUMO must reach. The two
  runs must hold the same vehicles with the same times. (SUMO stops the first run as soon as the flow can make no
  more vehicles and the last one has arrived, which can be before the flow's `end`: measured, 95 s for a flow
  with end="110". That is why the second run is needed.)
- No vehicle waited for room: every `departDelay` is below one step, and every vehicle arrived before the next one
  entered. The edge is short enough for that.
- SUMO names the vehicles `<flow id>.<n>`, n counting from 0 the vehicles it made.

Each test prints what SUMO made and what simkit returned; `pytest -rA` shows the lines of the passing tests too.
"""

import re
import subprocess
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from decimal import Decimal
from pathlib import Path

import pytest

from simkit import bundles
from simkit.errors import InvalidInput

pytestmark = pytest.mark.golden

ROUTES = ('<routes xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
          'xsi:noNamespaceSchemaLocation="http://sumo.dlr.de/xsd/routes_file.xsd">')
NODES = '<nodes><node id="A" x="0" y="0"/><node id="B" x="50" y="0"/></nodes>'
EDGES = '<edges><edge id="AB" from="A" to="B" numLanes="1" speed="13.89"/></edges>'
STEP_MS = 1000  # SUMO's default step length; no test changes it
LATE_END = 5000  # the second run's --end, after every flow's `end` below
ALL_LEFT = "Reason: All vehicles have left the simulation."

# ---------------------------------------------------------------- helpers


def _ms(text: str) -> int:
    """A time SUMO wrote, in whole milliseconds, without float rounding."""
    value = Decimal(text) * 1000
    assert value == value.to_integral_value(), f"{text!r} is not a whole number of milliseconds"
    return int(value)


def _seconds(times_ms: list[int]) -> list[float]:
    return [t / 1000 for t in times_ms]


@dataclass(frozen=True)
class Measured:
    """One flow at one simulation begin: the file SUMO read, its <flow> element, and what SUMO made of it."""

    routes: Path
    flow: ET.Element
    begin: int
    times_ms: list[int]  # the time the flow gave each vehicle SUMO made, in SUMO's order of making

    @property
    def seconds(self) -> list[float]:
        return _seconds(self.times_ms)


def _run(folder: Path, name: str, begin: int, end: int | None) -> tuple[list[tuple[str, int, int, int]], float]:
    """Run sumo once. Returns (id, depart, departDelay, arrival) per tripinfo row in milliseconds, and the time the
    simulation ended at, in seconds."""
    cmd = ["sumo", "--net-file", "net.net.xml", "--route-files", "flow.rou.xml", "--begin", str(begin),
           "--no-step-log", "true", "--verbose", "true", "--precision", "3", "--seed", "1",
           "--tripinfo-output", f"{name}.trip.xml", "--statistic-output", f"{name}.stats.xml"]
    if end is not None:
        cmd += ["--end", str(end)]
    p = subprocess.run(cmd, cwd=folder, capture_output=True, text=True, timeout=120)
    assert p.returncode == 0, f"sumo exited {p.returncode}: {p.stderr}"
    ended = re.search(r"Simulation ended at time: (\d+(?:\.\d+)?)", p.stdout)
    assert ended, f"sumo did not say when it ended: {p.stdout}"
    if end is None:
        assert ALL_LEFT in p.stdout, f"sumo did not stop by itself with every vehicle gone: {p.stdout}"
    else:
        assert float(ended.group(1)) >= end, f"sumo stopped before --end {end}: {p.stdout}"
    rows = [(t.get("id"), _ms(t.get("depart")), _ms(t.get("departDelay")), _ms(t.get("arrival")))
            for t in ET.parse(folder / f"{name}.trip.xml").getroot().iter("tripinfo")]
    vehicles = ET.parse(folder / f"{name}.stats.xml").getroot().find("vehicles").attrib
    counts = {k: int(vehicles[k]) for k in ("loaded", "inserted", "running", "waiting")}
    assert counts == {"loaded": len(rows), "inserted": len(rows), "running": 0, "waiting": 0}, (
        f"a vehicle was made and left out of the tripinfo output: statistics {counts}, {len(rows)} tripinfo rows")
    return rows, float(ended.group(1))


def measure(folder: Path, flow: str, begin: int) -> Measured:
    """Write `<flow id="f" route="r" {flow}/>` on the one-edge network, run sumo from `begin`, and return what SUMO
    made of it. Asserts the run is complete and that no vehicle waited (module docstring)."""
    folder.mkdir()
    (folder / "n.nod.xml").write_text(NODES, encoding="utf-8")
    (folder / "n.edg.xml").write_text(EDGES, encoding="utf-8")
    subprocess.run(["netconvert", "--node-files", "n.nod.xml", "--edge-files", "n.edg.xml",
                    "--output-file", "net.net.xml"], cwd=folder, check=True, capture_output=True, text=True)
    routes = folder / "flow.rou.xml"
    routes.write_text(f'{ROUTES}<route id="r" edges="AB"/><flow id="f" route="r" {flow}/></routes>', encoding="utf-8")
    el = ET.parse(routes).getroot().find("flow")  # the element simkit is given: parsed from the text SUMO reads

    rows, stopped = _run(folder, "self", begin, None)
    late, ended = _run(folder, "late", begin, LATE_END)
    print(f"SUMO 1.28.0, flow {flow!r} from {begin}: {len(rows)} vehicles, due at "
          f"{_seconds([depart - delay for _, depart, delay, _ in rows])}, entered at "
          f"{_seconds([depart for _, depart, _, _ in rows])}; it stopped by itself at {stopped}")
    # Decimal on both sides: the flow's `end` may be off the millisecond grid, and no float rounding enters
    assert Decimal(ended) > Decimal(el.get("end")), f"the second run ended at {ended}, not after the flow's end"
    assert rows == late, (f"flow {flow!r} from {begin}: a run to {LATE_END} holds other vehicles than the run SUMO "
                          f"stopped by itself: {late} against {rows}")

    assert [r[0] for r in rows] == [f"f.{n}" for n in range(len(rows))], f"vehicle ids: {[r[0] for r in rows]}"
    for _, depart, delay, _ in rows:
        assert (depart - begin * 1000) % STEP_MS == 0, f"a vehicle entered off the step grid, at {depart} ms"
        assert 0 <= delay < STEP_MS, f"a vehicle waited {delay} ms to enter; the flow is too dense for this edge"
    for (_, _, _, arrival), (_, depart, _, _) in zip(rows, rows[1:], strict=False):
        assert arrival < depart, f"a vehicle arrived at {arrival} ms, after the next one entered at {depart} ms"
    times = [depart - delay for _, depart, delay, _ in rows]
    assert times == sorted(set(times)), f"the times SUMO gave the vehicles do not rise: {times}"
    return Measured(routes, el, begin, times)


def _refusal(call) -> tuple[str | None, object]:
    """(the InvalidInput message, None) if simkit refuses, else (None, what it returned)."""
    try:
        return None, call()
    except InvalidInput as exc:
        return str(exc), None


# ---------------------------------------------------------------- the cases (all values invented)

# Each flow is first run from a simulation begin at or before its own `begin`, so SUMO makes every vehicle.
# A period of 16.4 s is not exact in binary floating point: 15 * 16.4 is 245.99999999999997 as a float and exactly
# 246. The first 16.4 s flow ends where its sixteenth vehicle would be due; the second is run again from 246 below,
# where its sixteenth vehicle is due exactly at the simulation begin.
# Each "off-grid" pair differs in one value, which is not a whole number of milliseconds: one ends in ...0004 (the
# nearest millisecond is the one below), the other in ...0006 (the one above). The pair tells "to the nearest
# millisecond" from "cut" and from "always up".
# Each "halfway" pair differs in one value, which lies exactly halfway between two milliseconds: one ends in ...0625
# (62.5 ms: the millisecond below it is even), the other in ...1875 (187.5 ms: the one below is odd). The pair tells
# "a half goes up" from "to the even one", "to the odd one" and "down". Where the value is an `end`, the flow's
# `begin` puts a vehicle exactly at the millisecond below the half: it is made only if the end went up.
# The last "halfway" flow is the one whose hourly period is on a half, over a whole hour: there the tie shows in the
# count, and it is run again from 1800 below.
# Each "product" flow has one value written as a decimal half that is not a whole number of sixteenths of a second,
# so its float is not the written value. Its name says where the float product of that value with 1000 lies:
# "below-half" (16.0005 gives 16000.499999999998), "above-half" (16.0025 gives 16002.500000000002) or "on-half"
# (10.0005 gives 10000.5), and for "on-half" whether the float lies below or above the written value. Where the value
# is an `end` in the period or the vehsPerHour form, the flow's `begin` puts a vehicle exactly at the millisecond
# below the written half: it is made only if the end went up. In the number form `end` - `begin` is 100000 ms if the
# end went down and 100001 ms if it went up, which shows in the spacing. The one vehsPerHour-period flow is of
# another make: its rate is not exact in binary floating point, its hourly period as written is a half
# (3600 / 18.432 s is 195312.5 ms), and the float quotient times 1000 is 195312.50000000003, above that half.
# Together the flows tell "the float product goes to the nearest whole number, a product on a half going up" from
# three readings beside it: "the value as written, a half going up" (the other way on every "below-half" flow),
# "the value as written, a half going to the even millisecond" (the other way where the millisecond below the
# written half is even and SUMO went up, and where it is odd and SUMO went down), and "the exact value of the float
# times 1000, a half going up" (the other way on every "on-half-float-below" flow).
# The two flows with a period of 29.999 s and 29.997 s are run again below from a later simulation begin, 46 and 40:
# their second vehicle is due one millisecond before that begin, or exactly at it, depending on where the flow's
# `begin` went, so the reading shows in the number dropped.
FLOWS = {
    "number-whole-period": ('begin="10" end="110" number="5"', 0),
    "number-cut-period": ('begin="10" end="910" number="21"', 0),
    "number-cut-period-short": ('begin="10" end="110" number="7"', 0),
    "period-whole": ('begin="10" end="100" period="30"', 0),
    "period-not-dividing": ('begin="10" end="100" period="40"', 0),  # 90 s / 40 s is 2.25: two vehicles or three
    "period-half-second": ('begin="10" end="60" period="12.5"', 0),
    "period-inexact-in-binary-end-on-a-departure": ('begin="0" end="246" period="16.4"', 0),
    "period-inexact-in-binary": ('begin="0" end="300" period="16.4"', 0),
    "vehsPerHour-whole-period": ('begin="10" end="100" vehsPerHour="120"', 0),
    "vehsPerHour-rounded-period": ('begin="10" end="1810" vehsPerHour="7"', 0),
    "vehsPerHour-count-in-one-hour": ('begin="0" end="3600" vehsPerHour="13"', 0),
    "off-grid-period-begin-below-half": ('begin="10.0004" end="100" period="30"', 0),
    "off-grid-period-begin-above-half": ('begin="10.0006" end="100" period="30"', 0),
    "off-grid-period-end-below-half": ('begin="10" end="100.0004" period="30"', 0),  # a vehicle at 100.000 or not
    "off-grid-period-end-above-half": ('begin="10" end="100.0006" period="30"', 0),
    "off-grid-period-period-below-half": ('begin="10" end="60" period="12.5004"', 0),
    "off-grid-period-period-above-half": ('begin="10" end="60" period="12.5006"', 0),
    "off-grid-number-begin-below-half": ('begin="10.0004" end="110" number="5"', 0),
    "off-grid-number-begin-above-half": ('begin="10.0006" end="110" number="5"', 0),
    "off-grid-number-end-below-half": ('begin="10" end="110.0004" number="11"', 0),  # 100000 ms / 11 or 100001 / 11
    "off-grid-number-end-above-half": ('begin="10" end="110.0006" number="11"', 0),
    "off-grid-vehsPerHour-begin-below-half": ('begin="10.0004" end="100" vehsPerHour="120"', 0),
    "off-grid-vehsPerHour-begin-above-half": ('begin="10.0006" end="100" vehsPerHour="120"', 0),
    "off-grid-vehsPerHour-end-below-half": ('begin="10" end="100.0004" vehsPerHour="120"', 0),
    "off-grid-vehsPerHour-end-above-half": ('begin="10" end="100.0006" vehsPerHour="120"', 0),
    "halfway-period-begin-even-below": ('begin="10.0625" end="100" period="30"', 0),
    "halfway-period-begin-odd-below": ('begin="10.1875" end="100" period="30"', 0),
    "halfway-period-end-even-below": ('begin="10.062" end="100.0625" period="30"', 0),  # a vehicle at 100.062 or not
    "halfway-period-end-odd-below": ('begin="10.187" end="100.1875" period="30"', 0),  # a vehicle at 100.187 or not
    "halfway-period-period-even-below": ('begin="0" end="100" period="14.0625"', 0),
    "halfway-period-period-odd-below": ('begin="0" end="100" period="14.1875"', 0),
    "halfway-vehsPerHour-period-even-below": ('begin="0" end="100" vehsPerHour="256"', 0),  # 14062.5 ms apart
    "halfway-vehsPerHour-period-odd-below": ('begin="0" end="100" vehsPerHour="153.6"', 0),  # 23437.5 ms apart
    "halfway-vehsPerHour-begin-even-below": ('begin="10.0625" end="100" vehsPerHour="120"', 0),
    "halfway-vehsPerHour-begin-odd-below": ('begin="10.1875" end="100" vehsPerHour="120"', 0),
    "halfway-vehsPerHour-end-even-below": ('begin="10.062" end="100.0625" vehsPerHour="120"', 0),
    "halfway-vehsPerHour-end-odd-below": ('begin="10.187" end="100.1875" vehsPerHour="120"', 0),
    "halfway-number-begin-even-below": ('begin="10.0625" end="110" number="5"', 0),
    "halfway-number-begin-odd-below": ('begin="10.1875" end="110" number="5"', 0),
    "halfway-number-end-even-below": ('begin="10.007" end="110.0625" number="11"', 0),  # 100056 ms / 11 or 100055 / 11
    "halfway-number-end-odd-below": ('begin="10" end="110.1875" number="11"', 0),  # 100188 ms / 11 or 100187 / 11
    "halfway-vehsPerHour-count-in-one-hour": ('begin="0" end="3600" vehsPerHour="256"', 0),  # 14062.5 ms apart
    "product-below-half-period-begin-even-below": ('begin="16.0005" end="100" period="30"', 0),
    "product-below-half-period-begin-odd-below": ('begin="16.0035" end="100" period="30"', 0),
    "product-below-half-period-end": ('begin="4.001" end="64.0015" period="30"', 0),  # a vehicle at 64.001 or not
    "product-below-half-period-period": ('begin="0" end="100" period="16.0005"', 0),
    "product-below-half-number-begin": ('begin="16.0005" end="116" number="5"', 0),
    "product-below-half-number-end": ('begin="28" end="128.0005" number="11"', 0),  # 100000 ms / 11 or 100001 / 11
    "product-below-half-vehsPerHour-begin": ('begin="16.0005" end="100" vehsPerHour="120"', 0),
    "product-below-half-vehsPerHour-end": ('begin="4.001" end="64.0015" vehsPerHour="120"', 0),
    "product-below-half-period-begin-period-29.999": ('begin="16.0005" end="100" period="29.999"', 0),
    "product-above-half-period-begin": ('begin="16.0025" end="100" period="30"', 0),
    "product-above-half-period-end": ('begin="4.036" end="64.0365" period="30"', 0),  # a vehicle at 64.036 or not
    "product-above-half-period-period": ('begin="0" end="100" period="16.0025"', 0),
    "product-above-half-vehsPerHour-period": ('begin="0" end="600" vehsPerHour="18.432"', 0),  # 195312.5 ms as written
    "product-on-half-float-below-period-begin-even-below": ('begin="10.0025" end="100" period="30"', 0),
    "product-on-half-float-below-period-begin-odd-below": ('begin="10.0055" end="100" period="30"', 0),
    "product-on-half-float-below-period-end": ('begin="10.001" end="100.0015" period="30"', 0),  # one at 100.001 or not
    "product-on-half-float-below-period-period": ('begin="10" end="60" period="12.5025"', 0),
    "product-on-half-float-below-period-begin-period-29.997": ('begin="10.0025" end="100" period="29.997"', 0),
    "product-on-half-float-above-period-begin": ('begin="10.0005" end="100" period="30"', 0),
    "product-on-half-float-above-period-end": ('begin="10" end="100.0005" period="30"', 0),  # one at 100.000 or not
    "product-on-half-float-above-period-period": ('begin="10" end="60" period="12.5005"', 0),
    # Ticket #89, a flow of no family above. Its rate, 51.2, is not exact in binary floating point: the float lies
    # above 51.2. simkit takes the hourly period as the float quotient 3600 / vehsPerHour, which here is exactly
    # 70.3125 s, and the float product of that with 1000 is exactly 70312.5, on the half, so `_ms` gives 70313 ms.
    # SUMO 1.28.0 made the vehicles 70.313 s apart. The exact quotient of the float rate lies below 70312.5 ms, and
    # a reading that takes the hourly period from it gives 70.312 s apart (shown on a changed copy, ticket #89).
    # Where the float, the float quotient, its product and the exact quotient lie is by arithmetic, not by a run.
    "hourly-quotient-on-half-rate-inexact": ('begin="0" end="300" vehsPerHour="51.2"', 0),
}

# The same flows run again from a simulation begin after the flow's `begin`.
LATER = [
    ("number-whole-period", 45),
    ("number-cut-period", 310),
    ("period-whole", 45),
    ("period-whole", 40),  # a vehicle is due exactly at the simulation begin
    ("period-not-dividing", 55),
    ("period-inexact-in-binary", 246),  # the sixteenth vehicle is due exactly at the simulation begin
    ("vehsPerHour-whole-period", 45),
    ("vehsPerHour-rounded-period", 600),
    ("halfway-vehsPerHour-count-in-one-hour", 1800),  # the hour-long flow, from the middle of its hour
    ("product-below-half-period-begin-period-29.999", 46),  # the second vehicle is due at 45.999 or at 46.000
    ("product-on-half-float-below-period-begin-period-29.997", 40),  # the second vehicle is due at 40.000 or at 39.999
]

NO_BEGIN = 'end="100" period="30"'  # neither simulation begin below is a multiple of this period


# ---------------------------------------------------------------- forms 2, 3 and 4: number, period, vehsPerHour


@pytest.mark.parametrize("case", list(FLOWS))
def test_m2_flows_times_match_sumo(tmp_path, case):
    """The count and the departure times of a flow, run from a simulation begin at or before the flow's begin."""
    flow, begin = FLOWS[case]
    sumo = measure(tmp_path / "all", flow, begin)
    assert sumo.times_ms, f"flow {flow!r}: SUMO made no vehicle, so the case compares nothing"

    simkit = bundles.flow_times(sumo.flow, sumo.routes.name)
    stats = bundles.departure_stats(sumo.routes, begin)
    print(f"simkit: flow_times returned {simkit}; departure_stats(..., {begin}) returned {stats}")
    assert simkit == sumo.seconds, (
        f"flow {flow!r} from {begin}: SUMO 1.28.0 made {len(sumo.times_ms)} vehicles at {sumo.seconds}; "
        f"simkit.bundles.flow_times returned {None if simkit is None else len(simkit)} times: {simkit}")
    assert stats.before_begin == 0, (
        f"flow {flow!r} from {begin}: SUMO made every vehicle ({sumo.seconds}); "
        f"simkit.bundles.departure_stats returned before_begin={stats.before_begin} ({stats})")


@pytest.mark.parametrize(("case", "later"), LATER, ids=[f"{case}-begin-{later}" for case, later in LATER])
def test_m2_flows_later_begin_drops_the_vehicles_due_before_it(tmp_path, case, later):
    """A simulation begin after the flow's begin: SUMO does not make the vehicles due before it, makes one due
    exactly at it, and keeps the schedule of the rest. The number dropped comes from SUMO alone: the rows of the
    full run minus the rows of the later run."""
    flow, begin = FLOWS[case]
    full = measure(tmp_path / "all", flow, begin)
    late = measure(tmp_path / "later", flow, later)
    dropped = len(full.times_ms) - len(late.times_ms)
    said = f"flow {flow!r}: SUMO 1.28.0 made {full.seconds} from {begin} and {late.seconds} from {later}"
    assert 0 < dropped < len(full.times_ms), f"{said}; the case needs a vehicle dropped and a vehicle made"
    assert late.times_ms == full.times_ms[dropped:], f"{said}; the later run is not the tail of the full one"

    stats = bundles.departure_stats(late.routes, later)
    simkit = bundles.flow_times(late.flow, late.routes.name)
    print(f"simkit: flow_times returned {simkit}; departure_stats(..., {later}) returned {stats}")
    assert stats.before_begin == dropped, (
        f"{said}, so it dropped {dropped}; simkit.bundles.departure_stats returned "
        f"before_begin={stats.before_begin} ({stats})")
    assert simkit is not None and simkit[stats.before_begin:] == late.seconds, (
        f"{said}; simkit.bundles.flow_times returned {simkit}, of which those after the first "
        f"{stats.before_begin} are {None if simkit is None else simkit[stats.before_begin:]}")


# ---------------------------------------------------------------- form 1: a flow without begin


@pytest.mark.parametrize("begin", [50, 65], ids=lambda b: f"begin-{b}")
def test_m2_flows_without_begin_starts_at_the_simulation_begin_and_simkit_refuses_it(tmp_path, begin):
    """SUMO starts a flow without `begin` at the simulation begin, not at 0. The routes file does not hold the
    simulation begin, so simkit cannot list such a flow's departures and must refuse it."""
    sumo = measure(tmp_path / "none", NO_BEGIN, begin)
    at_begin = measure(tmp_path / "at_begin", f'begin="{begin}" {NO_BEGIN}', begin)
    at_zero = measure(tmp_path / "at_zero", f'begin="0" {NO_BEGIN}', begin)
    said = (f"flow {NO_BEGIN!r} (no begin) from {begin}: SUMO 1.28.0 made {len(sumo.times_ms)} vehicles at "
            f"{sumo.seconds}; with begin=\"{begin}\" it made {at_begin.seconds}, with begin=\"0\" {at_zero.seconds}")
    assert sumo.times_ms and sumo.times_ms[0] == begin * 1000, f"{said}; the first is not at the simulation begin"
    assert sumo.times_ms == at_begin.times_ms, f"{said}; no begin is not the same as begin = the simulation begin"
    assert sumo.times_ms != at_zero.times_ms, f"{said}; the case cannot tell a start at 0 from a start at {begin}"

    known = bundles.flow_times(at_begin.flow, at_begin.routes.name)  # with its begin written out, simkit lists it
    assert known == at_begin.seconds, f"{said}; for the flow with begin=\"{begin}\" simkit returned {known}"

    reason, times = _refusal(lambda: bundles.flow_times(sumo.flow, sumo.routes.name))
    stats_reason, stats = _refusal(lambda: bundles.departure_stats(sumo.routes, begin))
    print(f"simkit, flow without begin: flow_times {'refused: ' + reason if reason else f'returned {times}'}; "
          f"departure_stats(..., {begin}) {'refused: ' + stats_reason if stats_reason else f'returned {stats}'}")
    assert reason is not None and stats_reason is not None, (
        f"{said}; simkit must refuse a flow without begin, but simkit.bundles.flow_times "
        f"{'refused it' if reason else f'returned {times}'} and simkit.bundles.departure_stats "
        f"{'refused it' if stats_reason else f'returned {stats}'}")
    for name, message in (("flow_times", reason), ("departure_stats", stats_reason)):
        assert "simulation begin" in message, (
            f"{said}; simkit.bundles.{name} refused the flow for another reason than its missing begin: {message}")
