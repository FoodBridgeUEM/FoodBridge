"""
FoodBridge como app del móvil (PWA: una web que se instala como una app).

- /app/                 → lo que abre el icono: la portada con el planeta (desde ahí, Acceder o Mi panel).
- /app/instalar/        → página con los pasos para instalarla (iPhone y Android) y un QR.
- /manifest.webmanifest → la "ficha" de la app: nombre, icono y colores.
- /sw.js                → el "service worker": si no hay internet, enseña un aviso en vez de un error.
"""

from django.shortcuts import redirect, render


def abrir(request):
    """El icono de la app abre esta dirección: primero el planeta, como en la web."""
    return redirect("inicio")


def instalar(request):
    return render(request, "app/instalar.html")


def sin_conexion(request):
    return render(request, "app/sin_conexion.html")


def manifest(request):
    return render(request, "app/manifest.webmanifest", content_type="application/manifest+json")


def service_worker(request):
    respuesta = render(request, "app/sw.js", content_type="application/javascript")
    respuesta["Cache-Control"] = "no-cache"  # así el móvil siempre coge la última versión
    return respuesta


def fallo_csrf(request, reason=""):
    """Si un formulario caduca (p. ej., la página de Acceder llevaba mucho rato abierta), en vez de la
    pantalla blanca de Django enseñamos una de FoodBridge con un botón para volver a intentarlo."""
    return render(request, "app/fallo_csrf.html", status=403)
