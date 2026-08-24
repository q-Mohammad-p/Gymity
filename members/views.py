from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import get_object_or_404
from django.urls import reverse
from django.utils.translation import gettext_lazy as _
from django.views.generic import (
    CreateView,
    DeleteView,
    DetailView,
    UpdateView,
)

from gyms.models import Gym

from .forms import MemberCreationForm, MemberUpdateForm
from .models import Member
from memberships.models import Membership

class GetGymMixin(LoginRequiredMixin):
    def dispatch(self, request, *args, **kwargs):
        gym_id = self.kwargs["gym_pk"]
        self.gym = get_object_or_404(Gym, pk=gym_id, owner=request.user)
        return super().dispatch(request, *args, **kwargs)

    def get_queryset(self):
        return Member.objects.filter(gym=self.gym)


class CreateMember(LoginRequiredMixin, CreateView):
    model = Member
    template_name = "members/create_member.html"
    form_class = MemberCreationForm

    def get_success_url(self):
        return reverse(
            "gyms:gym-management", kwargs={"slug": self.gym.slug, "pk": self.gym.id}
        )

    def dispatch(self, request, *args, **kwargs):
        gym_id = self.kwargs["gym_pk"]
        self.gym = get_object_or_404(Gym, pk=gym_id, owner=request.user)
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        form.instance.gym = self.gym
        response = super().form_valid(form)
        messages.success(
            self.request, _(f"{self.object.name} با موفقیت به باشگاه اضافه شد.")
        )
        return response

    # to pass gym to the form to use it in clean_phone_number.
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["gym"] = self.gym
        return kwargs


class UpdateMember(GetGymMixin, UpdateView):
    model = Member
    form_class = MemberUpdateForm
    template_name = "members/create_member.html"

    def get_success_url(self):
        return self.gym.get_management_url()

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, _(f"{self.object.name} با موفقیت ویرایش شد."))
        return response

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["gym"] = self.gym
        return kwargs


class DeleteMember(GetGymMixin, DeleteView):
    model = Member
    template_name = "delete.html"

    def get_success_url(self):
        return self.gym.get_management_url()

    def form_valid(self, form):
        full_name = self.object.name
        response = super().form_valid(form)
        messages.success(self.request, _(f"{full_name} با موفقیت حذف شد."))
        return response


class MemberDetails(GetGymMixin, DetailView):
    model = Member
    template_name = "members/member_details.html"
    context_object_name = "member"

    def get_queryset(self):
        return super().get_queryset().prefetch_related("memberships")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["gym"] = self.gym
        return context
