from django.contrib import admin
from servicios.models import Categoria, OrdenTrabajo, Repuesto, Servicio

@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ("nombre", "descripcion")
    search_fields = ("nombre", "descripcion")
    list_filter = ("nombre",)

@admin.register(Repuesto)
class RepuestoAdmin(admin.ModelAdmin):
    list_display = ("nombre",)
    search_fields = ("nombre",)
    list_filter = ("servicios__categoria",)

@admin.register(Servicio)
class ServicioAdmin(admin.ModelAdmin):
    list_display = ("nombre", "categoria", "tipo_vehiculo", "precio", "disponible")
    list_filter = ("categoria", "tipo_vehiculo", "disponible")
    search_fields = ("nombre", "descripcion")
    filter_horizontal = ("repuestos",)

@admin.register(OrdenTrabajo)
class OrdenTrabajoAdmin(admin.ModelAdmin):
    list_display = ("id", "placa", "cliente", "servicio", "estado", "fecha_ingreso", "creado_por")
    list_filter = ("estado", "fecha_ingreso", "servicio__categoria")
    search_fields = ("placa", "cliente", "observaciones")
    readonly_fields = ("creado_por",)

    def save_model(self, request, obj, form, change):
        if not obj.creado_por_id:
            obj.creado_por = request.user
        super().save_model(request, obj, form, change)
