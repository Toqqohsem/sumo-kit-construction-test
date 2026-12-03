# Candidate B: the eclipse-sumo 1.28.0 manylinux_2_28 wheel on python:3.12-slim.
# Probe only (M2 task 1); see .kiro/specs/m2-sim-container/design.md §2.
# python:3.12-slim index digest read 3 Dec 2026 (3.12.16-slim-trixie).
FROM --platform=linux/amd64 python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016
ENV PIP_NO_CACHE_DIR=1 PIP_DISABLE_PIP_VERSION_CHECK=1
# The wheel bundles most libraries (Arrow, GDAL, FOX, ...) but links these from the system.
# Found with ldd on sumo, duarouter, netconvert and netgenerate (task 1); deviation recorded in docs/50.
RUN apt-get update \
 && apt-get install -y --no-install-recommends libx11-6 libxext6 libxrender1 libgl1 libatomic1 libexpat1 \
 && rm -rf /var/lib/apt/lists/*
COPY requirements.txt /tmp/requirements.txt
RUN pip install --require-hashes --only-binary=:all: --no-deps -r /tmp/requirements.txt \
 && rm /tmp/requirements.txt
ENV SUMO_HOME=/usr/local/lib/python3.12/site-packages/sumo
