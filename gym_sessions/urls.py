from django.urls import path

from . import views

app_name = "gym_sessions"

urlpatterns = [
    path("add/", views.CreateGymSession.as_view(), name="add-session"),
    path("update/<int:pk>/", views.UpdateGymSession.as_view(), name="update_session"),
    path(
        "details/<int:pk>/", views.GymSessionDetails.as_view(), name="session-details"
    ),
    path("list/", views.GymSessionList.as_view(), name="session-list"),
    path(
        "<int:pk>/add-members/", views.AddMemberToSession.as_view(), name="add_members"
    ),
]
