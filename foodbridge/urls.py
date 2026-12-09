"""
Direcciones (URLs) principales de FoodBridge.

Cada línea une una dirección del navegador con la vista que la responde.
"""

from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

from cuentas.views import inicio

from . import app

admin.site.site_header = "FoodBridge · Administración"
admin.site.site_title = "FoodBridge"
admin.site.index_title = "Panel de administración"

urlpatterns = [
    path("", inicio, name="inicio"),
    path("cuentas/", include("cuentas.urls")),
    path("lotes/", include("lotes.urls")),
    path("directo/", include("directo.urls")),
    path("admin/", admin.site.urls),
    # App del móvil (PWA)
    path("app/", app.abrir, name="app_abrir"),
    path("app/instalar/", app.instalar, name="app_instalar"),
    path("app/sin-conexion/", app.sin_conexion, name="app_sin_conexion"),
    path("manifest.webmanifest", app.manifest, name="app_manifest"),
    path("sw.js", app.service_worker, name="app_sw"),
]

# En el ordenador de desarrollo, Django sirve también las fotos subidas.
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
