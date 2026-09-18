from django.db.models.signals import post_save

from .models import Profile, User


def create_profile_for_user(sender, instance, created, **kwargs):
    if created:
        Profile.objects.create(user=instance)


post_save.connect(create_profile_for_user, User)
