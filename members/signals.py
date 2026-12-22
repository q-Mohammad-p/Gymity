from django.core.cache import cache
from django.db import transaction
from django.db.models.signals import post_delete, post_save

from .cache import invalidate_gym_management_cache
from .models import Member


def invalidate_gyms_management_cache(sender, instance, created, **kwargs):
    if created:
        key = f"gym{instance.gym.pk}:members"
        transaction.on_commit(lambda: cache.delete(key))


def invalidate_gyms_management_cache_after_delete(sender, instance, **kwargs):
    key = f"gym{instance.gym.pk}:members"
    transaction.on_commit(lambda: cache.delete(key))


post_save.connect(invalidate_gyms_management_cache, Member)

post_delete.connect(invalidate_gyms_management_cache_after_delete, Member)
