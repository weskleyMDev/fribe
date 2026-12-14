#!/bin/sh

set -e

echo "Starting FribeAPI application..."

# Executa migrations, caso esteja utilizando Alembic
uv run --no-sync alembic upgrade head

echo "Starting Uvicorn..."

exec "$@"