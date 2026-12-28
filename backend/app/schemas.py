# API request/response shapes. Validation lives here, not in the routes.

from typing import Any, Dict, List, Optional

from pydantic import BaseModel, ConfigDict, Field


class ExerciseIn(BaseModel):
    name: str = Field(min_length=1)
    kind: str = Field(pattern="^(cardio|strength|mobility)$")
    instructions: str = ""
    unilateral: bool = False
    equipment: Optional[str] = None
    muscle_groups: Optional[List[str]] = None
    sub_group: Optional[str] = None
    video_url: Optional[str] = None
    notes: Optional[str] = None


class ExerciseCreate(ExerciseIn):
    id: str = Field(min_length=1, pattern="^[a-z0-9_]+$")  # slug


class ExercisePatch(BaseModel):
    # All optional — only provided fields are updated.
    name: Optional[str] = Field(default=None, min_length=1)
    kind: Optional[str] = Field(default=None, pattern="^(cardio|strength|mobility)$")
    instructions: Optional[str] = None
    unilateral: Optional[bool] = None
    equipment: Optional[str] = None
    muscle_groups: Optional[List[str]] = None
    sub_group: Optional[str] = None
    video_url: Optional[str] = None
    notes: Optional[str] = None


class ExerciseOut(ExerciseIn):
    model_config = ConfigDict(from_attributes=True)

    id: str


# --- workouts ---


class WorkoutItemIn(BaseModel):
    exercise_id: str
    section: str = Field(min_length=1)
    position: int = Field(ge=0)
    # e.g. {"sets": 3, "reps": 10} or {"duration_min": 10}
    target: Dict[str, Any] = {}


class WorkoutCreate(BaseModel):
    id: str = Field(min_length=1, pattern="^[a-z0-9_-]+$")  # slug
    name: str = Field(min_length=1)
    items: List[WorkoutItemIn] = []


class WorkoutSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str


# --- history rows ---


class HistoryRowIn(BaseModel):
    session_id: str = Field(min_length=1)
    exercise_id: str = Field(min_length=1)
    date: str = Field(min_length=1)
    template_id: str = Field(min_length=1)
    payload: Dict[str, Any] = {}
    # Set when this exercise was a per-session substitute for the plan's
    # original exercise. NULL for normal rows.
    substituted_for: Optional[str] = None


class HistoryRowOut(HistoryRowIn):
    model_config = ConfigDict(from_attributes=True)


# --- resolved plan (what the frontend renders) ---


class PlanExercise(BaseModel):
    """An exercise with its library info + this plan's prescription."""

    id: str
    name: str
    kind: str
    instructions: str
    unilateral: bool
    target: Dict[str, Any]


class PlanBlock(BaseModel):
    """A section is a list of blocks: a standalone exercise, or a superset
    (round-robin group). 'rounds' is set for supersets (max of the group's
    set targets)."""

    type: str  # "exercise" | "superset"
    rounds: Optional[int] = None
    exercises: List[PlanExercise]


class PlanSection(BaseModel):
    name: str
    blocks: List[PlanBlock]


class PlanOut(BaseModel):
    """Matches the shape src/workouts/*.js uses today."""

    id: str
    name: str
    sections: List[PlanSection]
