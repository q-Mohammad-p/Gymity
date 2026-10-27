from accounts.forms import UserCreationForm
from accounts.models import User


class AdminCreationForm(UserCreationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["role"].choices = [
            (2, "مدیر"),
            (1, "مدیر ارشد"),
        ]
