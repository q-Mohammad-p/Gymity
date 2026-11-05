from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Exists, F, OuterRef
from django.db.models.aggregates import Count, Sum
from django.http import HttpResponseForbidden
from django.utils.translation import gettext_lazy as _
from django.views.generic import TemplateView

from accounts.models import Role
from members.models import Member, Status
from memberships.models import Membership


class CustomersDashboard(LoginRequiredMixin, TemplateView):
    template_name = "dashboard/customer_dashboard.html"

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated and request.user.role not in (
            Role.CUSTOMER,
            Role.ADMIN,
            Role.SUPER_ADMIN,
        ):
            return HttpResponseForbidden(_("شما اجازه دسترسی به این صفحه را ندارید."))
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        overdue_memberships = (
            Membership.objects.filter(member=OuterRef("pk"))
            .annotate(total_paid=Sum("payments__amount", default=0))
            .filter(total_paid__lt=F("fee_amount"))
        )

        members = (
            Member.objects.filter(
                phone_number=self.request.user.phone_number,
                status=Status.ACTIVE,
            )
            .select_related("gym")
            .annotate(is_over_due=Exists(overdue_memberships))
        )

        context["gyms_list"] = members

        context["more_details"] = members.aggregate(
            gyms_count=Count("gym_id", distinct=True),
            total_paid=Sum(
                "memberships__payments__amount",
                default=0,
            ),
        )



        return context
