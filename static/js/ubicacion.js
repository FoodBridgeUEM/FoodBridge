/*
  FoodBridge · lugar de recogida al publicar un lote
  --------------------------------------------------
  Al abrir "Publicar lote", el móvil pide permiso para usar la ubicación (GPS).
  Si dices que sí, el lote se guarda con el punto donde estás (p. ej., la tienda desde la que publicas)
  y con su dirección, sacada de OpenStreetMap. Así la entidad lo ve en el mapa en ese sitio.
  Si no hay permiso o no hay GPS, se usa la dirección de la tienda (como siempre).
*/
(function () {
  "use strict";
  var caja = document.getElementById("ubicacion-lote");
  if (!caja) return;
  var $ = function (id) { return document.getElementById(id); };
  var lat = caja.querySelector("[name=latitud]"), lon = caja.querySelector("[name=longitud]");
  var dir = caja.querySelector("[name=direccion_recogida]");
  var texto = $("ubic-texto"), botonUsar = $("ubic-usar"), botonTienda = $("ubic-tienda"), cajaMapa = $("ubic-mapa");
  var mapa = null, marca = null;

  function verEnMapa(la, lo) {
    if (!window.L) return;
    cajaMapa.hidden = false;
    if (!mapa) {
      mapa = L.map(cajaMapa, { scrollWheelZoom: false, dragging: false, zoomControl: false, attributionControl: true });
      L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
        maxZoom: 19, referrerPolicy: "strict-origin-when-cross-origin",
        attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
      }).addTo(mapa);
      mapa.attributionControl.setPrefix(false);
    }
    var icono = L.divIcon({ className: "pin-mapa", html: "<span></span>", iconSize: [34, 34], iconAnchor: [17, 17] });
    if (marca) marca.setLatLng([la, lo]); else marca = L.marker([la, lo], { icon: icono, keyboard: false }).addTo(mapa);
    mapa.setView([la, lo], 17);
    setTimeout(function () { mapa.invalidateSize(); }, 50);
  }

  function usarTienda() {
    lat.value = ""; lon.value = ""; dir.value = "";
    texto.textContent = "Dirección de tu tienda: " + (caja.dataset.tienda || "—");
    botonTienda.hidden = true; botonUsar.hidden = false;
    if (caja.dataset.tiendaLat) verEnMapa(parseFloat(caja.dataset.tiendaLat), parseFloat(caja.dataset.tiendaLon));
    else cajaMapa.hidden = true;
  }

  // Dirección de un punto (calle y número) con OpenStreetMap. Si falla, nos quedamos con el punto.
  async function direccionDe(la, lo) {
    try {
      var control = new AbortController(); var reloj = setTimeout(function () { control.abort(); }, 6000);
      var r = await fetch("https://nominatim.openstreetmap.org/reverse?format=jsonv2&zoom=18&addressdetails=1&accept-language=es&lat=" +
                          la + "&lon=" + lo, { signal: control.signal, referrerPolicy: "strict-origin-when-cross-origin" });
      clearTimeout(reloj);
      if (!r.ok) return "";
      var a = (await r.json()).address || {};
      var calle = a.road || a.pedestrian || a.footway || a.square || "";
      var sitio = a.shop || a.amenity || "";
      var pueblo = a.town || a.city || a.village || a.municipality || "";
      var linea = [calle && (calle + (a.house_number ? ", " + a.house_number : "")), pueblo].filter(Boolean).join(" · ");
      return (sitio ? sitio + " · " : "") + linea;
    } catch (e) { return ""; }
  }

  function usarAqui() {
    if (!navigator.geolocation) { texto.textContent = "Este navegador no puede dar tu ubicación. Se usará la de la tienda."; return; }
    texto.textContent = "Buscando dónde estás…";
    navigator.geolocation.getCurrentPosition(async function (pos) {
      var la = pos.coords.latitude, lo = pos.coords.longitude;
      lat.value = la.toFixed(6); lon.value = lo.toFixed(6);
      botonUsar.hidden = true; botonTienda.hidden = false;
      verEnMapa(la, lo);
      texto.textContent = "Tu ubicación actual (precisión ±" + Math.round(pos.coords.accuracy) + " m). Buscando la dirección…";
      var d = await direccionDe(la, lo);
      dir.value = d.slice(0, 200);
      texto.textContent = "Tu ubicación actual" + (d ? ": " + d : "") +
        (pos.coords.accuracy > 150 ? " (poco precisa: si estás dentro de un edificio, sal un momento o usa la dirección de la tienda)" : "");
    }, function (err) {
      usarTienda();
      if (err.code === 1) texto.textContent = "No has dado permiso para usar la ubicación. Se usará la dirección de tu tienda: " + (caja.dataset.tienda || "—");
      else texto.textContent = "No hemos podido saber dónde estás. Se usará la dirección de tu tienda: " + (caja.dataset.tienda || "—");
    }, { enableHighAccuracy: true, timeout: 12000, maximumAge: 60000 });
  }

  botonUsar.addEventListener("click", usarAqui);
  botonTienda.addEventListener("click", usarTienda);
  // Si el formulario vuelve con un error, conservamos el punto que ya había.
  if (lat.value && lon.value) {
    botonUsar.hidden = true; botonTienda.hidden = false;
    texto.textContent = "Tu ubicación actual" + (dir.value ? ": " + dir.value : "");
    verEnMapa(parseFloat(lat.value), parseFloat(lon.value));
  } else {
    usarAqui();  // nada más abrir: pide la ubicación (el móvil pregunta la primera vez)
  }
})();
