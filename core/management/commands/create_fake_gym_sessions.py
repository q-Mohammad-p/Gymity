import random

from django.core.management.base import BaseCommand
from django.db.models import Count
from faker import Faker

from gym_sessions.models import GymSession
from gyms.models import Gym

fake = Faker(["fa_IR"])


class Command(BaseCommand):
    def handle(self, *args: Any, **options: Any) -> str | None:
        gyms = Gym.objects.annotate(session_count=Count("sessions")).filter(
            session_count=0
        )

        sessions_list = []

        for gym in gyms:
            for i in range(random.randint(1, 5)):
                session = GymSession(
                    gym=gym,
                    name=f"سانس {fake.word()}",
                    start_time=fake.time(),
                    end_time=fake.time(),
                    capacity=random.randint(10, 50),
                )

                sessions_list.append(session)

        GymSession.objects.bulk_create(sessions_list, batch_size=100)

        self.stdout.write(
            self.style.SUCCESS(
                f"Successfully created {len(sessions_list)}  fake sessions."
            )
        )
