from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Q
from django.shortcuts import get_object_or_404
from django.views.generic import ListView

from .models import City, Gym, Province, SportType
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
