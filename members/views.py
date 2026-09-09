from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import (
    BooleanField,
    Case,
    Exists,
    F,
    OuterRef,
    Prefetch,
    Sum,
    When,
)
from django.shortcuts import get_object_or_404
from django.urls import reverse
from django.utils.translation import gettext_lazy as _
from django.views.generic import (
    CreateView,
    DeleteView,
    DetailView,
    UpdateView,
)

from gyms.models import Gym
from memberships.models import Membership, Status

from .forms import MemberCreationForm, MemberUpdateForm
from .models import Member


class GetGymMixin(LoginRequiredMixin):
    def dispatch(self, request, *args, **kwargs):
        self.gym = get_object_or_404(Gym, pk=kwargs["gym_pk"], owner=request.user)
        return super().dispatch(request, *args, **kwargs)


class CreateMember(GetGymMixin, CreateView):
    model = Member
    template_name = "members/create_member.html"
    form_class = MemberCreationForm

    def get_success_url(self):
        return reverse(
            "gyms:gym-management", kwargs={"slug": self.gym.slug, "pk": self.gym.id}
        )

    def form_valid(self, form):
        form.instance.gym = self.gym
        response = super().form_valid(form)
        messages.success(
            self.request, _(f"{self.object.name} با موفقیت به باشگاه اضافه شد.")
        )
        return response

    # to pass gym to the form to use it in clean_phone_number.
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["gym"] = self.gym
        return kwargs


class UpdateMember(GetGymMixin, UpdateView):
    model = Member
    form_class = MemberUpdateForm
    template_name = "members/create_member.html"

    def get_success_url(self):
        return self.object.get_absolute_url()

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, _(f"{self.object.name} با موفقیت ویرایش شد."))
        if "status" in form.changed_data:
            self.update_memberships_status(form)
        return response

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["gym"] = self.gym
        return kwargs

    def update_memberships_status(self, form):
        memberships = self.object.memberships.exclude(status=Status.DEACTIVATED)

        if self.object.status == Status.DEACTIVATED.value:
            memberships.update(status=Status.DEACTIVATED.value)
        else:
            Membership.objects.create(
                member=self.object,
                fee_amount=self.object.gym.monthly_fee,
                end_date=None,
            )


class DeleteMember(LoginRequiredMixin, DeleteView):
    model = Member
    template_name = "delete.html"

    def get_success_url(self):
        return self.gym.get_management_url()

    def form_valid(self, form):
        full_name = self.object.name
        self.gym = self.object.gym
        response = super().form_valid(form)
        messages.success(self.request, _(f"{full_name} با موفقیت حذف شد."))
        return response

    def get_queryset(self):
        return (
            super()
            .get_queryset()
            .filter(gym__owner=self.request.user)
            .select_related("gym")
        )


class MemberDetails(LoginRequiredMixin, DetailView):
    model = Member
    template_name = "members/member_details.html"
    context_object_name = "member"

    def get_queryset(self):
        overdue_memberships = (
            Membership.objects.filter(member=OuterRef("pk"))
            .exclude(status=Status.DEACTIVATED.value)
            .annotate(total_paid=Sum("payments__amount", default=0))
            .filter(fee_amount__gt=F("total_paid"))
        )

        return (
            Member.objects.filter(
                gym__owner=self.request.user,
                gym__slug=self.kwargs["gym_slug"],
                slug=self.kwargs["member_slug"],
            )
            .select_related("gym")
            .prefetch_related(
                Prefetch(
                    "memberships",
                    queryset=Membership.objects.annotate(
                        total_paid=Sum("payments__amount", default=0)
                    )
                    .annotate(due_value=F("fee_amount") - F("total_paid"))
                    .annotate(
                        is_over_due=Case(
                            When(due_value__gt=0, then=True),
                            default=False,
                            output_field=BooleanField(),
                        )
                    ),
                )
            )
            .annotate(is_over_due=Exists(overdue_memberships))
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["memberships"] = self.object.memberships.order_by(
            "status", "-start_date"
        ).all()
        return context
