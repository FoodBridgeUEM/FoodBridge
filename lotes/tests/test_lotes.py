"""
Pruebas de los lotes: publicar, reservar, PIN, cancelar y franjas.

Ejecutar:  python manage.py test
"""

import datetime
from decimal import Decimal

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from cuentas.models import Usuario
from lotes import operaciones
from lotes.models import Lote

CLAVE = "UnaClaveSegura-2026"
HOY = timezone.localdate


def crear_usuario(email, rol, estado=Usuario.Estado.APROBADO, municipio="Villaviciosa de Odón"):
    return Usuario.objects.create_user(
        email=email, password=CLAVE, rol=rol, estado=estado,
        nombre_entidad=email.split("@")[0].title(), direccion="C/ Mayor, 1", municipio=municipio,
    )


def crear_lote(comercio, **cambios):
    ahora = timezone.now()
    datos = dict(
        comercio=comercio, nombre="Yogures", categoria=Lote.Categoria.LACTEOS,
        unidades=4, kg=Decimal("2.00"), tipo_fecha=Lote.TipoFecha.CADUCIDAD,
        fecha=HOY() + datetime.timedelta(days=2),
        recogida_inicio=ahora, recogida_fin=ahora + datetime.timedelta(hours=3),
    )
    datos.update(cambios)
    return Lote.objects.create(**datos)


def datos_formulario(**cambios):
    manana = HOY() + datetime.timedelta(days=1)
    datos = {
        "nombre": "Yogures naturales", "categoria": "lacteos", "unidades": "6", "kg": "3",
        "tipo_fecha": "caducidad", "fecha": (manana + datetime.timedelta(days=1)).isoformat(),
        "dia_recogida": manana.isoformat(), "hora_desde": "18:00", "hora_hasta": "20:00",
    }
    datos.update(cambios)
    return datos


class PublicarTests(TestCase):
    def setUp(self):
        self.comercio = crear_usuario("plaza@ejemplo.es", Usuario.Rol.COMERCIO)
        self.client.force_login(self.comercio)

    def test_comercio_publica_un_lote(self):
        r = self.client.post(reverse("lotes:publicar"), datos_formulario(codigo_barras="3017624010701"))
        self.assertRedirects(r, reverse("cuentas:panel"))
        lote = Lote.objects.get()
        self.assertEqual(lote.estado, Lote.Estado.DISPONIBLE)
        self.assertEqual(lote.comercio, self.comercio)
        self.assertEqual(timezone.localtime(lote.recogida_inicio).hour, 18)

    def test_acepta_los_formatos_del_escaner(self):
        # EAN-13, EAN-8 y UPC-A (12 números; también el que sale al convertir un UPC-E de chicles o caramelos)
        for codigo in ["8410000810004", "40063812", "036000291452", "042100005264"]:
            r = self.client.post(reverse("lotes:publicar"), datos_formulario(codigo_barras=codigo))
            self.assertRedirects(r, reverse("cuentas:panel"))
        self.assertEqual(Lote.objects.count(), 4)

    def test_rechaza_un_codigo_mal_leido(self):
        r = self.client.post(reverse("lotes:publicar"), datos_formulario(codigo_barras="8410000810005"))
        self.assertEqual(r.status_code, 200)
        self.assertEqual(Lote.objects.count(), 0)

    def test_no_se_puede_donar_un_producto_caducado(self):
        ayer = (HOY() - datetime.timedelta(days=1)).isoformat()
        r = self.client.post(reverse("lotes:publicar"), datos_formulario(fecha=ayer))
        self.assertContains(r, "ya ha caducado")
        self.assertFalse(Lote.objects.exists())

    def test_consumo_preferente_pasado_si_se_puede_donar(self):
        ayer = (HOY() - datetime.timedelta(days=1)).isoformat()
        self.client.post(reverse("lotes:publicar"), datos_formulario(tipo_fecha="preferente", fecha=ayer))
        self.assertTrue(Lote.objects.exists())

    def test_la_recogida_no_puede_ser_despues_de_caducar(self):
        r = self.client.post(reverse("lotes:publicar"), datos_formulario(fecha=HOY().isoformat()))
        self.assertContains(r, "como tarde el día que caduca")
        self.assertFalse(Lote.objects.exists())

    def test_foto_automatica_solo_de_open_food_facts(self):
        r = self.client.post(reverse("lotes:publicar"), datos_formulario(foto_url="https://ejemplo.com/foto.jpg"))
        self.assertContains(r, "solo puede venir de Open Food Facts")
        self.client.post(reverse("lotes:publicar"), datos_formulario(
            foto_url="https://images.openfoodfacts.org/images/products/841/foto.jpg"))
        self.assertTrue(Lote.objects.exists())

    def test_una_entidad_no_puede_publicar(self):
        entidad = crear_usuario("comedor@ejemplo.es", Usuario.Rol.ONG)
        self.client.force_login(entidad)
        self.assertEqual(self.client.get(reverse("lotes:publicar")).status_code, 403)


class ReservarTests(TestCase):
    def setUp(self):
        self.comercio = crear_usuario("plaza@ejemplo.es", Usuario.Rol.COMERCIO)
        self.entidad = crear_usuario("comedor@ejemplo.es", Usuario.Rol.ONG)
        self.otra = crear_usuario("despensa@ejemplo.es", Usuario.Rol.ONG)
        self.lote = crear_lote(self.comercio)

    def test_reservar_bloquea_el_lote_y_da_un_pin_de_4_cifras(self):
        lote = operaciones.reservar(self.lote.pk, self.entidad)
        self.assertEqual(lote.estado, Lote.Estado.RESERVADO)
        self.assertEqual(lote.entidad, self.entidad)
        self.assertRegex(lote.pin, r"^\d{4}$")

    def test_el_primero_que_llega_gana(self):
        self.assertIsNotNone(operaciones.reservar(self.lote.pk, self.entidad))
        self.assertIsNone(operaciones.reservar(self.lote.pk, self.otra))
        self.lote.refresh_from_db()
        self.assertEqual(self.lote.entidad, self.entidad)

    def test_entidad_pendiente_no_puede_reservar(self):
        pendiente = crear_usuario("nueva@ejemplo.es", Usuario.Rol.ONG, estado=Usuario.Estado.PENDIENTE)
        self.assertIsNone(operaciones.reservar(self.lote.pk, pendiente))

    def test_entidad_de_otro_municipio_no_lo_ve(self):
        lejos = crear_usuario("lejos@ejemplo.es", Usuario.Rol.ONG, municipio="Móstoles")
        self.assertFalse(operaciones.lotes_visibles_para(lejos).exists())
        self.assertIsNone(operaciones.reservar(self.lote.pk, lejos))

    def test_reservar_desde_el_panel(self):
        self.client.force_login(self.entidad)
        r = self.client.get(reverse("cuentas:panel"))
        self.assertContains(r, "Yogures")
        r = self.client.post(reverse("lotes:reservar", args=[self.lote.pk]), follow=True)
        self.lote.refresh_from_db()
        self.assertContains(r, self.lote.pin)


class EntregarTests(TestCase):
    def setUp(self):
        self.comercio = crear_usuario("plaza@ejemplo.es", Usuario.Rol.COMERCIO)
        self.entidad = crear_usuario("comedor@ejemplo.es", Usuario.Rol.ONG)
        self.lote = operaciones.reservar(crear_lote(self.comercio).pk, self.entidad)
        self.client.force_login(self.comercio)

    def test_pin_correcto_confirma_la_entrega(self):
        self.client.post(reverse("lotes:entregar", args=[self.lote.pk]), {"pin": self.lote.pin})
        self.lote.refresh_from_db()
        self.assertEqual(self.lote.estado, Lote.Estado.ENTREGADO)
        self.assertIsNotNone(self.lote.entregado_en)

    def test_pin_incorrecto_no_entrega(self):
        incorrecto = "0000" if self.lote.pin != "0000" else "1111"
        self.client.post(reverse("lotes:entregar", args=[self.lote.pk]), {"pin": incorrecto})
        self.lote.refresh_from_db()
        self.assertEqual(self.lote.estado, Lote.Estado.RESERVADO)

    def test_cinco_fallos_cambian_el_pin(self):
        pin_viejo = self.lote.pin
        incorrecto = "0000" if pin_viejo != "0000" else "1111"
        for _ in range(operaciones.MAX_INTENTOS_PIN):
            resultado = operaciones.entregar(self.lote, incorrecto)
        self.assertEqual(resultado, "pin_nuevo")
        self.lote.refresh_from_db()
        self.assertEqual(self.lote.estado, Lote.Estado.RESERVADO)
        self.assertEqual(self.lote.intentos_pin, 0)

    def test_otro_comercio_no_puede_validar_el_pin(self):
        otro = crear_usuario("otro@ejemplo.es", Usuario.Rol.COMERCIO)
        self.client.force_login(otro)
        r = self.client.post(reverse("lotes:entregar", args=[self.lote.pk]), {"pin": self.lote.pin})
        self.assertEqual(r.status_code, 404)


class CancelarYFranjasTests(TestCase):
    def setUp(self):
        self.comercio = crear_usuario("plaza@ejemplo.es", Usuario.Rol.COMERCIO)
        self.entidad = crear_usuario("comedor@ejemplo.es", Usuario.Rol.ONG)

    def test_cancelar_con_margen_lo_vuelve_a_publicar(self):
        lote = operaciones.reservar(crear_lote(self.comercio).pk, self.entidad)
        self.assertTrue(operaciones.cancelar(lote))
        lote.refresh_from_db()
        self.assertEqual(lote.estado, Lote.Estado.DISPONIBLE)
        self.assertIsNone(lote.entidad)
        self.assertEqual(lote.pin, "")

    def test_cancelar_sin_un_dia_de_margen_lo_retira(self):
        lote = operaciones.reservar(crear_lote(self.comercio, fecha=HOY()).pk, self.entidad)
        self.assertFalse(operaciones.cancelar(lote))
        lote.refresh_from_db()
        self.assertEqual(lote.estado, Lote.Estado.RETIRADO)

    def test_si_termina_la_franja_la_reserva_se_libera(self):
        lote = operaciones.reservar(crear_lote(self.comercio).pk, self.entidad)
        Lote.objects.filter(pk=lote.pk).update(recogida_fin=timezone.now() - datetime.timedelta(minutes=1))
        self.assertEqual(operaciones.cerrar_franjas_terminadas(), 1)
        lote.refresh_from_db()
        self.assertEqual(lote.estado, Lote.Estado.RETIRADO)
        self.assertEqual(lote.pin, "")

    def test_registro_de_donaciones_en_el_panel_del_comercio(self):
        lote = operaciones.reservar(crear_lote(self.comercio, kg=Decimal("2.50")).pk, self.entidad)
        operaciones.entregar(lote, lote.pin)
        self.client.force_login(self.comercio)
        r = self.client.get(reverse("cuentas:panel"))
        self.assertEqual(r.context["entregas"]["n"], 1)
        self.assertEqual(r.context["entregas"]["kg"], Decimal("2.50"))


class FormularioTests(TestCase):
    def setUp(self):
        self.client.force_login(crear_usuario("plaza@ejemplo.es", Usuario.Rol.COMERCIO))

    def test_hacen_falta_unidades_y_kilos(self):
        r = self.client.post(reverse("lotes:publicar"), datos_formulario(unidades="0", kg="0"))
        self.assertContains(r, "al menos 1 unidad")
        self.assertContains(r, "mayor que 0")
        self.assertFalse(Lote.objects.exists())

    def test_tipo_de_fecha_sin_opcion_vacia(self):
        r = self.client.get(reverse("lotes:publicar"))
        self.assertNotContains(r, "---------")

    def test_codigo_de_barras_con_digito_de_control_erroneo(self):
        # 3017624010701 es correcto; cambiando el último número deja de cuadrar.
        r = self.client.post(reverse("lotes:publicar"), datos_formulario(codigo_barras="3017624010702"))
        self.assertContains(r, "no es válido")
        self.assertFalse(Lote.objects.exists())


class PrioridadTests(TestCase):
    """La entidad ve primero lo que antes se estropea."""

    def setUp(self):
        self.comercio = crear_usuario("tienda@ejemplo.es", Usuario.Rol.COMERCIO)
        self.entidad = crear_usuario("ong@ejemplo.es", Usuario.Rol.ONG)

    def test_caducidad_cercana_primero_y_preferente_despues(self):
        pref = crear_lote(self.comercio, nombre="Galletas", tipo_fecha=Lote.TipoFecha.PREFERENTE,
                          fecha=HOY() - datetime.timedelta(days=3))
        lejos = crear_lote(self.comercio, nombre="Queso", fecha=HOY() + datetime.timedelta(days=5))
        hoy = crear_lote(self.comercio, nombre="Ensalada", fecha=HOY())
        orden = list(operaciones.lotes_visibles_para(self.entidad))
        self.assertEqual(orden, [hoy, lejos, pref])

    def test_empate_gana_la_franja_que_acaba_antes(self):
        ahora = timezone.now()
        tarde = crear_lote(self.comercio, nombre="A", recogida_fin=ahora + datetime.timedelta(hours=5))
        pronto = crear_lote(self.comercio, nombre="B", recogida_fin=ahora + datetime.timedelta(hours=1))
        self.assertEqual(list(operaciones.lotes_visibles_para(self.entidad)), [pronto, tarde])

    def test_urgente_si_caduca_hoy_o_manana(self):
        self.assertTrue(crear_lote(self.comercio, fecha=HOY() + datetime.timedelta(days=1)).urgente)
        self.assertFalse(crear_lote(self.comercio, fecha=HOY() + datetime.timedelta(days=2)).urgente)
        self.assertFalse(crear_lote(self.comercio, tipo_fecha=Lote.TipoFecha.PREFERENTE, fecha=HOY()).urgente)


class MapaTests(TestCase):
    def setUp(self):
        self.entidad = crear_usuario("ong@ejemplo.es", Usuario.Rol.ONG)

    def test_el_panel_lleva_un_punto_por_comercio_con_lotes(self):
        con = crear_usuario("con@ejemplo.es", Usuario.Rol.COMERCIO)
        con.latitud, con.longitud = Decimal("40.358"), Decimal("-3.900")
        con.save()
        sin = crear_usuario("sin@ejemplo.es", Usuario.Rol.COMERCIO)
        crear_lote(con); crear_lote(con); crear_lote(sin)
        self.client.force_login(self.entidad)
        r = self.client.get(reverse("cuentas:panel"))
        self.assertEqual(len(r.context["mapa_comercios"]), 1)
        self.assertEqual(r.context["mapa_comercios"][0]["n"], 2)
        self.assertContains(r, 'id="datos-mapa"')


class LugarDeRecogidaTests(TestCase):
    """El lote se guarda con el punto desde el que se publica (GPS del móvil)."""

    def setUp(self):
        self.comercio = crear_usuario("plaza@ejemplo.es", Usuario.Rol.COMERCIO)
        self.comercio.latitud, self.comercio.longitud = Decimal("40.358900"), Decimal("-3.899200")
        self.comercio.save()
        self.client.force_login(self.comercio)

    def test_guarda_la_ubicacion_desde_la_que_se_publica(self):
        self.client.post(reverse("lotes:publicar"), datos_formulario(
            latitud="40.354000", longitud="-3.912000", direccion_recogida="Calle de prueba, 2 · Villaviciosa de Odón"))
        lote = Lote.objects.get()
        self.assertEqual(lote.punto_mapa, (40.354, -3.912))
        self.assertEqual(lote.lugar_recogida, "Calle de prueba, 2 · Villaviciosa de Odón")

    def test_sin_ubicacion_usa_la_tienda(self):
        self.client.post(reverse("lotes:publicar"), datos_formulario())
        lote = Lote.objects.get()
        self.assertEqual(lote.punto_mapa, (40.3589, -3.8992))
        self.assertEqual(lote.lugar_recogida, "C/ Mayor, 1")

    def test_ubicacion_fuera_de_la_zona_no_se_guarda(self):
        self.client.post(reverse("lotes:publicar"), datos_formulario(
            latitud="41.390000", longitud="2.170000", direccion_recogida="Barcelona"))
        lote = Lote.objects.get()
        self.assertIsNone(lote.latitud)
        self.assertEqual(lote.lugar_recogida, "C/ Mayor, 1")

    def test_el_mapa_de_la_entidad_pone_el_punto_donde_se_publico(self):
        from cuentas.views import comercios_en_mapa
        crear_lote(self.comercio, latitud=Decimal("40.354000"), longitud=Decimal("-3.912000"),
                   direccion_recogida="Calle de prueba, 2")
        crear_lote(self.comercio)  # este, en la tienda
        puntos = sorted(comercios_en_mapa(Lote.objects.all()), key=lambda p: p["lat"])
        self.assertEqual(len(puntos), 2)
        self.assertEqual((puntos[0]["lat"], puntos[0]["direccion"]), (40.354, "Calle de prueba, 2"))
