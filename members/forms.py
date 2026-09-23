from django import forms
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _

from .models import Member


class MemberCreationForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        self.gym = kwargs.pop("gym")
        super().__init__(*args, **kwargs)

        self.fields["session"].queryset = self.gym.sessions.all()

    def clean_phone_number(self):
        phone_number = self.cleaned_data["phone_number"]
        if phone_number is not None:
            member_exists = Member.objects.filter(
                phone_number=phone_number, gym=self.gym
            ).exists()
            if member_exists:
                raise ValidationError(_("این شماره تلفن تکراری است."))

        return phone_number

    def clean_gender(self):
        gender = self.cleaned_data["gender"]

        if self.gym.gender != 3 and self.gym.gender != gender:
            raise ValidationError(_("جنسیت نامعتبر است."))
        return gender

    def clean(self, *args, **kwargs):
        cleaned_data = super().clean(*args, **kwargs)
        gym_session = cleaned_data.get("session")

        if not gym_session:
            return cleaned_data

        if gym_session.members.count() >= gym_session.capacity:
            raise ValidationError(_(f"سانس انتخاب شده ظرفیت ندارد."))

        return cleaned_data

    class Meta:
        model = Member
        exclude = ["gym", "status"]


class MemberUpdateForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        self.gym = kwargs.pop("gym")
        super().__init__(*args, **kwargs)

    def clean_phone_number(self):
        phone_number = self.cleaned_data["phone_number"]
        if phone_number is not None:
            member_exists = (
                Member.objects.filter(phone_number=phone_number, gym=self.gym)
                .exclude(pk=self.instance.pk)
                .exists()
            )
            if member_exists:
                raise ValidationError(_("این شماره تلفن تکراری است."))
        return phone_number

    def clean_gender(self):
        gender = self.cleaned_data["gender"]
        if self.gym.gender != 3 and self.gym.gender != gender:
            raise ValidationError(_("جنسیت نامعتبر است."))
        return gender

    def clean(self, *args, **kwargs):
        cleaned_data = super().clean(*args, **kwargs)
        gym_session = cleaned_data.get("session")

        if not gym_session:
            return cleaned_data

        if gym_session.members.count() >= gym_session.capacity:
            raise ValidationError(_(f"سانس انتخاب شده ظرفیت ندارد."))

        return cleaned_data

    class Meta:
        model = Member
        exclude = ["gym"]
