from django import forms
from django.contrib.auth.forms import AuthenticationForm, BaseUserCreationForm

from .models import User


class UserCreationForm(BaseUserCreationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields["first_name"].widget.attrs.update(
            {"placeholder": "علی", "autofocus": True}
        )

        self.fields["last_name"].widget.attrs.update({"placeholder": "محمدی"})
        self.fields["phone_number"].widget.attrs.update({"placeholder": "09123456789"})

    def clean_phone_number(self):
        phone_number: str = self.cleaned_data["phone_number"]

        if phone_number.startswith("+98"):
            return "0" + phone_number[3:]
        
        return phone_number

    class Meta:
        model = User
        fields = ["first_name", "last_name", "phone_number", "password1", "password2"]


class UpdateUserForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ["first_name", "last_name", "phone_number"]


class LoginForm(AuthenticationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["username"].widget.attrs.update({"placeholder": "09123456789"})
