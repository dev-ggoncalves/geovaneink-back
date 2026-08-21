from django.test import TestCase
from rest_framework.test import APIClient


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
