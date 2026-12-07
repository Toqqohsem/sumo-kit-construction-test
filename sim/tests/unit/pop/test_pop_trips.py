"""M5a task 6: trips behind the gate (R3.1-R3.4; D5, D6; design §7). Host-only, on the invented synthetic region and
the invented synthetic trip model."""

import copy
from collections import defaultdict
from pathlib import Path

import popfix
import pytest
import yaml

from simkit.errors import InvalidInput, MissingInput
from simkit.pop import config, households, ids, labour, persons, polygons, sources, trips

ENV = {config.SYNTHETIC_ENV: "1"}
KV = Path(__file__).resolve().parents[4] / "scenarios" / "population"
SYNTH = popfix.FIX / "trip-model-synthetic.yaml"
needs_scenarios = pytest.mark.skipif(not KV.is_dir(), reason="scenarios/ is not in this checkout (inside the image)")


def _raw():
    return yaml.safe_load(SYNTH.read_text(encoding="utf-8"))


def _region(tmp_path):
    path = popfix.region(tmp_path)
    settings = config.load_settings(path)
    imp = sources.load(settings, config.load_sources(path.parent / "sources.yaml"), path.parent)
    areas, _ = polygons.load(path.parent / settings.polygons.file, settings.polygons.sha256,
                             [d.name for d in settings.districts])
    parts = {}
    for d in settings.districts_by_code():
        people = persons.generate(d.code, persons.cell_counts(imp.persons[d.name]["cells"], settings.fraction),
                                  settings.seed)
        hh = households.generate(d.code, d.state, people, household_size=imp.household_size[d.name],
                                 income=imp.income[d.name], vehicles=imp.vehicles[d.name], area=areas[d.name],
                                 head_min_age_band=settings.methods.head_min_age_band, seed=settings.seed)
        lab = labour.generate(d.code, people, district=imp.labour[d.name], state_sex=imp.labour_sex[d.name],
                              sector=imp.sector, occupation=imp.occupation, seed=settings.seed)
        parts[d.name] = (people, hh, lab)
    return settings, areas, parts


def _model(tmp_path, changes=None):
    model, reasons = trips.approved(popfix.trip_model(tmp_path, changes), ENV)
    assert reasons == [] and model is not None
    return model


# ---------------------------------------------------------------- the gate


@needs_scenarios
def test_the_template_fails_with_every_reason():
    reasons = config.gate(config.load_trip_model(KV / "trip-model.yaml"), environ=ENV)
    text = "\n".join(reasons)
    assert "approval missing" in text
    for path in ("day_start", "who_travels.rule", "who_travels.source", "trips_per_day[0].distribution.0",
                 "trips_per_day[0].source", "purposes[0].shares.work", "return_home", "modes[0].shares.car_driver",
                 "depart_profiles[0].bins[0][0]", "depart_profiles[0].bins[0][1]", "depart_profiles[0].bins[0][2]",
                 "depart_profiles[1].bins[0][0]", "depart_profiles[1].source", "destination.rule",
                 "destination.source"):
        assert f"TODO(calibration) at {path}" in reasons, path


def _set(path, value):
    def change(raw):
        node = raw
        for p in path[:-1]:
            node = node[p]
        if value is _DELETE:
            del node[path[-1]]
        else:
            node[path[-1]] = copy.deepcopy(value)
    return change


_DELETE = object()
_BY_STATUS = [{"key": {"labour_status": s}, "distribution": {"0": 0.5, "1": 0.5}, "source": "assumption"}
              for s in ("employed", "unemployed", "outside", "not_working_age")]

GATE_CASES = {
    "approval": (_set(["approval", "by"], None), "approval missing"),
    "day_start": (_set(["day_start"], "25:00"), "is not HH:MM"),
    "todo": (_set(["purposes", 0, "shares", "work"], "TODO(calibration)"), "TODO(calibration) at purposes[0]"),
    "not a number": (_set(["purposes", 0, "shares", "work"], "lots"), "is not a number"),
    "sum": (_set(["purposes", 0, "shares"], {"leisure": 0.4, "work": 0.5}), "not 1"),
    "negative": (_set(["purposes", 0, "shares"], {"leisure": -0.4, "work": 1.4}), "negative"),
    "unknown source": (_set(["destination", "source"], "nope"), "is not an entry in sources"),
    "thin source": (_set(["sources", 0, "where"], ""), "citation, url and where"),
    "assumption on labour_status": (_set(["trips_per_day"], _BY_STATUS), "'assumption' is not enough"),
    "assumption on employed_only": (_set(["who_travels", "rule"], "employed_only"), "'assumption' is not enough"),
    "who rule": (_set(["who_travels", "rule"], "everyone"), "who_travels.rule 'everyone' is not one of"),
    "age bands": (_set(["who_travels"], {"rule": "by_age_band", "source": "synth"}), "must list age bands"),
    "gravity": (_set(["destination", "rule"], "gravity"), "destination.rule 'gravity' is not one of"),
    "straddle": (_set(["depart_profiles", 0, "bins"], [["03:00", "05:00", 1.0]]), "straddles day_start"),
    "overlap": (_set(["purposes"], [{"key": {}, "shares": {"leisure": 0.4, "work": 0.6}, "source": "assumption"},
                                    {"key": {"sex": "female"}, "shares": {"work": 1.0}, "source": "synth"}]),
                "must not overlap"),
    "gap": (lambda raw: raw["modes"].pop(), "no row matches"),
    "return_home": (_set(["return_home"], "yes"), "return_home must be true or false"),
    "vehicle class": (_set(["mode_vehicle", "car_driver"], "truck"), "is not passenger, motorcycle or null"),
    "mode without class": (_set(["mode_vehicle", "motorcycle_rider"], _DELETE), "has no entry in mode_vehicle"),
    "purpose without profile": (_set(["purposes", 0, "shares"], {"leisure": 0.4, "school": 0.1, "work": 0.5}),
                                "'school' has no depart profile"),
    "key field": (_set(["purposes", 0, "key"], {"income": "high"}), "unknown key fields ['income']"),
    "trip count": (_set(["trips_per_day", 0, "distribution"], {"0": 0.5, "two": 0.5}), "is not a trip count"),
    "bin shape": (_set(["depart_profiles", 0, "bins"], [["06:00", 1.0]]), "must be [from, to, share]"),
    # silent overrides, refused (review)
    "two profiles for a purpose": (lambda raw: raw["depart_profiles"].append(copy.deepcopy(raw["depart_profiles"][0])),
                                   "has a depart profile already"),
    "parameters ignored": (_set(["destination", "parameters"], {"beta": 0.1}), "takes no parameters"),
    "age bands ignored": (_set(["who_travels", "age_bands"], ["20-24"]), "read only by the rule by_age_band"),
    # mistyped YAML gives reasons, not a crash (review)
    "source a list": (_set(["destination", "source"], ["synth"]), "must be a sources id or 'assumption'"),
    "source id a list": (_set(["sources", 0, "id"], ["synth"]), "must be a mapping with a text id"),
    "mode_vehicle a list": (_set(["mode_vehicle"], ["passenger"]), "mode_vehicle must be a mapping"),
    "key a list": (_set(["purposes", 0, "key"], ["sex"]), "key must be a mapping"),
    "who a list": (_set(["who_travels"], ["every_person"]), "who_travels must be a mapping"),
    "destination a string": (_set(["destination"], "same_district"), "destination must be a mapping"),
    "profiles a mapping": (_set(["depart_profiles"], {"work": 1}), "depart_profiles must be a list"),
    "trips_per_day an int": (_set(["trips_per_day"], 5), "trips_per_day: no rows"),
    "purposes an int": (_set(["purposes"], 5), "purposes: no rows"),
    "modes an int": (_set(["modes"], 5), "modes: no rows"),
    "distribution an int": (_set(["trips_per_day", 0, "distribution"], 3), "distribution: empty"),
    "zero-width bin": (_set(["depart_profiles", 0, "bins"], [["04:00", "04:00", 1.0]]), "a bin needs a width"),
}


@pytest.mark.parametrize("case", sorted(GATE_CASES))
def test_each_gate_rule(case):
    change, expected = GATE_CASES[case]
    raw = _raw()
    assert config.gate(raw, ENV) == []
    change(raw)
    reasons = config.gate(raw, ENV)
    assert any(expected in r for r in reasons), reasons  # a rule may also cause a knock-on reason, e.g. a gap


def test_a_bin_may_end_at_day_start(tmp_path):
    raw = _raw()
    raw["depart_profiles"][1]["bins"] = [["18:00", "23:59", 0.5], ["00:00", "04:00", 0.5]]  # day_start 04:00
    assert config.gate(raw, ENV) == []
    assert config.map_end_to_day(4 * 3600, 4 * 3600) == 28 * 3600 and config.map_to_day(4 * 3600, 4 * 3600) == 14400
    settings, areas, parts = _region(tmp_path)
    model = _model(tmp_path, {"depart_profiles": raw["depart_profiles"]})
    people, hh, lab = parts["Alpha Vale"]
    t = trips.generate("Alpha Vale", people, lab, hh, model, areas, settings.seed)
    assert max(t.depart_time) < 28 * 3600 and any(v > 26 * 3600 for v in t.depart_time)


def test_a_model_with_a_shape_error_exits_2(tmp_path):
    path = popfix.trip_model(tmp_path, {"extra_field": 1})
    raw = config.load_trip_model(path)
    assert [r for r in config.gate(raw, ENV) if r.startswith(config.SHAPE_REASON)]
    with pytest.raises(InvalidInput, match="is invalid"):
        trips.approved(path, ENV)
    with pytest.raises(MissingInput):
        trips.approved(tmp_path / "none.yaml", ENV)


@pytest.mark.parametrize(("change", "unknown"), [
    (lambda raw: raw.update(destinaton=raw.pop("destination")), "unknown key 'destinaton'"),
    (lambda raw: raw.update(who_travel=raw.pop("who_travels")), "unknown key 'who_travel'"),
    (lambda raw: raw["depart_profiles"][0].update(sourse=raw["depart_profiles"][0].pop("source")),
     "unknown key depart_profiles[0].'sourse'"),
    (lambda raw: raw["approval"].update(approved_by="x"), "unknown key approval.'approved_by'"),
])
def test_a_misspelt_key_exits_2_even_with_other_reasons(tmp_path, change, unknown):
    raw = _raw()
    change(raw)
    path = tmp_path / "model.yaml"
    path.write_text(yaml.safe_dump(raw), encoding="utf-8")
    assert any(unknown in r for r in config.gate(raw, ENV))
    with pytest.raises(InvalidInput, match="is invalid"):
        trips.approved(path, ENV)


@needs_scenarios
def test_the_template_has_no_unknown_keys():
    reasons = config.gate(config.load_trip_model(KV / "trip-model.yaml"), environ=ENV)
    assert not [r for r in reasons if r.startswith(config.SHAPE_REASON)]


def test_a_cited_block_may_read_labour_status():
    raw = _raw()
    raw["trips_per_day"] = [dict(r, source="synth") for r in _BY_STATUS]
    raw["who_travels"] = {"rule": "employed_only", "source": "synth"}
    assert config.gate(raw, ENV) == []


def test_the_synthetic_model_needs_the_test_switch(tmp_path, monkeypatch):
    monkeypatch.delenv(config.SYNTHETIC_ENV, raising=False)
    path = popfix.trip_model(tmp_path)
    for environ in ({}, None, {config.SYNTHETIC_ENV: "true"}):
        model, reasons = trips.approved(path, environ)
        assert model is None and any("synthetic fixture" in r for r in reasons)
    assert trips.approved(None) == (None, ["no trip model given"])
    assert trips.approved(path, ENV)[0] is not None


# ---------------------------------------------------------------- generation


def _check_district(name, people, hh, lab, t, model, areas):
    by_person = defaultdict(list)
    for k in range(len(t)):
        by_person[t.person[k]].append(k)
        tid = t.trip_id(k, people)
        assert tid == f"{people.person_id(t.person[k])}-{t.trip_no[k]}" and ids.TRIP_PATTERN.match(tid)
        assert t.vehicle_class[k] == model.mode_vehicle[t.mode[k]]
        if t.mode[k] == "no_vehicle":
            assert t.vehicle_class[k] is None
        j = hh.member[t.person[k]]
        assert not (t.mode[k] == "car_driver" and not hh.owns_car[j])
        assert not (t.mode[k] == "motorcycle_rider" and not hh.owns_motorcycle[j])
        assert areas[t.destination_district[k]].contains_plain(t.destination_lon[k], t.destination_lat[k])
        assert 6 * 3600 <= t.depart_time[k] < 28 * 3600 and t.depart_time[k] == int(t.depart_time[k])
    for i, ks in by_person.items():
        assert [t.trip_no[k] for k in ks] == list(range(1, len(ks) + 1))
        departs = [t.depart_time[k] for k in ks]
        assert departs == sorted(departs)
        j = hh.member[i]
        home = (hh.home_lon[j], hh.home_lat[j], name)
        first = ks[0]
        assert (t.origin_lon[first], t.origin_lat[first], t.origin_district[first]) == home
        for a, b in zip(ks, ks[1:], strict=False):
            assert (t.origin_lon[b], t.origin_lat[b]) == (t.destination_lon[a], t.destination_lat[a])
        last = (t.destination_lon[ks[-1]], t.destination_lat[ks[-1]], t.destination_district[ks[-1]])
        if len(ks) >= 2:
            assert last == home
        else:
            assert last != home
    return by_person


def test_trips_from_the_synthetic_model(tmp_path):
    settings, areas, parts = _region(tmp_path)
    model = _model(tmp_path)
    total, late = 0, 0
    for name, (people, hh, lab) in parts.items():
        t = trips.generate(name, people, lab, hh, model, areas, settings.seed)
        by_person = _check_district(name, people, hh, lab, t, model, areas)
        assert set(t.destination_district) | set(t.origin_district) == {name}  # same_district
        assert 0.5 < len(by_person) / len(people) < 0.95  # 20% draw no trip
        late += sum(1 for v in t.depart_time if v >= 86_400)
        assert all(v < 86_400 + 2 * 3600 for v in t.depart_time if v >= 86_400)  # 00:00-02:00, next morning
        assert {"no_vehicle", "car_driver", "motorcycle_rider"} <= set(t.mode)
        total += len(t)
        again = trips.generate(name, people, lab, hh, model, areas, settings.seed)
        assert (again.person, again.depart_time, again.mode, again.destination_lon) == \
               (t.person, t.depart_time, t.mode, t.destination_lon)
    assert total > 0 and late > 0


def test_uniform_in_region_and_employed_only(tmp_path):
    settings, areas, parts = _region(tmp_path)
    model = _model(tmp_path, {"destination": {"rule": "uniform_in_region", "parameters": {}, "source": "assumption"},
                              "who_travels": {"rule": "employed_only", "source": "synth"}})
    employed = labour.STATUSES.index("employed")
    for name, (people, hh, lab) in parts.items():
        t = trips.generate(name, people, lab, hh, model, areas, settings.seed)
        _check_district(name, people, hh, lab, t, model, areas)
        assert set(t.destination_district) == set(areas)
        assert all(lab.status[i] == employed for i in t.person)
