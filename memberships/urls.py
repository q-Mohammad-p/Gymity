from django.urls import include, path

from . import views

app_name = "memberships"

urlpatterns = [
    path(
        "<int:pk>/",
        views.MembershipDetails.as_view(),
        name="membership_details",
    ),
    path("add-payment/", include("payments.urls")),
    path(
        "<int:pk>/update-status/",
        views.EditMembershipStatus.as_view(),
        name="update-status",
    ),
    path("create/", views.CreateMembership.as_view(), name="create_membership"),
]
