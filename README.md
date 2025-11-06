# Weather Activities API

API développée avec **FastAPI** pour :
- Récupérer la météo et la qualité de l'air (via fournisseurs externes sans clé API)
- Lister des activités (avec filtres)
- Recommander des activités en fonction des conditions météo et air
- Gérer un système de vote Condorcet

---

## 🚀 Stack
- **Python** : 3.11+
- **FastAPI** : 0.115.5
- **Pydantic** : 2.9.2
- **SQLModel** : 0.0.21 (basé sur SQLAlchemy 2.0)
- **httpx** : 0.27.2
- **Base de données** : SQLite (`app.db`)
- **Tests** : pytest, pytest-asyncio
- **Qualité** : black, ruff, isort, mypy

---

## 📂 Structure du projet
app/
api/
routes/
activities.py
air.py
weather.py
votes.py
debug.py
db/
models/
repositories/
schemas/
services/
main.py
data/
tests/
.env (optionnel)
config.yaml (optionnel)
requirements.txt


---

## ⚙️ Installation
# Créer un environnement virtuel
python -m venv .venv
source .venv/bin/activate

# Installer les dépendances
pip install -r requirements.txt


---

# ▶️ Lancer l'application
uvicorn app.main:app --reload

Docs Swagger : http://127.0.0.1:8000/docs
OpenAPI JSON : http://127.0.0.1:8000/openapi.json
Base URL des endpoints : http://127.0.0.1:8000/api/v1


---

# 🔑 Configuration
Aucune clé API requise actuellement (fournisseurs météo et air publics).


---

# 🗄 Base de données

SQLite par défaut (app.db)
Tables créées via SQLModel (activités, votes, etc.)
Données d’exemple dans data/ (optionnel)


---

# 🌐 Endpoints principaux
Health
GET /healthz → Vérifie que l’API est en ligne
Air
GET /api/v1/air?lat=<float>&lon=<float>
Activities
GET /api/v1/activities?category=...&arrondissement=...&q=...
GET /api/v1/activities/recommended?lat=<float>&lon=<float>
Votes
POST /api/v1/votes/ballots
GET /api/v1/votes/condorcet/result?city=<str>&date=<YYYY-MM-DD>


---

# ✅ Tests
pytest
pytest --cov=app --cov-report=term-missing