from django.db import models
from django.db.models import Exists, F, OuterRef, Sum
from django.urls import reverse
from django.utils.text import slugify
from django.utils.translation import gettext_lazy as _

from accounts.models import Gender
from gym_sessions.models import GymSession
from gyms.models import Gym
from validators.validators import (
    iranian_phone_number_validator,
    persian_input_validator,
)


class Status(models.IntegerChoices):
    ACTIVE = 1, _("فعال")
    DEACTIVATE = 2, _("غیر فعال")


class Member(models.Model):
    gym = models.ForeignKey(Gym, on_delete=models.CASCADE, related_name="members")
    name = models.CharField(
        _("نام و نام‌خانوادگی"),
        max_length=200,
        null=False,
        blank=False,
        validators=[persian_input_validator],
    )
    phone_number = models.CharField(
        _("شماره تلفن"),
        max_length=13,
        null=True,
        blank=True,
        validators=[iranian_phone_number_validator],
        db_index=True,
    )
    status = models.PositiveSmallIntegerField(
        _("وضعیت"), choices=Status.choices, default=Status.ACTIVE.value
    )

    gender = models.PositiveSmallIntegerField(
        _("جنسیت"), choices=Gender.choices, null=False, blank=False
    )

    session = models.ForeignKey(
        GymSession,
        verbose_name=_("سانس"),
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="members",
    )

    auto_renew_memberships = models.BooleanField(
        _("تمدید خودکار عضویت"), default=False, blank=False
    )

    join_date = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)

    slug = models.SlugField(allow_unicode=True, null=True, blank=True)

    class Meta:
        unique_together = ["gym", "phone_number"]

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if self.slug is None:
            self.slug = slugify(self.name, allow_unicode=True)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse(
            "gyms:members:member-details",
            kwargs={
                "gym_pk": self.gym.pk,
                "gym_slug": self.gym.slug,
                "member_slug": self.slug,
                "pk": self.pk,
            },
        )
