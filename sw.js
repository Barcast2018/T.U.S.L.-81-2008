// TU 81/08 tascabile - service worker
// Per pubblicare una nuova versione (testo o app) basta cambiare VERSION.
const VERSION = 'tu81-1.5.0';
const CORE = ['./', 'index.html', 'data.json', 'formazione.json', 'ateco.json', 'checklist.json', 'manifest.webmanifest', 'icons/icon-192.png', 'icons/icon-512.png', 'icons/apple-touch-icon.png',
  'img/tab-cerca.png', 'img/tab-articoli.png', 'img/tab-allegati.png', 'img/tab-sanzioni.png', 'img/tab-strumenti.png',
  'img/articoli.png', 'img/allegati.png', 'img/sanzioni.png', 'img/sospensione.png', 'img/termini.png', 'img/preferiti.png', 'img/impostazioni.png', 'img/formazione.png', 'img/ateco.png', 'img/sopralluogo.png'];
self.addEventListener('install', e => {
  e.waitUntil((async () => {
    const c = await caches.open(VERSION);
    await c.addAll(CORE);
    // immagini delle pagine originali (tabelle e figure), elencate in data.json
    try {
      const d = await (await c.match('data.json')).json();
      for (const [pn, ext] of Object.entries(d.meta.pg || {})) { try { await c.add(`pg/${pn}.${ext}`); } catch (err) {} }
    } catch (err) {}
    // pagine dell'Accordo Stato-Regioni 2025
    for (let p = 1; p <= 136; p++) { try { await c.add(`asr/${p}.png`); } catch (err) {} }
  })());
});
self.addEventListener('activate', e => {
  e.waitUntil((async () => {
    for (const k of await caches.keys()) if (k !== VERSION) await caches.delete(k);
    await self.clients.claim();
  })());
});
self.addEventListener('message', e => { if (e.data === 'skip') self.skipWaiting(); });
self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  if (url.origin !== location.origin) return;
  e.respondWith((async () => {
    const c = await caches.open(VERSION);
    const hit = await c.match(req, {ignoreSearch: true}) || (req.mode === 'navigate' ? await c.match('index.html') : null);
    if (hit) return hit;
    try {
      const res = await fetch(req);
      if (res.ok) c.put(req, res.clone());
      return res;
    } catch (err) {
      return new Response('Offline', {status: 503});
    }
  })());
});
