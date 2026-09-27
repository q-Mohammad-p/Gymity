from django.urls import path, include
from . import views

app_name = "members"
urlpatterns = [
    path(
        "add/",
        views.CreateMember.as_view(),
        name="add-member",
    ),
    path(
        "<int:pk>/<str:member_slug>/update/",
        views.UpdateMember.as_view(),
        name="update-member",
    ),
    path(
        "<int:pk>/<str:member_slug>/details",
        views.MemberDetails.as_view(),
        name="member-details",
    ),
    path(
        "<int:pk>/<str:member_slug>/delete",
        views.DeleteMember.as_view(),
        name="delete-member",
    ),
    path(
        "<int:pk>/<str:member_slug>/Attendance/",
        views.MemberAttendanceDetails.as_view(),
        name="attendance_details",
    ),
    path(
        "<int:member_pk>/<str:member_slug>/membership/<int:pk>/",
        include("memberships.urls"),
    ),
]
