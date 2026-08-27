from django.urls import path, include
from . import views

app_name = "members"
urlpatterns = [
    path(
        "<int:gym_pk>/<str:gym_slug>/add-member/",
        views.CreateMember.as_view(),
        name="add-member",
    ),
    path(
        "<int:gym_pk>/<str:gym_slug>/members/<int:pk>/<str:member_slug>/update/",
        views.UpdateMember.as_view(),
        name="update-member",
    ),
    path(
        "<str:gym_slug>/members/<int:pk>/<str:member_slug>/details",
        views.MemberDetails.as_view(),
        name="member-details",
    ),
    path(
        "<str:gym_slug>/members/<int:pk>/<str:member_slug>/delete",
        views.DeleteMember.as_view(),
        name="delete-member",
    ),
    path(
        "<str:gym_slug>/members/<int:member_pk>/<str:member_slug>/payments/",
        include("memberships.urls"),
    ),
]
