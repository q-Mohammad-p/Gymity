from django.urls import include, path

from . import views

# app_name = "gyms"

urlpatterns = [
    path("create/", views.CreateGym.as_view(), name="create-gym"),
    path(
        "owned/<int:pk>/<str:slug>/profile/",
        views.GymProfile.as_view(),
        name="gym-profile",
    ),
    path(
        "owned/<int:pk>/<str:slug>/update/",
        views.UpdateGym.as_view(),
        name="update-gym",
    ),
    path("owned/", views.OwnedGymsList.as_view(), name="owned-gyms-list"),
    path("<int:pk>/<str:slug>/delete/", views.DeleteGym.as_view(), name="delete-gym"),
    path(
        "owned/<int:pk>/<str:slug>/",
        views.GymManagement.as_view(),
        name="gym-management",
    ),
    path("<int:gym_pk>/<str:gym_slug>/members/", include("members.urls")),
    path("<int:gym_pk>/<str:gym_slug>/sessions/", include("gym_sessions.urls")),
]
