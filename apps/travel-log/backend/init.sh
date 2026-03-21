#!/bin/sh
# Startup script for the backend container.
# Why run migrations here and not as a K8s init container?
# Simpler — no separate image needed. The same backend image runs migrations
# then starts the server. Works fine for single-replica deployments.
set -e

echo "Running database migrations..."
alembic upgrade head

echo "Starting FastAPI server..."
exec uvicorn app.main:app --host 0.0.0.0 --port 8000
