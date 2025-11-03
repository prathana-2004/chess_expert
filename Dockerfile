# Multi-agent Chess - Docker image
# Supports two modes:
# 1) GUI (X11 display forwarding) on Linux/macOS with an X server
# 2) Headless (no display) using Xvfb

FROM python:3.11-slim

ENV DEBIAN_FRONTEND=noninteractive \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# System deps for pygame/SDL and optional Stockfish
RUN apt-get update && apt-get install -y --no-install-recommends \
    ca-certificates \
    git \
    curl \
    # SDL/graphics deps
    libjpeg62-turbo \
    libpng16-16 \
    libfreetype6 \
    libsdl2-2.0-0 \
    libsdl2-image-2.0-0 \
    libsdl2-mixer-2.0-0 \
    libsdl2-ttf-2.0-0 \
    # For headless mode
    xvfb \
    # Optional engine
    stockfish \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Install Python deps first (better layer cache)
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the code
COPY . .
RUN chmod +x scripts/run_headless.sh

# Default env; override at runtime
# For headless mode we set SDL to dummy via the run script, not here globally
ENV STOCKFISH_PATH=/usr/bin/stockfish

# Headless entry (can be overridden by docker run)
CMD ["bash", "scripts/run_headless.sh"]
