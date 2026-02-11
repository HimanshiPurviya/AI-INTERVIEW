@echo off
cd backend
py -3.11 -m venv .venv
call .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app:app --port 8000 --host 127.0.0.1