from django.db import models
from django.urls import reverse

class Repuesto(models.Model):
    nombre = models.CharField(max_length=80, unique=True)
    class Meta:
        ordering = ["nombre"]
        verbose_name = "repuesto"
        verbose_name_plural = "repuestos"

    def __str__(self):
        return self.nombre

    def get_absolute_url(self):
        return reverse("servicios:repuesto_detail", kwargs={"pk": self.pk})
