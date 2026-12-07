from django.db import models
from django.urls import reverse_lazy
from django.urls.base import reverse
from django.utils.translation import gettext_lazy as _

from accounts.models import User


class Notification(models.Model):
    creator = models.ForeignKey(
        User,
        verbose_name=_("سازنده"),
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="created_notifications",
    )
    title = models.CharField(
        _("عنوان"),
        max_length=120,
        null=False,
        blank=False,
    )
    content = models.TextField(
        _("متن پیام"),
        null=False,
        blank=False,
    )
    notification_type = models.ForeignKey(
        "NotificationType",
        verbose_name=_("نوع اعلان"),
        on_delete=models.PROTECT,
        related_name="notifications",
    )

    class NotificationChannel(models.IntegerChoices):
        IN_APP = 1, _("داخل سایت")
        SMS = 2, _("پیامک (SMS)")
        BOTH = 3, _("هر دو")

    channel = models.PositiveSmallIntegerField(
        _("کانال ارسال"),
        choices=NotificationChannel.choices,
        default=NotificationChannel.IN_APP,
    )

    class NotificationPriority(models.IntegerChoices):
        LOW = 0, _("کم")
        NORMAL = 1, _("معمولی")
        HIGH = 2, _("زیاد")

    priority = models.PositiveSmallIntegerField(
        _("اولویت"),
        choices=NotificationPriority.choices,
        default=NotificationPriority.NORMAL,
    )

    is_active = models.BooleanField(verbose_name=_("فعال"), default=True)

    created = models.DateTimeField(_("تاریخ ساخت"), auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)
    expiration_date = models.DateTimeField(_("تاریخ انقضا"), null=True, blank=True)

    def __str__(self) -> str:
        return self.title

    def get_absolute_url(self, *args, **kwargs):
        return reverse("notifications:notification_details", kwargs={"pk": self.pk})


class NotificationType(models.Model):
    name = models.CharField(_("نام نوع"), max_length=150)

    def __str__(self) -> str:
        return self.name


class NotificationRecipient(models.Model):
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="notification_recipients",
    )

    notification = models.ForeignKey(
        Notification,
        on_delete=models.CASCADE,
        related_name="recipients",
    )

    is_read = models.BooleanField(
        _("خوانده شده"),
        default=False,
    )

    read_date = models.DateTimeField(
        _("زمان خوانده شدن."),
        null=True,
        blank=True,
    )

    created = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return "%s - %s" % (self.user, self.notification)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["notification", "user"],
                name="unique_notification_recipient",
            ),
        ]

        indexes = [
            models.Index(
                fields=["user", "is_read", "-created"],
            ),
        ]
