from typing import Dict, Any, List
import math

def score_answer(answer: str) -> float:
    # Very simple heuristic: length & structure
    if not answer:
        return 0.0
    length = len(answer.split())
    score = min(1.0, length / 120.0)  # saturate around 120 words
    # Bonus for structured cues
    for cue in ("first", "second", "finally", "because", "therefore"):
        if cue in answer.lower():
            score += 0.05
    return min(1.0, score)

def aggregate_metrics(metrics: Dict[str, Any]) -> Dict[str, float]:
    # Metrics expected from the browser: eye_blink_rate, gaze_variance, speech_rate, filler_rate, pitch_var
    defaults = {"eye_blink_rate": 15, "gaze_variance": 0.5, "speech_rate": 130, "filler_rate": 0.05, "pitch_var": 1.0}
    if not metrics:
        metrics = {}
    m = {**defaults, **metrics}

    # Normalize to 0..1 where higher is better (rough heuristic)
    def norm(val, low, high):
        val = max(low, min(high, val))
        return (val - low) / (high - low) if high > low else 0.5

    confidence = 1 - norm(abs(m["gaze_variance"]-0.5), 0, 0.5) * 0.6 - norm(m["filler_rate"], 0, 0.2) * 0.4
    clarity = norm(m["speech_rate"], 90, 160) * 0.7 + norm(m["pitch_var"], 0.5, 2.0) * 0.3
    calm = 1 - norm(abs(m["eye_blink_rate"]-15), 0, 20)

    confidence = max(0.0, min(1.0, confidence))
    clarity = max(0.0, min(1.0, clarity))
    calm = max(0.0, min(1.0, calm))

    return {"confidence": confidence, "clarity": clarity, "calm": calm}

def build_profile(candidate_name: str, role: str, answers: List[str], metrics_list: List[Dict[str, Any]]) -> Dict[str, Any]:
    if not answers:
        answers = [""]

    content_score = sum(score_answer(a) for a in answers) / len(answers)

    agg = {"confidence": 0.0, "clarity": 0.0, "calm": 0.0}
    n = 0
    for m in metrics_list:
        nm = aggregate_metrics(m)
        for k in agg:
            agg[k] += nm[k]
        n += 1
    if n:
        for k in agg:
            agg[k] /= n
    else:
        agg = {"confidence": 0.6, "clarity": 0.6, "calm": 0.6}

    weaknesses = []
    strengths = []

    if content_score < 0.5:
        weaknesses.append("Answers lacked depth or structure.")
    else:
        strengths.append("Clear, structured answers with sufficient detail.")

    for dim, val in agg.items():
        if val < 0.5:
            if dim == "confidence":
                weaknesses.append("Perceived confidence could be improved (gaze/fillers).")
            if dim == "clarity":
                weaknesses.append("Verbal clarity can improve (pace, pitch variety).")
            if dim == "calm":
                weaknesses.append("Appeared tense (blink rate / micro-signals).")
        else:
            strengths.append(f"Good {dim}.")

    recs = [
        "Practice 2-minute STAR answers for common behavioral questions.",
        "Record yourself and review filler words; aim for <3 per minute.",
        "Use unit tests or examples to validate complex logic you discuss.",
        "Pause, breathe, and pace answers: ~140 wpm target.",
    ]

    dims = [
        {"label": "Content depth", "score": round(content_score*10, 1), "notes": "Heuristic length/structure scoring."},
        {"label": "Confidence", "score": round(agg["confidence"]*10, 1), "notes": "Derived from gaze/fillers proxies."},
        {"label": "Clarity", "score": round(agg["clarity"]*10, 1), "notes": "Speech rate & pitch variety proxies."},
        {"label": "Calm", "score": round(agg["calm"]*10, 1), "notes": "Blink rate deviation proxy."},
    ]

    summary = f"{candidate_name}'s simulated interview for {role}: content {dims[0]['score']}/10, confidence {dims[1]['score']}/10, clarity {dims[2]['score']}/10, calm {dims[3]['score']}/10."
    return {
        "summary": summary,
        "weaknesses": weaknesses,
        "strengths": strengths,
        "dimensions": dims,
        "recommendations": recs,
    }