import json

from django.contrib.auth import get_user_model
from django.test import Client, TestCase

from family_tree.models import Family, FamilyMemberRole, Role


class SessionAuthApiTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.csrf_client = Client(enforce_csrf_checks=True)
        self.family = Family.objects.create(name="Nguyen Family", slug="nguyen-family")
        user_model = get_user_model()
        self.admin_user = user_model.objects.create_user(
            username="admin",
            email="admin@example.com",
            password="password",
            first_name="Admin",
            last_name="User",
        )
        FamilyMemberRole.objects.create(family=self.family, user=self.admin_user, role=Role.ADMIN)

    def test_csrf_endpoint_returns_token_and_cookie(self):
        response = self.csrf_client.get("/api/v1/auth/session/csrf/")

        self.assertEqual(response.status_code, 200)
        self.assertIn("csrf_token", response.json())
        self.assertIn("csrftoken", response.cookies)

    def test_login_with_username_sets_session_and_returns_roles(self):
        response = self.client.post(
            "/api/v1/auth/session/login/",
            data=json.dumps({"username_or_email": "admin", "password": "password"}),
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 200)
        response_body = response.json()
        self.assertTrue(response_body["authenticated"])
        self.assertEqual(response_body["user"]["username"], "admin")
        self.assertEqual(response_body["user"]["full_name"], "Admin User")
        self.assertEqual(response_body["user"]["roles"][0]["family_id"], str(self.family.id))
        self.assertEqual(response_body["user"]["roles"][0]["role"], Role.ADMIN)

    def test_login_with_email_sets_session(self):
        response = self.client.post(
            "/api/v1/auth/session/login/",
            data=json.dumps({"username_or_email": "admin@example.com", "password": "password"}),
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()["authenticated"])

    def test_login_rejects_invalid_credentials(self):
        response = self.client.post(
            "/api/v1/auth/session/login/",
            data=json.dumps({"username_or_email": "admin", "password": "wrong"}),
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 401)

    def test_me_returns_anonymous_session_status(self):
        response = self.client.get("/api/v1/auth/session/me/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"authenticated": False, "user": None})

    def test_me_returns_authenticated_session_status(self):
        self.client.login(username="admin", password="password")

        response = self.client.get("/api/v1/auth/session/me/")

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()["authenticated"])
        self.assertEqual(response.json()["user"]["username"], "admin")

    def test_logout_clears_session(self):
        self.client.login(username="admin", password="password")

        logout_response = self.client.post("/api/v1/auth/session/logout/")
        me_response = self.client.get("/api/v1/auth/session/me/")

        self.assertEqual(logout_response.status_code, 200)
        self.assertFalse(me_response.json()["authenticated"])

    def test_csrf_is_required_for_unsafe_requests(self):
        response = self.csrf_client.post(
            "/api/v1/auth/session/login/",
            data=json.dumps({"username_or_email": "admin", "password": "password"}),
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 403)

    def test_login_accepts_valid_csrf_token(self):
        csrf_response = self.csrf_client.get("/api/v1/auth/session/csrf/")
        csrf_token = csrf_response.json()["csrf_token"]

        response = self.csrf_client.post(
            "/api/v1/auth/session/login/",
            data=json.dumps({"username_or_email": "admin", "password": "password"}),
            content_type="application/json",
            HTTP_X_CSRFTOKEN=csrf_token,
        )

        self.assertEqual(response.status_code, 200)
