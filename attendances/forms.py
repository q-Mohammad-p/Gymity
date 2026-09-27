# from django.forms import forms
from django import forms


class AttendanceForm(forms.Form):
    CHOICES = [(1, "حاضر"), (0, "غایب")]

    def __init__(self, *args, **kwargs):
        members = kwargs.pop("members")
        super().__init__(*args, **kwargs)

        for member in members:
            # print(member.attendance_status, member.id)
            self.fields[f"{member.id}"] = forms.ChoiceField(
                label=member.name,
                choices=self.CHOICES,
                widget=forms.widgets.RadioSelect(),
                initial=member.attendance_status,
                required=False,
            )
