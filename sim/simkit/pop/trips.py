"""Trips, behind the gate (M5a R3; D5, D6; design §7).

Trips come only from a trip model that passes `config.gate`. A failed gate is not an error: the build writes no trips
table and records each reason (R3.2). Past the gate, for each person `who_travels` selects:
  1. a trip count (`trips:<code>`);
  2. a purpose (`purpose:<code>`) and a departure (`depart:<code>`) for each trip: a bin by its share, then whole
     seconds uniform within it; a bin time before `day_start` belongs to the next morning (t + 86,400);
  3. trips numbered in departure order, equal seconds keeping their draw order;
  4. a mode from the household's ownership (`mode:<code>`); a mode with no vehicle class gives a null class;
  5. a destination by the rule (`dest:<code>`). Trip 1 starts at home and each later trip at the previous
     destination; with `return_home` the last trip of a person with two or more trips goes home.
Trip ends are places (D6). Nothing limits concurrent use of one household car (design §7, OQ-9).
"""

from array import array
from dataclasses import dataclass, field

from simkit.errors import InvalidInput
from simkit.pop import AGE_BANDS, SEXES, choose, cumulative, ids
from simkit.pop.config import (
    SHAPE_REASON,
    TripModel,
    gate,
    hhmm_seconds,
    load_trip_model,
    map_end_to_day,
    map_to_day,
    who_selects,
)
from simkit.pop.households import Households
from simkit.pop.labour import STATUSES, Labour
from simkit.pop.persons import Persons
from simkit.pop.polygons import Area, point
from simkit.rng import for_purpose


def approved(path, environ=None) -> tuple[TripModel | None, list[str]]:
    """The typed model if it passes the gate, else None and every reason (R3.2).

    A failed gate is not an error. A model with a misspelt or extra key, or one that meets every gate rule but not
    the model's shape, is: exit 2 (design §13), so an approved model with a typo never quietly yields no trips.
    A path that does not exist exits 3, like any missing input."""
    if path is None:
        return None, ["no trip model given"]
    raw = load_trip_model(path)
    reasons = gate(raw, environ)
    shape = [r for r in reasons if r.startswith(SHAPE_REASON)]
    if shape:
        raise InvalidInput(f"trip model {path} is invalid: {'; '.join(shape)}")
    return (None, reasons) if reasons else (TripModel.model_validate(raw), [])


@dataclass
class Trips:
    person: array = field(default_factory=lambda: array("I"))  # person index within the district
    trip_no: array = field(default_factory=lambda: array("I"))
    purpose: list[str] = field(default_factory=list)
    mode: list[str] = field(default_factory=list)
    vehicle_class: list[str | None] = field(default_factory=list)
    origin_lon: array = field(default_factory=lambda: array("d"))
    origin_lat: array = field(default_factory=lambda: array("d"))
    origin_district: list[str] = field(default_factory=list)
    destination_lon: array = field(default_factory=lambda: array("d"))
    destination_lat: array = field(default_factory=lambda: array("d"))
    destination_district: list[str] = field(default_factory=list)
    depart_time: array = field(default_factory=lambda: array("d"))

    def __len__(self) -> int:
        return len(self.trip_no)

    def trip_id(self, k: int, people: Persons) -> str:
        """The SUMO vehicle id: person_id + '-' + trip_no (AGENTS §8)."""
        return ids.trip_id(people.person_id(self.person[k]), self.trip_no[k])


class _Rows:
    """The one row of a keyed block that matches a profile, as sorted categories and running sums (cached)."""

    def __init__(self, rows, field_name: str):
        self.rows = rows
        self.field = field_name
        self.cache: dict[tuple, tuple] = {}

    def __call__(self, prof: dict) -> tuple:
        k = tuple(prof[f] for f in sorted(prof))
        if k not in self.cache:
            hits = [r for r in self.rows if all(prof.get(f) == v for f, v in r.key.items())]
            if len(hits) != 1:  # the gate refuses overlaps and gaps
                raise AssertionError(f"{len(hits)} rows match {prof}")
            self.cache[k] = cumulative(getattr(hits[0], self.field))
        return self.cache[k]


def _bins(model: TripModel) -> dict[str, tuple[tuple, list[tuple[int, int]]]]:
    """Per purpose: the bins as (from, to) seconds mapped by day_start, sorted by start, with their running sums."""
    start = hhmm_seconds(model.day_start)
    out = {}
    for prof in model.depart_profiles:
        spans = sorted((map_to_day(hhmm_seconds(a), start), map_end_to_day(hhmm_seconds(b), start),
                        share)
                       for a, b, share in prof.bins)
        keys = {f"{i:04d}": s for i, (_, _, s) in enumerate(spans)}
        out[prof.purpose] = (cumulative(keys), [(lo, hi) for lo, hi, _ in spans])
    return out


def generate(district: str, people: Persons, lab: Labour, hh: Households, model: TripModel, areas: dict[str, Area],
             seed: int) -> Trips:
    code = people.code
    rng = {p: for_purpose(seed, f"{p}:{code}") for p in ("trips", "purpose", "depart", "mode", "dest")}
    count_rows = _Rows(model.trips_per_day, "distribution")
    purpose_rows = _Rows(model.purposes, "shares")
    mode_rows = _Rows(model.modes, "shares")
    bins = _bins(model)
    home_area = [areas[district]]
    region = [areas[d] for d in sorted(areas)]
    rule = model.destination.rule
    out = Trips()
    for i in range(len(people)):
        j = hh.member[i]
        prof = {"age_band": AGE_BANDS[people.band[i]], "labour_status": STATUSES[lab.status[i]],
                "sex": SEXES[people.sex[i]], "owns_car": bool(hh.owns_car[j]),
                "owns_motorcycle": bool(hh.owns_motorcycle[j])}
        if not who_selects(model.who_travels.rule, model.who_travels.age_bands, prof):
            continue
        n = int(choose(*count_rows(prof), rng["trips"]))
        if n == 0:
            continue
        drawn = []
        for _ in range(n):
            purpose = choose(*purpose_rows(prof), rng["purpose"])
            (keys, cum), spans = bins[purpose]
            lo, hi = spans[int(choose(keys, cum, rng["depart"]))]
            drawn.append((rng["depart"].randrange(lo, hi), purpose))
        drawn.sort(key=lambda d: d[0])  # stable: equal seconds keep their draw order
        home = (hh.home_lon[j], hh.home_lat[j], district)
        origin = home
        for k, (t, purpose) in enumerate(drawn, start=1):
            mode = choose(*mode_rows(prof), rng["mode"])
            if model.return_home and n >= 2 and k == n:
                dest = home
            else:
                x, y, d, _ = point(home_area if rule == "same_district" else region, rng["dest"])
                dest = (x, y, d)
            out.person.append(i)
            out.trip_no.append(k)
            out.purpose.append(purpose)
            out.mode.append(mode)
            out.vehicle_class.append(model.mode_vehicle[mode])
            out.origin_lon.append(origin[0])
            out.origin_lat.append(origin[1])
            out.origin_district.append(origin[2])
            out.destination_lon.append(dest[0])
            out.destination_lat.append(dest[1])
            out.destination_district.append(dest[2])
            out.depart_time.append(float(t))
            origin = dest
    return out
