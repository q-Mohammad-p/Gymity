from django.urls import path
from . import views

app_name = "members"
urlpatterns = [
    path(
        "add-member/",
        views.CreateMember.as_view(),
        name="add-member",
    ),
    path(
        "update-member/<int:pk>/",
        views.UpdateMember.as_view(),
        name="update-member",
    ),
    path(
        "member-details/<int:pk>/",
        views.MemberDetails.as_view(),
        name="member-details",
    ),
    path(
        "delete-member/<int:pk>/",
        views.DeleteMember.as_view(),
        name="delete-member",
    ),
]
