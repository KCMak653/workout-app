import { el, topbar } from './dom.js';
import { pokeTravis } from './travis.js';
import { getWorkout } from '../workouts/index.js';
import { formatTarget } from './format.js';
import { finishSession } from '../repo.js';
import { slotExercise } from '../library.js';

export function renderWorkout(root, app) {
  const session = app.state.session;
  const workout = getWorkout(session.template_id);

  root.append(topbar(workout.name, () => app.go('choose')));

  for (const section of workout.sections) {
    root.append(el('h2', { text: section.name }));
    for (const block of section.blocks) {
      // Render plan ⊕ substitutions: names/flags follow the effective
      // (possibly swapped-in) exercise; targets stay the plan's.
      if (block.type === 'superset') {
        const slots = block.exercise_ids.map((id) => slotExercise(workout, session, id));
        const done = slots.every((ex) => ex && session.entries[ex.id]?.done === true);
        const names = slots
          .map((ex) => ex?.name)
          .filter(Boolean)
          .join(' + ');
        root.append(
          el(
            'button',
            {
              class: 'exercise-row' + (done ? ' done' : ''),
              onclick: () => app.go('superset', { superset: { ...block, sectionName: section.name } }),
            },
            [
              el('span', { class: 'name', text: (done ? '✓ ' : '') + names }),
              el('span', { class: 'sub', text: `${block.rounds} rounds · superset` }),
            ],
          ),
        );
        continue;
      }
      const id = block.exercise_ids[0];
      const exercise = slotExercise(workout, session, id);
      const done = session.entries[exercise.id]?.done === true;
      root.append(
        el(
          'button',
          {
            class: 'exercise-row' + (done ? ' done' : ''),
            onclick: () => app.go('exercise', { exerciseId: id }),
          },
          [
            el('span', { class: 'name', text: (done ? '✓ ' : '') + exercise.name }),
            el('span', { class: 'sub', text: formatTarget(exercise) }),
          ],
        ),
      );
    }
  }

  root.append(
    el('div', { class: 'footer-actions' }, [
      el('button', {
        class: 'btn',
        text: '🎉 Done — finish workout',
        onclick: () => {
          finishSession(session);
          pokeTravis();
          app.go('home');
        },
      }),
    ]),
  );
}
