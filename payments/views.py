from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import get_object_or_404, render
from django.views.generic import CreateView
from django.contrib import messages
from django.utils.translation import gettext_lazy as _

from gyms.models import Gym
from members.models import Member
from memberships.models import Membership

from .models import Payment
from .forms import PaymentCreationForm


class CreatePayment(LoginRequiredMixin, CreateView):
    model = Payment
    form_class = PaymentCreationForm
    template_name = "payments/create_payment.html"

    def dispatch(self, request, *args, **kwargs):
        self.gym = get_object_or_404(Gym, pk=kwargs["gym_pk"], owner=request.user)
        self.member = get_object_or_404(Member, pk=kwargs["pk"])
        self.membership = get_object_or_404(Membership, pk=kwargs["membership_pk"])
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        form.instance.membership = self.membership
        response = super().form_valid(form)
        messages.success(self.request, _("پرداخت باموفقیت ثبت شد."))
        return response
