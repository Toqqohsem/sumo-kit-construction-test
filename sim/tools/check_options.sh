#!/bin/sh
# Check every SUMO option simkit sets (design §6.1 session, §6.3 world) against the pinned binary
# (M2 task 6, R3.10). Prints each option with its default from `sumo --save-template`, and the
# defaults the design relies on. Exit non-zero if any option is missing or a relied-on default differs.
set -eu
tpl=$(mktemp)
sumo --save-template "$tpl" >/dev/null 2>&1
echo "sumo: $(sumo --version | head -1)"

missing=0
for opt in net-file route-files additional-files begin end seed tripinfo-output \
           tripinfo-output.write-unfinished statistic-output no-step-log lateral-resolution \
           output.column-header device.ssm.probability device.ssm.measures device.ssm.thresholds \
           device.ssm.file mesosim meso-junction-control vehroute-output vehroute-output.exit-times \
           vehroute-output.sorted default.departspeed \
           time-to-teleport precision xml-validation collision.check-junctions threads step-length; do
  line=$(grep -E "<$opt( |/)" "$tpl" | head -1 || true)
  if [ -z "$line" ]; then
    echo "MISSING  --$opt"; missing=$((missing + 1))
  else
    val=$(printf '%s' "$line" | sed -n 's/.* value="\([^"]*\)".*/\1/p')
    echo "ok       --$opt (default: '${val}')"
  fi
done

# Defaults the design relies on (design §6.1 "SUMO default" column and "deliberately not set").
bad=0
expect() {
  got=$(grep -E "<$1( |/)" "$tpl" | head -1 | sed -n 's/.* value="\([^"]*\)".*/\1/p')
  if [ "$got" = "$2" ]; then echo "default  --$1 = '$got' as designed"; else echo "DIFFERS  --$1 = '$got' (design: '$2')"; bad=$((bad + 1)); fi
}
expect seed 23423
expect time-to-teleport 300
expect precision 2
expect xml-validation local
expect output.column-header auto
expect tripinfo-output.write-unfinished false
expect no-step-log false
expect mesosim false
expect meso-junction-control false
expect vehroute-output.exit-times false
expect vehroute-output.sorted false
expect default.departspeed avg
expect collision.check-junctions false
expect device.ssm.probability -1
expect step-length 1
expect threads 1
rm -f "$tpl"
echo "missing: $missing, defaults differing: $bad"
[ "$missing" -eq 0 ] && [ "$bad" -eq 0 ]
