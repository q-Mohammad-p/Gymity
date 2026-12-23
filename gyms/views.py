from django.core.cache import cache
from django.db.models import Q
from django.db.models.query import QuerySet
from django.views.generic import DetailView, ListView

from website import settings

from .cache import get_gyms, get_ides
from .location_services import get_cached_locations
from .models import Gender, Gym, SportType


class GymsList(ListView):
    model = Gym
    template_name = "gyms/gyms_list.html"
    context_object_name = "gyms"
    paginate = 20

    def get_filters(self):
        filters = [
            "q",
            "province",
            "county",
            "city",
            "sport_type",
            "page",
            "owner",
            "order",
        ]
        return {
            filter: self.request.GET.get(filter)
            if self.request.GET.get(filter) is not None
            else ""
            for filter in filters
        }

    def has_filters(self, filters):
        return any(
            value
            for filter, value in filters.items()
            if filter != "page" and filter != "order"
        )

    def get_queryset(self):
        filters = self.get_filters()

        q = filters.get("q")
        province = filters.get("province")
        county = filters.get("county")
        city = filters.get("city")
        sport_type = filters.get("sport_type")
        owner = filters["owner"]
        page = filters["page"]
        order = filters["order"]

        if not self.has_filters(filters):
            ides = get_ides(page, order, GymsList.paginate)
            return get_gyms(ides)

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
                timeout=None,
            )
            for st in sport_types:
                if st.slug == sport_type:
                    sport_type = st
                    break
            if sport_type:
                queryset = queryset.filter(sport_type=sport_type)

        return queryset

    # def get_queryset(self):
    #     filters = self.get_filters()
    #     if not self.has_filters(filters):
    #         return cache.get_or_set(
    #             "gyms:list:all",
    #             lambda: list(
    #                 Gym.objects.only(
    #                     "pk",
    #                     "name",
    #                     "slug",
    #                 )
    #             ),
    #             300,
    #         )

    #     q = filters.get("q")
    #     province = filters.get("province")
    #     county = filters.get("county")
    #     city = filters.get("city")
    #     sport_type = filters.get("sport_type")
    #     owner = filters["owner"]

    #     queryset = (
    #         Gym.objects.filter(
    #             Q(name__icontains=q)
    #             | Q(sport_type__name_en__icontains=q)
    #             | Q(sport_type__name_fr__icontains=q)
    #         )
    #         .distinct()
    #         .only("pk", "name", "slug")
    #     )

    #     if owner.isdigit():
    #         queryset = queryset.filter(owner__pk=owner)

    #     if province != "":
    #         queryset = queryset.filter(province__name=province)

    #         if county != "":
    #             queryset = queryset.filter(county__name=county)

    #             if city != "":
    #                 queryset = queryset.filter(city__name=city)

    #     if sport_type != "":
    #         sport_types = cache.get_or_set(
    #             "sport_types",
    #             lambda: list(SportType.objects.all()),
    #             timeout=86400,
    #         )
    #         for st in sport_types:
    #             if st.slug == sport_type:
    #                 sport_type = st
    #                 break
    #         if sport_type:
    #             queryset = queryset.filter(sport_type=sport_type)

    #     return queryset
    #
    #
    # def get_gyms_list(self)
    #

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
