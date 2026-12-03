#!/bin/bash
set -e

mkdir -p logs

export PYTHONPATH="${PYTHONPATH}:."
export API_BASE_URL="http://127.0.0.1:8001"

echo "Starting FastAPI backend on 127.0.0.1:8001..."
python -m uvicorn src.main:app --host 127.0.0.1 --port 8001 &

sleep 4

echo "Starting Streamlit frontend on 0.0.0.0:${PORT:-8501}..."
python -m streamlit run src/frontend.py \
  --server.port "${PORT:-8501}" \
  --server.address 0.0.0.0 \
  --server.headless true
