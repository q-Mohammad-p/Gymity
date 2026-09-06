from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Sum
from django.views.generic import DetailView, UpdateView

from payments.forms import PaymentCreationForm

from .models import Membership, Status


class MembershipDetails(LoginRequiredMixin, DetailView):
    model = Membership
    template_name = "memberships/membership_details.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if self.object.status != Status.DEACTIVATED.value:
            context["PaymentCreationForm"] = PaymentCreationForm()

        context["payments"] = self.object.payments.order_by("-paid_at").all()

        return context

    def get_queryset(self):
        return (
            Membership.objects.filter(
                pk=self.kwargs["pk"],
                member_id=self.kwargs["member_pk"],
                member__slug=self.kwargs["member_slug"],
                member__gym__slug=self.kwargs["gym_slug"],
                member__gym__owner=self.request.user,
            )
            .select_related("member", "member__gym")
            .annotate(total_payment=Sum("payments__amount", default=0))
        )


class EditMembershipStatus(LoginRequiredMixin, UpdateView):
    model = Membership
    template_name = "memberships/membership_details.html"
    fields = ["status"]

    def get_queryset(self):
        return Membership.objects.filter(
            pk=self.kwargs["pk"],
            member_id=self.kwargs["member_pk"],
            member__slug=self.kwargs["member_slug"],
            member__gym__slug=self.kwargs["gym_slug"],
            member__gym__owner=self.request.user,
        ).select_related("member", "member__gym")
