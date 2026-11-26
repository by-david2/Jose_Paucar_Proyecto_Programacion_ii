from django.urls import path
from servicios import views

urlpatterns = [
    path("registro/", views.registro, name="registro"),
    path("entrar/", views.login_view, name="login"),
    path("salir/", views.logout_view, name="logout"),
]
