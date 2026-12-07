"""Persons from the published cells (M5a D2; R2.1; design §6 › Persons).

A cell's count is round_half_up(published thousands x 1,000 x fraction), in Decimal from the printed figure, never in
float: 32.3 thousand at fraction 0.005 is 161.5 persons, which float arithmetic computes as 161.49999999999997.
Persons are created in sex and band order, then shuffled with `persons:<code>`, and numbered from 1 in the shuffled
order, so an id says nothing about its person's sex or age.
"""

from array import array
from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal

from simkit.errors import InvalidInput
from simkit.pop import AGE_BANDS, SEXES, ids
from simkit.rng import for_purpose

CELLS = tuple((s, b) for s in SEXES for b in AGE_BANDS)  # the fixed creation order


def round_half_up(x: Decimal) -> int:
    if not isinstance(x, Decimal):
        raise TypeError("round_half_up takes a Decimal")
    return int(x.quantize(Decimal(1), rounding=ROUND_HALF_UP))


def cell_counts(cells: dict[tuple[str, str], Decimal], fraction: Decimal) -> dict[tuple[str, str], int]:
    """{(sex, band): persons} for one district, in the fixed order (D2)."""
    if not isinstance(fraction, Decimal) or not (0 < fraction <= 1):
        raise InvalidInput(f"sample fraction {fraction!r} must be a Decimal in (0, 1]")
    out = {}
    for cell in CELLS:
        v = cells.get(cell)
        if v is None:
            raise InvalidInput(f"no published count for {cell}")
        if not isinstance(v, Decimal):
            raise TypeError(f"cell {cell} must be a Decimal, not {type(v).__name__}")
        if v < 0 or v.as_tuple().exponent < -1:
            raise InvalidInput(f"cell {cell} is {v}: a published count has at most one decimal and is not negative")
        out[cell] = round_half_up(v * 1000 * fraction)
    return out


@dataclass
class Persons:
    """One district's persons, column by column; person i (from 0) has id `person_id(code, i + 1)`."""

    code: str
    sex: array  # 'B': index into SEXES
    band: array  # 'B': index into AGE_BANDS

    def __len__(self) -> int:
        return len(self.sex)

    def person_id(self, i: int) -> str:
        return ids.person_id(self.code, i + 1)

    def counts(self) -> dict[tuple[str, str], int]:
        out = dict.fromkeys(CELLS, 0)
        for s, b in zip(self.sex, self.band, strict=True):
            out[(SEXES[s], AGE_BANDS[b])] += 1
        return out


def generate(code: str, counts: dict[tuple[str, str], int], seed: int) -> Persons:
    total = sum(counts[c] for c in CELLS)
    ids.check_capacity(code, total, "persons")
    sex, band = array("B"), array("B")
    for cell in CELLS:
        n = counts[cell]
        sex.extend([SEXES.index(cell[0])] * n)
        band.extend([AGE_BANDS.index(cell[1])] * n)
    order = list(range(total))
    for_purpose(seed, f"persons:{code}").shuffle(order)
    return Persons(code, array("B", (sex[i] for i in order)), array("B", (band[i] for i in order)))
