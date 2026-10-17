from django import forms
from .models import Payment
from django.utils.translation import gettext_lazy as _
from django.core.exceptions import ValidationError


class PaymentCreationForm(forms.ModelForm):
    def clean_amount(self, *args, **kwargs):
        amount = self.cleaned_data["amount"]
        if amount <= 0:
            raise ValidationError(_("مبلغ وارد شده باید بیشتر از صفر باشد."))
        else:
            return amount

    class Meta:
        model = Payment
        fields = ["amount", "description"]
