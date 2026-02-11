import uuid
from fastapi import FastAPI, UploadFile, Form
from fastapi.middleware.cors import CORSMiddleware
from typing import Dict, List
from models import (
    StartSessionRequest, StartSessionResponse, CodeUpload,
    NextQuestionRequest, Question, SubmitAnswerRequest, SubmitAnswerResponse,
    FinishRequest, InterviewProfile, ProfileDimension
)
from code_analyzer import analyze_python_code, generate_questions_from_analysis
from question_bank import sample_staple
from feedback import build_profile

app = FastAPI(title="AI Interview (Python 3.11)", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory session store
SESSIONS: Dict[str, Dict] = {}

@app.post("/api/start", response_model=StartSessionResponse)
def start_session(payload: StartSessionRequest):
    session_id = str(uuid.uuid4())
    SESSIONS[session_id] = {
        "candidate_name": payload.candidate_name,
        "role": payload.role,
        "seniority": payload.seniority,
        "questions": [],
        "answers": [],
        "metrics": [],
        "asked": set(),
        "code_analysis": None,
    }
    return StartSessionResponse(session_id=session_id, message="Session created. Upload code to begin.")

@app.post("/api/upload_code")
def upload_code(payload: CodeUpload):
    sess = SESSIONS.get(payload.session_id)
    if not sess:
        return {"ok": False, "error": "Invalid session"}

    if payload.language.lower() != "python":
        # For this demo, only Python analysis is implemented
        analysis = {"ok": True, "fn_count": 0, "avg_cc": 1, "functions": [], "classes": []}
    else:
        analysis = analyze_python_code(payload.code)

    sess["code_analysis"] = analysis
    code_qs = generate_questions_from_analysis(analysis)
    staple_qs = sample_staple(3)

    # Build a mixed queue
    questions: List[Question] = []
    for qid, text in code_qs:
        questions.append(Question(id=qid, text=text, kind="code_based"))
    for qid, text in staple_qs:
        questions.append(Question(id=qid, text=text, kind="staple"))

    sess["questions"] = questions
    sess["asked"] = set()
    return {"ok": True, "question_count": len(questions)}

@app.post("/api/next_question", response_model=Question)
def next_question(payload: NextQuestionRequest):
    sess = SESSIONS.get(payload.session_id)
    if not sess:
        return Question(id="none", text="Invalid session.", kind="meta")

    for q in sess["questions"]:
        if q.id not in sess["asked"]:
            sess["asked"].add(q.id)
            return q
    return Question(id="done", text="No more questions. Finish the interview to view your profile.", kind="meta")

@app.post("/api/submit_answer", response_model=SubmitAnswerResponse)
def submit_answer(payload: SubmitAnswerRequest):
    sess = SESSIONS.get(payload.session_id)
    if not sess:
        return SubmitAnswerResponse(ok=False, next_question_available=False)

    sess["answers"].append(payload.answer_text or "")
    if payload.metrics:
        sess["metrics"].append(payload.metrics)

    # Determine if more questions exist
    more = any(q.id not in sess["asked"] for q in sess["questions"])
    return SubmitAnswerResponse(ok=True, next_question_available=more)

@app.post("/api/finish", response_model=InterviewProfile)
def finish(payload: FinishRequest):
    sess = SESSIONS.get(payload.session_id)
    if not sess:
        # Return a minimal profile
        return InterviewProfile(
            session_id="invalid",
            candidate_name="Unknown",
            role="Unknown",
            summary="Invalid session.",
            weaknesses=[],
            strengths=[],
            dimensions=[],
            recommendations=[],
        )

    built = build_profile(
        candidate_name=sess["candidate_name"],
        role=sess["role"],
        answers=sess["answers"],
        metrics_list=sess["metrics"],
    )

    return InterviewProfile(
        session_id=payload.session_id,
        candidate_name=sess["candidate_name"],
        role=sess["role"],
        summary=built["summary"],
        weaknesses=built["weaknesses"],
        strengths=built["strengths"],
        dimensions=[ProfileDimension(**d) for d in built["dimensions"]],
        recommendations=built["recommendations"],
    )