# Architecture Technique — Resume Ranker

> Version : 1.0.0 | Date : 2025-05-05

---

## 1. Vue d'Ensemble

```
┌─────────────────────────────────────────────────────────┐
│                     CLIENT LAYER                         │
│              Next.js 14 (Port 3000)                      │
└─────────────────────┬───────────────────────────────────┘
                      │ HTTP/REST
┌─────────────────────▼───────────────────────────────────┐
│                    API LAYER                             │
│               FastAPI (Port 8000)                        │
│   /api/v1/jobs  /api/v1/resumes  /api/v1/matching        │
└──────────┬──────────────────────────┬───────────────────┘
           │                          │
┌──────────▼──────────┐  ┌───────────▼──────────────────┐
│   DATA LAYER        │  │       ML LAYER               │
│   PostgreSQL        │  │   MLflow Model Registry      │
│   (Port 5432)       │  │   (Port 5000)                │
│                     │  │                              │
│  - jobs             │  │  ┌─────────────────────┐     │
│  - resumes          │  │  │ 1. TF-IDF Baseline  │     │
│  - matches          │  │  │ 2. SBERT Matcher    │     │
│  - reviews          │  │  │ 3. Cross-Encoder    │     │
│  - feedback         │  │  └─────────────────────┘     │
└─────────────────────┘  └──────────────────────────────┘
                                      │
┌─────────────────────────────────────▼──────────────────┐
│                   DATA VERSIONING                        │
│                 DVC + Local/S3 Remote                    │
│           data/raw → interim → processed                 │
└────────────────────────────────────────────────────────┘
```

---

## 2. Composants Détaillés

### 2.1 Frontend (Next.js 14)
- **App Router** avec Server Components
- **TailwindCSS** + shadcn/ui pour les composants
- **SWR** pour le data fetching
- **React Hook Form** + Zod pour les formulaires
- **recharts** pour les visualisations de scores

Pages principales :
- `/jobs` — Liste et création d'offres
- `/resumes` — Upload et gestion de CVs
- `/ranking/[jobId]` — Tableau de classement
- `/review/[matchId]` — Interface de validation humaine

### 2.2 Backend (FastAPI)
- **FastAPI 0.104+** avec lifespan events
- **SQLAlchemy 2.0** (async) + Alembic migrations
- **Pydantic v2** pour la validation
- **python-jose** pour JWT
- **celery** pour les tâches asynchrones (PDF processing)

Routes :
```
POST   /api/v1/jobs/                  — Créer une offre
GET    /api/v1/jobs/                  — Lister les offres
GET    /api/v1/jobs/{id}              — Détail d'une offre

POST   /api/v1/resumes/upload         — Upload CV (PDF/DOCX)
GET    /api/v1/resumes/               — Lister les CVs
GET    /api/v1/resumes/{id}           — Détail d'un CV

POST   /api/v1/matching/{job_id}      — Lancer le matching
GET    /api/v1/matching/{job_id}/results — Résultats classés

POST   /api/v1/reviews/{match_id}     — Valider/rejeter un candidat
GET    /api/v1/reviews/               — Historique reviews
```

### 2.3 ML Service
- **Chargement lazy** du modèle au démarrage
- **Cache en mémoire** des embeddings (TTL 1h)
- **MLflow Model Registry** : modèle en production tagué `@production`
- **Fallback** vers TF-IDF si SBERT indisponible

### 2.4 Base de Données (PostgreSQL 15)
- Schéma dans `backend/app/db/models.py`
- Migrations avec Alembic
- Backup automatique via pg_dump dans CI

---

## 3. Pipeline MLOps

```
Developer Push
     │
     ▼
GitHub Actions CI (ci.yml)
├── lint (ruff, mypy)
├── tests (pytest)
├── build Docker images
└── Si ML code change →
         │
         ▼
    ml-train.yml
    ├── dvc repro (full pipeline)
    ├── mlflow log metrics
    ├── check NDCG ≥ threshold
    ├── generate MR avec rapport
    └── Attendre approbation humaine
              │
         Approuvé
              │
              ▼
         deploy.yml
         └── docker push → production
```

---

## 4. Sécurité

| Composant | Mesure |
|-----------|--------|
| Auth | JWT (HS256, 24h expiry) |
| CVs | Chiffrés au repos (AES-256) |
| API | Rate limiting (100 req/min) |
| DB | Connexions SSL, mot de passe rotaion |
| Données perso | Hachage SHA-256 avant entraînement |

---

## 5. Scalabilité

- Backend : horizontal scaling derrière nginx
- ML inference : mise en cache Redis (embeddings)
- DB : connexion pooling (PgBouncer)
- Fichiers : stockage objet S3 pour les CVs en prod

---

## 6. Choix Technologiques

| Décision | Option choisie | Raison |
|----------|---------------|--------|
| ORM | SQLAlchemy 2.0 async | Performance + type safety |
| Embeddings | all-MiniLM-L6-v2 | 384 dim, rapide, multilingue |
| Tracking | MLflow | Open source, intégration DVC |
| Frontend | Next.js 14 | SSR + App Router moderne |
| DB | PostgreSQL | pgvector disponible pour v2 |
