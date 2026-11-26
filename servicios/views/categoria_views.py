from django.contrib import messages
from django.contrib.auth.decorators import login_required, permission_required
from django.db.models import Count, ProtectedError
from django.shortcuts import get_object_or_404, redirect, render

from servicios.forms import CategoriaForm
from servicios.models import Categoria
from servicios.views.utils import paginar

@login_required
def categoria_list(request):
    categorias = Categoria.objects.annotate(total_servicios=Count("servicios")).order_by("nombre")
    paginacion = paginar(request, categorias)
    return render(request, "servicios/categorias/lista.html", {
        "categorias": paginacion["page_obj"],
        **paginacion,
    })

@login_required
def categoria_detail(request, pk):
    categoria = get_object_or_404(Categoria.objects.prefetch_related("servicios"), pk=pk)
    return render(request, "servicios/categorias/detalle.html", {"categoria": categoria})

@login_required
@permission_required("servicios.add_categoria", raise_exception=True)
def categoria_create(request):
    if request.method == "POST":
        form = CategoriaForm(request.POST)
        if form.is_valid():
            objeto = form.save()
            messages.success(request, "Categoria creada exitosamente.")
            return redirect(objeto)
    else:
        form = CategoriaForm()
    return render(request, "servicios/categorias/formulario.html", {
        "form": form,
        "titulo": "Nueva categoria",
        "volver_url": "servicios:categoria_list",
    })

@login_required
@permission_required("servicios.change_categoria", raise_exception=True)
def categoria_update(request, pk):
    objeto = get_object_or_404(Categoria, pk=pk)
    if request.method == "POST":
        form = CategoriaForm(request.POST, instance=objeto)
        if form.is_valid():
            form.save()
            messages.success(request, "Categoría actualizada exitosamente.")
            return redirect(objeto)
    else:
        form = CategoriaForm(instance=objeto)
    return render(request, "servicios/categorias/formulario.html", {
        "form": form,
        "titulo": "Editar categoria",
        "volver_url": "servicios:categoria_list",
    })

@login_required
@permission_required("servicios.delete_categoria", raise_exception=True)
def categoria_delete(request, pk):
    objeto = get_object_or_404(Categoria, pk=pk)
    if request.method == "POST":
        try:
            objeto.delete()
        except ProtectedError:
            messages.error(
                request,
                "No se puede borrar: la categoria todavia tiene servicios. Borralos o muevelos a otra categoria primero.",
            )
            return redirect("servicios:categoria_list")
        messages.success(request, "Categoria eliminada.")
        return redirect("servicios:categoria_list")
    return render(request, "servicios/categorias/confirmar_borrado.html", {
        "objeto": objeto,
        "titulo": "Borrar esta categoria?",
        "volver_url": "servicios:categoria_list",
    })
