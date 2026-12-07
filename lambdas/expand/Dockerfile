# Expand Lambda image (M4 design §5). Build from the repository root, whose .dockerignore keeps only
# sim/simkit, sim/pyproject.toml, lambdas/ and scenarios/schema/:
#   docker build -f lambdas/expand/Dockerfile -t sumo-sim-expand .
# A multi-architecture index: the build platform (in CDK, tasks.architecture) picks the image.
FROM public.ecr.aws/lambda/python:3.12@sha256:755c7aa5c7c491065fbf1cef5521f2af6bda776b0e26711641b25e315d6d693f

COPY lambdas/requirements.lock /tmp/requirements.lock
RUN pip install --no-cache-dir --require-hashes --only-binary=:all: --no-deps -r /tmp/requirements.lock

# simkit's models only: no pyarrow, no SUMO (the handler imports study, models, bundles, timewin).
COPY sim/pyproject.toml /opt/simkit/pyproject.toml
COPY sim/simkit /opt/simkit/simkit
COPY lambdas/expand /opt/sumo_expand
RUN pip install --no-cache-dir --no-deps --no-build-isolation /opt/simkit /opt/sumo_expand \
 && rm -rf /opt/simkit /opt/sumo_expand

CMD ["sumo_expand.handler.handle"]
