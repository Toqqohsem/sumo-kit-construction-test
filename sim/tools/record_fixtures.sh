#!/usr/bin/env bash
# Record real SUMO 1.28.0 outputs from simkit-assembled configs as test fixtures (M2 task 11).
# Runs inside the simulation image:
#   docker run --rm --network none -v <store>:/data -v <repo>/sim/tests/fixtures/sumo-1.28.0:/out \
#     -v <repo>/sim/tools:/t:ro simkit:dev bash /t/record_fixtures.sh /data /out
# The store comes from golden_store.sh. Writes one folder per case plus fixtures.json, which records
# each case's command and run.sumocfg SHA-256 for check_fixtures.py.
set -euo pipefail
store="${1:?usage: record_fixtures.sh <store> <out>}"
out="${2:?usage: record_fixtures.sh <store> <out>}"
configs=/opt/simkit/tests/golden/configs
main=$(sed -n '1s/.*"variant_id": *"\([0-9a-f]\{12\}\)".*/\1/p' "$store/studies/golden/variants.jsonl")
overload=$(sed -n '3s/.*"variant_id": *"\([0-9a-f]\{12\}\)".*/\1/p' "$store/studies/golden/variants.jsonl")
records=()

record_session() {  # case variant_id [override config]
  local case=$1 vid=$2 cfg=${3:-} work
  work=$(mktemp -d)
  local cmd=(simkit assemble --store "file://$store" --study-id golden --variant-id "$vid" --workdir "$work")
  [ -n "$cfg" ] && cmd+=(--run-config "$configs/$cfg")
  "${cmd[@]}" >/dev/null
  (cd "$work" && sumo -c run.sumocfg >sumo.log 2>&1)
  rm -rf "${out:?}/$case" && mkdir -p "$out/$case"
  for f in run.sumocfg edgedata.add.xml gates.add.xml stats.xml sumo.log \
           tripinfo.xml tripinfo.parquet edgedata.xml edgedata.parquet gate_queue.xml gate_queue.parquet conflicts.xml; do
    [ -f "$work/$f" ] && cp "$work/$f" "$out/$case/"
  done
  records+=("$case|$vid|${cfg:-packaged}|$(sha256sum "$work/run.sumocfg" | cut -d' ' -f1)|run.sumocfg")
  echo "recorded $case ($(ls "$out/$case" | tr '\n' ' '))"
}

record_meso() {
  local case=meso-w1 work
  work=$(mktemp -d)
  simkit assemble --model meso --network "$store/inputs/net/golden/v1" \
    --routes "$store/worlds/golden-w1/routes.rou.xml.gz" --begin 79200 --end 80100 --seed 1 --workdir "$work" >/dev/null
  (cd "$work" && sumo -c world.sumocfg >sumo.log 2>&1)
  rm -rf "${out:?}/$case" && mkdir -p "$out/$case"
  cp "$work"/{world.sumocfg,vehroutes.xml,tripinfo.xml,stats.xml,sumo.log} "$out/$case/"
  records+=("$case|-|packaged|$(sha256sum "$work/world.sumocfg" | cut -d' ' -f1)|world.sumocfg")
  echo "recorded $case"
}

record_session w1-xml "$main"
record_session w1-parquet "$main" parquet.yaml
record_session w1-ssm-xml "$main" ssm.yaml
record_session w1-overload-xml "$overload"
record_meso

printf '%s\n' "${records[@]}" | python3 -c '
import json, sys
cases = {}
for line in sys.stdin:
    case, vid, cfg, sha, cfgfile = line.strip().split("|")
    cases[case] = {"variant_id": None if vid == "-" else vid, "run_config": cfg, "config_file": cfgfile,
                   "config_sha256": sha}
json.dump({"sumo": "1.28.0", "store": "sim/tools/golden_store.sh", "cases": cases},
          open(sys.argv[1], "w"), indent=2)
' "$out/fixtures.json"
echo "wrote $out/fixtures.json"
