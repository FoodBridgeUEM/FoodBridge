# Visita a Lidl Villaviciosa de Odón

Volver a [[Inicio]] · [[pendientes]] · Correo para después: [[email-lidl]]

Lidl de **C/ Berlín, 2** (abre de lunes a domingo de 9:00 a 22:00; ver [[../contactos_villaviciosa]]).
Objetivo: que el encargado vea FoodBridge funcionando y conseguir **un piloto de un mes** o **el contacto de
sostenibilidad de Lidl**.

## El día antes
1. Actualizar la web en PythonAnywhere: `workon foodbridge` → `cd ~/FoodBridge && git pull` →
   `python manage.py migrate` → `python manage.py collectstatic --noinput` → Web → Reload.
2. Lotes de hoy y contador a cero:
   - `python manage.py datos_demo --lotes-nuevos`
   - `python manage.py directo_reiniciar`
3. Instalar la app en los dos móviles (`/app/instalar/`):
   - Móvil A (comercio): `plaza@foodbridge.es`
   - Móvil B (comedor social): `sanjose@foodbridge.es`
   - Contraseña de las dos (pública, de la demo): `foodbridge2026`
4. Probar el escáner con el **paquete de chicles**. Si Open Food Facts no lo encuentra, se escribe a mano.
5. Material: portátil o tablet con `/#directo`, los dos móviles cargados, los chicles y un papel con el QR de
   la app y un correo de contacto.

## En la tienda (≈ 10 minutos)
| Min. | Qué hacéis | Qué decís |
|---|---|---|
| 0–1 | Presentaros | Somos 7 estudiantes de Ingeniería Informática de la UEM. FoodBridge lleva la comida que caduca pronto a comedores sociales de Villaviciosa. |
| 1–2 | Lo que ya hacen | Lidl ya dona a bancos de alimentos (1.763.076 kg en 2023, según su memoria de sostenibilidad). FoodBridge no lo sustituye: lo hace más fácil y local para esta tienda. |
| 2–5 | Vista del comercio (móvil A, Plaza) | Escanear los chicles → fecha y franja → publicar. «Menos de un minuto para vuestro personal.» |
| 5–7 | Vista del comedor (móvil B, San José) | Ver el lote en el mapa → reservar → sale el PIN. «Solo entidades verificadas; el lote queda bloqueado.» |
| 7–8 | Entrega | El móvil A escribe el PIN → queda registrada (fecha, kilos, entidad). «Es lo que pide la Ley 1/2025 para los convenios de donación.» |
| 8–9 | `#directo` | El encargado escanea el QR y «dona»: ve cruzar su furgoneta con su nombre. |
| 9–10 | Pedir | ¿Probamos un mes en esta tienda? Si no lo decidís aquí, ¿nos ponéis en contacto con sostenibilidad de Lidl? |

## Quién hace qué
- Diego: presentar y cerrar (min. 0–2 y 9–10).
- Un compañero: móvil A (comercio). Otro compañero: móvil B (comedor).
- Mejor 2 o 3 personas, no los 7.

## Preguntas que pueden hacer
- **¿Cuánto cuesta?** Nada: es un proyecto académico.
- **¿Y si la comida pone enfermo a alguien?** El comercio elige qué dona; las condiciones van en el convenio
  (Ley 1/2025). ⚠️ Pablo lo confirma en el BOE antes de la visita (art. 6.4.b y art. 7).
- **¿Quién recoge?** La entidad, en la franja que marca el comercio.
- **¿Hay ya algún comedor?** La verdad: todavía no; estamos hablando con Cáritas Santiago Apóstol.
- **«Esto lo decide la central.»** Lo esperamos: por eso pedimos solo un contacto o un piloto.

## Fuentes
- Lidl, memoria de sostenibilidad 2023: https://empresa.lidl.es/content/download/99341/file/0.%20LIDL%20MS%202023_LIBRO_6_DIGITAL_13_09_24.pdf
- Ley 1/2025 (BOE): https://www.boe.es/buscar/act.php?id=BOE-A-2025-6597
- Resumen de la ley (PwC): https://www.pwc.es/es/newlaw-pulse/transformacion-legal/ley-prevencion-desperdicio-alimentario.html
