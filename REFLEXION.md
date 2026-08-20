# Réponses aux questions de réflexion

## Question 1 — Choix du sujet

J'ai retenu le **Sujet D — API de téléconsultation**. Les règles métier les plus
intéressantes à modéliser sont la **non double réservation d'un créneau** (contrainte
d'unicité + code 409, proche d'un vrai problème de concurrence), la **fenêtre
d'annulation de 24h** qui introduit une logique temporelle sur des données existantes, et
la **visibilité asymétrique** des rendez-vous (le patient ne voit que les siens, le
médecin voit tous les siens avec les infos patient), qui oblige à construire un vrai
contrôle d'accès basé sur le rôle et la propriété de la ressource, pas seulement sur
l'authentification.

## Question 2 — Tableau des ressources

| Ressource | Collection | Élément | Méthodes | Succès |
|---|---|---|---|---|
| Auth | `/api/v1/auth/register` | — | POST | 201 |
| Auth | `/api/v1/auth/login` | — | POST | 200 |
| Auth | `/api/v1/auth/refresh` | — | POST | 200 |
| Auth | `/api/v1/auth/me` | — | GET | 200 |
| Doctor | `/api/v1/doctors` | — | GET | 200 |
| Slot | `/api/v1/slots` | `/api/v1/slots/{id}` | GET, POST / GET, DELETE | 200/201 |
| Appointment | `/api/v1/appointments` | `/api/v1/appointments/{id}/cancel` | GET, POST / PATCH | 200/201 |

Écarts au CRUD standard, justifiés :
- Pas de `PUT`/`PATCH` générique sur `appointments` : seule l'action métier « annuler »
  est autorisée (`PATCH .../cancel`), pour éviter qu'un client modifie librement le
  statut ou le patient d'un rendez-vous existant.
- Pas de `DELETE` sur `appointments` : un rendez-vous annulé garde une trace (statut
  `cancelled`), utile pour l'historique patient — la suppression physique n'a pas de
  sens métier ici.
- `doctor_id` n'est jamais un champ d'entrée sur `POST /slots` : il est déduit du token
  JWT, pour empêcher un médecin de créer un créneau au nom d'un autre.

## Question 3 — Codes d'erreur les plus fréquents

| Code | Situation métier |
|---|---|
| `401` | Accès à `/me`, `/appointments`, etc. sans jeton ou avec un jeton expiré |
| `403` | Un patient tente de créer un créneau (`POST /slots`), ou d'accéder au rendez-vous d'un autre patient |
| `409` | Réservation d'un créneau déjà pris, ou annulation à moins de 24h du rendez-vous |
| `422` | Créneau avec `start_time >= end_time`, ou durée hors de la plage 15–120 min |
| `404` | Rendez-vous ou créneau inexistant |

## Question 4 — Schémas JSON

**Réponse d'erreur unique (toute l'API) :**
```json
{
  "error": {
    "message": "ce créneau n'est plus disponible",
    "status": 409
  }
}
```
Avec, pour les erreurs de validation (422), un champ `details` supplémentaire contenant
le détail champ par champ retourné par Marshmallow.

**Réponse de collection paginée :**
```json
{
  "data": [ { "id": 1, "start_time": "...", "...": "..." } ],
  "meta": {
    "page": 1,
    "per_page": 20,
    "total": 42,
    "pages": 3
  }
}
```

## Question 5 — Modèle de données et stratégie de chargement

Entités et cardinalités :
- `User (1) — (1) Doctor` et `User (1) — (1) Patient` : un compte a exactement un profil,
  selon son rôle (`role` détermine lequel des deux existe).
- `Doctor (1) — (N) Slot` : un médecin propose plusieurs créneaux.
- `Slot (1) — (0..1) Appointment` : un créneau porte au plus un rendez-vous (contrainte
  `unique` sur `slot_id` côté `Appointment`).
- `Patient (1) — (N) Appointment` : un patient a plusieurs rendez-vous.

Stratégie de chargement :
- `Doctor.slots` et `Patient.appointments` sont en **lazy="select"** (chargement à la
  demande) : ce sont des collections potentiellement longues (historique complet),
  rarement nécessaires à chaque lecture du profil — on évite de les charger « pour
  rien » sur `GET /doctors` par exemple.
- `Slot.appointment` est en **lazy="joined"** (eager) : quand on affiche un créneau, on
  a presque toujours besoin de savoir immédiatement s'il est déjà associé à un
  rendez-vous (`is_available` seul ne suffit pas pour l'affichage détaillé côté médecin),
  et la relation est 0..1 donc le coût du JOIN reste négligeable.
