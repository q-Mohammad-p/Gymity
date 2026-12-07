from time import sleep

from celery import shared_task
from django.db import transaction

from notifications.services.notifications_serviece import Notification

from .models import NotificationRecipient
from .services.members_service import MembersService


@shared_task
def create_notification_recipients(notification_id, recipient_role):
    users = MembersService.get_users(recipient_role)

    notification_recipients = []

    with transaction.atomic():
        for user in users:
            notification_recipients.append(
                NotificationRecipient(
                    user=user,
                    notification_id=notification_id,
                )
            )

        NotificationRecipient.objects.bulk_create(
            notification_recipients,
            batch_size=1000,
        )


@shared_task
def send_sms(notification, recipient_role):
    users = MembersService.get_users(recipient_role)

    for user in users:
        sleep(1)
        print(f"sending {notification} SMS to {user}")
