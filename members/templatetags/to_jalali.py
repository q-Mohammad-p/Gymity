import jdatetime
from django import template
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

register = template.Library()


@register.filter()
def to_jalali_date(value):
    if value is None:
        return _("ثبت نشده")

    jdate = jdatetime.date.fromgregorian(date=value, locale=jdatetime.FA_LOCALE)
    return jdate.strftime(" %d %B %Y")


@register.filter()
def to_jalali_datetime(value):
    if value is None:
        return _("ثبت نشده")

    jdate = jdatetime.datetime.fromgregorian(
        datetime=timezone.localtime(value), locale=jdatetime.FA_LOCALE
    )
    return jdate.strftime("%d %B %Y ساعت : %H:%M:%S")
