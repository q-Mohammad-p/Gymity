from random import randint

from django.core.management.base import BaseCommand

from core.membership_factory import MembershipFactory
from members.models import Member
from memberships.models import Membership


class Command(BaseCommand):
    def handle(self, *args: Any, **options: Any) -> str | None:

        members = Member.objects.filter(memberships=None)

        memberships_list = []

        for member in members:
            for i in range(randint(1, 3)):
                memberships_list.append(MembershipFactory.build(member=member))

        Membership.objects.bulk_create(memberships_list, batch_size=1000)

        self.stdout.write(
            self.style.SUCCESS(
                f"Successfully created {len(memberships_list)}  fake memberships."
            )
        )
