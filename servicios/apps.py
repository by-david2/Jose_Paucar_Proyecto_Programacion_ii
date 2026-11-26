from django.apps import AppConfig
from django.db.models.signals import post_migrate

def _crear_grupos_tras_migrate(sender, **kwargs):
    from django.contrib.auth.management import create_permissions
    from servicios.permisos import crear_grupos
    create_permissions(sender, verbosity=0, using=kwargs.get("using", "default"))
    crear_grupos()

class ServiciosConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "servicios"

    def ready(self):
        post_migrate.connect(_crear_grupos_tras_migrate, sender=self)
