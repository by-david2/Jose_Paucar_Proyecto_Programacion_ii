from django.contrib import messages
from django.contrib.auth.decorators import login_required, permission_required
from django.db.models import Count
from django.shortcuts import get_object_or_404, redirect, render

from servicios.forms import RepuestoForm
from servicios.models import Repuesto
from servicios.views.utils import paginar

@login_required
def repuesto_list(request):
    repuestos = Repuesto.objects.annotate(total_servicios=Count("servicios")).order_by("nombre")
    paginacion = paginar(request, repuestos)
    return render(request, "servicios/repuestos/lista.html", {
        "repuestos": paginacion["page_obj"],
        **paginacion,
    })

@login_required
def repuesto_detail(request, pk):
    repuesto = get_object_or_404(Repuesto.objects.prefetch_related("servicios"), pk=pk)
    return render(request, "servicios/repuestos/detalle.html", {"repuesto": repuesto})

@login_required
@permission_required("servicios.add_repuesto", raise_exception=True)
def repuesto_create(request):
    if request.method == "POST":
        form = RepuestoForm(request.POST)
        if form.is_valid():
            objeto = form.save()
            messages.success(request, "Repuesto creado exitosamente.")
            return redirect(objeto)
    else:
        form = RepuestoForm()
    return render(request, "servicios/repuestos/formulario.html", {
        "form": form,
        "titulo": "Nuevo repuesto",
        "volver_url": "servicios:repuesto_list",
    })

@login_required
@permission_required("servicios.change_repuesto", raise_exception=True)
def repuesto_update(request, pk):
    objeto = get_object_or_404(Repuesto, pk=pk)
    if request.method == "POST":
        form = RepuestoForm(request.POST, instance=objeto)
        if form.is_valid():
            form.save()
            messages.success(request, "Repuesto actualizado exitosamente.")
            return redirect(objeto)
    else:
        form = RepuestoForm(instance=objeto)
    return render(request, "servicios/repuestos/formulario.html", {
        "form": form,
        "titulo": "Editar repuesto",
        "volver_url": "servicios:repuesto_list",
    })

@login_required
@permission_required("servicios.delete_repuesto", raise_exception=True)
def repuesto_delete(request, pk):
    objeto = get_object_or_404(Repuesto, pk=pk)
    if request.method == "POST":
        objeto.delete()
        messages.success(request, "Repuesto eliminado.")
        return redirect("servicios:repuesto_list")
    return render(request, "servicios/repuestos/confirmar_borrado.html", {
        "objeto": objeto,
        "titulo": "Borrar este repuesto?",
        "volver_url": "servicios:repuesto_list",
    })
