// Offline-first service worker.
// Bump CACHE_VERSION whenever the precached files change.

const CACHE_VERSION = 'sandi-workout-v22';

const ASSETS = [
  './',
  './index.html',
  './styles.css',
  './manifest.webmanifest',
  './src/storage.js',
  './src/repo.js',
  './src/api-store.js',
  './src/library.js',
  './src/workouts/index.js',
  './src/ui/app.js',
  './src/ui/dom.js',
  './src/ui/format.js',
  './src/ui/home.js',
  './src/ui/choose.js',
  './src/ui/workout.js',
  './src/ui/exercise.js',
  './src/ui/superset.js',
  './src/ui/swap.js',
  './src/ui/previous.js',
  './src/ui/session.js',
  './src/ui/travis.js',
  './icons/icon-192.png',
  './icons/icon-512.png',
  './icons/icon-maskable-512.png',
  './icons/apple-touch-icon-180.png',
  './icons/favicon-32.png',
];

self.addEventListener('install', (event) => {
  event.waitUntil(
    caches
      .open(CACHE_VERSION)
      .then((cache) => cache.addAll(ASSETS))
      .then(() => self.skipWaiting()),
  );
});

self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches
      .keys()
      .then((keys) => Promise.all(keys.filter((k) => k !== CACHE_VERSION).map((k) => caches.delete(k))))
      .then(() => self.clients.claim()),
  );
});

self.addEventListener('fetch', (event) => {
  const req = event.request;
  if (req.method !== 'GET') return;

  const url = new URL(req.url);
  if (url.origin !== self.location.origin) return;

  // API calls: always go to the network, never cached.
  if (url.pathname.startsWith('/api/')) return;

  // App shell + JS modules: network-first so HTML and code always deploy
  // in lockstep (a stale app.js against a new API shape breaks the app).
  // Cache remains the offline fallback.
  if (req.mode === 'navigate' || url.pathname.startsWith('/src/')) {
    const cacheKey = req.mode === 'navigate' ? './index.html' : req;
    event.respondWith(
      fetch(req)
        .then((res) => {
          const copy = res.clone();
          caches.open(CACHE_VERSION).then((cache) => cache.put(cacheKey, copy));
          return res;
        })
        .catch(() => caches.match(cacheKey)),
    );
    return;
  }

  // Other static assets (css, icons): serve cache immediately, refresh in
  // the background.
  event.respondWith(
    caches.match(req).then((cached) => {
      const network = fetch(req)
        .then((res) => {
          if (res && res.ok) {
            const copy = res.clone();
            caches.open(CACHE_VERSION).then((cache) => cache.put(req, copy));
          }
          return res;
        })
        .catch(() => cached);
      return cached || network;
    }),
  );
});
