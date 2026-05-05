"""Sentence-BERT semantic matcher."""

import pickle
from pathlib import Path
from typing import List, Tuple

import numpy as np

from ml.features.embeddings import encode, cosine_similarity


class SBERTMatcher:
    """Bi-encoder: encodes job and resumes separately, computes cosine sim."""

    def __init__(self):
        self._resume_cache: dict = {}

    def precompute(self, resume_ids: List[str], resume_texts: List[str]):
        """Pre-encode resumes and cache by ID."""
        embs = encode(resume_texts)
        for rid, emb in zip(resume_ids, embs):
            self._resume_cache[rid] = emb

    def rank(
        self,
        job_text: str,
        resume_texts: List[str],
        resume_ids: List[str] = None,
        top_k: int = 20,
    ) -> Tuple[List[int], List[float]]:
        job_emb = encode(job_text)

        if resume_ids and all(rid in self._resume_cache for rid in resume_ids):
            resume_embs = np.stack([self._resume_cache[rid] for rid in resume_ids])
        else:
            resume_embs = encode(resume_texts)

        scores = cosine_similarity(job_emb, resume_embs)
        if scores.ndim == 0:
            scores = np.array([float(scores)])
        ranked_idx = np.argsort(scores)[::-1][:top_k]
        return ranked_idx.tolist(), scores[ranked_idx].tolist()

    def save(self, path: str):
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        with open(path, "wb") as f:
            pickle.dump({"cache": self._resume_cache}, f)

    @classmethod
    def load(cls, path: str) -> "SBERTMatcher":
        instance = cls()
        with open(path, "rb") as f:
            data = pickle.load(f)
        instance._resume_cache = data.get("cache", {})
        return instance
