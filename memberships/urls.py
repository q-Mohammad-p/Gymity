from django.urls import path
from . import views

app_name = "memberships"

urlpatterns = [
    path(
        "<int:pk>/",
        views.MembershipDetails.as_view(),
        name="membership_details",
    )
]
