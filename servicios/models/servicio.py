from django.db import models
from django.urls import reverse
from servicios.models.categoria import Categoria
from servicios.models.repuesto import Repuesto

class Servicio(models.Model):
    class TipoVehiculo(models.TextChoices):
        MOTO = "MOTO", "Moto"
        AUTO = "AUTO", "Auto"
        CAMIONETA = "CAMIONETA", "Camioneta"

    nombre = models.CharField(max_length=80)
    descripcion = models.TextField("descripcion", blank=True)
    precio = models.DecimalField(max_digits=6, decimal_places=2)
    tipo_vehiculo = models.CharField(
        "tipo de vehiculo",
        max_length=10,
        choices=TipoVehiculo.choices,
        default=TipoVehiculo.AUTO,
    )
    disponible = models.BooleanField(default=True)
    categoria = models.ForeignKey(
        Categoria,
        on_delete=models.PROTECT,
        related_name="servicios",
    )
    repuestos = models.ManyToManyField(
        Repuesto,
        blank=True,
        related_name="servicios",
    )
    creado_en = models.DateTimeField("creado en", auto_now_add=True)

    class Meta:
        ordering = ["nombre"]
        verbose_name = "servicio"
        verbose_name_plural = "servicios"

    def __str__(self):
        return f"{self.nombre} ({self.get_tipo_vehiculo_display()})"

    def get_absolute_url(self):
        return reverse("servicios:servicio_detail", kwargs={"pk": self.pk})
