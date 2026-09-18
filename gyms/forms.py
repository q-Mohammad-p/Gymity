from django import forms
from .models import Gym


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
        ]
