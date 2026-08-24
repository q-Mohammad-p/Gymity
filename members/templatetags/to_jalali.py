from django import template
import jdatetime
from django.utils.translation import gettext_lazy as _

register = template.Library()


@register.filter()
def to_jalali(value):
    if value is None:
        return _("ثبت نشده")

    jdate = jdatetime.date.fromgregorian(date=value.date(), locale=jdatetime.FA_LOCALE)
    return jdate.strftime("%a, %d %b")
