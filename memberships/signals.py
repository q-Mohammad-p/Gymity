from django.db.models.signals import post_save
from django.utils.timezone import datetime

from members.models import Member

from .models import Membership
from dateutil.relativedelta import relativedelta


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
        if membership.start_date.month <= 11:
            membership.end_date = membership.end_date = (
                membership.start_date + relativedelta(months=1)
            )
        else:
            membership.end_date = datetime(
                membership.start_date.year + 1, month=1, day=membership.start_date.day
            )
        membership.save()


post_save.connect(set_end_date, Membership)
