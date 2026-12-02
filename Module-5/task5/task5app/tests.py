from unittest import mock

from django.test import Client, TestCase

from .models import Profile, Settings
from .seed import seed


class UpdateSettingsTests(TestCase):
    def setUp(self):
        self.ids = seed()

    def post(self, pk, data, client=None):
        return (client or self.client).post(f"/users/{pk}/settings/", data, content_type="application/json")

    def test_success(self):
        response = self.post(self.ids["ok"], {"theme": "dark", "language": "fr"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Settings.objects.get(profile__user_id=self.ids["ok"]).language, "fr")
        self.assertEqual(Profile.objects.get(user_id=self.ids["ok"]).settings_update_count, 1)

    def test_404_cases(self):
        for key in ("no_profile", "no_settings"):
            self.assertEqual(self.post(self.ids[key], {}).status_code, 404, key)
        self.assertEqual(self.post(9999, {}).status_code, 404)

    def test_400_cases(self):
        self.assertEqual(self.post(self.ids["blank_name"], {}).status_code, 400)
        self.assertEqual(self.post(self.ids["ok"], {"theme": "neon"}).status_code, 400)
        response = self.client.post(f"/users/{self.ids['ok']}/settings/", "{oops", content_type="application/json")
        self.assertEqual(response.status_code, 400)

    def test_rollback_on_handled_error(self):
        self.post(self.ids["ok"], {"theme": "neon"})  # 400 AFTER the counter was incremented
        self.assertEqual(Profile.objects.get(user_id=self.ids["ok"]).settings_update_count, 0)

    def test_unhandled_error_falls_through_and_rolls_back(self):
        client = Client(raise_request_exception=False)
        with mock.patch.object(Settings, "save", side_effect=RuntimeError("disk exploded")):
            response = self.post(self.ids["ok"], {"theme": "dark"}, client=client)
        self.assertEqual(response.status_code, 500)  # Django's default handler
        self.assertEqual(Profile.objects.get(user_id=self.ids["ok"]).settings_update_count, 0)
