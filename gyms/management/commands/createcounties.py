import json
import pathlib

from django.core.management.base import BaseCommand

from ...models import County


class Command(BaseCommand):
    def handle(self, *args, **options):
        counties_path = pathlib.Path("./list-of-cities-in-Iran/counties.json")

        try:
            with counties_path.open("r") as counties:
                counties = json.load(counties)

            counties_list = []
            for county in counties:
                counties_list.append(
                    County(
                        id=county["id"],
                        name=county["name"],
                        province_id=county["province_id"],
                    )
                )

            County.objects.bulk_create(counties_list)

            self.stdout.write(self.style.SUCCESS("Counties are added successfully."))

        except FileNotFoundError:
            self.stderr("File does not exist in this path: {}".format(counties_path))

        except:
            self.stderr("Something went wrong.")
