# The library + workout plans. A workout is a list of items: each item
# references an exercise and adds the prescription (target) + placement.

from typing import List, Optional

from sqlalchemy import JSON, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .db import Base


# TODO: exercise "variants" (e.g. single-leg vs bilateral leg extension,
# overhand vs underhand pulldown) are currently separate rows with no link
# between them. Revisit if the library grows much: consider a `family` field
# or a parent_exercise_id so related variants can be grouped (mainly useful
# for the substitution feature's suggestions).


class Exercise(Base):
    __tablename__ = "exercises"

    # Slug id ("leg_press") — stable, human-readable, matches frontend ids.
    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    name: Mapped[str] = mapped_column(String(200))
    kind: Mapped[str] = mapped_column(String(16))  # "cardio" | "strength"
    instructions: Mapped[str] = mapped_column(Text, default="")
    unilateral: Mapped[bool] = mapped_column(default=False)

    # Room to grow — optional enrichment, all nullable.
    equipment: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    muscle_groups: Mapped[Optional[List[str]]] = mapped_column(JSON, nullable=True)
    sub_group: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    video_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)


class Person(Base):
    """A user's profile: display name, Travis catchphrases, and (via
    Workout.person) their plans. Future per-user metadata lands here."""

    __tablename__ = "people"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)  # "sandi"
    display_name: Mapped[str] = mapped_column(String(200))        # "Sandi's Workout"
    # [{"phrase": "...", "weight": 80}, ...] — weights are relative, not %.
    travis_phrases: Mapped[list] = mapped_column(JSON, default=list)


def payload_has_data(payload) -> bool:
    """A history payload only counts if it holds at least one real value
    (superset Done marks the whole group done, including untouched,
    all-null entries — those are not history)."""
    if not isinstance(payload, dict):
        return False
    if "sets" in payload:
        return any(
            s.get("reps") is not None or s.get("seconds") is not None or s.get("weight") is not None
            for s in payload.get("sets") or []
        )
    return any(payload.get(k) is not None for k in ("duration_min", "incline", "pace"))


class SessionEntry(Base):
    """One finished exercise in one finished session — a history row.
    A row's existence means 'done'; there are no done flags.
    Runtime user data: written by the app, NEVER touched by the seed."""

    __tablename__ = "session_entries"

    person: Mapped[str] = mapped_column(String(64), primary_key=True)
    session_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    exercise_id: Mapped[str] = mapped_column(String(64), primary_key=True)

    date: Mapped[str] = mapped_column(String(40))        # ISO, denormalized
    template_id: Mapped[str] = mapped_column(String(64))  # plan, denormalized
    payload: Mapped[dict] = mapped_column(JSON, default=dict)  # {"sets":[...]} or {"duration_min":...}
    # Per-session substitution: this row's exercise stood in for the plan's
    # original exercise (today only — the plan template is never touched).
    substituted_for: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)


class Workout(Base):
    __tablename__ = "workouts"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)  # slug, e.g. "sandi-a"
    name: Mapped[str] = mapped_column(String(200))
    person: Mapped[str] = mapped_column(String(64), ForeignKey("people.id"), default="")

    items: Mapped[List["WorkoutItem"]] = relationship(
        "WorkoutItem",
        back_populates="workout",
        cascade="all, delete-orphan",
        order_by="WorkoutItem.position",
    )


class WorkoutItem(Base):
    """One line in a plan: an exercise + its prescription + where it sits."""

    __tablename__ = "workout_items"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    workout_id: Mapped[str] = mapped_column(ForeignKey("workouts.id"))
    exercise_id: Mapped[str] = mapped_column(ForeignKey("exercises.id"))

    section: Mapped[str] = mapped_column(String(100))  # "Core", "Weights", ...
    position: Mapped[int] = mapped_column(Integer)     # order within the workout

    # Items sharing a superset id (e.g. "core") form a round-robin group:
    # set 1 of each, then set 2 of each, ... NULL = standalone exercise.
    superset: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)

    # The prescription, e.g. {"sets": 3, "reps": 10} or {"duration_min": 10}.
    target: Mapped[dict] = mapped_column(JSON, default=dict)

    workout: Mapped[Workout] = relationship(back_populates="items")
    exercise: Mapped[Exercise] = relationship()
