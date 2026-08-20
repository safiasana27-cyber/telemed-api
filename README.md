# API de téléconsultation — Projet Final

API REST Flask pour la prise de rendez-vous médicaux : médecins, patients, créneaux de
disponibilité et rendez-vous (Sujet D de l'énoncé).

## Stack

Flask · SQLAlchemy + Alembic (Flask-Migrate) · Marshmallow · Flask-JWT-Extended ·
Flask-Limiter · Flasgger (OpenAPI) · pytest · Docker / Gunicorn

## Architecture

```
app/
  models/       # User, Doctor, Patient, Slot, Appointment (SQLAlchemy)
  schemas/      # Validation & sérialisation (Marshmallow)
  services/     # Logique métier (règles, pas dans les routes)
  routes/       # Blueprints /api/v1/*
  errors.py     # Exceptions métier -> gestionnaire global JSON
  extensions.py # Instances centralisées (db, jwt, ma, cors, limiter)
  __init__.py   # Fabrique d'application (create_app)
```

## Installation

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
flask db upgrade
```

## Lancement (développement)

```bash
export FLASK_APP=run.py
flask run
```

- API : http://localhost:5000/api/v1
- Swagger UI (dev uniquement) : http://localhost:5000/docs/
- Healthcheck : http://localhost:5000/health

## Tests

```bash
pytest --cov=app --cov-report=term-missing
```

19 tests (cas nominaux + cas d'erreur), couverture ≥ 70%.

## Déploiement (Docker)

```bash
docker compose up --build
```

Démarre l'API (Gunicorn) + une base PostgreSQL. Les migrations sont appliquées
automatiquement au démarrage du conteneur `api`.

## Rôles et permissions

| Rôle | Peut |
|---|---|
| `doctor` | créer/supprimer ses créneaux, voir ses rendez-vous avec infos patient |
| `patient` | réserver/annuler un rendez-vous, voir ses propres rendez-vous uniquement |

## Règles métier principales

- un créneau déjà réservé renvoie `409` s'il est réservé une seconde fois
- annulation impossible à moins de 24h du rendez-vous (`409`)
- un patient ne voit que ses propres rendez-vous ; un médecin voit tous les siens
- un créneau doit durer entre 15 et 120 minutes, avec `start_time < end_time`

## Parcours de démonstration (curl)

```bash
# Inscription médecin
curl -X POST localhost:5000/api/v1/auth/register -H "Content-Type: application/json" \
  -d '{"email":"doc@ex.com","password":"password123","role":"doctor","name":"Dr Ndiaye","specialty":"Cardiologie"}'

# Connexion médecin
curl -X POST localhost:5000/api/v1/auth/login -H "Content-Type: application/json" \
  -d '{"email":"doc@ex.com","password":"password123"}'
# -> copier access_token dans $DOC_TOKEN

# Créer un créneau
curl -X POST localhost:5000/api/v1/slots -H "Authorization: Bearer $DOC_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"start_time":"2026-09-01T10:00:00","end_time":"2026-09-01T10:30:00"}'

# Inscription + connexion patient, puis réservation du créneau id=1
curl -X POST localhost:5000/api/v1/appointments -H "Authorization: Bearer $PATIENT_TOKEN" \
  -H "Content-Type: application/json" -d '{"slot_id":1,"reason":"Consultation"}'

# Cas d'erreur : re-réserver le même créneau -> 409
```

## Réponses aux questions de réflexion

Voir `REFLEXION.md`.
