"""Fetch and verify a run's inputs: the variant line, the network bundle, the world bundle (design §4.3).

Every refusal happens before SUMO starts (R2.3, R2.4, R2.7-R2.9): invalid input exits 2, missing
input exits 3. Bundles are immutable once versioned (AGENTS §8), so any hash mismatch is fatal.
"""

import gzip
import hashlib
import json
import math
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from pathlib import Path
from typing import IO

from pydantic import ValidationError

from simkit.errors import InvalidInput, MissingInput
from simkit.ids import variant_id
from simkit.models import GateApproach, NetworkManifest, RunInput, WorldManifest
from simkit.scenario.transfer import Libraries
from simkit.scenario.transfer import fetch as fetch_libraries
from simkit.store import Store
from simkit.timewin import window_to_sumo


@dataclass(frozen=True)
class Inputs:
    run: RunInput
    begin_s: int
    end_s: int
    network: NetworkManifest
    net_path: Path
    gates: list[GateApproach]
    world: WorldManifest
    routes_path: Path
    departures_before_begin: int | None = None  # dropped by SUMO without a warning (no warm-up; OQ-1)
    libraries: Libraries | None = None  # M5b design §4: the study's checked library files


def variants_key(study_id: str) -> str:
    return f"studies/{study_id}/variants.jsonl"


def network_prefix(run: RunInput) -> str:
    return f"inputs/net/{run.scenario.region}/{run.scenario.network_version}/"


def world_prefix(run: RunInput) -> str:
    return f"worlds/{run.scenario.world_id}/"


# ---------------------------------------------------------------- variant line (R2.1-R2.3)


def load_variant(store: Store, study_id: str, wanted: str) -> RunInput:
    text = store.read_bytes(variants_key(study_id)).decode("utf-8")
    matches = []
    for n, line in enumerate(text.splitlines(), start=1):
        if not line.strip():
            continue
        try:
            data = json.loads(line)
        except json.JSONDecodeError as exc:
            raise InvalidInput(f"{variants_key(study_id)} line {n} is not JSON: {exc}") from exc
        if isinstance(data, dict) and data.get("variant_id") == wanted:
            matches.append((n, data))
    if not matches:
        raise MissingInput(f"variant {wanted} not found in {variants_key(study_id)}")
    if len(matches) > 1:
        raise InvalidInput(f"variant {wanted} appears {len(matches)} times (lines {[n for n, _ in matches]})")
    n, data = matches[0]
    try:
        run = RunInput.model_validate(data)
    except ValidationError as exc:
        raise InvalidInput(f"variant {wanted} (line {n}) fails its schema: {exc}") from exc
    if run.study_id != study_id:
        raise InvalidInput(f"variant {wanted} belongs to study {run.study_id!r}, not {study_id!r}")
    recomputed = variant_id(run)
    if recomputed != wanted:
        raise InvalidInput(f"variant_id {wanted} does not match its parameters (recomputed {recomputed})")
    return run


# ---------------------------------------------------------------- helpers


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _open(path: Path) -> IO[bytes]:
    return gzip.open(path, "rb") if path.suffix == ".gz" else open(path, "rb")


def _manifest(store: Store, key: str, model):
    raw = store.read_bytes(key)
    try:
        return model.model_validate_json(raw)
    except ValidationError as exc:
        raise InvalidInput(f"{key} fails its schema: {exc}") from exc


def _fetch_hashed(store: Store, prefix: str, hashes: dict[str, str], dest: Path) -> None:
    for rel, expected in sorted(hashes.items()):
        target = dest / rel
        store.download(prefix + rel, target)
        actual = _sha256(target)
        if actual != expected:
            raise InvalidInput(f"{prefix}{rel}: sha256 {actual} differs from the manifest's {expected}")


def net_projection(net_path: Path) -> str:
    """projParameter of the network's <location>, read without loading the network."""
    with _open(net_path) as f:
        for _, el in ET.iterparse(f, events=("start",)):
            if el.tag == "location":
                return el.get("projParameter", "")
            if el.tag in ("edge", "junction"):
                break
    raise InvalidInput(f"{net_path.name} has no <location> element")


@dataclass(frozen=True)
class Departures:
    first: float
    last: float
    count: int  # vehicle, trip and flow elements
    before_begin: int | None  # departures SUMO drops without a warning; None if a flow cannot be expanded


def _ms(seconds: float) -> int | None:
    """Seconds in whole milliseconds: the float product of the value with 1000, taken to the nearest whole number,
    and up where that product is exactly halfway between two. Every flow measured in SUMO 1.28.0 agrees with this
    reading of a begin, an end and a period (tests/golden/test_m2_flows.py; ticket #39). The rule is about the
    product, not about the value as written: a value written as a decimal half need not be exact in binary floating
    point, and its product then lies in one of three places. One measured input for each:
    - exactly on the half: "10.0005" gives 10000.5, and SUMO made the first vehicle due at 10.001. Every measured
      product on a half went up, on whichever side of the written value the float lies and whether the millisecond
      below is even or odd ("10.0025", "10.0055", "10.0625" and "10.1875"; the hourly period 14062.5 ms gave 14063);
    - below the half: "16.0005" gives 16000.499999999998, and SUMO made the first vehicle due at 16.000;
    - above the half: "16.0025" gives 16002.500000000002, and SUMO made the first vehicle due at 16.003.
    None for nan and for a value with no whole-millisecond value (infinite, or beyond any float once multiplied by
    1000). Not Python's round(), which sends a product on a half to the even whole number. Not measured: a negative
    value. A negative product on a half goes up here too, which is a choice."""
    scaled = seconds * 1000
    if not math.isfinite(scaled):
        return None
    whole = math.floor(scaled)
    # for a product that is not negative the difference is exact in floats, so a product on a half is told exactly
    return whole + (scaled - whole >= 0.5)


def _ms_flow_times(name: str, b: float, e: float, period: float | None = None, per_hour: float | None = None,
                   number: float = 0) -> list[float]:
    """Times of a period flow (`period`), else of a vehsPerHour flow (`per_hour`), else of a number flow, as SUMO
    1.28.0 made them in every flow measured (tests/golden/test_m2_flows.py; ticket #39). Its clock counts whole
    milliseconds. Each of begin, end and the period is converted once to whole milliseconds by `_ms`, which rounds
    a float product; the hourly period is first a float quotient, 3600 / vehsPerHour seconds. Where that product
    lies decides the millisecond, and with it which vehicle is the last one and which falls before a run's begin.
    From there on the times are integers until the last line, which divides each by 1000: no float sum of a begin
    and k periods is compared with the end or with a run's begin, which is what main did.

    Not measured in SUMO, so these are choices and not its behaviour: a rate of zero and a period of zero
    milliseconds are refused like a negative rate; a number that is not whole is refused; a begin, an end or a
    period that is infinite, not a number or beyond any float in milliseconds is refused; a negative begin or end
    is rounded as a positive one is, a product on a half going up (`_ms`)."""
    begin, end = _ms(b), _ms(e)
    refusal = InvalidInput(f"{name} needs an end and a positive period")
    if begin is None or end is None:
        raise refusal
    if period is not None or per_hour is not None:
        if period is None:
            period = 3600 / per_hour if per_hour > 0 else 0  # vehsPerHour: 3600 / vehsPerHour seconds apart
        step = _ms(period) if period > 0 else None  # period, vehsPerHour: to whole milliseconds, by the rule of `_ms`
        if not step:
            raise refusal
        times = range(begin, end, step)  # period, vehsPerHour: a vehicle while begin + k * period is below end
    else:
        if not (number > 0 and math.isfinite(number)):
            raise refusal
        if number != int(number):
            raise InvalidInput(f"{name} needs a whole number of vehicles, not number={number!r}")
        step = (end - begin) // int(number)  # number: cut to a whole millisecond
        if step <= 0:
            raise refusal
        times = range(begin, begin + int(number) * step, step)  # number: exactly `number` vehicles
    return [t / 1000 for t in times]


def flow_times(el: ET.Element, routes_name: str) -> list[float] | None:
    """Departure times of a flow as SUMO 1.28.0 made them in every flow measured (`_ms_flow_times`), or None for a
    probability flow (random, not countable). Only the first of period, vehsPerHour and number that the flow carries is
    read. That order is simkit's own: SUMO 1.28.0 was not run on a flow that carries two of them. A flow without `begin`
    is refused: SUMO starts it at the simulation begin (measured, tests/golden/test_m2_flows.py; ticket #39)."""
    name = f"{routes_name}: flow {el.get('id')!r}"
    if el.get("begin") is None:
        raise InvalidInput(f"{name} has no begin: SUMO starts it at the simulation begin, so its departures cannot "
                           "be read from the routes file")
    try:
        b = float(el.get("begin"))
        e = float(el.get("end", "nan"))
        if el.get("period"):
            return _ms_flow_times(name, b, e, period=float(el.get("period")))
        if el.get("vehsPerHour"):
            return _ms_flow_times(name, b, e, per_hour=float(el.get("vehsPerHour")))
        if el.get("number"):
            return _ms_flow_times(name, b, e, number=float(el.get("number")))
        return None
    except ValueError as exc:
        raise InvalidInput(f"{name} has a non-numeric time attribute") from exc


def departure_stats(routes_path: Path, begin: float) -> Departures:
    """Departures in a routes file, streamed. Refuses a file not sorted by departure time: SUMO skips
    out-of-order vehicles with only a warning. Counts departures before `begin`, which SUMO drops with
    no warning at all (task 6 follow-up; OQ-1). Refuses a flow without `begin`, as `flow_times` does
    (ticket #39)."""
    lo, hi, n, before, countable, previous = float("inf"), float("-inf"), 0, 0, True, float("-inf")
    with _open(routes_path) as f:
        for _, el in ET.iterparse(f):
            if el.tag not in ("vehicle", "trip", "flow"):
                continue
            key = "depart" if el.tag != "flow" else "begin"
            raw = el.get(key)
            if el.tag == "flow" and raw is None:
                # refuses it, naming the missing begin; without this call the next lines would refuse it as a
                # "non-numeric begin None"
                flow_times(el, routes_path.name)
            try:
                start = float(raw)
            except (TypeError, ValueError) as exc:
                raise InvalidInput(f"{routes_path.name}: non-numeric {key} {raw!r} in <{el.tag}>") from exc
            if start < previous:
                raise InvalidInput(f"{routes_path.name} is not sorted by departure time at <{el.tag} "
                                   f"id={el.get('id')!r}> ({start} after {previous}); SUMO would skip such "
                                   "vehicles with only a warning")
            previous = start
            if el.tag == "flow":
                times = flow_times(el, routes_path.name)
                stop = float(el.get("end")) if el.get("end") else start
                lo, hi = min(lo, start), max(hi, stop)
                if times is None:
                    countable = False
                else:
                    before += sum(1 for t in times if t < begin)
            else:
                lo, hi = min(lo, start), max(hi, start)
                before += start < begin
            n += 1
            el.clear()
    return Departures(lo, hi, n, before if countable else None)


# ---------------------------------------------------------------- bundles (R2.4, R2.7-R2.9)


def fetch(store: Store, run: RunInput, workdir: Path) -> Inputs:
    begin, end = window_to_sumo(run.scenario.window.start, run.scenario.window.end)

    net_pre = network_prefix(run)
    net = _manifest(store, net_pre + "manifest.json", NetworkManifest)
    if (net.region, net.version) != (run.scenario.region, run.scenario.network_version):
        raise InvalidInput(f"{net_pre}manifest.json names {net.region}/{net.version}")
    if run.scenario.site not in net.sites:
        raise InvalidInput(f"site {run.scenario.site!r} is not in network {net.region}/{net.version}: {net.sites}")
    net_dir = workdir / "inputs" / "net"
    _fetch_hashed(store, net_pre, net.sha256, net_dir)
    net_path = net_dir / net.net_file
    proj = net_projection(net_path)
    geo = proj not in ("", "!")
    if geo != net.geo_referenced:
        raise InvalidInput(f"manifest says geo_referenced={net.geo_referenced}, network projection is {proj!r}")
    gates_file = net_dir / "sites" / run.scenario.site / "gates.json"
    try:
        gates = [GateApproach.model_validate(g) for g in json.loads(gates_file.read_text(encoding="utf-8"))]
    except (ValidationError, json.JSONDecodeError, TypeError) as exc:
        raise InvalidInput(f"gates.json of site {run.scenario.site} is invalid: {exc}") from exc
    if not gates:
        raise InvalidInput(f"site {run.scenario.site} has no gate approach")

    w_pre = world_prefix(run)
    world = _manifest(store, w_pre + "manifest.json", WorldManifest)
    expected = {
        "world_id": run.scenario.world_id,
        "region": run.scenario.region,
        "network_version": run.scenario.network_version,
        "population_version": run.scenario.population,
        "condition": run.scenario.condition,
    }
    for field, want in expected.items():
        got = getattr(world, field)
        if got != want:
            raise InvalidInput(f"world {world.world_id}: {field} is {got!r}, the variant needs {want!r}")
    world_dir = workdir / "inputs" / "world"
    _fetch_hashed(store, w_pre, world.sha256, world_dir)
    routes_path = world_dir / world.routes_file

    lo, hi = world.depart_range_s
    if not (lo <= begin and end <= hi):
        raise InvalidInput(f"run interval [{begin}, {end}) is not inside the world's depart_range_s [{lo}, {hi}]")
    deps = departure_stats(routes_path, begin)
    if deps.count == 0:
        raise InvalidInput(f"world {world.world_id} has no departures")
    if deps.first < lo or deps.last > hi:
        raise InvalidInput(f"world {world.world_id} departures span [{deps.first}, {deps.last}], outside its "
                           f"declared depart_range_s [{lo}, {hi}]")
    # M5b's libraries come last, after the network and world checks, so those keep their exit codes (design §4).
    libraries = fetch_libraries(store, run, workdir)
    return Inputs(run, begin, end, net, net_path, gates, world, routes_path, deps.before_begin, libraries)
