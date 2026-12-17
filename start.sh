#!/bin/sh
# Render passes the port in $PORT. Fall back to 10000 if it's missing.
alembic upgrade head && exec uvicorn app.main:app --host 0.0.0.0 --port "${PORT:-10000}"