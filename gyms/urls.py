from django.urls import path

from . import views

app_name = "gyms"

urlpatterns = [
    path("create/", views.CreateGym.as_view(), name="create-gym"),
    path(
        "profile/<str:slug>/<int:pk>/", views.GymProfile.as_view(), name="gym-profile"
    ),
    path("update/<str:slug>/<int:pk>/", views.UpdateGym.as_view(), name="update-gym"),
    path("my-gyms/", views.OwnedGymsList.as_view(), name="owned-gyms-list"),
    path("delete/<str:slug>/<int:pk>/", views.DeleteGym.as_view(), name="delete-gym"),
]
