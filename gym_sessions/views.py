from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Count, Exists, F, OuterRef, Prefetch, Sum
from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404
from django.urls import reverse
from django.utils.translation import gettext_lazy as _
from django.views.generic import (
    CreateView,
    DeleteView,
    DetailView,
    FormView,
    ListView,
    UpdateView,
    View,
)

from django.core.exceptions import ValidationError

from gyms.models import Gym
from members.models import Member
from members.models import Status as member_status
from memberships.models import Membership, Status

from .forms import GymSessionCreationForm, GymSessionUpdateForm, MembersListForm
from .models import GymSession


class GetGymMixin(LoginRequiredMixin):
    def dispatch(self, request, *args, **kwargs):
        self.gym = get_object_or_404(Gym, pk=kwargs["gym_pk"], owner=request.user)
        return super().dispatch(request, *args, **kwargs)


class CreateGymSession(GetGymMixin, CreateView):
    model = GymSession
    form_class = GymSessionCreationForm
    template_name = "gym_sessions/session_creations_from.html"

    def get_success_url(self):
        return self.gym.get_management_url()

    def form_valid(self, form):
        form.instance.gym = self.gym
        response = super().form_valid(form)
        messages.success(self.request, _(f"سانس {self.object.name} با مفقیت اضافه شد."))
        return response

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["gym"] = self.gym
        return kwargs


class UpdateGymSession(GetGymMixin, UpdateView):
    model = GymSession
    form_class = GymSessionUpdateForm
    template_name = "gym_sessions/session_creations_from.html"

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(
            self.request, _(f"سانس {self.object.name} با موفقیت ویرایش شد.")
        )
        return response

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["gym"] = self.gym
        return kwargs


class GymSessionDetails(GetGymMixin, DetailView):
    model = GymSession
    template_name = "gym_sessions/session_details.html"
    context_object_name = "session"

    def get_queryset(self):

        over_duo_memberships = (
            Membership.objects.filter(member=OuterRef("pk"))
            .exclude(status=Status.DEACTIVATED.value)
            .annotate(total_payed=Sum("payments__amount", default=0))
            .filter(fee_amount__gt=F("total_payed"))
        )

        return (
            GymSession.objects.filter(gym=self.gym)
            .prefetch_related(
                Prefetch(
                    "members",
                    queryset=Member.objects.select_related("gym")
                    .filter(
                        status=member_status.ACTIVE.value,
                    )
                    .annotate(is_over_duo=Exists(over_duo_memberships)),
                )
            )
            .annotate(members_count=Count("members"))
        )


class GymSessionList(GetGymMixin, ListView):
    model = GymSession
    template_name = "gym_sessions/session_list.html"
    context_object_name = "gym_sessions"

    def get_queryset(self):
        return GymSession.objects.filter(gym=self.gym).select_related("gym")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["gym"] = self.gym
        return context


class DeleteGymSession(GetGymMixin, DeleteView):
    model = GymSession
    template_name = "delete.html"

    def get_success_url(self):
        return reverse(
            "gyms:gym_sessions:session-list",
            kwargs={"gym_pk": self.gym.id, "gym_slug": self.gym.slug},
        )

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, _("سانس با موفقیت حذف شد."))
        return response


class AddMemberToSession(GetGymMixin, FormView):
    template_name = "gym_sessions/members_list.html"
    form_class = MembersListForm

    def get_success_url(self):
        # return reverse(
        #     "gyms:gym_sessions:session-details",
        #     kwargs={
        #         "slug": self.kwargs["slug"],
        #         "gym_slug": self.gym.slug,
        #         "gym_pk": self.gym.pk,
        #         "pk": self.kwargs["pk"],
        #     },
        # )
        return self.gym_session.get_absolute_url()

    def dispatch(self, request, *args, **kwargs):
        return super().dispatch(request, *args, **kwargs)

    def get_form_kwargs(self):
        self.gym_session = get_object_or_404(
            GymSession.objects.annotate(members_count=Count("members__id")),
            id=self.kwargs["pk"],
            gym=self.gym,
        )

        kwargs = super().get_form_kwargs()
        kwargs["gym_session"] = self.gym_session
        return kwargs

    def form_valid(self, form):
        members = form.cleaned_data["members"]
        members.update(session=self.gym_session)
        messages.success(
            self.request, _("اعضای انتخاب شده باو موفقیت به سانس اضافه شدند.")
        )
        return super().form_valid(form)


class DeleteMemberFromSession(GetGymMixin, View):
    def post(self, *args, **kwargs):
        gym_session = get_object_or_404(
            GymSession, gym=self.gym, pk=self.kwargs["session_pk"]
        )

        member = Member.objects.filter(
            gym=self.gym, session=gym_session, pk=self.kwargs["pk"]
        )

        member.update(session=None)

        return HttpResponseRedirect(gym_session.get_absolute_url())
