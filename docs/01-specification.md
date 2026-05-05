# Spécification du Besoin — Resume Ranker

> **Généré par IA** | Validé humain : ☐ Pending  
> Version : 1.0.0 | Date : 2025-05-05

---

## 1. Contexte et Problème

Les équipes RH reçoivent en moyenne **150–300 CV par offre d'emploi**. Le tri manuel prend 6h par offre et introduit des biais implicites (préférences de mise en forme, noms, genre). Ce projet construit un système IA qui :

1. Analyse les CV et offres d'emploi via NLP
2. Calcule un score de matching sémantique
3. Produit un classement ordonné des candidats
4. Expose le tout via une API REST et une interface web

---

## 2. Parties Prenantes

| Rôle | Responsabilité |
|------|---------------|
| Recruteur RH | Dépose les offres, consulte le classement, valide/infirme |
| Candidat | Soumet son CV |
| Data Scientist | Entraîne et surveille les modèles |
| Développeur | Maintient le backend/frontend |
| Manager RH | Supervise les métriques de qualité et d'équité |

---

## 3. Besoins Fonctionnels

### 3.1 Gestion des Offres d'Emploi
- **BF-01** : Créer une offre avec titre, description, compétences requises, niveau d'expérience
- **BF-02** : Lister, filtrer, archiver les offres
- **BF-03** : Exporter une offre en PDF

### 3.2 Gestion des CV
- **BF-04** : Uploader un CV au format PDF ou DOCX
- **BF-05** : Extraction automatique du texte et des compétences
- **BF-06** : Anonymisation des données personnelles (RGPD)
- **BF-07** : Stocker les métadonnées extractées

### 3.3 Matching et Classement
- **BF-08** : Lancer un matching entre une offre et N CVs
- **BF-09** : Afficher le score et le classement (top-K)
- **BF-10** : Expliquer le score (quelles compétences matchent)
- **BF-11** : Filtrer par seuil de score minimum

### 3.4 Validation Humaine
- **BF-12** : Interface de revue pour chaque candidat classé
- **BF-13** : Le recruteur peut valider/rejeter/annoter
- **BF-14** : Les feedbacks sont réinjectés pour ré-entraîner
- **BF-15** : Historique des décisions RH

### 3.5 MLOps
- **BF-16** : Chaque entraînement crée une expérience MLflow
- **BF-17** : Le meilleur modèle est promu via MR approuvée
- **BF-18** : Les données sont versionnées avec DVC
- **BF-19** : Métriques automatiques dans le rapport de MR

---

## 4. Besoins Non-Fonctionnels

| Catégorie | Exigence |
|-----------|---------|
| Performance | Score d'un matching < 2s pour 100 CVs |
| Scalabilité | 1 000 CVs par offre supportés |
| Disponibilité | 99.5% uptime en production |
| Sécurité | Auth JWT, chiffrement des CVs au repos |
| Équité | Disparité entre groupes démographiques < 5% |
| RGPD | Anonymisation avant entraînement, droit à l'oubli |
| Auditabilité | Chaque décision IA tracée avec version du modèle |

---

## 5. Dataset Réel

### Source Principale : Kaggle Resume Dataset
- **URL** : https://www.kaggle.com/datasets/snehaanbhawal/resume-dataset
- **Taille** : ~2400 CVs annotés dans 25 catégories métier
- **Format** : CSV avec colonnes `Category`, `Resume` (texte brut)
- **Catégories** : Data Science, HR, Advocate, Arts, Web Designing, Mechanical Engineer, Sales, Health and fitness, Civil Engineer, Java Developer, Business Analyst, SAP Developer, Automation Testing, Electrical Engineering, Operations Manager, Python Developer, DevOps Engineer, Network Security Engineer, PMO, Database, Hadoop, ETL Developer, DotNet Developer, Blockchain, Testing

### Source Complémentaire : LinkedIn Job Postings
- **URL** : https://www.kaggle.com/datasets/arshkon/linkedin-job-postings
- **Taille** : 33 000+ offres LinkedIn réelles
- **Format** : CSV avec `title`, `description`, `required_skills`

### Pipeline de Données
```
Kaggle CSV → data/raw/ → extract_pdf.py → clean.py → prepare.py → data/processed/
```

---

## 6. Modèles IA

### Baseline : TF-IDF + Cosine Similarity
- Simple, interprétable, rapide
- NDCG@10 attendu : ~0.55–0.62

### Modèle Principal : Sentence-BERT
- `sentence-transformers/all-MiniLM-L6-v2`
- NDCG@10 attendu : ~0.72–0.80
- Latence : ~150ms pour 100 CVs

### Reranking : Cross-Encoder
- `cross-encoder/ms-marco-MiniLM-L-6-v2`
- Appliqué sur top-20 de SBERT
- NDCG@10 attendu : ~0.80–0.87

---

## 7. Critères d'Acceptation

| ID | Critère | Métrique | Seuil |
|----|---------|----------|-------|
| CA-01 | Qualité du matching | NDCG@10 | ≥ 0.75 |
| CA-02 | Vitesse de réponse | Latence P95 | < 2s |
| CA-03 | Équité | Disparité max | < 5% |
| CA-04 | Disponibilité | Uptime | ≥ 99.5% |
| CA-05 | Tests | Couverture | ≥ 80% |

---

## 8. Hors Périmètre (v1.0)

- Multi-langue (uniquement anglais en v1)
- Parsing de vidéos ou portfolios
- Intégration ATS (SAP, Workday)
- Interface mobile native

---

## Validation

| Rôle | Signature | Date |
|------|-----------|------|
| Product Owner | _____________ | ______ |
| Lead Data Scientist | _____________ | ______ |
| Tech Lead | _____________ | ______ |
