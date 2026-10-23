from django.urls import path, include
from . import views

urlpatterns = [
    path("", views.General.as_view(), name="general"),
    path("owners/", include("dashboard.owners.urls")),
    path("admins/", include("dashboard.admins.urls")),
]
