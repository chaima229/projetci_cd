"""
Inference pipeline: rank resumes against a job description.
Used by the ML microservice (ml-service/).
"""

import sys
from pathlib import Path
from typing import List, Dict, Any

import yaml

sys.path.insert(0, str(Path(__file__).parent.parent))
PARAMS = yaml.safe_load(open("params.yaml"))

_tfidf_model = None
_sbert_model = None
_ce_model = None


def load_models():
    global _tfidf_model, _sbert_model, _ce_model
    artifact_dir = Path("data/processed/model_artifacts")

    tfidf_path = artifact_dir / "tfidf_matcher.pkl"
    if tfidf_path.exists() and _tfidf_model is None:
        from ml.models.baseline_tfidf import TFIDFMatcher
        _tfidf_model = TFIDFMatcher.load(str(tfidf_path))
        print("[OK] TF-IDF model loaded")

    sbert_path = artifact_dir / "sbert_cache.pkl"
    if sbert_path.exists() and _sbert_model is None:
        from ml.models.sbert_matcher import SBERTMatcher
        _sbert_model = SBERTMatcher.load(str(sbert_path))
        print("[OK] SBERT model loaded")

    if _ce_model is None:
        from ml.models.cross_encoder import CrossEncoderReranker
        _ce_model = CrossEncoderReranker()
        print("[OK] Cross-encoder loaded")


def predict(
    job_text: str,
    resumes: List[Dict[str, Any]],
    model: str = "cross_encoder",
    top_k: int = 10,
) -> List[Dict[str, Any]]:
    """
    Args:
        job_text: full job description text
        resumes: list of {"id": str, "text": str, "skills": list}
        model: "tfidf" | "sbert" | "cross_encoder"
        top_k: number of results to return

    Returns:
        list of ranked results with scores and explanations
    """
    load_models()

    resume_ids = [r["id"] for r in resumes]
    resume_texts = [r["text"] for r in resumes]

    if model == "tfidf" and _tfidf_model:
        indices, scores = _tfidf_model.rank(job_text, resume_texts, top_k=top_k)

    elif model in ("sbert", "cross_encoder") and _sbert_model:
        sbert_top_k = PARAMS["models"]["sbert"]["top_k"]
        sbert_indices, sbert_scores = _sbert_model.rank(
            job_text, resume_texts,
            resume_ids=resume_ids,
            top_k=sbert_top_k,
        )

        if model == "cross_encoder" and _ce_model:
            indices, scores = _ce_model.rerank(
                job_text, resume_texts,
                candidate_indices=sbert_indices,
                candidate_scores_sbert=sbert_scores,
                top_k=top_k,
            )
        else:
            indices, scores = sbert_indices[:top_k], sbert_scores[:top_k]

    else:
        # Fallback to TF-IDF
        if _tfidf_model:
            indices, scores = _tfidf_model.rank(job_text, resume_texts, top_k=top_k)
        else:
            return []

    from ml.features.skills_extractor import extract_skills_keyword
    job_skills = set(extract_skills_keyword(job_text))

    results = []
    for rank, (idx, score) in enumerate(zip(indices, scores), 1):
        resume = resumes[idx]
        resume_skills = set(resume.get("skills", extract_skills_keyword(resume["text"])))
        matched = sorted(job_skills & resume_skills)
        missing = sorted(job_skills - resume_skills)

        results.append({
            "rank": rank,
            "resume_id": resume["id"],
            "score": round(float(score), 4),
            "skills_matched": matched,
            "skills_missing": missing,
            "model_used": model,
        })

    return results
