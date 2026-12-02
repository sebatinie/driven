from django.urls import path

from . import views

urlpatterns = [
    # /products/1/price/?discount=20
    path("products/<int:product_id>/price/", views.get_product_price, name="product-price"),
    # /products/1/price/20/
    path("products/<int:product_id>/price/<str:discount_percent>/", views.get_product_price),
]
