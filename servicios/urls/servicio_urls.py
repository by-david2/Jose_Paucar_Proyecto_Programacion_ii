from django.urls import path
from servicios import views

urlpatterns = [
    path("servicios/", views.servicio_list, name="servicio_list"),
    path("servicios/nuevo/", views.servicio_create, name="servicio_create"),
    path("servicios/<int:pk>/", views.servicio_detail, name="servicio_detail"),
    path("servicios/<int:pk>/editar/", views.servicio_update, name="servicio_update"),
    path("servicios/<int:pk>/borrar/", views.servicio_delete, name="servicio_delete"),
]
