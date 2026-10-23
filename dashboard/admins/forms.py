from django.contrib.auth.forms import BaseUserCreationForm

from accounts.models import User


class AdminCreationForm(BaseUserCreationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["role"].choices = [(2, "مدیر"), (1, "مدیر ارشد")]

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
