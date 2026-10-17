from django.urls import include, path

app_name = "gyms"

from . import views

urlpatterns = [
    path("", include("gyms.owners.urls")),
    path("", include("gyms.customers.urls")),
    path("<int:gym_pk>/<str:gym_slug>/members/", include("members.urls")),
    path("<int:gym_pk>/<str:gym_slug>/sessions/", include("gym_sessions.urls")),
    path(
        "<int:pk>/<str:slug>/profile/",
        views.GymProfile.as_view(),
        name="gym-profile",
    ),
    path(
        "<str:province>/city/<str:city>/sport/<str:sport_type>/",
        views.GymsList.as_view(),
        name="province-city-sport-list",
    ),
    path(
        "<str:province>/city/<str:city>/",
        views.GymsList.as_view(),
        name="province-city-list",
    ),
    path(
        "<str:province>/sport/<str:sport_type>/",
        views.GymsList.as_view(),
        name="province-sport-list",
    ),
    path(
        "<str:province>/",
        views.GymsList.as_view(),
        name="province-list",
    ),
    path(
        "sport/<str:sport_type>/",
        views.GymsList.as_view(),
        name="sport-list",
    ),
    path(
        "",
        views.GymsList.as_view(),
        name="all-list",
    ),
]
