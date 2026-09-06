from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Sum
from django.http import HttpResponseBadRequest
from django.shortcuts import get_object_or_404
from django.utils.translation import gettext_lazy as _
from django.views.generic import CreateView

from memberships.models import Membership

from .forms import PaymentCreationForm
from .models import Payment


class CreatePayment(LoginRequiredMixin, CreateView):
    model = Payment
    form_class = PaymentCreationForm
    template_name = "memberships/membership_details.html"

    def dispatch(self, request, *args, **kwargs):
        self.membership = get_object_or_404(
            Membership.objects.select_related("member__gym").annotate(
                total_payment=Sum("payments__amount", default=0)
            ),
            pk=kwargs["pk"],
            member__gym__slug=kwargs["gym_slug"],
            member_id=kwargs["member_pk"],
            member__slug=kwargs["member_slug"],
            member__gym__owner=request.user,
        )

        if self.membership.total_payment >= self.membership.fee_amount:
            return HttpResponseBadRequest(_("مقدار بدهی 0 است."))

        return super().dispatch(request, *args, **kwargs)

    def get_success_url(self):
        return self.membership.get_absolute_url()

    def form_valid(self, form):
        form.instance.membership = self.membership
        response = super().form_valid(form)
        messages.success(self.request, _("پرداخت باموفقیت ثبت شد."))
        return response
