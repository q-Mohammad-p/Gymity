from django import forms
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _

from ..models import Gym, Province


class GymCreationForm(forms.ModelForm):
    class Meta:
        model = Gym
        exclude = [
            "owner",
            "latitude",
            "longitude",
            "slug",
            "province",
            "county",
            "city",
            "is_active",
        ]
