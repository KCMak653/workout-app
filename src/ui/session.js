import { el, topbar } from './dom.js';
import { getWorkout } from '../workouts/index.js';
import { summarizeEntry, formatDate } from './format.js';
import { slotExercise } from '../library.js';

// Read-only summary of one finished session.
export function renderSession(root, app) {
  const session = app.state.pastSession;
  const workout = getWorkout(session.template_id);

  root.append(topbar(workout?.name ?? 'Workout', () => app.go('previous')));
  root.append(el('p', { class: 'prev', text: formatDate(session.date) }));

  for (const section of workout?.sections ?? []) {
    root.append(el('h2', { text: section.name }));
    for (const block of section.blocks) {
      if (block.type === 'superset') {
        const names = block.exercise_ids
          .map((id) => slotExercise(workout, session, id)?.name)
          .filter(Boolean)
          .join(' + ');
        root.append(
          el('div', { class: 'exercise-row readonly' }, [
            el('span', { class: 'name', text: names }),
            el('span', { class: 'sub', text: `${block.rounds} rounds · superset` }),
          ]),
        );
      }
      for (const id of block.exercise_ids) {
        const exercise = slotExercise(workout, session, id);
        if (!exercise) continue;
        const entry = session.entries[exercise.id];
        // A substituted slot shows the substitute in the original's place.
        const nameChildren =
          exercise.id !== exercise.original_id
            ? [
                (entry ? '✓ ' : '') + exercise.name + ' ',
                el('em', { text: `(for ${workout?.exercises[exercise.original_id]?.name ?? exercise.original_id})` }),
              ]
            : (entry ? '✓ ' : '') + exercise.name;
        // In history a recorded entry IS a completed one — there are no
        // done flags stored, existence means done.
        root.append(
          el('div', { class: 'exercise-row readonly' + (block.type === 'superset' ? ' in-superset' : '') }, [
            el('span', { class: 'name' }, nameChildren),
            el('span', {
              class: 'sub',
              text: entry ? summarizeEntry(entry, exercise) : 'Not recorded',
            }),
          ]),
        );
      }
    }
  }
}
