from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any

class StartSessionRequest(BaseModel):
    candidate_name: str = Field(..., description="Name of the candidate")
    role: str = Field(..., description="Target role (e.g., SDE-1, Data Scientist)")
    seniority: str = Field(..., description="Beginner/Intermediate/Advanced")

class StartSessionResponse(BaseModel):
    session_id: str
    message: str

class CodeUpload(BaseModel):
    session_id: str
    language: str = "python"
    code: str

class NextQuestionRequest(BaseModel):
    session_id: str

class Question(BaseModel):
    id: str
    text: str
    kind: str  # "code_based" | "staple"
    tips: Optional[str] = None

class SubmitAnswerRequest(BaseModel):
    session_id: str
    question_id: str
    answer_text: str
    transcript_text: Optional[str] = None  # transcript from frontend speech-to-text
    metrics: Optional[Dict[str, Any]] = None  # webcam/audio metrics from frontend (emotion proxies)

class SubmitAnswerResponse(BaseModel):
    ok: bool
    next_question_available: bool

class FinishRequest(BaseModel):
    session_id: str

class ProfileDimension(BaseModel):
    label: str
    score: float
    notes: Optional[str] = None

class InterviewProfile(BaseModel):
    session_id: str
    candidate_name: str
    role: str
    summary: str
    weaknesses: List[str]
    strengths: List[str]
    dimensions: List[ProfileDimension]
    recommendations: List[str]