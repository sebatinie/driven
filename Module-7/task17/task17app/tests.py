from django.test import TestCase
from rest_framework.test import APIClient

from .seed import seed


class PrefixedTokenTests(TestCase):
    def setUp(self):
        self.tokens = seed()
        self.client = APIClient()

    def get(self, header=None):
        extra = {"HTTP_AUTHORIZATION": header} if header is not None else {}
        return self.client.get("/whoami/", **extra)

    def test_both_prefixes_work(self):
        for prefix in ("Bearer", "Token", "token"):
            r = self.get(f"{prefix} {self.tokens['good']}")
            self.assertEqual((r.status_code, r.json()), (200, {"username": "alice"}), prefix)

    def test_none_cases_end_as_unauthenticated(self):
        for header in (None, "", "Basic abc"):
            self.assertEqual(self.get(header).status_code, 401, header)

    def test_unknown_token(self):
        for header in ("Bearer nope", "Token nope", "Token", "Token a b"):
            r = self.get(header)
            self.assertEqual((r.status_code, r.json()["detail"]), (401, "Invalid token"), header)

    def test_inactive_user(self):
        r = self.get(f"Token {self.tokens['inactive']}")
        self.assertEqual((r.status_code, r.json()["detail"]), (401, "User is inactive"))
