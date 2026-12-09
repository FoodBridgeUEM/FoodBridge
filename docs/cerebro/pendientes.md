# Pendientes

Volver a [[Inicio]]. Lo de arriba es lo más urgente.

## Ahora
- [x] Correo al encargado de Lidl enviado (9/12, desde el Gmail del proyecto, con el correo UEM de Diego en copia). Ver [[email-lidl]].
- [ ] Revisar el Gmail del proyecto **cada hora** (se lo prometimos) y guardar la respuesta de Lidl (captura/PDF) como prueba.
- [ ] Probar en el iPhone a registrar un comercio de prueba escribiendo una calle real de Villaviciosa
  y ver que el mapa pone la chincheta en su sitio (luego borrarlo desde el panel de admin).
- [ ] Probar en el Lidl (antes de la visita) que al publicar con Plaza sale "Lidl" como lugar de recogida:
  el iPhone pedirá permiso de ubicación → **Permitir**. Dentro del edificio el GPS puede fallar unos metros.
- [ ] Comprobar en el iPhone que **Plaza entra sin el error 403** (actualizar la web y cerrar/abrir la app).
- [ ] Ojo: `datos_demo --lotes-nuevos` borra TODOS los lotes, también los de comercios reales. Cuando haya
      comercios de verdad, no usarlo (o cambiarlo para que borre solo los de la demo).
- [ ] Comprobar en el iPhone de Diego el **puente en vertical** (se ve entero, con botones debajo) y `#directo`.
- [ ] Aplicar la **app (PWA)** en PythonAnywhere y probar a instalarla en el iPhone y en un Android
      (`/app/instalar/`).
- [ ] **Visita a Lidl**: guion y lista del día antes en [[visita-lidl]] (Plaza + San José, chicles y `#directo`).
      Pablo: confirmar en el BOE el art. 6.4.b y art. 7 de la Ley 1/2025 (convenios de donación) antes de citarlos.
- [x] Portada nueva aplicada en la web y probada en el iPhone (11/11): fichas de países, puente,
      furgonetas y **FoodBridge en directo** (ordenador con `/#directo` + iPhone escaneando el QR) ✅
- [ ] Aplicar en FoodBridgeUEM los últimos cambios (`git pull` → **`migrate`** → `collectstatic` → Reload) y
      comprobar: `/#puente` sin panel, `/#directo` con QR y furgonetas con el nombre del comercio.
- [ ] Cambiar la contraseña de `admin@foodbridge.es` en FoodBridgeUEM (`python manage.py changepassword admin@foodbridge.es`) si sigue siendo la pública.
- [ ] Invitar a los 6 compañeros como colaboradores en GitHub y pasarles los traspasos.
- [ ] **Antes de la presentación:** `python manage.py directo_reiniciar` para poner el contador a cero.
- [ ] Ensayo general de la presentación con FoodBridge en directo (proyector + móviles del equipo).
- [ ] **Probar lo que llevamos en la web**, por bloques (en el iPhone de Diego):
  1. El comercio publica un producto con el escáner.
  2. La entidad reserva y recibe el PIN.
  3. Entrega con PIN (probar también un PIN incorrecto).
  4. Cancelar una reserva.
  5. Reglas de fechas (no deja publicar algo caducado).
  6. Panel de administrador y alta de una ONG nueva (aprobarla).
- [ ] **Cajas** (varios productos por lote, escáner continuo): hechas pero aparcadas. Guardadas en la rama
      **`cajas`** de GitHub (commit `2808c02`) y quitadas de `main`. Para recuperarlas: `git revert` del commit
      que las quitó, o fusionar la rama `cajas`.
- [ ] Probar el escáner en un **Android** real y con los chicles en el iPhone (en simulación lee todo bien).
- [ ] Si algún producto de Lidl no está en Open Food Facts, se puede añadir gratis desde su app (así queda
      para siempre para todos).

## Después
- [ ] **Hacer la aplicación de FoodBridge** (después de terminar la web). Opciones a decidir:
      convertir la web en una app instalable desde el navegador (PWA, lo más rápido: icono en la pantalla
      de inicio, pantalla completa) o hacer una app nativa para iPhone y Android (más trabajo). Al principio
      del proyecto se descartó la app nativa por tiempo; Diego quiere retomarlo cuando la web esté lista.
- [x] Nombre de la web cambiado: **foodbridgeuem.eu.pythonanywhere.com** (cuenta nueva `FoodBridgeUEM`, 11/11).
- [x] **Roles redefinidos** (12/11): 7 partes, una rama y una guía por persona → [[0-reparto]].
- [ ] Cada responsable ensaya su parte del [[guion-presentacion]] (≈ 2 min por persona).
- [ ] Cada responsable lee su guía y se cambia a su rama; los cambios entran en `main` por *pull request*.
- [ ] **Preparar la visita a un supermercado**: guion de demostración y repaso de que todo funciona.
- [ ] **Cómo dar de alta a un comercio real** (p. ej. Mercadona): quién crea la cuenta, qué datos, qué acepta (con Pablo, legal).
- [ ] Mejorar la explicación de **caducidad / consumo preferente** para que el comercio lo entienda sin ayuda.
- [ ] Decidir qué hacer con el «Supermercado Plaza» de la demo (es inventado a propósito; ¿renombrarlo?).
- [ ] Renovar la web gratuita de PythonAnywhere cuando llegue el email (antes del 14/12).
- [ ] Pablo o Diego Fernández: comprobar en el anexo de UNEP 2024 las cifras de EE. UU. (73 kg) e India (55 kg).
- [ ] Contactar con comercios y entidades reales (ver [[contactos_villaviciosa]]).
