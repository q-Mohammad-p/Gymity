import random

import factory
from django.core.management.base import BaseCommand
from django.utils.text import slugify
from faker import Faker

from gyms.models import City, County, Gym, Province, SportType

fake = Faker(["fa_IR"])
from accounts.models import Role, User


class Command(BaseCommand):
    help = "Generate fake articles in the database"

    def handle(self, *args, **options):
        gym_owners = User.objects.filter(gyms=None, role=Role.GYM_OWNER)
        gyms_list = []

        provinces = list(Province.objects.all())

        for gym_owner in gym_owners:
            for i in range(random.randint(1, 3)):
                province = random.choices(provinces)[0]
                counties = list(County.objects.filter(province=province))
                county = random.choices(counties)[0]
                cities = list(City.objects.filter(county=county))
                city = random.choices(cities)[0]
                name = f"باشگاه {fake.word()}"
                gym = Gym(
                    owner=gym_owner,
                    name=name,
                    gender=random.randint(1, 3),
                    phone_number=gym_owner.phone_number,
                    address=fake.address(),
                    province=province,
                    county=county,
                    city=city,
                    monthly_fee=random.randint(500000, 5000000),
                    latitude=35.6893674199,
                    longitude=51.3895583153,
                    slug=slugify(name, allow_unicode=True),
                )

                gyms_list.append(gym)

        Gym.objects.bulk_create(gyms_list, batch_size=200)

        self.stdout.write(
            self.style.SUCCESS(f"Successfully created {len(gyms_list)}  fake gyms.")
        )
