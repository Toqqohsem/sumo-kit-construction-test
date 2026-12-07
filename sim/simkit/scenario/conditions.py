"""Conditions in a session (M5b R5.1-R5.4; design §8; D6).

- `lane_speed_factor`: one variable speed sign per original speed limit (one sign sets one speed for all its lanes,
  and `speed="-1"` resets every lane to the first lane's limit: measured, task 1). Each sign lowers its group to
  limit x factor at the window's start and restores the group's limit at its end.
- `closed_edges`: a soft `closingReroute`, whose rerouter edges are every edge with a connection into a closed edge.
  The world under the same condition has already routed around it (M4b); the run counts the route-file vehicles that
  still cross a closed edge.
- `vtype_factors`: applied by the persona and fleet types, not here, so no type is defined twice.

A window is placed on the study's day, then clipped to the run's [begin, end); a window that misses the run changes
nothing, and says so. Placing it: a start inside the study's after-midnight part is on the next day (M4's rule for
departures); any other start is on the study's first day, so a storm that began before the study start still covers
its first hours. The end follows the start, on the next day when it is not after it.
"""

from dataclasses import dataclass, field
from pathlib import Path

from simkit import timewin
from simkit.errors import InvalidInput
from simkit.scenario import netread
from simkit.scenario.models import Condition
from simkit.scenario.sumoxml import fmt, open_root


@dataclass
class ConditionResult:
    path: Path
    window_s: list[int] | None = None  # the clipped window of the condition's first timed change, in SUMO seconds
    lanes_changed: int = 0
    sign_groups: int = 0  # one speed sign per original speed limit
    closed_edges: list[str] = field(default_factory=list)
    closed_window_s: list[int] | None = None


def window_s(window, study_start: str, study_end: str, begin: int, end: int) -> tuple[int, int] | None:
    """A condition window in SUMO seconds, clipped to [begin, end); None when it misses the run (module docstring)."""
    if window == "whole_run":
        return begin, end
    s0, s1 = timewin.hhmm_to_seconds(study_start), timewin.hhmm_to_seconds(study_end)
    a, b = timewin.hhmm_to_seconds(window.start.value), timewin.hhmm_to_seconds(window.end.value)
    lo = a + (timewin.DAY_S if s1 < s0 and a < s1 else 0)  # inside the study's after-midnight part: the next day
    hi = lo - a + b + (timewin.DAY_S if b <= a else 0)  # the condition window itself crosses midnight
    lo, hi = max(lo, begin), min(hi, end)
    return (lo, hi) if lo < hi else None


def factors(condition: Condition | None) -> dict[str, float]:
    """The whole-run vehicle-type factors (D6), multiplied together if a file holds several."""
    out: dict[str, float] = {}
    for c in (condition.changes if condition else []):
        if c.kind == "vtype_factors":
            for p, v in c.factors.items():
                out[p] = out.get(p, 1.0) * float(v.value)
    return dict(sorted(out.items()))


def write(condition: Condition, session_net: Path, network_version: str, study_start: str, study_end: str,
          begin: int, end: int, path: Path) -> ConditionResult:
    result = ConditionResult(Path(path))
    timed = [c for c in condition.changes if c.kind in ("lane_speed_factor", "closed_edges")]
    net = netread.read(session_net, connections=any(c.kind == "closed_edges" for c in timed))
    body = []
    for c in condition.changes:  # the file's own checks first, whether or not its window reaches this run
        if c.kind == "closed_edges":
            if c.network_version != network_version:
                raise InvalidInput(f"condition {condition.id}: its closed edges belong to network "
                                   f"{c.network_version!r}, not the run's {network_version!r} (D10)")
            missing = [e for e in sorted(c.edges.value) if e not in net.edges]
            if missing:
                raise InvalidInput(f"condition {condition.id}: closed edges {missing} are not in the session network")
    for ci, c in enumerate(condition.changes):
        if c.kind == "vtype_factors":
            if result.window_s is None:
                result.window_s = [begin, end]  # whole run (D6): every type changed, so the record must not say none
            continue
        win = window_s(c.window, study_start, study_end, begin, end)
        if result.window_s is None and win is not None:
            result.window_s = list(win)
        if win is None:
            continue
        lo, hi = win
        if c.kind == "lane_speed_factor":
            factor = float(c.factor.value)
            groups: dict[float, list[str]] = {}
            for lane in net.lanes.values():
                groups.setdefault(lane.speed, []).append(lane.id)
            for k, speed in enumerate(sorted(groups)):
                lanes = sorted(groups[speed])
                restore = f'<step time="{fmt(hi)}" speed="{fmt(speed)}"/>' if hi < end else ""
                body.append(f'    <variableSpeedSign id="cond.vss.{ci}.{k}" lanes="{" ".join(lanes)}">'
                            f'<step time="{fmt(lo)}" speed="{fmt(speed * factor)}"/>{restore}</variableSpeedSign>\n')
                result.lanes_changed += len(lanes)
                result.sign_groups += 1
        else:  # closed_edges, checked above
            closed = sorted(c.edges.value)
            into = sorted({frm for frm, to, _, _ in net.connections if to in closed and frm not in closed})
            trigger = into or closed
            closings = "".join(f'<closingReroute id="{e}"/>' for e in closed)
            body.append(f'    <rerouter id="cond.closed.{ci}" edges="{" ".join(trigger)}">'
                        f'<interval begin="{fmt(lo)}" end="{fmt(hi)}">{closings}</interval></rerouter>\n')
            result.closed_edges = sorted(set(result.closed_edges) | set(closed))
            result.closed_window_s = [lo, hi]
    Path(path).write_text(open_root("additional", "additional_file.xsd") + "".join(body) + "</additional>\n",
                          encoding="utf-8", newline="\n")
    return result

