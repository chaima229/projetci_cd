"""
ML Inference Microservice — Python FastAPI
Called internally by the Node.js backend.
Port: 8001
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from ml.predict import predict, load_models
from ml.features.skills_extractor import (
    extract_skills_keyword,
    extract_experience_years,
    extract_education,
)

app = FastAPI(title="Resume Ranker ML Service", version="1.0.0")


@app.on_event("startup")
async def startup():
    load_models()


class Resume(BaseModel):
    id: str
    text: str
    skills: Optional[List[str]] = None


class RankRequest(BaseModel):
    job_text: str
    resumes: List[Resume]
    model: str = "cross_encoder"
    top_k: int = 10


class ExtractRequest(BaseModel):
    text: str


@app.get("/health")
def health():
    return {"status": "ok", "service": "ml-service"}


@app.post("/rank")
def rank_resumes(req: RankRequest):
    if not req.resumes:
        raise HTTPException(status_code=400, detail="No resumes provided")
    if not req.job_text.strip():
        raise HTTPException(status_code=400, detail="Job text is empty")

    resumes_data = [
        {"id": r.id, "text": r.text, "skills": r.skills or []}
        for r in req.resumes
    ]

    results = predict(
        job_text=req.job_text,
        resumes=resumes_data,
        model=req.model,
        top_k=req.top_k,
    )
    return {"results": results, "total": len(results)}


@app.post("/extract")
def extract_features(req: ExtractRequest):
    """Extract skills, experience, education from raw text."""
    return {
        "skills": extract_skills_keyword(req.text),
        "experience_years": extract_experience_years(req.text),
        "education": extract_education(req.text),
    }
