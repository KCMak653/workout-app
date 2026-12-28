// The exercise library (strength exercises from /api/exercises), used to
// resolve substitutes picked mid-workout. Plans only carry their own
// exercises, so a substitute's name/instructions/etc. come from here.
//
// Cached in localStorage so history can render substitute names offline.

import { load, save } from './storage.js';

export const LIBRARY = [];

export async function loadLibrary() {
  try {
    const list = await fetch('/api/exercises?kind=strength').then((r) => {
      if (!r.ok) throw new Error(`API ${r.status}`);
      return r.json();
    });
    LIBRARY.length = 0;
    LIBRARY.push(...list);
    const data = load();
    data.library = list;
    save(data);
  } catch (err) {
    console.error('Could not load the exercise library:', err);
    // Offline: fall back to the last cached copy.
    LIBRARY.length = 0;
    LIBRARY.push(...(load().library ?? []));
  }
}

export function getLibraryExercise(id) {
  return LIBRARY.find((e) => e.id === id) ?? (load().library ?? []).find((e) => e.id === id) ?? null;
}

// Resolve a plan slot to the exercise actually shown/logged today:
// plan ⊕ substitutions. The substitute keeps the ORIGINAL's prescription
// (target) — swapping is exercise-only, sets/reps are unchanged.
// Returns { id: <effective id>, original_id: <plan id>, ...exercise fields }.
export function slotExercise(workout, session, slotId) {
  const original = workout?.exercises[slotId];
  if (!original) return null;
  const effId = session?.substitutions?.[slotId] ?? slotId;
  if (effId === slotId) return { id: slotId, original_id: slotId, ...original };
  const sub = getLibraryExercise(effId);
  if (!sub) return { id: slotId, original_id: slotId, ...original };
  return { id: effId, original_id: slotId, ...sub, target: original.target };
}
