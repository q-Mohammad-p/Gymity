import json
import pathlib

from django.core.management.base import BaseCommand

from ...models import Province


class Command(BaseCommand):
    def handle(self, *args, **options):
        province_path = pathlib.Path("./list-of-cities-in-Iran/provinces.json")

        try:
            with open(province_path, "r") as provinces:
                provinces = json.load(provinces)

            provinces_list = []
            for province in provinces:
                provinces_list.append(
                    Province(id=province["id"], name=province["name"])
                )

            Province.objects.bulk_create(provinces_list)
            self.stdout.write(
                self.style.SUCCESS("All Provinces are added successfully")
            )

        except FileNotFoundError:
            self.stderr.write(
                "File does not exist in this path: {}".format(province_path)
            )

        except:
            self.stderr.write("Something went wrong.")
