from django.urls import path

from . import views

app_name = "accounts"

urlpatterns = [
    path("login/", views.Login.as_view(), name="login"),
    path("logout/", views.Logout.as_view(), name="logout"),
    path("profile/", views.Profile.as_view(), name="profile"),
    path("update-user/", views.UpdateUser.as_view(), name="update"),
    path("register-user/", views.RegisterUser.as_view(), name="register"),
    path("delete-account/", views.DeleteAccount.as_view(), name="delete-account"),
    path("user-profile/<int:pk>/", views.UserDetail.as_view(), name="user_profile"),
    path("delete-user/<int:pk>/", views.DeleteUser.as_view(), name="delete_user"),
    path("disable-user/<int:pk>/", views.DisableUser.as_view(), name="disable_user"),
]
