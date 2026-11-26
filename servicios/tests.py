from django.contrib.auth.models import Group, User
from django.test import TestCase
from django.urls import reverse

from servicios.models import Categoria, OrdenTrabajo, Repuesto, Servicio
from servicios.permisos import GRUPO_ADMIN, GRUPO_CONSULTOR

class BaseTest(TestCase):
    def setUp(self):
        self.admin = User.objects.create_user("adm", password="x")
        self.admin.groups.add(Group.objects.get(name=GRUPO_ADMIN))
        self.c1 = User.objects.create_user("c1", password="x")
        self.c1.groups.add(Group.objects.get(name=GRUPO_CONSULTOR))
        self.c2 = User.objects.create_user("c2", password="x")
        self.c2.groups.add(Group.objects.get(name=GRUPO_CONSULTOR))

        self.cat = Categoria.objects.create(nombre="Frenos")
        self.rep = Repuesto.objects.create(nombre="Pastillas")
        self.srv = Servicio.objects.create(categoria=self.cat, nombre="Cambio pastillas", precio="40.00")
        self.srv.repuestos.add(self.rep)
        self.orden = OrdenTrabajo.objects.create(
            cliente="Ana", placa="ABC-123", servicio=self.srv, creado_por=self.c1
        )

class ModelosTests(BaseTest):
    def test_relaciones_en_ambos_sentidos(self):
        self.assertEqual(list(self.cat.servicios.all()), [self.srv])
        self.assertEqual(list(self.rep.servicios.all()), [self.srv])
        self.assertEqual(list(self.srv.ordenes.all()), [self.orden])
        self.assertEqual(list(self.c1.ordenes_creadas.all()), [self.orden])

    def test_get_absolute_url(self):
        self.assertEqual(self.orden.get_absolute_url(), f"/ordenes/{self.orden.pk}/")

class GruposTests(BaseTest):
    def test_grupos_existen_con_permisos_distintos(self):
        admin = Group.objects.get(name=GRUPO_ADMIN)
        consultor = Group.objects.get(name=GRUPO_CONSULTOR)
        self.assertEqual(admin.permissions.count(), 16)
        self.assertEqual(consultor.permissions.count(), 7)

class AutenticacionTests(BaseTest):
    def test_anonimo_va_al_login(self):
        r = self.client.get(reverse("servicios:orden_list"))
        self.assertRedirects(r, f"{reverse('servicios:login')}?next=/ordenes/")

    def test_registro_crea_usuario_consultor(self):
        r = self.client.post(reverse("servicios:registro"), {
            "username": "nuevo", "email": "n@x.com",
            "password1": "Clave-segura-987", "password2": "Clave-segura-987",
        })
        self.assertRedirects(r, reverse("servicios:home"))
        u = User.objects.get(username="nuevo")
        self.assertTrue(u.groups.filter(name=GRUPO_CONSULTOR).exists())

    def test_registro_exige_correo(self):
        r = self.client.post(reverse("servicios:registro"), {
            "username": "sinmail", "password1": "Clave-segura-987", "password2": "Clave-segura-987",
        })
        self.assertEqual(r.status_code, 200)
        self.assertFalse(User.objects.filter(username="sinmail").exists())

    def test_login_y_logout_por_post(self):
        r = self.client.post(reverse("servicios:login"), {"username": "c1", "password": "x"})
        self.assertRedirects(r, reverse("servicios:home"))
        self.assertEqual(self.client.get(reverse("servicios:logout")).status_code, 405)
        self.client.post(reverse("servicios:logout"))
        r = self.client.get(reverse("servicios:orden_list"))
        self.assertEqual(r.status_code, 302)

class PermisosTests(BaseTest):
    def test_consultor_no_crea_servicios_por_url(self):
        self.client.force_login(self.c1)
        self.assertEqual(self.client.get(reverse("servicios:servicio_create")).status_code, 403)
        r = self.client.post(reverse("servicios:servicio_create"), {
            "categoria": self.cat.pk, "nombre": "Hack", "precio": "1", "tipo_vehiculo": "AUTO",
        })
        self.assertEqual(r.status_code, 403)
        self.assertFalse(Servicio.objects.filter(nombre="Hack").exists())

    def test_consultor_si_crea_ordenes_y_queda_como_creador(self):
        self.client.force_login(self.c2)
        r = self.client.post(reverse("servicios:orden_create"), {
            "cliente": "Luis", "placa": "xyz-1", "servicio": self.srv.pk,
            "estado": "PENDIENTE", "fecha_ingreso": "2026-01-10",
        })
        o = OrdenTrabajo.objects.get(cliente="Luis")
        self.assertRedirects(r, o.get_absolute_url())
        self.assertEqual(o.creado_por, self.c2)
        self.assertEqual(o.placa, "XYZ-1")

    def test_regla_de_propiedad(self):
        url = reverse("servicios:orden_update", args=[self.orden.pk])
        borrar = reverse("servicios:orden_delete", args=[self.orden.pk])
        self.client.force_login(self.c2)
        self.assertEqual(self.client.get(url).status_code, 403)
        self.assertEqual(self.client.post(borrar).status_code, 403)
        self.assertTrue(OrdenTrabajo.objects.filter(pk=self.orden.pk).exists())
        self.client.force_login(self.c1)
        self.assertEqual(self.client.get(url).status_code, 200)
        self.client.force_login(self.admin)
        self.assertEqual(self.client.get(url).status_code, 200)

    def test_botones_ocultos_segun_perms(self):
        self.client.force_login(self.c2)
        r = self.client.get(reverse("servicios:servicio_list"))
        self.assertNotContains(r, "Nuevo servicio")
        r = self.client.get(reverse("servicios:orden_list"))
        self.assertNotContains(r, "/editar/")  
        self.client.force_login(self.admin)
        r = self.client.get(reverse("servicios:servicio_list"))
        self.assertContains(r, "Nuevo servicio")

    def test_admin_borra_orden_por_post(self):
        self.client.force_login(self.admin)
        url = reverse("servicios:orden_delete", args=[self.orden.pk])
        self.client.get(url)
        self.assertTrue(OrdenTrabajo.objects.filter(pk=self.orden.pk).exists())
        self.client.post(url)
        self.assertFalse(OrdenTrabajo.objects.filter(pk=self.orden.pk).exists())


class CrudTests(BaseTest):
    def test_404_con_id_inexistente(self):
        self.client.force_login(self.admin)
        self.assertEqual(self.client.get("/servicios/9999/").status_code, 404)
        self.assertEqual(self.client.get("/ordenes/9999/editar/").status_code, 404)

    def test_precio_cero_rechazado(self):
        self.client.force_login(self.admin)
        r = self.client.post(reverse("servicios:servicio_create"), {
            "categoria": self.cat.pk, "nombre": "Gratis", "precio": "0", "tipo_vehiculo": "AUTO",
        })
        self.assertContains(r, "mayor que cero")

    def test_fecha_entrega_anterior_rechazada(self):
        self.client.force_login(self.admin)
        r = self.client.post(reverse("servicios:orden_create"), {
            "cliente": "Z", "placa": "ZZZ-1", "servicio": self.srv.pk, "estado": "PENDIENTE",
            "fecha_ingreso": "2026-02-10", "fecha_entrega": "2026-02-01",
        })
        self.assertContains(r, "no puede ser anterior")

    def test_protect_no_revienta(self):
        self.client.force_login(self.admin)
        r = self.client.post(reverse("servicios:categoria_delete", args=[self.cat.pk]), follow=True)
        self.assertContains(r, "No se puede borrar")
        self.assertTrue(Categoria.objects.filter(pk=self.cat.pk).exists())

    def test_mensaje_de_exito_al_crear(self):
        self.client.force_login(self.admin)
        r = self.client.post(reverse("servicios:categoria_create"),
                             {"nombre": "Electrico", "descripcion": ""}, follow=True)
        self.assertContains(r, "Categoria creada exitosamente.")

    def test_filtro_y_orden_servicios(self):
        otra = Categoria.objects.create(nombre="Motor")
        Servicio.objects.create(categoria=otra, nombre="Afinar", precio="90.00")
        self.client.force_login(self.admin)
        r = self.client.get(reverse("servicios:servicio_list"), {"categoria": otra.pk})
        self.assertEqual([s.nombre for s in r.context["servicios"]], ["Afinar"])
        r = self.client.get(reverse("servicios:servicio_list"), {"orden": "-precio"})
        self.assertEqual(r.context["servicios"][0].nombre, "Afinar")
        r = self.client.get(reverse("servicios:servicio_list"), {"orden": "x;DROP"})
        self.assertEqual(r.status_code, 200)

    def test_carga_de_datos_cumple_minimos(self):
        from django.core.management import call_command
        call_command("cargar_datos", verbosity=0)
        call_command("cargar_datos", verbosity=0)  
        for modelo in (Categoria, Repuesto, Servicio, OrdenTrabajo):
            self.assertGreaterEqual(modelo.objects.filter().count(), 5, modelo.__name__)
