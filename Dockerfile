# Backend image. Build context: the repository root (see .dockerignore).
FROM python:3.12-slim

ARG BUILD_SHA=local

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PYTHONPATH=/srv \
    BUILD_SHA=${BUILD_SHA}

LABEL org.opencontainers.image.revision=${BUILD_SHA}

WORKDIR /srv

RUN groupadd --system app && useradd --system --gid app --home-dir /srv --no-create-home app

COPY requirements.txt ./
RUN pip install -r requirements.txt

COPY app ./app
COPY alembic.ini ./
COPY migrations ./migrations
COPY scripts/docker-entrypoint.sh /usr/local/bin/docker-entrypoint.sh
RUN chmod 0755 /usr/local/bin/docker-entrypoint.sh

USER app
EXPOSE 8000

ENTRYPOINT ["docker-entrypoint.sh"]
