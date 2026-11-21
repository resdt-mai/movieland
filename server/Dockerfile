FROM ghcr.io/astral-sh/uv:python3.12-alpine AS builder

WORKDIR /opt
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev --no-cache

RUN find /opt/.venv -type d -name "tests" -exec rm -rf {} + && \
    find /opt/.venv -type d -name "__pycache__" -exec rm -rf {} + && \
    rm -rf /opt/.venv/share

FROM python:3.12-alpine

COPY --from=builder /opt/.venv /opt/.venv
ENV VIRTUAL_ENV=/opt/.venv
ENV PATH="/opt/.venv/bin:$PATH"
ENV PYTHONPATH=/app/src

COPY openssl-groups.cnf /etc/ssl/openssl-groups.cnf
ENV OPENSSL_CONF=/etc/ssl/openssl-groups.cnf

WORKDIR /app
COPY alembic.ini ./alembic.ini
COPY migrations ./migrations
COPY ./src ./src

EXPOSE 8000

ENTRYPOINT ["uvicorn", "main:app"]
CMD ["--host", "0.0.0.0", "--port", "8000"]
