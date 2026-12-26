# Backend — exercise library + (later) workouts, sessions, and an admin UI.

Python + FastAPI + SQLite. The frontend stays untouched for now; this is the
foundation the app will gradually move onto.

## Setup

    cd backend
    pip3 install -r requirements.txt
    python3 -m app.seed          # creates data/app.db, imports existing exercises

## Run

    uvicorn app.main:app --reload --port 8001

This serves BOTH the API and the frontend (from the repo root) on one port —
open http://localhost:8001 for the app itself.

- API docs (interactive): http://localhost:8001/docs
- List exercises:           http://localhost:8001/api/exercises
- Search:                   /api/exercises?q=squat&kind=strength

## API

    GET    /api/exercises            list (filters: ?kind=, ?q=)
    POST   /api/exercises            create  { id, name, kind, ... }
    GET    /api/exercises/{id}       one exercise
    PATCH  /api/exercises/{id}       partial update
    DELETE /api/exercises/{id}       remove

    GET    /api/workouts             list plans (id + name)
    POST   /api/workouts             create plan  { id, name, items: [...] }
    GET    /api/workouts/{id}        resolved plan (sections -> exercises + targets)
    DELETE /api/workouts/{id}        remove plan

A plan item is `{ exercise_id, section, position, target }` — the exercise
info is joined in from the library at read time, the `target` (prescription)
lives on the plan.

## Model notes

- `id` is a slug (`leg_press`) matching the frontend's exercise ids, so the
  frontend can migrate later without a translation layer.
- Prescriptions (sets/reps/duration) live on workout items, not exercises —
  the library only owns canonical exercise info.
- `equipment`, `muscle_groups`, `video_url`, `notes` are nullable enrichment
  fields — the "expanded information" the library exists for.
- `GET /api/workouts/{id}` returns a resolved plan which the frontend adapts
  into the shape `src/workouts/*.js` used. The frontend loads plans from the
  API at boot and falls back to the bundled files if the API is unreachable.
- Workout ids in the seed are `A`/`B` to match the `template_id` of sessions
  already saved in users' localStorage.
