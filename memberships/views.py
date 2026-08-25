from django.shortcuts import render, get_object_or_404
from django.views.generic import DetailView
from .models import Membership
from gyms.models import Gym
from members.models import Member


class MembershipDetails(DetailView):
    model = Membership
    template_name = "memberships/membership_details.html"

    def get_queryset(self):
        print(self.kwargs["pk"])
        return Membership.objects.filter(member_id=self.kwargs["member_pk"])
