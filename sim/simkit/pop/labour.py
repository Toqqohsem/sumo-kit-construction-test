"""Labour-force status, sector and occupation (M5a D9, D10; R2.4; design §6 › Labour, Sector and occupation).

For each district a 2 x 3 table (sex x employed, unemployed, outside) is seeded with the state's published sex x
status counts and fitted by iterative proportional fitting to two margins: the generated persons aged 15-64 by sex,
and the district's status shares times the generated 15-64 total. The fit keeps the seed's odds ratios. Each sex's
row is rounded to whole persons by largest remainder, and statuses are assigned at random within each sex (D9, a
labelled assumption: no age dependence). Sector and occupation are drawn independently for each employed person from
the national mixes for their sex (D10, a labelled assumption).
"""

import math
from array import array
from dataclasses import dataclass
from decimal import Decimal

from simkit.errors import InvalidInput
from simkit.pop import AGE_BANDS, LABOUR_STATUSES, SEXES, WORKING_AGE_BANDS, choose, cumulative
from simkit.pop.persons import Persons
from simkit.rng import for_purpose

STATUSES = (*LABOUR_STATUSES, "not_working_age")  # person status codes index this
NOT_WORKING_AGE = len(LABOUR_STATUSES)
IPF_TOLERANCE = 1e-9  # persons
IPF_MAX_ROUNDS = 1000
_WORKING = frozenset(AGE_BANDS.index(b) for b in WORKING_AGE_BANDS)


def ipf(seed: list[list[float]], rows: list[float], cols: list[float]) -> tuple[list[list[float]], int]:
    """Fit seed to the row and column margins; stop when no cell moves more than 1e-9 in a round, or fail after 1,000
    rounds (exit 2)."""
    table = [[float(v) for v in r] for r in seed]

    def moved(before):
        return max(abs(a - b) for ra, rb in zip(table, before, strict=True) for a, b in zip(ra, rb, strict=True))

    for rnd in range(1, IPF_MAX_ROUNDS + 1):
        # Movement is measured in both half-steps: a table the two steps keep swapping between is not a fit.
        before = [r[:] for r in table]
        for i, target in enumerate(rows):
            s = sum(table[i])
            if s == 0:
                if target > 0:
                    raise InvalidInput(f"labour fit: row {i} has a zero seed but a margin of {target}")
                continue
            table[i] = [v * target / s for v in table[i]]
        step = moved(before)
        before = [r[:] for r in table]
        for j, target in enumerate(cols):
            s = sum(r[j] for r in table)
            if s == 0:
                if target > 0:
                    raise InvalidInput(f"labour fit: column {j} has a zero seed but a margin of {target}")
                continue
            for r in table:
                r[j] = r[j] * target / s
        if max(step, moved(before)) <= IPF_TOLERANCE:
            return table, rnd
    raise InvalidInput(f"labour fit did not converge in {IPF_MAX_ROUNDS:,} rounds: the seed cannot meet the margins")


def largest_remainder(values: list[float], total: int) -> list[int]:
    """Whole numbers summing to total; ties break in the fixed category order (design §6)."""
    floors = [math.floor(v) for v in values]
    left = total - sum(floors)
    if not 0 <= left <= len(values):
        raise InvalidInput(f"cannot round {values} to {total}")
    order = sorted(range(len(values)), key=lambda k: (-(values[k] - floors[k]), k))
    for k in order[:left]:
        floors[k] += 1
    return floors


@dataclass
class Labour:
    status: array  # 'B' per person: index into STATUSES
    sector: list[str | None]
    job: list[str | None]
    fitted: list[list[float]]  # sex x status, before rounding
    counts: list[list[int]]  # sex x status, whole persons
    rounds: int
    margins: dict  # the fit's targets, for the report


def generate(code: str, people: Persons, *, district: dict[str, Decimal], state_sex: dict[str, dict[str, Decimal]],
             sector: dict[str, dict[str, Decimal]], occupation: dict[str, dict[str, Decimal]], seed: int) -> Labour:
    working = [[i for i in range(len(people)) if people.sex[i] == s and people.band[i] in _WORKING]
               for s in range(len(SEXES))]
    rows = [float(len(w)) for w in working]
    total = sum(rows)
    shares = [district[k] for k in LABOUR_STATUSES]
    if sum(shares) <= 0:
        raise InvalidInput(f"district {code}: published labour counts sum to zero")
    cols = [float(v / sum(shares)) * total for v in shares]
    seed_table = [[float(state_sex[s][k]) for k in LABOUR_STATUSES] for s in SEXES]
    fitted, rounds = ipf(seed_table, rows, cols)
    counts = [largest_remainder(fitted[s], len(working[s])) for s in range(len(SEXES))]

    status = array("B", [NOT_WORKING_AGE]) * len(people)
    rng = for_purpose(seed, f"labour:{code}")
    for s in range(len(SEXES)):
        bag = [k for k, n in enumerate(counts[s]) for _ in range(n)]
        rng.shuffle(bag)
        for i, k in zip(working[s], bag, strict=True):
            status[i] = k

    sector_cum = {s: cumulative(sector[s]) for s in SEXES}
    job_cum = {s: cumulative(occupation[s]) for s in SEXES}
    rng_sector, rng_job = for_purpose(seed, f"sector:{code}"), for_purpose(seed, f"job:{code}")
    sectors: list[str | None] = [None] * len(people)
    jobs: list[str | None] = [None] * len(people)
    employed = LABOUR_STATUSES.index("employed")
    for i in range(len(people)):
        if status[i] == employed:
            sex = SEXES[people.sex[i]]
            sectors[i] = choose(*sector_cum[sex], rng_sector)
            jobs[i] = choose(*job_cum[sex], rng_job)
    return Labour(status, sectors, jobs, fitted, counts, rounds, {"rows": rows, "cols": cols})
