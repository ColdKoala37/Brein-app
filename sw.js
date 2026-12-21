/* Brein: laat de app ook zonder internet openen.
   Alles van deze site haalt de app eerst van het net, net als zonder dit bestand.
   Lukt dat niet, dan neemt hij de kopie die hij de vorige keer bewaarde.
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

const bewaar = (sleutel, res) => {
  if (res && res.status === 200 && res.type === 'basic') {
    const kopie = res.clone();
    caches.open(CACHE).then((c) => c.put(sleutel, kopie)).catch(() => { /* niet bewaard; volgende keer opnieuw */ });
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
  const net = fetch(req).then((res) => bewaar(sleutel, res));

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
