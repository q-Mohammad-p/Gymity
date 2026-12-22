import random

from django.core.management.base import BaseCommand
from faker import Faker, factory

from core.gym_factory import GymFactory
from gyms.models import City, County, Gym, Province, SportType

fake = Faker(["fa_IR"])


class Command(BaseCommand):
    help = "Generate fake articles in the database"

    # def add_arguments(self, parser):
    #     parser.add_argument("--count", type=int, default=20)

    def handle(self, *args, **options):
        # count = options["count"]
        # UserFactory.create_batch(count)

        gym_owners = Gym.objects.filter(gyms=None)
        gyms_list = []

        provinces = list(Province.objects.all())


        for gym_owner in gym_owners:
            for i in range(random.randint(1, 3))
                province = random.choices(provinces)[0]
                counties=list(County.objects.filter(province=province))
                county = random.choices(counties)[0]
                cities=list(City.objects.filter(county=county))
                city=random.choices(cities)[0]
                sports = list(SportType.objects.all())


                gym = Gym(owner=gym_owner,
                    name=fake.random_object_name(),
                    gender=random.randint(1,3),
                    phone_number=factory.Sequence(lambda n: f"09{fake.numerify('#########')}"),
                    address=fake.address(),
                    province=province,
                    city=city,
                    sport_type=random.choices(sports),
                    monthly_fee=random.randint(500000,5000000),
                    latitude=35.6893674199,
                    longitude=51.3895583153
                )

                gyms_list.append(gym)

        Gym.objects.bulk_create(gyms_list, batch_size=20)


        self.stdout.write(
            self.style.SUCCESS(f"Successfully created  fake gyms.")
        )
