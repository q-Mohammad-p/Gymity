from django.db.models import Q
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

        province = (
            self.request.GET.get("province")
            if self.request.GET.get("province") is not None
            else ""
        )
        city = (
            self.request.GET.get("city")
            if self.request.GET.get("city") is not None
            else ""
        )
        sport_type = (
            self.request.GET.get("sport_type")
            if self.request.GET.get("sport_type") is not None
            else ""
        )

        queryset = Gym.objects.filter(
            Q(name__icontains=q)
            | Q(sport_type__name_en__icontains=q)
            | Q(sport_type__name_fr__icontains=q)
        ).distinct()

        if province != "":
            province = Province.objects.filter(name=province).first()
            if province:
                print(province)
                queryset = queryset.filter(province=province)

            if city != "":
                city = City.objects.filter(name=city, county__province=province).first()
                if city:
                    print(city)
                    queryset = queryset.filter(city=city)

        if sport_type != "":
            sport_type = SportType.objects.filter(slug=sport_type).first()
            if sport_type:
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
        # if self.request.user.role == Role.CUSTOMER.value:
        #     try:
        #         context["member"] = Member.objects.get(
        #             phone_number=self.request.user.phone_number,
        #             gym__slug=self.kwargs["slug"],
        #         )
        #     except Member.DoesNotExist:
        #         context["member"] = None
        return context


class OtherGymsList(GymsList):
    def get_queryset(self):
        queryset = super().get_queryset()
        return queryset.filter(owner=self.kwargs["pk"])
