# Stage 1: Install dependencies into a self-contained virtual environment
FROM python:3.12-slim AS builder

WORKDIR /build
RUN python -m venv /opt/venv
COPY requirements.txt .
RUN /opt/venv/bin/pip install --no-cache-dir -r requirements.txt

# Stage 2: Minimal non-root runtime image
FROM python:3.12-slim AS runner

WORKDIR /app
RUN useradd --create-home --shell /usr/sbin/nologin appuser

COPY --from=builder /opt/venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH" \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    DOCS_DIR="/tmp/docs"

COPY --chown=appuser:appuser main.py ask_bot.py ./
COPY --chown=appuser:appuser src/ ./src/
COPY --chown=appuser:appuser prompts/ ./prompts/

USER appuser
ENTRYPOINT ["python", "main.py"]
