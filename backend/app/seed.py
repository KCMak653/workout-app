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
    # --- Marv's exercises (variants are separate rows; see TODO in models.py) ---
    dict(
        id="side_plank_clamshell",
        kind="strength",
        name="Side Plank Clamshell",
        instructions="Lie on your side, prop up on your forearm, then open and close your top knee like a clamshell while holding your hips up.",
        unilateral=True,
        muscle_groups=["core", "glutes", "obliques"],
    ),
    dict(
        id="dead_bug",
        kind="strength",
        name="Dead Bug",
        instructions="Lie on your back, arms up and knees bent at 90 degrees. Lower the opposite arm and leg toward the floor, then switch sides.",
        unilateral=True,
        muscle_groups=["core"],
    ),
    dict(
        id="front_plank",
        kind="strength",
        name="Front Plank",
        instructions="Prop up on your forearms and toes, body in a straight line, and hold. Start at 30 seconds and work up to 1 minute.",
        muscle_groups=["core"],
    ),
    dict(
        id="deep_squat_hold",
        kind="strength",
        name="Deep Squat Hold",
        instructions="Sit into a deep squat and hold the bottom for 3 seconds, then stand. Hold onto something for balance if needed to start.",
        muscle_groups=["quads", "glutes"],
    ),
    dict(
        id="standing_calf_raise",
        kind="strength",
        name="Standing Calf Raise",
        instructions="Stand tall, push up onto your toes, pause at the top, then lower slowly.",
        muscle_groups=["calves"],
    ),
    dict(
        id="cable_row_wide_grip",
        kind="strength",
        name="Cable Row, Wide Grip (One Arm)",
        instructions="Using the wide bar one arm at a time, sit tall, pull toward your ribs, squeeze your shoulder blade, then return.",
        unilateral=True,
        equipment="Cable row machine",
        muscle_groups=["back", "biceps"],
    ),
    dict(
        id="leg_extension_single_leg",
        kind="strength",
        name="Single-Leg Leg Extension",
        instructions="Seated on the machine, straighten one leg against the pad, then lower slowly. Do all reps on one side, then switch.",
        unilateral=True,
        equipment="Leg extension machine",
        muscle_groups=["quads"],
    ),
    dict(
        id="lat_pulldown_overhand",
        kind="strength",
        name="Lat Pulldown, Overhand Grip",
        instructions="Grip the bar overhand, pull it down to your chest, squeeze your back, then let it rise slowly.",
        equipment="Lat pulldown machine",
        muscle_groups=["back", "biceps"],
    ),
    dict(
        id="lat_pulldown_underhand",
        kind="strength",
        name="Lat Pulldown, Underhand Grip",
        instructions="Grip the bar underhand, pull it down to your chest, squeeze your back, then let it rise slowly.",
        equipment="Lat pulldown machine",
        muscle_groups=["back", "biceps"],
    ),
    dict(
        id="incline_db_chest_press",
        kind="strength",
        name="Incline Dumbbell Chest Press",
        instructions="On a slight incline bench, dumbbells at chest height. Press up smoothly, then lower slowly.",
        equipment="Dumbbells, incline bench",
        muscle_groups=["chest", "triceps", "shoulders"],
    ),
    dict(
        id="leg_press_single_leg",
        kind="strength",
        name="Single-Leg Leg Press",
        instructions="One foot on the pad. Push through your heel, then return slowly. Do all reps on one side, then switch.",
        unilateral=True,
        equipment="Leg press machine",
        muscle_groups=["quads", "glutes"],
    ),
    dict(
        id="diagonal_cable",
        kind="strength",
        name="Diagonal Cable (Woodchop)",
        instructions="Pull the cable diagonally across your body, rotating through your torso, then return slowly. Do all reps one way, then switch.",
        unilateral=True,
        equipment="Cable machine",
        muscle_groups=["core", "obliques"],
    ),
    dict(
        id="db_hammer_curls",
        kind="strength",
        name="Dumbbell Hammer Curls",
        instructions="Dumbbells at your sides, palms facing in. Curl up, then lower slowly.",
        equipment="Dumbbells",
        muscle_groups=["biceps"],
    ),
    dict(
        id="rotary_torso",
        kind="strength",
        name="Rotary Torso",
        instructions="Seated on the machine, rotate your torso to one side against the pad, then return slowly. Do all reps one way, then switch.",
        unilateral=True,
        equipment="Rotary torso machine",
        muscle_groups=["core", "obliques"],
    ),
    dict(
        id="one_arm_cable_row",
        kind="strength",
        name="One-Arm Cable Row",
        instructions="Single handle. Sit tall, pull the handle to your side, squeeze your shoulder blade, then return. Do all reps one side, then switch.",
        unilateral=True,
        equipment="Cable row machine",
        muscle_groups=["back", "biceps"],
    ),
    dict(
        id="single_leg_lying_leg_curl",
        kind="strength",
        name="Single-Leg Lying Leg Curl",
        instructions="Lying on the machine, curl one heel toward your bottom, then lower slowly. Do all reps one side, then switch.",
        unilateral=True,
        equipment="Leg curl machine",
        muscle_groups=["hamstrings"],
    ),
    dict(
        id="chest_press_elbows_in",
        kind="strength",
        name="Chest Press, Elbows In",
        instructions="Handles at chest height, elbows tucked close to your body. Press out smoothly, then return slowly.",
        equipment="Chest press machine",
        muscle_groups=["chest", "triceps"],
    ),
    dict(
        id="hip_thrust",
        kind="strength",
        name="Hip Thrust",
        instructions="Shoulders against the pad, drive your hips up, squeeze your glutes at the top, then lower slowly. Do all reps one side, then switch.",
        unilateral=True,
        equipment="Hip thrust machine",
        muscle_groups=["glutes", "hamstrings"],
    ),
    dict(
        id="pallof_press",
        kind="strength",
        name="Pallof Press (Cable or Band)",
        instructions="Stand sideways to the cable, handle at your chest. Press straight out, resist the pull to rotate, then return. Do all reps one way, then switch.",
        unilateral=True,
        equipment="Cable machine or band",
        muscle_groups=["core", "obliques"],
    ),
]


# --- plans: exercise references + prescriptions, no duplicated exercise info ---

WORKOUTS = [
    {
        "id": "A",
        "name": "Workout A",
        "person": "sandi",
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
        "id": "B",
        "name": "Workout B",
        "person": "sandi",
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

# Marv's core circuit — same in both his workouts, 3 rounds ("X3").
MARV_CORE = [
    ("Core (x3)", "bird_dog", {"sets": 3, "reps": 20}),
    ("Core (x3)", "side_plank_clamshell", {"sets": 3, "reps": 10}),
    ("Core (x3)", "dead_bug", {"sets": 3, "reps": 20}),
    ("Core (x3)", "front_plank", {"sets": 3, "seconds": 30}),
    ("Core (x3)", "deep_squat_hold", {"sets": 3, "reps": 10}),
]

WORKOUTS += [
    {
        "id": "marv-a",
        "name": "Workout A",
        "person": "marv",
        "items": [
            ("Intro Cardio", "treadmill_warmup", {"duration_min": 5}),
            *MARV_CORE,
            ("Weights", "hip_abduction", {"sets": 3, "reps": 15}),
            ("Weights", "standing_calf_raise", {"sets": 3, "reps": 20}),
            ("Weights", "cable_row_wide_grip", {"sets": 3, "reps": 10}),
            ("Weights", "leg_extension_single_leg", {"sets": 2, "reps": 10}),
            ("Weights", "lat_pulldown_overhand", {"sets": 3, "reps": 10}),
            ("Weights", "incline_db_chest_press", {"sets": 2, "reps": 10}),
            ("Weights", "leg_press_single_leg", {"sets": 3, "reps": 10}),
            ("Weights", "diagonal_cable", {"sets": 2, "reps": 10}),
            ("Weights", "db_hammer_curls", {"sets": 2, "reps": 10}),
            ("Weights", "rotary_torso", {"sets": 3, "reps": 10}),
        ],
    },
    {
        "id": "marv-b",
        "name": "Workout B",
        "person": "marv",
        "items": [
            ("Intro Cardio", "treadmill_warmup", {"duration_min": 5}),
            *MARV_CORE,
            ("Weights", "hip_abduction", {"sets": 3, "reps": 15}),
            ("Weights", "standing_calf_raise", {"sets": 3, "reps": 20}),
            ("Weights", "one_arm_cable_row", {"sets": 3, "reps": 10}),
            ("Weights", "single_leg_lying_leg_curl", {"sets": 2, "reps": 10}),
            ("Weights", "lat_pulldown_underhand", {"sets": 3, "reps": 10}),
            ("Weights", "chest_press_elbows_in", {"sets": 2, "reps": 10}),
            ("Weights", "hip_thrust", {"sets": 3, "reps": 10}),
            ("Weights", "pallof_press", {"sets": 2, "reps": 10}),
            ("Weights", "db_hammer_curls", {"sets": 2, "reps": 10}),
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
                person=data.get("person", ""),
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
