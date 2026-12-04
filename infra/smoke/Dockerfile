# M1 smoke-test image (design §11, R5.7, R8.1, R8.2).
# Base pinned by its multi-platform index digest (the same one M2 uses), so the CDK asset's
# --platform, which follows tasks.architecture in config (R5.8), picks the matching image.
FROM python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /app
COPY requirements.txt .
RUN pip install --root-user-action=ignore --require-hashes --no-deps -r requirements.txt \
 && useradd --uid 10001 --no-create-home --shell /usr/sbin/nologin smoke

COPY smoke.py .
USER 10001
ENTRYPOINT ["python", "/app/smoke.py"]
