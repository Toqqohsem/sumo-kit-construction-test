"""M5a task 5: labour status, sector, occupation, driving style, route familiarity (D9, D10; R2.4, R2.6, R2.8, R3.4).
Host-only, on the invented synthetic region."""

import ast
import inspect
from collections import Counter
from pathlib import Path

import popfix
import pytest

from simkit.errors import InvalidInput
from simkit.pop import (
    AGE_BANDS,
    LABOUR_STATUSES,
    SEXES,
    WORKING_AGE_BANDS,
    config,
    cumulative,
    labour,
    persons,
    sources,
    style,
)
from simkit.pop.config import StyleShares
from simkit.rng import for_purpose

POP = Path(labour.__file__).parent


def _setup(tmp_path):
    path = popfix.region(tmp_path)
    settings = config.load_settings(path)
    imp = sources.load(settings, config.load_sources(path.parent / "sources.yaml"), path.parent)
    return settings, imp


def _labour(settings, imp, d, seed=None):
    people = persons.generate(d.code, persons.cell_counts(imp.persons[d.name]["cells"], settings.fraction),
                              settings.seed)
    lab = labour.generate(d.code, people, district=imp.labour[d.name], state_sex=imp.labour_sex[d.name],
                          sector=imp.sector, occupation=imp.occupation,
                          seed=settings.seed if seed is None else seed)
    return people, lab


def test_ipf_meets_both_margins_and_keeps_the_odds_ratio(tmp_path):
    settings, imp = _setup(tmp_path)
    for d in settings.districts_by_code():
        _, lab = _labour(settings, imp, d)
        t, rows, cols = lab.fitted, lab.margins["rows"], lab.margins["cols"]
        assert all(abs(sum(t[s]) - rows[s]) < 1e-6 for s in range(2))
        assert all(abs(sum(t[s][k] for s in range(2)) - cols[k]) < 1e-6 for k in range(3))
        seed = [[float(imp.labour_sex[d.name][s][k]) for k in LABOUR_STATUSES] for s in SEXES]
        for k in (1, 2):
            want = seed[0][0] * seed[1][k] / (seed[0][k] * seed[1][0])
            got = t[0][0] * t[1][k] / (t[0][k] * t[1][0])
            assert abs(got / want - 1) < 1e-6, (d.name, k)
        assert 1 <= lab.rounds < labour.IPF_MAX_ROUNDS


def test_ipf_stops_on_an_impossible_table():
    with pytest.raises(InvalidInput, match="1,000 rounds"):
        labour.ipf([[1, 0, 0], [0, 1, 1]], [10, 10], [5, 5, 10])
    with pytest.raises(InvalidInput, match="zero seed"):
        labour.ipf([[0, 0, 0], [1, 1, 1]], [5, 5], [4, 3, 3])


def test_largest_remainder_ties_break_in_the_fixed_order():
    assert labour.largest_remainder([1.5, 1.5, 1.0], 4) == [2, 1, 1]
    assert labour.largest_remainder([0.5, 0.5, 1.0], 2) == [1, 0, 1]
    assert labour.largest_remainder([2.7, 0.2, 1.1], 4) == [3, 0, 1]
    assert labour.largest_remainder([0.4, 0.3, 0.3], 1) == [1, 0, 0]
    with pytest.raises(InvalidInput):
        labour.largest_remainder([1.0, 1.0, 1.0], 7)


def test_statuses_sectors_and_jobs(tmp_path):
    settings, imp = _setup(tmp_path)
    working = {AGE_BANDS.index(b) for b in WORKING_AGE_BANDS}
    employed = LABOUR_STATUSES.index("employed")
    for d in settings.districts_by_code():
        people, lab = _labour(settings, imp, d)
        got = [[0, 0, 0], [0, 0, 0]]
        for i in range(len(people)):
            st = lab.status[i]
            if people.band[i] in working:
                assert st != labour.NOT_WORKING_AGE
                got[people.sex[i]][st] += 1
            else:
                assert labour.STATUSES[st] == "not_working_age"
            assert (lab.sector[i] is not None) == (st == employed) == (lab.job[i] is not None)
        assert got == lab.counts
        assert all(j != "overall" for j in lab.job if j)
        _, again = _labour(settings, imp, d)
        assert (again.status, again.sector, again.job) == (lab.status, lab.sector, lab.job)
        _, other = _labour(settings, imp, d, seed=settings.seed + 1)
        assert other.counts == lab.counts and other.status != lab.status


def test_sector_and_job_mixes_are_by_sex(tmp_path):
    settings, imp = _setup(tmp_path)
    by_sex = {s: (Counter(), Counter()) for s in SEXES}
    for d in settings.districts_by_code():
        people, lab = _labour(settings, imp, d)
        for i in range(len(people)):
            if lab.sector[i]:
                by_sex[SEXES[people.sex[i]]][0][lab.sector[i]] += 1
                by_sex[SEXES[people.sex[i]]][1][lab.job[i]] += 1
    for s in SEXES:
        sectors, jobs = by_sex[s]
        n = sum(sectors.values())
        for k, share in imp.sector[s].items():
            assert abs(sectors[k] / n - float(share)) < 0.035, (s, k)
        total = sum(imp.occupation[s].values())
        for k, v in imp.occupation[s].items():
            assert abs(jobs[k] / n - float(v / total)) < 0.035, (s, k)
    assert imp.sector["female"]["services"] != imp.sector["male"]["services"]
    f, m = by_sex["female"][0], by_sex["male"][0]
    assert f["services"] / sum(f.values()) - m["services"] / sum(m.values()) > 0.1


def test_categories_draw_in_sorted_order():
    assert cumulative({"b": 1, "a": 3}) == (("a", "b"), [3.0, 4.0])
    with pytest.raises(ValueError):
        cumulative({"a": 0})


def test_style_is_null_without_shares_and_drawn_from_shares_alone(tmp_path):
    assert style.assign("alp", 5, None, 7) == [None] * 5
    shares = StyleShares(source="invented", shares={"calm": 0.5, "assertive": 0.2, "average": 0.3})
    got = style.assign("alp", 20_000, shares, 7)
    counts = Counter(got)
    assert set(counts) == {"calm", "assertive", "average"}
    assert all(abs(counts[k] / 20_000 - v) < 0.015 for k, v in shares.shares.items())
    assert got == style.assign("alp", 20_000, shares, 7)
    assert list(inspect.signature(style.draw).parameters) == ["shares", "rng"]
    assert style.draw({"only": 1.0}, for_purpose(7, "x")) == "only"


def test_style_draw_has_a_single_call_site():
    calls = []
    for path in sorted(POP.glob("*.py")):
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if isinstance(node, ast.Call):
                f = node.func
                name = f.id if isinstance(f, ast.Name) else f.attr if isinstance(f, ast.Attribute) else None
                if name == "draw":
                    calls.append((path.name, [ast.unparse(a) for a in node.args], node.keywords))
    assert calls == [("style.py", ["shares.shares", "rng"], [])]


def test_route_familiarity_is_null():
    assert style.route_familiarity(3) == [None, None, None]
