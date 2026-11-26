from django.db.models import Avg
from django.shortcuts import render
from servicios.models import Categoria, OrdenTrabajo, Repuesto, Servicio

def home(request):
    promedio = Servicio.objects.filter(disponible=True).aggregate(
        promedio=Avg("precio")
    )["promedio"]
    contexto = {
        "total_categorias": Categoria.objects.count(),
        "total_servicios": Servicio.objects.count(),
        "total_repuestos": Repuesto.objects.count(),
        "total_ordenes": OrdenTrabajo.objects.count(),
        "disponibles": Servicio.objects.filter(disponible=True).count(),
        "pendientes": OrdenTrabajo.objects.exclude(
            estado=OrdenTrabajo.Estado.ENTREGADO
        ).count(),
        "precio_promedio": promedio,
        "categorias": Categoria.objects.prefetch_related("servicios"),
    }
    return render(request, "servicios/home.html", contexto)
