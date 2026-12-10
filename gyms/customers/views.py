from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import HttpResponseNotAllowed
from django.views.generic import ListView

from accounts.models import Role

from ..models import Gym


class MyGymsList(LoginRequiredMixin, ListView):
    model = Gym
    template_name = "gyms/my_gyms_list.html"
    context_object_name = "gyms"

    def dispatch(self, request, *args, **kwargs):
        response = super().dispatch(request, *args, **kwargs)
        user = request.user
        if user.is_authenticated and user.role != Role.CUSTOMER:
            return HttpResponseNotAllowed("you are not a customer")
        return response

    def get_queryset(self):

        q = self.request.GET.get("q") if self.request.GET.get("q") is not None else ""

        return Gym.objects.filter(
            name__icontains=q,
            members__phone_number=self.request.user.phone_number,
        )
