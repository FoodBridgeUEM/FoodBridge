"""
Modelo de la app "lotes".

Un lote es un grupo de productos que un comercio dona de una vez,
por ejemplo "6 packs de yogures que caducan el viernes".
"""

from django.conf import settings
from django.db import models
from django.utils import timezone


class Lote(models.Model):
    class Categoria(models.TextChoices):
        FRUTA_VERDURA = "fruta_verdura", "Fruta y verdura"
        PAN_BOLLERIA = "pan_bolleria", "Pan y bollería"
        LACTEOS = "lacteos", "Lácteos y huevos"
        CARNE_PESCADO = "carne_pescado", "Carne y pescado"
        PLATOS = "platos", "Platos preparados"
        DESPENSA = "despensa", "Despensa"
        CONGELADOS = "congelados", "Congelados"
        BEBIDAS = "bebidas", "Bebidas"
        OTROS = "otros", "Otros"

    class TipoFecha(models.TextChoices):
        # Pasada la fecha de caducidad NO se puede donar (riesgo para la salud).
        CADUCIDAD = "caducidad", "Fecha de caducidad"
        # Pasada la de consumo preferente SÍ se puede donar (solo pierde calidad).
        PREFERENTE = "preferente", "Consumo preferente"

    class Estado(models.TextChoices):
        DISPONIBLE = "disponible", "Disponible"
        RESERVADO = "reservado", "Reservado"
        ENTREGADO = "entregado", "Entregado"
        RETIRADO = "retirado", "Retirado"

    # --- Quién lo dona ---
    comercio = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        related_name="lotes_publicados", verbose_name="comercio",
    )

    # --- Qué es (se puede rellenar solo escaneando el código de barras) ---
    codigo_barras = models.CharField("código de barras", max_length=14, blank=True)
    nombre = models.CharField("producto", max_length=120)
    marca = models.CharField("marca", max_length=80, blank=True)
    categoria = models.CharField("categoría", max_length=20, choices=Categoria.choices)
    foto = models.ImageField("foto", upload_to="lotes/%Y/%m/", blank=True)
    foto_url = models.URLField(
        "foto de Open Food Facts", blank=True,
        help_text="Se rellena sola al escanear un producto que está en Open Food Facts.",
    )
    alergenos = models.CharField("alérgenos", max_length=200, blank=True)
    observaciones = models.CharField(
        "observaciones", max_length=200, blank=True,
        help_text="Por ejemplo: mantener en frío, traer cajas…",
    )

    # --- Cuánto ---
    unidades = models.PositiveIntegerField("unidades")
    kg = models.DecimalField("peso total (kg)", max_digits=7, decimal_places=2)

    # --- Fechas ---
    tipo_fecha = models.CharField("tipo de fecha", max_length=12, choices=TipoFecha.choices)
    fecha = models.DateField("fecha que aparece en el envase")
    recogida_inicio = models.DateTimeField("recogida desde")
    recogida_fin = models.DateTimeField("recogida hasta")

    # --- Estado de la donación ---
    estado = models.CharField(
        "estado", max_length=12, choices=Estado.choices, default=Estado.DISPONIBLE
    )
    entidad = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True,
        related_name="lotes_reservados", verbose_name="entidad que lo reserva",
    )
    # --- Dónde se recoge: el punto desde el que se publicó (GPS del móvil). Si está vacío, la dirección de la tienda.
    latitud = models.DecimalField("latitud de recogida", max_digits=9, decimal_places=6, null=True, blank=True)
    longitud = models.DecimalField("longitud de recogida", max_digits=9, decimal_places=6, null=True, blank=True)
    direccion_recogida = models.CharField(
        "dirección de recogida", max_length=200, blank=True,
        help_text="Se rellena sola con la ubicación del móvil al publicar (OpenStreetMap).",
    )

    pin = models.CharField("PIN de recogida", max_length=4, blank=True)
    intentos_pin = models.PositiveSmallIntegerField("intentos de PIN fallidos", default=0)
    motivo_retirada = models.CharField("motivo de la retirada", max_length=120, blank=True)

    creado_en = models.DateTimeField("publicado el", auto_now_add=True)
    reservado_en = models.DateTimeField("reservado el", null=True, blank=True)
    entregado_en = models.DateTimeField("entregado el", null=True, blank=True)

    class Meta:
        verbose_name = "lote"
        verbose_name_plural = "lotes"
        ordering = ["recogida_fin"]

    @property
    def lugar_recogida(self):
        """La dirección donde se recoge: la del punto marcado al publicar o, si no, la de la tienda."""
        return self.direccion_recogida or self.comercio.direccion

    @property
    def punto_mapa(self):
        """(latitud, longitud) para el mapa: el punto del lote o, si no tiene, el de la tienda."""
        if self.latitud is not None and self.longitud is not None:
            return float(self.latitud), float(self.longitud)
        if self.comercio.en_mapa:
            return float(self.comercio.latitud), float(self.comercio.longitud)
        return None

    def __str__(self):
        return f"{self.nombre} · {self.comercio.nombre_entidad}"

    # --- Atajos para las plantillas y las reglas ---
    @property
    def dias_restantes(self):
        """Días que quedan hasta la fecha del envase (0 = hoy, negativo = ya pasó)."""
        return (self.fecha - timezone.localdate()).days

    @property
    def urgente(self):
        """Caduca hoy o mañana: la entidad lo ve marcado en rojo."""
        return self.tipo_fecha == self.TipoFecha.CADUCIDAD and self.dias_restantes <= 1

    @property
    def franja_terminada(self):
        return timezone.now() >= self.recogida_fin

    @property
    def puede_volver_a_publicarse(self):
        """Regla del proyecto: si la entidad cancela, vuelve a publicarse solo si le queda al menos 1 día."""
        return self.dias_restantes >= 1 and not self.franja_terminada

    @property
    def imagen(self):
        """La foto subida por el comercio o, si no hay, la de Open Food Facts."""
        if self.foto:
            return self.foto.url
        return self.foto_url
