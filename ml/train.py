"""
Main training script with MLflow tracking.
Run: python ml/train.py --experiment resume_ranker_v1
"""

import argparse
import json
import sys
import time
from pathlib import Path

import mlflow
import numpy as np
import pandas as pd
import yaml

sys.path.insert(0, str(Path(__file__).parent.parent))

from ml.models.baseline_tfidf import TFIDFMatcher
from ml.models.sbert_matcher import SBERTMatcher
from ml.features.skills_extractor import extract_skills_keyword

PARAMS = yaml.safe_load(open("params.yaml"))


def train_tfidf(train_df: pd.DataFrame, artifact_dir: Path):
    print("\n[1/3] Training TF-IDF baseline...")
    matcher = TFIDFMatcher()
    corpus = train_df["resume_text"].tolist() + train_df["job_text"].tolist()
    matcher.fit(corpus)
    path = artifact_dir / "tfidf_matcher.pkl"
    matcher.save(str(path))
    mlflow.log_artifact(str(path), "models")
    return matcher


def train_sbert(train_df: pd.DataFrame, artifact_dir: Path):
    print("\n[2/3] Building SBERT index...")
    matcher = SBERTMatcher()
    resumes = train_df.drop_duplicates("resume_id")
    matcher.precompute(
        resume_ids=resumes["resume_id"].astype(str).tolist(),
        resume_texts=resumes["resume_text"].tolist(),
    )
    path = artifact_dir / "sbert_cache.pkl"
    matcher.save(str(path))
    mlflow.log_artifact(str(path), "models")
    return matcher


def quick_eval(model, test_df: pd.DataFrame, model_name: str) -> dict:
    """Quick NDCG@10 estimation on a subset of the test set."""
    from sklearn.metrics import ndcg_score

    job_groups = test_df.groupby("job_id")
    ndcg_scores = []

    for job_id, group in list(job_groups)[:50]:  # sample 50 jobs
        if group["relevance"].sum() == 0:
            continue
        resume_texts = group["resume_text"].tolist()
        job_text = group["job_text"].iloc[0]
        labels = group["relevance"].tolist()

        try:
            indices, scores = model.rank(job_text, resume_texts, top_k=10)
            pred_scores = np.zeros(len(resume_texts))
            for rank, idx in enumerate(indices):
                pred_scores[idx] = 1.0 / (rank + 1)

            ndcg = ndcg_score([labels], [pred_scores.tolist()])
            ndcg_scores.append(ndcg)
        except Exception as e:
            print(f"  [WARN] NDCG eval failed for job {job_id}: {e}")

    avg_ndcg = float(np.mean(ndcg_scores)) if ndcg_scores else 0.0
    print(f"  {model_name} NDCG@10 = {avg_ndcg:.4f} (n={len(ndcg_scores)})")
    return {"ndcg_at_10": avg_ndcg, "n_jobs_evaluated": len(ndcg_scores)}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--experiment", default=PARAMS["training"]["experiment_name"])
    parser.add_argument("--model", choices=["tfidf", "sbert", "all"], default="all")
    args = parser.parse_args()

    mlflow.set_tracking_uri(PARAMS["training"]["mlflow_uri"])
    mlflow.set_experiment(args.experiment)

    train_df = pd.read_csv("data/processed/train.csv")
    test_df = pd.read_csv("data/processed/test.csv")
    print(f"Train: {len(train_df)} pairs | Test: {len(test_df)} pairs")

    artifact_dir = Path("data/processed/model_artifacts")
    artifact_dir.mkdir(parents=True, exist_ok=True)

    with mlflow.start_run(run_name=f"train_{int(time.time())}") as run:
        mlflow.log_params(PARAMS["models"])
        mlflow.log_params(PARAMS["features"])
        mlflow.log_param("train_size", len(train_df))
        mlflow.log_param("test_size", len(test_df))

        metrics = {}

        if args.model in ("tfidf", "all"):
            tfidf = train_tfidf(train_df, artifact_dir)
            m = quick_eval(tfidf, test_df, "TF-IDF")
            metrics["tfidf_ndcg_at_10"] = m["ndcg_at_10"]
            mlflow.log_metric("tfidf_ndcg_at_10", m["ndcg_at_10"])

        if args.model in ("sbert", "all"):
            sbert = train_sbert(train_df, artifact_dir)
            m = quick_eval(sbert, test_df, "SBERT")
            metrics["sbert_ndcg_at_10"] = m["ndcg_at_10"]
            mlflow.log_metric("sbert_ndcg_at_10", m["ndcg_at_10"])

        # Save metrics to file (DVC picks this up)
        with open("data/processed/metrics.json", "w") as f:
            json.dump(metrics, f, indent=2)
        mlflow.log_artifact("data/processed/metrics.json")

        print(f"\n[DONE] Run ID: {run.info.run_id}")
        print(f"  Metrics: {metrics}")

        # Check threshold
        best_ndcg = max(metrics.values()) if metrics else 0
        threshold = PARAMS["evaluation"]["min_ndcg_threshold"]
        if best_ndcg < threshold:
            print(f"\n[WARNING] Best NDCG {best_ndcg:.4f} < threshold {threshold}")
            print("  Model will NOT be promoted to production automatically.")
        else:
            print(f"\n[OK] NDCG {best_ndcg:.4f} ≥ threshold {threshold} — ready for MR.")
            mlflow.set_tag("promotion_candidate", "true")
            mlflow.set_tag("run_id_for_mr", run.info.run_id)


if __name__ == "__main__":
    main()
