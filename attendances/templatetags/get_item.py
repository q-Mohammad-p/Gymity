from django import template


register = template.Library()


@register.filter()
def get_status(value: dict, key):
    return value.get(key).status


@register.filter()
def get_attendance(value: dict, key):
    return value.get(key)
