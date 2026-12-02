from django.test import TestCase
from django.urls import reverse

from .seed import seed


class UserOverviewTests(TestCase):
    def setUp(self):
        self.ids = seed()

    def get(self, pk):
        return self.client.get(reverse("user-overview", args=[pk]))

    def test_success(self):
        response = self.get(self.ids["complete"])
        self.assertEqual(response.status_code, 200)
        body = response.json()
        self.assertEqual(body["status"], "success")
        self.assertEqual(body["user"]["username"], "alice")
        self.assertEqual(body["settings"]["theme"], "dark")

    def test_missing_user(self):
        response = self.get(9999)
        self.assertEqual(response.status_code, 404)
        self.assertIn("User", response.json()["message"])

    def test_missing_profile(self):
        response = self.get(self.ids["no_profile"])
        self.assertEqual(response.status_code, 404)
        self.assertIn("Profile", response.json()["message"])

    def test_missing_settings(self):
        response = self.get(self.ids["no_settings"])
        self.assertEqual(response.status_code, 404)
        self.assertIn("Settings", response.json()["message"])
