#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -e .
mkdir -p data
export TERMINAL_DB_PATH="${TERMINAL_DB_PATH:-$PWD/data/terminal.db}"
echo "Starting ATLAS at http://127.0.0.1:8000"
python -m uvicorn app.main:app --app-dir services/api --host 127.0.0.1 --port 8000
