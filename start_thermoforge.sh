#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"
export PYTHONPATH=.
exec ./.venv/bin/streamlit run app/main.py --server.port 8501 --server.headless true --server.address 0.0.0.0
