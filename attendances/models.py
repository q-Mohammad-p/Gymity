from django.db import models
from django.urls import reverse
from django.utils.translation import gettext_lazy as _

from gym_sessions.models import GymSession
from members.models import Member


class Attendance(models.Model):
    # session = models.ForeignKey(
    #     GymSession, on_delete=models.CASCADE, related_name="session_attendance"
    # )
    member = models.ForeignKey(
        Member, on_delete=models.CASCADE, related_name="session_attendance"
    )

    # date = models.DateField(verbose_name=_("تاریخ"), auto_now_add=True)
    updated = models.DateField(auto_now=True)

    date = models.DateField()

    class Status(models.IntegerChoices):
        PRESENT = 1, _("حاضر")
        ABSENT = 0, _("غایب")

    status = models.SmallIntegerField(
        _("وضعیت"), choices=Status, null=False, blank=False
    )

    def get_update_url(
        self, gym_pk=None, gym_slug=None, gym_session_pk=None, gym_session_slug=None
    ):
        return reverse(
            "gyms:gym_sessions:session_attendance:update_attendance",
            kwargs={
                "gym_pk": gym_pk or self.session.gym.pk,
                "gym_slug": gym_slug or self.session.gym.slug,
                "session_pk": gym_session_pk or self.session.pk,
                "session_slug": gym_session_slug or self.session.slug,
                "pk": self.pk,
            },
        )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["member", "date"], name="unique_member_date"
            )
        ]
