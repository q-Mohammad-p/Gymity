from django.db import models
from django.urls import reverse
from gyms.models import Gym
from django.utils.translation import gettext_lazy as _
from validators.validators import (
    iranian_phone_number_validator,
    persian_input_validator,
)
from accounts.models import Gender


class Status(models.IntegerChoices):
    ACTIVE = 1, _("فعال")
    DEACTIVE = 2, _("غیر فعال")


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
    )
    status = models.PositiveSmallIntegerField(
        _("وضعیت"), choices=Status.choices, default=Status.ACTIVE.value
    )

    gender = models.PositiveSmallIntegerField(
        _("جنسیت"), choices=Gender.choices, null=False, blank=False
    )

    join_date = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ["gym", "phone_number"]

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse(
            "gyms:members:member-details",
            kwargs={"slug": self.gym.slug, "gym_pk": self.gym.pk, "pk": self.pk},
        )
