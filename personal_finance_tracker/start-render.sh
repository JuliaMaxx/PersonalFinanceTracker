#!/bin/sh
set -eu

cd /app
python manage.py migrate --noinput
exec gunicorn personal_finance_tracker.wsgi:application \
  --bind "0.0.0.0:${PORT:-8000}" \
  --workers 2 \
  --access-logfile - \
  --graceful-timeout 25
