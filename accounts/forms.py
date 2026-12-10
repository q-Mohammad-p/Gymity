from django import forms
from django.contrib.auth.forms import AuthenticationForm, BaseUserCreationForm
from django.utils.translation import gettext_lazy as _

from .models import User


class UserCreationForm(BaseUserCreationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields["first_name"].widget.attrs.update(
            {"placeholder": "علی", "autofocus": True}
        )

        self.fields["last_name"].widget.attrs.update({"placeholder": "محمدی"})
        self.fields["phone_number"].widget.attrs.update({"placeholder": "09123456789"})
        self.fields["role"].choices = [
            (3, _("صاحب باشگاه هستم")),
            (4, _("مشتری باشگاه هستم")),
        ]
        self.fields["role"].error_messages["invalid_choice"] = _(
            "نقش انتخاب شده معتبر نمی‌باشد."
        )
        self.fields["password1"].help_text = None
        self.fields["password2"].help_text = None

    def clean_phone_number(self):
        phone_number: str = self.cleaned_data["phone_number"]

        if phone_number.startswith("+98"):
            return "0" + phone_number[3:]

        return phone_number

    def save(self, commit=True):
        return User.objects.create_user(
            first_name=self.cleaned_data["first_name"],
            last_name=self.cleaned_data["last_name"],
            phone_number=self.cleaned_data["phone_number"],
            role=int(self.cleaned_data["role"]),
            password=self.cleaned_data["password1"],
        )

    class Meta:
        model = User
        fields = [
            "first_name",
            "last_name",
            "phone_number",
            "role",
            "password1",
            "password2",
        ]


class UpdateUserForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ["first_name", "last_name", "phone_number"]


class LoginForm(AuthenticationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["username"].widget.attrs.update({"placeholder": "09123456789"})
