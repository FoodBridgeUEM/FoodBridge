/* Página "Descarga la app": enseña solo los pasos del móvil que usas. */
(function () {
  "use strict";
  var ua = navigator.userAgent;
  var esIphone = /iPhone|iPad|iPod/.test(ua) || (navigator.platform === "MacIntel" && navigator.maxTouchPoints > 1);
  var esAndroid = /Android/.test(ua);
  var instalada = window.matchMedia("(display-mode: standalone)").matches || navigator.standalone === true;
  var $ = function (id) { return document.getElementById(id); };

  if (instalada) {
    ["ins-qr", "ins-android", "ins-iphone"].forEach(function (id) { $(id).hidden = true; });
    $("ins-hecho").hidden = false;
    return;
  }

  if (esIphone) { $("ins-qr").hidden = true; $("ins-android").hidden = true; }
  if (esAndroid) { $("ins-qr").hidden = true; $("ins-iphone").hidden = true; }
  // Desde iOS 16.4, Chrome, Edge y Firefox también instalan la app; solo cambia dónde está "Compartir".
  if (esIphone && /CriOS|EdgiOS/.test(ua)) {
    $("ins-donde").textContent = "(arriba, a la derecha de la barra de direcciones)";
    $("ins-mas").hidden = false;
  } else if (esIphone && /FxiOS/.test(ua)) {
    $("ins-donde").textContent = "(en el menú de Firefox)";
    $("ins-mas").hidden = false;
  }

  // En el ordenador: QR para abrir esta página en el móvil.
  if (!esIphone && !esAndroid) {
    try {
      var qr = window.qrcode(0, "M"); qr.addData(location.origin + "/app/instalar/"); qr.make();
      $("ins-qr-caja").innerHTML = qr.createSvgTag({ cellSize: 5, margin: 2, scalable: true });
    } catch (e) {
      $("ins-qr-caja").textContent = location.host + "/app/instalar/";
    }
  }

  // Android (Chrome): botón de instalar de un toque.
  var aviso = null;
  window.addEventListener("beforeinstallprompt", function (e) {
    e.preventDefault();
    aviso = e;
    $("ins-boton").hidden = false;
    $("ins-android-pasos").hidden = true;
  });
  $("ins-boton").addEventListener("click", function () {
    if (!aviso) return;
    aviso.prompt();
    aviso.userChoice.then(function () { aviso = null; $("ins-boton").hidden = true; });
  });
  window.addEventListener("appinstalled", function () {
    $("ins-android").hidden = true;
    $("ins-hecho").hidden = false;
  });
})();
