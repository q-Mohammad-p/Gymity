from django import template
import jdatetime
from django.utils.translation import gettext_lazy as _

register = template.Library()


@register.filter()
def to_jalali_date(value):
    if value is None:
        return _("ثبت نشده")

    jdate = jdatetime.date.fromgregorian(date=value.date(), locale=jdatetime.FA_LOCALE)
    return jdate.strftime(" %d %B %Y")


@register.filter()
def to_jalali_datetime(value):
    if value is None:
        return _("ثبت نشده")

    jdate = jdatetime.datetime.fromgregorian(datetime=value, locale=jdatetime.FA_LOCALE)
    return jdate.strftime("%d %B %Y ساعت : %H:%M:%S")
