from django.urls import path
from servicios import views

urlpatterns = [
    path("ordenes/", views.orden_list, name="orden_list"),
    path("ordenes/nueva/", views.orden_create, name="orden_create"),
    path("ordenes/<int:pk>/", views.orden_detail, name="orden_detail"),
    path("ordenes/<int:pk>/editar/", views.orden_update, name="orden_update"),
    path("ordenes/<int:pk>/borrar/", views.orden_delete, name="orden_delete"),
]
