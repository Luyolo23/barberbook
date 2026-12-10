# ---- Frontend build ---------------------------------------------------------
FROM node:22-alpine AS frontend-build

WORKDIR /frontend

# Install dependencies first so this layer stays cached until the lockfile changes.
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci

COPY frontend ./
RUN npm run build

# ---- Runtime ---------------------------------------------------------------
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    BARBERBOOK_DB=/data/barberbook.db \
    PORT=5000

WORKDIR /app

# Install dependencies first so this layer is cached until requirements.txt changes.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY src ./src
COPY --from=frontend-build /frontend/dist ./frontend/dist

# Run as a non-root user. /data holds the SQLite file and is meant to be a volume.
RUN useradd --create-home --uid 1000 appuser \
    && mkdir /data \
    && chown appuser:appuser /data
USER appuser
VOLUME /data

EXPOSE 5000

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD python -c "import os, urllib.request; urllib.request.urlopen('http://127.0.0.1:' + os.environ.get('PORT', '5000') + '/api/health')"

# SQLite allows one writer at a time; BEGIN IMMEDIATE serialises booking writes across workers.
# Bind to $PORT so the image works on hosts that assign a port (Render, Railway, Fly, etc.).
CMD ["sh", "-c", "exec gunicorn --bind 0.0.0.0:${PORT} --workers 2 --threads 4 'src.app:create_app()'"]
