from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.db.models import Q, Sum
from django.shortcuts import get_object_or_404
from django.utils.translation import gettext_lazy as _
from django.views.generic import CreateView, DetailView, UpdateView

from accounts.models import Role
from gyms.models import Gym
from members.models import Member
from payments.forms import PaymentCreationForm

from .models import Membership, Status


class CreateMembership(LoginRequiredMixin, CreateView):
    model = Membership
    fields = ["end_date"]
    template_name = "memberships/create_membership.html"

    def get_member(self):
        if self.request.user.role == Role.SUPER_ADMIN:
            return get_object_or_404(
                Member,
                pk=self.kwargs["member_pk"],
                slug=self.kwargs["member_slug"],
                gym__slug=self.kwargs["gym_slug"],
                gym__pk=self.kwargs["gym_pk"],
            )
        return get_object_or_404(
            Member,
            pk=self.kwargs["member_pk"],
            slug=self.kwargs["member_slug"],
            gym__slug=self.kwargs["gym_slug"],
            gym__pk=self.kwargs["gym_pk"],
            gym__owner__pk=self.request.user.pk,
        )

    def dispatch(self, request, *args, **kwargs):
        self.member = self.get_member()
        return super().dispatch(request, *args, **kwargs)

    def get_success_url(self):
        return self.object.get_absolute_url()

    def form_valid(self, form):
        form.instance.member = self.member
        form.instance.fee_amount = self.member.gym.monthly_fee
        form.instance.status = Status.ACTIVE.value
        response = super().form_valid(form)
        messages.success(self.request, _("عضویت با موفقیت ساخته شد."))
        return response


class MembershipDetails(LoginRequiredMixin, DetailView):
    model = Membership
    template_name = "memberships/membership_details.html"
    context_object_name = "membership"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if self.object.status != Status.DEACTIVATED.value:
            context["form"] = PaymentCreationForm()

        context["payments"] = self.object.payments.order_by("-paid_at").all()

        return context

    def get_queryset(self):
        membership = (
            Membership.objects.filter(
                pk=self.kwargs["pk"],
                member_id=self.kwargs["member_pk"],
                member__slug=self.kwargs["member_slug"],
                member__gym__slug=self.kwargs["gym_slug"],
            )
            .select_related("member", "member__gym")
            .annotate(total_payment=Sum("payments__amount", default=0))
        )
        if self.request.user.role == Role.SUPER_ADMIN:
            return membership

        return membership.filter(
            Q(member__gym__owner=self.request.user)
            | Q(member__phone_number=self.request.user.phone_number),
        )


class EditMembershipStatus(LoginRequiredMixin, UpdateView):
    model = Membership
    template_name = "memberships/membership_details.html"
    fields = ["status"]

    def get_queryset(self):

        membership = Membership.objects.filter(
            pk=self.kwargs["pk"],
            member_id=self.kwargs["member_pk"],
            member__slug=self.kwargs["member_slug"],
            member__gym__slug=self.kwargs["gym_slug"],
        ).select_related("member", "member__gym")

        if self.request.user.role == Role.SUPER_ADMIN:
            return membership

        return membership.filter(
            member__gym__owner=self.request.user,
        )
