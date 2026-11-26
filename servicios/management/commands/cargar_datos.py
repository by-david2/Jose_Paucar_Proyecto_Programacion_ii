from datetime import timedelta

from django.contrib.auth.models import Group, User
from django.core.management.base import BaseCommand
from django.utils import timezone
from servicios.models import Categoria, OrdenTrabajo, Repuesto, Servicio
from servicios.permisos import GRUPO_ADMIN, GRUPO_CONSULTOR, crear_grupos

USUARIOS = [
    ("superadmin", "superadmin@taller.test", "Super12345*", None, True),
    ("administrador1", "admin1@taller.test", "Admin12345*", GRUPO_ADMIN, False),
    ("consultor1", "consultor1@taller.test", "Consul12345*", GRUPO_CONSULTOR, False),
    ("consultor2", "consultor2@taller.test", "Consul12345*", GRUPO_CONSULTOR, False),
]

CATEGORIAS = [
    ("Mantenimiento", "Revisiones y cambios periodicos."),
    ("Frenos", "Seguridad y sistema de frenado."),
    ("Motor", "Diagnostico y reparacion del motor."),
    ("Suspension", "Amortiguadores, rotulas y direccion."),
    ("Electrico", "Bateria, alternador y luces."),
]

REPUESTOS = [
    "Aceite 10W-40", "Filtro de aceite", "Pastillas de freno", "Bujias",
    "Amortiguador delantero", "Bateria 12V", "Filtro de aire",
]

T = Servicio.TipoVehiculo
SERVICIOS = [
    ("Cambio de aceite", "Mantenimiento", "25.00", T.AUTO, True, ["Aceite 10W-40", "Filtro de aceite"]),
    ("Revision general", "Mantenimiento", "18.00", T.MOTO, False, []),
    ("Cambio de pastillas", "Frenos", "40.00", T.CAMIONETA, True, ["Pastillas de freno"]),
    ("Afinamiento completo", "Motor", "65.50", T.AUTO, True, ["Bujias", "Filtro de aire", "Aceite 10W-40"]),
    ("Cambio de amortiguadores", "Suspension", "120.00", T.CAMIONETA, True, ["Amortiguador delantero"]),
    ("Cambio de bateria", "Electrico", "55.00", T.AUTO, True, ["Bateria 12V"]),
]

E = OrdenTrabajo.Estado
ORDENES = [
    ("Carlos Perez", "PBA-1234", "Cambio de aceite", E.ENTREGADO, 10, True, "consultor1"),
    ("Maria Gomez", "PCD-5678", "Cambio de pastillas", E.EN_PROCESO, 4, False, "consultor1"),
    ("Luis Andrade", "ABC-1020", "Afinamiento completo", E.PENDIENTE, 2, False, "consultor2"),
    ("Ana Torres", "GHI-3344", "Cambio de bateria", E.ENTREGADO, 8, True, "consultor2"),
    ("Jorge Salazar", "XYZ-9087", "Cambio de amortiguadores", E.PENDIENTE, 1, False, "administrador1"),
    ("Elena Vera", "JKL-7710", "Cambio de aceite", E.EN_PROCESO, 3, False, "consultor1"),
]

class Command(BaseCommand):
    help = "Carga grupos, usuarios de prueba y datos de ejemplo (idempotente)."
    def handle(self, *args, **options):
        crear_grupos()

        usuarios = {}
        for username, email, password, grupo, es_super in USUARIOS:
            user, creado = User.objects.get_or_create(username=username, defaults={"email": email})
            if creado:
                user.set_password(password)
            user.is_superuser = es_super
            user.is_staff = es_super or grupo == GRUPO_ADMIN
            user.save()
            if grupo:
                user.groups.add(Group.objects.get(name=grupo))
            usuarios[username] = user

        categorias = {
            n: Categoria.objects.get_or_create(nombre=n, defaults={"descripcion": d})[0]
            for n, d in CATEGORIAS
        }
        repuestos = {n: Repuesto.objects.get_or_create(nombre=n)[0] for n in REPUESTOS}

        servicios = {}
        for nombre, cat, precio, tipo, disponible, reps in SERVICIOS:
            servicio, creado = Servicio.objects.get_or_create(
                nombre=nombre, tipo_vehiculo=tipo,
                defaults={"categoria": categorias[cat], "precio": precio, "disponible": disponible},
            )
            if creado:
                servicio.repuestos.set([repuestos[r] for r in reps])
            servicios[nombre] = servicio

        hoy = timezone.localdate()
        for cliente, placa, srv, estado, dias, entregada, creador in ORDENES:
            ingreso = hoy - timedelta(days=dias)
            OrdenTrabajo.objects.get_or_create(
                placa=placa, servicio=servicios[srv],
                defaults={
                    "cliente": cliente, "estado": estado, "fecha_ingreso": ingreso,
                    "fecha_entrega": ingreso + timedelta(days=2) if entregada else None,
                    "creado_por": usuarios[creador],
                },
            )

        self.stdout.write(self.style.SUCCESS(
            f"Listo: {Categoria.objects.count()} categorías, {Repuesto.objects.count()} repuestos, "
            f"{Servicio.objects.count()} servicios, {OrdenTrabajo.objects.count()} órdenes, "
            f"{User.objects.count()} usuarios."
        ))
