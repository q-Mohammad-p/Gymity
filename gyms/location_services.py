from django.core.cache import cache

from .models import Province

# def get_location():

#     locations = [
#         {
#             "id": province.id,
#             "name": province.name,
#             "counties": [
#                 {
#                     "id": county.id,
#                     "name": county.name,
#                     "cities": [
#                         {
#                             "id": city.id,
#                             "name": city.name,
#                         }
#                         for city in county.cities.all()
#                     ],
#                 }
#                 for county in province.counties.all()
#             ],
#         }
#         for province in Province.objects.prefetch_related("counties__cities").order_by(
#             "name"
#         )
#     ]

#     return locations


def get_location() -> dict:

    locations = {
        province.name: {
            county.name: [city.name for city in county.cities.all()]
            for county in province.counties.all()
        }
        for province in Province.objects.prefetch_related("counties__cities").order_by(
            "name"
        )
    }
    return locations


def get_cached_locations() -> dict:
    return cache.get_or_set("locations", lambda: get_location(), timeout=None)
