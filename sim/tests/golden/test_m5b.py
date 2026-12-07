"""M5b golden runs (design §11; R7.2, R7.3): the golden persona mix under two conditions, with deliveries.

Real SUMO 1.28.0 inside the image (`pytest -m golden`), through the same `simkit run` path a study takes. For each
condition (dry on world w2-dry, golden-storm-v0 on w2-storm), one delivery run (3 x golden-mixer-v0 from 22:01,
2-minute headway, gate east) and its no-delivery baseline, on M2's golden store with the invented libraries placed as
`sim study start` places them. scenarios/studies/golden-m5b.yaml expands to the same four variant ids.

The module imports without SUMO and reads no files at import time (M2 R12.2).
"""

import collections
import gzip
import json
import xml.etree.ElementTree as ET

import pyarrow.parquet as pq
import pytest
from conftest import GOLDEN, M5B_DELIVERY, M5B_WORLDS, STUDY, m5b_variants, make_golden_store, place_libraries

from simkit import cli
from simkit.scenario import deliveries, schedule

pytestmark = pytest.mark.golden
DRY, STORM = "dry", "golden-storm-v0"
STORM_S = (79500, 79800)  # 22:05-22:10 MYT in SUMO seconds: golden-storm-v0's invented window
BEFORE_S = (79200, 79500)  # the edgeData interval before it (run-config edgedata_period_s: 300)
AFTER_S = (79800, 80100)  # and the one after it
DELIVERY_TYPE = deliveries.type_id(M5B_DELIVERY["fleet"])
MEMBERS = {f"persona.passenger.{s}" for s in ("angry", "anxious", "careful", "dissociative", "risky")}


@pytest.fixture(scope="module")
def runs(tmp_path_factory):
    """Run the four variants once for the module: {(condition, baseline): (exit code, record, tables)}."""
    tmp = tmp_path_factory.mktemp("m5b")
    variants = m5b_variants()
    root = make_golden_store(tmp / "store", variants)
    place_libraries(root)
    out = {}
    with pytest.MonkeyPatch.context() as mp:
        mp.delenv("ECS_CONTAINER_METADATA_URI_V4", raising=False)
        mp.setenv("SIMKIT_IMAGE_DIGEST", "golden-test")
        for v in variants:
            vid = v["variant_id"]
            code = cli.run_session(root.as_uri(), STUDY, vid, tmp / f"work-{vid}", None)
            path = root / f"runs/study_id={STUDY}/{vid}.json"
            rec = json.loads(path.read_text(encoding="utf-8")) if path.exists() else None
            tables = {name: pq.read_table(root / f"results/{name}/study_id={STUDY}/{vid}.parquet").to_pylist()
                      for name in ("tripinfo", "edgedata")} if code == 0 else {}
            out[(v["scenario"]["condition"], v["baseline"])] = (code, rec, tables)
    return out


def world_vehicles(condition: str) -> dict[str, dict]:
    """The world's record of each background vehicle: its drawn member type and speed factor."""
    routes = GOLDEN / "worlds" / M5B_WORLDS[condition] / "routes.rou.xml.gz"
    with gzip.open(routes, "rb") as f:
        return {v.get("id"): {"type": v.get("type"), "speedFactor": float(v.get("speedFactor"))}
                for v in ET.parse(f).getroot().iter("vehicle")}


def speeds(edgedata: list[dict], interval: tuple[int, int]) -> dict[str, float]:
    """Mean speed per edge in one edgeData interval, for edges that saw a vehicle."""
    return {r["edge_id"]: r["speed"] for r in edgedata
            if (r["interval_begin"], r["interval_end"]) == interval and r["sampled_seconds"] > 0}


# 1. The four runs complete and are valid, and their run records say what M5b generated (R7.2, R6.2)
def test_runs_complete(runs):
    assert set(runs) == {(c, b) for c in (DRY, STORM) for b in (False, True)}
    for (condition, baseline), (code, rec, _) in runs.items():
        assert code == 0 and rec is not None, (condition, baseline)
        assert rec["quality_gate"]["valid"], (condition, baseline, rec["quality_gate"])
        sc = rec["scenario"]
        assert sc["libraries"]["personas/golden-mix-v0"], (condition, baseline)
        assert "personas.add.xml" in sc["generated"]
        assert ("deliveries.rou.xml" in sc["generated"]) is not baseline
        assert ("condition.add.xml" in sc["generated"]) is (condition == STORM)
        assert sc["calibrated"] is False  # every golden library is invented
        assert sc["condition_window_s"] == (list(STORM_S) if condition == STORM else None)


# 2. tripinfo holds the persona member types, each vehicle's as its world drew it (R2.5, R7.2)
def test_tripinfo_holds_the_worlds_member_types(runs):
    for (condition, baseline), (_, _, tables) in runs.items():
        world = world_vehicles(condition)
        background = [r for r in tables["tripinfo"] if not r["vtype"].startswith("delivery.")]
        assert {r["vehicle_id"] for r in background} == set(world), (condition, baseline)
        assert {r["vtype"] for r in background} <= MEMBERS  # members, never the distribution
        for r in background:
            assert r["vtype"] == world[r["vehicle_id"]]["type"], r["vehicle_id"]
            assert r["speed_factor"] == pytest.approx(world[r["vehicle_id"]]["speedFactor"], abs=0.005), r


# 3. Every due delivery appears as a delivery.golden-mixer-v0 row (R7.2, R3.3)
def test_due_deliveries_appear_in_tripinfo(runs):
    d = M5B_DELIVERY
    planned = schedule.departures(d["first_departure"], d["headway_min"], d["count"], "22:00", "22:15")
    assert planned == [79260, 79380, 79500]  # 22:01, 22:03, 22:05: all inside [79200, 80100)
    want = {deliveries.vehicle_id(d["fleet"], 0, n): t for n, t in enumerate(planned, start=1)}
    for condition in (DRY, STORM):
        _, rec, tables = runs[(condition, False)]
        assert rec["scenario"]["deliveries_planned"] == rec["scenario"]["deliveries_due"] == len(want)
        rows = {r["vehicle_id"]: r for r in tables["tripinfo"] if r["vtype"] == DELIVERY_TYPE}
        assert set(rows) == set(want), condition
        assert not [r for r in tables["tripinfo"] if r["vtype"].startswith("delivery.") and r["vtype"] != DELIVERY_TYPE]
        for vid, t in want.items():
            assert rows[vid]["depart"] >= t and rows[vid]["finished"], (condition, rows[vid])


# 4. The baselines hold no delivery (R5.7; M4 R2.2)
def test_baselines_hold_no_delivery(runs):
    for condition in (DRY, STORM):
        _, rec, tables = runs[(condition, True)]
        assert not [r for r in tables["tripinfo"] if r["vtype"].startswith("delivery.")], condition
        assert rec["scenario"]["deliveries_planned"] == rec["scenario"]["deliveries_due"] == 0


# 5. The storm lowers speeds inside 22:05-22:10 and nowhere before it (R5.1, R7.2)
def test_storm_speeds_drop_inside_its_window(runs, capsys):
    for baseline in (False, True):
        dry, storm = runs[(DRY, baseline)][2]["edgedata"], runs[(STORM, baseline)][2]["edgedata"]
        assert speeds(storm, BEFORE_S) == speeds(dry, BEFORE_S), baseline  # the same run until the sign switches
        d, s = speeds(dry, STORM_S), speeds(storm, STORM_S)
        both = sorted(set(d) & set(s))
        assert both, baseline
        for edge in both:
            assert s[edge] < d[edge], (baseline, edge, d[edge], s[edge])
        # and the signs restore the limits at 22:10: every edge speeds up again in the storm run (review C10)
        after = speeds(storm, AFTER_S)
        for edge in sorted(set(after) & set(s)):
            assert after[edge] > s[edge], (baseline, edge, s[edge], after[edge])
        with capsys.disabled():
            print(f"\n[m5b golden] baseline={baseline} 22:05-22:10 mean speed (m/s), dry -> storm: "
                  + ", ".join(f"{e} {d[e]:.2f} -> {s[e]:.2f}" for e in both))


# 6. The persona mix per condition (printed; design §11)
def test_print_persona_mix(runs, capsys):
    for (condition, baseline), (_, rec, tables) in sorted(runs.items()):
        mix = collections.Counter(r["vtype"] for r in tables["tripinfo"])
        valid = rec["quality_gate"]["valid"]
        with capsys.disabled():
            print(f"\n[m5b golden] {condition} baseline={baseline} valid={valid}: "
                  + ", ".join(f"{t} {n}" for t, n in sorted(mix.items())))
        assert sum(mix[m] for m in MEMBERS) == len(world_vehicles(condition))


def test_world_routes_are_sorted_and_hold_no_types():
    """The w2 worlds are route files a session can load next to its persona file (design §11)."""
    for world in M5B_WORLDS.values():
        with gzip.open(GOLDEN / "worlds" / world / "routes.rou.xml.gz", "rb") as f:
            root = ET.parse(f).getroot()
        assert not root.findall("vType") and not root.findall("vTypeDistribution")
        departs = [float(v.get("depart")) for v in root.iter("vehicle")]
        assert departs == sorted(departs) and 79200 <= departs[0] and departs[-1] < 80100
        assert all(v.get("type") in MEMBERS and v.get("speedFactor") for v in root.iter("vehicle"))
        assert all(r.get("exitTimes") for r in root.iter("route"))


def test_same_routes_in_both_worlds():
    def read(world: str) -> bytes:
        return gzip.decompress((GOLDEN / "worlds" / world / "routes.rou.xml.gz").read_bytes())

    assert read(M5B_WORLDS[DRY]) == read(M5B_WORLDS[STORM])
    manifests = [json.loads((GOLDEN / "worlds" / w / "manifest.json").read_text(encoding="utf-8"))
                 for w in M5B_WORLDS.values()]
    assert [m["condition"] for m in manifests] == list(M5B_WORLDS)
    assert manifests[0]["sha256"] == manifests[1]["sha256"]
