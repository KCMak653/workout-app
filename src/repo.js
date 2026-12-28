// Queries over saved workouts. The UI depends on these functions, not on
// where the data lives.
//
// History (finished exercises) goes through a pluggable HISTORY STORE:
// any object with { loadRows(), appendRows(rows) }. Today it's localStorage;
// later it's an API client — swap with setHistoryStore() and nothing else
// in the app changes. The row schema is the contract:
//   { session_id, exercise_id, date, template_id, payload }
// A row's existence means "done" — no done flags in history.

import { load, save } from './storage.js';

// --- the swappable history store (default: localStorage) ---

// An entry only counts as history if it holds at least one real value.
// (Superset Done marks the whole group done — including untouched,
// all-null entries. Those are not history.)
export function entryHasData(entry) {
  if (!entry) return false;
  if (entry.sets) {
    return entry.sets.some((s) => s.reps != null || s.seconds != null || s.weight != null);
  }
  return entry.duration_min != null || entry.incline != null || entry.pace != null;
}

const localStore = {
  loadRows() {
    return load().entries ?? [];
  },
  appendRows(rows) {
    const data = load();
    data.entries = [...(data.entries ?? []), ...rows];
    save(data);
  },
};

let historyStore = localStore;

export function setHistoryStore(store) {
  historyStore = store;
}

// --- settings ---

export function getUnit() {
  return load().settings?.unit ?? 'lb';
}

// --- active session (client-side; not history until finished) ---

export function startSession(templateId) {
  return {
    id: makeId(),
    date: new Date().toISOString(),
    template_id: templateId,
    entries: {},
  };
}

export function saveSession(session) {
  const data = load();
  data.active_sessions = data.active_sessions ?? [];
  const i = data.active_sessions.findIndex((s) => s.id === session.id);
  if (i >= 0) data.active_sessions[i] = session;
  else data.active_sessions.push(session);
  save(data);
}

// Finish a workout: done exercises become history rows (done flags
// stripped — a row's existence IS the done), the active session closes.
export function finishSession(session) {
  const rows = [];
  for (const [exercise_id, entry] of Object.entries(session.entries ?? {})) {
    if (entry?.done !== true || !entryHasData(entry)) continue;
    const payload = { ...entry };
    delete payload.done;
    rows.push({
      session_id: session.id,
      exercise_id,
      date: session.date,
      template_id: session.template_id,
      payload,
    });
  }
  historyStore.appendRows(rows);

  const data = load();
  data.active_sessions = (data.active_sessions ?? []).filter((s) => s.id !== session.id);
  save(data);
}

// --- history queries (via the store) ---

// Finished workouts, newest first, shaped like sessions for the screens.
export function getCompletedSessions() {
  const byId = new Map();
  for (const row of historyStore.loadRows()) {
    if (!entryHasData(row.payload)) continue; // skip legacy empty junk
    let s = byId.get(row.session_id);
    if (!s) {
      s = {
        id: row.session_id,
        date: row.date,
        template_id: row.template_id,
        entries: {},
        done: true,
      };
      byId.set(row.session_id, s);
    }
    s.entries[row.exercise_id] = row.payload;
  }
  return [...byId.values()].sort((a, b) => new Date(b.date) - new Date(a.date));
}

// Most recent previous entry for an exercise, ignoring the session in progress.
export function getPreviousEntry(exerciseId, excludeSessionId) {
  const rows = historyStore
    .loadRows()
    .filter(
      (r) =>
        r.exercise_id === exerciseId &&
        r.session_id !== excludeSessionId &&
        entryHasData(r.payload),
    )
    .sort((a, b) => new Date(b.date) - new Date(a.date));
  return rows[0]?.payload ?? null;
}

function makeId() {
  return Math.random().toString(36).slice(2, 10) + Date.now().toString(36);
}
