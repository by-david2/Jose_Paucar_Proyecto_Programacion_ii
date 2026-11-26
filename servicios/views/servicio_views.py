from django.contrib import messages
from django.contrib.auth.decorators import login_required, permission_required
from django.db.models import ProtectedError
from django.shortcuts import get_object_or_404, redirect, render

from servicios.forms import ServicioForm
from servicios.models import Categoria, Servicio
from servicios.views.utils import paginar

ORDENES_SERVICIO = {
    "nombre": "nombre",
    "precio": "precio",
    "-precio": "-precio",
}

@login_required
def servicio_list(request):
    servicios = Servicio.objects.select_related("categoria")
    categoria_id = request.GET.get("categoria", "")
    categoria_filtrada = None
    if categoria_id.isdigit():
        servicios = servicios.filter(categoria_id=int(categoria_id))
        categoria_filtrada = Categoria.objects.filter(pk=int(categoria_id)).first()
    orden = request.GET.get("orden", "nombre")
    if orden not in ORDENES_SERVICIO:
        orden = "nombre"
    servicios = servicios.order_by(ORDENES_SERVICIO[orden])
    paginacion = paginar(request, servicios)
    return render(request, "servicios/servicios/lista.html", {
        "servicios": paginacion["page_obj"],
        "categoria_filtrada": categoria_filtrada,
        "orden": orden,
        **paginacion,
    })

@login_required
def servicio_detail(request, pk):
    servicio = get_object_or_404(
        Servicio.objects.select_related("categoria").prefetch_related("repuestos", "ordenes"),
        pk=pk,
    )
    return render(request, "servicios/servicios/detalle.html", {"servicio": servicio})

@login_required
@permission_required("servicios.add_servicio", raise_exception=True)
def servicio_create(request):
    if request.method == "POST":
        form = ServicioForm(request.POST)
        if form.is_valid():
            objeto = form.save()
            messages.success(request, "Servicio creado exitosamente.")
            return redirect(objeto)
    else:
        form = ServicioForm()
    return render(request, "servicios/servicios/formulario.html", {
        "form": form,
        "titulo": "Nuevo servicio",
        "volver_url": "servicios:servicio_list",
    })

@login_required
@permission_required("servicios.change_servicio", raise_exception=True)
def servicio_update(request, pk):
    objeto = get_object_or_404(Servicio, pk=pk)
    if request.method == "POST":
        form = ServicioForm(request.POST, instance=objeto)
        if form.is_valid():
            form.save()
            messages.success(request, "Servicio actualizado exitosamente.")
            return redirect(objeto)
    else:
        form = ServicioForm(instance=objeto)
    return render(request, "servicios/servicios/formulario.html", {
        "form": form,
        "titulo": "Editar servicio",
        "volver_url": "servicios:servicio_list",
    })

@login_required
@permission_required("servicios.delete_servicio", raise_exception=True)
def servicio_delete(request, pk):
    objeto = get_object_or_404(Servicio, pk=pk)
    if request.method == "POST":
        try:
            objeto.delete()
        except ProtectedError:
            messages.error(
                request,
                "No se puede borrar: el servicio ya tiene ordenes de trabajo registradas.",
            )
            return redirect("servicios:servicio_list")
        messages.success(request, "Servicio eliminado.")
        return redirect("servicios:servicio_list")
    return render(request, "servicios/servicios/confirmar_borrado.html", {
        "objeto": objeto,
        "titulo": "Borrar este servicio?",
        "volver_url": "servicios:servicio_list",
    })
