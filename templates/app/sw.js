// Service worker de FoodBridge. Solo hace una cosa: si no hay internet,
// enseña la página "Sin conexión" en lugar del error del navegador.
// No guarda datos de los lotes: siempre se ve la información real del servidor.
var CACHE = "foodbridge-v2";
var SIN_CONEXION = "/app/sin-conexion/";

self.addEventListener("install", function (e) {
  e.waitUntil(caches.open(CACHE).then(function (c) { return c.add(SIN_CONEXION); }));
  self.skipWaiting();
});

self.addEventListener("activate", function (e) {
  e.waitUntil(caches.keys().then(function (claves) {
    return Promise.all(claves.filter(function (k) { return k !== CACHE; }).map(function (k) { return caches.delete(k); }));
  }));
  self.clients.claim();
});

self.addEventListener("fetch", function (e) {
  // Solo páginas normales (GET). Los formularios (Acceder, publicar, PIN…) van directos al servidor:
  // si el service worker los reenviara, Safari puede perder datos y Django lo rechaza (error CSRF 403).
  if (e.request.mode !== "navigate" || e.request.method !== "GET") return;
  e.respondWith(fetch(e.request).catch(function () { return caches.match(SIN_CONEXION); }));
});
