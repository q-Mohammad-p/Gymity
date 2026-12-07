from django import forms
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _

from accounts.models import Role

from .models import Notification


class NotificationCreationForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["recipient_role"] = forms.ChoiceField(
            choices=Role.choices,
            label=_("نقش گیرنده پیام"),
            error_messages={"invalid_choice": _("نقش انتخاب شده نامعتبر است.")},
        )

    def clean_recipient_role(self):
        recipient_role = self.cleaned_data.get("recipient_role")
        try:
            return int(recipient_role)
        except (ValueError, TypeError):
            raise ValidationError(_("مقدار وارد شده نامعتبر است."))

    class Meta:
        model = Notification
        exclude = ["creator"]
