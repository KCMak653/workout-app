import { el, topbar } from './dom.js';
import { getWorkout } from '../workouts/index.js';
import { summarizeEntry, formatDate } from './format.js';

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
          .map((id) => workout?.exercises[id]?.name)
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
        const exercise = workout?.exercises[id];
        if (!exercise) continue;
        const entry = session.entries[id];
        // In history a recorded entry IS a completed one — there are no
        // done flags stored, existence means done.
        root.append(
          el('div', { class: 'exercise-row readonly' + (block.type === 'superset' ? ' in-superset' : '') }, [
            el('span', {
              class: 'name',
              text: (entry ? '✓ ' : '') + exercise.name,
            }),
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
