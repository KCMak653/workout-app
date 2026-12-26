# Seeds the exercise library from the workout app's existing plan files.
# The two plans shared 3 exercises — this is where the dedup happens.
# Run from backend/:  python3 -m app.seed

from .db import SessionLocal, init_db
from .models import Exercise, Workout, WorkoutItem

EXERCISES = [
    # --- cardio ---
    dict(
        id="treadmill_warmup",
        kind="cardio",
        name="Treadmill (Warm-up)",
        instructions="Start slow, then build to a brisk walk or light jog.",
        equipment="Treadmill",
    ),
    dict(
        id="treadmill_cooldown",
        kind="cardio",
        name="Treadmill (Cool-down)",
        instructions="Slow to an easy walk and let your breathing settle.",
        equipment="Treadmill",
    ),
    # --- core ---
    dict(
        id="wall_sit",
        kind="strength",
        name="Wall Sit",
        instructions="Back flat against a wall, slide down until your knees are bent as if sitting. Hold.",
        muscle_groups=["quads", "glutes"],
    ),
    dict(
        id="bird_dog",
        kind="strength",
        name="Bird Dog",
        instructions="On hands and knees, extend one arm and the opposite leg, hold briefly, then switch sides.",
        unilateral=True,
        muscle_groups=["core", "back"],
    ),
    dict(
        id="side_plank",
        kind="strength",
        name="Side Plank",
        instructions="Lie on your side with your knees bent and resting on the floor. Prop up on your forearm, lift your hips, and hold.",
        unilateral=True,
        muscle_groups=["core", "obliques"],
    ),
    dict(
        id="glute_bridge",
        kind="strength",
        name="Glute Bridges",
        instructions="Lie on your back with knees bent and feet flat. Squeeze your glutes to lift your hips, then lower slowly.",
        muscle_groups=["glutes", "hamstrings"],
    ),
    dict(
        id="squats",
        kind="strength",
        name="Squats",
        instructions="Feet shoulder-width apart. Sit back and down, keep your chest up, then stand.",
        muscle_groups=["quads", "glutes"],
    ),
    # --- weights ---
    dict(
        id="hip_abduction",
        kind="strength",
        name="Hip Abduction",
        instructions="Seated on the machine, push your knees outward against the pads, then return slowly.",
        equipment="Abduction machine",
        muscle_groups=["glutes", "outer thigh"],
    ),
    dict(
        id="hip_adduction",
        kind="strength",
        name="Hip Adduction (Inner Thigh)",
        instructions="Seated on the machine, squeeze your knees together against the pads, then release slowly.",
        equipment="Adduction machine",
        muscle_groups=["inner thigh"],
    ),
    dict(
        id="leg_press",
        kind="strength",
        name="Leg Press",
        instructions="Back flat against the pad. Push through your heels, then return slowly.",
        equipment="Leg press machine",
        muscle_groups=["quads", "glutes"],
    ),
    dict(
        id="leg_curls",
        kind="strength",
        name="Leg Curls",
        instructions="Curl your heels toward your bottom, then lower slowly.",
        equipment="Leg curl machine",
        muscle_groups=["hamstrings"],
    ),
    dict(
        id="leg_extension",
        kind="strength",
        name="Leg Extension",
        instructions="Seated on the machine, straighten your legs against the pad, then lower slowly.",
        equipment="Leg extension machine",
        muscle_groups=["quads"],
    ),
    dict(
        id="romanian_deadlift",
        kind="strength",
        name="Dumbbell Romanian Deadlift",
        instructions="Hold dumbbells in front of your thighs. Push your hips back and lower, keeping your back flat, then stand.",
        equipment="Dumbbells",
        muscle_groups=["hamstrings", "glutes", "back"],
    ),
    dict(
        id="cable_row",
        kind="strength",
        name="Cable Row",
        instructions="Sit tall, pull the handle to your stomach, squeeze your shoulder blades, then return.",
        equipment="Cable row machine",
        muscle_groups=["back", "biceps"],
    ),
    dict(
        id="lat_pulldown",
        kind="strength",
        name="Lat Pulldown",
        instructions="Grip the bar wide, pull it down to your chest, squeeze your back, then let it rise slowly.",
        equipment="Lat pulldown machine",
        muscle_groups=["back", "biceps"],
    ),
    dict(
        id="chest_press",
        kind="strength",
        name="Chest Press",
        instructions="Handles at chest height. Press out smoothly without locking your elbows.",
        equipment="Chest press machine",
        muscle_groups=["chest", "triceps"],
    ),
    dict(
        id="shoulder_press",
        kind="strength",
        name="Dumbbell Shoulder Press",
        instructions="Dumbbells at shoulder height. Press straight up, then lower slowly.",
        equipment="Dumbbells",
        muscle_groups=["shoulders", "triceps"],
    ),
    dict(
        id="reverse_pec_deck",
        kind="strength",
        name="Reverse Pec Deck Fly",
        instructions="Face the pad, grip the handles, pull them apart by squeezing your shoulder blades, then return.",
        equipment="Pec deck machine",
        muscle_groups=["rear delts", "upper back"],
    ),
]


# --- plans: exercise references + prescriptions, no duplicated exercise info ---

WORKOUTS = [
    {
        "id": "workout-a",
        "name": "Workout A",
        "items": [
            ("Intro Cardio", "treadmill_warmup", {"duration_min": 10}),
            ("Core", "wall_sit", {"sets": 2, "seconds": 20}),
            ("Core", "bird_dog", {"sets": 2, "reps": 15}),
            ("Core", "squats", {"sets": 2, "reps": 10}),
            ("Weights", "hip_abduction", {"sets": 3, "reps": 15}),
            ("Weights", "leg_press", {"sets": 3, "reps": 10}),
            ("Weights", "cable_row", {"sets": 3, "reps": 10}),
            ("Weights", "chest_press", {"sets": 3, "reps": 10}),
            ("Weights", "shoulder_press", {"sets": 3, "reps": 10}),
            ("Weights", "leg_curls", {"sets": 2, "reps": 10}),
            ("Outro Cardio", "treadmill_cooldown", {"duration_min": 20}),
        ],
    },
    {
        "id": "workout-b",
        "name": "Workout B",
        "items": [
            ("Intro Cardio", "treadmill_warmup", {"duration_min": 10}),
            ("Core", "side_plank", {"sets": 2, "seconds": 20}),
            ("Core", "glute_bridge", {"sets": 2, "reps": 20}),
            ("Core", "squats", {"sets": 2, "reps": 10}),
            ("Weights", "hip_adduction", {"sets": 3, "reps": 15}),
            ("Weights", "romanian_deadlift", {"sets": 3, "reps": 10}),
            ("Weights", "lat_pulldown", {"sets": 3, "reps": 10}),
            ("Weights", "reverse_pec_deck", {"sets": 3, "reps": 10}),
            ("Weights", "leg_extension", {"sets": 3, "reps": 10}),
            ("Outro Cardio", "treadmill_cooldown", {"duration_min": 20}),
        ],
    },
]


def seed_workouts(db):
    added, skipped = 0, 0
    for data in WORKOUTS:
        if db.get(Workout, data["id"]):
            skipped += 1
            continue
        db.add(
            Workout(
                id=data["id"],
                name=data["name"],
                items=[
                    WorkoutItem(
                        exercise_id=exercise_id,
                        section=section,
                        position=i,
                        target=target,
                    )
                    for i, (section, exercise_id, target) in enumerate(data["items"])
                ],
            )
        )
        added += 1
    print(f"Seeded {added} workouts ({skipped} already present).")


def seed():
    init_db()
    db = SessionLocal()
    added, skipped = 0, 0
    for data in EXERCISES:
        if db.get(Exercise, data["id"]):
            skipped += 1
            continue
        db.add(Exercise(**data))
        added += 1
    print(f"Seeded {added} exercises ({skipped} already present).")
    seed_workouts(db)
    db.commit()
    db.close()


if __name__ == "__main__":
    seed()
