from django.urls import path

from . import views

urlpatterns = [
    path("users/<int:user_id>/settings/", views.update_user_settings, name="update-settings"),
]
