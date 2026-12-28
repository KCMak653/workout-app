// The ONLY module that touches localStorage. Everything else goes through repo.js.
//
// v3 layout:
//   settings        — app prefs (unit)
//   active_sessions — workouts in progress. Client-side only; entries keep
//                     their per-exercise `done` flags (UI state, not history).
//   entries         — flat history ROWS, one per finished exercise:
//                     { session_id, exercise_id, date, template_id, payload }
//                     A row's existence means "done" — there are no done flags.
//                     This is the canonical schema the future backend shares.

const KEY = 'sandi-workout';

const SCHEMA_VERSION = 3;

function empty() {
  return {
    schema_version: SCHEMA_VERSION,
    settings: { unit: 'lb' },
    active_sessions: [],
    entries: [],
  };
}

export function load() {
  try {
    const raw = localStorage.getItem(KEY);
    if (!raw) return empty();
    return migrate(JSON.parse(raw));
  } catch (err) {
    console.error('Could not read saved workouts:', err);
    return empty();
  }
}

export function save(data) {
  try {
    localStorage.setItem(KEY, JSON.stringify(data));
  } catch (err) {
    console.error('Could not save workouts:', err);
  }
}

// Schema changes are applied here, step by step, keyed off schema_version.
function migrate(data) {
  const version = data.schema_version ?? 0;
  data.settings = data.settings ?? {};

  if (version < 2) data.settings.unit = 'lb'; // v2: global unit changed kg -> lb

  if (version < 3) {
    // v3: finished sessions explode into flat entry rows (only exercises
    // marked done, only from finished sessions). Unfinished sessions move
    // to active_sessions unchanged.
    const rows = [];
    const active = [];
    for (const s of data.sessions ?? []) {
      if (s.done === true) {
        for (const [exercise_id, entry] of Object.entries(s.entries ?? {})) {
          if (entry?.done !== true) continue;
          const payload = { ...entry };
          delete payload.done;
          rows.push({
            session_id: s.id,
            exercise_id,
            date: s.date,
            template_id: s.template_id,
            payload,
          });
        }
      } else {
        active.push(s);
      }
    }
    data.active_sessions = active;
    data.entries = rows;
    delete data.sessions;
  }

  data.schema_version = SCHEMA_VERSION;
  return data;
}
