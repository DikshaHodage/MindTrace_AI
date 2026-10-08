from __future__ import annotations

import logging
from typing import Optional

from fastapi import APIRouter, HTTPException, Query

from app.data.examples import load_examples
from app.data.techniques import public_catalog
from app.database import db
from app.ml.model_registry import registry
from app.schemas.analysis import AnalysisResult, AnalyzeRequest, FeedbackRequest, UrlAnalysis, UrlRequest
from app.services.analyzer import analyze_text
from app.services.entities import spacy_status
from app.services.risk_engine import LEVELS, WEIGHTS
from app.services.url_analyzer import analyze_url

log = logging.getLogger("mindtrace.api")
router = APIRouter(prefix="/api")

VERSION = "1.0.0"


@router.get("/health")
def health() -> dict:
    db_ok = True
    try:
        db.list_analyses(limit=1)
    except Exception as exc:  # pragma: no cover
        log.error("Database check failed: %s", exc)
        db_ok = False
    return {
        "status": "ok",
        "version": VERSION,
        "database": "ok" if db_ok else "error",
        "models": registry.info(),
        "ner": spacy_status(),
        "risk_weights": WEIGHTS,
        "risk_levels": [{"max": m, "level": l, "meaning": d} for m, l, d in LEVELS],
    }


@router.post("/analyze", response_model=AnalysisResult)
def analyze(req: AnalyzeRequest) -> dict:
    text = req.text.strip()
    if not text:
        raise HTTPException(status_code=422, detail="Please enter a message to analyze.")
    result = analyze_text(text)
    if req.store:
        try:
            result["id"], result["created_at"] = db.save_analysis(result)
        except Exception as exc:  # history must never break analysis
            log.error("Could not save analysis: %s", exc)
    return result


@router.get("/examples")
def examples() -> list[dict]:
    return load_examples()


@router.get("/techniques")
def techniques() -> list[dict]:
    return public_catalog()


@router.post("/analyze-url", response_model=UrlAnalysis)
def analyze_url_endpoint(req: UrlRequest) -> dict:
    if not req.url.strip():
        raise HTTPException(status_code=422, detail="Please provide a URL.")
    return analyze_url(req.url)


@router.get("/history")
def history(
    limit: int = Query(50, ge=1, le=500),
    offset: int = Query(0, ge=0),
    search: Optional[str] = Query(None, max_length=200),
    level: Optional[str] = Query(None, pattern="(?i)^(low|moderate|elevated|high|critical)$"),
) -> dict:
    items, total = db.list_analyses(limit, offset, search, level)
    return {"items": items, "total": total}


@router.get("/history/{analysis_id}", response_model=AnalysisResult)
def history_item(analysis_id: int) -> dict:
    item = db.get_analysis(analysis_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Analysis not found.")
    return item


@router.delete("/history/{analysis_id}")
def delete_history_item(analysis_id: int) -> dict:
    if not db.delete_analysis(analysis_id):
        raise HTTPException(status_code=404, detail="Analysis not found.")
    return {"deleted": analysis_id}


@router.delete("/history")
def clear_history() -> dict:
    return {"deleted": db.clear_analyses()}


@router.post("/feedback")
def submit_feedback(req: FeedbackRequest) -> dict:
    item = db.get_analysis(req.analysis_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Analysis not found.")
    fid = db.save_feedback(req.analysis_id, req.rating, req.comment)
    return {"id": fid, "analysis_id": req.analysis_id, "rating": req.rating}


@router.get("/feedback/{analysis_id}")
def get_feedback(analysis_id: int) -> dict:
    fb = db.get_feedback(analysis_id)
    return fb or {"rating": None, "comment": "", "created_at": None}


@router.get("/stats")
def stats() -> dict:
    s = db.stats()
    s["feedback"] = db.feedback_stats()
    return s
