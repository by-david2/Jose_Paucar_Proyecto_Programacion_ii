from django.core.management.base import BaseCommand
from servicios.permisos import crear_grupos

class Command(BaseCommand):
    help = "Crea los grupos administradores y consultores con sus permisos."

    def handle(self, *args, **options):
        admin, consultor = crear_grupos()
        self.stdout.write(self.style.SUCCESS(
            f"Grupos listos: {admin.name} ({admin.permissions.count()} permisos), "
            f"{consultor.name} ({consultor.permissions.count()} permisos)."
        ))
