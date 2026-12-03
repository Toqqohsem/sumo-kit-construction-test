"""Compare a candidate probe's outputs (M2 task 1, design §2).

Run in a python:3.12 container with pyarrow, on the folder probe_inside.sh wrote.
Prints row counts for the XML and Parquet paths, the Parquet column types, and the MESO
vehroute checks. Exit 0 when the micro XML and MESO runs produced their outputs.
"""

import sys
import xml.etree.ElementTree as ET
from pathlib import Path


def count(path: Path, tag: str) -> int | None:
    if not path.exists():
        return None
    return sum(1 for _, el in ET.iterparse(path) if el.tag == tag)


def stats(path: Path) -> dict[str, str]:
    if not path.exists():
        return {}
    root = ET.parse(path).getroot()
    out = {}
    for el in root:
        for k, v in el.attrib.items():
            out[f"{el.tag}.{k}"] = v
    return out


def parquet_info(path: Path):
    if not path.exists():
        return None, None
    import pyarrow.parquet as pq

    t = pq.read_table(path)
    return t.num_rows, {f.name: str(f.type) for f in t.schema}


def main(out: Path) -> int:
    ok = True
    print("== row counts (xml vs parquet)")
    for name, xml_tag in [("tripinfo", "tripinfo"), ("edgedata", "edge"), ("e2", "interval")]:
        n_xml = count(out / f"{name}.xml", xml_tag)
        n_pq, types = parquet_info(out / f"{name}.parquet")
        same = "equal" if n_xml is not None and n_xml == n_pq else "DIFFERENT"
        print(f"{name}: xml={n_xml} parquet={n_pq} -> {same}")
        if types:
            floats = sorted({t for t in types.values() if "float" in t or "double" in t})
            print(f"  parquet columns={len(types)} float types={floats}")
            print(f"  first columns: {list(types)[:6]}")
        if n_xml is None:
            ok = False
    s = stats(out / "stats_xml.xml")
    print(f"stats_xml: inserted={s.get('vehicles.inserted')} loaded={s.get('vehicles.loaded')} "
          f"waiting={s.get('vehicles.waiting')} teleports={s.get('teleports.total')}")

    print("== meso")
    veh = out / "vehroutes.xml"
    if veh.exists():
        n = with_exit = 0
        for _, el in ET.iterparse(veh):
            if el.tag == "vehicle":
                n += 1
                route = el.find("route")
                if route is not None and route.get("exitTimes"):
                    edges = route.get("edges", "").split()
                    times = route.get("exitTimes", "").split()
                    with_exit += int(len(edges) == len(times))
        print(f"vehroutes: vehicles={n} with one exit time per edge={with_exit}")
        sm = stats(out / "stats_meso.xml")
        print(f"stats_meso: inserted={sm.get('vehicles.inserted')} teleports={sm.get('teleports.total')}")
        ok = ok and n > 0
    else:
        print("vehroutes: MISSING")
        ok = False
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1])))
