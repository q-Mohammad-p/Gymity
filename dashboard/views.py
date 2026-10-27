from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import redirect
from django.views.generic import View

from accounts.models import Role


class General(LoginRequiredMixin, View):
    def dispatch(self, request, *args, **kwargs):

        if request.user.is_authenticated:
            if request.user.role == Role.ADMIN or request.user.role == Role.SUPER_ADMIN:
                return redirect("admin_dashboard")
            elif request.user.role == Role.GYM_OWNER:
                return redirect("general_gym_dashboard")

        return super().dispatch(request, *args, **kwargs)
