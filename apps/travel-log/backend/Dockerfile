# =============================================================================
# TravelLog Backend — Multi-stage Docker Build
# =============================================================================
# Stage 1 (deps): Install Python dependencies into a clean layer.
# Stage 2 (final): Copy only what's needed. No build tools in the final image.
# Why multi-stage? Keeps the final image lean — pip + compilers are excluded.
# =============================================================================

# ---- Stage 1: dependencies ----
FROM python:3.12-slim AS deps

WORKDIR /deps

# Copy requirements first to leverage Docker layer cache.
# If requirements.txt hasn't changed, this layer is reused on every build.
COPY requirements.txt .
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

# Download world data at build time (pods have no internet access).
# countries.json  → iso2, name, emoji per country
# cities.json     → city name, country_code, latitude, longitude
# Falls back to empty arrays so the app still starts if the download fails.
RUN apt-get update && apt-get install -y --no-install-recommends curl \
    && BASE="https://raw.githubusercontent.com/dr5hn/countries-states-cities-database/master/json" \
    && curl -fsSL "${BASE}/countries.json" -o /countries.json || echo "[]" > /countries.json \
    && curl -fsSL "${BASE}/cities.json"    -o /cities.json    || echo "[]" > /cities.json \
    && apt-get purge -y curl && apt-get autoremove -y \
    && rm -rf /var/lib/apt/lists/*


# ---- Stage 2: final image ----
FROM python:3.12-slim AS final

# Non-root user for security — never run app containers as root in production.
RUN addgroup --system app && adduser --system --ingroup app app

WORKDIR /app

# Copy installed packages from the deps stage
COPY --from=deps /install /usr/local

# Copy application source
COPY --chown=app:app . .

# Copy world data downloaded at build time
RUN mkdir -p app/data
COPY --from=deps --chown=app:app /countries.json app/data/countries.json
COPY --from=deps --chown=app:app /cities.json    app/data/cities.json

# Make startup script executable
RUN chmod +x init.sh

USER app

EXPOSE 8000

# init.sh: runs `alembic upgrade head` then starts uvicorn
CMD ["./init.sh"]
