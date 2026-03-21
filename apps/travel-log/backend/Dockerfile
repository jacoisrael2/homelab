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


# ---- Stage 2: final image ----
FROM python:3.12-slim AS final

# Non-root user for security — never run app containers as root in production.
RUN addgroup --system app && adduser --system --ingroup app app

WORKDIR /app

# Copy installed packages from the deps stage
COPY --from=deps /install /usr/local

# Copy application source
COPY --chown=app:app . .

# Make startup script executable
RUN chmod +x init.sh

USER app

EXPOSE 8000

# init.sh: runs `alembic upgrade head` then starts uvicorn
CMD ["./init.sh"]
