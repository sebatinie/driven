from django.urls import path

from task17app.views import update_balance

urlpatterns = [
    path(
        "update-balance/",
        update_balance,
        name="update_balance"
    ),
]