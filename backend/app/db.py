# Engine + session setup. SQLite file lives in backend/data/ (gitignored).
# Swap DATABASE_URL for postgres later and nothing else changes.

import os

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

DATABASE_URL = os.environ.get(
    "DATABASE_URL",
    "sqlite:///" + os.path.join(os.path.dirname(__file__), "..", "data", "app.db"),
)

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {},
)

SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


def init_db():
    os.makedirs(os.path.dirname(engine.url.database), exist_ok=True)
    # Import models so they register on Base.metadata before create_all.
    from . import models  # noqa: F401

    Base.metadata.create_all(engine)
    run_migrations()


def run_migrations():
    """Tiny hand-rolled migrations for columns added after first deploy.
    create_all only creates missing tables, it never alters existing ones."""
    from sqlalchemy import inspect, text

    columns = [c["name"] for c in inspect(engine).get_columns("workouts")]
    if "person" not in columns:
        with engine.begin() as conn:
            conn.execute(
                text("ALTER TABLE workouts ADD COLUMN person VARCHAR(64) DEFAULT '' NOT NULL")
            )
            # Only Sandi's deployment predates this column, so her plans backfill.
            conn.execute(text("UPDATE workouts SET person = 'sandi' WHERE person = ''"))

    entry_columns = [c["name"] for c in inspect(engine).get_columns("session_entries")]
    if "substituted_for" not in entry_columns:
        with engine.begin() as conn:
            conn.execute(
                text("ALTER TABLE session_entries ADD COLUMN substituted_for VARCHAR(64)")
            )

    item_columns = [c["name"] for c in inspect(engine).get_columns("workout_items")]
    if "superset" not in item_columns:
        with engine.begin() as conn:
            conn.execute(text("ALTER TABLE workout_items ADD COLUMN superset VARCHAR(64)"))

    exercise_columns = [c["name"] for c in inspect(engine).get_columns("exercises")]
    if "sub_group" not in exercise_columns:
        with engine.begin() as conn:
            conn.execute(text("ALTER TABLE exercises ADD COLUMN sub_group VARCHAR(64)"))

    # One-time data migrations: recorded in schema_migrations, never re-run.
    from sqlalchemy import text as _text

    with engine.begin() as conn:
        conn.execute(_text("CREATE TABLE IF NOT EXISTS schema_migrations (name TEXT PRIMARY KEY)"))
    _run_once("purge_empty_session_entries", _purge_empty_session_entries)
    _run_once("remove_hip_thrust_exercise", _remove_hip_thrust_exercise)
    _run_once("remove_cable_row_wide_grip_exercise", _remove_cable_row_wide_grip_exercise)


def _run_once(name, fn):
    from sqlalchemy import text

    db = SessionLocal()
    try:
        already = db.execute(
            text("SELECT 1 FROM schema_migrations WHERE name = :n"), {"n": name}
        ).first()
        if already:
            return
        fn(db)
        db.execute(text("INSERT INTO schema_migrations (name) VALUES (:n)"), {"n": name})
        db.commit()
    finally:
        db.close()


def _purge_empty_session_entries(db):
    """One-off: drop all-null junk rows saved before the has-data rule."""
    from sqlalchemy import select

    from .models import SessionEntry, payload_has_data

    for row in db.scalars(select(SessionEntry)).all():
        if not payload_has_data(row.payload):
            db.delete(row)


def _remove_hip_thrust_exercise(db):
    """One-off: drop the unused single-leg hip thrust variant.
    session_entries rows that reference it keep working (name falls back
    to the raw id in history views)."""
    from .models import Exercise

    ex = db.get(Exercise, "hip_thrust")
    if ex is not None:
        db.delete(ex)


def _remove_cable_row_wide_grip_exercise(db):
    """One-off: drop the removed wide-grip-one-arm cable row."""
    from .models import Exercise

    ex = db.get(Exercise, "cable_row_wide_grip")
    if ex is not None:
        db.delete(ex)


def get_db():
    """FastAPI dependency: one session per request."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
