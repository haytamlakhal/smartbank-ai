# 🏦 SmartBank AI — Plateforme de détection de fraude bancaire

> Détection de fraude bancaire en temps quasi-réel grâce au Machine Learning, avec tableau de bord décisionnel, gestion des alertes et accès sécurisé par rôles.

![Python](https://img.shields.io/badge/Python-3.11-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-API%20REST-009688)
![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-FF4B4B)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-Docker-316192)
![XGBoost](https://img.shields.io/badge/ML-XGBoost-brightgreen)

---

## 📋 Aperçu

**SmartBank AI** est une plateforme complète de **détection de fraude bancaire**. Elle analyse les transactions, attribue un **score de risque (0-100)** à chaque opération grâce à un modèle de Machine Learning, génère des **alertes** pour les cas suspects, et offre aux équipes bancaires un **tableau de bord** pour investiguer et traiter ces alertes.

Le projet reproduit une architecture **professionnelle en 4 couches découplées**, comme dans une véritable application d'entreprise.

---

## ✨ Fonctionnalités

- 📊 **Dashboard exécutif** — KPIs (transactions, fraudes, taux, montants), répartition fraude / normal, transactions récentes.
- 🔍 **Détection IA** — score de risque 0-100 et niveau (LOW / MEDIUM / HIGH / CRITICAL) pour chaque transaction.
- 🚨 **Gestion des alertes** — liste des alertes et traitement du statut (en investigation, fraude confirmée, faux positif).
- 💳 **Suivi des transactions** — table filtrable par statut.
- 🔐 **Authentification & rôles (RBAC)** — connexion sécurisée (mots de passe hachés) avec 3 rôles : Admin, Analyste fraude, Manager.

---

## 🏗️ Architecture

![Architecture SmartBank AI](SmartBank-pipeline.png)

Le flux : **Utilisateur → Streamlit → FastAPI → PostgreSQL + Moteur ML**

L'interface ne communique jamais directement avec la base de données : elle passe toujours par l'API. Cette séparation rend le projet propre, testable et évolutif.

| Couche | Rôle | Technologies |
| --- | --- | --- |
| Frontend | Interface utilisateur | Streamlit, Plotly |
| Backend / API | Logique métier, endpoints REST | FastAPI, SQLAlchemy, Pydantic |
| Base de données | Stockage | PostgreSQL, Docker |
| Machine Learning | Scoring des transactions | scikit-learn, XGBoost, pandas |
| Sécurité | Authentification & rôles | passlib (bcrypt), RBAC |

---

## 📂 Structure du projet

```
smartbank-ai/
├── app/
│   └── dashboard.py          # Interface Streamlit
├── backend/
│   ├── database.py           # Connexion PostgreSQL
│   ├── models.py             # Modèles SQLAlchemy (8 tables)
│   ├── create_tables.py      # Création des tables
│   ├── seed_data.py          # Génération des données (clients, comptes, transactions)
│   ├── seed_users.py         # Création des utilisateurs
│   ├── run_predictions.py    # Scoring de toutes les transactions
│   └── main.py               # API FastAPI
├── ml/
│   └── train_model.py        # Entraînement du modèle
├── models/                   # Modèle entraîné (.pkl) — généré localement
├── docker-compose.yml        # PostgreSQL + pgAdmin
├── requirements.txt
├── .env.example              # Modèle de variables d'environnement
└── README.md
```

---

## 🚀 Installation & démarrage

### Prérequis
- Python 3.11+
- Docker Desktop

### 1. Cloner le dépôt
```bash
git clone https://github.com/haytamlakhal/smartbank-ai.git
cd smartbank-ai
```

### 2. Créer l'environnement virtuel
```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Configurer les variables d'environnement
Copier `.env.example` en `.env`, puis renseigner les valeurs :
```bash
copy .env.example .env
```

### 4. Lancer la base de données (Docker)
```bash
docker compose up -d
```

### 5. Initialiser la base
```bash
python backend\create_tables.py
python backend\seed_data.py
python backend\seed_users.py
```

### 6. Entraîner le modèle & scorer les transactions
```bash
python ml\train_model.py
python backend\run_predictions.py
```

### 7. Lancer l'API (terminal 1)
```bash
uvicorn main:app --app-dir backend --reload --port 8000
```
Documentation interactive : http://localhost:8000/docs

### 8. Lancer le dashboard (terminal 2)
```bash
streamlit run app\dashboard.py
```

---

## 🔑 Comptes de démonstration

| Rôle | Email | Mot de passe |
| --- | --- | --- |
| Admin | admin@smartbank.com | admin123 |
| Analyste fraude | analyste@smartbank.com | analyste123 |
| Manager | manager@smartbank.com | manager123 |

> ⚠️ Comptes de démonstration, pour un usage local uniquement.

---

## 🧠 Le modèle de Machine Learning

- **Algorithme** : XGBoost (gestion du déséquilibre via `scale_pos_weight`).
- **Pipeline** : `ColumnTransformer` (encodage des variables catégorielles) + classifieur, assemblés dans un `Pipeline` scikit-learn.
- **Sortie** : probabilité de fraude → score de risque 0-100 → niveau (LOW / MEDIUM / HIGH / CRITICAL).
- **Principe** : modèle entraîné hors-ligne, chargé une seule fois, puis servi par l'API.

---

## 👤 Auteur

**Haytam Lakhal** — Étudiant ingénieur en Business Intelligence & Data Science, Master en Intelligence Artificielle (ISMAGI Rabat).

🔗 LinkedIn : _à compléter avec le lien de ton profil_
