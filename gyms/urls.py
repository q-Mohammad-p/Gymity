from django.urls import path, include

from . import views

app_name = "gyms"

urlpatterns = [
    path("create/", views.CreateGym.as_view(), name="create-gym"),
    path(
        "<str:slug>/<int:pk>/profile/", views.GymProfile.as_view(), name="gym-profile"
    ),
    path("<str:slug>/<int:pk>/update/", views.UpdateGym.as_view(), name="update-gym"),
    path("my-gyms/", views.OwnedGymsList.as_view(), name="owned-gyms-list"),
    path("<str:slug>/<int:pk>/delete/", views.DeleteGym.as_view(), name="delete-gym"),
    path(
        "<str:slug>/<int:pk>/management/",
        views.GymManagement.as_view(),
        name="gym-management",
    ),
    path("<str:slug>/<int:gym_pk>/", include("members.urls")),
]
