FROM python:3.12-slim

# curl + git: needed by Harbor's agent installers (nvm/Node for Pi)
RUN apt-get update && apt-get install -y --no-install-recommends curl git ca-certificates \
    && rm -rf /var/lib/apt/lists/* \
    && pip install --no-cache-dir pytest==9.2.0

WORKDIR /app
COPY app/ /app/
