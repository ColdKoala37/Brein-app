/* Brein: laat de app ook zonder internet openen.
   Lettertypes en icoontjes veranderen nooit onder dezelfde naam; die komen uit de bewaarde kopie, zonder het net te vragen.
   De rest haalt de app eerst van het net. Lukt dat niet, dan neemt hij de kopie die hij de vorige keer bewaarde.
   Verzoeken aan api.github.com raakt dit bestand niet aan; je brein zelf staat in de opslag van de app. */
const CACHE = 'brein-app';
const BASIS = new URL('./', self.location).pathname;
const PAGINA = new URL('./', self.location).href;
const WACHT = 3000;
const SCHIL = [
  './',
  'manifest.webmanifest',
  'voorbeeld.json',
  'fonts/inter-latin-400-normal.woff2',
  'fonts/inter-latin-600-normal.woff2',
  'fonts/inter-latin-700-normal.woff2',
  'fonts/space-grotesk-latin-700-normal.woff2'
];

self.addEventListener('install', (e) => {
  e.waitUntil(caches.open(CACHE)
    .then((c) => c.addAll(SCHIL.map((u) => new Request(u, { cache: 'reload' }))))
    .then(() => self.skipWaiting()));
});

self.addEventListener('activate', (e) => {
  e.waitUntil(caches.keys()
    .then((ks) => Promise.all(ks.filter((k) => k !== CACHE).map((k) => caches.delete(k))))
    .then(() => self.clients.claim()));
});

/* Alleen bewaren wat veranderde: de pagina komt elke tien minuten langs en is bijna altijd dezelfde */
const zelfde = (a, b) => !!a && !!a.headers.get('etag') && a.headers.get('etag') === b.headers.get('etag');
const bewaar = (sleutel, res) => {
  if (res && res.status === 200 && res.type === 'basic') {
    const kopie = res.clone();
    caches.open(CACHE).then((c) => c.match(sleutel).then((oud) => (zelfde(oud, kopie) ? null : c.put(sleutel, kopie)))).catch(() => { /* niet bewaard; volgende keer opnieuw */ });
  }
  return res;
};

self.addEventListener('fetch', (e) => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  if (url.origin !== self.location.origin) return;
  const pagina = url.pathname === BASIS || url.pathname === BASIS + 'index.html';
  const sleutel = pagina ? PAGINA : req;
  const kopie = () => caches.match(sleutel);
  const haal = () => fetch(req).then((res) => bewaar(sleutel, res));

  if (/\.(woff2|png)$/.test(url.pathname)) {
    e.respondWith(kopie().then((r) => r || haal()));
    return;
  }
  const net = haal();
  if (!pagina) {
    e.respondWith(net.catch(() => kopie().then((r) => r || Promise.reject(new Error('Geen verbinding')))));
    return;
  }

  /* Zoekt de app naar een nieuwe versie, dan telt alleen wat het net zegt. Zonder verbinding mislukt dat gewoon. */
  if (req.mode !== 'navigate') {
    e.respondWith(net);
    return;
  }

  /* De pagina openen: wacht hoogstens drie seconden op het net, toon anders de bewaarde kopie */
  e.respondWith(new Promise((klaar, mislukt) => {
    let af = false;
    const geef = (r) => { if (!af) { af = true; klaar(r); } };
    const t = setTimeout(() => { kopie().then((r) => { if (r) geef(r); }); }, WACHT);
    net.then((res) => {
      clearTimeout(t);
      if (res.ok) { geef(res); return; }
      kopie().then((r) => { geef(r || res); });
    }, () => {
      clearTimeout(t);
      kopie().then((r) => {
        if (r) geef(r);
        else if (!af) { af = true; mislukt(new Error('Geen verbinding')); }
      });
    });
  }));
});

/* Meldingen. Het bericht heeft de vorm van Declarative Web Push (web_push 8030), zodat nieuwere iPhones het ook zonder dit bestand tonen.
   Er moet altijd een melding verschijnen: anders trekt de iPhone het abonnement in. */
self.addEventListener('push', (e) => {
  let n = {};
  try { n = e.data.json().notification || {}; } catch (err) { /* onleesbaar: toon een algemene melding */ }
  const teller = +n.app_badge || 0;
  e.waitUntil(Promise.all([
    self.registration.showNotification(n.title || 'Brein', { body: n.body || 'Er is iets aan de beurt.', lang: 'nl', icon: 'icoon-192.png?v=3', data: { url: n.navigate || '' } }),
    caches.open(CACHE).then((c) => c.put('laatste-melding', new Response(String(Date.now())))).catch(() => { /* alleen voor de instellingen */ }),
    teller && self.navigator.setAppBadge ? self.navigator.setAppBadge(teller).catch(() => { /* geen teller op het icoon */ }) : null
  ]));
});

/* Tik op een melding: open Brein op de juiste plek. Alleen adressen van de app zelf tellen. */
self.addEventListener('notificationclick', (e) => {
  e.notification.close();
  const url = String((e.notification.data && e.notification.data.url) || '');
  const plek = url.indexOf(PAGINA + '#') === 0 ? url.slice(PAGINA.length) : '#nu';
  e.waitUntil(self.clients.matchAll({ type: 'window', includeUncontrolled: true }).then((ks) => {
    const k = ks.find((x) => x.url.indexOf(PAGINA) === 0);
    if (!k) return self.clients.openWindow(PAGINA + plek);
    k.postMessage({ ga: plek });
    return k.focus();
  }));
});
