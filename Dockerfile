# ============================================================
# TCP Reset Injection Lab — Dockerfile
# ============================================================

# ------------------- SERVER -------------------
FROM python:3.12-slim AS server-capture

WORKDIR /app

RUN apt-get update \
    && apt-get install -y --no-install-recommends tcpdump \
    && rm -rf /var/lib/apt/lists/*

COPY src/ ./src/

# ------------------- OBSERVER -------------------
FROM python:3.12-slim AS observer

WORKDIR /app

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY src/ ./src/
