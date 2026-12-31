#!/usr/bin/env bash
# Self-test of ops/aiops/bin/docker, the `docker` of a Kiro job: bash ops/aiops/test_docker.sh. No Docker needed: it runs
# a copy whose fixed path points at a stand-in that prints its arguments, one per line.
set -u
SRC="$(CDPATH= cd "$(dirname "$0")" && pwd)"
T="$(mktemp -d)"
trap 'rm -rf "$T"' EXIT
pass=0 failed=0
printf '#!/usr/bin/env bash\nprintf "%%s\\n" "$@"\nexit "${RC:-0}"\n' > "$T/real"
sed "s#^DOCKERS=.*#DOCKERS=($T/none $T/real)#" "$SRC/bin/docker" > "$T/docker"
chmod +x "$T/real" "$T/docker"
L="--memory 8g --label aiops.workspace=t104 --label aiops.job=104-x"

is() {  # is <what> <expected arguments> <docker arguments...>: in workspace t104
  local what="$1" want="$2" got; shift 2
  got="$(AIOPS_BATCH=t104 AIOPS_JOB=104-x "$T/docker" "$@" | tr '\n' ' ')"
  if [ "$got" = "$want " ]; then pass=$((pass + 1)); else failed=$((failed + 1)); echo "FAIL $what: $got"; fi
}
is "a build's tag"             "build -q -t simkit:dev.WS.t104 sim"          build -q -t simkit:dev sim
is "a tag joined to -t"        "build -tsimkit:ci.WS.t104 sim"               build -tsimkit:ci sim
is "a tag after --tag="        "build --tag=simkit:dev.WS.t104 sim"          build --tag=simkit:dev sim
is "a build argument"          "build --build-arg BASE=simkit:dev.WS.t104 ." build --build-arg BASE=simkit:dev .
is "an image to inspect"       "image inspect simkit:dev.WS.t104 --format {{.Id}}" image inspect simkit:dev --format '{{.Id}}'
is "a filter"                  "image ls --filter=reference=simkit:dev.WS.t104" image ls --filter=reference=simkit:dev
is "tagging one as another"    "image tag simkit:dev.WS.t104 simkit:old.WS.t104" image tag simkit:dev simkit:old
is "another image"             "build -t simkit-probe:a x"                   build -t simkit-probe:a x
is "a name that is complete"   "image rm simkit:dev.WS.t9"                   image rm simkit:dev.WS.t9
is "a container's image"       "run $L --rm --network none simkit:dev.WS.t104 pytest -m golden" run --rm --network none simkit:dev pytest -m golden
is "its own limit comes later" "run $L --memory 64g simkit:dev.WS.t104 true" run --memory 64g simkit:dev true
is "the container's command stays" "run $L simkit:dev.WS.t104 echo simkit:dev -t simkit:ci" run simkit:dev echo simkit:dev -t simkit:ci
is "a volume called simkit"    "run $L -v simkit:/data -e IMAGE=simkit:dev simkit:dev.WS.t104 true" run -v simkit:/data -e IMAGE=simkit:dev simkit:dev true
is "a script's container of another image" "run $L --rm python:3.12-slim sh -c true" run --rm python:3.12-slim sh -c true
is "docker create"             "create $L simkit:dev.WS.t104"                create simkit:dev
is "docker container run"      "container run $L --rm simkit:dev.WS.t104 true" container run --rm simkit:dev true
is "Docker's own options"      "--log-level error --debug run $L simkit:dev.WS.t104" --log-level error --debug run simkit:dev
is "containers"                "ps -q --filter label=aiops.job=104-x"        ps -q --filter label=aiops.job=104-x
is "no arguments"              ""

got="$(env -u AIOPS_BATCH "$T/docker" run --rm simkit:dev true | tr '\n' ' ')"
if [ "$got" = "run --rm simkit:dev true " ]; then pass=$((pass + 1)); else failed=$((failed + 1)); echo "FAIL outside a job: $got"; fi
got="$(AIOPS_BATCH=t104 "$T/docker" run simkit:dev python -c "a  b
c" | sed -n '$p')"
if [ "$got" = c ]; then pass=$((pass + 1)); else failed=$((failed + 1)); echo "FAIL blanks and lines in an argument: $got"; fi
AIOPS_BATCH=t104 RC=137 "$T/docker" run simkit:dev >/dev/null; rc=$?
if [ "$rc" -eq 137 ]; then pass=$((pass + 1)); else failed=$((failed + 1)); echo "FAIL the exit code: $rc"; fi
sed "s#^DOCKERS=.*#DOCKERS=($T/none)#" "$SRC/bin/docker" > "$T/docker"
got="$(AIOPS_BATCH=t104 "$T/docker" ps 2>&1)"; rc=$?
if [ "$rc" -eq 1 ] && [[ "$got" == *"no Docker at"* ]]; then pass=$((pass + 1)); else failed=$((failed + 1)); echo "FAIL no Docker: $rc $got"; fi

echo "docker stand-in test: $pass passed, $failed failed"
[ "$failed" -eq 0 ]
