# Save this file inside: D:\ai-interview-python311\ai-interview-python311\backend\Run-Backend.ps1
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
& "$here\.venv\Scripts\Activate.ps1"
python -m uvicorn app:app --host 127.0.0.1 --port 8000 --reload
