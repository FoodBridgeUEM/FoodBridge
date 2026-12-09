/* Página "Descarga la app": tres tarjetas (iPhone Safari, iPhone Chrome, Android).
   Se ven las tres; la de tu móvil sale la primera, marcada como "Tu móvil". */
(function () {
  "use strict";
  var ua = navigator.userAgent;
  var esIphone = /iPhone|iPad|iPod/.test(ua) || (navigator.platform === "MacIntel" && navigator.maxTouchPoints > 1);
  var esAndroid = /Android/.test(ua);
  var instalada = window.matchMedia("(display-mode: standalone)").matches || navigator.standalone === true;
  var $ = function (id) { return document.getElementById(id); };

  if (instalada) {
    document.querySelectorAll(".instalar > section, .ins-final").forEach(function (el) { el.hidden = true; });
    $("ins-hecho").hidden = false;
    return;
  }

  var mio = null;
  if (esIphone) mio = /CriOS|EdgiOS|FxiOS/.test(ua) ? $("ins-chrome") : $("ins-safari");
  if (esAndroid) mio = $("ins-android");
  if (mio) {
    $("ins-qr").hidden = true;
    mio.querySelector(".tu-movil").hidden = false;
    mio.classList.add("es-mio");
    mio.parentNode.insertBefore(mio, mio.parentNode.firstElementChild);
  } else {
    // En el ordenador: QR para abrir esta página en el móvil.
    try {
      var qr = window.qrcode(0, "M"); qr.addData(location.origin + "/app/instalar/"); qr.make();
      $("ins-qr-caja").innerHTML = qr.createSvgTag({ cellSize: 5, margin: 2, scalable: true });
    } catch (e) {
      $("ins-qr-caja").textContent = location.host + "/app/instalar/";
    }
  }

  // Android (Chrome): además, botón de instalar de un toque.
  var aviso = null;
  window.addEventListener("beforeinstallprompt", function (e) {
    e.preventDefault();
    aviso = e;
    $("ins-boton").hidden = false;
  });
  $("ins-boton").addEventListener("click", function () {
    if (!aviso) return;
    aviso.prompt();
    aviso.userChoice.then(function () { aviso = null; $("ins-boton").hidden = true; });
  });
  window.addEventListener("appinstalled", function () {
    document.querySelectorAll(".instalar > section").forEach(function (el) { el.hidden = true; });
    $("ins-hecho").hidden = false;
  });
})();
