# Contrat API — Resume Ranker

> Version : v1 | Base URL : `http://localhost:8000/api/v1`

---

## Authentification

```http
POST /auth/token
Content-Type: application/json

{ "email": "recruiter@company.com", "password": "secret" }
```
**Response** : `{ "access_token": "<JWT>", "token_type": "bearer" }`

Toutes les routes suivantes nécessitent : `Authorization: Bearer <token>`

---

## Jobs

### Créer une offre
```http
POST /jobs/
Content-Type: application/json

{
  "title": "Senior Python Developer",
  "description": "We are looking for...",
  "company": "TechCorp",
  "location": "Paris / Remote",
  "skills_required": ["Python", "FastAPI", "PostgreSQL", "Docker"],
  "experience_years_min": 3,
  "experience_years_max": 7
}
```
**201** : `{ "id": "uuid", "title": "...", "status": "OPEN", "created_at": "..." }`

### Lister les offres
```http
GET /jobs/?status=OPEN&page=1&size=20
```
**200** : `{ "items": [...], "total": 42, "page": 1, "size": 20 }`

### Détail d'une offre
```http
GET /jobs/{job_id}
```
**200** : Objet job complet avec statistiques de matching

---

## Resumes

### Upload d'un CV
```http
POST /resumes/upload
Content-Type: multipart/form-data

file: <PDF_FILE>
```
**202** : `{ "id": "uuid", "status": "processing", "message": "CV en cours d'analyse" }`

Le processing est asynchrone. Polling via :
```http
GET /resumes/{resume_id}/status
```
**200** : `{ "status": "ready" | "processing" | "failed", "skills": [...] }`

### Lister les CVs
```http
GET /resumes/?skill=Python&page=1&size=20
```

---

## Matching

### Lancer un matching
```http
POST /matching/{job_id}
Content-Type: application/json

{
  "resume_ids": ["uuid1", "uuid2"],   // vide = tous les CVs
  "model": "cross_encoder",           // "tfidf" | "sbert" | "cross_encoder"
  "top_k": 20
}
```
**202** : `{ "task_id": "uuid", "status": "queued" }`

### Résultats du matching
```http
GET /matching/{job_id}/results?top_k=10&min_score=0.5
```
**200** :
```json
{
  "job_id": "uuid",
  "model_version": "sbert_v2.1",
  "results": [
    {
      "rank": 1,
      "resume_id": "uuid",
      "candidate_name": "John D.",
      "score_final": 0.923,
      "score_sbert": 0.891,
      "skills_matched": ["Python", "FastAPI", "PostgreSQL"],
      "skills_missing": ["Kubernetes"],
      "explanation": "Strong match on technical skills. 4 years exp vs 3 required."
    }
  ],
  "total_candidates": 87,
  "ndcg_estimated": 0.82
}
```

---

## Reviews (Validation Humaine)

### Valider un candidat
```http
POST /reviews/
Content-Type: application/json

{
  "match_id": "uuid",
  "decision": "APPROVED",
  "notes": "Excellent profil technique, à convoquer"
}
```

### Lister les reviews
```http
GET /reviews/?job_id={job_id}&decision=PENDING
```

### Feedback pour ré-entraînement
```http
POST /reviews/{review_id}/feedback
Content-Type: application/json

{
  "label": "RELEVANT",
  "reason": "Le candidat avait les compétences mais le score était trop bas"
}
```

---

## Codes d'Erreur

| Code | Signification |
|------|--------------|
| 400 | Requête invalide (validation Pydantic) |
| 401 | Token manquant ou expiré |
| 403 | Permission insuffisante |
| 404 | Ressource introuvable |
| 409 | Conflit (CV déjà uploadé, email dupliqué) |
| 422 | Données non traitables (PDF corrompu) |
| 429 | Rate limit dépassé |
| 503 | Modèle ML indisponible |

---

## Exemples cURL

```bash
# Authentification
TOKEN=$(curl -s -X POST http://localhost:8000/api/v1/auth/token \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@demo.com","password":"admin123"}' | jq -r .access_token)

# Créer une offre
curl -X POST http://localhost:8000/api/v1/jobs/ \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"title":"Data Scientist","description":"...","skills_required":["Python","ML"]}'

# Uploader un CV
curl -X POST http://localhost:8000/api/v1/resumes/upload \
  -H "Authorization: Bearer $TOKEN" \
  -F "file=@cv_john_doe.pdf"

# Lancer le matching
curl -X POST http://localhost:8000/api/v1/matching/{JOB_ID} \
  -H "Authorization: Bearer $TOKEN" \
  -d '{"model":"cross_encoder","top_k":10}'
```
