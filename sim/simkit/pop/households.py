"""Households: sizes, members, income, vehicles and home places (M5a D8, D11, D15, OQ-7; R2.2, R2.3, R2.5, R2.7;
design §6 › Households, Income, Vehicles, Home places).

Sizes follow a zero-truncated Poisson whose mean is the district's average household size (D8, a labelled
assumption). The Klang Valley's is worked out from the census's counts for housing units (OQ-15). Each household is
seeded with one head aged `head_min_age_band` or older, then filled at random. Income is log-normal per district from
the published mean and median; vehicle flags match the published shares exactly.
Each step draws from its own `<step>:<code>` generator.
"""

import math
from array import array
from dataclasses import dataclass
from decimal import Decimal

from simkit.errors import InvalidInput
from simkit.pop import AGE_BANDS, ids
from simkit.pop.config import IncomeBands, PovertyLine
from simkit.pop.persons import Persons, round_half_up
from simkit.pop.polygons import Area, homes
from simkit.rng import for_purpose

LAMBDA_TOLERANCE = 1e-12
INT32_MAX = 2**31 - 1


# ---------------------------------------------------------------- sizes (D8)


def ztp_mean(lam: float) -> float:
    """Mean of the zero-truncated Poisson: lambda / (1 - e^-lambda)."""
    return lam / -math.expm1(-lam)


def solve_lambda(m: float) -> float:
    """The lambda whose zero-truncated mean is m, by bisection in (0, m) to 1e-12 (design §6)."""
    if not m > 1:
        raise InvalidInput(f"average household size {m} is not above 1: no zero-truncated Poisson has that mean")
    lo, hi = 0.0, float(m)
    while hi - lo > LAMBDA_TOLERANCE:
        mid = (lo + hi) / 2
        if ztp_mean(mid) < m:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def draw_size(rng, lam: float) -> int:
    """One size by inversion of the zero-truncated Poisson's distribution function."""
    u = rng.random()
    k, p = 1, lam / math.expm1(lam)  # P(K = 1) = lambda e^-lambda / (1 - e^-lambda)
    cdf = p
    while u >= cdf:
        k += 1
        p *= lam / k
        if p == 0.0 or cdf + p == cdf:  # the tail is below float resolution
            break
        cdf += p
    return k


def sizes(code: str, persons: int, m: float, seed: int) -> list[int]:
    """Sizes until they reach the district's persons; the last household takes the remainder."""
    lam = solve_lambda(m)
    rng = for_purpose(seed, f"hhsize:{code}")
    out, total = [], 0
    while total < persons:
        s = min(draw_size(rng, lam), persons - total)
        out.append(s)
        total += s
    ids.check_capacity(code, len(out), "households")
    return out


def group(code: str, people: Persons, hh_sizes: list[int], head_min_age_band: str, seed: int) -> array:
    """The household index (from 0) of every person: one head per household, then a random fill (D8)."""
    floor = AGE_BANDS.index(head_min_age_band)
    eligible = [i for i, b in enumerate(people.band) if b >= floor]
    if len(eligible) < len(hh_sizes):
        raise InvalidInput(f"district {code}: {len(eligible):,} persons aged {head_min_age_band} or older cannot head "
                           f"{len(hh_sizes):,} households; the household assumption (D8) does not fit this district")
    heads = for_purpose(seed, f"heads:{code}").sample(eligible, len(hh_sizes))
    member = array("I", [0]) * len(people)
    is_head = bytearray(len(people))
    for j, h in enumerate(heads):
        member[h] = j
        is_head[h] = 1
    rest = [i for i in range(len(people)) if not is_head[i]]
    for_purpose(seed, f"fill:{code}").shuffle(rest)
    pos = 0
    for j, s in enumerate(hh_sizes):
        for i in rest[pos:pos + s - 1]:
            member[i] = j
        pos += s - 1
    if pos != len(rest):
        raise AssertionError("household sizes do not add up to the district's persons")
    return member


# ---------------------------------------------------------------- income (R2.3)


def fit_lognormal(mean: Decimal, median: Decimal) -> tuple[float, float]:
    """mu = ln(median), sigma = sqrt(2 ln(mean / median)); no log-normal fits unless the mean is above the median."""
    if not (median > 0 and mean > median):
        raise InvalidInput(f"income mean {mean} is not above the median {median}: no log-normal fits (R2.3)")
    return math.log(float(median)), math.sqrt(2 * math.log(float(mean) / float(median)))


def incomes(code: str, n: int, mean: Decimal, median: Decimal, seed: int) -> array:
    """Monthly household income in whole ringgit; independent of the household (D15)."""
    mu, sigma = fit_lognormal(mean, median)
    rng = for_purpose(seed, f"income:{code}")
    out = array("l")
    for _ in range(n):
        v = math.floor(rng.lognormvariate(mu, sigma) + 0.5)
        if v > INT32_MAX:
            raise InvalidInput(f"district {code}: an income draw of RM {v:,} overflows int32")
        out.append(v)
    return out


def income_bands(values: array, bands: IncomeBands | None) -> list[str | None]:
    """The band each income falls in (both ends inclusive), or null without bands (OQ-4)."""
    if bands is None:
        return [None] * len(values)
    out = []
    for v in values:
        hit = [b.name for b in bands.bands if b.min_rm <= v and (b.max_rm is None or v <= b.max_rm)]
        if len(hit) != 1:
            raise InvalidInput(f"income RM {v} falls in {len(hit)} of the settings' income bands, not exactly one")
        out.append(hit[0])
    return out


def below_line(values: array, line: PovertyLine | None, state: str) -> list[bool | None]:
    if line is None:
        return [None] * len(values)
    if state not in line.by_state:
        raise InvalidInput(f"the poverty line has no value for state {state!r}")
    limit = line.by_state[state]
    return [v < limit for v in values]


# ---------------------------------------------------------------- vehicles (D11)


def flags(code: str, purpose: str, share: Decimal, n: int, seed: int) -> bytearray:
    """Exactly round_half_up(share x n) households flagged, chosen from the households in id order."""
    if not (0 <= share <= 1):
        raise InvalidInput(f"share {share} is outside 0-1")
    k = round_half_up(share * n)
    out = bytearray(n)
    for j in for_purpose(seed, f"{purpose}:{code}").sample(range(n), k):
        out[j] = 1
    return out


# ---------------------------------------------------------------- one district


@dataclass
class Households:
    code: str
    size: list[int]
    member: array  # per person: household index from 0; household j has id household_id(code, j + 1)
    income: array
    income_band: list[str | None]
    below_poverty_line: list[bool | None]
    owns_car: bytearray
    owns_motorcycle: bytearray
    home_lon: list[float]
    home_lat: list[float]
    home_tries: int

    def __len__(self) -> int:
        return len(self.size)

    def household_id(self, j: int) -> str:
        return ids.household_id(self.code, j + 1)


def generate(code: str, state: str, people: Persons, *, household_size: Decimal, income: tuple[Decimal, Decimal],
             vehicles: tuple[Decimal, Decimal], area: Area, head_min_age_band: str, seed: int,
             bands: IncomeBands | None = None, line: PovertyLine | None = None) -> Households:
    hh = sizes(code, len(people), float(household_size), seed)
    member = group(code, people, hh, head_min_age_band, seed)
    inc = incomes(code, len(hh), income[0], income[1], seed)
    car = flags(code, "car", vehicles[0], len(hh), seed)
    moto = flags(code, "moto", vehicles[1], len(hh), seed)
    lons, lats, tries = homes(area, len(hh), for_purpose(seed, f"home:{code}"))
    return Households(code, hh, member, inc, income_bands(inc, bands), below_line(inc, line, state), car, moto, lons,
                      lats, tries)
