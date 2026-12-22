from django.core.cache import cache
from django.db import transaction
from django.db.models.signals import post_delete, post_save

from gyms.models import Gym


def invalidate_gyms_list_cache(sender, instance, **kwargs):
    transaction.on_commit(lambda: cache.delete("gyms:list"))


post_delete.connect(invalidate_gyms_list_cache, Gym)
post_save.connect(invalidate_gyms_list_cache, Gym)
