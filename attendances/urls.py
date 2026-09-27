from django.urls import path

from . import views


app_name = "session_attendance"

urlpatterns = [
    path(
        "",
        views.AttendanceView.as_view(),
        name="create_attendance",
    ),
    path(
        "history/",
        views.AttendanceHistoryView.as_view(),
        name="attendance_history",
    ),
    path(
        "edit/<int:pk>/",
        views.AttendanceUpdate.as_view(),
        name="update_attendance",
    ),
]
