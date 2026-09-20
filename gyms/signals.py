# from django.db.models.signals import post_save
# from django.utils.translation import gettext_lazy as _

# from gym_sessions.models import GymSession

# from .models import Gym


# def CreateGymSession(sender, instance, created, **kwargs):
#     if created:
#         GymSession.objects.create(
#             gym=instance,
#             name=_("سانس ۱"),
#             start_time=instance.opening_time,
#             end_time=instance.closing_time,
#         )


# post_save.connect(CreateGymSession, sender=Gym)
