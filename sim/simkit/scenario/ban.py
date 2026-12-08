"""The DBKL lorry-ban warning (M5b R4.1, R4.2; design §7). Light. It warns; it never refuses.

A delivery warns when its fleet's registered gross vehicle weight is over 7.5 t, or `unknown`, and one of its
planned departures falls in a ban window, 06:30-09:30 or 16:30-19:30 Malaysia time, on the study's day or the next
morning. Only departure times are checked; the ban's area and time on the road are not (OQ-8).
"""

from dataclasses import dataclass

from simkit import timewin
from simkit.scenario import schedule
from simkit.scenario.models import Number

BAN_REGIONS = ("klang-valley",)  # a constant here: the Lambda images carry only sim/simkit (design §7)
BAN_WINDOWS = (("06:30", "09:30"), ("16:30", "19:30"))  # [start, end), Malaysia time
LIMIT_KG = 7500
NOT_CHECKED = "departure times only; the ban's area and time on the road are not checked (OQ-8)"


@dataclass(frozen=True)
class BanWarning:
    fleet: str
    gate: str
    first_departure: str
    headway_min: float
    weight: str
    departures: tuple[str, ...]

    def text(self) -> str:
        return (f"lorry ban: fleet {self.fleet} ({self.weight}) to gate {self.gate}, first departure "
                f"{self.first_departure}, headway {self.headway_min} min, departs in the DBKL ban at "
                f"{', '.join(self.departures)}; {NOT_CHECKED}")


def windows_s() -> list[tuple[int, int]]:
    """The ban windows in SUMO seconds, on the study's day and the next morning."""
    return [(timewin.hhmm_to_seconds(a) + day, timewin.hhmm_to_seconds(b) + day)
            for day in (0, timewin.DAY_S) for a, b in BAN_WINDOWS]


def _clock(t: float) -> str:
    s = int(t) % timewin.DAY_S
    return f"{s // 3600:02d}:{s % 3600 // 60:02d}"


def _as_list(value) -> list:
    return list(value) if isinstance(value, list) else [value]


def warnings(spec, fleets: dict) -> list[BanWarning]:
    """Every ban warning for a StudySpec, given its loaded fleets by name."""
    if spec.scenario.region not in BAN_REGIONS:
        return []
    w = spec.scenario.window
    bans = windows_s()
    out = []
    for d in spec.deliveries:
        gvw = fleets[d.fleet].gvw_kg
        if isinstance(gvw, Number):
            if gvw.value <= LIMIT_KG:
                continue
            weight = f"registered weight {gvw.value:g} kg"
        else:
            weight = "registered weight not known: may be over 7.5 t"
        for first in _as_list(d.first_departure):
            for headway in _as_list(d.headway_min):
                times = schedule.departures(first, headway, d.count, w.start, w.end)
                inside = tuple(_clock(t) for t in times if any(lo <= t < hi for lo, hi in bans))
                if inside:
                    out.append(BanWarning(d.fleet, "/".join(_as_list(d.gate)), first, headway, weight, inside))
    return out
