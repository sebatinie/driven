from unittest import mock

from django.test import TestCase

from .seed import seed


class ProductPriceTests(TestCase):
    def setUp(self):
        self.ids = seed()

    def price(self, pk, query=""):
        return self.client.get(f"/products/{pk}/price/{query}")

    def test_discounted_price(self):
        r = self.price(self.ids["in_stock"], "?discount=20")
        self.assertEqual((r.status_code, r.content.decode()), (200, "Price: 800.00"))

    def test_path_parameter_and_default_discount(self):
        self.assertEqual(self.client.get(f"/products/{self.ids['in_stock']}/price/25/").content.decode(), "Price: 750.00")
        self.assertEqual(self.price(self.ids["in_stock"]).content.decode(), "Price: 1000.00")

    def test_errors(self):
        self.assertEqual(self.price(9999).status_code, 404)
        self.assertEqual(self.price(0).status_code, 404)
        self.assertEqual(self.price(self.ids["in_stock"], "?discount=150").status_code, 400)
        self.assertEqual(self.price(self.ids["in_stock"], "?discount=abc").status_code, 400)
        self.assertEqual(self.price(self.ids["in_stock"], "?discount=nan").status_code, 400)
        r = self.price(self.ids["out_of_stock"])
        self.assertEqual((r.status_code, r.content.decode()), (503, "Product out of stock"))

    def test_unexpected_error_is_a_500_response(self):
        with mock.patch("task9app.views._load_product", side_effect=RuntimeError("boom")):
            with self.assertLogs("task9app.views", level="ERROR"):
                r = self.price(self.ids["in_stock"])
        self.assertEqual((r.status_code, r.content.decode()), (500, "Server error"))
