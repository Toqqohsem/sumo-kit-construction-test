#!/bin/sh
# Runs inside a candidate image under --network none (M2 task 1, design §2).
# Writes every output to /out; prints one line per step. Never needs the network.
set -eu
cd /out

echo "sumo_version: $(sumo --version 2>&1 | head -1)"
echo "python: $(python3 --version 2>&1 || echo none)"
echo "SUMO_HOME: ${SUMO_HOME:-unset}"

if netgenerate --grid --grid.number 3 --grid.length 200 --default.lanenumber 1 \
     --seed 1 -o net.net.xml >netgenerate.log 2>&1; then
  echo "netgenerate: ok"
else
  echo "netgenerate: FAILED"; tail -5 netgenerate.log; exit 1
fi
echo "missing_libs: $(for b in sumo netconvert netgenerate duarouter; do ldd "$(command -v $b)" 2>/dev/null; done | grep -c 'not found' || true)"

if [ -n "${SUMO_HOME:-}" ] && [ -f "$SUMO_HOME/tools/randomTrips.py" ] \
   && python3 "$SUMO_HOME/tools/randomTrips.py" -n net.net.xml -o trips.rou.xml \
        --seed 1 --begin 0 --end 300 --period 5 --validate >randomtrips.log 2>&1; then
  echo "trips: randomTrips.py"
else
  cat > trips.rou.xml <<'EOF'
<routes>
    <flow id="f0" begin="0" end="300" period="10" from="A0A1" to="A1A2"/>
    <flow id="f1" begin="0" end="300" period="10" from="C2C1" to="B1A1"/>
    <flow id="f2" begin="0" end="300" period="10" from="A2B2" to="C1C0"/>
</routes>
EOF
  echo "trips: hand-written flows (randomTrips.py unavailable or failed)"
fi

lane=$(grep -o '<lane id="[^:"][^"]*"' net.net.xml | head -1 | sed 's/<lane id="//; s/"$//')
for fmt in xml parquet; do
  cat > "add_$fmt.add.xml" <<EOF
<additional>
    <edgeData id="ed" file="edgedata.$fmt" period="300"/>
    <laneAreaDetector id="e2" lanes="$lane" pos="0" length="50" period="300" file="e2.$fmt"/>
</additional>
EOF
done

run() {
  name=$1; shift
  if sumo "$@" >"$name.log" 2>&1; then
    echo "$name: exit 0, warnings $(grep -c 'Warning' "$name.log" || true)"
    grep 'Warning' "$name.log" | sed 's/[0-9][0-9.]*/N/g' | sort | uniq -c | sed 's/^/    /' | head -8
  else
    echo "$name: FAILED (exit $?)"; tail -5 "$name.log"
  fi
}

common="-n net.net.xml -r trips.rou.xml --begin 0 --end 600 --seed 7 --no-step-log true"
# shellcheck disable=SC2086
run micro_xml $common -a add_xml.add.xml --tripinfo-output tripinfo.xml --statistic-output stats_xml.xml
# shellcheck disable=SC2086
run micro_parquet $common -a add_parquet.add.xml --tripinfo-output tripinfo.parquet \
  --output.column-header full --statistic-output stats_parquet.xml
# shellcheck disable=SC2086
run meso $common --mesosim true --meso-junction-control true \
  --vehroute-output vehroutes.xml --vehroute-output.exit-times true \
  --tripinfo-output meso_tripinfo.xml --statistic-output stats_meso.xml
