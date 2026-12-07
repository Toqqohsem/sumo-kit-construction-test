"""M5a task 3: persons and ids (D2; R2.1, R2.9, R4.4). Host-only, on the invented synthetic region."""

import math
from decimal import Decimal

import popfix
import pytest

from simkit.errors import InvalidInput
from simkit.pop import AGE_BANDS, SEXES, config, ids, persons, sources


def _imported(tmp_path):
    path = popfix.region(tmp_path)
    settings = config.load_settings(path)
    return settings, sources.load(settings, config.load_sources(path.parent / "sources.yaml"), path.parent)


@pytest.mark.parametrize(("fraction", "per_thousand"), [("1.0", 1000), ("0.01", 10)])
def test_exact_cell_counts(tmp_path, fraction, per_thousand):
    _, imp = _imported(tmp_path)
    for name, published in sorted(imp.persons.items()):
        counts = persons.cell_counts(published["cells"], Decimal(fraction))
        assert list(counts) == [(s, b) for s in SEXES for b in AGE_BANDS]
        for cell, v in published["cells"].items():
            assert counts[cell] == int(v * per_thousand), (name, cell)
        assert sum(counts.values()) == published["total"] * per_thousand  # the fixture's cells add up to its total


def test_decimal_rounding_where_float_differs():
    cells = {c: Decimal("0.0") for c in persons.CELLS}
    cells[("male", "30-34")] = Decimal("32.3")
    cells[("female", "0-4")] = Decimal("0.1")
    got = persons.cell_counts(cells, Decimal("0.005"))
    assert math.floor(32.3 * 1000 * 0.005 + 0.5) == 161  # float: 161.49999999999997
    assert got[("male", "30-34")] == 162  # Decimal: 161.5, half up
    assert got[("female", "0-4")] == 1  # 0.5 rounds up, not to even
    assert persons.round_half_up(Decimal("2.5")) == 3 and persons.round_half_up(Decimal("-0.5")) == -1


def test_cell_count_refusals():
    cells = {c: Decimal("1.0") for c in persons.CELLS}
    with pytest.raises(InvalidInput, match="at most one decimal"):
        persons.cell_counts({**cells, ("male", "85+"): Decimal("1.25")}, Decimal("1"))
    with pytest.raises(InvalidInput, match="no published count"):
        persons.cell_counts({c: v for c, v in cells.items() if c != ("female", "85+")}, Decimal("1"))
    with pytest.raises(InvalidInput, match="fraction"):
        persons.cell_counts(cells, Decimal("0"))
    with pytest.raises(TypeError):
        persons.cell_counts({**cells, ("male", "85+"): 1.0}, Decimal("1"))


def test_persons_match_their_cells_and_repeat_with_the_seed(tmp_path):
    settings, imp = _imported(tmp_path)
    for d in settings.districts_by_code():
        counts = persons.cell_counts(imp.persons[d.name]["cells"], settings.fraction)
        a = persons.generate(d.code, counts, settings.seed)
        b = persons.generate(d.code, counts, settings.seed)
        c = persons.generate(d.code, counts, settings.seed + 1)
        assert a.counts() == counts and len(a) == sum(counts.values())
        assert (a.sex, a.band) == (b.sex, b.band)
        assert (a.sex, a.band) != (c.sex, c.band) and c.counts() == counts
        # shuffled: the first thousand persons are not all of one sex and band
        assert len({(s, x) for s, x in zip(a.sex[:1000], a.band[:1000], strict=True)}) > 20


def test_the_district_code_keeps_draws_apart():
    counts = dict.fromkeys(persons.CELLS, 50)
    a, b = persons.generate("alp", counts, 7), persons.generate("bet", counts, 7)
    assert a.sex != b.sex or a.band != b.band


def test_ids():
    assert ids.person_id("alp", 1) == "alpp0000001" and ids.household_id("bet", 9999999) == "beth9999999"
    assert ids.trip_id("alpp0000001", 12) == "alpp0000001-12"
    for bad in (0, 10**7, -1, True, 1.0):
        with pytest.raises(InvalidInput):
            ids.person_id("alp", bad)
    for bad in ("Alp", "al", "alpha", "a1p"):
        with pytest.raises(InvalidInput):
            ids.household_id(bad, 1)
    for bad in (0, -1, True):
        with pytest.raises(InvalidInput):
            ids.trip_id("alpp0000001", bad)
    with pytest.raises(InvalidInput, match="seven-digit"):
        persons.generate("alp", dict.fromkeys(persons.CELLS, 300_000), 7)


def test_ids_are_unique_sortable_and_usable_in_sumo():
    p = persons.generate("alp", dict.fromkeys(persons.CELLS, 40), 7)
    pids = [p.person_id(i) for i in range(len(p))]
    assert len(set(pids)) == len(pids) == 1440 and pids == sorted(pids)
    assert all(ids.ID_PATTERN.match(x) and ids.sumo_safe(x) for x in pids)
    trips = [ids.trip_id(pids[0], n) for n in (1, 2, 10)]
    assert all(ids.TRIP_PATTERN.match(t) and ids.sumo_safe(t) for t in trips)
    assert not ids.sumo_safe("a b") and not ids.sumo_safe(":alp") and not ids.sumo_safe("a;b") and not ids.sumo_safe("")
