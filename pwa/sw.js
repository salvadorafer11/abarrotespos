// Service worker de la app de la tienda: guarda todo para que abra sin internet.
// Cambia VERSION cuando cambie index.html para que los teléfonos tomen la versión nueva.
const VERSION = "mi-tienda-v1";
const ARCHIVOS = [
  "./",
  "./index.html",
  "./manifest.webmanifest",
  "./datos.json",
  "./iconos/icono-192.png",
  "./iconos/icono-512.png",
  "./iconos/icono-maskable-512.png",
  "./iconos/apple-touch-icon.png",
  "./iconos/favicon-32.png",
];

self.addEventListener("install", (e) => {
  e.waitUntil(caches.open(VERSION).then((c) => c.addAll(ARCHIVOS)).then(() => self.skipWaiting()));
});

self.addEventListener("activate", (e) => {
  e.waitUntil(
    caches.keys()
      .then((ks) => Promise.all(ks.filter((k) => k !== VERSION).map((k) => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener("fetch", (e) => {
  const url = new URL(e.request.url);
  if (e.request.method !== "GET" || url.origin !== location.origin) return;
  // Los datos: primero internet (para tener lo más nuevo); sin internet, la última copia guardada.
  if (url.pathname.endsWith("/datos.json")) {
    e.respondWith(
      fetch(e.request)
        .then((r) => { const copia = r.clone(); caches.open(VERSION).then((c) => c.put("./datos.json", copia)); return r; })
        .catch(() => caches.match("./datos.json"))
    );
    return;
  }
  // La app: primero lo guardado (abre al instante y sin internet).
  e.respondWith(
    caches.match(e.request, { ignoreSearch: true }).then((r) => r || fetch(e.request).catch(() => caches.match("./index.html")))
  );
});
