"""
Pruebas automáticas. Comprueban que lo importante funciona.

Ejecutar:  python manage.py test
"""

from django.test import TestCase
from django.urls import reverse

from .models import Usuario


def datos_registro(**extra):
    datos = {
        "nombre_entidad": "Entidad de prueba",
        "email": "prueba@ejemplo.es",
        "telefono": "600000000",
        "direccion": "C/ Mayor, 1",
        "password1": "UnaClaveSegura-2026",
        "password2": "UnaClaveSegura-2026",
    }
    datos.update(extra)
    return datos


class RegistroTests(TestCase):
    def test_comercio_queda_aprobado_al_registrarse(self):
        self.client.post(reverse("cuentas:registro", args=["comercio"]), datos_registro())
        usuario = Usuario.objects.get(email="prueba@ejemplo.es")
        self.assertEqual(usuario.rol, Usuario.Rol.COMERCIO)
        self.assertEqual(usuario.estado, Usuario.Estado.APROBADO)

    def test_ong_queda_pendiente_y_no_puede_reservar(self):
        self.client.post(
            reverse("cuentas:registro", args=["ong"]),
            datos_registro(registro_oficial="G-12345678"),
        )
        usuario = Usuario.objects.get(email="prueba@ejemplo.es")
        self.assertEqual(usuario.estado, Usuario.Estado.PENDIENTE)
        self.assertFalse(usuario.puede_reservar)

    def test_ong_necesita_numero_de_registro(self):
        respuesta = self.client.post(reverse("cuentas:registro", args=["ong"]), datos_registro())
        self.assertEqual(respuesta.status_code, 200)  # vuelve a mostrar el formulario
        self.assertFalse(Usuario.objects.exists())

    def test_no_se_puede_registrar_como_admin(self):
        respuesta = self.client.get(reverse("cuentas:registro", args=["admin"]))
        self.assertEqual(respuesta.status_code, 404)

    def test_ong_aprobada_puede_reservar(self):
        ong = Usuario.objects.create_user(
            email="ong@ejemplo.es", password="x", rol=Usuario.Rol.ONG,
            estado=Usuario.Estado.APROBADO, nombre_entidad="ONG", direccion="C/ 1",
        )
        self.assertTrue(ong.puede_reservar)


class PanelTests(TestCase):
    def test_panel_pide_iniciar_sesion(self):
        respuesta = self.client.get(reverse("cuentas:panel"))
        self.assertRedirects(respuesta, reverse("cuentas:login") + "?next=" + reverse("cuentas:panel"))

    def test_login_con_email(self):
        Usuario.objects.create_user(
            email="plaza@ejemplo.es", password="UnaClaveSegura-2026", rol=Usuario.Rol.COMERCIO,
            estado=Usuario.Estado.APROBADO, nombre_entidad="Supermercado Plaza", direccion="C/ 1",
        )
        respuesta = self.client.post(
            reverse("cuentas:login"),
            {"username": "plaza@ejemplo.es", "password": "UnaClaveSegura-2026"},
            follow=True,
        )
        self.assertContains(respuesta, "Hola, Supermercado Plaza")


class PortadaTests(TestCase):
    def test_portada_carga_el_planeta(self):
        respuesta = self.client.get(reverse("inicio"))
        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, 'id="globo"')
        # Three.js se sirve desde nuestro propio proyecto, no desde otra web
        self.assertContains(respuesta, "/static/vendor/three.min.js")
        self.assertContains(respuesta, reverse("cuentas:registro", args=["comercio"]))


class MapaRegistroTests(TestCase):
    def test_el_comercio_guarda_su_punto_en_el_mapa(self):
        self.client.post(reverse("cuentas:registro", args=["comercio"]),
                         datos_registro(latitud="40.358900", longitud="-3.899200"))
        u = Usuario.objects.get(email="prueba@ejemplo.es")
        self.assertTrue(u.en_mapa)

    def test_sin_punto_tambien_se_puede_registrar(self):
        self.client.post(reverse("cuentas:registro", args=["comercio"]), datos_registro())
        self.assertFalse(Usuario.objects.get(email="prueba@ejemplo.es").en_mapa)

    def test_un_punto_fuera_de_villaviciosa_no_vale(self):
        self.client.post(reverse("cuentas:registro", args=["comercio"]),
                         datos_registro(latitud="41.390000", longitud="2.170000"))
        self.assertFalse(Usuario.objects.filter(email="prueba@ejemplo.es").exists())


class AppMovilTests(TestCase):
    """FoodBridge como app del móvil (PWA): foodbridge/app.py."""

    def test_el_icono_abre_el_planeta(self):
        respuesta = self.client.get("/app/")
        self.assertRedirects(respuesta, reverse("inicio"))

    def test_con_sesion_tambien_sale_el_planeta_con_mi_panel(self):
        usuario = Usuario.objects.create_user(email="app@ejemplo.es", password="UnaClaveSegura-2026",
                                              rol=Usuario.Rol.COMERCIO, estado=Usuario.Estado.APROBADO)
        self.client.force_login(usuario)
        respuesta = self.client.get("/app/", follow=True)
        self.assertContains(respuesta, 'id="globo"')
        self.assertContains(respuesta, reverse("cuentas:panel"))

    def test_ficha_de_la_app(self):
        import json
        respuesta = self.client.get("/manifest.webmanifest")
        self.assertEqual(respuesta["Content-Type"], "application/manifest+json")
        ficha = json.loads(respuesta.content)
        self.assertEqual(ficha["name"], "FoodBridge")
        self.assertEqual(ficha["start_url"], "/app/")
        self.assertEqual(ficha["display"], "standalone")

    def test_service_worker_y_paginas(self):
        self.assertEqual(self.client.get("/sw.js")["Content-Type"], "application/javascript")
        self.assertContains(self.client.get("/app/instalar/"), "Descarga la app")
        self.assertContains(self.client.get("/app/sin-conexion/"), "Sin conexión")


class FormulariosSeguridadTests(TestCase):
    def test_el_service_worker_no_toca_los_formularios(self):
        sw = self.client.get("/sw.js").content.decode()
        self.assertIn('e.request.method !== "GET"', sw)

    def test_login_con_csrf_desde_la_web_oficial(self):
        from django.test import Client
        Usuario.objects.create_user(email="plaza@ejemplo.es", password="UnaClaveSegura-2026",
                                    rol=Usuario.Rol.COMERCIO, estado=Usuario.Estado.APROBADO)
        c = Client(enforce_csrf_checks=True, HTTP_HOST="foodbridgeuem.eu.pythonanywhere.com")
        with self.settings(ALLOWED_HOSTS=["foodbridgeuem.eu.pythonanywhere.com"]):
            pagina = c.get(reverse("cuentas:login"), secure=True)
            token = pagina.cookies["csrftoken"].value
            respuesta = c.post(reverse("cuentas:login"),
                               {"username": "plaza@ejemplo.es", "password": "UnaClaveSegura-2026",
                                "csrfmiddlewaretoken": token},
                               secure=True, HTTP_ORIGIN="https://foodbridgeuem.eu.pythonanywhere.com",
                               HTTP_REFERER="https://foodbridgeuem.eu.pythonanywhere.com/cuentas/entrar/")
        self.assertEqual(respuesta.status_code, 302)

    def test_si_falla_el_csrf_sale_una_pagina_de_foodbridge(self):
        from django.test import Client
        c = Client(enforce_csrf_checks=True)
        respuesta = c.post(reverse("cuentas:login"), {"username": "x@ejemplo.es", "password": "x"})
        self.assertEqual(respuesta.status_code, 403)
        self.assertContains(respuesta, "Vuelve a intentarlo", status_code=403)


class RegistroDireccionTests(TestCase):
    """El comercio indica provincia, municipio y calle (el mapa la sitúa sola)."""

    def test_formulario_pregunta_provincia_municipio_y_calle(self):
        r = self.client.get(reverse("cuentas:registro", args=["comercio"]))
        html = r.content.decode()
        for texto in ('name="provincia"', 'value="Madrid"', 'name="municipio"', 'value="Villaviciosa de Odón"', "Calle y número"):
            self.assertIn(texto, html)
        self.assertLess(html.index('name="provincia"'), html.index('name="municipio"'))
        self.assertLess(html.index('name="municipio"'), html.index('name="direccion"'))
