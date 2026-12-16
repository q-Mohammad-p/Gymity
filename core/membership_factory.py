import random
from datetime import timedelta

import factory
from dateutil.relativedelta import relativedelta
from faker import Faker

from gyms.models import Gym
from members.models import Member
from memberships.models import Membership

fake = Faker(["fa_IR"])


class MembershipFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Membership

    member = factory.Iterator(Member.objects.filter(memberships=None))
    fee_amount = factory.LazyAttribute(lambda obj: obj.member.gym.monthly_fee)
    start_date = factory.LazyFunction(lambda: fake.date_object())
    end_date = factory.LazyAttribute(
        lambda obj: obj.start_date + relativedelta(months=1)
    )
    status = factory.LazyFunction(lambda: random.randint(1, 3))

