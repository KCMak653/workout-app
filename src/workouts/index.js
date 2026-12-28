// Loads the workout plans from the backend (/api/workouts), adapting the
// resolved plan shape into what the screens use. If the API is unreachable
// the app has no plans — the backend serves both, so they live and die together.

export const WORKOUTS = [];

export function getWorkout(id) {
  return WORKOUTS.find((w) => w.id === id) ?? null;
}

export async function loadWorkouts() {
  try {
    const list = await fetch('/api/workouts').then((r) => {
      if (!r.ok) throw new Error(`API ${r.status}`);
      return r.json();
    });
    const plans = await Promise.all(
      list.map((w) =>
        fetch(`/api/workouts/${w.id}`).then((r) => {
          if (!r.ok) throw new Error(`API ${r.status}`);
          return r.json();
        }),
      ),
    );
    WORKOUTS.length = 0;
    WORKOUTS.push(...plans.map(adaptPlan));
  } catch (err) {
    console.error('Could not load workouts from the API:', err);
  }
}

// Backend plan:  { id, name, sections: [{ name, exercises: [{id, name, kind,
//                  instructions, unilateral, target}] }] }
// Frontend plan: { id, name, exercises: {<id>: {...}}, sections: [{id, name,
//                  exercise_ids: [...]}] }
function adaptPlan(plan) {
  const exercises = {};
  const sections = plan.sections.map((section, i) => {
    const exercise_ids = [];
    for (const ex of section.exercises) {
      exercises[ex.id] = {
        kind: ex.kind,
        name: ex.name,
        instructions: ex.instructions,
        unilateral: ex.unilateral,
        target: ex.target,
      };
      exercise_ids.push(ex.id);
    }
    return { id: `section-${i}`, name: section.name, exercise_ids };
  });
  return { id: plan.id, name: plan.name, exercises, sections };
}
