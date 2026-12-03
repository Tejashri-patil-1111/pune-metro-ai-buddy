#!/bin/bash
set -e

mkdir -p logs

echo "Starting FastAPI backend on 127.0.0.1:8000..."
python -m uvicorn src.main:app --host 127.0.0.1 --port 8000 &

sleep 3

echo "Starting Streamlit frontend on 0.0.0.0:${PORT:-8501}..."
python -m streamlit run src/frontend.py \
  --server.port "${PORT:-8501}" \
  --server.address 0.0.0.0 \
  --server.headless true
