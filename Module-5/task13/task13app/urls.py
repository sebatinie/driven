from django.urls import path

from . import views

urlpatterns = [path("users/<int:user_id>/", views.get_user_view, name="get-user")]
