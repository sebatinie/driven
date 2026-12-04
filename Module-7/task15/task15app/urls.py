from django.urls import path

from . import views

urlpatterns = [path("whoami/", views.WhoAmI.as_view(), name="whoami")]
