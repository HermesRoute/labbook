#!/bin/sh
cd /app/api/fastapi && uvicorn app.main:app --host 0.0.0.0 --port 8000 > /proc/1/fd/1 2>&1 &
cd /app/streamlit && streamlit run streamlit_app.py --server.port 8501 --server.address 0.0.0.0 --server.headless true