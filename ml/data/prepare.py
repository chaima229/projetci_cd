"""
Build matched pairs (resume, job) for training.
Since we have category labels in the resume dataset,
we use category→job-title alignment to create relevance labels.
"""

import yaml
import random
from pathlib import Path

import pandas as pd
from sklearn.model_selection import train_test_split

PARAMS = yaml.safe_load(open("params.yaml"))
DATA = PARAMS["data"]
SEED = DATA["random_seed"]

# Mapping Kaggle resume categories → job posting title keywords
CATEGORY_JOB_MAP = {
    "Data Science": ["data scientist", "machine learning", "data analyst"],
    "Python Developer": ["python developer", "backend developer", "software engineer"],
    "Java Developer": ["java developer", "software engineer", "backend"],
    "DevOps Engineer": ["devops", "sre", "cloud engineer", "infrastructure"],
    "Web Designing": ["frontend", "ui developer", "web designer"],
    "HR": ["hr manager", "human resources", "recruiter", "talent acquisition"],
    "Sales": ["sales manager", "account executive", "business development"],
    "Testing": ["qa engineer", "test engineer", "quality assurance"],
    "Business Analyst": ["business analyst", "product analyst", "ba"],
    "Network Security Engineer": ["security engineer", "network engineer", "cybersecurity"],
    "Database": ["database administrator", "dba", "data engineer"],
    "Hadoop": ["big data", "hadoop", "data engineer", "spark"],
    "ETL Developer": ["etl developer", "data engineer", "bi developer"],
    "Blockchain": ["blockchain developer", "smart contract", "web3"],
    "Mechanical Engineer": ["mechanical engineer", "product engineer"],
    "Civil Engineer": ["civil engineer", "structural engineer"],
    "Electrical Engineering": ["electrical engineer", "electronics engineer"],
    "Health and fitness": ["healthcare", "fitness trainer", "wellness"],
    "Arts": ["graphic designer", "creative director", "artist"],
    "Advocate": ["lawyer", "legal advisor", "attorney"],
    "Operations Manager": ["operations manager", "project manager", "coo"],
    "PMO": ["project manager", "pmo", "program manager"],
    "SAP Developer": ["sap consultant", "sap developer", "erp"],
    "Automation Testing": ["automation engineer", "selenium", "qa automation"],
    "DotNet Developer": [".net developer", "c# developer", "dotnet"],
}


def load_data():
    resumes = pd.read_csv(DATA["interim_resumes"])
    jobs_path = Path(DATA["interim_jobs"])
    if jobs_path.exists():
        jobs = pd.read_csv(jobs_path)
    else:
        # Minimal synthetic jobs for structure
        jobs = pd.DataFrame([
            {"title": "Data Scientist", "description": "Python ML SQL experience required."},
            {"title": "Python Developer", "description": "FastAPI Django REST API."},
            {"title": "DevOps Engineer", "description": "Kubernetes Docker AWS CI/CD."},
        ])
    return resumes, jobs


def match_resume_to_jobs(resume_row, jobs_df):
    """Return list of (job_idx, relevance) tuples."""
    category = str(resume_row.get("category", "")).strip()
    keywords = CATEGORY_JOB_MAP.get(category, [])

    pairs = []
    for idx, job in jobs_df.iterrows():
        title = str(job.get("title", "")).lower()
        desc = str(job.get("description", "")).lower()

        # Relevance: 1 if job matches resume category, 0 otherwise
        is_relevant = any(kw in title or kw in desc for kw in keywords)
        pairs.append((idx, int(is_relevant)))
    return pairs


def build_pairs(resumes, jobs, max_negative_ratio=3):
    records = []
    for _, resume in resumes.iterrows():
        pairs = match_resume_to_jobs(resume, jobs)
        positives = [(j, r) for j, r in pairs if r == 1]
        negatives = [(j, r) for j, r in pairs if r == 0]

        # Balance positive/negative
        neg_sample = random.sample(
            negatives,
            min(len(negatives), len(positives) * max_negative_ratio)
        )

        for job_idx, relevance in positives + neg_sample:
            job = jobs.iloc[job_idx]
            records.append({
                "resume_id": resume.get("resume_id", 0),
                "job_id": job_idx,
                "resume_text": resume.get("clean_text", resume.get("raw_text", "")),
                "job_text": f"{job.get('title', '')} {job.get('description', '')}",
                "category": resume.get("category", ""),
                "relevance": relevance,
            })
    return pd.DataFrame(records)


def main():
    random.seed(SEED)
    resumes, jobs = load_data()
    print(f"Loaded {len(resumes)} resumes, {len(jobs)} jobs")

    pairs = build_pairs(resumes, jobs)
    print(f"Built {len(pairs)} pairs ({pairs['relevance'].sum()} positive)")

    train, test = train_test_split(
        pairs, test_size=DATA["test_size"], random_state=SEED, stratify=pairs["relevance"]
    )

    out = Path("data/processed")
    out.mkdir(parents=True, exist_ok=True)
    pairs.to_csv(out / "matched_pairs.csv", index=False)
    train.to_csv(out / "train.csv", index=False)
    test.to_csv(out / "test.csv", index=False)
    print(f"[OK] train={len(train)}, test={len(test)} → data/processed/")


if __name__ == "__main__":
    main()
