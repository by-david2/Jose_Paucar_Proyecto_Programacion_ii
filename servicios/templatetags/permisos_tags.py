from django import template
from servicios.permisos import puede_modificar_orden

register = template.Library()

@register.filter
def puede_modificar(orden, user):
    return puede_modificar_orden(user, orden)
