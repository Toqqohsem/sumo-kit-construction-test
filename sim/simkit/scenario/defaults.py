"""SUMO 1.28's vehicle-type defaults per class, read from the image and packaged with simkit (M5b D4; design §3.2).

`python -m simkit.scenario.defaults --out FILE` runs in the image: it starts SUMO through TraCI from SUMO's own tools
folder (no new dependency), defines one type per class with nothing but `vClass`, and reads each parameter back.
- Through `traci.vehicletype`: tau, minGap, speedFactor, speedDev, minGapLat, accel, decel, length, width, mass,
  maxSpeed, impatience.
- From a running vehicle: lcAssertive (any lane-change model) and lcPushy (the sublane model only, so the run sets
  `--lateral-resolution`).
- From SUMO's documentation: jmIgnoreFoeProb and jmDriveAfterRedTime cannot be read when unset (measured in the
  spec review), so their documented defaults are written and labelled `documented`.

The committed output is `simkit/scenario/data/sumo-1.28-defaults.yaml`; a golden test re-reads every `read` value.
TraCI is imported only inside `read()`, so importing this module needs no SUMO.
"""

import argparse
import os
import subprocess
import sys
import tempfile
from pathlib import Path

import yaml

CLASSES = ("bus", "delivery", "motorcycle", "passenger", "trailer", "truck")
TYPE_GETTERS = {
    "accel": "getAccel", "decel": "getDecel", "impatience": "getImpatience", "length": "getLength",
    "mass": "getMass", "maxSpeed": "getMaxSpeed", "minGap": "getMinGap", "minGapLat": "getMinGapLat",
    "speedDev": "getSpeedDeviation", "speedFactor": "getSpeedFactor", "tau": "getTau", "width": "getWidth",
}
VEHICLE_PARAMS = {"lcAssertive": "laneChangeModel.lcAssertive", "lcPushy": "laneChangeModel.lcPushy"}
DOCUMENTED = {"jmIgnoreFoeProb": 0.0, "jmDriveAfterRedTime": -1.0}
DOCUMENTED_URL = ("https://sumo.dlr.de/docs/Definition_of_Vehicles%2C_Vehicle_Types%2C_and_Routes.html"
                  "#junction_model_parameters")
DATA = Path(__file__).resolve().parent / "data" / "sumo-1.28-defaults.yaml"
LATERAL_RESOLUTION = "0.8"  # any value turns the sublane model on, so lcPushy can be read; it changes no default

_NODES = '<nodes><node id="A" x="0" y="0"/><node id="B" x="1000" y="0"/></nodes>'
_EDGES = '<edges><edge id="AB" from="A" to="B" numLanes="1" speed="13.89"/></edges>'


def _traci():
    sys.path.append(os.path.join(os.environ["SUMO_HOME"], "tools"))
    import traci

    return traci


def read() -> dict:
    """Every default this module knows how to read, from the SUMO in this image."""
    traci = _traci()
    with tempfile.TemporaryDirectory(prefix="simkit-defaults-") as tmp:
        t = Path(tmp)
        (t / "n.nod.xml").write_text(_NODES, encoding="utf-8")
        (t / "n.edg.xml").write_text(_EDGES, encoding="utf-8")
        subprocess.run(["netconvert", "-n", "n.nod.xml", "-e", "n.edg.xml", "-o", "net.net.xml"], cwd=t, check=True,
                       capture_output=True)
        types = "".join(f'<vType id="cls.{c}" vClass="{c}"/>' for c in CLASSES)
        trips = "".join(f'<trip id="v.{c}" type="cls.{c}" depart="{k * 20}" from="AB" to="AB"/>'
                        for k, c in enumerate(CLASSES))
        (t / "r.rou.xml").write_text(f"<routes>{types}{trips}</routes>", encoding="utf-8")
        traci.start(["sumo", "-n", str(t / "net.net.xml"), "-r", str(t / "r.rou.xml"), "--no-step-log", "true",
                     "--lateral-resolution", LATERAL_RESOLUTION], label="simkit-defaults")
        try:
            version = traci.getVersion()[1]
            out: dict[str, dict[str, float]] = {}
            for k, c in enumerate(CLASSES):
                tid, vid = f"cls.{c}", f"v.{c}"
                values = {p: round(float(getattr(traci.vehicletype, g)(tid)), 6) for p, g in TYPE_GETTERS.items()}
                traci.simulationStep(k * 20 + 1)
                if vid not in traci.vehicle.getIDList():
                    raise RuntimeError(f"{vid} was not inserted; cannot read its lane-change parameters")
                for p, key in VEHICLE_PARAMS.items():
                    values[p] = round(float(traci.vehicle.getParameter(vid, key)), 6)
                out[c] = values
        finally:
            traci.close()
    return {"sumo_version": version.replace("SUMO ", ""), "classes": out}


def document(measured: dict) -> dict:
    classes = {c: {**v, **DOCUMENTED} for c, v in sorted(measured["classes"].items())}
    read_by = {p: "read: traci.vehicletype" for p in TYPE_GETTERS}
    read_by.update({p: "read: a running vehicle (traci.vehicle.getParameter)" for p in VEHICLE_PARAMS})
    read_by.update({p: f"documented: {DOCUMENTED_URL}" for p in DOCUMENTED})
    return {"note": "Generated in the simulation image by `python -m simkit.scenario.defaults --out FILE`. Do not "
                    "edit: a golden test re-reads every `read` value (M5b D4).",
            "sumo_version": measured["sumo_version"], "read_by": dict(sorted(read_by.items())), "classes": classes}


def load(path: Path = DATA) -> dict:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def dump(doc: dict) -> str:
    return yaml.safe_dump(doc, sort_keys=True, default_flow_style=False, allow_unicode=False)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", required=True, help="where to write the YAML (a mounted, writable path)")
    args = parser.parse_args(argv)
    Path(args.out).write_text(dump(document(read())), encoding="utf-8", newline="\n")
    print(args.out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
