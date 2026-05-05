"""
Download real datasets from Kaggle.
Requires: KAGGLE_USERNAME and KAGGLE_KEY env vars (or ~/.kaggle/kaggle.json)

Datasets:
  - snehaanbhawal/resume-dataset (~2400 real CVs, 25 categories)
  - arshkon/linkedin-job-postings (33k+ real job postings)
"""

import os
import sys
import zipfile
import shutil
from pathlib import Path

DATA_RAW = Path("data/raw")
DATA_RAW.mkdir(parents=True, exist_ok=True)


def check_kaggle():
    try:
        import kaggle  # noqa: F401
        return True
    except ImportError:
        print("kaggle package not found. Install: pip install kaggle")
        return False


def download_resume_dataset():
    target = DATA_RAW / "resumes.csv"
    if target.exists():
        print(f"[SKIP] {target} already exists")
        return

    print("Downloading Resume Dataset from Kaggle...")
    os.system(
        "kaggle datasets download -d snehaanbhawal/resume-dataset "
        f"-p {DATA_RAW} --unzip"
    )
    # Rename to standard name
    downloaded = DATA_RAW / "UpdatedResumeDataSet.csv"
    if downloaded.exists():
        downloaded.rename(target)
        print(f"[OK] Saved to {target}")
    else:
        print("[ERROR] Resume dataset not found after download")


def download_job_postings():
    target = DATA_RAW / "job_postings.csv"
    if target.exists():
        print(f"[SKIP] {target} already exists")
        return

    print("Downloading LinkedIn Job Postings from Kaggle...")
    tmp = DATA_RAW / "linkedin-job-postings"
    os.system(
        "kaggle datasets download -d arshkon/linkedin-job-postings "
        f"-p {DATA_RAW} --unzip"
    )
    # Find and rename
    for f in DATA_RAW.glob("**/job_postings.csv"):
        shutil.copy(f, target)
        print(f"[OK] Saved to {target}")
        break
    else:
        print("[WARN] Job postings CSV not found - using synthetic fallback")
        _create_synthetic_jobs(target)


def _create_synthetic_jobs(target: Path):
    """Fallback: create minimal synthetic job postings if Kaggle unavailable."""
    import csv
    jobs = [
        {
            "title": "Data Scientist",
            "description": "Seeking a data scientist with Python, ML, and SQL skills. "
                           "Experience with sklearn, pandas, and deep learning frameworks required.",
            "required_skills": "Python,Machine Learning,SQL,sklearn,pandas,TensorFlow",
            "company": "DataCorp",
            "location": "Paris",
        },
        {
            "title": "Python Developer",
            "description": "Looking for Python developer with FastAPI, PostgreSQL, Docker. "
                           "REST API design and microservices experience needed.",
            "required_skills": "Python,FastAPI,PostgreSQL,Docker,REST API",
            "company": "TechStart",
            "location": "Lyon",
        },
        {
            "title": "DevOps Engineer",
            "description": "DevOps engineer needed for CI/CD, Kubernetes, AWS, Terraform. "
                           "Experience with GitHub Actions and monitoring tools.",
            "required_skills": "Kubernetes,Docker,AWS,Terraform,CI/CD,GitHub Actions",
            "company": "CloudOps",
            "location": "Remote",
        },
        {
            "title": "Java Developer",
            "description": "Senior Java developer with Spring Boot, microservices, JPA. "
                           "Knowledge of Kafka and REST APIs required.",
            "required_skills": "Java,Spring Boot,JPA,Kafka,REST API,Microservices",
            "company": "FinanceTech",
            "location": "Bordeaux",
        },
        {
            "title": "HR Manager",
            "description": "HR manager with recruitment, talent management, HRIS experience. "
                           "Strong interpersonal and communication skills.",
            "required_skills": "Recruitment,HR,Talent Management,HRIS,Communication",
            "company": "PeopleCo",
            "location": "Marseille",
        },
    ]
    with open(target, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=jobs[0].keys())
        writer.writeheader()
        writer.writerows(jobs)
    print(f"[OK] Created synthetic job postings at {target}")


def main():
    if not check_kaggle():
        print("Falling back to synthetic data...")
        _create_synthetic_jobs(DATA_RAW / "job_postings.csv")
        return

    download_resume_dataset()
    download_job_postings()
    print("\n[DONE] Data download complete.")
    print(f"  - {DATA_RAW}/resumes.csv")
    print(f"  - {DATA_RAW}/job_postings.csv")


if __name__ == "__main__":
    main()
