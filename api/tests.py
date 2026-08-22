import io

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from PIL import Image
from rest_framework.test import APIClient

from api.models import CustomUser, QuoteRequest


def _png(name="t.png"):
    buf = io.BytesIO()
    Image.new("RGB", (4, 4), "black").save(buf, format="PNG")
    return SimpleUploadedFile(name, buf.getvalue(), content_type="image/png")


class HealthTests(TestCase):
    def test_health_returns_ok(self):
        response = self.client.get("/api/v1/health/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "ok")


class AuthTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.password = "Abcd1234!"

    def test_register_rejects_weak_password(self):
        response = self.client.post(
            "/api/v1/auth/register/",
            {"email": "user@example.com", "name": "User", "password": "weak"},
            format="json",
        )
        self.assertEqual(response.status_code, 400)

    def test_register_and_login(self):
        response = self.client.post(
            "/api/v1/auth/register/",
            {"email": "user@example.com", "name": "User", "password": self.password},
            format="json",
        )
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()["email"], "user@example.com")

        token = self.client.post(
            "/api/v1/auth/token/",
            {"email": "user@example.com", "password": self.password},
            format="json",
        )
        self.assertEqual(token.status_code, 200)
        self.assertIn("access", token.json())

        me = self.client.get(
            "/api/v1/auth/me/",
            HTTP_AUTHORIZATION=f"Bearer {token.json()['access']}",
        )
        self.assertEqual(me.status_code, 200)
        self.assertEqual(me.json()["email"], "user@example.com")

    def test_me_requires_auth(self):
        response = self.client.get("/api/v1/auth/me/")
        self.assertEqual(response.status_code, 401)


class StudioTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.password = "Abcd1234!"
        self.staff = CustomUser.objects.create_user(
            email="admin@geovane.ink",
            password=self.password,
            name="Geovane",
            is_staff=True,
        )

    def _auth(self):
        token = self.client.post(
            "/api/v1/auth/token/",
            {"email": self.staff.email, "password": self.password},
            format="json",
        )
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token.json()['access']}")

    def test_contact_public(self):
        response = self.client.get("/api/v1/contact/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["email"], "contato.geovaneink@gmail.com")
        self.assertIn("353838613064", response.json()["whatsapp_url"])

    def test_gallery_upload_requires_staff(self):
        response = self.client.post(
            "/api/v1/gallery/",
            {"kind": "portfolio", "title": "Flash", "image": _png()},
            format="multipart",
        )
        self.assertEqual(response.status_code, 401)

    def test_gallery_upload_and_public_list(self):
        self._auth()
        created = self.client.post(
            "/api/v1/gallery/",
            {"kind": "portfolio", "title": "Blackwork", "image": _png()},
            format="multipart",
        )
        self.assertEqual(created.status_code, 201)
        self.client.credentials()
        listed = self.client.get("/api/v1/gallery/?kind=portfolio")
        self.assertEqual(listed.status_code, 200)
        self.assertEqual(len(listed.json()), 1)
        self.assertEqual(listed.json()[0]["title"], "Blackwork")

    def test_quote_create(self):
        response = self.client.post(
            "/api/v1/quotes/",
            {
                "name": "Maria",
                "email": "maria@example.com",
                "phone": "0838613064",
                "message": "Quero um orçamento para um blackwork no braço.",
            },
            format="json",
        )
        self.assertEqual(response.status_code, 201)
        self.assertIn("whatsapp_url", response.json())
        self.assertEqual(QuoteRequest.objects.count(), 1)

    def test_quote_create_with_image(self):
        response = self.client.post(
            "/api/v1/quotes/",
            {
                "name": "Maria",
                "email": "maria@example.com",
                "phone": "0838613064",
                "message": "Quero um orçamento para um blackwork no braço.",
                "image": _png("ref.png"),
            },
            format="multipart",
        )
        self.assertEqual(response.status_code, 201)
        quote = QuoteRequest.objects.get()
        self.assertTrue(quote.image)

    def test_quote_create_without_trailing_slash(self):
        response = self.client.post(
            "/api/v1/quotes",
            {
                "name": "Maria",
                "email": "maria@example.com",
                "message": "Quero um orçamento para um blackwork no braço.",
            },
            format="json",
        )
        self.assertEqual(response.status_code, 201)

    def test_quote_list_requires_staff(self):
        response = self.client.get("/api/v1/admin/quotes/")
        self.assertEqual(response.status_code, 401)
