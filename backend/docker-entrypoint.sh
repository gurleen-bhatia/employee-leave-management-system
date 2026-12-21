#!/bin/sh
# Apply pending migrations, then serve the API. A failed migration stops the
# container instead of starting the app on a stale schema.
set -eu

alembic upgrade head
exec uvicorn --factory app.main:create_app --host 0.0.0.0 --port 8000 --proxy-headers
