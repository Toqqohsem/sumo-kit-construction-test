"""M5a task 4: households, income, vehicles and home places (D8, D11; R2.2, R2.3, R2.5, R2.7). Host-only, on the
invented synthetic region."""

import json
import math
import statistics
from decimal import Decimal

import popfix
import pytest

from simkit.errors import InvalidInput, MissingInput
from simkit.pop import AGE_BANDS, config, households, persons, polygons, sources
from simkit.pop.config import IncomeBands, PovertyLine
from simkit.pop.sources import sha256_file
from simkit.rng import for_purpose


def _region(tmp_path, **kw):
    path = popfix.region(tmp_path, **kw)
    settings = config.load_settings(path)
    imp = sources.load(settings, config.load_sources(path.parent / "sources.yaml"), path.parent)
    areas, _ = polygons.load(path.parent / settings.polygons.file, settings.polygons.sha256,
                             [d.name for d in settings.districts])
    return settings, imp, areas


def _district(settings, imp, areas, d, head_band=None):
    people = persons.generate(d.code, persons.cell_counts(imp.persons[d.name]["cells"], settings.fraction),
                              settings.seed)
    hh = households.generate(d.code, d.state, people, household_size=imp.household_size[d.name],
                             income=imp.income[d.name], vehicles=imp.vehicles[d.name], area=areas[d.name],
                             head_min_age_band=head_band or settings.methods.head_min_age_band, seed=settings.seed)
    return people, hh


# ---------------------------------------------------------------- sizes


@pytest.mark.parametrize("m", [1.01, 1.5, 2.2, 3.2, 3.6, 4.7, 9.0])
def test_lambda_hits_the_mean(m):
    lam = households.solve_lambda(m)
    assert 0 < lam < m and abs(households.ztp_mean(lam) - m) <= 1e-12


@pytest.mark.parametrize("m", [1.0, 0.9, 0.0])
def test_lambda_stops_at_or_below_one(m):
    with pytest.raises(InvalidInput, match="not above 1"):
        households.solve_lambda(m)


def test_inversion_draws_are_zero_truncated():
    lam = households.solve_lambda(3.6)
    rng = for_purpose(7, "test")
    draws = [households.draw_size(rng, lam) for _ in range(100_000)]
    assert min(draws) == 1 and abs(statistics.fmean(draws) - 3.6) < 0.02
    p1 = lam / math.expm1(lam)
    assert abs(draws.count(1) / len(draws) - p1) < 0.005


def test_sizes_reach_the_persons_exactly():
    got = households.sizes("alp", 10_000, 3.6, 7)
    assert sum(got) == 10_000 and min(got) >= 1
    assert got == households.sizes("alp", 10_000, 3.6, 7) and got != households.sizes("alp", 10_000, 3.6, 8)


# ---------------------------------------------------------------- members


def test_every_person_in_one_household_with_an_adult_head(tmp_path):
    settings, imp, areas = _region(tmp_path)
    floor = AGE_BANDS.index("20-24")
    for d in settings.districts_by_code():
        people, hh = _district(settings, imp, areas, d)
        assert len(hh.member) == len(people)
        seen = [0] * len(hh)
        adult = [False] * len(hh)
        for i, j in enumerate(hh.member):
            seen[j] += 1
            adult[j] = adult[j] or people.band[i] >= floor
        assert seen == hh.size and all(adult)
        mean = len(people) / len(hh)
        assert abs(mean - float(imp.household_size[d.name])) < 0.1, (d.name, mean)
        assert hh.household_id(0) == f"{d.code}h0000001"


def test_too_few_heads_stops(tmp_path):
    settings, imp, areas = _region(tmp_path)
    with pytest.raises(InvalidInput, match="cannot head"):
        _district(settings, imp, areas, settings.districts[0], head_band="85+")


def test_households_repeat_with_the_seed(tmp_path):
    settings, imp, areas = _region(tmp_path)
    d = settings.districts[0]
    _, a = _district(settings, imp, areas, d)
    _, b = _district(settings, imp, areas, d)
    assert (a.size, a.member, a.income, a.owns_car, a.owns_motorcycle, a.home_lon, a.home_lat) == \
           (b.size, b.member, b.income, b.owns_car, b.owns_motorcycle, b.home_lon, b.home_lat)


# ---------------------------------------------------------------- income


def test_the_lognormal_fit():
    mu, sigma = households.fit_lognormal(Decimal("9000"), Decimal("7000"))
    assert math.isclose(math.exp(mu), 7000, rel_tol=1e-12)
    assert math.isclose(math.exp(mu + sigma**2 / 2), 9000, rel_tol=1e-12)
    draws = households.incomes("alp", 200_000, Decimal("9000"), Decimal("7000"), 7)
    assert abs(statistics.median(draws) / 7000 - 1) < 0.01 and abs(statistics.fmean(draws) / 9000 - 1) < 0.02
    assert all(isinstance(v, int) for v in draws[:10])
    for mean, median in (("7000", "7000"), ("6000", "7000"), ("10", "0")):
        with pytest.raises(InvalidInput, match="no log-normal"):
            households.fit_lognormal(Decimal(mean), Decimal(median))


def test_bands_and_poverty_line():
    from array import array

    values = array("l", [0, 4849, 4850, 10959, 10960, 99999])
    bands = IncomeBands(source="x", bands=[{"name": "B40", "min_rm": 0, "max_rm": 4849},
                                           {"name": "M40", "min_rm": 4850, "max_rm": 10959},
                                           {"name": "T20", "min_rm": 10960}])
    assert households.income_bands(values, bands) == ["B40", "B40", "M40", "M40", "T20", "T20"]
    assert households.income_bands(values, None) == [None] * 6
    gap = IncomeBands(source="x", bands=[{"name": "low", "min_rm": 0, "max_rm": 100}])
    with pytest.raises(InvalidInput, match="income bands"):
        households.income_bands(values, gap)
    line = PovertyLine(source="x", by_state={"Synth State": 2500})
    assert households.below_line(array("l", [2499, 2500]), line, "Synth State") == [True, False]
    with pytest.raises(InvalidInput, match="no value for state"):
        households.below_line(values, line, "Elsewhere")


# ---------------------------------------------------------------- vehicles


def test_exact_vehicle_counts(tmp_path):
    settings, imp, areas = _region(tmp_path)
    for d in settings.districts_by_code():
        _, hh = _district(settings, imp, areas, d)
        car, moto = imp.vehicles[d.name]
        assert sum(hh.owns_car) == persons.round_half_up(car * len(hh))
        assert sum(hh.owns_motorcycle) == persons.round_half_up(moto * len(hh))
        assert hh.owns_car != hh.owns_motorcycle  # drawn independently (D15)
    assert sum(households.flags("alp", "car", Decimal("0.5"), 5, 7)) == 3  # 2.5 rounds half up


# ---------------------------------------------------------------- polygons and homes


def _star(n=2000, hole=True):
    outer = []
    for i in range(n):
        a = 2 * math.pi * i / n
        r = 0.1 if i % 2 == 0 else 0.06
        outer.append([round(r * math.cos(a), 9), round(r * math.sin(a), 9)])
    outer.append(outer[0])
    rings = [outer]
    if hole:
        rings.append([[-0.02, -0.02], [0.02, -0.02], [0.02, 0.02], [-0.02, 0.02], [-0.02, -0.02]])
    return {"type": "MultiPolygon", "coordinates": [rings, [[[0.2, 0.2], [0.3, 0.2], [0.25, 0.3], [0.2, 0.2]]]]}


def test_band_index_agrees_with_a_plain_ray_cast(tmp_path):
    star = polygons._area("Star", _star())
    assert len(star.bands) == 250 and star.vertices == 2007
    _, _, areas = _region(tmp_path)
    rng = for_purpose(7, "pip-test")
    for area in (star, *areas.values()):
        minx, miny, maxx, maxy = area.bbox
        inside = 0
        for _ in range(20_000):
            x, y = round(rng.uniform(minx, maxx), 6), round(rng.uniform(miny, maxy), 6)
            got = area.contains(x, y)
            assert got == area.contains_plain(x, y), (area.district, x, y)
            inside += got
        assert 0 < inside < 20_000
    assert star.contains(0.05, 0.0) and not star.contains(0.0, 0.0) and star.contains(0.25, 0.25)
    alpha, beta = areas["Alpha Vale"], areas["Beta Ridge"]
    assert alpha.contains(0.02, 0.02) and not alpha.contains(0.05, 0.05)  # the hole
    assert beta.contains(0.15, 0.02) and beta.contains(0.15, 0.07) and not beta.contains(0.15, 0.055)


def test_band_index_at_vertices_band_edges_and_the_bounding_box():
    # the only latitudes where a band bug could show: a vertex's, a band edge, miny and maxy
    star = polygons._area("Star", _star())
    minx, miny, maxx, maxy = star.bbox
    ys = {miny, maxy} | {miny + k * star.band_height for k in range(len(star.bands) + 1)}
    ys |= {y for ring in star.rings for _, y in ring[::7]}
    xs = [minx + (maxx - minx) * i / 40 for i in range(41)] + [x for ring in star.rings for x, _ in ring[::97]]
    for y in sorted(ys):
        for x in xs:
            assert star.contains(x, y) == star.contains_plain(x, y), (x, y)


def test_m5a_reads_the_region_geojson_m3_writes(tmp_path):
    # M3 writes region.geojson with simkit.net.cli.region_geojson (M3 R1.4); M5a must read exactly that, and agree
    # with M3's own point-in-polygon on every point.
    from types import SimpleNamespace

    from simkit.net import cli as net_cli
    from simkit.net import polygon as net_polygon

    fixture = popfix.polygons()
    matches, polys = [], {}
    for i, f in enumerate(fixture["features"], start=1):
        matches.append(SimpleNamespace(district=f["properties"]["district"], relation=i, osm_name=f"name {i}",
                                       admin_level=6))
        polys[i] = net_polygon.from_geojson(f["geometry"])
    written = net_cli.region_geojson("synthland", matches, polys, "ab" * 32)
    path = tmp_path / "region.geojson"
    path.write_text(json.dumps(written, separators=(",", ":")), encoding="utf-8")
    areas, extract = polygons.load(path, sha256_file(path), ["Alpha Vale", "Beta Ridge"])
    assert extract == "ab" * 32
    rng = for_purpose(7, "m3-agreement")
    for i, name in enumerate(["Alpha Vale", "Beta Ridge"], start=1):
        minx, miny, maxx, maxy = areas[name].bbox
        for _ in range(5000):
            x, y = round(rng.uniform(minx, maxx), 6), round(rng.uniform(miny, maxy), 6)
            assert areas[name].contains(x, y) == net_polygon.contains(polys[i], x, y), (name, x, y)


def test_the_polygons_file_needs_its_extract_hash(tmp_path):
    names = ["Alpha Vale", "Beta Ridge"]
    for value in (None, "", "abc", "F" * 64):
        data = popfix.polygons()
        if value is None:
            del data["extract_sha256"]
        else:
            data["extract_sha256"] = value
        f = tmp_path / "p.geojson"
        f.write_text(json.dumps(data), encoding="utf-8")
        with pytest.raises(InvalidInput, match="extract_sha256"):
            polygons.load(f, sha256_file(f), names)


def test_every_home_lies_inside_its_district(tmp_path):
    settings, imp, areas = _region(tmp_path)
    for d in settings.districts_by_code():
        _, hh = _district(settings, imp, areas, d)
        area = areas[d.name]
        assert len(hh.home_lon) == len(hh) and hh.home_tries >= len(hh)
        for x, y in zip(hh.home_lon, hh.home_lat, strict=True):
            assert round(x, 6) == x and round(y, 6) == y
            assert area.contains_plain(x, y)
        assert not any(0.04 < x < 0.06 and 0.04 < y < 0.06 for x, y in zip(hh.home_lon, hh.home_lat, strict=True)) \
            or d.name != "Alpha Vale"


def test_the_polygons_file_is_checked(tmp_path):
    path = popfix.region(tmp_path)
    settings = config.load_settings(path)
    poly = path.parent / settings.polygons.file
    names = [d.name for d in settings.districts]
    _, extract = polygons.load(poly, settings.polygons.sha256, names)
    assert extract == "0" * 64
    with pytest.raises(InvalidInput, match="no sha256"):
        polygons.load(poly, None, names)
    with pytest.raises(InvalidInput, match="settings pin"):
        polygons.load(poly, "f" * 64, names)
    with pytest.raises(MissingInput):
        polygons.load(path.parent / "none.geojson", "f" * 64, names)
    with pytest.raises(InvalidInput, match="extra \\['Beta Ridge'\\]"):
        polygons.load(poly, settings.polygons.sha256, names[:1])
    data = popfix.polygons()
    data["features"] = data["features"][:1]
    short = tmp_path / "short.geojson"
    short.write_text(json.dumps(data), encoding="utf-8")
    with pytest.raises(InvalidInput, match="missing \\['Beta Ridge'\\]"):
        polygons.load(short, sha256_file(short), names)
    data = popfix.polygons()
    data["features"][0]["geometry"]["type"] = "Polygon"
    bad = tmp_path / "bad.geojson"
    bad.write_text(json.dumps(data), encoding="utf-8")
    with pytest.raises(InvalidInput, match="not a MultiPolygon"):
        polygons.load(bad, sha256_file(bad), names)
