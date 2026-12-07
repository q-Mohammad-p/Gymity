from django.urls import path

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
    path(
        "types/",
        views.NotificationTypesList.as_view(),
        name="notification_types_list",
    ),
    path(
        "types/create/",
        views.CreateNotificationType.as_view(),
        name="create_notification_type",
    ),
    path(
        "types/update/<int:pk>",
        views.NotificationTypeUpdate.as_view(),
        name="update_notification_type",
    ),
    path(
        "inbox/",
        views.NotificationInbox.as_view(),
        name="notifications_inbox",
    ),
    path(
        "inbox/details/<int:pk>/",
        views.NotificationRecipientDetails.as_view(),
        name="notification_recipient_details",
    ),
]
