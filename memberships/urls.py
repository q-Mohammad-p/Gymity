from django.urls import path, include
from . import views

app_name = "memberships"

urlpatterns = [
    path(
        "",
        views.MembershipDetails.as_view(),
        name="membership_details",
    ),
    path("add-payment/", include("payments.urls")),
    path(
        "update-status/",
        views.EditMembershipStatus.as_view(),
        name="update-status",
    ),
]
