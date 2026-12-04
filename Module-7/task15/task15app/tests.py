from django.test import TestCase
from rest_framework.test import APIClient

from .seed import seed


class BearerAuthTests(TestCase):
    def setUp(self):
        self.tokens = seed()
        self.client = APIClient()

    def get(self, header=None):
        extra = {"HTTP_AUTHORIZATION": header} if header is not None else {}
        return self.client.get("/whoami/", **extra)

    def test_valid_token(self):
        r = self.get(f"Bearer {self.tokens['good']}")
        self.assertEqual((r.status_code, r.json()), (200, {"username": "alice"}))

    def test_missing_or_other_scheme_returns_none_then_401(self):
        for header in (None, "Basic abc", "Bearer", "Bearerx abc", "bearer abc"):
            r = self.get(header)
            self.assertEqual(r.status_code, 401, header)  # authenticate() -> None -> not authenticated
            self.assertIn("WWW-Authenticate", r)

    def test_unknown_token_raises(self):
        r = self.get("Bearer nope")
        self.assertEqual(r.status_code, 401)
        self.assertEqual(r.json()["detail"], "Invalid token.")

    def test_malformed(self):
        for header in ("Bearer ", "Bearer a b", "Bearer  abc"):
            r = self.get(header)
            self.assertEqual(r.status_code, 401, header)
            self.assertEqual(r.json()["detail"], "Malformed Authorization header.", header)

    def test_inactive_user(self):
        r = self.get(f"Bearer {self.tokens['inactive']}")
        self.assertEqual(r.status_code, 401)
        self.assertEqual(r.json()["detail"], "User inactive or deleted.")
