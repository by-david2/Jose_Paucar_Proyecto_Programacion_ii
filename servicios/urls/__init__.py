from django.urls import path

from servicios import views
from servicios.urls.auth_urls import urlpatterns as auth_urls
from servicios.urls.categoria_urls import urlpatterns as categoria_urls
from servicios.urls.orden_urls import urlpatterns as orden_urls
from servicios.urls.repuesto_urls import urlpatterns as repuesto_urls
from servicios.urls.servicio_urls import urlpatterns as servicio_urls

app_name = "servicios"

urlpatterns = (
    [path("", views.home, name="home")]
    + auth_urls
    + categoria_urls
    + servicio_urls
    + repuesto_urls
    + orden_urls
)
