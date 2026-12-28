# Workout App

Simple, mobile-first workout trackers — one shared codebase, one deployment
per person. Plain HTML/CSS/JS frontend (no build step), FastAPI + SQLite
backend serving the exercise library, workout plans, and per-person profiles.
Logged sessions are saved in the browser's `localStorage`.

## Run locally

The backend serves both the app and the API on one port:

    cd backend
    python3 -m app.seed   # first run only (or after deleting data/app.db)
    uvicorn app.main:app --port 8001

Then open <http://localhost:8001>.

## Structure

- `index.html` — app shell
- `styles.css` — mobile-first, large-touch styles
- `backend/` — FastAPI + SQLite: exercise library + workout plans, served as
  JSON; also serves the frontend static files (see `backend/README.md`)
- `src/workouts/index.js` — fetches plans from the API and adapts them
- `src/storage.js` — the only code that touches `localStorage`
- `src/repo.js` — queries over saved sessions (the seam for a future API)
- `src/ui/` — screens + tiny DOM helpers

## Stored data

Sessions live under the `sandi-workout` `localStorage` key:

    { schema_version, settings, sessions: [...] }

Each session:

    { id, date, template_id, entries: { <exercise_id>: <entry> }, done? }

An entry holds **actual input plus a completion flag**:

- cardio:    `{ duration_min, incline, pace, done? }`
- strength:  `{ sets: [ { reps?, seconds?, weight? } ], done? }`

`done` is set by the exercise screen's **Done** button and drives the ✓ /
strikethrough on the workout screen. It is never copied when prefilling.

Prescriptions (`target`) live on workout items in the backend and are
display-only.

## Icons & offline (PWA)

The manifest, home-screen icons, and service worker make this installable and
usable offline.

- Regenerate icons after changing the design: `npm run icons`
  (dependency-free, writes to `icons/`).
- `sw.js` precaches the whole app shell; bump `CACHE_VERSION` at the top of
  `sw.js` whenever the cached files change so devices pick up the update.
- Offline/install only work over **HTTPS** (localhost is exempt), so it kicks
  in once deployed.

## Deploy (Railway)

Railway detects Python via the root `requirements.txt` and starts the app via
the `Procfile`: it seeds the DB (idempotent) and runs uvicorn, which serves
the frontend AND `/api/*` from one service.

1. Push this repo to GitHub.
2. Railway → **New Project → Deploy from GitHub repo** → pick this repo.
3. Add a **volume** mounted at `/app/backend/data` so the SQLite DB survives
   redeploys (without it, data resets on every deploy).
4. Set env vars: `PERSON` (e.g. `sandi`) so the app shows that person's
   plans, name, and Travis phrases. Optional: `APP_NAME` display override.
4. **Settings → Networking → Generate Domain**. HTTPS is automatic.
5. Open the URL on the phone → *Add to Home Screen* / *Install app*.

Notes:

- Data is per-device `localStorage` for workout *sessions* (migrating sessions
  to the backend is a future step); workout *plans* come from the backend.
