from django.urls import path

from . import views
from accounts.views import UsersList

urlpatterns = [
    path(
        "",
        views.AdminDashboard.as_view(),
        name="admin_dashboard",
    ),
    path(
        "create_admin/",
        views.CrateAdminUser.as_view(),
        name="create_admin",
    ),
    path(
        "users/",
        UsersList.as_view(),
        name="users_list",
    ),
]
