#!/bin/sh
# M3 task 2: confirm every option M3 uses against the pinned image's own --help (sumo.md; AGENTS §11 rule 2),
# and answer design questions (a)-(f) by running the tools on the synthetic clean fixture.
# Run inside the image, with no network:
#   docker run --rm --network none -v "$PWD/sim/tools:/t:ro" simkit:dev sh /t/check_net_options.sh
# Exits non-zero if an option is missing or an answer contradicts design §4 or §6.
set -eu
fail=0
bad() { echo "FAIL $*"; fail=1; }
ok() { echo "PASS $*"; }

cfg="$(python -c 'import simkit.net, pathlib; print(pathlib.Path(simkit.net.__file__).parent / "netconvert.osm.cfg")')"
fixture=/opt/simkit/tests/golden/net_build/osm/clean.osm
w="$(mktemp -d)"
trap 'rm -rf "$w"' EXIT

echo "== versions"
netconvert --version | head -n 3
sumo --version | head -n 1
osmium --version | head -n 1
echo "SUMO_HOME=$SUMO_HOME"

# --- options named in --help ------------------------------------------------------------------------------
netconvert --help > "$w/netconvert.help"
sumo --help > "$w/sumo.help"
python "$SUMO_HOME/tools/randomTrips.py" --help > "$w/randomtrips.help"
duarouter --help > "$w/duarouter.help"
has() {  # has <help file> <tool> <option>...
    f="$1"; tool="$2"; shift 2
    for o in "$@"; do
        if grep -q -- "$o\b" "$f"; then ok "$tool $o"; else bad "$tool has no $o"; fi
    done
}
echo "== netconvert options (design §4, the review pack, the build's paths)"
has "$w/netconvert.help" netconvert --osm-files --output-file --type-files --lefthand --proj.utm \
    --output.original-names --output.street-names --keep-edges.by-vclass --geometry.remove \
    --roundabouts.guess --ramps.guess --junctions.join --tls.join --sumo-net-file --keep-edges.in-boundary \
    --save-template
echo "== sumo options (the test run)"
has "$w/sumo.help" sumo --net-file --route-files --begin --end --statistic-output --no-step-log --seed \
    --time-to-teleport
echo "== randomTrips.py options (the test run)"
has "$w/randomtrips.help" randomTrips.py --net-file --seed --period --begin --end --no-validate --vclass \
    --output-trip-file
echo "== duarouter options (the test run's route check)"
has "$w/duarouter.help" duarouter --net-file --route-files --write-trips --ignore-errors --seed --no-step-log \
    --output-file
echo "== osmium sub-commands and options (osm.py)"
for sc in fileinfo tags-filter cat export extract getid merge; do
    osmium "$sc" --help > "$w/osmium-$sc.help" 2>&1 || bad "osmium $sc --help failed"
done
has "$w/osmium-fileinfo.help" "osmium fileinfo" --get --extended
has "$w/osmium-tags-filter.help" "osmium tags-filter" --output --overwrite --no-progress
has "$w/osmium-cat.help" "osmium cat" --object-type --output-format --output --overwrite --no-progress
has "$w/osmium-export.help" "osmium export" --geometry-types --add-unique-id --attributes --output-format \
    --output --overwrite --no-progress
has "$w/osmium-extract.help" "osmium extract" --config --polygon --strategy --set-bounds --overwrite --no-progress
has "$w/osmium-getid.help" "osmium getid" --id-file --add-referenced --output-format --output --overwrite \
    --no-progress
has "$w/osmium-merge.help" "osmium merge" --output --overwrite --no-progress

# --- defaults, from netconvert's own template -------------------------------------------------------------
netconvert --save-template "$w/template.netccfg" > /dev/null
default_of() { sed -n "s/.*<$1 value=\"\([^\"]*\)\".*/\1/p" "$w/template.netccfg" | head -n 1; }
echo "== defaults (design §4 table)"
for o in lefthand proj.utm output.original-names output.street-names geometry.remove roundabouts.guess \
         ramps.guess junctions.join tls.join tls.guess-signals tls.default-type; do
    echo "default $o = $(default_of "$o")"
done

# --- (a) PBF input ------------------------------------------------------------------------------------------
osmium cat "$fixture" -o "$w/clean.osm.pbf" --no-progress
if netconvert -c "$cfg" --osm-files "$w/clean.osm.pbf" --output-file "$w/pbf.net.xml" > "$w/pbf.log" 2>&1; then
    echo "ANSWER (a) netconvert reads .osm.pbf directly: yes"
else
    echo "ANSWER (a) netconvert reads .osm.pbf directly: no ($(tail -n 1 "$w/pbf.log"))"
fi
osmium cat "$w/clean.osm.pbf" -o "$w/clean.osm.gz" --no-progress  # what the build feeds netconvert
if netconvert -c "$cfg" --osm-files "$w/clean.osm.gz" --output-file "$w/gz.net.xml" > "$w/gz.log" 2>&1; then
    ok "ANSWER (a) netconvert reads the gzipped OSM XML the build gives it"
else
    bad "ANSWER (a) netconvert cannot read .osm.gz: $(tail -n 1 "$w/gz.log")"
fi

# --- (b) projection with and without --proj.utm -------------------------------------------------------------
netconvert --osm-files "$fixture" --output-file "$w/noproj.net.xml" > /dev/null 2>&1
echo "ANSWER (b) without --proj.utm: $(grep -o 'projParameter="[^"]*"' "$w/noproj.net.xml")"
netconvert -c "$cfg" --osm-files "$fixture" --output-file "$w/clean.net.xml" > "$w/clean.log" 2>&1 \
    || { cat "$w/clean.log"; bad "netconvert with the options file failed"; }
proj="$(grep -o 'projParameter="[^"]*"' "$w/clean.net.xml" || true)"
echo "ANSWER (b) with the options file: $proj"
case "$proj" in *"+proj=utm"*) ok "this build writes a UTM projection (PROJ is in the wheel)";;
    *) bad "this build writes no UTM projection: the geo check cannot pass";; esac

# --- (c) roundabouts.guess default --------------------------------------------------------------------------
echo "ANSWER (c) default of --roundabouts.guess: $(default_of roundabouts.guess)"

# --- (d) lane numbering in a left-hand network --------------------------------------------------------------
grep -q 'lefthand="true"' "$w/clean.net.xml" && ok "the network says lefthand=\"true\"" || bad "network is not left-hand"
python - "$w/clean.net.xml" <<'PY' || fail=1
import sys, xml.etree.ElementTree as ET
root = ET.parse(sys.argv[1]).getroot()
# Road A eastbound (way 1002, drawn west to east, two lanes each way): driving +x, so the kerb in left-hand
# traffic is on the left of travel, the north side (+y). Lane 0 must be the northern lane.
for e in root.iter("edge"):
    if e.get("function") == "internal" or not e.get("id", "").startswith("1002"):
        continue
    lanes = {int(l.get("index")): l for l in e.iter("lane")}
    y = {i: sum(float(p.split(",")[1]) for p in l.get("shape").split()) / len(l.get("shape").split())
         for i, l in lanes.items()}
    print(f"edge {e.get('id')}: mean y by lane index {y}")
    if len(y) < 2:
        print("FAIL edge 1002 has fewer than two lanes"); sys.exit(1)
    kerb = max(y, key=y.get)
    print(f"ANSWER (d) the kerb-side lane of an eastbound edge has index {kerb}")
    if kerb != 0:
        print("FAIL lane 0 is not the kerb lane in a left-hand network (design §6 step 2)"); sys.exit(1)
    print("PASS lane 0 is the kerb lane")
    break
else:
    print("FAIL no eastbound edge for way 1002"); sys.exit(1)
PY

# --- (e) ${SUMO_HOME} expansion in an options file ----------------------------------------------------------
sed 's|osmNetconvert.typ.xml|no-such-typemap.typ.xml|' "$cfg" > "$w/probe.cfg"
netconvert -c "$w/probe.cfg" --osm-files "$fixture" --output-file "$w/probe.net.xml" > "$w/probe.log" 2>&1 || true
if grep -q "$SUMO_HOME/data/typemap/no-such-typemap" "$w/probe.log"; then
    ok "ANSWER (e) netconvert expands \${SUMO_HOME} in the options file: $(grep -m1 'no-such-typemap' "$w/probe.log")"
elif grep -q 'SUMO_HOME}' "$w/probe.log"; then
    bad "ANSWER (e) netconvert does not expand \${SUMO_HOME}: $(grep -m1 'no-such-typemap' "$w/probe.log")"
else
    bad "ANSWER (e) unclear: $(tail -n 2 "$w/probe.log" | tr '\n' ' ')"
fi

# --- (f) what the checks read: origId, junction types, edge types -------------------------------------------
python - "$w/clean.net.xml" <<'PY' || fail=1
import sys, xml.etree.ElementTree as ET
root = ET.parse(sys.argv[1]).getroot()
bad = 0
on_lanes, on_edges = [], []
for e in root.iter("edge"):
    if e.get("function") == "internal":
        continue
    on_edges += [p.get("value") for p in e.findall("param") if p.get("key") == "origId"]
    for lane in e.iter("lane"):
        on_lanes += [(lane.get("id"), p.get("value")) for p in lane.findall("param") if p.get("key") == "origId"]
print("ANSWER (f) origId on lanes (lane id, value):", on_lanes[:8], "of", len(on_lanes),
      "; on edges:", len(on_edges))
if not on_lanes:
    print("FAIL no lane carries an origId parameter: gates cannot be anchored (D6)"); bad = 1
types = sorted({j.get("type") for j in root.iter("junction")})
print("ANSWER (f) junction types:", types)
print("ANSWER (f) junction 201 (west end of road A, a two-way road's end outside the district):",
      [j.get("type") for j in root.iter("junction") if j.get("id") == "201"])
print("ANSWER (f) edge types:", sorted({e.get("type") for e in root.iter("edge") if e.get("type")}))
dirs = sorted({c.get("dir") for c in root.iter("connection") if not c.get("from", "").startswith(":")})
print("ANSWER (f) connection dir values:", dirs)
known = {"s", "t", "T", "l", "r", "L", "R", "invalid"}
if set(dirs) - known:
    print("FAIL unexpected connection dir values:", sorted(set(dirs) - known)); bad = 1
if not set(dirs) & {"t", "T"}:
    print("FAIL no turnaround connection: the checks' turnaround rule (R4.3) is untested here"); bad = 1
else:
    print("PASS turnarounds are written as", sorted(set(dirs) & {"t", "T"}))
sys.exit(bad)
PY

echo "== result: $([ "$fail" -eq 0 ] && echo PASS || echo FAIL)"
exit "$fail"
