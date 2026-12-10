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
        "",
        views.GymsList.as_view(),
        name="all-list",
    ),
    path(
        "user/<int:pk>/other_gyms/",
        views.OtherGymsList.as_view(),
        name="other_gyms_list",
    ),
]
