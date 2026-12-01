#!/bin/sh

set -e

echo "Running database migrations..."
alembic upgrade head

echo "Starting FastAPI application..."
exec uvicorn config.main:app --host 0.0.0.0 --port 8080 
