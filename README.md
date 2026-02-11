<<<<<<< HEAD
# AI Interview (Python 3.11)

A minimal, fully working re‑implementation of the AI interview simulator in **Python 3.11** with:
- FastAPI backend
- Browser-based video/audio metric capture (no heavyweight ML models required)
- Code-aware question generation (Python code)
- Staple behavioral questions
- Interview profile (strengths, weaknesses, scores, recommendations)

## Features (parity with the original intent)
- Upload your code and get **code-based questions** + **staple interview questions**.
- Browser collects **lightweight emotion/speaking proxies** (blink rate, gaze variance, fillers, pace) and sends to backend.
- At the end, get a **profile** summarizing content depth, confidence, clarity, and calm with strengths/weaknesses.
- 100% Python 3.11 compatible.

> Note: This project avoids large ML models for ease of setup. If you want FER/sentiment models, you can plug them into `feedback.py` where indicated.

## Quickstart

### 1) Create a virtualenv and install
```bash
cd backend
python3.11 -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 2) Run the backend
```bash
uvicorn app:app --reload --port 8000
```

### 3) Open the frontend
Open `frontend/index.html` in your browser. It talks to `http://localhost:8000` by default.

## Frontend metrics
The frontend (`script.js`) uses the webcam and mic to estimate simple proxies:
- **Blink rate** via eye aspect ratio heuristics
- **Gaze variance** via face center movement
- **Speech rate** & **filler rate** via basic speech-to-text and token counters
- **Pitch variance** via Web Audio API

These are sent with each answer as `metrics`.

## Extending
- Add real FER or transformer-based sentiment to `feedback.py`.
- Implement non-Python code analysis in `code_analyzer.py`.
- Persist sessions in a DB instead of memory.

## License
MIT
=======
# AI-INTERVIEW
>>>>>>> 798e494ec0d8864ea0dad2cdf5535cd7bc90372e
