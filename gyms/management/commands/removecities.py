from django.core.management.base import BaseCommand
from ...models import City


class Command(BaseCommand):
    def handle(self, *args, **options):
        cities = City.objects.all()
        cities.delete()
        self.stdout.write(self.style.SUCCESS("All cities are removed successfully."))
