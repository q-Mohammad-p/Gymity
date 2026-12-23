from random import randint

from django.core.cache import cache

from .models import Gym


def get_cache_key(page, order):
    if page.isdigit():
        page = int(page)
    else:
        page = 1

    cache_order_version = cache.get_or_set("gyms:list:cache:version", 1, timeout=86400)
    return (f"gyms:list:{order}:version:{cache_order_version}:page:{page}", page)


def get_ides(page, order, pagination):
    cache_key, page = get_cache_key(page, order)
    start = pagination * (page - 1)
    end = start + 20
    if order == "oldest":
        return cache.get_or_set(
            cache_key,
            lambda: list(
                Gym.objects.order_by("created", "pk").values_list("pk", flat=True)[
                    start:end
                ]
            ),
            timeout=15 * 60 + randint(0, 120),
        )
    return cache.get_or_set(
        cache_key,
        lambda: list(
            Gym.objects.order_by("-created", "-pk").values_list("pk", flat=True)[
                start:end
            ]
        ),
        timeout=15 * 60 + randint(0, 120),
    )


def get_gyms(ids):
    keys = [f"gym:{pk}" for pk in ids]

    cached_gyms = cache.get_many(keys)

    missing_ids = [pk for pk in ids if f"gym:{pk}" not in cached_gyms]

    if missing_ids:
        missed_gyms = list(
            Gym.objects.filter(pk__in=missing_ids).only("name", "slug", "pk")
        )

        new_cache = {f"gym:{gym.pk}": gym for gym in missed_gyms}

        cache.set_many(new_cache, timeout=900)
        cached_gyms.update(new_cache)

    return [cached_gyms[f"gym:{pk}"] for pk in ids if f"gym:{pk}" in cached_gyms]
