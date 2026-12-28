# The API. Run with:  uvicorn app.main:app --reload   (from backend/)
# Also serves the frontend static files, so one process = the whole app.

import json
import os
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import List, Optional

from fastapi import Depends, FastAPI, HTTPException, Query
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy import select
from sqlalchemy.orm import Session

from .db import get_db, init_db
from .models import Exercise, Person, SessionEntry, Workout, WorkoutItem
from .schemas import (
    ExerciseCreate,
    ExerciseOut,
    ExercisePatch,
    HistoryRowIn,
    HistoryRowOut,
    PlanBlock,
    PlanExercise,
    PlanOut,
    PlanSection,
    WorkoutCreate,
    WorkoutSummary,
)

# Repo root = the frontend's static files. Served by the mount at the bottom.
FRONTEND_ROOT = os.path.join(os.path.dirname(__file__), "..", "..")

# Set per deployment (e.g. PERSON=marv) so each person's app only lists
# their own plans. Unset = show everything (local dev).
PERSON = os.environ.get("PERSON")


@asynccontextmanager
async def lifespan(_app):
    init_db()
    cleanup_empty_history_rows()
    yield


def cleanup_empty_history_rows():
    """Purge all-null junk rows (from before the has-data rule existed).
    Runs at boot; cheap at this scale."""
    from .db import SessionLocal

    db = SessionLocal()
    try:
        for row in db.scalars(select(SessionEntry)).all():
            if not _has_data(row.payload):
                db.delete(row)
        db.commit()
    finally:
        db.close()


app = FastAPI(title="Workout App", lifespan=lifespan)


@app.get("/api/health")
def health():
    return {"ok": True}


@app.get("/api/exercises", response_model=List[ExerciseOut])
def list_exercises(
    kind: Optional[str] = Query(default=None, pattern="^(cardio|strength)$"),
    q: Optional[str] = Query(default=None, description="Case-insensitive name search"),
    db: Session = Depends(get_db),
):
    stmt = select(Exercise).order_by(Exercise.name)
    if kind:
        stmt = stmt.where(Exercise.kind == kind)
    if q:
        stmt = stmt.where(Exercise.name.ilike(f"%{q}%"))
    return db.scalars(stmt).all()


@app.get("/api/exercises/{exercise_id}", response_model=ExerciseOut)
def get_exercise(exercise_id: str, db: Session = Depends(get_db)):
    exercise = db.get(Exercise, exercise_id)
    if not exercise:
        raise HTTPException(404, "Exercise not found")
    return exercise


@app.post("/api/exercises", response_model=ExerciseOut, status_code=201)
def create_exercise(body: ExerciseCreate, db: Session = Depends(get_db)):
    if db.get(Exercise, body.id):
        raise HTTPException(409, f"Exercise '{body.id}' already exists")
    exercise = Exercise(**body.model_dump())
    db.add(exercise)
    db.commit()
    return exercise


@app.patch("/api/exercises/{exercise_id}", response_model=ExerciseOut)
def update_exercise(exercise_id: str, body: ExercisePatch, db: Session = Depends(get_db)):
    exercise = db.get(Exercise, exercise_id)
    if not exercise:
        raise HTTPException(404, "Exercise not found")
    for field, value in body.model_dump(exclude_unset=True).items():
        setattr(exercise, field, value)
    db.commit()
    return exercise


@app.delete("/api/exercises/{exercise_id}", status_code=204)
def delete_exercise(exercise_id: str, db: Session = Depends(get_db)):
    exercise = db.get(Exercise, exercise_id)
    if not exercise:
        raise HTTPException(404, "Exercise not found")
    db.delete(exercise)
    db.commit()


# --- workouts ---


def resolve_plan(workout):
    """Workout + items -> the frontend's plan shape: sections of blocks.
    Consecutive items sharing a superset id become one superset block."""
    sections = []
    by_name = {}
    for item in workout.items:
        section = by_name.get(item.section)
        if section is None:
            section = {"name": item.section, "blocks": []}
            by_name[item.section] = section
            sections.append(section)

        plan_ex = PlanExercise(
            id=item.exercise.id,
            name=item.exercise.name,
            kind=item.exercise.kind,
            instructions=item.exercise.instructions,
            unilateral=item.exercise.unilateral,
            target=item.target,
        )

        blocks = section["blocks"]
        if item.superset:
            last = blocks[-1] if blocks else None
            if last and last["type"] == "superset" and last["superset"] == item.superset:
                last["exercises"].append(plan_ex)
            else:
                blocks.append({"type": "superset", "superset": item.superset, "exercises": [plan_ex]})
        else:
            blocks.append({"type": "exercise", "exercises": [plan_ex]})

    out_sections = []
    for s in sections:
        blocks = []
        for b in s["blocks"]:
            rounds = None
            if b["type"] == "superset":
                rounds = max((e.target.get("sets") or 1) for e in b["exercises"])
            blocks.append(PlanBlock(type=b["type"], rounds=rounds, exercises=b["exercises"]))
        out_sections.append(PlanSection(name=s["name"], blocks=blocks))
    return PlanOut(id=workout.id, name=workout.name, sections=out_sections)


def app_name(person_row=None):
    """Display name for this deployment. APP_NAME env wins, then the
    person's profile, then a derived/default name."""
    override = os.environ.get("APP_NAME")
    if override:
        return override
    if person_row and person_row.display_name:
        return person_row.display_name
    return f"{PERSON.capitalize()}'s Workout" if PERSON else "Workout"


DEFAULT_PHRASES = [{"phrase": "Let's Gooo", "weight": 1}]


@app.get("/api/config")
def config(db: Session = Depends(get_db)):
    person_row = db.get(Person, PERSON) if PERSON else None
    phrases = (person_row.travis_phrases if person_row else None) or DEFAULT_PHRASES
    return {
        "name": app_name(person_row),
        "person": PERSON,
        "phrases": [p["phrase"] for p in phrases],
        "phrase_weights": [p.get("weight", 1) for p in phrases],
    }


@app.get("/manifest.webmanifest")
def manifest(db: Session = Depends(get_db)):
    """PWA manifest with the per-deployment name patched in."""
    person_row = db.get(Person, PERSON) if PERSON else None
    raw = Path(FRONTEND_ROOT, "manifest.webmanifest").read_text()
    data = json.loads(raw)
    data["name"] = app_name(person_row)
    data["short_name"] = app_name(person_row)
    return JSONResponse(data)


@app.get("/api/workouts", response_model=List[WorkoutSummary])
def list_workouts(db: Session = Depends(get_db)):
    stmt = select(Workout).order_by(Workout.name)
    if PERSON:
        stmt = stmt.where(Workout.person == PERSON)
    return db.scalars(stmt).all()


@app.get("/api/workouts/{workout_id}", response_model=PlanOut)
def get_workout(workout_id: str, db: Session = Depends(get_db)):
    workout = db.get(Workout, workout_id)
    if not workout:
        raise HTTPException(404, "Workout not found")
    return resolve_plan(workout)


@app.post("/api/workouts", response_model=PlanOut, status_code=201)
def create_workout(body: WorkoutCreate, db: Session = Depends(get_db)):
    if db.get(Workout, body.id):
        raise HTTPException(409, f"Workout '{body.id}' already exists")
    missing = [
        item.exercise_id for item in body.items if not db.get(Exercise, item.exercise_id)
    ]
    if missing:
        raise HTTPException(422, f"Unknown exercises: {sorted(set(missing))}")
    workout = Workout(
        id=body.id,
        name=body.name,
        items=[WorkoutItem(**item.model_dump()) for item in body.items],
    )
    db.add(workout)
    db.commit()
    return resolve_plan(workout)


@app.delete("/api/workouts/{workout_id}", status_code=204)
def delete_workout(workout_id: str, db: Session = Depends(get_db)):
    workout = db.get(Workout, workout_id)
    if not workout:
        raise HTTPException(404, "Workout not found")
    db.delete(workout)
    db.commit()


# --- history ---
# Runtime user data. Scoped to this deployment's PERSON. The seed never
# touches these rows.


def _has_data(payload: dict) -> bool:
    """A row only counts if it holds at least one real value (superset Done
    marks the whole group done, including untouched all-null entries)."""
    if not isinstance(payload, dict):
        return False
    if "sets" in payload:
        return any(
            s.get("reps") is not None or s.get("seconds") is not None or s.get("weight") is not None
            for s in payload.get("sets") or []
        )
    return any(payload.get(k) is not None for k in ("duration_min", "incline", "pace"))


@app.post("/api/history/rows", status_code=201)
def append_history_rows(rows: List[HistoryRowIn], db: Session = Depends(get_db)):
    """Append finished-exercise rows. Idempotent: same (session, exercise)
    re-posted just overwrites — safe for offline-queue retries.
    Empty payloads (all-null) are accepted but never stored."""
    person = PERSON or ""
    stored = 0
    for row in rows:
        if not _has_data(row.payload):
            continue
        existing = db.get(SessionEntry, (person, row.session_id, row.exercise_id))
        if existing:
            existing.date = row.date
            existing.template_id = row.template_id
            existing.payload = row.payload
        else:
            db.add(SessionEntry(person=person, **row.model_dump()))
        stored += 1
    db.commit()
    return {"ok": True, "count": stored}


@app.get("/api/history/rows", response_model=List[HistoryRowOut])
def get_history_rows(
    exercise_id: Optional[str] = None,
    session_id: Optional[str] = None,
    since: Optional[str] = Query(default=None, description="ISO date lower bound"),
    db: Session = Depends(get_db),
):
    stmt = (
        select(SessionEntry)
        .where(SessionEntry.person == (PERSON or ""))
        .order_by(SessionEntry.date.desc())
    )
    if exercise_id:
        stmt = stmt.where(SessionEntry.exercise_id == exercise_id)
    if session_id:
        stmt = stmt.where(SessionEntry.session_id == session_id)
    if since:
        stmt = stmt.where(SessionEntry.date >= since)
    return [r for r in db.scalars(stmt).all() if _has_data(r.payload)]


@app.get("/api/history/export")
def export_history(db: Session = Depends(get_db), key: Optional[str] = None):
    """One-click backup: this person's entire history as a JSON download.
    Protected by the EXPORT_KEY env var (pass ?key=...); unset = open (dev)."""
    expected = os.environ.get("EXPORT_KEY")
    if expected and key != expected:
        raise HTTPException(403, "Invalid or missing export key")
    rows = db.scalars(
        select(SessionEntry).where(SessionEntry.person == (PERSON or ""))
    ).all()
    payload = {
        "person": PERSON,
        "exported_at": datetime.now(timezone.utc).isoformat(),
        "rows": [
            {
                "session_id": r.session_id,
                "exercise_id": r.exercise_id,
                "date": r.date,
                "template_id": r.template_id,
                "payload": r.payload,
            }
            for r in rows
            if _has_data(r.payload)
        ],
    }
    return JSONResponse(
        payload,
        headers={
            "Content-Disposition": f'attachment; filename="history-{PERSON or "dev"}.json"'
        },
    )


# --- frontend ---
# Serve the app shell from the repo root, same origin as the API (no CORS).
# Guard: never expose the backend/ directory itself.


@app.middleware("http")
async def block_backend_paths(request, call_next):
    if request.url.path.startswith(("/backend", "/.git")):
        return JSONResponse({"detail": "Not Found"}, status_code=404)
    return await call_next(request)


app.mount("/", StaticFiles(directory=FRONTEND_ROOT, html=True), name="frontend")
