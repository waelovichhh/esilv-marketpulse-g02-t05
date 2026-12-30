#!/usr/bin/env bash
# Start the Market Monitor on a clean Linux machine: ./scripts/run.sh
set -euo pipefail
cd "$(dirname "$0")/.."

# Optional settings, see .env.example
if [ -f .env ]; then
  set -a
  source .env
  set +a
fi

if [ ! -x .venv/bin/python ]; then
  python3 -m venv .venv
fi
source .venv/bin/activate
python -m pip install -q -r requirements.txt

export PYTHONPATH=src
echo "Market Monitor: http://${HOST:-127.0.0.1}:${PORT:-8050}"
exec gunicorn --bind "${HOST:-127.0.0.1}:${PORT:-8050}" --workers 2 --timeout 120 \
  monitor.app.main:server
