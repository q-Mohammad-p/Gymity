import random

import factory
from django.contrib.auth.hashers import make_password
from faker import Faker

from accounts.models import User

fake = Faker(["fa_IR"])


DEFAULT_PASSWORD_HASH = make_password("mohammad12")


class UserFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = User

    first_name = factory.LazyFunction(lambda: fake.first_name())
    last_name = factory.LazyFunction(lambda: fake.last_name())
    phone_number = factory.Sequence(lambda n: f"09{n:09d}")
    role = factory.LazyFunction(
        lambda: random.choices([2, 3, 4], weights=[1, 4.5, 4.5])[0]
    )
    password = DEFAULT_PASSWORD_HASH
