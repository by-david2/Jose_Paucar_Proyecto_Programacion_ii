from django.contrib import messages
from django.contrib.auth.decorators import login_required, permission_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render

from servicios.forms import OrdenTrabajoForm
from servicios.models import OrdenTrabajo
from servicios.permisos import puede_modificar_orden
from servicios.views.utils import paginar

@login_required
def orden_list(request):
    ordenes = OrdenTrabajo.objects.select_related("servicio", "creado_por")
    estado = request.GET.get("estado", "")
    if estado not in OrdenTrabajo.Estado.values:
        estado = ""
    if estado:
        ordenes = ordenes.filter(estado=estado)

    paginacion = paginar(request, ordenes)
    return render(request, "servicios/ordenes/lista.html", {
        "ordenes": paginacion["page_obj"],
        "estado": estado,
        "estados": OrdenTrabajo.Estado.choices,
        **paginacion,
    })

@login_required
def orden_detail(request, pk):
    orden = get_object_or_404(
        OrdenTrabajo.objects.select_related("servicio__categoria", "creado_por"), pk=pk
    )
    return render(request, "servicios/ordenes/detalle.html", {"orden": orden})

@login_required
@permission_required("servicios.add_ordentrabajo", raise_exception=True)
def orden_create(request):
    if request.method == "POST":
        form = OrdenTrabajoForm(request.POST)
        if form.is_valid():
            orden = form.save(commit=False)
            orden.creado_por = request.user
            orden.save()
            messages.success(request, "Orden de trabajo creada exitosamente.")
            return redirect(orden)
    else:
        form = OrdenTrabajoForm()
    return render(request, "servicios/ordenes/formulario.html", {
        "form": form,
        "titulo": "Nueva orden de trabajo",
        "volver_url": "servicios:orden_list",
    })

@login_required
@permission_required("servicios.change_ordentrabajo", raise_exception=True)
def orden_update(request, pk):
    orden = get_object_or_404(OrdenTrabajo, pk=pk)
    if not puede_modificar_orden(request.user, orden):
        raise PermissionDenied
    if request.method == "POST":
        form = OrdenTrabajoForm(request.POST, instance=orden)
        if form.is_valid():
            form.save()
            messages.success(request, "Orden de trabajo actualizada exitosamente.")
            return redirect(orden)
    else:
        form = OrdenTrabajoForm(instance=orden)
    return render(request, "servicios/ordenes/formulario.html", {
        "form": form,
        "titulo": "Editar orden de trabajo",
        "volver_url": "servicios:orden_list",
    })

@login_required
@permission_required("servicios.delete_ordentrabajo", raise_exception=True)
def orden_delete(request, pk):
    orden = get_object_or_404(OrdenTrabajo, pk=pk)
    if not puede_modificar_orden(request.user, orden):
        raise PermissionDenied
    if request.method == "POST":
        orden.delete()
        messages.success(request, "Orden de trabajo eliminada.")
        return redirect("servicios:orden_list")
    return render(request, "servicios/ordenes/confirmar_borrado.html", {
        "objeto": orden,
        "titulo": "Borrar esta orden de trabajo?",
        "volver_url": "servicios:orden_list",
    })
