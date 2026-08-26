from django.urls import path, include
from . import views

app_name = "members"
urlpatterns = [
    path(
        "<str:slug>/<int:gym_pk>/add-member/",
        views.CreateMember.as_view(),
        name="add-member",
    ),
    path(
        "<str:slug>/<int:gym_pk>/members/<str:member_slug>/<int:pk>/update/",
        views.UpdateMember.as_view(),
        name="update-member",
    ),
    path(
        "<str:slug>/members/<int:pk>/<str:member_slug>/details",
        views.MemberDetails.as_view(),
        name="member-details",
    ),
    path(
        "<str:slug>/members/<int:pk>/<str:member_slug>/delete",
        views.DeleteMember.as_view(),
        name="delete-member",
    ),
    path(
        "<int:pk>/<str:slug>/members/<str:member_slug>/<int:member_pk>/payments/",
        include("memberships.urls"),
    ),
    # path(
    #     "/<str:member_slug>/<int:pk>/payments/<int:membership_pk>/",
    #     include("payments.urls"),
    # ),
]
