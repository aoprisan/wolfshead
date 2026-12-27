// Offline play. tools/site.py fills in VERSION and FILES when the site is built; unbuilt (just serve) this worker does nothing.
const VERSION = '', FILES = [], NAME = 'wolfshead-' + VERSION;
if (VERSION) {
  // no-cache: ask the server about each file, so unchanged ones are not downloaded again and no stale one slips in.
  addEventListener('install', e => e.waitUntil(caches.open(NAME).then(c => c.addAll(FILES.map(f => new Request(f, { cache: 'no-cache' }))))));
  // Other projects share this origin on github.io: only touch our own caches.
  addEventListener('activate', e => e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k.startsWith('wolfshead-') && k != NAME).map(k => caches.delete(k)))).then(() => clients.claim())));
  addEventListener('fetch', e => {
    if (e.request.method != 'GET' || !e.request.url.startsWith(registration.scope)) return;
    const u = new URL(e.request.url), home = new URL(registration.scope).pathname; // the page is stored once, as ./
    const k = u.pathname == home + 'index.html' ? registration.scope : e.request;
    e.respondWith(caches.open(NAME).then(c => c.match(k, { ignoreSearch: true, ignoreVary: true })).then(r => r || fetch(e.request)));
  });
}
