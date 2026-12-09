// Service worker de FoodBridge. Solo hace una cosa: si no hay internet,
// enseña la página "Sin conexión" en lugar del error del navegador.
// No guarda datos de los lotes: siempre se ve la información real del servidor.
var CACHE = "foodbridge-v1";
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
  if (e.request.mode !== "navigate") return;  // fotos, estilos, etc.: como siempre
  e.respondWith(fetch(e.request).catch(function () { return caches.match(SIN_CONEXION); }));
});
