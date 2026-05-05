"""Cross-encoder reranker: takes top-K from SBERT and reranks with CE."""

from typing import List, Tuple

import numpy as np
import yaml

PARAMS = yaml.safe_load(open("params.yaml"))
CE_MODEL = PARAMS["features"]["cross_encoder_model"]
CE_PARAMS = PARAMS["models"]["cross_encoder"]

_model = None


def get_model():
    global _model
    if _model is None:
        from sentence_transformers.cross_encoder import CrossEncoder
        _model = CrossEncoder(CE_MODEL, max_length=CE_PARAMS["max_length"])
    return _model


class CrossEncoderReranker:
    """Reranks (job, resume) pairs using a cross-encoder."""

    def rerank(
        self,
        job_text: str,
        resume_texts: List[str],
        candidate_indices: List[int],
        candidate_scores_sbert: List[float],
        top_k: int = 10,
    ) -> Tuple[List[int], List[float]]:
        """
        Args:
            job_text: the job description
            resume_texts: all resume texts (indexed by candidate_indices)
            candidate_indices: indices from SBERT top-K
            candidate_scores_sbert: SBERT scores for these candidates
            top_k: final number of results

        Returns:
            (final_indices, final_scores) sorted descending
        """
        model = get_model()
        candidates = [resume_texts[i] for i in candidate_indices]

        # Truncate texts for cross-encoder input limit
        job_trunc = job_text[:512]
        pairs = [(job_trunc, c[:512]) for c in candidates]

        ce_scores = model.predict(pairs, batch_size=CE_PARAMS["batch_size"])
        ce_scores = np.array(ce_scores)

        # Normalise CE scores to [0, 1] range via sigmoid
        ce_scores_norm = 1 / (1 + np.exp(-ce_scores))

        # Weighted combination: 0.4 SBERT + 0.6 CE
        sbert_arr = np.array(candidate_scores_sbert)
        final_scores = 0.4 * sbert_arr + 0.6 * ce_scores_norm

        ranked = np.argsort(final_scores)[::-1][:top_k]
        return (
            [candidate_indices[i] for i in ranked],
            final_scores[ranked].tolist(),
        )
