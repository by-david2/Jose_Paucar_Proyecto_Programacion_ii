from django.contrib.auth.models import Group, Permission

GRUPO_ADMIN = "administradores"
GRUPO_CONSULTOR = "consultores"

MODELOS = ["categoria", "repuesto", "servicio", "ordentrabajo"]

def es_administrador(user):
    if not user.is_authenticated:
        return False
    return user.is_superuser or user.groups.filter(name=GRUPO_ADMIN).exists()

def puede_modificar_orden(user, orden):
    if not user.is_authenticated:
        return False
    return es_administrador(user) or orden.creado_por_id == user.pk

def _permisos(codenames):
    return Permission.objects.filter(
        content_type__app_label="servicios", codename__in=codenames
    )

def crear_grupos():
    todos = [f"{accion}_{m}" for m in MODELOS for accion in ("add", "change", "delete", "view")]
    admin, _ = Group.objects.get_or_create(name=GRUPO_ADMIN)
    admin.permissions.set(_permisos(todos))
    consultor_perms = [f"view_{m}" for m in MODELOS] + [
        "add_ordentrabajo", "change_ordentrabajo", "delete_ordentrabajo",
    ]
    consultor, _ = Group.objects.get_or_create(name=GRUPO_CONSULTOR)
    consultor.permissions.set(_permisos(consultor_perms))
    return admin, consultor
