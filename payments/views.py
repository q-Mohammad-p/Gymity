from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Sum
from django.http import HttpResponseBadRequest
from django.shortcuts import get_object_or_404
from django.utils.translation import gettext_lazy as _
from django.views.generic import CreateView, DeleteView, UpdateView

from memberships.models import Membership

from .forms import PaymentCreationForm
from .models import Payment


class GetMembershipMixin(LoginRequiredMixin):
    def dispatch(self, request, *args, **kwargs):
        self.membership = get_object_or_404(
            Membership.objects.select_related("member__gym").annotate(
                total_payment=Sum("payments__amount", default=0)
            ),
            pk=kwargs["membership_pk"],
            member__gym__slug=kwargs["gym_slug"],
            member_id=kwargs["member_pk"],
            member__slug=kwargs["member_slug"],
            member__gym__owner=request.user,
        )

        return super().dispatch(request, *args, **kwargs)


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
        amount = form.cleaned_data["amount"]
        if amount > self.membership.fee_amount - self.membership.total_payment:
            messages.error(self.request, _("مبلغ وارد شده نا معتبر است."))
            return self.form_invalid(form)

        response = super().form_valid(form)
        messages.success(self.request, _("پرداخت باموفقیت ثبت شد."))
        return response

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["membership"] = self.membership
        context["payments"] = self.membership.payments.order_by("-paid_at").all()
        return context


class UpdatePayment(GetMembershipMixin, UpdateView):
    model = Payment
    form_class = PaymentCreationForm
    template_name = "payments/create_payment.html"

    def get_queryset(self):
        return Payment.objects.filter(membership__member__gym__owner=self.request.user)

    def get_success_url(self):
        return self.membership.get_absolute_url()

    def form_valid(self, form):
        form.instance.membership = self.membership
        print(self.get_object().amount)
        amount = form.cleaned_data["amount"]
        if (
            amount
            > self.membership.fee_amount
            - self.membership.total_payment
            + self.get_object().amount
        ):
            messages.error(self.request, _("مبلغ وارد شده بیشتر از مقدار بدهی است."))
            return self.form_invalid(form)

        messages.success(self.request, _("پرداخت با موفقیت ویرایش شد."))
        return super().form_valid(form)


class DeletePayment(GetMembershipMixin, DeleteView):
    model = Payment
    template_name = "delete.html"

    def get_success_url(self):
        return self.membership.get_absolute_url()

    def form_valid(self, form):
        messages.success(self.request, _("پرداخت با موفقیت حذف شد."))
        return super().form_valid(form)
