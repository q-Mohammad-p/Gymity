from django.urls import path

from . import views

urlpatterns = [
    path("", views.GeneralGymDashboard.as_view(), name="general_gym_dashboard")
]
