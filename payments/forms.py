from django import forms
from .models import Payment


class PaymentCreationForm(forms.ModelForm):
    class Meta:
        model = Payment
        fields = ["amount", "description"]
