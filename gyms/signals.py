from django.core.cache import cache
from django.db import transaction
from django.db.models.signals import post_delete, post_save

from .models import Gym


def invalidate_gyms_list_cache():
    def increment_version():
        cache.add("gyms:list:cache:version", 0, timeout=None)
        cache.incr("gyms:list:cache:version")

    transaction.on_commit(increment_version)


def gym_post_save(sender, instance, created, **kwargs):
    if created:
        invalidate_gyms_list_cache()


def gym_post_delete(sender, instance, **kwargs):
    invalidate_gyms_list_cache()


def invalidate_individual_gym_cache(sender, instance, created, **kwargs):
    if not created:
        transaction.on_commit(lambda: cache.delete(f"gym:{instance.pk}"))


post_save.connect(gym_post_save, sender=Gym)
post_save.connect(invalidate_individual_gym_cache, sender=Gym)
post_delete.connect(gym_post_delete, sender=Gym)
