"""Column lineage (M5a R4.1; design §8).

Every column has an entry: an id column says `generated`, an empty column says why it is empty, and a column built
on an assumption names it. The same JSON text goes into `lineage.json` and into each Parquet field's metadata under
the key `lineage`.
"""

import json

from simkit.pop.config import Settings, TripModel

CITIZENS = "citizen households only; applied to all households, non-citizens included (OQ-12)"
D15 = ("D15: income does not depend on household size, composition or members' labour status; vehicle ownership "
       "does not depend on income or size; car and motorcycle ownership are independent")


def _attr(settings: Settings, name: str, substitutions: dict) -> dict:
    a = settings.attributes[name]
    out = {"source": a.source, "year": a.year}
    if substitutions.get(name):
        out["substitutions"] = dict(sorted(substitutions[name].items()))
    return out


def build(settings: Settings, substitutions: dict, polygons: dict, model: TripModel | None) -> dict[str, dict]:
    """{"<table>.<column>": entry} for every column of every table the bundle writes."""
    s = settings
    gen = {"source": "generated"}
    district = {"source": "settings", "method": "the settings' district name"}
    persons_src = _attr(s, "persons", substitutions)
    out = {
        "households.household_id": {**gen, "method": "<code>h<7 digits>, numbered from 1 within a district (R2.9)"},
        "households.district": district,
        "households.size": {**_attr(s, "household_size", substitutions),
                            "method": "zero-truncated Poisson whose mean is the district's average household size in "
                                      "this source (Klang Valley: worked out from the census's population and "
                                      "household counts for housing units, OQ-15), drawn by inversion; one head aged "
                                      f"{s.methods.head_min_age_band} or older, then a random fill",
                            "assumption": "D8 (OQ-3): no published size distribution; the Klang Valley average "
                                          "covers housing units, the persons include people in institutions"},
        "households.income_rm_per_month": {**_attr(s, "income", substitutions),
                                           "method": "log-normal fitted to the district mean and median "
                                                     "(mu = ln median, sigma = sqrt(2 ln(mean/median))), whole RM",
                                           "assumption": D15, "scope": CITIZENS},
        "households.owns_car": {**_attr(s, "vehicles", substitutions),
                                "method": "exactly round_half_up(share x households) households, chosen at random "
                                          "(D11)", "assumption": D15, "scope": CITIZENS},
        "households.owns_motorcycle": {**_attr(s, "vehicles", substitutions),
                                       "method": "exactly round_half_up(share x households) households, chosen at "
                                                 "random, independently of cars (D11)", "assumption": D15,
                                       "scope": CITIZENS},
    }
    if s.income_bands is None:
        out["households.income_band"] = {"source": None, "method": None, "empty_because": "OQ-4: no income bands"}
    else:
        out["households.income_band"] = {"source": s.income_bands.source,
                                         "method": "the band holding the income, both ends inclusive"}
    if s.poverty_line is None:
        out["households.below_poverty_line"] = {"source": None, "method": None,
                                                "empty_because": "OQ-4: no poverty line income chosen"}
    else:
        out["households.below_poverty_line"] = {"source": s.poverty_line.source,
                                                "method": "income below the state's poverty line income"}
    home = {"source": "polygons", **polygons, "method": "uniform within the district polygon, rounded to 1e-6 "
                                                        "degrees (OQ-7 a)",
            "assumption": "OQ-7 (a): homes may fall in forests, lakes, or the sea where a boundary runs offshore"}
    out["households.home_lon"] = home
    out["households.home_lat"] = home

    out.update({
        "persons.person_id": {**gen, "method": "<code>p<7 digits>, numbered from 1 within a district after a "
                                               "random shuffle (R2.9)"},
        "persons.household_id": {**gen, "method": "the household the person was grouped into (D8)"},
        "persons.district": district,
        "persons.sex": {**persons_src, "method": "the published count per sex and age band x 1,000 x the sample "
                                                 f"fraction {s.sample_fraction}, rounded half up per cell (D2)"},
        "persons.age_band": {**persons_src, "method": "the published count per sex and age band x 1,000 x the "
                                                      f"sample fraction {s.sample_fraction}, rounded half up per "
                                                      "cell (D2)"},
        "persons.labour_status": {**_attr(s, "labour", substitutions),
                                  "seed_source": s.attributes["labour"].state_source,
                                  "method": "iterative proportional fitting of the state's sex x status counts to "
                                            "the district's status shares and the generated 15-64 persons by sex; "
                                            "rounded by largest remainder; assigned at random within each sex (D9)",
                                  "assumption": "D9, D15: does not depend on the household, nor on age within "
                                                "15-64; not_working_age outside 15-64"},
        "persons.sector": {**_attr(s, "sector", substitutions),
                           "method": "drawn for each employed person from the national mix for their sex (D10)",
                           "assumption": "D10: independent of occupation; national, not regional (OQ-18)"},
        "persons.job": {**_attr(s, "occupation", substitutions),
                        "method": "MASCO major group drawn for each employed person from the national recipients "
                                  "for their sex, without 'overall' (D10)",
                        "assumption": "D10: independent of sector",
                        "scope": "citizen employees only; applied to every employed person (D10, OQ-12)"},
    })
    if s.driving_style_shares is None:
        out["persons.driving_style"] = {"source": None, "method": None,
                                        "empty_because": "OQ-6: no published shares chosen"}
    else:
        out["persons.driving_style"] = {"source": s.driving_style_shares.source,
                                        "method": "drawn from the cited shares alone, with no person attribute "
                                                  "(R2.6)"}
    out["persons.route_familiarity"] = {"source": None, "method": None,
                                        "empty_because": "OQ-16: no method named"}

    if model is not None:
        trip = {"source": "trip model", "approval": {"by": model.approval.by, "date": model.approval.date},
                "cited_sources": sorted(x.id for x in model.sources)}
        out.update({
            "trips.trip_id": {**gen, "method": "<person_id>-<trip_no>, the SUMO vehicle id (AGENTS §8)"},
            "trips.person_id": {**gen, "method": "the traveller"},
            "trips.trip_no": {**gen, "method": "from 1, in departure order"},
            "trips.purpose": {**trip, "method": "drawn from the purposes block for the person's profile"},
            "trips.mode": {**trip, "method": "drawn from the modes block for the household's ownership"},
            "trips.vehicle_class": {**trip, "method": "mode_vehicle of the mode; null for no road vehicle"},
            "trips.depart_time": {**trip, "method": f"a bin by its share, then whole seconds uniform within it; "
                                                    f"times before day_start {model.day_start} map past 86,400"},
        })
        dest = {**trip, "method": f"destination rule {model.destination.rule}; trip 1 from home, later trips from "
                                  f"the previous destination; return_home {str(model.return_home).lower()}"}
        for end in ("origin", "destination"):
            for c in ("lon", "lat", "district"):
                out[f"trips.{end}_{c}"] = dest
    return out


def text(entry: dict) -> str:
    return json.dumps(entry, sort_keys=True, ensure_ascii=False)
