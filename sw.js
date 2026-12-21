// Afina: permite instalar la app y usarla sin conexión.
// - Los archivos de la app se piden siempre a la red (para tener la última versión) y solo se usa la copia si no hay conexión.
// - Las muestras de instrumentos no cambian nunca: se sirven de la copia en cuanto existe.
const APP = 'afina-app-v1', SAMPLES = 'afina-samples-v1';
const SAMPLE_HOSTS = ['gleitz.github.io', 'tonejs.github.io'];

self.addEventListener('install', e => {
  e.waitUntil(caches.open(APP).then(c => c.addAll(['./', 'manifest.webmanifest', 'icon-192.png', 'icon-512.png'])).then(() => self.skipWaiting()));
});
self.addEventListener('activate', e => e.waitUntil(self.clients.claim()));
self.addEventListener('fetch', e => {
  const req = e.request, url = new URL(req.url);
  if (req.method !== 'GET') return;
  if (SAMPLE_HOSTS.includes(url.hostname)) {
    e.respondWith(caches.open(SAMPLES).then(async c => (await c.match(req)) || fetch(req).then(r => { if (r.ok) c.put(req, r.clone()); return r; })));
  } else if (url.origin === location.origin) {
    e.respondWith(fetch(req).then(r => { if (r.ok) { const copy = r.clone(); caches.open(APP).then(c => c.put(req, copy)); } return r; })
      .catch(() => caches.match(req, { ignoreSearch: true }).then(r => r || caches.match('./'))));
  }
});
