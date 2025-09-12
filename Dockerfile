FROM python:3.13-slim-bookworm

COPY --from=ghcr.io/astral-sh/uv:latest /uv /bin/uv

WORKDIR /app
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen

COPY api/ ./api/
COPY migrations/ ./migrations/
COPY alembic.ini ./alembic.ini

RUN useradd --create-home --shell /bin/bash app && \
    chown -R app:app /app
USER app
