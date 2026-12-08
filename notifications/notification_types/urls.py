from django.urls import path

from . import views

urlpatterns = [
    path(
        "",
        views.NotificationTypesList.as_view(),
        name="notification_types_list",
    ),
    path(
        "create/",
        views.CreateNotificationType.as_view(),
        name="create_notification_type",
    ),
    path(
        "update/<int:pk>",
        views.NotificationTypeUpdate.as_view(),
        name="update_notification_type",
    ),
    path(
        "delete/<int:pk>/",
        views.DeleteNotificationType.as_view(),
        name="delete_notification_type",
    ),
]
