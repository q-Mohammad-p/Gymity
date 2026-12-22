from django.core.cache import cache
from django.db.models import Q
from django.views.generic import DetailView, ListView

from website import settings

from .location_services import get_cached_locations
from .models import Gender, Gym, SportType


class GymsList(ListView):
    model = Gym
    template_name = "gyms/gyms_list.html"
    context_object_name = "gyms"
    paginate_by = 20

    def get_filters(self):
        q = self.request.GET.get("q") if self.request.GET.get("q") is not None else ""

        province = (
            self.request.GET.get("province")
            if self.request.GET.get("province") is not None
            else ""
        )

        county = (
            self.request.GET.get("county")
            if self.request.GET.get("county") is not None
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
        page = (
            self.request.GET.get("page")
            if self.request.GET.get("page") is not None
            else ""
        )

        owner = (
            self.request.GET.get("owner")
            if self.request.GET.get("owner") is not None
            else ""
        )

        return {
            "q": q,
            "province": province,
            "county": county,
            "city": city,
            "sport_type": sport_type,
            "page": page,
            "owner": owner,
        }

    def has_filters(self, filters):
        return any(value for filter, value in filters.items() if filter != "page")

    def get_queryset(self):
        filters = self.get_filters()
        if not self.has_filters(filters):
            return cache.get_or_set(
                "gyms:list:all",
                lambda: list(
                    Gym.objects.only(
                        "pk",
                        "name",
                        "slug",
                    )
                ),
                300,
            )

        q = filters.get("q")
        province = filters.get("province")
        county = filters.get("county")
        city = filters.get("city")
        sport_type = filters.get("sport_type")
        owner = filters["owner"]

        queryset = (
            Gym.objects.filter(
                Q(name__icontains=q)
                | Q(sport_type__name_en__icontains=q)
                | Q(sport_type__name_fr__icontains=q)
            )
            .distinct()
            .only("pk", "name", "slug")
        )

        if owner.isdigit():
            queryset = queryset.filter(owner__pk=owner)

        if province != "":
            queryset = queryset.filter(province__name=province)

            if county != "":
                queryset = queryset.filter(county__name=county)

                if city != "":
                    queryset = queryset.filter(city__name=city)

        if sport_type != "":
            sport_types = cache.get_or_set(
                "sport_types",
                lambda: list(SportType.objects.all()),
                timeout=86400,
            )
            for st in sport_types:
                if st.slug == sport_type:
                    sport_type = st
                    break
            if sport_type:
                queryset = queryset.filter(sport_type=sport_type)

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["sport_types"] = cache.get_or_set(
            "sport_types",
            lambda: list(SportType.objects.all()),
            timeout=86400,
        )
        context["locations"] = get_cached_locations()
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
