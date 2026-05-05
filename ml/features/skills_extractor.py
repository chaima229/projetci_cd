"""Extract skills from resume/job text using keyword matching + spaCy NER."""

import re
from pathlib import Path
from typing import List

# Curated tech skills vocabulary (extensible)
SKILLS_VOCAB = {
    # Languages
    "python", "java", "javascript", "typescript", "c++", "c#", "go", "rust",
    "r", "scala", "kotlin", "swift", "php", "ruby", "sql",
    # Frameworks
    "fastapi", "django", "flask", "express", "react", "next.js", "vue", "angular",
    "spring", "spring boot", "laravel", "rails", ".net", "nodejs", "node.js",
    # ML/DS
    "machine learning", "deep learning", "nlp", "computer vision", "sklearn",
    "tensorflow", "pytorch", "keras", "transformers", "bert", "gpt",
    "pandas", "numpy", "scipy", "matplotlib", "seaborn", "plotly",
    # Data
    "postgresql", "mysql", "mongodb", "redis", "elasticsearch", "cassandra",
    "spark", "hadoop", "kafka", "airflow", "dbt", "snowflake", "bigquery",
    # DevOps/Cloud
    "docker", "kubernetes", "aws", "gcp", "azure", "terraform", "ansible",
    "github actions", "ci/cd", "jenkins", "gitlab ci", "helm",
    # Tools
    "git", "linux", "bash", "jira", "confluence", "postman", "swagger",
    # Soft skills
    "agile", "scrum", "kanban", "project management", "leadership",
}


def extract_skills_keyword(text: str) -> List[str]:
    """Fast keyword-based skill extraction."""
    text_lower = text.lower()
    found = []
    for skill in SKILLS_VOCAB:
        pattern = r"\b" + re.escape(skill) + r"\b"
        if re.search(pattern, text_lower):
            found.append(skill)
    return sorted(found)


def extract_skills_spacy(text: str, nlp=None) -> List[str]:
    """spaCy-based NER for organisation/tech entities."""
    if nlp is None:
        try:
            import spacy
            nlp = spacy.load("en_core_web_sm")
        except Exception:
            return extract_skills_keyword(text)

    doc = nlp(text[:10000])  # limit for performance
    entities = [
        ent.text.lower()
        for ent in doc.ents
        if ent.label_ in ("ORG", "PRODUCT", "GPE", "WORK_OF_ART")
    ]
    # Combine with keyword extraction
    keyword_skills = extract_skills_keyword(text)
    return sorted(set(keyword_skills + [e for e in entities if e in SKILLS_VOCAB]))


def extract_experience_years(text: str) -> float:
    """Heuristic extraction of years of experience from text."""
    patterns = [
        r"(\d+)\+?\s*years?\s+of\s+experience",
        r"(\d+)\+?\s*years?\s+experience",
        r"experience\s+of\s+(\d+)\+?\s*years?",
        r"(\d+)\+?\s*ans?\s+d['\']expérience",
    ]
    years = []
    for pattern in patterns:
        matches = re.findall(pattern, text.lower())
        years.extend(int(m) for m in matches)
    return float(max(years)) if years else 0.0


def extract_education(text: str) -> str:
    """Detect highest education level."""
    text_lower = text.lower()
    if any(w in text_lower for w in ["phd", "ph.d", "doctorate", "doctorat"]):
        return "PHD"
    if any(w in text_lower for w in ["master", "msc", "m.sc", "mba", "m.tech"]):
        return "MASTER"
    if any(w in text_lower for w in ["bachelor", "bsc", "b.sc", "b.tech", "licence", "degree"]):
        return "BACHELOR"
    return "OTHER"


if __name__ == "__main__":
    sample = """
    Senior Python Developer with 5 years of experience in FastAPI, PostgreSQL, Docker,
    and Kubernetes. Master's degree in Computer Science. Led agile teams using CI/CD pipelines.
    """
    print("Skills:", extract_skills_keyword(sample))
    print("Experience:", extract_experience_years(sample), "years")
    print("Education:", extract_education(sample))
