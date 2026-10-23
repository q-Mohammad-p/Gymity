from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import F, Count, Q, OuterRef, Sum
from django.http import HttpResponseNotAllowed, HttpResponseNotFound
from django.utils import timezone
from django.views.generic import TemplateView

from accounts.models import Role
from gyms.models import Gym
from members.models import Member, Status
from memberships.models import Membership
from payments.models import Payment


class GeneralGymDashboard(LoginRequiredMixin, TemplateView):
    template_name = "dashboard/general_gym_dashboard.html"

    def dispatch(self, request, *args, **kwargs):
        if request.user.role == Role.CUSTOMER:
            return HttpResponseNotFound()
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        today = timezone.localdate()
        start_date = today.replace(day=1)
        past_seven_days = today - timezone.timedelta(days=7)

        gyms = Gym.objects.filter(owner=self.request.user).annotate(
            total_members=Count("members"),
            active_members=Count(
                "members",
                filter=Q(members__status=Status.ACTIVE.value),
            ),
            new_members_count=Count(
                "members",
                filter=Q(
                    members__join_date__date__range=(
                        past_seven_days,
                        today,
                    )
                ),
            ),
        )

        members = Member.objects.filter(gym__owner=self.request.user)

        context["gyms"] = gyms

        context["details"] = members.aggregate(
            total_members_count=Count("pk"),
            active_members_count=Count(
                "pk",
                filter=Q(status=Status.ACTIVE.value),
            ),
            total_new_members=Count(
                "pk",
                filter=Q(
                    join_date__date__range=(
                        past_seven_days,
                        today,
                    )
                ),
            ),
        )

        today = timezone.localdate()
        start_date = timezone.datetime(today.year, today.month, 1).date()
        past_seven_days = today - timezone.timedelta(7)

        context["total_monthly_income"] = Payment.objects.filter(
            membership__member__gym__owner=self.request.user,
            paid_at__gte=start_date,
            paid_at__lt=today,
        ).aggregate(total=Sum("amount", default=0))["total"]

        gyms_count = 0
        for ـ in gyms:
            gyms_count += 1

        context["gyms_count"] = gyms_count

        return context
