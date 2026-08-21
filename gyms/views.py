from django.conf import settings
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import redirect, render
from django.urls import reverse, reverse_lazy
from django.utils.translation import gettext_lazy as _
from django.views.generic import (
    CreateView,
    DeleteView,
    DetailView,
    ListView,
    UpdateView,
)

from .forms import GymCreationForm
from .models import Gender, Gym


class OwnedGymsList(LoginRequiredMixin, ListView):
    model = Gym
    template_name = "gyms/owned_gyms_list.html"
    context_object_name = "gyms"

    def get_queryset(self):
        return Gym.objects.filter(owner=self.request.user)


class GymProfile(DetailView):
    model = Gym
    template_name = "gyms/gym_profile.html"
    context_object_name = "gym"

    def get_queryset(self):
        return super().get_queryset().select_related("owner")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["Gender"] = Gender(self.object.gender).label
        context["NESHAN_MAP_API_KEY"] = settings.NESHAN_MAP_API_KEY
        return context


class CreateGym(LoginRequiredMixin, CreateView):
    model = Gym
    template_name = "gyms/create_gym.html"
    form_class = GymCreationForm

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["NESHAN_MAP_API_KEY"] = settings.NESHAN_MAP_API_KEY
        return context

    def get_success_url(self):
        return self.object.get_absolute_url()

    def form_valid(self, form):
        form.instance.owner = self.request.user
        form.instance.latitude = self.request.POST.get("latitude")
        form.instance.longitude = self.request.POST.get("longitude")
        response = super().form_valid(form)
        messages.success(self.request, _("باشگاه شما با موفقیت ساخته شد."))
        return response


class UpdateGym(LoginRequiredMixin, UpdateView):
    model = Gym
    template_name = "gyms/create_gym.html"
    form_class = GymCreationForm

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["NESHAN_MAP_API_KEY"] = settings.NESHAN_MAP_API_KEY
        return context

    def get_queryset(self):
        return Gym.objects.filter(owner=self.request.user)

    def get_success_url(self):
        return self.object.get_absolute_url()

    def form_valid(self, form):
        form.instance.latitude = self.request.POST.get("latitude")
        form.instance.longitude = self.request.POST.get("longitude")
        response = super().form_valid(form)
        messages.success(self.request, _("باشگاه شما با موفقیت به‌روزرسانی شد."))
        return response


class DeleteGym(LoginRequiredMixin, DeleteView):
    model = Gym
    template_name = "delete.html"
    success_url = reverse_lazy("gyms:owned-gyms-list")

    def get_queryset(self):
        return Gym.objects.filter(owner=self.request.user)

    def form_valid(self, form):
        messages.success(self.request, _("باشگاه شما با موفقیت حذف شد."))
        return super().form_valid(form)


class GymManagement(LoginRequiredMixin, DetailView):
    model = Gym
    context_object_name = "gym"
    template_name = "gyms/gym_management_page.html"

    def get_queryset(self):
        return (
            super()
            .get_queryset()
            .filter(owner=self.request.user)
            .prefetch_related("members")
        )
