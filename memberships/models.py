from django.db import models
from django.utils.translation import gettext_lazy as _

from members.models import Member

from django.utils.timezone import datetime


class Status(models.IntegerChoices):
    ACTIVE = 1, _("فعال")
    DEACTIVATED = 2, _("غیر فعال")


class Membership(models.Model):
    member = models.ForeignKey(
        Member, on_delete=models.PROTECT, related_name="memberships"
    )

    fee_amount = models.PositiveIntegerField(
        _("شهریه ماهانه (تومان)"), null=False, blank=False
    )

    start_date = models.DateTimeField(_("تاریخ شروع دوره"), auto_now_add=True)
    end_date = models.DateTimeField(_("تاریخ پایان دوره"), null=True, blank=True)

    due_date = models.DateField(
        _("تاریخ بدهی"), null=True, blank=False, auto_now_add=True
    )

    status = models.PositiveSmallIntegerField(
        _("وضعیت دوره"), choices=Status.choices, default=Status.ACTIVE.value
    )

    class Meta:
        ordering = ["-start_date"]

    def __str__(self):
        return "%s - %s--%s" % (self.member, self.start_date, self.end_date)
