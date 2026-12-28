// Superset screen: round-by-round recording for a grouped block.
// Round 1 = set 1 of each exercise, round 2 = set 2 of each, ...
// Storage stays per-exercise (entries[id].sets[round]) — only the
// presentation intermingles. Prefill rules mirror the exercise screen.

import { el, topbar } from './dom.js';
import { getWorkout } from '../workouts/index.js';
import { getPreviousEntry, saveSession, getUnit } from '../repo.js';
import { slotExercise } from '../library.js';
import { pokeTravis } from './travis.js';

const num = (value) => (value === '' || value == null ? null : Number(value));

const blankSet = (weight = null) => ({ reps: null, seconds: null, weight });

function blankEntry(exercise, rounds) {
  if (exercise.kind === 'cardio') return { duration_min: null, incline: null, pace: null };
  return { sets: Array.from({ length: rounds }, () => blankSet()) };
}

export function renderSuperset(root, app) {
  const session = app.state.session;
  const block = app.state.superset; // { rounds, exercise_ids, sectionName }
  const workout = getWorkout(session.template_id);
  // Resolve each slot through plan ⊕ substitutions: a swapped member shows
  // and logs as the substitute (entries keyed by the effective exercise id).
  const exercises = block.exercise_ids.map((id) => slotExercise(workout, session, id));
  const unit = getUnit();

  // Prefill per exercise: current session entry, else last time, else blank.
  const entries = {};
  for (const ex of exercises) {
    let entry = session.entries[ex.id];
    if (!entry) {
      const previous = getPreviousEntry(ex.id, session.id);
      entry = previous ? structuredClone(previous) : blankEntry(ex, block.rounds);
      delete entry.done; // completion is per-session, never copied
    }
    if (ex.kind !== 'cardio') {
      while (entry.sets.length < block.rounds) {
        entry.sets.push(blankSet(entry.sets.at(-1)?.weight ?? null));
      }
    }
    entries[ex.id] = entry;
  }

  const commit = () => {
    for (const ex of exercises) session.entries[ex.id] = entries[ex.id];
    saveSession(session);
  };

  const allDone = () => exercises.every((ex) => entries[ex.id].done === true);

  // Rounds grow past the plan if the user adds extras (sets persist per exercise).
  const rounds = Math.max(
    block.rounds,
    ...exercises.map((ex) => entries[ex.id].sets?.length ?? 0),
  );

  root.append(topbar(block.sectionName, () => app.go('workout')));
  root.append(el('p', { class: 'prev', text: `${rounds} rounds — do set 1 of each, then set 2, …` }));

  const field = (label, value, oninput) =>
    el('div', { class: 'field' }, [
      el('label', { text: label }),
      el('input', {
        type: 'number',
        inputmode: 'decimal',
        step: 'any',
        value: value ?? '',
        oninput: (e) => {
          oninput(num(e.target.value));
          commit();
        },
      }),
    ]);

  for (let r = 0; r < rounds; r++) {
    root.append(el('h2', { text: `Round ${r + 1}` }));
    for (const ex of exercises) {
      const entry = entries[ex.id];
      const side = ex.unilateral ? ' (each side)' : '';

      if (ex.kind === 'cardio') {
        if (r > 0) continue; // cardio isn't set-based: show once, in round 1
        root.append(
          el('div', { class: 'superset-ex' }, [
            el('div', { class: 'superset-name', text: ex.name }),
            el('div', { class: 'set-row' }, [
              field('Duration (min)', entry.duration_min, (v) => (entry.duration_min = v)),
              field('Incline', entry.incline, (v) => (entry.incline = v)),
              field('Pace', entry.pace, (v) => (entry.pace = v)),
            ]),
          ]),
        );
        continue;
      }

      const timed = ex.target?.seconds != null;
      const weighted = ex.kind === 'strength';
      const set = entry.sets[r];
      const perSet = timed ? `${ex.target.seconds} sec` : `${ex.target?.reps ?? ''} reps`;
      // Strength members can be swapped for a library exercise, today only.
      const swapBtn =
        workout.exercises[ex.original_id]?.kind === 'strength'
          ? el('button', {
              class: 'btn ghost swap-btn',
              text: '🔁',
              'aria-label': `Swap ${ex.name}`,
              onclick: () => app.go('swap', { swapFor: ex.original_id, swapBack: 'superset' }),
            })
          : null;
      root.append(
        el('div', { class: 'superset-ex' }, [
          el('div', { class: 'superset-name' }, [ex.name + side, swapBtn]),
          el('div', { class: 'superset-target', text: perSet }),
          el('div', { class: 'set-row' }, [
            field(timed ? 'Seconds' : 'Reps', timed ? set.seconds : set.reps, (v) => {
              if (timed) set.seconds = v;
              else set.reps = v;
            }),
            weighted ? field(`Weight (${unit})`, set.weight, (v) => (set.weight = v)) : null,
          ]),
        ]),
      );
    }
  }

  root.append(
    el('button', {
      class: 'btn secondary',
      text: '+ Add Round',
      onclick: () => {
        for (const ex of exercises) {
          if (ex.kind === 'cardio') continue;
          const sets = entries[ex.id].sets;
          sets.push(blankSet(sets.at(-1)?.weight ?? null));
        }
        commit();
        app.render();
      },
    }),
  );

  root.append(
    el('div', { class: 'footer-actions' }, [
      el('button', {
        class: 'btn',
        text: allDone() ? 'Done ✓' : 'Done',
        onclick: () => {
          for (const ex of exercises) entries[ex.id].done = true;
          commit();
          pokeTravis();
          app.go('workout');
        },
      }),
      allDone()
        ? el('button', {
            class: 'btn ghost',
            text: 'Mark as not done',
            onclick: () => {
              for (const ex of exercises) entries[ex.id].done = false;
              commit();
              app.go('workout');
            },
          })
        : null,
    ]),
  );
}
