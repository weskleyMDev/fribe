#!/bin/sh

set -e

echo "Starting FribeAPI application..."

# Executa migrations, caso esteja utilizando Alembic
# uv run --no-sync alembic upgrade head

# echo "Starting Uvicorn..."

# exec uv run --no-sync uvicorn fribe_api.v1.main:app \
#     --host 0.0.0.0 \
#     --port 8000

exec "$@"