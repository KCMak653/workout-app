# Seeds the exercise library from the workout app's existing plan files.
# The two plans shared 3 exercises — this is where the dedup happens.
# Run from backend/:  python3 -m app.seed

from .db import SessionLocal, init_db
from .models import Exercise, Person, Workout, WorkoutItem

# --- people: one profile per deployment. Plans reference these via person. ---

PEOPLE = [
    {
        "id": "sandi",
        "display_name": "Sandi's Workout",
        "travis_phrases": [{"phrase": "Let's Gooo", "weight": 1}],
    },
    {
        "id": "marv",
        "display_name": "Marv's Workout",
        "travis_phrases": [{"phrase": "Let's Gooo", "weight": 1}],
    },
    {
        "id": "kc",
        "display_name": "KC's Workout",
        "travis_phrases": [
            {"phrase": "Let's Gooo", "weight": 80},
            {"phrase": "Good Girl", "weight": 7},
            {
                "phrase": "The WEF is behind the hacks in order to create a new world order by destabilizing local economies to force the adoption of their global currency",
                "weight": 1,
            },
            {"phrase": "Those vaccines have made you weak", "weight": 2},
            {"phrase": "Let's Fucking Gooo", "weight": 10},
        ],
    },
]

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
        kind="mobility",
        name="Wall Sit",
        instructions="Back flat against a wall, slide down until your knees are bent as if sitting. Hold.",
        muscle_groups=["quads", "glutes"],
    ),
    dict(
        id="bird_dog",
        kind="mobility",
        name="Bird Dog",
        instructions="On hands and knees, extend one arm and the opposite leg, hold briefly, then switch sides.",
        unilateral=True,
        muscle_groups=["core", "back"],
    ),
    dict(
        id="side_plank",
        kind="mobility",
        name="Side Plank",
        instructions="Lie on your side with your knees bent and resting on the floor. Prop up on your forearm, lift your hips, and hold.",
        unilateral=True,
        muscle_groups=["core", "obliques"],
    ),
    dict(
        id="glute_bridge",
        kind="mobility",
        name="Glute Bridges",
        instructions="Lie on your back with knees bent and feet flat. Squeeze your glutes to lift your hips, then lower slowly.",
        muscle_groups=["glutes", "hamstrings"],
    ),
    dict(
        id="squats",
        kind="mobility",
        name="Squats",
        instructions="Feet shoulder-width apart. Sit back and down, keep your chest up, then stand.",
        muscle_groups=["quads", "glutes"],
    ),
    # --- weights ---
    dict(
        id="hip_abduction",
        kind="strength",
        name="Hip Abduction Machine",
        instructions="Seated on the machine, push your knees outward against the pads, then return slowly.",
        equipment="Abduction machine",
        muscle_groups=["glutes", "outer thigh"],
        sub_group="hip_abduction",
    ),
    dict(
        id="hip_adduction",
        kind="strength",
        name="Hip Adduction Machine (Inner Thigh)",
        instructions="Seated on the machine, squeeze your knees together against the pads, then release slowly.",
        equipment="Adduction machine",
        muscle_groups=["inner thigh"],
        sub_group="hip_adduction",
    ),
    dict(
        id="leg_press",
        kind="strength",
        name="Leg Press Machine",
        instructions="Back flat against the pad. Push through your heels, then return slowly.",
        equipment="Leg press machine",
        muscle_groups=["quads", "glutes"],
        sub_group="squat_pattern",
    ),
    dict(
        id="leg_curls",
        kind="strength",
        name="Lying Leg Curl",
        instructions="Curl your heels toward your bottom, then lower slowly.",
        equipment="Leg curl machine",
        muscle_groups=["hamstrings"],
        sub_group="leg_curl",
    ),
    dict(
        id="leg_extension",
        kind="strength",
        name="Leg Extension Machine",
        instructions="Seated on the machine, straighten your legs against the pad, then lower slowly.",
        equipment="Leg extension machine",
        muscle_groups=["quads"],
        sub_group="leg_extension",
    ),
    dict(
        id="romanian_deadlift",
        kind="strength",
        name="Dumbbell Romanian Deadlift",
        instructions="Hold dumbbells in front of your thighs. Push your hips back and lower, keeping your back flat, then stand.",
        equipment="Dumbbells",
        muscle_groups=["hamstrings", "glutes", "back"],
        sub_group="hip_hinge",
    ),
    dict(
        id="cable_row",
        kind="strength",
        name="Cable Row",
        instructions="Sit tall, pull the handle to your stomach, squeeze your shoulder blades, then return.",
        equipment="Cable row machine",
        muscle_groups=["back", "biceps"],
        sub_group="row_horizontal",
    ),
    dict(
        id="machine_row",
        kind="strength",
        name="Machine Row",
        instructions="Sit tall with your chest against the pad. Pull the handles to your ribs, squeeze your shoulder blades, and lower with control.",
        equipment="Row machine",
        muscle_groups=["back", "biceps"],
        sub_group="row_horizontal",
    ),
    dict(
        id="lat_pulldown",
        kind="strength",
        name="Lat Pulldown Machine",
        instructions="Grip the bar wide, pull it down to your chest, squeeze your back, then let it rise slowly.",
        equipment="Lat pulldown machine",
        muscle_groups=["back", "biceps"],
        sub_group="lat_vertical",
    ),
    dict(
        id="chest_press",
        kind="strength",
        name="Chest Press Machine",
        instructions="Handles at chest height. Press out smoothly without locking your elbows.",
        equipment="Chest press machine",
        muscle_groups=["chest", "triceps"],
        sub_group="chest_press",
    ),
    dict(
        id="shoulder_press",
        kind="strength",
        name="Dumbbell Shoulder Press",
        instructions="Dumbbells at shoulder height. Press straight up, then lower slowly.",
        equipment="Dumbbells",
        muscle_groups=["shoulders", "triceps"],
        sub_group="shoulder_press",
    ),
    dict(
        id="reverse_pec_deck",
        kind="strength",
        name="Reverse Pec Deck Fly",
        instructions="Face the pad, grip the handles, pull them apart by squeezing your shoulder blades, then return.",
        equipment="Pec deck machine",
        muscle_groups=["rear delts", "upper back"],
        sub_group="rear_delt",
    ),
    dict(
        id="bent_over_reverse_fly",
        kind="strength",
        name="Bent-Over Reverse Fly",
        instructions="Hinge at the hips with a flat back, dumbbells hanging below. Raise your arms out to the sides to shoulder height, squeezing between your shoulder blades. Lower slowly.",
        equipment="Dumbbells",
        muscle_groups=["rear delts", "upper back"],
        sub_group="rear_delt",
    ),
    dict(
        id="chest_supported_reverse_fly",
        kind="strength",
        name="Chest-Supported Reverse Fly",
        instructions="Lie face-down on an incline bench, dumbbells hanging below. Raise your arms out to the sides to shoulder height. No momentum — slow up, slow down.",
        equipment="Dumbbells, incline bench",
        muscle_groups=["rear delts", "upper back"],
        sub_group="rear_delt",
    ),
    # --- Marv's exercises (variants are separate rows; see TODO in models.py) ---
    dict(
        id="side_plank_clamshell",
        kind="mobility",
        name="Side Plank Clamshell",
        instructions="Lie on your side, prop up on your forearm, then open and close your top knee like a clamshell while holding your hips up.",
        unilateral=True,
        muscle_groups=["core", "glutes", "obliques"],
    ),
    dict(
        id="dead_bug",
        kind="mobility",
        name="Dead Bug",
        instructions="Lie on your back, arms up and knees bent at 90 degrees. Lower the opposite arm and leg toward the floor, then switch sides.",
        unilateral=True,
        muscle_groups=["core"],
    ),
    dict(
        id="front_plank",
        kind="mobility",
        name="Front Plank",
        instructions="Prop up on your forearms and toes, body in a straight line, and hold. Start at 30 seconds and work up to 1 minute.",
        muscle_groups=["core"],
    ),
    dict(
        id="deep_squat_hold",
        kind="mobility",
        name="Deep Squat Hold",
        instructions="Sit into a deep squat and hold the bottom for 3 seconds, then stand. Hold onto something for balance if needed to start.",
        muscle_groups=["quads", "glutes"],
    ),
    dict(
        id="standing_calf_raise",
        kind="mobility",
        name="Standing Calf Raise",
        instructions="Stand tall, push up onto your toes, pause at the top, then lower slowly.",
        muscle_groups=["calves"],
    ),
    dict(
        id="leg_extension_single_leg",
        kind="strength",
        name="Single-Leg Leg Extension Machine",
        instructions="Seated on the machine, straighten one leg against the pad, then lower slowly. Do all reps on one side, then switch.",
        unilateral=True,
        equipment="Leg extension machine",
        muscle_groups=["quads"],
        sub_group="leg_extension",
    ),
    dict(
        id="lat_pulldown_overhand",
        kind="strength",
        name="Lat Pulldown Machine, Overhand Grip",
        instructions="Grip the bar overhand, pull it down to your chest, squeeze your back, then let it rise slowly.",
        equipment="Lat pulldown machine",
        muscle_groups=["back", "biceps"],
        sub_group="lat_vertical",
    ),
    dict(
        id="lat_pulldown_underhand",
        kind="strength",
        name="Lat Pulldown Machine, Underhand Grip",
        instructions="Grip the bar underhand, pull it down to your chest, squeeze your back, then let it rise slowly.",
        equipment="Lat pulldown machine",
        muscle_groups=["back", "biceps"],
        sub_group="lat_vertical",
    ),
    dict(
        id="incline_db_chest_press",
        kind="strength",
        name="Incline Dumbbell Chest Press",
        instructions="On a slight incline bench, dumbbells at chest height. Press up smoothly, then lower slowly.",
        equipment="Dumbbells, incline bench",
        muscle_groups=["chest", "triceps", "shoulders"],
        sub_group="chest_press",
    ),
    dict(
        id="leg_press_single_leg",
        kind="strength",
        name="Single-Leg Leg Press Machine",
        instructions="One foot on the pad. Push through your heel, then return slowly. Do all reps on one side, then switch.",
        unilateral=True,
        equipment="Leg press machine",
        muscle_groups=["quads", "glutes"],
        sub_group="squat_pattern",
    ),
    dict(
        id="diagonal_cable",
        kind="strength",
        name="Diagonal Cable (Woodchop)",
        instructions="Pull the cable diagonally across your body, rotating through your torso, then return slowly. Do all reps one way, then switch.",
        unilateral=True,
        equipment="Cable machine",
        muscle_groups=["core", "obliques"],
        sub_group="core_resistance",
    ),
    dict(
        id="db_hammer_curls",
        kind="strength",
        name="Dumbbell Hammer Curls",
        instructions="Dumbbells at your sides, palms facing in. Curl up, then lower slowly.",
        equipment="Dumbbells",
        muscle_groups=["biceps"],
        sub_group="biceps",
    ),
    dict(
        id="rotary_torso",
        kind="strength",
        name="Rotary Torso Machine",
        instructions="Seated on the machine, rotate your torso to one side against the pad, then return slowly. Do all reps one way, then switch.",
        unilateral=True,
        equipment="Rotary torso machine",
        muscle_groups=["core", "obliques"],
        sub_group="core_resistance",
    ),
    dict(
        id="one_arm_cable_row",
        kind="strength",
        name="One-Arm Cable Row",
        instructions="Single handle. Sit tall, pull the handle to your side, squeeze your shoulder blade, then return. Do all reps one side, then switch.",
        unilateral=True,
        equipment="Cable row machine",
        muscle_groups=["back", "biceps"],
        sub_group="row_horizontal",
    ),
    dict(
        id="single_leg_lying_leg_curl",
        kind="strength",
        name="Single-Leg Lying Leg Curl",
        instructions="Lying on the machine, curl one heel toward your bottom, then lower slowly. Do all reps one side, then switch.",
        unilateral=True,
        equipment="Leg curl machine",
        muscle_groups=["hamstrings"],
        sub_group="leg_curl",
    ),
    dict(
        id="seated_leg_curl",
        kind="strength",
        name="Seated Leg Curl",
        instructions="Sit with the pad behind your ankles and the thigh pad snug. Curl your heels down and under the seat. Control the return.",
        equipment="Leg curl machine",
        muscle_groups=["hamstrings"],
        sub_group="leg_curl",
    ),
    dict(
        id="chest_press_elbows_in",
        kind="strength",
        name="Chest Press Machine, Elbows In",
        instructions="Handles at chest height, elbows tucked close to your body. Press out smoothly, then return slowly.",
        equipment="Chest press machine",
        muscle_groups=["chest", "triceps"],
        sub_group="chest_press",
    ),
    dict(
        id="pallof_press",
        kind="strength",
        name="Pallof Press (Cable or Band)",
        instructions="Stand sideways to the cable, handle at your chest. Press straight out, resist the pull to rotate, then return. Do all reps one way, then switch.",
        unilateral=True,
        equipment="Cable machine or band",
        muscle_groups=["core", "obliques"],
        sub_group="core_resistance",
    ),
    # --- KC's exercises ---
    dict(
        id="deep_squat_pause_rotations",
        kind="mobility",
        name="Deep Squat, Paused with Rotations",
        instructions="Sit into a deep squat and pause at the bottom: one hand to the ground, push your knee out with that arm, twist the other hand high and look up. Alternate sides.",
        unilateral=True,
        muscle_groups=["quads", "glutes", "mobility"],
    ),
    dict(
        id="side_plank_hip_abduction",
        kind="mobility",
        name="Side Plank Hip Abduction",
        instructions="Hold a side plank (bottom knee on the ground if needed), then lift and lower your top leg. Do all reps one side, then switch.",
        unilateral=True,
        muscle_groups=["core", "glutes", "obliques"],
    ),
    dict(
        id="x_ups",
        kind="mobility",
        name="X-Ups",
        instructions="Lie on your back, reach across your body and touch the inside of the opposite foot, then switch sides.",
        unilateral=True,
        muscle_groups=["core"],
    ),
    dict(
        id="single_leg_glute_bridge",
        kind="mobility",
        name="Single-Leg Glute Bridge",
        instructions="Lie on your back, one foot flat, other leg extended. Squeeze your glutes to lift your hips, then lower slowly. Do all reps one side, then switch.",
        unilateral=True,
        muscle_groups=["glutes", "hamstrings"],
    ),
    dict(
        id="med_ball_cossack_squat",
        kind="mobility",
        name="Med Ball Cossack Squat",
        instructions="Holding a med ball, take a wide step into a deep side lunge, sit as deep as you can, then push back up and alternate.",
        unilateral=True,
        equipment="Medicine ball",
        muscle_groups=["quads", "glutes", "inner thigh"],
    ),
    dict(
        id="med_ball_lateral_bounds",
        kind="mobility",
        name="Med Ball High Lateral Bounds",
        instructions="Holding a med ball, bound sideways from one leg to the other, getting height. Land soft and go straight into the next bound.",
        equipment="Medicine ball",
        muscle_groups=["legs", "glutes"],
    ),
    dict(
        id="plank_hip_dips",
        kind="mobility",
        name="Plank Hip Dips",
        instructions="In a forearm plank, rotate your hips to dip toward the floor on one side, then the other.",
        muscle_groups=["core", "obliques"],
    ),
    dict(
        id="jumping_lunges",
        kind="mobility",
        name="Jumping Lunges",
        instructions="Lunge down, jump and switch legs in the air, land soft into the next lunge. Alternate legs.",
        muscle_groups=["quads", "glutes"],
    ),
    dict(
        id="kneeling_med_ball_slams",
        kind="mobility",
        name="Kneeling Med Ball Slams",
        instructions="Kneeling tall, lift the med ball overhead and slam it down in front of you. Pick it up and repeat.",
        equipment="Medicine ball",
        muscle_groups=["core", "shoulders"],
    ),
    dict(
        id="straight_leg_toe_hops",
        kind="mobility",
        name="Straight-Leg Toe Hops",
        instructions="Legs straight, bounce on your toes, getting as much height as you can from your calves.",
        muscle_groups=["calves"],
    ),
    dict(
        id="bb_romanian_deadlift",
        kind="strength",
        name="Barbell Romanian Deadlift",
        instructions="Hold the bar in front of your thighs. Push your hips back and lower, keeping your back flat, then stand.",
        equipment="Barbell",
        muscle_groups=["hamstrings", "glutes", "back"],
        sub_group="hip_hinge",
    ),
    dict(
        id="bulgarian_split_squat",
        kind="strength",
        name="Bulgarian Split Squat",
        instructions="Rear foot up on a bench behind you. Lower straight down, then drive up through your front heel. Do all reps one side, then switch.",
        unilateral=True,
        equipment="Dumbbells, bench",
        muscle_groups=["quads", "glutes"],
        sub_group="squat_pattern",
    ),
    dict(
        id="one_arm_db_row",
        kind="strength",
        name="One-Arm Dumbbell Row",
        instructions="One hand braced on a bench, pull the dumbbell to your hip, squeeze your back, then lower slowly. Do all reps one side, then switch.",
        unilateral=True,
        equipment="Dumbbell, bench",
        muscle_groups=["back", "biceps"],
        sub_group="row_horizontal",
    ),
    dict(
        id="one_arm_db_shoulder_press",
        kind="strength",
        name="One-Arm Dumbbell Shoulder Press",
        instructions="Dumbbell at shoulder height, one arm. Press straight up, then lower slowly. Do all reps one side, then switch.",
        unilateral=True,
        equipment="Dumbbell",
        muscle_groups=["shoulders", "triceps"],
        sub_group="shoulder_press",
    ),
    dict(
        id="wide_pause_squat_frog_pumps",
        kind="mobility",
        name="Wide Pause Squat with Frog Pumps",
        instructions="Wide stance, sit into a squat and pause at the bottom: do 5 small frog pumps (knees pressing out and in), then stand.",
        muscle_groups=["quads", "glutes", "inner thigh"],
    ),
    dict(
        id="band_side_plank_clamshell",
        kind="mobility",
        name="Band Side Plank Clamshell",
        instructions="Band around your thighs. Prop up on your forearm, then open and close your top knee against the band while holding your hips up.",
        unilateral=True,
        equipment="Resistance band",
        muscle_groups=["core", "glutes", "obliques"],
    ),
    dict(
        id="band_glute_bridge",
        kind="mobility",
        name="Band Glute Bridge",
        instructions="Band around your thighs. Lie on your back, knees bent, press your knees out against the band as you lift your hips, then lower slowly.",
        equipment="Resistance band",
        muscle_groups=["glutes", "hamstrings"],
    ),
    dict(
        id="v_ups",
        kind="mobility",
        name="V-Ups",
        instructions="Lie flat, then lift your legs and upper body together, reaching for your toes to make a V. Lower with control.",
        muscle_groups=["core"],
    ),
    dict(
        id="plank_get_ups",
        kind="mobility",
        name="Plank Get-Ups",
        instructions="From a forearm plank, press up one hand at a time into a high plank, then back down. Alternate the leading arm.",
        unilateral=True,
        muscle_groups=["core", "triceps", "shoulders"],
    ),
    dict(
        id="hip_thrust_machine",
        kind="strength",
        name="Hip Thrust Machine",
        instructions="Shoulders against the pad, drive your hips up, squeeze your glutes at the top, then lower slowly.",
        equipment="Hip thrust machine",
        muscle_groups=["glutes", "hamstrings"],
        sub_group="hip_thrust",
    ),
    dict(
        id="walking_lunges",
        kind="strength",
        name="Walking Lunges",
        instructions="Step forward into a lunge, then step straight through into the next one, traveling forward. Add weight if it feels easy.",
        muscle_groups=["quads", "glutes"],
        sub_group="squat_pattern",
    ),
    dict(
        id="power_squat_machine",
        kind="strength",
        name="Power Squat Machine",
        instructions="Feet on the platform, sit back and down, then drive through your heels to stand.",
        equipment="Power squat machine",
        muscle_groups=["quads", "glutes"],
        sub_group="squat_pattern",
    ),
    dict(
        id="close_grip_cable_row",
        kind="strength",
        name="Close-Grip Cable Row",
        instructions="Close-grip handle. Sit tall, lean forward slightly, pull the handle to your stomach with a scooping motion, elbows in, then return.",
        equipment="Cable row machine",
        muscle_groups=["back", "biceps"],
        sub_group="row_horizontal",
    ),
    dict(
        id="barbell_bench_press",
        kind="strength",
        name="Barbell Bench Press",
        instructions="Lying on the bench, bar over your chest. Lower to your chest, then press up smoothly.",
        equipment="Barbell, bench",
        muscle_groups=["chest", "triceps", "shoulders"],
        sub_group="chest_press",
    ),
    dict(
        id="cable_crunches",
        kind="strength",
        name="Cable Crunches",
        instructions="Kneeling facing the cable, rope behind your head. Crunch down, bringing your ribs toward your hips, then return slowly.",
        equipment="Cable machine",
        muscle_groups=["core"],
        sub_group="core_resistance",
    ),
    # --- KC "no neck" swaps ---
    dict(
        id="bicycle_crunch",
        kind="mobility",
        name="Bicycle Crunch",
        instructions="Lie on your back, bring the opposite elbow to the opposite knee, then switch sides in a pedaling motion.",
        unilateral=True,
        muscle_groups=["core", "obliques"],
    ),
    dict(
        id="staggered_stance_db_rdl",
        kind="strength",
        name="Staggered Stance Dumbbell RDL",
        instructions="Feet staggered, dumbbells in hand. Push your hips back and lower, keeping your back flat, then stand. Do all reps one side, then switch.",
        unilateral=True,
        equipment="Dumbbells",
        muscle_groups=["hamstrings", "glutes", "back"],
        sub_group="hip_hinge",
    ),
    dict(
        id="wide_grip_row",
        kind="strength",
        name="Wide-Grip Cable Row",
        instructions="Wide handle. Sit tall, pull toward your chest with elbows flared, squeeze your shoulder blades, then return.",
        equipment="Cable row machine",
        muscle_groups=["back", "rear delts"],
        sub_group="row_horizontal",
    ),
    dict(
        id="sit_up",
        kind="mobility",
        name="Sit-Up",
        instructions="Lie on your back, knees bent, feet anchored. Curl all the way up, then lower with control.",
        muscle_groups=["core"],
    ),
    dict(
        id="lat_pullover",
        kind="strength",
        name="Lat Pullover",
        instructions="Arms nearly straight, arc the weight from over your chest back behind your head, feeling your lats stretch, then pull back over.",
        equipment="Cable machine or dumbbell",
        muscle_groups=["back"],
        sub_group="lat_vertical",
    ),
    dict(
        id="stairmaster",
        kind="cardio",
        name="Stairmaster",
        instructions="Climb at a steady pace you can hold for the full time.",
        equipment="Stairmaster",
    ),
    dict(
        id="chest_fly",
        kind="strength",
        name="Chest Fly",
        instructions="Seated at the machine, bring the handles together in front of your chest in a wide arc, then return slowly.",
        equipment="Pec deck machine",
        muscle_groups=["chest"],
        sub_group="chest_fly",
    ),
    dict(
        id="tricep_pushdown",
        kind="strength",
        name="Tricep Pushdown",
        instructions="Stand at the cable, elbows pinned to your sides. Push the bar down until your arms are straight, then return slowly.",
        equipment="Cable machine",
        muscle_groups=["triceps"],
        sub_group="triceps",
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
            ("Core", "wall_sit", {"sets": 2, "seconds": 20}, "core"),
            ("Core", "bird_dog", {"sets": 2, "reps": 15}, "core"),
            ("Core", "squats", {"sets": 2, "reps": 10}, "core"),
            ("Weights", "hip_abduction", {"sets": 3, "reps": 15}, "hips"),
            ("Weights", "hip_adduction", {"sets": 3, "reps": 15}, "hips"),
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
            ("Core", "side_plank", {"sets": 2, "seconds": 20}, "core"),
            ("Core", "glute_bridge", {"sets": 2, "reps": 20}, "core"),
            ("Core", "squats", {"sets": 2, "reps": 10}, "core"),
            ("Weights", "hip_abduction", {"sets": 3, "reps": 15}, "hips"),
            ("Weights", "hip_adduction", {"sets": 3, "reps": 15}, "hips"),
            ("Weights", "romanian_deadlift", {"sets": 3, "reps": 10}),
            ("Weights", "lat_pulldown", {"sets": 3, "reps": 10}),
            ("Weights", "reverse_pec_deck", {"sets": 3, "reps": 10}),
            ("Weights", "leg_extension", {"sets": 3, "reps": 10}),
            ("Weights", "tricep_pushdown", {"sets": 3, "reps": 10}),
            ("Outro Cardio", "treadmill_cooldown", {"duration_min": 20}),
        ],
    },
]

# Marv's core circuit — same in both his workouts, 3 rounds ("X3").
MARV_CORE = [
    ("Core (x3)", "bird_dog", {"sets": 3, "reps": 20}, "core"),
    ("Core (x3)", "side_plank_clamshell", {"sets": 3, "reps": 10}, "core"),
    ("Core (x3)", "dead_bug", {"sets": 3, "reps": 20}, "core"),
    ("Core (x3)", "front_plank", {"sets": 3, "seconds": 30}, "core"),
    ("Core (x3)", "deep_squat_hold", {"sets": 3, "reps": 10}, "core"),
]

WORKOUTS += [
    {
        "id": "marv-a",
        "name": "Workout A",
        "person": "marv",
        "items": [
            ("Intro Cardio", "treadmill_warmup", {"duration_min": 5}),
            *MARV_CORE,
            ("Weights", "hip_abduction", {"sets": 3, "reps": 15}, "hips"),
            ("Weights", "standing_calf_raise", {"sets": 3, "reps": 20}, "hips"),
            ("Weights", "wide_grip_row", {"sets": 3, "reps": 10}),
            ("Weights", "leg_extension", {"sets": 3, "reps": 10}),
            ("Weights", "lat_pulldown_overhand", {"sets": 3, "reps": 10}),
            ("Weights", "incline_db_chest_press", {"sets": 2, "reps": 10}),
            ("Weights", "reverse_pec_deck", {"sets": 3, "reps": 15}),
            ("Weights", "leg_press", {"sets": 3, "reps": 10}),
            ("Weights", "diagonal_cable", {"sets": 2, "reps": 10}),
            ("Weights", "db_hammer_curls", {"sets": 2, "reps": 10}),
            ("Weights", "rotary_torso", {"sets": 3, "reps": 10}),
            ("Outro Cardio", "stairmaster", {"duration_min": 10}),
        ],
    },
    {
        "id": "marv-b",
        "name": "Workout B",
        "person": "marv",
        "items": [
            ("Intro Cardio", "treadmill_warmup", {"duration_min": 5}),
            *MARV_CORE,
            ("Weights", "hip_abduction", {"sets": 3, "reps": 15}, "hips"),
            ("Weights", "standing_calf_raise", {"sets": 3, "reps": 20}, "hips"),
            ("Weights", "one_arm_cable_row", {"sets": 3, "reps": 10}),
            ("Weights", "leg_curls", {"sets": 3, "reps": 10}),
            ("Weights", "lat_pulldown_underhand", {"sets": 3, "reps": 10}),
            ("Weights", "chest_press_elbows_in", {"sets": 2, "reps": 10}),
            ("Weights", "chest_fly", {"sets": 3, "reps": 12}),
            ("Weights", "hip_thrust_machine", {"sets": 3, "reps": 10}),
            ("Weights", "pallof_press", {"sets": 2, "reps": 10}),
            ("Weights", "db_hammer_curls", {"sets": 2, "reps": 10}),
            ("Outro Cardio", "stairmaster", {"duration_min": 10}),
        ],
    },
    # --- KC ---
    {
        "id": "kc-a",
        "name": "Workout A",
        "person": "kc",
        "items": [
            ("Warmup", "treadmill_warmup", {"duration_min": 5}),
            ("Circuit 1 (x2)", "deep_squat_pause_rotations", {"sets": 2, "reps": 10}, "circuit-1"),
            ("Circuit 1 (x2)", "bird_dog", {"sets": 2, "reps": 20}, "circuit-1"),
            ("Circuit 1 (x2)", "side_plank_hip_abduction", {"sets": 2, "reps": 20}, "circuit-1"),
            ("Circuit 1 (x2)", "x_ups", {"sets": 2, "reps": 20}, "circuit-1"),
            ("Circuit 1 (x2)", "standing_calf_raise", {"sets": 2, "reps": 30}, "circuit-1"),
            ("Circuit 2 (x3)", "single_leg_glute_bridge", {"sets": 3, "reps": 15}, "circuit-2"),
            ("Circuit 2 (x3)", "med_ball_cossack_squat", {"sets": 3, "reps": 20}, "circuit-2"),
            ("Circuit 2 (x3)", "med_ball_lateral_bounds", {"sets": 3, "reps": 20}, "circuit-2"),
            ("Circuit 2 (x3)", "plank_hip_dips", {"sets": 3, "reps": 20}, "circuit-2"),
            ("Circuit 3 (x2)", "jumping_lunges", {"sets": 2, "reps": 20}, "circuit-3"),
            ("Circuit 3 (x2)", "kneeling_med_ball_slams", {"sets": 2, "reps": 20}, "circuit-3"),
            ("Circuit 3 (x2)", "straight_leg_toe_hops", {"sets": 2, "reps": 20}, "circuit-3"),
            ("Weights", "hip_abduction", {"sets": 3, "reps": 15}),
            ("Weights", "bb_romanian_deadlift", {"sets": 3, "reps": 10}),
            ("Weights", "bulgarian_split_squat", {"sets": 2, "reps": 10}),
            ("Weights", "one_arm_db_row", {"sets": 2, "reps": 10}),
            ("Weights", "lat_pulldown", {"sets": 3, "reps": 10}),
            ("Weights", "one_arm_db_shoulder_press", {"sets": 2, "reps": 8}),
        ],
    },
    {
        "id": "kc-a-no-neck",
        "name": "Workout A - No Neck",
        "person": "kc",
        "items": [
            ("Warmup", "treadmill_warmup", {"duration_min": 5}),
            ("Circuit 1 (x2)", "deep_squat_pause_rotations", {"sets": 2, "reps": 10}, "circuit-1"),
            ("Circuit 1 (x2)", "bird_dog", {"sets": 2, "reps": 20}, "circuit-1"),
            ("Circuit 1 (x2)", "side_plank_hip_abduction", {"sets": 2, "reps": 20}, "circuit-1"),
            ("Circuit 1 (x2)", "bicycle_crunch", {"sets": 2, "reps": 20}, "circuit-1"),
            ("Circuit 1 (x2)", "standing_calf_raise", {"sets": 2, "reps": 30}, "circuit-1"),
            ("Circuit 2 (x3)", "single_leg_glute_bridge", {"sets": 3, "reps": 15}, "circuit-2"),
            ("Circuit 2 (x3)", "med_ball_cossack_squat", {"sets": 3, "reps": 20}, "circuit-2"),
            ("Circuit 2 (x3)", "med_ball_lateral_bounds", {"sets": 3, "reps": 20}, "circuit-2"),
            ("Circuit 2 (x3)", "plank_hip_dips", {"sets": 3, "reps": 20}, "circuit-2"),
            ("Circuit 3 (x2)", "jumping_lunges", {"sets": 2, "reps": 20}, "circuit-3"),
            ("Circuit 3 (x2)", "kneeling_med_ball_slams", {"sets": 2, "reps": 20}, "circuit-3"),
            ("Circuit 3 (x2)", "straight_leg_toe_hops", {"sets": 2, "reps": 20}, "circuit-3"),
            ("Weights", "hip_abduction", {"sets": 3, "reps": 15}),
            ("Weights", "staggered_stance_db_rdl", {"sets": 3, "reps": 10}),
            ("Weights", "bulgarian_split_squat", {"sets": 2, "reps": 10}),
            ("Weights", "one_arm_db_row", {"sets": 2, "reps": 10}),
            ("Weights", "wide_grip_row", {"sets": 3, "reps": 10}),
            ("Weights", "reverse_pec_deck", {"sets": 3, "reps": 15}),
        ],
    },
    {
        "id": "kc-b",
        "name": "Workout B",
        "person": "kc",
        "items": [
            ("Warmup", "treadmill_warmup", {"duration_min": 5}),
            ("Circuit (x2)", "wide_pause_squat_frog_pumps", {"sets": 2, "reps": 10}, "circuit"),
            ("Circuit (x2)", "bird_dog", {"sets": 2, "reps": 20}, "circuit"),
            ("Circuit (x2)", "band_side_plank_clamshell", {"sets": 2, "reps": 15}, "circuit"),
            ("Circuit (x2)", "band_glute_bridge", {"sets": 2, "reps": 20}, "circuit"),
            ("Circuit (x2)", "v_ups", {"sets": 2, "reps": 20}, "circuit"),
            ("Circuit (x2)", "plank_get_ups", {"sets": 2, "reps": 20}, "circuit"),
            ("Circuit (x2)", "standing_calf_raise", {"sets": 2, "reps": 30}, "circuit"),
            ("Weights", "hip_thrust_machine", {"sets": 3, "reps": 10}),
            ("Weights", "leg_press", {"sets": 3, "reps": 10}),
            ("Weights", "walking_lunges", {"sets": 2, "reps": 20}),
            ("Weights", "power_squat_machine", {"sets": 3, "reps": 10}),
            ("Weights", "one_arm_cable_row", {"sets": 2, "reps": 10}),
            ("Weights", "close_grip_cable_row", {"sets": 2, "reps": 10}),
            ("Weights", "reverse_pec_deck", {"sets": 3, "reps": 15}),
            ("Weights", "barbell_bench_press", {"sets": 5, "reps": 5}),
            ("Weights", "incline_db_chest_press", {"sets": 2, "reps": 10}),
            ("Weights", "lat_pulldown_underhand", {"sets": 2, "reps": 12}),
            ("Weights", "cable_crunches", {"sets": 2, "reps": 20}),
        ],
    },
    {
        "id": "kc-b-no-neck",
        "name": "Workout B - No Neck",
        "person": "kc",
        "items": [
            ("Warmup", "treadmill_warmup", {"duration_min": 5}),
            ("Circuit (x2)", "wide_pause_squat_frog_pumps", {"sets": 2, "reps": 10}, "circuit"),
            ("Circuit (x2)", "bird_dog", {"sets": 2, "reps": 20}, "circuit"),
            ("Circuit (x2)", "band_side_plank_clamshell", {"sets": 2, "reps": 15}, "circuit"),
            ("Circuit (x2)", "band_glute_bridge", {"sets": 2, "reps": 20}, "circuit"),
            ("Circuit (x2)", "sit_up", {"sets": 2, "reps": 20}, "circuit"),
            ("Circuit (x2)", "plank_get_ups", {"sets": 2, "reps": 20}, "circuit"),
            ("Circuit (x2)", "standing_calf_raise", {"sets": 2, "reps": 30}, "circuit"),
            ("Weights", "hip_thrust_machine", {"sets": 3, "reps": 10}),
            ("Weights", "leg_press", {"sets": 3, "reps": 10}),
            ("Weights", "walking_lunges", {"sets": 2, "reps": 20}),
            ("Weights", "power_squat_machine", {"sets": 3, "reps": 10}),
            ("Weights", "one_arm_cable_row", {"sets": 2, "reps": 10}),
            ("Weights", "wide_grip_row", {"sets": 2, "reps": 10}),
            ("Weights", "reverse_pec_deck", {"sets": 3, "reps": 15}),
            ("Weights", "barbell_bench_press", {"sets": 5, "reps": 5}),
            ("Weights", "incline_db_chest_press", {"sets": 2, "reps": 10}),
            ("Weights", "lat_pullover", {"sets": 2, "reps": 12}),
            ("Weights", "cable_crunches", {"sets": 2, "reps": 20}),
        ],
    },
]


def seed_workouts(db):
    added, updated = 0, 0
    for data in WORKOUTS:
        items = [
            WorkoutItem(
                exercise_id=raw[1],
                section=raw[0],
                position=i,
                target=raw[2],
                superset=raw[3] if len(raw) > 3 else None,
            )
            for i, raw in enumerate(data["items"])
        ]
        existing = db.get(Workout, data["id"])
        if existing:
            # Plans are hardcoded content: seed is the source of truth,
            # so replace the item list on every deploy.
            existing.name = data["name"]
            existing.person = data.get("person", "")
            existing.items = items
            updated += 1
            continue
        db.add(
            Workout(
                id=data["id"],
                name=data["name"],
                person=data.get("person", ""),
                items=items,
            )
        )
        added += 1
    print(f"Seeded {added} workouts ({updated} updated).")


def seed_people(db):
    added, updated = 0, 0
    for data in PEOPLE:
        existing = db.get(Person, data["id"])
        if existing:
            for field, value in data.items():
                setattr(existing, field, value)
            updated += 1
            continue
        db.add(Person(**data))
        added += 1
    print(f"Seeded {added} people ({updated} updated).")


def seed():
    init_db()
    db = SessionLocal()
    seed_people(db)
    added, updated = 0, 0
    for data in EXERCISES:
        existing = db.get(Exercise, data["id"])
        if existing:
            for field, value in data.items():
                setattr(existing, field, value)
            updated += 1
            continue
        db.add(Exercise(**data))
        added += 1
    print(f"Seeded {added} exercises ({updated} updated).")
    seed_workouts(db)
    db.commit()
    db.close()


if __name__ == "__main__":
    seed()
