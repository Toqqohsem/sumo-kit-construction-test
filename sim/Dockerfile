# Simulation image (M2). Base decision: design §2 and docs/50-implementations/m2-sim-container.md.
# SUMO 1.28.0 from the eclipse-sumo manylinux_2_28 wheel, on python:3.12-slim pinned by digest.
# No ENTRYPOINT: CI runs `docker run --rm simkit:ci pytest -m golden`, and ECS sets the full command.
FROM --platform=linux/amd64 python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016

ENV TZ=UTC \
    LC_ALL=C.UTF-8 \
    PYTHONHASHSEED=0 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PYTEST_ADDOPTS="-p no:cacheprovider"

# Shared libraries the SUMO wheel links from the system (found with ldd in task 1), and osmium-tool for the
# network build (M3 design §2). Not pinned to Debian versions (M2 docs/50, deviation 1); each network build
# records the osmium version it used in build.json.
RUN apt-get update \
 && apt-get install -y --no-install-recommends libx11-6 libxext6 libxrender1 libgl1 libatomic1 libexpat1 \
      osmium-tool \
 && rm -rf /var/lib/apt/lists/*

WORKDIR /opt/simkit
COPY requirements.lock ./
RUN pip install --require-hashes --only-binary=:all: --no-deps -r requirements.lock

# SUMO finds its XML schemas (validation, design §6.1) and tools (randomTrips.py) here.
ENV SUMO_HOME=/usr/local/lib/python3.12/site-packages/sumo

COPY pyproject.toml ./
COPY simkit ./simkit
COPY tests ./tests
RUN pip install --no-deps --no-build-isolation . \
 && useradd --create-home --uid 10001 simkit

USER simkit
CMD ["simkit", "--help"]
