from django.shortcuts import render, get_object_or_404
from django.views.generic import DetailView
from .models import Membership
from gyms.models import Gym
from members.models import Member
from payments.forms import PaymentCreationForm

class MembershipDetails(DetailView):
    model = Membership
    template_name = "memberships/membership_details.html"
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["PaymentCreationForm"] = PaymentCreationForm()
        return context

    def get_queryset(self):
        return Membership.objects.filter(member_id=self.kwargs["member_pk"], member__gym__owner=self.kwargs["pk"])
