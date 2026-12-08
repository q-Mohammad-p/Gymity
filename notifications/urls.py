from django.urls import include, path

app_name = "notifications"
from . import views

urlpatterns = [
    path(
        "",
        views.NotificationsList.as_view(),
        name="notifications_list",
    ),
    path(
        "create/",
        views.CreateNotification.as_view(),
        name="create_notification",
    ),
    path(
        "details/<int:pk>/",
        views.NotificationDetail.as_view(),
        name="notification_details",
    ),
    path(
        "update/<int:pk>/",
        views.UpdateNotification.as_view(),
        name="update_notification",
    ),
    path(
        "delete/<int:pk>/",
        views.DeleteNotification.as_view(),
        name="delete_notification",
    ),
    path("types/", include("notifications.notification_types.urls")),
    path("inbox/", include("notifications.notification_recipients.urls")),
]
