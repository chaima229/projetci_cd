"""TF-IDF baseline matcher using cosine similarity."""

import pickle
from pathlib import Path
from typing import List, Tuple

import numpy as np
import yaml
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

PARAMS = yaml.safe_load(open("params.yaml"))
TFIDF_PARAMS = PARAMS["models"]["tfidf"]


class TFIDFMatcher:
    def __init__(self):
        self.vectorizer = TfidfVectorizer(
            ngram_range=tuple(TFIDF_PARAMS["ngram_range"]),
            min_df=TFIDF_PARAMS["min_df"],
            max_df=TFIDF_PARAMS["max_df"],
            sublinear_tf=TFIDF_PARAMS["sublinear_tf"],
            stop_words="english",
            max_features=PARAMS["features"]["tfidf_max_features"],
        )
        self._fitted = False

    def fit(self, corpus: List[str]):
        self.vectorizer.fit(corpus)
        self._fitted = True
        return self

    def transform(self, texts: List[str]):
        return self.vectorizer.transform(texts)

    def rank(self, job_text: str, resume_texts: List[str], top_k: int = 20) -> Tuple[List[int], List[float]]:
        """Return (indices, scores) sorted descending by similarity."""
        if not self._fitted:
            self.fit(resume_texts + [job_text])

        job_vec = self.vectorizer.transform([job_text])
        resume_vecs = self.vectorizer.transform(resume_texts)
        scores = cosine_similarity(job_vec, resume_vecs).flatten()
        ranked_idx = np.argsort(scores)[::-1][:top_k]
        return ranked_idx.tolist(), scores[ranked_idx].tolist()

    def save(self, path: str):
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        with open(path, "wb") as f:
            pickle.dump(self, f)
        print(f"[OK] TFIDFMatcher saved → {path}")

    @classmethod
    def load(cls, path: str) -> "TFIDFMatcher":
        with open(path, "rb") as f:
            return pickle.load(f)
