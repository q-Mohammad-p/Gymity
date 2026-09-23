from django.db import models
from django.urls import reverse
from django.utils.text import slugify
from django.utils.translation import gettext_lazy as _

from gyms.models import Gym


class GymSession(models.Model):
    gym = models.ForeignKey(Gym, on_delete=models.CASCADE, related_name="sessions")
    name = models.CharField(_("نام سانس"), max_length=100, null=False, blank=False)
    start_time = models.TimeField(_("زمان شروع"), blank=False)
    end_time = models.TimeField(_("زمان پایان"), blank=False)
    capacity = models.PositiveIntegerField(
        _("ظرفیت"), null=False, blank=False, default=50
    )
    slug = models.SlugField(allow_unicode=True, null=False, blank=False)

    is_active = models.BooleanField(_("وضعیت"), default=True, blank=False)

    def __str__(self):
        return str(_("%s (از %s تا %s)" % (self.name, self.start_time, self.end_time)))

    def get_absolute_url(self):
        return reverse(
            "gyms:gym_sessions:session-details",
            kwargs={
                "pk": self.pk,
                "slug": self.slug,
                "gym_pk": self.gym.pk,
                "gym_slug": self.gym.slug,
            },
        )

    def save(self, *args, **kwargs):
        if self.slug is None:
            self.slug = slugify(self.name, allow_unicode=True)
        return super().save(*args, **kwargs)
