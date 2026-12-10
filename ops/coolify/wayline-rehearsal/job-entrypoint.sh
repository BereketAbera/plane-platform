#!/bin/bash
set -e

case "${1:-}" in
  worker|beat) ;;
  *) printf '%s\n' 'Expected worker or beat' >&2; exit 64 ;;
esac

# Preserve the pinned image's readiness checks, then replace the shell so
# Docker's SIGTERM reaches Celery and allows its warm shutdown to complete.
python manage.py wait_for_db
python manage.py wait_for_migrations
exec celery -A plane "$1" -l info
