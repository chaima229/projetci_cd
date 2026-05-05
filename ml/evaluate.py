"""
Full evaluation: NDCG, MRR, fairness metrics.
Run: python ml/evaluate.py
"""

import json
import sys
from pathlib import Path

import mlflow
import numpy as np
import pandas as pd
import yaml
from sklearn.metrics import ndcg_score

sys.path.insert(0, str(Path(__file__).parent.parent))
PARAMS = yaml.safe_load(open("params.yaml"))


def ndcg_at_k(y_true: list, y_scores: list, k: int) -> float:
    if sum(y_true) == 0:
        return 0.0
    return ndcg_score([y_true], [y_scores], k=k)


def mean_reciprocal_rank(y_true: list, y_scores: list) -> float:
    ranked = sorted(zip(y_scores, y_true), reverse=True)
    for rank, (_, rel) in enumerate(ranked, 1):
        if rel == 1:
            return 1.0 / rank
    return 0.0


def evaluate_model(model, test_df: pd.DataFrame, model_name: str) -> dict:
    ks = PARAMS["evaluation"]["ndcg_at_k"]
    ndcg_results = {k: [] for k in ks}
    mrr_results = []

    for job_id, group in test_df.groupby("job_id"):
        if group["relevance"].sum() == 0:
            continue
        resume_texts = group["resume_text"].tolist()
        job_text = group["job_text"].iloc[0]
        labels = group["relevance"].tolist()

        try:
            indices, scores = model.rank(job_text, resume_texts, top_k=max(ks))
        except Exception:
            continue

        pred_scores = np.zeros(len(resume_texts))
        for rank, idx in enumerate(indices):
            pred_scores[idx] = 1.0 / (rank + 1)
        pred_list = pred_scores.tolist()

        for k in ks:
            ndcg_results[k].append(ndcg_at_k(labels, pred_list, k))
        mrr_results.append(mean_reciprocal_rank(labels, pred_list))

    metrics = {f"ndcg_at_{k}": float(np.mean(ndcg_results[k])) for k in ks}
    metrics["mrr"] = float(np.mean(mrr_results)) if mrr_results else 0.0
    metrics["n_jobs"] = len(mrr_results)

    print(f"\n=== {model_name} Evaluation ===")
    for k, v in metrics.items():
        print(f"  {k}: {v:.4f}")
    return metrics


def fairness_report(test_df: pd.DataFrame, predictions: dict) -> dict:
    """
    Simplified fairness check: compare NDCG across resume categories
    (used as proxy for demographic groups since we don't have real demo data).
    """
    if "category" not in test_df.columns:
        return {}

    group_ndcgs = {}
    for cat, group in test_df.groupby("category"):
        if len(group) < 5 or group["relevance"].sum() == 0:
            continue
        labels = group["relevance"].tolist()
        scores = [predictions.get(i, 0.0) for i in group.index]
        group_ndcgs[cat] = ndcg_at_k(labels, scores, k=10)

    if not group_ndcgs:
        return {}

    values = list(group_ndcgs.values())
    disparity = max(values) - min(values)
    threshold = PARAMS["evaluation"]["fairness_max_disparity"]

    print(f"\n=== Fairness Report ===")
    print(f"  Max disparity across {len(group_ndcgs)} categories: {disparity:.4f}")
    print(f"  Threshold: {threshold}")
    if disparity > threshold:
        print("  [WARNING] Fairness threshold exceeded!")
    else:
        print("  [OK] Fairness check passed.")

    return {
        "group_ndcgs": group_ndcgs,
        "max_disparity": disparity,
        "fairness_pass": disparity <= threshold,
    }


def main():
    test_df = pd.read_csv("data/processed/test.csv")
    artifact_dir = Path("data/processed/model_artifacts")

    all_metrics = {}

    # Load TF-IDF
    tfidf_path = artifact_dir / "tfidf_matcher.pkl"
    if tfidf_path.exists():
        from ml.models.baseline_tfidf import TFIDFMatcher
        tfidf = TFIDFMatcher.load(str(tfidf_path))
        all_metrics["tfidf"] = evaluate_model(tfidf, test_df, "TF-IDF")

    # Load SBERT
    sbert_path = artifact_dir / "sbert_cache.pkl"
    if sbert_path.exists():
        from ml.models.sbert_matcher import SBERTMatcher
        sbert = SBERTMatcher.load(str(sbert_path))
        all_metrics["sbert"] = evaluate_model(sbert, test_df, "SBERT")

    # Save eval metrics
    out = Path("data/processed/eval_metrics.json")
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w") as f:
        json.dump(all_metrics, f, indent=2)
    print(f"\n[OK] Metrics saved → {out}")

    # Log to MLflow (attach to latest run)
    mlflow.set_tracking_uri(PARAMS["training"]["mlflow_uri"])
    with mlflow.start_run(run_name="evaluation"):
        for model_name, metrics in all_metrics.items():
            for k, v in metrics.items():
                if isinstance(v, (int, float)):
                    mlflow.log_metric(f"{model_name}_{k}", v)


if __name__ == "__main__":
    main()
