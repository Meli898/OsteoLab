from django.contrib.auth.models import User
from django.test import TestCase
from rest_framework.test import APIClient

from .models import Esqueleto, Hueso


class HuesosApiTests(TestCase):
    def setUp(self):
        self.ana = User.objects.create_user("ana@test.cl", password="x")
        self.luis = User.objects.create_user("luis@test.cl", password="x")
        self.hueso = Hueso.objects.create(nombre="Fémur", nombre_latin="Femur", region="inferior")
        self.ana_client = APIClient()
        self.ana_client.force_authenticate(self.ana)
        self.luis_client = APIClient()
        self.luis_client.force_authenticate(self.luis)

    def test_registro_crea_usuario_con_password_encriptada_y_tokens(self):
        resp = APIClient().post(
            "/api/auth/register/",
            {"username": "carla", "password": "EsqueletoSeguro2026!"},
            format="json",
        )

        self.assertEqual(resp.status_code, 201)
        user = User.objects.get(username="carla")
        self.assertTrue(user.check_password("EsqueletoSeguro2026!"))
        self.assertIn("access", resp.json())
        self.assertIn("refresh", resp.json())

    def test_registro_rechaza_password_corta(self):
        resp = APIClient().post(
            "/api/auth/register/",
            {"username": "carla", "password": "corta"},
            format="json",
        )

        self.assertEqual(resp.status_code, 400)
        self.assertFalse(User.objects.filter(username="carla").exists())

    def test_login_con_usuario_y_password(self):
        resp = APIClient().post(
            "/api/auth/token/",
            {"username": "ana@test.cl", "password": "x"},
            format="json",
        )

        self.assertEqual(resp.status_code, 200)
        self.assertIn("access", resp.json())
        self.assertIn("refresh", resp.json())

    def test_catalogo_requiere_autenticacion(self):
        resp = APIClient().get("/api/huesos/")
        self.assertIn(resp.status_code, (401, 403))

    def test_catalogo_lista_huesos(self):
        resp = self.ana_client.get("/api/huesos/")
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(len(resp.json()), 1)

    def test_crear_esqueleto_y_agregar_hueso(self):
        resp = self.ana_client.post("/api/esqueletos/", {"nombre": "Mi esqueleto"}, format="json")
        self.assertEqual(resp.status_code, 201)
        eid = resp.json()["id"]
        resp = self.ana_client.post(
            f"/api/esqueletos/{eid}/items/",
            {"hueso": self.hueso.id, "x": 10, "y": 20, "rotacion": 0},
            format="json",
        )
        self.assertEqual(resp.status_code, 201)

    def test_otro_usuario_no_ve_esqueleto_privado(self):
        esq = Esqueleto.objects.create(owner=self.ana, nombre="Privado")
        resp = self.luis_client.get(f"/api/esqueletos/{esq.id}/")
        self.assertEqual(resp.status_code, 404)

    def test_compartir_da_permiso_de_lectura(self):
        resp = self.ana_client.post("/api/esqueletos/", {"nombre": "Compartido"}, format="json")
        eid = resp.json()["id"]
        resp = self.ana_client.post(
            f"/api/esqueletos/{eid}/compartir/", {"username": "luis@test.cl", "permiso": "ver"}, format="json"
        )
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(self.luis_client.get(f"/api/esqueletos/{eid}/").status_code, 200)
        # Sin permiso de edición no puede modificar
        resp = self.luis_client.post(
            f"/api/esqueletos/{eid}/items/",
            {"hueso": self.hueso.id, "x": 1, "y": 1},
            format="json",
        )
        self.assertEqual(resp.status_code, 403)

    def test_solo_dueno_puede_compartir(self):
        resp = self.ana_client.post("/api/esqueletos/", {"nombre": "Mio"}, format="json")
        eid = resp.json()["id"]
        self.ana_client.post(
            f"/api/esqueletos/{eid}/compartir/", {"username": "luis@test.cl", "permiso": "editar"}, format="json"
        )
        resp = self.luis_client.post(
            f"/api/esqueletos/{eid}/compartir/", {"username": "ana@test.cl"}, format="json"
        )
        self.assertEqual(resp.status_code, 403)
