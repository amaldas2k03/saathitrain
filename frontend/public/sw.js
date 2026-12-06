// SaathiTrain service worker: makes lessons readable offline.
//
// - Static assets (hashed JS/CSS, fonts, icons): cache-first.
// - Pages and course API reads (modules, lessons): network-first, falling back to the last
//   cached copy. So any lesson a trainee has opened online can be re-read offline.
// - Everything else (auth, quizzes, role-play, supervisor data) is never cached.
// shortcut: only previously visited lessons work offline, add "download module" precaching if needed.

const VERSION = "v1";
const STATIC = `saathi-static-${VERSION}`;
const PAGES = `saathi-pages-${VERSION}`;
const API = "saathi-api"; // cleared on logout by the app (it holds per-user progress)
const KEEP = [STATIC, PAGES, API];

const COURSE_API = /\/api\/v1\/(modules(\/\d+)?|lessons\/\d+)$/;
const STATIC_PATH = /^\/_next\/static\/|\.(?:svg|png|ico|woff2?)$/;

self.addEventListener("install", () => self.skipWaiting());

self.addEventListener("activate", (event) => {
  event.waitUntil(
    caches
      .keys()
      .then((keys) => Promise.all(keys.filter((k) => !KEEP.includes(k)).map((k) => caches.delete(k))))
      .then(() => self.clients.claim()),
  );
});

self.addEventListener("fetch", (event) => {
  const req = event.request;
  if (req.method !== "GET") return;
  const url = new URL(req.url);

  if (COURSE_API.test(url.pathname)) {
    event.respondWith(networkFirst(req, API));
  } else if (url.origin !== self.location.origin) {
    return;
  } else if (STATIC_PATH.test(url.pathname)) {
    event.respondWith(cacheFirst(req));
  } else if (req.mode === "navigate" || req.headers.get("RSC") === "1") {
    event.respondWith(networkFirst(req, PAGES));
  }
});

async function networkFirst(req, cacheName) {
  const cache = await caches.open(cacheName);
  try {
    const res = await fetch(req);
    if (res.ok) cache.put(req, res.clone());
    return res;
  } catch (err) {
    const cached = await cache.match(req);
    if (cached) return cached;
    throw err;
  }
}

async function cacheFirst(req) {
  const cache = await caches.open(STATIC);
  const cached = await cache.match(req);
  if (cached) return cached;
  const res = await fetch(req);
  if (res.ok) cache.put(req, res.clone());
  return res;
}
