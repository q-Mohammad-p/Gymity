from django.core.cache import cache


def invalidate_gym_management_cache(key):
    cache.delete(key)
