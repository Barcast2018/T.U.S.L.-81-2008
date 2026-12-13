// TU 81/08 tascabile - service worker
// Per pubblicare una nuova versione (testo o app) basta cambiare VERSION.
// Le immagini (pagine originali, Accordo, icone) stanno in una cache separata che sopravvive agli aggiornamenti:
// cambiare ASSETS solo se si modifica un'immagine già esistente con lo stesso nome.
const VERSION = 'tu81-1.10.1';
const ASSETS = 'tu81-assets-1';
const CORE = ['./', 'index.html', 'data.json', 'formazione.json', 'ateco.json', 'checklist.json', 'appidx.json', 'appdoc.json', 'norme.json', 'manifest.webmanifest'];
const STATIC = ['icons/icon-192.png', 'icons/icon-512.png', 'icons/apple-touch-icon.png',
  'img/tab-cerca.png', 'img/tab-articoli.png', 'img/tab-allegati.png', 'img/tab-strumenti.png', 'img/tab-sopralluoghi.png',
  'img/g/articoli.png', 'img/g/allegati.png', 'img/g/sopralluogo.png', 'img/g/interpelli.png', 'img/g/sospensione.png', 'img/g/formazione.png', 'img/g/ateco.png', 'img/g/impresa.png', 'img/g/preferiti.png', 'img/g/impostazioni.png', 'img/g/norme.png',
  'img/ill/checklist.webp', 'img/ill/lente.webp', 'img/ill/cantiere.webp', 'img/ill/libro.webp', 'img/ill/stella.webp', 'img/ill/telefono.webp', 'img/ill/documenti.webp', 'vendor/jspdf-2.5.2.umd.min.js'];

// scarica in parallelo (max n alla volta)
async function pool(list, n, fn) { let i = 0; await Promise.all(Array.from({length: n}, async () => { while (i < list.length) { const x = list[i++]; try { await fn(x); } catch (err) {} } })); }

self.addEventListener('install', e => {
  e.waitUntil((async () => {
    const c = await caches.open(VERSION);
    // testi e dati: sempre aggiornati (richiesta condizionata: se il file non è cambiato il server risponde 304)
    await Promise.all(CORE.map(async u => { const r = await fetch(u, {cache: 'no-cache'}); if (!r.ok) throw new Error(u + ' ' + r.status); await c.put(u, r); }));
    // immagini: si riusano quelle già salvate (anche da versioni precedenti), si scaricano solo le mancanti
    const a = await caches.open(ASSETS);
    const list = STATIC.slice();
    try {
      const d = await (await c.match('data.json')).json();
      for (const [pn, ext] of Object.entries(d.meta.pg || {})) list.push(`pg/${pn}.${ext}`);
    } catch (err) {}
    for (let p = 1; p <= 136; p++) list.push(`asr/${p}.png`);
    await pool(list, 8, async u => {
      if (await a.match(u)) return;
      const old = await caches.match(u, {ignoreSearch: true});
      if (old) { await a.put(u, old); return; }
      const r = await fetch(u); if (r.ok) await a.put(u, r);
    });
  })());
});
self.addEventListener('activate', e => {
  e.waitUntil((async () => {
    for (const k of await caches.keys()) if (k !== VERSION && k !== ASSETS) await caches.delete(k);
    await self.clients.claim();
  })());
});
self.addEventListener('message', e => { if (e.data === 'skip') self.skipWaiting(); });
self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  if (url.origin !== location.origin) return;
  if (url.pathname.endsWith('/sw.js')) return;   // controllo della versione: sempre dalla rete
  e.respondWith((async () => {
    const c = await caches.open(VERSION), a = await caches.open(ASSETS);
    const hit = await c.match(req, {ignoreSearch: true}) || await a.match(req, {ignoreSearch: true}) || (req.mode === 'navigate' ? await c.match('index.html') : null);
    if (hit) return hit;
    try {
      const res = await fetch(req);
      if (res.ok) (/\/(pg|asr|img|icons|circ)\//.test(url.pathname) ? a : c).put(req, res.clone());
      return res;
    } catch (err) {
      return new Response('Offline', {status: 503});
    }
  })());
});
