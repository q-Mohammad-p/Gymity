from django.db import models
from memberships.models import Membership
from django.utils.translation import gettext_lazy as _


class Payment(models.Model):
    membership = models.ForeignKey(
        Membership, on_delete=models.CASCADE, related_name="payments"
    )

    paid_at = models.DateTimeField(_("تاریخ پرداخت"), auto_now_add=True)

    amount = models.PositiveIntegerField(_("مبلغ (تومان)"), null=False, blank=False)

    description = models.TextField(_("توضیحات"), null=True, blank=True)
