from django.db import models
from django.utils.translation import gettext_lazy as _

from memberships.models import Membership


class Payment(models.Model):
    membership = models.ForeignKey(
        Membership, on_delete=models.CASCADE, related_name="payments"
    )

    paid_at = models.DateTimeField(_("تاریخ پرداخت"), auto_now_add=True)

    updated = models.DateTimeField(_("تاریخ ویرایش"), auto_now=True)

    amount = models.PositiveIntegerField(_("مبلغ (تومان)"), null=False, blank=False)

    description = models.TextField(_("توضیحات"), null=True, blank=True)

    class Meta:
        indexes = [
            models.Index(
                fields=["membership"],
                name="idx_payment_membership",
            )
        ]
