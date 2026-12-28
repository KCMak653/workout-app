// Swap picker: a shortlist of library strength exercises that can stand in
// for a plan exercise, today only. No search, no ranking, no show-all —
// just strength exercises with overlapping muscle_groups, minus anything
// already in today's plan (entries are keyed by exercise_id, so duplicates
// would collide).

import { el, topbar } from './dom.js';
import { getWorkout } from '../workouts/index.js';
import { LIBRARY, loadLibrary, getLibraryExercise, slotExercise } from '../library.js';
import { swapExercise } from '../repo.js';

export function renderSwap(root, app) {
  const session = app.state.session;
  const originalId = app.state.swapFor;
  const back = app.state.swapBack ?? 'exercise';
  const workout = getWorkout(session.template_id);
  // Title shows the exercise as the user sees it: the substitute's name if
  // this slot was already swapped, else the plan exercise's.
  const effective = slotExercise(workout, session, originalId);

  root.append(topbar(`Swap: ${effective?.name ?? originalId}`, () => app.go(back)));

  // Exclusion set: everything in today's plan + substitutes already in use.
  const inPlan = new Set();
  for (const section of workout?.sections ?? []) {
    for (const block of section.blocks) {
      for (const id of block.exercise_ids) inPlan.add(id);
    }
  }
  for (const sub of Object.values(session.substitutions ?? {})) inPlan.add(sub);

  const groups = getLibraryExercise(originalId)?.muscle_groups ?? [];
  const candidates = LIBRARY.filter(
    (e) =>
      e.id !== originalId &&
      !inPlan.has(e.id) &&
      (e.muscle_groups ?? []).some((g) => groups.includes(g)),
  );

  if (LIBRARY.length === 0) {
    root.append(
      el('p', {
        class: 'note',
        text: 'Exercise list unavailable — check your connection and reopen this screen.',
      }),
    );
    // Retry in the background; re-render if the library arrives.
    loadLibrary().then(() => {
      if (app.state.screen === 'swap') app.render();
    });
    return;
  }

  if (candidates.length === 0) {
    root.append(el('p', { class: 'note', text: 'No similar exercises available to swap in.' }));
    return;
  }

  for (const ex of candidates) {
    root.append(
      el(
        'button',
        {
          class: 'exercise-row',
          onclick: () => {
            swapExercise(session, originalId, ex.id);
            app.go(back);
          },
        },
        [
          el('span', { class: 'name', text: ex.name }),
          el('span', { class: 'sub', text: (ex.muscle_groups ?? []).join(' · ') }),
        ],
      ),
    );
  }
}
