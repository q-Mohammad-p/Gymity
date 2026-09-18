import json
import pathlib

from django.core.management.base import BaseCommand

from ...models import City


class Command(BaseCommand):
    def handle(self, *args, **options):

        cities_path = pathlib.Path("./list-of-cities-in-Iran/cities.json")
        rurals_path = pathlib.Path("./list-of-cities-in-Iran/rurals.json")

        try:
            with cities_path.open("r") as cities:
                cities = json.load(cities)

            with rurals_path.open("r") as rurals:
                rurals = json.load(rurals)

            cities.extend(rurals)

            cities_list = []

            seen = set()

            for city in cities:
                if city["name"][-1].isdigit():
                    continue

                new_city = City(
                    id=city["id"],
                    name=city["name"],
                    county_id=city["county_id"],
                )

                item = (city["name"], city["county_id"])
                if item in seen:
                    continue

                cities_list.append(new_city)
                seen.add(item)

            City.objects.bulk_create(cities_list)

            self.stdout.write(
                self.style.SUCCESS("All cities and rurals are added successfully.")
            )
        except FileNotFoundError:
            self.stderr(f"{cities_path} or {rurals_path} does not exists.")

        except Exception as e:
            self.stderr(f"Something went wrong {e}")
