from django.db.models import Q
from django.shortcuts import get_object_or_404
from django.views.generic import DetailView, ListView

from accounts.models import Role
from members.models import Member
from website import settings

from .models import City, Gender, Gym, Province, SportType
from .owners.views import get_location


class GymsList(ListView):
    model = Gym
    template_name = "gyms/gyms_list.html"
    context_object_name = "gyms"
    paginate_by = 20

    def get_queryset(self):

        q = self.request.GET.get("q") if self.request.GET.get("q") is not None else ""

        province = self.kwargs.get("province")
        city = self.kwargs.get("city")
        sport_type = self.kwargs.get("sport_type")

        queryset = Gym.objects.filter(
            Q(name__icontains=q)
            | Q(sport_type__name_en__icontains=q)
            | Q(sport_type__name_fr__icontains=q)
        )

        if province:
            province = get_object_or_404(Province, name=province)
            queryset = queryset.filter(province=province)

            if city:
                city = get_object_or_404(City, name=city, county__province=province)
                queryset = queryset.filter(city=city)

        if sport_type:
            sport_type = get_object_or_404(SportType, slug=sport_type)
            queryset = queryset.filter(sport_type=sport_type)

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["sport_types"] = SportType.objects.all()
        context["locations"] = get_location()
        return context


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
        if self.request.user.role == Role.CUSTOMER.value:
            try:
                context["member"] = Member.objects.get(
                    phone_number=self.request.user.phone_number,
                    gym__slug=self.kwargs["slug"],
                )
            except Member.DoesNotExist:
                context["member"] = None
        return context
