# Diario

Qué se hizo en cada sesión (lo más reciente arriba). Volver a [[Inicio]].

## 2026-12-09
- **Visita a Lidl Villaviciosa**: al encargado le pareció interesante y pidió los enlaces para probarlo. Avisó de
  que lo ve complicado (empresa grande) y de que ya tienen la **bolsa antidesperdicio** (fruta y verdura rebajada).
  Respuesta: FoodBridge la complementa (entra con lo que ya no se vende). Correo enviado con enlaces, cuentas de
  prueba, propuesta de un mes y confirmación para responder. Texto en [[email-lidl]].
- **Registro de comercio con dirección guiada** (9/12): pregunta Provincia (Madrid) → Municipio (Villaviciosa
  de Odón) → Calle y número, y el mapa sitúa la tienda solo (búsqueda en OpenStreetMap/Nominatim). Si no
  acierta, se toca el mapa para corregir. Si se dejan vacíos, se usa Villaviciosa de Odón.
- **Lugar de recogida = donde estás al publicar** (9/12): al abrir "Publicar", el móvil pide la ubicación y
  el lote se guarda con ese punto y la dirección (OpenStreetMap). La entidad lo ve en el mapa allí. Si no hay
  permiso, se usa la dirección de la tienda. Solo vale dentro de la zona de Villaviciosa. Migración `0002`.
- **FoodBridge como app del móvil (PWA)**: icono FB en la pantalla de inicio, pantalla completa y entra directo
  al panel (`/app/`). Página **Descargar la app** (`/app/instalar/`, enlace en el pie y en Acceder) con los pasos
  de iPhone (Safari → Compartir → Añadir a pantalla de inicio), botón de instalar en Android y QR en el ordenador.
  La sesión dura 30 días. Si no hay internet, sale «Sin conexión». Código en `foodbridge/app.py`. 49 pruebas OK.
- Página Descargar la app con **tres guías**: iPhone · Safari, iPhone · Chrome y Android · Chrome (la de tu móvil sale primero).
- **Puente en el móvil**: ahora se ve entero (comercio y entidad) en cualquier pantalla. La cámara calcula
  cuánto alejarse según el ancho; la niebla se aleja con ella. En vertical, las tres furgonetas son botones
  debajo del puente, y en `#directo` solo sale el cartel al entregar (si no, se amontonaban).
  Probado en 12 tamaños: iPhone SE, 13, 15 Pro Max, Pixel 7, Galaxy S9+, Galaxy A55, iPad, en vertical y en
  horizontal, portátil y pantalla grande.
- Al abrir la web o la app sale **siempre el planeta** primero (antes, con la sesión abierta, iba directo al
  panel). Con sesión, arriba salen «Mi panel» y «Salir».
- **Arreglado el error «Prohibido (403) · verificación CSRF»** al entrar con Plaza: lo provocaba el service
  worker de la app al reenviar los formularios (Safari en iPhone). Ahora no toca los formularios; además,
  la web oficial está en `CSRF_TRUSTED_ORIGINS` y, si algún día falla un formulario, sale una página de
  FoodBridge («Vuelve a intentarlo») en vez de la pantalla blanca. Probado con service worker activo en
  iPhone Safari, iPhone Chrome, Android y ordenador: las 5 cuentas entran y salen, ciclo reservar → PIN →
  entregar, y registro de un comercio nuevo. 52 pruebas automáticas OK.
- **Escáner revisado**: ahora busca el producto con 12 y con 13 números (un mismo producto puede estar
  guardado de las dos formas), tiene límite de tiempo si Open Food Facts no contesta (8 s, con un reintento),
  coge el nombre en otro idioma si no lo hay en español, avisa si el producto está sin nombre y entiende
  los códigos UPC-E (8 números) escritos a mano. Probado con 15 cámaras simuladas (EAN-13, EAN-8 y UPC-A;
  limpio, pequeño, torcido, borroso y con poca luz): todos leídos en menos de 1 s.
  ⚠️ ZXing (el lector del iPhone) no lee UPC-E por cámara; en España casi no se usa (es de EE. UU.).
  Android sí lo lee (lector propio del móvil). Open Food Facts es colaborativo: no están todos los productos
  (sobre todo marcas blancas y frescos); entonces se rellena a mano y el código se guarda igual.
- Preparación de la visita a **Lidl** (C/ Berlín, 2): Lidl ya dona (1.763.076 kg en 2023, según su memoria);
  la propuesta es un piloto local con registro de cada entrega (Ley 1/2025, convenios de donación desde el 2/4/2026).

## 2026-11-24
- El repositorio pasa a la **organización de GitHub FoodBridgeUEM** (https://github.com/FoodBridgeUEM/FoodBridge),
  con los 7 del equipo dentro. La dirección antigua `Dacebesss/FoodBridge` redirige sola.
- Avance del proyecto entregable en PDF (8 páginas, índice con enlaces). La versión con la clave del administrador
  NO está en el repositorio (es público); en `docs/entregas/` está la versión sin ella.

## 2026-11-23 (2)
- **Prioridad por caducidad**: la entidad ve primero lo de caducidad más cercana, luego el consumo preferente;
  etiqueta roja «Urgente» si caduca hoy o mañana (`lotes_visibles_para` en `lotes/operaciones.py`).
- **Mapa** (Leaflet 1.9.4 en `static/vendor/` + mapa base claro de CARTO/OpenStreetMap): el comercio marca su
  tienda al registrarse (campos `latitud`/`longitud`, migración `cuentas/0002`); la entidad ve en su panel un punto
  por comercio con lotes disponibles. Los comercios de la demo reciben su punto al ejecutar `datos_demo`.
- 45 pruebas OK.

## 2026-11-23
- Sección del equipo con el reparto final; cada nombre se puede pulsar y abre una ficha con su parte (3 puntos).
  Aplicado en FoodBridgeUEM.
- Guion de la presentación (`docs/partes/guion-presentacion.md`) y traspasos con el ensayo de cada parte.

## 2026-11-12
- `#directo` y la portada sin el QR comprobados por Diego en la web nueva ✅
- **Reparto en 7 partes**: guía por persona en `docs/partes/` y 7 ramas en GitHub (`1-direccion` … `7-legal-datos`).
  A partir de ahora cada uno trabaja en su rama y une a `main` con *pull request* revisado por Diego.

## 2026-11-11
- Web nueva con el nombre del equipo: **https://foodbridgeuem.eu.pythonanywhere.com** (Gmail y cuenta de PythonAnywhere del equipo).
- El QR salía como un cuadrado blanco: se le da tamaño fijo (fallo típico de Safari) y, si no se puede dibujar, se ve la dirección.
- Cambios aplicados en PythonAnywhere (`git pull` → `migrate` → `collectstatic` → Reload).
- **Causa real del cuadrado blanco:** el panel del QR salía también en `/#puente` (sin `#directo`), vacío,
  porque su CSS (`display: grid`) ganaba al atributo `hidden`. Arreglado en `puente.css`: ahora el panel
  solo aparece con `/#directo` y ahí el QR se dibuja bien (comprobado con capturas).
- **Furgonetas con el nombre del comercio** (petición de Diego): en `/directo/` el público escribe primero el
  nombre de su comercio (máx. 24 letras, se recuerda en el móvil) y su furgoneta cruza rotulada con un logo
  de iniciales en un círculo de color y ese nombre. Filtro sencillo de palabrotas (no salen en el proyector).
  `#directo-ensayo` usa comercios inventados. Regla general `[hidden]` en `foodbridge.css`: arreglaba también
  el «¡Tu furgoneta ya está cruzando!» que salía antes de enviar en el móvil.
- Diego lo prueba en el iPhone: fichas de países, viaje al puente y **FoodBridge en directo funcionando**
  (donación desde el móvil escaneando el QR → furgoneta en la pantalla del ordenador).

## 2026-11-10
- Nueva portada (rama **`puente`**, pendiente de visto bueno): la Tierra centrada; al tocar Villaviciosa
  de Odón, zoom y viaje a un **puente 3D** con furgonetas de FoodBridge. Tres furgonetas abren
  El problema, Nuestro objetivo y Cómo funciona.
- Nuestro objetivo con **mapas reales** (sustituyen a los círculos). Cómo funciona se representa en 3D
  (la furgoneta hace cada paso). Revisión de detalles (texto invisible en el móvil simulado, barra cortada).
- Maqueta para enseñar: https://claude.ai/artifact/4iTjvEsTuv5HizLTVcHDYB
- Fichas de los países en la Tierra (cifra, comparación y fuente) y "modo escaparate".
- **FoodBridge en directo** (rama `puente`): en la presentación, el público escanea un QR, dona desde su
  móvil y en la pantalla grande cruza una furgoneta por cada envío; contador de kilos de la sala.
  Se abre con `/#directo`; para ensayar, `/#directo-ensayo`; contador a cero con `python manage.py directo_reiniciar`.
- Rama `puente` unida con `main` (35 pruebas OK). **Falta aplicarlo en PythonAnywhere** (se hará el día siguiente).

## 2026-11-03
- Diego instala Git y Obsidian; clona el proyecto en PyCharm (carpeta dentro de OneDrive) y lo abre como bóveda.
- Se crea este «cerebro»: `CLAUDE.md` + `docs/cerebro/`.
- Diego pide dejar las «cajas» de momento y probar primero lo que hay.

## 2026-11-02
- Portada nueva en Django: planeta 3D, identidad verde y blanca, logo 2. Estilo nuevo en login, registro y paneles.
- Semana 3 completa: lotes, reservar (el primero gana), PIN de 4 cifras, entrega, cancelar, franjas, registro de donaciones.
- Escáner de código de barras + Open Food Facts. Mejoras: dígito de control, doble lectura, alta resolución,
  enfoque continuo y linterna. **Funciona en iPhone** (probado con salsa de soja).
- **Web publicada en PythonAnywhere**: https://dacebesss.eu.pythonanywhere.com (contraseña del admin cambiada).
- Hecho pero aparcado: publicar por **cajas** (varios productos por lote, cámara continua). Commit `2808c02`.

## Antes (chat anterior)
- Semana 1: maqueta. Semana 2: Django, registro, login, roles y aprobación de ONG.
- Diseño de la portada con el planeta y lista de contactos reales de Villaviciosa.
