from django.core.management.base import BaseCommand

from core.user_factory import UserFactory


class Command(BaseCommand):
    help = "Generate fake articles in the database"

    def add_arguments(self, parser):
        parser.add_argument("--count", type=int, default=20)

    def handle(self, *args, **options):
        count = options["count"]
        UserFactory.create_batch(count)
        self.stdout.write(
            self.style.SUCCESS(f"Successfully created {count} fake users.")
        )
