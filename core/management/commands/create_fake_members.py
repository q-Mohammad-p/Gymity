from random import randint

import factory
from django.core.management.base import BaseCommand
from django.db.models import Count
from django.utils.text import slugify
from faker import Faker
from faker.generator import random

from accounts.models import Gender
from gym_sessions.models import GymSession
from gyms.models import Gym
from members.models import Member

fake = Faker(["fa_IR"])


class Command(BaseCommand):
    def handle(self, *args, **options):
        gyms = Gym.objects.annotate(members_count=Count("members")).filter(
            members_count=0
        )
        members_list = []
        for gym in gyms:
            sessions = list(gym.sessions.all())
            for i in range(random.randint(10, 50)):
                name = f"{fake.first_name()} {fake.last_name()}"
                member = Member(
                    gym=gym,
                    name=name,
                    phone_number=f"09{fake.numerify('#########')}",
                    gender=random.randint(1, 2),
                    session=random.choices(sessions)[0],
                    auto_renew_memberships=fake.boolean(50),
                    slug=slugify(name, allow_unicode=True),
                )

                members_list.append(member)

        Member.objects.bulk_create(members_list, batch_size=500)
        self.stdout.write(
            self.style.SUCCESS(
                f"Successfully created {len(members_list)}  fake members."
            )
        )
