// Bootstrap + a very small screen router.

import { renderHome } from './home.js';
import { renderChoose } from './choose.js';
import { renderWorkout } from './workout.js';
import { renderExercise } from './exercise.js';
import { renderSuperset } from './superset.js';
import { renderSwap } from './swap.js';
import { renderPrevious } from './previous.js';
import { renderSession } from './session.js';
import { mountTravis } from './travis.js';
import { loadWorkouts } from '../workouts/index.js';
import { loadLibrary } from '../library.js';
import { setHistoryStore } from '../repo.js';
import { makeApiStore, syncHistory } from '../api-store.js';

export const app = {
  state: {
    screen: 'home',
    session: null,
    pastSession: null,
    exerciseId: null,
    superset: null,
    swapFor: null,
    swapBack: null,
  },

  go(screen, patch = {}) {
    Object.assign(this.state, patch);
    this.state.screen = screen;
    this.render();
    window.scrollTo(0, 0);
  },

  render() {
    const root = document.getElementById('app');
    root.replaceChildren();
    const screens = {
      home: renderHome,
      choose: renderChoose,
      workout: renderWorkout,
      exercise: renderExercise,
      superset: renderSuperset,
      swap: renderSwap,
      previous: renderPrevious,
      session: renderSession,
    };
    (screens[this.state.screen] ?? renderHome)(root, this);
    // Screens with a pinned bottom action bar (Done buttons).
    document.body.classList.toggle(
      'has-footer',
      ['workout', 'exercise', 'superset'].includes(this.state.screen),
    );
  },
};

async function loadConfig() {
  try {
    const cfg = await fetch('/api/config').then((r) => {
      if (!r.ok) throw new Error(`API ${r.status}`);
      return r.json();
    });
    app.state.appName = cfg.name;
    app.state.config = cfg;
    document.title = cfg.name;
    document
      .querySelector('meta[name="apple-mobile-web-app-title"]')
      ?.setAttribute('content', cfg.name);
  } catch (err) {
    console.error('Could not load app config:', err);
  }
}

// History goes through the API-backed store (local cache + offline queue).
setHistoryStore(makeApiStore());

await Promise.all([loadWorkouts(), loadConfig(), loadLibrary()]);
app.render();
mountTravis(app.state.config ?? {});

// Background: upload any pending rows, pull remote history.
syncHistory();

// Offline support (requires HTTPS, so it is a no-op on plain http://localhost).
if ('serviceWorker' in navigator) {
  window.addEventListener('load', () => {
    navigator.serviceWorker.register('./sw.js').catch(() => {});
  });
}
