from django.urls import path

from . import views

urlpatterns = [path("users/<int:user_id>/process/", views.process_user_view, name="process-user")]
