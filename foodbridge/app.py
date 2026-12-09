"""
FoodBridge como app del móvil (PWA: una web que se instala como una app).

- /app/                 → lo que abre el icono: tu panel si ya has entrado, si no, la pantalla de acceder.
- /app/instalar/        → página con los pasos para instalarla (iPhone y Android) y un QR.
- /manifest.webmanifest → la "ficha" de la app: nombre, icono y colores.
- /sw.js                → el "service worker": si no hay internet, enseña un aviso en vez de un error.
"""

from django.shortcuts import redirect, render


def abrir(request):
    """El icono de la app abre esta dirección."""
    if request.user.is_authenticated:
        return redirect("cuentas:panel")
    return redirect("cuentas:login")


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
