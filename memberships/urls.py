from django.urls import path, include
from . import views

app_name = "memberships"

urlpatterns = [
    path(
        "<int:pk>/",
        views.MembershipDetails.as_view(),
        name="membership_details",
    ),
    path("<int:pk>/add-payment/", include("payments.urls")),
    path(
        "<int:pk>/update-status/",
        views.EditMembershipStatus.as_view(),
        name="update-status",
    ),
]
