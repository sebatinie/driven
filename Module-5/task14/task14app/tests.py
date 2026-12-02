from unittest import mock

from django.test import Client, TestCase

from .models import User
from .seed import seed


class ProcessUserViewTests(TestCase):
    def setUp(self):
        self.ids = seed()

    def get(self, pk, client=None):
        return (client or self.client).get(f"/users/{pk}/process/")

    def test_success(self):
        r = self.get(self.ids["ok"])
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()["data"]["age_group"], "adult")

    def test_missing_user_404(self):
        self.assertEqual(self.get(9999).status_code, 404)

    def test_validation_error_is_400(self):
        r = self.get(self.ids["invalid_data"])
        self.assertEqual(r.status_code, 400)
        self.assertIn("email", r.json()["details"])

    def test_processing_failure_404(self):
        self.assertEqual(self.get(self.ids["processing_failed"]).status_code, 404)

    def test_unexpected_error_500(self):
        with mock.patch.object(User, "process_data", side_effect=RuntimeError("boom")):
            with self.assertLogs("task14app.views", level="ERROR"):
                r = self.get(self.ids["ok"])
        self.assertEqual(r.status_code, 500)
