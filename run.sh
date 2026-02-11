#!/usr/bin/env bash
set -e
cd backend
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app:app --port 8000 --host 0.0.0.0