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

    item_columns = [c["name"] for c in inspect(engine).get_columns("workout_items")]
    if "superset" not in item_columns:
        with engine.begin() as conn:
            conn.execute(text("ALTER TABLE workout_items ADD COLUMN superset VARCHAR(64)"))


def get_db():
    """FastAPI dependency: one session per request."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
