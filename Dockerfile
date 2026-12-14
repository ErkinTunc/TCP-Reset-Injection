# ============================================================
# TCP Reset Injection Lab — Dockerfile
# ============================================================

# ------------------- SERVER (10.10.0.20) -------------------
FROM python:3.12-slim AS server-capture

WORKDIR /app

RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        tcpdump \
        tshark \
        iproute2 \
        procps \
    && rm -rf /var/lib/apt/lists/*

COPY src/ ./src/

# ------------------- CLIENT (10.10.0.10) -------------------
# Le client capture doit pouvoir lancer tcpdump + tshark pour voir
# le RST forgé arriver (le RST ne passe pas par le serveur).
FROM python:3.12-slim AS client-capture

WORKDIR /app

RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        tcpdump \
        tshark \
        iproute2 \
        procps \
    && rm -rf /var/lib/apt/lists/*

COPY src/ ./src/

# ------------------- OBSERVER / ATTACKER (10.10.0.30) ------
FROM python:3.12-slim AS observer

WORKDIR /app

RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        tcpdump \
        iproute2 \
        procps \
        ca-certificates \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY src/ ./src/