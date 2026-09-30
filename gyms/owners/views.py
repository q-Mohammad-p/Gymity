from django.conf import settings
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Count, Exists, F, OuterRef, Prefetch, Sum
from django.http import HttpResponseForbidden
from django.urls import reverse_lazy
from django.utils.translation import gettext_lazy as _
from django.views.generic import (
    CreateView,
    DeleteView,
    DetailView,
    ListView,
    UpdateView,
)

from accounts.models import Role
from members.models import Member, Status
from memberships.models import Membership

from ..models import City, County, Gender, Gym, Province
from .forms import GymCreationForm


def get_location():

    locations = [
        {
            "id": province.id,
            "name": province.name,
            "counties": [
                {
                    "id": county.id,
                    "name": county.name,
                    "cities": [
                        {
                            "id": city.id,
                            "name": city.name,
                        }
                        for city in county.cities.all()
                    ],
                }
                for county in province.counties.all()
            ],
        }
        for province in Province.objects.prefetch_related("counties__cities").order_by(
            "name"
        )
    ]

    return locations


class OwnedGymsList(LoginRequiredMixin, ListView):
    model = Gym
    template_name = "gyms/owned_gyms_list.html"
    context_object_name = "gyms"

    def dispatch(self, request, *args, **kwargs):
        if request.user.role == Role.CUSTOMER.value:
            return HttpResponseForbidden()
        return super().dispatch(request, *args, **kwargs)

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

    def dispatch(self, request, *args, **kwargs):
        if request.user.role == Role.CUSTOMER.value:
            return HttpResponseForbidden()
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["NESHAN_MAP_API_KEY"] = settings.NESHAN_MAP_API_KEY
        context["locations"] = get_location()
        return context

    def get_success_url(self):
        return self.object.get_absolute_url()

    # def clean_address(self, form):
    #     province = self.request.POST.get("province")
    #     county = self.request.POST.get("county")
    #     city = self.request.POST.get("city")

    #     if province is None:
    #         messages.error(self.request, ("استان نمی‌تواند خالی باشد."))
    #         return self.render_to_response(self.get_context_data())
    #     if province is None:
    #         messages.error(self.request, ("بخش نمی‌تواند خالی باشد."))
    #         return self.render_to_response(self.get_context_data())

    #     if province is None:
    #         messages.error(self.request, ("شهر نمی‌تواند خالی باشد."))
    #         return self.render_to_response(self.get_context_data())

    #     try:
    #         form.instance.province = Province.objects.get(pk=province)
    #     except Province.DoesNotExist:
    #         messages.error(self.request, ("استان انتخاب شده معتبر نمی باشد."))
    #         return self.render_to_response(self.get_context_data())

    #     try:
    #         form.instance.county = County.objects.get(pk=county)
    #     except Province.DoesNotExist:
    #         messages.error(self.request, ("بخش انتخاب شده معتبر نمی باشد."))
    #         return self.render_to_response(self.get_context_data())

    #     try:
    #         form.instance.city = City.objects.get(pk=city)
    #     except Province.DoesNotExist:
    #         messages.error(self.request, ("شهر انتخاب شده معتبر نمی باشد."))
    #         return self.render_to_response(self.get_context_data())

    def form_valid(self, form):
        print(self.request.POST)
        form.instance.owner = self.request.user
        form.instance.latitude = self.request.POST.get("latitude")
        form.instance.longitude = self.request.POST.get("longitude")

        province = self.request.POST.get("province")
        county = self.request.POST.get("county")
        city = self.request.POST.get("city")

        if province is None or province == "":
            messages.error(self.request, ("استان نمی‌تواند خالی باشد."))
            return self.render_to_response(self.get_context_data())
        if province is None or county == "":
            messages.error(self.request, ("شهرستان نمی‌تواند خالی باشد."))
            return self.render_to_response(self.get_context_data())

        if province is None or city == "":
            messages.error(self.request, ("شهر نمی‌تواند خالی باشد."))
            return self.render_to_response(self.get_context_data())

        try:
            form.instance.province = Province.objects.get(pk=province)
            form.instance.county = County.objects.get(pk=county, province=province)
            form.instance.city = City.objects.get(pk=city, county=county)
        except Province.DoesNotExist:
            messages.error(self.request, ("استان انتخاب شده معتبر نمی باشد."))
            return self.render_to_response(self.get_context_data())
        except County.DoesNotExist:
            messages.error(self.request, ("شهرستان انتخاب شده معتبر نمی باشد."))
            return self.render_to_response(self.get_context_data())
        except City.DoesNotExist:
            messages.error(self.request, ("شهر انتخاب شده معتبر نمی باشد."))
            return self.render_to_response(self.get_context_data())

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
        context["locations"] = get_location()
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
        over_due_memberships = (
            Membership.objects.filter(member=OuterRef("pk"))
            .exclude(status=Status.DEACTIVATE.value)
            .annotate(total_paid=Sum("payments__amount", default=0))
            .filter(fee_amount__gt=F("total_paid"))
        )

        over_due_members = (
            Member.objects.filter(gym=OuterRef("pk"), status=1)
            .annotate(is_over_due=Exists(over_due_memberships))
            .filter(is_over_due=True)
            .values("gym")
            .annotate(count=Count("pk"))
            .values("count")
        )

        return (
            Gym.objects.filter(owner=self.request.user)
            .prefetch_related(
                Prefetch(
                    "members",
                    queryset=Member.objects.annotate(
                        is_over_due=Exists(over_due_memberships)
                    ),
                )
            )
            .annotate(over_due_number=over_due_members)
        )
