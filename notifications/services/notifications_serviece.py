from ..models import Notification
from ..tasks import create_notification_recipients, send_sms


def send_notification(notification: Notification, recipient_role):

    if notification.channel in (
        Notification.NotificationChannel.SMS,
        Notification.NotificationChannel.BOTH,
    ):
        if notification.priority in (
            Notification.NotificationPriority.LOW,
            Notification.NotificationPriority.NORMAL,
        ):
            send_sms.apply_async(
                args=[
                    notification,
                    recipient_role,
                ],
                queue="notification_tasks",
                routing_key="notification",
                priority=notification.priority.value,
            )
        else:
            send_sms.apply_async(
                args=[
                    notification.pk,
                    recipient_role,
                ],
                queue="high_priority_tasks",
                routing_key="high.notification",
            )

    if notification.channel in [
        Notification.NotificationChannel.IN_APP,
        Notification.NotificationChannel.BOTH,
    ]:
        create_notification_recipients.apply_async(
            args=[
                notification.pk,
                recipient_role,
            ],
            queue="notification_tasks",
            routing_key="notification",
            priority=1,
        )
