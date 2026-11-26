from django.conf import settings
from django.db import models
from django.urls import reverse
from django.utils import timezone
from servicios.models.servicio import Servicio

class OrdenTrabajo(models.Model):
    """Entidad principal: un vehiculo que ingresa al taller por un servicio."""
    class Estado(models.TextChoices):
        PENDIENTE = "PENDIENTE", "Pendiente"
        EN_PROCESO = "EN_PROCESO", "En proceso"
        ENTREGADO = "ENTREGADO", "Entregado"

    cliente = models.CharField(max_length=100)
    placa = models.CharField(max_length=10)
    servicio = models.ForeignKey(
        Servicio,
        on_delete=models.PROTECT,
        related_name="ordenes",
    )
    estado = models.CharField(
        max_length=10,
        choices=Estado.choices,
        default=Estado.PENDIENTE,
    )
    fecha_ingreso = models.DateField("fecha de ingreso", default=timezone.localdate)
    fecha_entrega = models.DateField("fecha de entrega", null=True, blank=True)
    observaciones = models.TextField(blank=True)
    creado_por = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="ordenes_creadas",
    )
    class Meta:
        ordering = ["-fecha_ingreso", "-id"]
        verbose_name = "orden de trabajo"
        verbose_name_plural = "ordenes de trabajo"

    def __str__(self):
        return f"Orden #{self.pk} , {self.placa} ({self.cliente})"

    def get_absolute_url(self):
        return reverse("servicios:orden_detail", kwargs={"pk": self.pk})
