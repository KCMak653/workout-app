// API-backed history store: same { loadRows, appendRows } contract as the
// local store, so repo.js can't tell the difference (see setHistoryStore).
//
// Sync model: localStorage stays the fast, offline-proof path.
//   appendRows -> write locally (synced: false), then try to upload
//   loadRows   -> read locally, always instant
//   syncHistory() (called at boot) -> upload pending rows, pull remote rows
// Rows are keyed by (session_id, exercise_id); uploads are idempotent
// server-side, so retries are always safe. Legacy rows from before the
// backend have no `synced` flag -> they upload on first sync.

import { load, save } from './storage.js';

const rowKey = (r) => `${r.session_id}|${r.exercise_id}`;

const toServerRow = (r) => ({
  session_id: r.session_id,
  exercise_id: r.exercise_id,
  date: r.date,
  template_id: r.template_id,
  payload: r.payload,
  substituted_for: r.substituted_for ?? null,
});

async function flushPending() {
  const data = load();
  const entries = data.entries ?? [];
  const pending = entries.filter((r) => !r.synced);
  if (pending.length === 0) return;
  try {
    const res = await fetch('/api/history/rows', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(pending.map(toServerRow)),
    });
    if (!res.ok) throw new Error(`API ${res.status}`);
  } catch {
    return; // offline or server down — rows stay pending, retried later
  }
  const sent = new Set(pending.map(rowKey));
  const fresh = load();
  for (const row of fresh.entries ?? []) {
    if (sent.has(rowKey(row))) row.synced = true;
  }
  save(fresh);
}

async function pullRemote() {
  let remote;
  try {
    const res = await fetch('/api/history/rows');
    if (!res.ok) throw new Error(`API ${res.status}`);
    remote = await res.json();
  } catch {
    return; // offline — local copy is all we have
  }
  const data = load();
  const entries = data.entries ?? [];
  const byKey = new Map(entries.map((r) => [rowKey(r), r]));
  for (const r of remote) {
    const key = `${r.session_id}|${r.exercise_id}`;
    const existing = byKey.get(key);
    if (!existing) {
      entries.push({ ...r, synced: true });
    } else if (existing.synced) {
      Object.assign(existing, r, { synced: true }); // server wins
    }
    // pending local rows keep their version until uploaded
  }
  data.entries = entries;
  save(data);
}

// Upload anything pending, then pull the server's copy. Fire-and-forget
// from boot; safe to call anytime.
export async function syncHistory() {
  await flushPending();
  await pullRemote();
}

export function makeApiStore() {
  return {
    loadRows() {
      return load().entries ?? [];
    },
    appendRows(rows) {
      const data = load();
      data.entries = [
        ...(data.entries ?? []),
        ...rows.map((r) => ({ ...r, synced: false })),
      ];
      save(data);
      flushPending(); // fire and forget
    },
  };
}
