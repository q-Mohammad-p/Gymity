from django import forms
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _

from members.models import Member

from .models import GymSession


class GymSessionForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        self.gym = kwargs.pop("gym")
        super().__init__(*args, **kwargs)

    def clean_start_time(self):
        start_time = self.cleaned_data["start_time"]

        opening_time = self.gym.opening_time
        closing_time = self.gym.closing_time

        if start_time < opening_time or start_time > closing_time:
            raise ValidationError(_("زمان شروع سانس باید در ساعات کاری باشگاه باشد."))

        return start_time

    def clean_end_time(self):

        end_time = self.cleaned_data["end_time"]
        closing_time = self.gym.closing_time
        opening_time = self.gym.opening_time

        if end_time > closing_time or end_time < opening_time:
            raise ValidationError(_("زمان پایان سانس باید در ساعات کاری باشگاه باشد."))

        return end_time


class GymSessionCreationForm(GymSessionForm):
    class Meta:
        model = GymSession
        exclude = ["gym", "is_active", "slug"]


class GymSessionUpdateForm(GymSessionForm):
    class Meta:
        model = GymSession
        exclude = ["gym", "slug"]


class MembersListForm(forms.Form):
    def __init__(self, *args, **kwargs):
        self.gym_session = kwargs.pop("gym_session")
        super().__init__(*args, **kwargs)
        self.fields["members"].queryset = Member.objects.filter(
            gym=self.gym_session.gym, session=None
        )
        self.fields["members"].error_messages["invalid_choice"] = _(
            "گزنه انخاب شده معتبر نیست."
        )

    members = forms.ModelMultipleChoiceField(
        queryset=Member.objects.none(),
        widget=forms.widgets.CheckboxSelectMultiple,
    )

    def clean(self):
        cleaned_data = super().clean()
        members = cleaned_data.get("members")

        if not members:
            return cleaned_data

        available_capacity = (
            self.gym_session.capacity - self.gym_session.members.count()
        )

        if len(members) > available_capacity:
            raise ValidationError(
                _("فقط %(count)s ظرفیت برای این سانس باقی مانده است.")
                % {"count": available_capacity}
            )

        return cleaned_data
