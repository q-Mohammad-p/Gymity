import re

from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _


def persian_input_validator(value: str):
    result = re.fullmatch(r"[آ-ی ]+", value)
    if result is None:
        raise ValidationError(_("فقط حروف فارسی مجاز است."))


def iranian_phone_number_validator(value: str):
    pattern = r"^(\+989|09)[0-9]{9}$"
    result = re.fullmatch(pattern, value)

    if result is None:
        raise ValidationError(_("این شماره ایرانی نیست."))
