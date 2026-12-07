# Summary Lambda image (M4 design §5). Build from the repository root, whose .dockerignore keeps only
# sim/simkit, sim/pyproject.toml, lambdas/ and scenarios/schema/:
#   docker build -f lambdas/summary/Dockerfile -t sumo-sim-summary .
# A multi-architecture index: the build platform (in CDK, tasks.architecture) picks the image.
FROM public.ecr.aws/lambda/python:3.12@sha256:755c7aa5c7c491065fbf1cef5521f2af6bda776b0e26711641b25e315d6d693f

COPY lambdas/requirements.lock /tmp/requirements.lock
RUN pip install --no-cache-dir --require-hashes --only-binary=:all: --no-deps -r /tmp/requirements.lock

# simkit's models only: no pyarrow, no SUMO (the handler imports study, summary, models, bundles, timewin).
COPY sim/pyproject.toml /opt/simkit/pyproject.toml
COPY sim/simkit /opt/simkit/simkit
COPY lambdas/summary /opt/sumo_summary
RUN pip install --no-cache-dir --no-deps --no-build-isolation /opt/simkit /opt/sumo_summary \
 && rm -rf /opt/simkit /opt/sumo_summary

CMD ["sumo_summary.handler.handle"]
