# Resume Ranker — AI-Powered CV Matching System

A full-stack AI application that automatically ranks CVs against job descriptions using NLP and semantic matching. Built with a complete MLOps lifecycle: data versioning (DVC), experiment tracking (MLflow), automated CI/CD, and human-in-the-loop validation.

## Architecture Overview

```
Real Dataset (Kaggle) → DVC → ML Pipeline → MLflow → FastAPI → Next.js
                                    ↓
                           GitHub Actions (CI/CD)
                                    ↓
                           Human Review (MR Gate)
```

## Tech Stack

| Layer | Technology |
|-------|-----------|
| ML | scikit-learn, sentence-transformers, spaCy |
| Experiment Tracking | MLflow |
| Data Versioning | DVC + S3/local remote |
| Backend | FastAPI + PostgreSQL + SQLAlchemy |
| Frontend | Next.js 14 + TailwindCSS + shadcn/ui |
| Containerization | Docker + docker-compose |
| CI/CD | GitHub Actions |

## Dataset

Uses the **Kaggle Resume Dataset** (~2400 real CVs across 25 job categories) combined with **LinkedIn Job Postings** dataset for realistic job descriptions.

- Download: `python ml/data/download_data.py`
- Source: [Kaggle Resume Dataset](https://www.kaggle.com/datasets/snehaanbhawal/resume-dataset)

## Quick Start

```bash
# 1. Clone and setup
git clone <repo>
cd resume-ranker
cp .env.example .env

# 2. Start all services
docker-compose up --build

# 3. Pull data (requires DVC remote configured)
dvc pull

# 4. Train models
python ml/train.py

# 5. Access
# Frontend: http://localhost:3000
# API docs: http://localhost:8000/docs
# MLflow:   http://localhost:5000
```

## Project Structure

```
resume-ranker/
├── docs/               # Specs, architecture, API contracts
├── data/               # DVC-versioned data (raw → processed)
├── notebooks/          # EDA + model experiments
├── ml/                 # ML pipeline code
├── backend/            # FastAPI REST API
├── frontend/           # Next.js web app
└── .github/workflows/  # CI/CD pipelines
```

## AI Pipeline

1. **PDF Extraction** → `ml/data/extract_pdf.py`
2. **Cleaning & Anonymisation** → `ml/data/clean.py`
3. **Skills NER** → `ml/features/skills_extractor.py`
4. **Embeddings** → `ml/features/embeddings.py` (Sentence-BERT)
5. **Matching Models** → TF-IDF baseline → SBERT → Cross-Encoder
6. **Evaluation** → NDCG, MRR, fairness metrics

## Human Validation Loop

Every model retrain triggers a GitHub MR. A human reviewer must:
- Check MLflow metrics (NDCG ≥ 0.75)
- Review fairness report (no demographic bias)
- Approve/reject the MR to deploy

## Development

```bash
# Backend
cd backend && pip install -r requirements.txt
uvicorn app.main:app --reload

# Frontend
cd frontend && npm install && npm run dev

# ML
cd ml && python train.py --experiment baseline_v1
```
