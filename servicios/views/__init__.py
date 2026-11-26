from servicios.views.home_views import home
from servicios.views.auth_views import login_view, logout_view, registro
from servicios.views.categoria_views import (
    categoria_create, categoria_delete, categoria_detail,
    categoria_list, categoria_update,
)
from servicios.views.repuesto_views import (
    repuesto_create, repuesto_delete, repuesto_detail,
    repuesto_list, repuesto_update,
)
from servicios.views.servicio_views import (
    servicio_create, servicio_delete, servicio_detail,
    servicio_list, servicio_update,
)
from servicios.views.orden_views import (
    orden_create, orden_delete, orden_detail,
    orden_list, orden_update,
)
