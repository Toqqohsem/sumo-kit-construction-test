"""Delivery departures in SUMO seconds (M5b D8; R3.2, R3.3; design §6.1). Light: standard library and timewin only.

One function serves the scheduler, the ban warning, the CLI's not-due warning and M4's `kpi.deliveries_due`, so all
four agree. SUMO inserts a departure that falls between two steps at the next step and books the fraction as
`departDelay` (measured, M5b task 1); the scheduler therefore rounds each departure up to the step itself, so
`departDelay` measures only real waiting.

STEP_S is SUMO's default step length, which M2 never changes. It is also the floor below which the persona gate
refuses a `tau` (OQ-17).
"""

from decimal import ROUND_CEILING, Decimal

from simkit import timewin

STEP_S = 1
# A float headway's last digits (1199.5/120 min) can put a departure a hair past a step; within this, it is
# on the step. SUMO's own clock resolution is a millisecond, so a microsecond changes no departure.
SNAP = Decimal("0.000001")


def first_seconds(first_departure: str, window_start: str, window_end: str) -> int:
    """`first_departure` in SUMO seconds: past 86,400 when the window crosses midnight and the time is before its
    start (M4 OQ-28 (a))."""
    start = timewin.hhmm_to_seconds(window_start)
    first = timewin.hhmm_to_seconds(first_departure)
    if timewin.hhmm_to_seconds(window_end) < start and first < start:
        first += timewin.DAY_S
    return first


def departures(first_departure: str, headway_min: float, count: int, window_start: str, window_end: str,
               step: float = STEP_S) -> list[float]:
    """Every planned departure, `first + k x headway` for k from 0, rounded up to the next multiple of `step`.
    `Decimal(str(headway_min))` keeps 0.1 minute at exactly 6 s."""
    s = Decimal(str(step))
    t0 = Decimal(first_seconds(first_departure, window_start, window_end))
    h = Decimal(str(headway_min)) * 60
    return [float((((t0 + k * h - SNAP) / s).to_integral_value(rounding=ROUND_CEILING)) * s) for k in range(count)]


def due(times: list[float], begin: float, end: float, step: float = STEP_S) -> list[float]:
    """The departures SUMO inserts in a run of [begin, end): begin <= t <= end - step (measured: one before begin is
    dropped silently; one after end - step is never inserted)."""
    last = end - step
    return [t for t in times if begin <= t <= last]


def run_window(window_start: str, window_end: str) -> tuple[int, int]:
    """A run's SUMO begin and end for a study window, as M2's bundles compute them."""
    return timewin.window_to_sumo(window_start, window_end)


def _as_list(value) -> list:
    return list(value) if isinstance(value, list) else [value]


def not_due(spec) -> list[str]:
    """One line per swept delivery combination that plans a departure the run cannot insert (R3.3). `spec` is a
    StudySpec; nothing is refused."""
    w = spec.scenario.window
    begin, end = run_window(w.start, w.end)
    out = []
    for i, d in enumerate(spec.deliveries):
        for first in _as_list(d.first_departure):
            for headway in _as_list(d.headway_min):
                planned = departures(first, headway, d.count, w.start, w.end)
                left = len(planned) - len(due(planned, begin, end))
                if left:
                    out.append(f"delivery {i} ({d.fleet}), first departure {first}, headway {headway} min: {left} of "
                               f"{d.count} departures fall outside the run {w.start}-{w.end} and will not be "
                               f"simulated")
    return out
