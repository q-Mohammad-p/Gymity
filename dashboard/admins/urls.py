from django.urls import path

from . import views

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
]
