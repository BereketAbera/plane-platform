#!/bin/bash
set -e

case "${1:-}" in
  worker|beat) ;;
  *) printf '%s\n' 'Expected worker or beat' >&2; exit 64 ;;
esac

# Preserve the pinned image's readiness checks, then replace the shell so
# Docker's init process forwards SIGTERM directly to Celery for warm shutdown.
python manage.py wait_for_db
python manage.py wait_for_migrations
if [ "$1" = beat ]; then
  exec celery -A plane beat --scheduler=wayline_scheduler:ReadyDatabaseScheduler -l info
fi
exec celery -A plane worker -l info
