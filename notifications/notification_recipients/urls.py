from django.urls import path

from . import views

urlpatterns = [
    path(
        "",
        views.NotificationInbox.as_view(),
        name="notifications_inbox",
    ),
    path(
        "details/<int:pk>/",
        views.NotificationRecipientDetails.as_view(),
        name="notification_recipient_details",
    ),
    path(
        "delete/<int:pk>",
        views.DeleteNotificationRecipient.as_view(),
        name="delete_notification_recipient",
    ),
]
