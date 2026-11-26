from django.urls import path
from servicios import views

urlpatterns = [
    path("repuestos/", views.repuesto_list, name="repuesto_list"),
    path("repuestos/nuevo/", views.repuesto_create, name="repuesto_create"),
    path("repuestos/<int:pk>/", views.repuesto_detail, name="repuesto_detail"),
    path("repuestos/<int:pk>/editar/", views.repuesto_update, name="repuesto_update"),
    path("repuestos/<int:pk>/borrar/", views.repuesto_delete, name="repuesto_delete"),
]
