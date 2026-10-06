from dateutil.relativedelta import relativedelta
from django.db.models.signals import post_save
from django.utils.timezone import datetime

from members.models import Member

from .models import Membership


def create_membership_after_member_creation(sender, created, instance, *args, **kwargs):
    if created:
        member = instance
        Membership.objects.create(
            member=member,
            fee_amount=member.gym.monthly_fee,
            end_date=None,
        )


post_save.connect(create_membership_after_member_creation, Member)


def set_end_date(sender, created, instance, *args, **kwargs):
    if created and instance.end_date is None:
        membership = instance

        previous_day = membership.start_date - relativedelta(days=1)

        membership.end_date = previous_day + relativedelta(months=1)
        membership.save()


post_save.connect(set_end_date, Membership)
