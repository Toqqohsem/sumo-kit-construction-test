#!/bin/sh
# Build the synthetic benchmark (M2 task 19, design §14). Runs inside the simulation image:
#   sh /bench/build_bench.sh <dir>
# A grid network from netgenerate and random trips from SUMO's randomTrips.py at a fixed seed. The trip
# period is tuned until the peak number of running vehicles is between 1,000 and 5,000 (the session range
# in FS > Workload brief). Synthetic: never a study input. Writes <dir>/bench.json with the period and peak.
set -eu
d="${1:?usage: build_bench.sh <dir>}"
mkdir -p "$d"
cd "$d"

netgenerate --grid --grid.number 12 --grid.length 250 --default.lanenumber 2 --default.speed 13.89 \
  --tls.guess true --seed 42 -o bench.net.xml >netgenerate.log 2>&1

period=0.2
attempt=0
while :; do
  attempt=$((attempt + 1))
  python3 "$SUMO_HOME/tools/randomTrips.py" -n bench.net.xml -o trips.rou.xml --seed 42 --begin 0 --end 3600 \
    --period "$period" --fringe-factor 5 --min-distance 500 --validate >randomtrips.log 2>&1
  sumo -n bench.net.xml -r trips.rou.xml --begin 0 --end 3600 --seed 42 --no-step-log true \
    --summary-output summary.xml >tune.log 2>&1
  peak=$(python3 -c "import xml.etree.ElementTree as E; print(max(int(s.get('running')) for s in E.parse('summary.xml').getroot()))")
  trips=$(grep -c '<trip ' trips.rou.xml || true)
  echo "attempt $attempt: period ${period} s, ${trips} trips, peak running ${peak}"
  if [ "$peak" -ge 1000 ] && [ "$peak" -le 5000 ]; then break; fi
  if [ "$attempt" -ge 6 ]; then echo "could not tune the period into range" >&2; exit 1; fi
  period=$(python3 -c "print(round($period * $peak / 2500, 4))")
done
printf '{"period_s": %s, "peak_running": %s, "trips": %s, "grid": "12x12, 250 m, 2 lanes, 13.89 m/s", "seed": 42}\n' \
  "$period" "$peak" "$trips" > bench.json
cat bench.json
