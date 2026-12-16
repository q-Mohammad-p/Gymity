from django.core.validators import FileExtensionValidator
from django.db import models
from django.urls import reverse
from django.utils.text import slugify
from django.utils.translation import gettext_lazy as _

from accounts.models import User
from validators.validators import (
    iranian_phone_number_validator,
    persian_input_validator,
)


class Gender(models.IntegerChoices):
    MALE = 1, _("مردانه")
    FEMALE = 2, _("زنانه")
    BOTH = 3, _("مردانه و زنانه")


class Province(models.Model):
    name = models.CharField(_("نام استان"), max_length=100, unique=True)

    def __str__(self):
        return self.name


class County(models.Model):
    province = models.ForeignKey(
        Province, on_delete=models.CASCADE, related_name="counties"
    )
    name = models.CharField(_("شهرستان"), max_length=100)

    class Meta:
        unique_together = ["province", "name"]

    def __str__(self):
        return self.name


class City(models.Model):
    county = models.ForeignKey(County, on_delete=models.CASCADE, related_name="cities")
    name = models.CharField(_("شهر یا روستا"), max_length=100)

    class Meta:
        unique_together = ["county", "name"]

    def __str__(self):
        return self.name


class Gym(models.Model):
    owner = models.ForeignKey(
        to=User,
        on_delete=models.CASCADE,
        verbose_name=_("مالک"),
        null=False,
        blank=False,
        related_name="gyms",
    )

    name = models.CharField(
        verbose_name=_("نام باشگاه"),
        blank=False,
        max_length=100,
    )

    gender = models.PositiveSmallIntegerField(
        verbose_name=_("جنسیت"),
        choices=Gender.choices,
        default=Gender.MALE.value,
        blank=False,
        null=False,
    )

    phone_number = models.CharField(
        verbose_name=_("شماره تماس"),
        max_length=13,
        null=True,
        blank=True,
        validators=[iranian_phone_number_validator],
    )

    avatar = models.ImageField(
        verbose_name=_("عکس پروفایل باشگاه"),
        upload_to="gym_avatar",
        null=True,
        blank=True,
        validators=[FileExtensionValidator(["png", "jpg", "jpeg"])],
    )
    cover = models.ImageField(
        verbose_name=_("عکس کاور باشگاه"),
        upload_to="gym_cover",
        null=True,
        blank=True,
        validators=[FileExtensionValidator(["png", "jpg", "jpeg"])],
    )

    province = models.ForeignKey(
        Province, on_delete=models.SET_NULL, null=True, verbose_name=_("استان")
    )

    county = models.ForeignKey(
        County, on_delete=models.SET_NULL, null=True, verbose_name=_("شهرستان")
    )

    city = models.ForeignKey(
        City, on_delete=models.SET_NULL, null=True, verbose_name=_("شهر یا روستا")
    )

    address = models.TextField(verbose_name=_("آدرس"), blank=False, null=False)

    opening_time = models.TimeField(
        verbose_name="ساعت آغاز کار", blank=False, null=False, default="08:00:00"
    )

    closing_time = models.TimeField(
        verbose_name="ساعت پایان کار", blank=False, null=False, default="23:00:00"
    )

    sport_type = models.ManyToManyField(
        "SportType", verbose_name=_("نوع ورزش‌ها"), related_name="sports"
    )

    monthly_fee = models.PositiveIntegerField(
        _("شهریه ماهانه (تومان)"), null=False, blank=False
    )

    latitude = models.DecimalField(
        max_digits=12, decimal_places=10, null=True, blank=True
    )
    longitude = models.DecimalField(
        max_digits=12, decimal_places=10, null=True, blank=True
    )

    slug = models.SlugField(null=True, blank=True, allow_unicode=True)

    is_active = models.BooleanField(verbose_name="وضیعیت فعالیت", default=True)

    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if self.slug is None:
            self.slug = slugify(self.name, allow_unicode=True)

        return super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("gyms:gym-profile", kwargs={"slug": self.slug, "pk": self.pk})

    def get_management_url(self):
        return reverse("gyms:gym-management", kwargs={"slug": self.slug, "pk": self.pk})


class SportType(models.Model):
    name_fr = models.CharField(
        _("نام رشته ورزشی به فارسی"),
        max_length=100,
        validators=[persian_input_validator],
        blank=False,
        null=False,
        unique=True,
    )

    name_en = models.CharField(
        _("نام رشته ورزشی به انگلیسی"),
        max_length=100,
        name=False,
        blank=False,
        unique=True,
    )

    slug = models.SlugField(allow_unicode=True, unique=True, null=True, blank=True)

    def __str__(self):
        return "%s - %s" % (self.name_fr, self.name_en)

    def save(self, *args, **kwargs):
        if self.slug is None:
            self.slug = slugify(self.name_en, allow_unicode=True)
        return super().save(*args, **kwargs)
