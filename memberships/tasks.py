from celery import shared_task
from dateutil.relativedelta import relativedelta
from django.utils import timezone

from .models import Membership, Status


@shared_task
def expired_memberships_management():
    today = timezone.localdate()

    yesterday = today - timezone.timedelta(days=1)

    expired_memberships = Membership.objects.filter(
        status=Status.ACTIVE.value, end_date=today
    ).select_related("member__gym")

    end_date = yesterday + relativedelta(months=1)

    new_memberships = []

    for membership in expired_memberships:
        if membership.member.auto_renew_memberships:
            new_memberships.append(
                Membership(
                    member=membership.member,
                    fee_amount=membership.member.gym.monthly_fee,
                    start_date=today,
                    end_date=end_date,
                )
            )

    expired_memberships.update(status=Status.EXPIRED.value)

    Membership.objects.bulk_create(new_memberships, batch_size=1000)
