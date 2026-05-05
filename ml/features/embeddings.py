"""Generate sentence embeddings using Sentence-BERT."""

from typing import List, Union
import numpy as np
import yaml

PARAMS = yaml.safe_load(open("params.yaml"))
SBERT_MODEL = PARAMS["features"]["sbert_model"]
BATCH_SIZE = PARAMS["models"]["sbert"]["batch_size"]

_model = None


def get_model():
    global _model
    if _model is None:
        from sentence_transformers import SentenceTransformer
        _model = SentenceTransformer(SBERT_MODEL)
    return _model


def encode(texts: Union[str, List[str]], batch_size: int = BATCH_SIZE) -> np.ndarray:
    """Encode texts into embedding vectors."""
    if isinstance(texts, str):
        texts = [texts]
    model = get_model()
    return model.encode(
        texts,
        batch_size=batch_size,
        show_progress_bar=len(texts) > 100,
        convert_to_numpy=True,
        normalize_embeddings=True,
    )


def cosine_similarity(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """Cosine similarity between embedding(s) a and b."""
    if a.ndim == 1:
        a = a[np.newaxis, :]
    if b.ndim == 1:
        b = b[np.newaxis, :]
    # Already L2-normalized by encode() → dot product = cosine similarity
    return (a @ b.T).squeeze()


def rank_resumes_sbert(job_text: str, resume_texts: List[str], top_k: int = 20):
    """Return indices sorted by cosine similarity (descending)."""
    job_emb = encode(job_text)
    resume_embs = encode(resume_texts)
    scores = cosine_similarity(job_emb, resume_embs)
    if scores.ndim == 0:
        scores = np.array([float(scores)])
    ranked_idx = np.argsort(scores)[::-1][:top_k]
    return ranked_idx.tolist(), scores[ranked_idx].tolist()


if __name__ == "__main__":
    job = "Python developer with FastAPI and PostgreSQL experience."
    resumes = [
        "Senior Python engineer, 5 years FastAPI Django PostgreSQL.",
        "Java Spring Boot developer with MySQL experience.",
        "Data scientist with Python pandas sklearn deep learning.",
    ]
    indices, scores = rank_resumes_sbert(job, resumes, top_k=3)
    for rank, (i, s) in enumerate(zip(indices, scores), 1):
        print(f"  #{rank}: score={s:.3f} | {resumes[i][:60]}")
