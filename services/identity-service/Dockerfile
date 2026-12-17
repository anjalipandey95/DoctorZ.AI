FROM python:3.12-slim AS builder
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy UV_PYTHON_DOWNLOADS=never
WORKDIR /repo
COPY pyproject.toml uv.lock ./
COPY libs/ libs/
COPY services/ services/
RUN uv sync --frozen --no-dev --no-editable --package identity-service

FROM python:3.12-slim AS runtime
RUN groupadd --system app && useradd --system --gid app --uid 10001 --no-create-home app
COPY --from=builder /repo/.venv /repo/.venv
COPY --from=builder /repo/services/identity-service /repo/services/identity-service
ENV PATH="/repo/.venv/bin:$PATH" PYTHONUNBUFFERED=1
WORKDIR /repo/services/identity-service
USER app
EXPOSE 50051 9101
HEALTHCHECK --interval=10s --timeout=3s --start-period=20s --retries=5 \
  CMD ["python", "-m", "doctorz_common.healthprobe", "50051"]
CMD ["python", "-m", "app.main"]