from unittest import mock

from django.db import OperationalError
from django.test import TestCase

from .models import User


class GetUserViewTests(TestCase):
    def setUp(self):
        self.user = User.objects.create(username="alice", email="alice@example.com")

    def test_found(self):
        r = self.client.get(f"/users/{self.user.pk}/")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()["user"]["username"], "alice")

    def test_not_found_uses_one_query(self):
        with self.assertNumQueries(1):
            r = self.client.get("/users/9999/")
        self.assertEqual((r.status_code, r.json()), (404, {"error": "User not found"}))

    def test_database_error(self):
        with mock.patch.object(User.objects, "get", side_effect=OperationalError("db down")):
            with self.assertLogs("task13app.views", level="ERROR"):
                r = self.client.get(f"/users/{self.user.pk}/")
        self.assertEqual((r.status_code, r.json()), (500, {"error": "Server error"}))
