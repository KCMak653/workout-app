# Backend — exercise library, workout plans, and per-person profiles.

Python + FastAPI + SQLite. One deployment per person (`PERSON` env var),
each with its own SQLite file on a volume. Plans and profiles are hardcoded
in `app/seed.py` and upserted on every deploy — edit seed, push, done.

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
    GET    /api/workouts/{id}        resolved plan (sections -> blocks)
    DELETE /api/workouts/{id}        remove plan

    POST   /api/history/rows         append history rows (idempotent upsert)
    GET    /api/history/rows         query (?exercise_id=, ?session_id=, ?since=)
    GET    /api/history/export       full history as a JSON download (backup)

A plan item is `{ exercise_id, section, position, target }` — the exercise
info is joined in from the library at read time, the `target` (prescription)
lives on the plan.

## Model notes

- A `people` table holds each person's profile: `display_name`,
  `travis_phrases` (weighted catchphrases), and future per-user metadata.
  Plans link to it via `workouts.person`. Seed it in `app/seed.py` (PEOPLE).
- Set the `PERSON` env var per deployment (e.g. `PERSON=marv`) so each
  person's app only lists their own plans and uses their profile. Unset =
  list all (local dev). `APP_NAME` env can still override the display name.

- `id` is a slug (`leg_press`) matching the frontend's exercise ids, so the
  frontend can migrate later without a translation layer.
- Prescriptions (sets/reps/duration) live on workout items, not exercises —
  the library only owns canonical exercise info.
- `equipment`, `muscle_groups`, `video_url`, `notes` are nullable enrichment
  fields — the "expanded information" the library exists for.
- `GET /api/workouts/{id}` returns a resolved plan which the frontend adapts
  into its in-memory shape. The frontend loads plans from the API at boot.
- Workout ids in the seed are `A`/`B` to match the `template_id` of sessions
  already saved in users' localStorage.

## History (runtime user data)

`session_entries` rows are written by the app at runtime and are NEVER
touched by the seed. Scoped to the deployment's `PERSON`.

Sync model (frontend `src/api-store.js`): localStorage is the fast,
offline-proof path — rows append locally with `synced: false` and upload
when possible; boot syncs pending rows up and remote rows down. The phone
works fully offline; the server is the source of truth once reachable.

**Backups:** `GET /api/history/export?key=<EXPORT_KEY>` downloads the
person's entire history as JSON. Protected by the `EXPORT_KEY` env var
(unset = open, for local dev). The SQLite volume holds the only server
copy — export occasionally.
