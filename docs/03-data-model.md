# Modèle de Données — Resume Ranker

> Version : 1.0.0 | Date : 2025-05-05

---

## Schéma ERD

```
┌─────────────┐       ┌──────────────┐       ┌─────────────────┐
│    jobs     │       │   matches    │       │    resumes      │
│─────────────│       │──────────────│       │─────────────────│
│ id (PK)     │◄──────│ job_id (FK)  │──────►│ id (PK)         │
│ title       │       │ resume_id FK │       │ candidate_name  │
│ description │       │ score_tfidf  │       │ email_hash      │
│ company     │       │ score_sbert  │       │ phone_hash      │
│ location    │       │ score_final  │       │ raw_text        │
│ skills_req  │       │ rank         │       │ skills          │
│ exp_years   │       │ model_version│       │ experience_years│
│ status      │       │ created_at   │       │ education       │
│ created_at  │       └──────┬───────┘       │ file_path       │
│ created_by  │              │               │ created_at      │
└─────────────┘              │               └─────────────────┘
                             │
                    ┌────────▼────────┐
                    │    reviews      │
                    │─────────────────│
                    │ id (PK)         │
                    │ match_id (FK)   │
                    │ reviewer_id(FK) │
                    │ decision        │  ← APPROVED/REJECTED/PENDING
                    │ notes           │
                    │ created_at      │
                    └─────────────────┘

┌─────────────┐
│    users    │
│─────────────│
│ id (PK)     │
│ email       │
│ password_h  │
│ role        │  ← ADMIN/RECRUITER/DATA_SCIENTIST
│ created_at  │
└─────────────┘

┌──────────────────┐
│ model_versions   │
│──────────────────│
│ id (PK)          │
│ mlflow_run_id    │
│ model_name       │
│ ndcg_at_10       │
│ mrr              │
│ fairness_score   │
│ status           │  ← STAGING/PRODUCTION/ARCHIVED
│ promoted_by      │
│ promoted_at      │
│ created_at       │
└──────────────────┘

┌──────────────────┐
│ feedback         │
│──────────────────│
│ id (PK)          │
│ review_id (FK)   │
│ match_id (FK)    │
│ label            │  ← RELEVANT/NOT_RELEVANT
│ reason           │
│ injected_at      │  ← NULL until next train
└──────────────────┘
```

---

## Tables Détaillées

### `jobs`
| Colonne | Type | Contrainte | Description |
|---------|------|-----------|-------------|
| id | UUID | PK | Identifiant unique |
| title | VARCHAR(255) | NOT NULL | Intitulé du poste |
| description | TEXT | NOT NULL | Description complète |
| company | VARCHAR(255) | | Nom de l'entreprise |
| location | VARCHAR(255) | | Ville / Remote |
| skills_required | TEXT[] | | Array de compétences |
| experience_years_min | INTEGER | DEFAULT 0 | Expérience min |
| experience_years_max | INTEGER | | Expérience max |
| status | ENUM | DEFAULT 'OPEN' | OPEN/CLOSED/ARCHIVED |
| created_by | UUID | FK users.id | Recruteur |
| created_at | TIMESTAMP | DEFAULT NOW() | |
| updated_at | TIMESTAMP | | |

### `resumes`
| Colonne | Type | Contrainte | Description |
|---------|------|-----------|-------------|
| id | UUID | PK | |
| candidate_name | VARCHAR(255) | NOT NULL | Nom réel (chiffré) |
| email_hash | VARCHAR(64) | UNIQUE | SHA-256 de l'email |
| phone_hash | VARCHAR(64) | | SHA-256 du téléphone |
| raw_text | TEXT | NOT NULL | Texte extrait du PDF |
| skills | TEXT[] | | NER skills extractées |
| experience_years | FLOAT | | Estimé par NLP |
| education_level | ENUM | | BACHELOR/MASTER/PHD/OTHER |
| file_path | VARCHAR(512) | | Chemin S3 ou local |
| embedding_path | VARCHAR(512) | | Vecteur SBERT sauvegardé |
| created_at | TIMESTAMP | DEFAULT NOW() | |

### `matches`
| Colonne | Type | Contrainte | Description |
|---------|------|-----------|-------------|
| id | UUID | PK | |
| job_id | UUID | FK jobs.id | |
| resume_id | UUID | FK resumes.id | |
| score_tfidf | FLOAT | | Score TF-IDF [0,1] |
| score_sbert | FLOAT | | Cosine similarity SBERT |
| score_final | FLOAT | | Score cross-encoder final |
| rank | INTEGER | | Position dans le classement |
| model_version_id | UUID | FK model_versions.id | |
| skills_matched | TEXT[] | | Compétences communes |
| explanation | JSONB | | Détail du matching |
| created_at | TIMESTAMP | DEFAULT NOW() | |

### `reviews`
| Colonne | Type | Contrainte | Description |
|---------|------|-----------|-------------|
| id | UUID | PK | |
| match_id | UUID | FK matches.id | |
| reviewer_id | UUID | FK users.id | |
| decision | ENUM | NOT NULL | APPROVED/REJECTED/PENDING |
| notes | TEXT | | Commentaire RH |
| created_at | TIMESTAMP | DEFAULT NOW() | |

---

## Index

```sql
CREATE INDEX idx_matches_job_id ON matches(job_id);
CREATE INDEX idx_matches_score_final ON matches(score_final DESC);
CREATE INDEX idx_resumes_email_hash ON resumes(email_hash);
CREATE INDEX idx_reviews_match_id ON reviews(match_id);
CREATE INDEX idx_feedback_injected ON feedback(injected_at) WHERE injected_at IS NULL;
```

---

## Migration Alembic

```bash
alembic init alembic
alembic revision --autogenerate -m "initial_schema"
alembic upgrade head
```
