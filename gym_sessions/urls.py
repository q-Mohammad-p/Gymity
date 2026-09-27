from django.urls import path, include

from . import views

app_name = "gym_sessions"

urlpatterns = [
    path("add/", views.CreateGymSession.as_view(), name="add-session"),
    path(
        "update/<str:slug>/<int:pk>/",
        views.UpdateGymSession.as_view(),
        name="update_session",
    ),
    path(
        "details/<str:slug>/<int:pk>/",
        views.GymSessionDetails.as_view(),
        name="session-details",
    ),
    path("list/", views.GymSessionList.as_view(), name="session-list"),
    path(
        "<str:slug>/<int:pk>/add-members/",
        views.AddMemberToSession.as_view(),
        name="add_members",
    ),
    path(
        "delete/<str:slug>/<int:pk>/",
        views.DeleteGymSession.as_view(),
        name="delete_gym_session",
    ),
    path(
        "<str:slug>/<int:session_pk>/<int:pk>",
        views.DeleteMemberFromSession.as_view(),
        name="delete_member_from_session",
    ),
    path(
        "<str:session_slug>/<int:session_pk>/Attendance/",
        include("attendances.urls"),
    ),
]
