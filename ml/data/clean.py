"""Clean and anonymise resume and job posting text."""

import re
import hashlib
from pathlib import Path

import pandas as pd
import yaml

PARAMS = yaml.safe_load(open("params.yaml"))
DATA = PARAMS["data"]


EMAIL_RE = re.compile(r"[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}")
PHONE_RE = re.compile(r"(\+?\d[\d\s\-().]{7,}\d)")
URL_RE = re.compile(r"https?://\S+|www\.\S+")
NAME_PATTERNS = re.compile(
    r"\b(Mr\.?|Mrs\.?|Ms\.?|Dr\.?|Prof\.?)\s+[A-Z][a-z]+\b"
)


def anonymise(text: str) -> str:
    """Replace PII with placeholders."""
    text = EMAIL_RE.sub("[EMAIL]", text)
    text = PHONE_RE.sub("[PHONE]", text)
    text = URL_RE.sub("[URL]", text)
    text = NAME_PATTERNS.sub("[NAME]", text)
    return text


def clean_text(text: str) -> str:
    """Normalise whitespace, remove control chars."""
    text = re.sub(r"\r\n|\r", "\n", text)
    text = re.sub(r"[^\x09\x0A\x20-\x7EÀ-ɏ]", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    text = re.sub(r"[ \t]{2,}", " ", text)
    return text.strip()


def hash_pii(value: str) -> str:
    return hashlib.sha256(value.encode()).hexdigest()


def clean_resumes():
    src = Path(DATA["raw_resumes"].replace("resumes.csv", "resumes_text.csv"))
    if not src.exists():
        src = Path(DATA["raw_resumes"])
    df = pd.read_csv(src)

    df["raw_text"] = df["raw_text"].fillna("").astype(str)
    df["clean_text"] = df["raw_text"].apply(clean_text).apply(anonymise)
    df["text_length"] = df["clean_text"].str.len()
    df = df[df["text_length"] > 100]

    out = Path(DATA["interim_resumes"])
    out.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(out, index=False)
    print(f"[OK] Cleaned {len(df)} resumes → {out}")


def clean_jobs():
    src = Path(DATA["raw_jobs"])
    if not src.exists():
        print(f"[WARN] {src} not found, skipping job cleaning")
        return

    df = pd.read_csv(src)

    # Standardise column names across different Kaggle schemas
    col_map = {
        "job_title": "title", "Job Title": "title",
        "job_description": "description", "Job Description": "description",
        "skills": "required_skills", "Skills": "required_skills",
    }
    df = df.rename(columns={k: v for k, v in col_map.items() if k in df.columns})

    for col in ["title", "description"]:
        if col in df.columns:
            df[col] = df[col].fillna("").astype(str).apply(clean_text)

    df = df[df.get("description", pd.Series(["x"] * len(df))).str.len() > 50]

    out = Path(DATA["interim_jobs"])
    out.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(out, index=False)
    print(f"[OK] Cleaned {len(df)} job postings → {out}")


if __name__ == "__main__":
    clean_resumes()
    clean_jobs()
